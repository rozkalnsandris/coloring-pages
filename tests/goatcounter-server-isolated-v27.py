#!/usr/bin/env python3
"""Real stock GoatCounter v2.7.0 proof, only in disposable network-none CI."""
import contextlib
from dataclasses import replace
import gzip
import hashlib
import http.client
import json
import os
from pathlib import Path
import secrets
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from goatcounter_server_count import OriginRequest, submit_once

ARCHIVE = Path("/input/goatcounter-v2.7.0-linux-amd64.gz")
SHA256 = "98d221cb9c8ef2bf76d8daa9cca647839f8d8b0bb5bc7400ff9337c5da834511"
HOST = "synthetic.invalid"
PORT = 19194


def require(condition, stage):
    if not condition:
        raise RuntimeError(stage)


def run():
    require(os.environ.get("GOATCOUNTER_SERVER_ISOLATED_CI") == "1"
            and os.geteuid() != 0, "ISOLATED_CI_REQUIRED")
    require(ARCHIVE.stat().st_size == 13935060
            and hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == SHA256, "ARCHIVE_PIN")
    with tempfile.TemporaryDirectory(prefix="gc-server-fixture-") as directory:
        root = Path(directory)
        binary = root / "goatcounter"
        with gzip.open(ARCHIVE, "rb") as archive:
            data = archive.read(128 * 1024 * 1024 + 1)
        require(0 < len(data) <= 128 * 1024 * 1024, "BINARY_SIZE")
        binary.write_bytes(data)
        del data
        binary.chmod(0o700)
        env = {"HOME": directory, "TMPDIR": directory, "TZ": "UTC", "PATH": "/usr/bin:/bin"}
        db = root / "fixture.sqlite3"
        dbarg = "-db=sqlite+" + str(db)
        log = root / "fixture.log"

        def cli(stage, *args):
            result = subprocess.run([str(binary), *args], cwd=root, env=env,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL, timeout=25)
            require(result.returncode == 0, "CLI_" + stage)

        cli("NEWDB", "db", "newdb", dbarg)
        cli("SITE", "db", "create", "site", "-vhost=" + HOST,
            "-user.email=synthetic@example.com", "-user.password=" + secrets.token_hex(16), dbarg)
        with contextlib.closing(sqlite3.connect(db)) as con:
            user = con.execute("SELECT user_id FROM users").fetchone()[0]
        for perm in ("count", "stats"):
            cli("TOKEN_" + perm.upper(), "db", "create", "apitoken", "-user=" + str(user),
                "-name=fixture-" + perm, "-perm=count", dbarg)
        # Exact stock setup on a newly created disposable DB only. v2.7 CLI
        # omits Stats from getPerm; permission bit 64 is Stats.
        with contextlib.closing(sqlite3.connect(db)) as con:
            site, settings = con.execute("SELECT site_id, settings FROM sites").fetchone()
            settings = json.loads(settings)
            settings.update(collect=1, ignore_ips="", data_retention=365)
            con.execute("UPDATE sites SET settings=?", (json.dumps(settings),))
            con.execute("UPDATE api_tokens SET sites=?", (json.dumps([site]),))
            con.execute("UPDATE api_tokens SET permissions=? WHERE name=?", (64, "fixture-stats"))
            tokens = dict(con.execute("SELECT name, token FROM api_tokens"))
            con.commit()

        def start():
            with log.open("ab") as output:
                process = subprocess.Popen([str(binary), "serve", dbarg,
                    "-listen=127.0.0.1:" + str(PORT), "-tls=http", "-automigrate",
                    "-store-every=1", "-email-from=synthetic@example.com"],
                    cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=output, stderr=output)
            try:
                deadline = time.monotonic() + 15
                while time.monotonic() < deadline:
                    require(process.poll() is None, "SERVER_START")
                    try:
                        with socket.create_connection(("127.0.0.1", PORT), timeout=0.1):
                            return process
                    except OSError:
                        time.sleep(0.1)
                raise RuntimeError("SERVER_READY_TIMEOUT")
            except Exception:
                if process.poll() is None:
                    process.kill()
                process.wait(timeout=5)
                raise

        def stop(process):
            process.send_signal(signal.SIGINT)
            try:
                require(process.wait(timeout=15) == 0, "SERVER_STOP")
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
                raise RuntimeError("SERVER_STOP_TIMEOUT") from None

        def api(method, endpoint, credential, body=None):
            # One loopback connection, no redirects, retries, or proxy.
            with contextlib.closing(http.client.HTTPConnection("127.0.0.1", PORT, timeout=3)) as conn:
                conn.request(method, endpoint, body=body, headers={
                    "Host": HOST, "Authorization": "Bearer " + credential,
                    "Content-Type": "application/json", "Connection": "close"})
                response = conn.getresponse()
                result = response.read(1024 * 1024 + 1)
                require(len(result) <= 1024 * 1024, "RESPONSE_SIZE")
                return response.status, result

        calls = []
        sentinel = "SYNTHETIC-PRIVATE-QUERY-6c8fe1"
        catalog = [{"id": "0123456", "preview": "fixture.webp", "print": "fixture.png"}]
        request = OriginRequest("ausmalwiese.de", "GET", "/detail.html", 200,
            "text/html", True, query="id=0123456&other=" + sentinel)

        def transport(endpoint, body):
            require(sentinel.encode() not in body, "QUERY_LEAK")
            data = json.loads(body)
            require(set(data) == {"no_sessions", "hits"} and data["no_sessions"] is True
                    and len(data["hits"]) == 1 and set(data["hits"][0]) == {"path"}, "PAGE_ONLY_BODY")
            calls.append(endpoint)
            return api("POST", endpoint, tokens["fixture-count"], body)[0]

        process = start()
        try:
            require(submit_once(request, catalog, transport) == "DISABLED", "DEFAULT_GATE")
            flags = {"legal_release": True, "isolated_aggregate_site_verified": True}
            for event in (request, request, replace(request, path="/", query="")):
                require(submit_once(event, catalog, transport, **flags) == "ACCEPTED", "COUNT_ACCEPT")
            require(submit_once(replace(request, status=304), catalog, transport, **flags)
                    == "DROPPED", "304_EXCLUDED")
            require(len(calls) == 3, "ATTEMPTS")
        finally:
            stop(process)

        with contextlib.closing(sqlite3.connect(db)) as con:
            require(con.execute("SELECT COUNT(*) FROM hits").fetchone()[0] == 0, "INDIVIDUAL_HITS")
            require(con.execute("SELECT COUNT(*) FROM bots").fetchone()[0] == 0, "BOT_ROWS")
            paths = {row[0] for row in con.execute("SELECT path FROM paths")}
            require(paths == {"/origin-request/ausmalbild/0123456", "/origin-request/home"}, "PATHS")
        # No raw query sentinel in the fixture DB, SQLite sidecars or service log.
        for path in (db, Path(str(db) + "-wal"), Path(str(db) + "-shm"), log):
            if path.exists():
                require(sentinel.encode() not in path.read_bytes(), "RAW_QUERY_PERSISTENCE")

        process = start()
        try:
            status, body = api("GET", "/api/v0/stats/total", tokens["fixture-stats"])
            require(status == 200 and json.loads(body)["total"] == 3, "REPEATED_PAGEVIEWS")
            status, _ = api("GET", "/api/v0/stats/total", tokens["fixture-count"])
            require(status in (401, 403), "COUNT_TOKEN_STATS_DENIED")
            for endpoint, label in (("locations", "de"), ("toprefs", "google")):
                status, body = api("GET", "/api/v0/stats/" + endpoint, tokens["fixture-stats"])
                require(status == 200, "DIMENSION_" + endpoint.upper())
                rows = json.loads(body)["stats"]
                require(not any(label in (str(row.get("id", "")).lower(),
                                          str(row.get("name", "")).lower()) for row in rows),
                        "UNEXPECTED_DIMENSION_" + endpoint.upper())
        finally:
            stop(process)

        # Existing consent transport uses the browser receiver rather than the
        # dormant private Count API. Exercise its p-only request on this
        # disposable CollectNothing=1 site, without public traffic.
        process = start()
        try:
            for _ in range(2):
                with contextlib.closing(http.client.HTTPConnection(
                        "127.0.0.1", PORT, timeout=3)) as conn:
                    conn.request("GET", "/count?p=%2Fausmalbild%2F0123456", headers={
                        "Host": HOST, "Connection": "close",
                        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"})
                    response = conn.getresponse()
                    require(200 <= response.status < 300, "BROWSER_COUNT_STATUS")
                    require(len(response.read(4097)) <= 4096, "BROWSER_RESPONSE_SIZE")
        finally:
            stop(process)
        with contextlib.closing(sqlite3.connect(db)) as con:
            require(con.execute("SELECT COUNT(*) FROM hits").fetchone()[0] == 0,
                    "BROWSER_INDIVIDUAL_HITS")
            paths = {row[0] for row in con.execute("SELECT path FROM paths")}
            require(paths == {"/origin-request/ausmalbild/0123456",
                              "/origin-request/home", "/ausmalbild/0123456"},
                    "BROWSER_PATHS")
        process = start()
        try:
            status, body = api("GET", "/api/v0/stats/total", tokens["fixture-stats"])
            require(status == 200 and json.loads(body)["total"] == 5,
                    "BROWSER_REPEATED_PAGEVIEWS")
        finally:
            stop(process)
    print("GOATCOUNTER_SERVER_V27=PASS synthetic private API and browser page-only counts, CollectNothing, no individual hits")


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        # Never output fixture tokens, request contents, raw DB rows or logs.
        code = str(exc) if isinstance(exc, RuntimeError) else type(exc).__name__
        print("GOATCOUNTER_SERVER_V27=FAIL stage=" + code)
        raise SystemExit(1) from None
