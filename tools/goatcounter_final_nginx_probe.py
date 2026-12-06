#!/usr/bin/env python3
"""Real pinned Nginx -> actual RPi5 datagram receiver, synthetic data only."""
from email.utils import formatdate
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import sys
import tempfile

from goatcounter_final_nginx import render
from goatcounter_origin_isolated_probe import IMAGE, ROOT, run

COLLECTOR_BLOB = "a15be76cb9994fd1bf68fcedf183cb88cae373c0"
CATALOG = [{"id": "0123456", "preview": "fixture.webp", "print": "fixture.png"},
           {"id": "1234567", "hidden": True, "preview": "fixture.webp", "print": "fixture.png"}]
FLAGS = {"legal_release": True, "verified_ingress": True, "aggregate_site_verified": True, "prior_choice_transition_verified": True,
         "owner_networks": ("192.0.2.1/32", "2001:db8::1/128")}


def load_collector(path):
    data = path.read_bytes()
    assert hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest() == COLLECTOR_BLOB
    spec = importlib.util.spec_from_file_location("origin", path)
    origin = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(origin)
    return origin


def probe(collector_path):
    if os.environ.get("GITHUB_ACTIONS") != "true" or os.environ.get("RUNNER_ENVIRONMENT") != "github-hosted":
        raise RuntimeError("EPHEMERAL_GITHUB_RUNNER_REQUIRED")
    origin = load_collector(collector_path)
    # The pinned receiver must independently reject attribution, even if a
    # future producer accidentally supplies formerly valid dimension values.
    event = {"host": "ausmalwiese.de", "method": "GET", "path": "/detail.html",
             "page_id": "0123456", "status": 200, "html": True, "completed": True,
             "eligible": True, "source": "", "country": ""}
    ids = frozenset({"0123456"})
    assert json.loads(origin.final_payload(event, ids)) == {
        "no_sessions": True, "hits": [{"path": "/origin-request/ausmalbild/0123456"}]}
    for changes in ({"source": "google"}, {"country": "DE"},
                    {"source": "instagram", "country": "US"}):
        try:
            origin.final_payload(dict(event, **changes), ids)
        except origin.Stop:
            pass
        else:
            raise AssertionError("RECEIVER_ACCEPTED_ATTRIBUTION")
    base = (ROOT / "deploy/nginx.conf").read_text()
    for flags in ({}, dict(FLAGS, legal_release=False), dict(FLAGS, verified_ingress=False),
                  dict(FLAGS, aggregate_site_verified=False), dict(FLAGS, prior_choice_transition_verified=False),
                  dict(FLAGS, prior_choice_transition_verified=1), dict(FLAGS, owner_networks=())):
        assert "map $host $gc_release { default 0; }" in render(base, **flags)
    candidate = render(base, **FLAGS)
    assert "map $host $gc_release { default 1; }" in candidate
    assert "mirror /__origin_count" not in candidate
    assert "access_log /dev/stdout;" not in candidate
    assert "error_log /dev/null crit;" in candidate
    assert '"source":"","country":""' in candidate
    assert "$http_referer" not in candidate
    assert "$http_cf_ipcountry" not in candidate
    with tempfile.TemporaryDirectory(prefix="origin-final-probe-") as temp:
        root = Path(temp)
        ipc = root / "ipc"
        ipc.mkdir(mode=0o750)
        html = root / "html"
        html.mkdir(mode=0o755)
        for name in ("index.html", "detail.html", "kita.html", "kita-herbst.html", "tiere.html", "print.html"):
            (html / name).write_text("synthetic page\n")
        catalog_path = root / "catalog.json"
        catalog_path.write_text(json.dumps(CATALOG))
        config = root / "nginx.conf"
        config.write_text(candidate.replace("worker_processes auto;", "worker_processes 1;"))
        aliases = root / "legacy-id-aliases.conf"
        aliases.write_bytes(run(
            "python3", str(ROOT / "tools/coloring-pages-legacy-id-compat"),
            "--aliases", str(ROOT / "metadata/legacy-id-aliases.json"), "--render-nginx").stdout)
        sock = ipc / "origin-final.sock"
        receiver = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        receiver.bind(str(sock))
        os.chmod(sock, 0o660)
        receiver.settimeout(0.5)
        bodies = []
        collector = origin.FinalDatagramCollector(
            receiver, (101, 101), origin.Catalog(catalog_path), bodies.append,
            legal_release=True, aggregate_site_verified=True)
        container = None
        try:
            container = run("docker", "run", "-d", "--pull=always", "--platform=linux/amd64",
                            "--network=none", "--read-only", "--user=101:101", "--entrypoint=nginx",
                            "--group-add=" + str(os.getgid()), "--cap-drop=ALL",
                            "--security-opt=no-new-privileges", "--pids-limit=32",
                            "--memory=64m", "--cpus=1", "--tmpfs=/tmp:rw,nosuid,nodev,size=16m",
                            "--mount", f"type=bind,src={config},dst=/etc/nginx/nginx.conf,readonly",
                            "--mount", f"type=bind,src={aliases},dst=/etc/nginx/legacy-id-aliases.conf,readonly",
                            "--mount", f"type=bind,src={ipc},dst=/run/ausmalwiese-pageview,readonly",
                            "--mount", f"type=bind,src={html},dst=/usr/share/nginx/html,readonly",
                            IMAGE, "-g", "daemon off;").stdout.decode().strip()
            assert b"nginx/1.29.1" in run("docker", "exec", container, "nginx", "-v").stderr
            run("docker", "exec", container, "nginx", "-t")

            def request(target, *, status=200, method="GET", headers=None, result=None):
                values = {"Host": "ausmalwiese.de", "Connection": "close", "Content-Length": "0",
                          "User-Agent": "Mozilla/5.0 Synthetic PRIVATE_UA",
                          "Cookie": "PRIVATE_COOKIE",
                          "Referer": "https://www.google.de/PRIVATE_REF?private=PRIVATE_QUERY",
                          "CF-Connecting-IP": "192.0.2.2", "CF-IPCountry": "DE"}
                values.update(headers or {})
                raw = (f"{method} {target} HTTP/1.1\r\n" +
                       "".join(f"{key}: {value}\r\n" for key, value in values.items()) + "\r\n").encode()
                response = run("docker", "exec", "-i", container, "nc", "-w", "3",
                               "127.0.0.1", "8080", data=raw).stdout
                assert response.startswith(f"HTTP/1.1 {status} ".encode()), "HTTP_STATUS"
                before = len(bodies)
                if result is None:
                    try:
                        collector.receive_once()
                    except TimeoutError:
                        pass
                    else:
                        raise AssertionError("UNEXPECTED_DATAGRAM")
                else:
                    assert collector.receive_once() == result, "COLLECTOR_RESULT"
                assert len(bodies) == before + (result == "ACCEPTED"), "BACKEND_ATTEMPTS"
                if status == 200 and method == "GET" and target.split("?")[0] in (
                        "/", "/detail.html", "/kita", "/print.html"):
                    assert b"synthetic page" in response and b"Cache-Control: no-cache" in response

            request("/ready")
            request("/detail.html?id=0123456&x=PRIVATE_QUERY", result="ACCEPTED")
            assert json.loads(bodies[-1]) == {"no_sessions": True, "hits": [
                {"path": "/origin-request/ausmalbild/0123456"}]}
            request("/", result="ACCEPTED", headers={"CF-IPCountry": "US", "Referer": "https://www.bing.com/private"})
            assert json.loads(bodies[-1]) == {"no_sessions": True, "hits": [{"path": "/origin-request/home"}]}
            request("/kita", result="ACCEPTED", headers={"CF-IPCountry": "XX", "Referer": ""})
            assert json.loads(bodies[-1]) == {"no_sessions": True, "hits": [{"path": "/origin-request/kita"}]}
            request("/detail.html?id=1234567", result="DROPPED")
            request("/detail.html?id=9999999", result="DROPPED")
            for query in ("id=0123456&id=1234567", "ID=0123456", "%69d=0123456",
                          "id=0123456&x=%GG", "id=%30%31%32%33%34%35%36"):
                request("/detail.html?" + query)
            request("/detail.html?id=0123456", status=304, headers={
                "If-Modified-Since": formatdate((html / "detail.html").stat().st_mtime, usegmt=True)})
            request("/kita/", status=308)
            request("/print.html?id=0123456")
            request("/", method="HEAD")
            for headers in ({"CF-Connecting-IP": "192.0.2.1"},
                            {"CF-Connecting-IP": "2001:db8::1"},
                            {"CF-Connecting-IP": "invalid"}, {"CF-Connecting-IP": ""},
                            {"User-Agent": "Mozilla/5.0 Googlebot"}, {"Sec-Purpose": "prefetch"},
                            {"Host": "preview.ausmalwiese.de"}):
                request("/", headers=headers)
            # No positive consent marker required in the synthetic future mode;
            # explicitly refused requests and recognized browser signals drop.
            request("/", headers={"Cookie": ""}, result="ACCEPTED")
            request("/", headers={"DNT": "0", "Sec-GPC": "0"}, result="ACCEPTED")
            request("/", headers={"Cookie": "", "Host": "www.ausmalwiese.de"}, result="ACCEPTED")
            for headers in (
                    {"Cookie": "__Host-aw-analytics-optout=1"},
                    {"Cookie": "other=private; __Host-aw-analytics-optout=1"},
                    {"Cookie": "__Host-aw-analytics-optout=0; __Host-aw-analytics-optout=1"},
                    {"Cookie": "__Host-aw-analytics-optout=invalid"},
                    {"Cookie": "__Host-aw-analytics-optout="},
                    {"Cookie": "__Host-aw-analytics-optout=1", "Host": "www.ausmalwiese.de"},
                    {"DNT": "1"}, {"Sec-GPC": "1"}, {"DNT": "0, 1"},
                    {"DNT": "1", "Sec-GPC": "0"}):
                request("/", headers=headers)
                request("/detail.html?id=0123456", headers=headers)
            (html / "detail.html").unlink()
            request("/detail.html?id=0123456", status=404)
            (html / "detail.html").write_text("synthetic page\n")
            os.chmod(html / "detail.html", 0o000)
            request("/detail.html?id=0123456", status=403)
            os.chmod(html / "detail.html", 0o644)
            assert all(b"PRIVATE_" not in body and b"192.0.2." not in body for body in bodies)
            for body in bodies:
                payload = json.loads(body)
                assert set(payload) == {"no_sessions", "hits"}
                assert payload["no_sessions"] is True
                assert len(payload["hits"]) == 1
                assert set(payload["hits"][0]) == {"path"}
            # Missing receiver must not change page delivery or emit raw diagnostics.
            receiver.close()
            sock.unlink()
            response = run("docker", "exec", "-i", container, "nc", "-w", "3", "127.0.0.1", "8080",
                           data=b"GET /detail.html?id=0123456&x=PRIVATE_QUERY HTTP/1.1\r\n"
                                b"Host: ausmalwiese.de\r\nUser-Agent: Mozilla/5.0 Synthetic\r\n"
                                b"CF-Connecting-IP: 192.0.2.2\r\nConnection: close\r\n\r\n").stdout
            assert response.startswith(b"HTTP/1.1 200 ")
            logs = run("docker", "logs", container)
            assert b"PRIVATE_" not in logs.stdout + logs.stderr
            print("GOATCOUNTER_FINAL_DATAGRAM=PASS synthetic-only")
        finally:
            if container:
                run("docker", "rm", "-f", container, check=False)
            receiver.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Expected pinned collector source path")
    probe(Path(sys.argv[1]))
