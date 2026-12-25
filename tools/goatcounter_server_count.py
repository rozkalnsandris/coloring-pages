"""Minimized server-side GoatCounter count contract (not connected to LIVE).

The future trusted origin caller must establish the actual response status,
bot/prefetch/owner exclusion, legal release and isolated aggregate site settings.
This module accepts no IP, user-agent, cookie, identity or arbitrary header map.
It does not start a listener, read credentials, read logs or alter consent.
"""
from __future__ import annotations

import json
import re
from collections.abc import Callable
from dataclasses import dataclass

from goatcounter_origin_contract import eligible_id
from goatcounter_pageview_contract import published_page_ids

COUNT_ENDPOINT = "/api/v0/count"
HOSTS = frozenset({"ausmalwiese.de", "www.ausmalwiese.de"})
ROUTE_PREFIX = "/origin-request"
ROUTES = {
    "/": "/home",
    "/index.html": "/home",
    "/kita": "/kita",
    "/kita/herbst": "/kita/herbst",
    **{"/" + name: "/" + name for name in (
        "tiere", "fahrzeuge", "alphabet", "lernen", "figuren",
        "jahreszeiten", "essen-natur", "herbst")},
    "/en/": "/en/",
    "/en/index.html": "/en/",
    "/en/preschool": "/en/preschool",
    "/en/preschool/autumn": "/en/preschool/autumn",
    **{"/en/" + name: "/en/" + name for name in (
        "animals", "vehicles", "alphabet", "learning", "characters",
        "seasons", "food-and-nature", "autumn")},
}
# Coarse, trusted acquisition labels only. No raw referring URL/domain.
SOURCES = {
    "google": "Google", "bing": "Bing", "duckduckgo": "DuckDuckGo",
    "instagram": "Instagram", "instagram-profile": "Instagram profile",
    "instagram-story": "Instagram story", "instagram-reel": "Instagram reel",
    "pinterest": "Pinterest", "internal": "Internal", "other": "Other",
}
# ISO 3166-1 alpha-2, supplied by a trusted country classifier; no IP lookup here.
COUNTRIES = frozenset((
    "AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ "
    "BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY BZ "
    "CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ "
    "DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR "
    "GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY "
    "HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP "
    "KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY "
    "MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ "
    "NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY "
    "QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ "
    "TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ "
    "VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW").split())


@dataclass(frozen=True)
class OriginRequest:
    """Only trusted delivery metadata; raw query is used solely for detail ID."""
    host: str
    method: str
    path: str
    status: int
    content_type: str
    eligible: bool  # caller has excluded bots, prefetch, owner and admin traffic
    query: str = ""
    source: str = ""  # trusted bounded classifier output
    country: str = ""  # trusted coarse classifier output


def count_body(request: OriginRequest, catalog: object) -> bytes | None:
    """Build exactly one aggregate request, or drop it without any I/O.

    Only delivered HTTP 200 HTML responses qualify; redirects, 304, asset
    requests and unsuccessful responses do not. This measures origin delivery,
    not rendered pages, all traffic, sessions or unique people.
    """
    if (request.eligible is not True or request.host not in HOSTS
            or request.method != "GET" or request.status != 200
            or request.content_type.partition(";")[0].strip().lower() != "text/html"):
        return None
    if len(request.query) > 2048:
        return None
    if request.path == "/detail.html":
        page_id = eligible_id(request.method, request.path, request.query)
        if page_id is None:
            return None
        try:
            if page_id not in published_page_ids(catalog):
                return None
        except ValueError:
            return None
        path = "/ausmalbild/" + page_id
    else:
        path = ROUTES.get(request.path)
        if path is None:
            return None
    hit = {"path": ROUTE_PREFIX + path}
    if request.source:
        if request.source not in SOURCES:
            return None
        hit["ref"] = SOURCES[request.source]
    if request.country:
        if request.country not in COUNTRIES:
            return None
        hit["location"] = request.country
    # In v2.7.0 no_sessions permits omitted session inputs, but does NOT
    # disable site session collection. The isolated site must be configured
    # with sessions, individual hits and UA/device collection off beforehand.
    return json.dumps({"no_sessions": True, "hits": [hit]},
                      ensure_ascii=True, separators=(",", ":")).encode("ascii")


def submit_once(request: OriginRequest, catalog: object,
                transport: Callable[[str, bytes], int], *,
                legal_release: bool = False,
                isolated_aggregate_site_verified: bool = False) -> str:
    """Invoke an existing trusted private API transport at most once.

    The caller owns authentication, deadline, redirect rejection and network
    isolation. Only a fixed endpoint and minimized body are supplied. The
    flags are prerequisites, not an authorization mechanism. Nothing calls
    this function in the deployed application. Never retry ambiguous delivery.
    """
    if legal_release is not True or isolated_aggregate_site_verified is not True:
        return "DISABLED"
    body = count_body(request, catalog)
    if body is None:
        return "DROPPED"
    try:
        status = transport(COUNT_ENDPOINT, body)
    except Exception:
        return "DELIVERY_UNKNOWN"
    return "ACCEPTED" if type(status) is int and status == 202 else "DELIVERY_UNKNOWN"
