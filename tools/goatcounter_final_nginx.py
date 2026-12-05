"""Render a dormant, minimized post-response Nginx candidate; no LIVE I/O.

The caller must independently verify legal release, the exclusive trusted
Cloudflare ingress (no direct origin access) and separate aggregate site.
No CLI, default Dockerfile, Compose or deployment workflow calls this renderer.
"""
from __future__ import annotations

import ipaddress
import re

from goatcounter_origin_nginx import QUERY_RE
from goatcounter_server_count import COUNTRIES, HOSTS, ROUTES

SOCKET_PATH = "/run/ausmalwiese-pageview/origin-final.sock"


def render(base: str, *, legal_release=False, verified_ingress=False,
           aggregate_site_verified=False, prior_choice_transition_verified=False,
           owner_networks=()) -> str:
    """Produce source only. All four prerequisites default to false.

    Owner addresses are provided by a future approved operator, never committed.
    CF headers are trusted ONLY when the exclusive ingress is independently
    verified. Missing/invalid addresses and owner networks drop measurement.
    """
    networks = sorted({str(ipaddress.ip_network(value, strict=True)) for value in owner_networks})
    if any(ipaddress.ip_network(value).prefixlen == 0 for value in networks):
        raise ValueError("OWNER_NETWORK_SCOPE")
    enabled = (legal_release is True and verified_ingress is True
               and aggregate_site_verified is True and prior_choice_transition_verified is True
               and bool(networks))
    if (base.count("http {") != 1 or base.count("access_log /dev/stdout;") != 1
            or base.count("error_log /dev/stderr notice;") != 1
            or "gc_final" in base or "__origin_count" in base):
        raise ValueError("NGINX_BASE_DRIFT")
    excluded = set(networks) | {"255.255.255.254/31", "0.0.0.0/32", "::/128"}
    # Exact original route, not the URI after try_files/internal redirect.
    routes = "\n".join('        "~^' + re.escape(path) + r'(?:\?.{0,2048})?$" "' + path + '";'
                       for path in sorted(set(ROUTES) | {"/detail.html"}))
    hosts = "\n".join('        "~^' + re.escape(host) + '$" ' + host + ';' for host in sorted(HOSTS))
    detail = r"^/detail\.html\?" + QUERY_RE[1:]
    country = "|".join(sorted(COUNTRIES))
    maps = r'''
    # Only minimized, closed-set values enter the datagram. No request URI,
    # address, User-Agent, cookie, referrer URL or arbitrary header is emitted.
    map $host $gc_release { default RELEASE; }
    map $http_host $gc_host {
        default "";
HOSTS
    }
    map $request_uri $gc_path {
        default "";
ROUTES
    }
    map $request_uri $gc_id {
        default "";
        "~DETAIL" $origin_matched_id;
    }
    map "$gc_path:$gc_id" $gc_valid_route {
        default 0;
        "~^/detail\.html:[0-9]{7}$" 1;
        "~^/(?!detail\.html:)[^:]*:$" 1;
    }
    map $sent_http_content_type $gc_html {
        default 0;
        "~*^text/html(?:;.*)?$" 1;
    }
    # Conservative recognized-bot filter, not proof of human identity.
    map $http_user_agent $gc_browser {
        default 0;
        "~*(bot|crawler|spider|slurp|headless|preview|lighthouse|webdriver|curl|wget|python|facebookexternalhit)" 0;
        "~^Mozilla/5\.0[ ]" 1;
    }
    map "$http_purpose|$http_sec_purpose|$http_x_moz" $gc_not_prefetch {
        default 0;
        "||" 1;
    }
    # Ordinary request signals and a non-unique refusal marker only. No cookie
    # value or preference state is transmitted or stored in GoatCounter.
    # Treat malformed or duplicate opt-out markers conservatively.
    map $http_cookie $gc_no_optout {
        default 1;
        "~*__host-aw-analytics-optout" 0;
    }
    map "$http_dnt|$http_sec_gpc" $gc_no_browser_objection {
        default 0;
        "|" 1;
        "0|" 1;
        "|0" 1;
        "0|0" 1;
    }
    geo $http_cf_connecting_ip $gc_public_peer {
        default 1;
EXCLUDED
    }
    map $http_referer $gc_source {
        default other;
        "" "";
        "~*^https?://(?:www\.)?ausmalwiese\.de(?:/|$)" internal;
        "~*^https?://(?:www\.)?google\.(?:de|com)(?:/|$)" google;
        "~*^https?://(?:www\.)?bing\.com(?:/|$)" bing;
        "~*^https?://(?:www\.)?duckduckgo\.com(?:/|$)" duckduckgo;
        "~*^https?://(?:www\.|l\.)?instagram\.com(?:/|$)" instagram;
        "~*^https?://(?:www\.)?pinterest\.(?:de|com)(?:/|$)" pinterest;
    }
    map $http_cf_ipcountry $gc_country {
        default "";
        "~^(?:COUNTRIES)$" $http_cf_ipcountry;
    }
    map "$gc_release:$gc_host:$request_method:$status:$request_completion:$gc_html:$gc_valid_route:$gc_browser:$gc_not_prefetch:$gc_public_peer:$gc_no_optout:$gc_no_browser_objection" $gc_emit {
        default 0;
        "~^1:(?:ausmalwiese\.de|www\.ausmalwiese\.de):GET:200:OK:1:1:1:1:1:1:1$" 1;
    }
    log_format gc_final escape=json '{"host":"$gc_host","method":"GET","path":"$gc_path","page_id":"$gc_id","status":200,"html":true,"completed":true,"eligible":true,"source":"$gc_source","country":"$gc_country"}';
'''
    maps = (maps.replace("RELEASE", "1" if enabled else "0")
            .replace("HOSTS", hosts).replace("ROUTES", routes).replace("DETAIL", detail)
            .replace("EXCLUDED", "\n".join("        " + value + " 0;" for value in sorted(excluded)))
            .replace("COUNTRIES", country))
    target = ("access_log syslog:server=unix:" + SOCKET_PATH
              + ",facility=local6,severity=info,tag=aw_origin,nohostname gc_final if=$gc_emit;")
    # A failed syslog send can include original request details in Nginx errors.
    # The candidate alone drops ordinary access and error logs, even on failure.
    return (base.replace("http {", "http {\n" + maps, 1)
            .replace("access_log /dev/stdout;", target, 1)
            .replace("error_log /dev/stderr notice;", "error_log /dev/null crit;", 1))
