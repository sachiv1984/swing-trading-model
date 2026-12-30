#!/usr/bin/env python3
"""
Check that production refuses a request without the access token (ST-66,
BLG-OPS-243, v9.22).

Portfolio data is private only while Cloudflare Access, the Worker's own token
check and Render's edge secret hold (docs/ops/access_control_runbook.md). An
outage is loud; a layer switched off by a configuration change is silent. Once a
day this sends three requests with no token, no API key and no cookie:

  1. the site                          expects the Access sign-in
  2. a data endpoint through the site  expects the Access sign-in
  3. the same endpoint on Render       expects our 403 (the edge secret check)

A Telegram message is sent for any other answer below 500 (except 408, 425 and
429). Two of those mean that one lock is off while the next one holds, and the
message says so: our own JSON 403 from the site (Access is off, the Worker still
refuses), and a 401 from Render (the edge secret check is off, the API key still
protects the data). A 5xx, 408, 425 or 429, a timeout or a
connection error proves nothing either way, so it is retried and then fails the
run without claiming the data is open. So is a 403 that is not JSON: the Worker
and the API refuse in JSON, while Cloudflare's own block page is text or HTML.
Cloudflare blocks Python's default User-Agent that way before Access is reached
(seen 2026-12-30), which would look like a refusal on an open site.

Only the label and the status code are printed, never an address, a header or a
body. Redirects are not followed and bodies are not read.

Uses EDGE_APP_URL, EDGE_ACCESS_TEAM_DOMAIN and API_URL, and TELEGRAM_BOT_TOKEN and
TELEGRAM_CHAT_ID for the message.

--test-open-route  also checks GET /health on Render, which is open by design, as
                   if it had to refuse. That proves the alert works. The message
                   starts with TEST.
--dry-run          prints the message instead of sending it.

Exit 0: every request was refused. Exit 1: something answered (message sent), or
the check could not finish or the message was not sent, so the failed run is
itself the notice. With --test-open-route, exit 0 means that only the open route
was reported and the message went out.
"""
import argparse
import http.client
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from api_warm_up import warm_up  # noqa: E402
from telegram_notify import send_telegram  # noqa: E402

DATA_PATH = "/positions"
ATTEMPTS = 3
TIMEOUT_S = 60
RETRY_DELAY_S = 20
NO_VERDICT_STATUSES = (408, 425, 429)
USER_AGENT = "access-refusal-check"

SITE = "the site"
SITE_API = "the data endpoint through the site"
RENDER_API = "the data endpoint on Render"
OPEN_ROUTE = "the open health route (expected in this test)"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def _is_json(headers):
    return headers.get_content_type() == "application/json"


def fetch(url):
    """(status, Location host or None, JSON answer?) for one GET with no
    credentials."""
    opener = urllib.request.build_opener(_NoRedirect)
    try:
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with opener.open(request, timeout=TIMEOUT_S) as response:
            return response.status, None, _is_json(response.headers)
    except urllib.error.HTTPError as exc:
        with exc:
            target = urlsplit(exc.headers.get("Location") or "")
            host = target.hostname if target.scheme == "https" else None
            return exc.code, host, _is_json(exc.headers)


def verdict(status, location_host, is_json, team_domain=None):
    """'refused', 'answered' or 'unknown'. team_domain is given for the site's
    addresses only, where a redirect to the sign-in page is a refusal."""
    if status >= 500 or status in NO_VERDICT_STATUSES:
        return "unknown"
    if status == 403:
        if not is_json:
            return "unknown"
        # From the site it is the Worker's refusal: Access should have come first.
        return "answered" if team_domain else "refused"
    if team_domain and status in (302, 303, 307) and location_host == team_domain:
        return "refused"
    return "answered"


def probe(label, url, team_domain=None, get=fetch, sleep=time.sleep):
    """(verdict, status or None), retrying while there is no verdict."""
    status = None
    for attempt in range(1, ATTEMPTS + 1):
        try:
            status, host, is_json = get(url)
        except (OSError, http.client.HTTPException) as exc:
            status = None
            print(f"{label}: attempt {attempt}/{ATTEMPTS}, no answer ({type(exc).__name__})")
        else:
            result = verdict(status, host, is_json, team_domain)
            print(f"{label}: attempt {attempt}/{ATTEMPTS}, HTTP {status}, {result}")
            if result != "unknown":
                return result, status
        if attempt < ATTEMPTS:
            sleep(RETRY_DELAY_S)
    return "unknown", status


def build_message(answered, test=False):
    lines = [f"- {label}: HTTP {status}" for label, status in answered]
    render_lock_off = (RENDER_API, 401) in answered
    access_off = any(label in (SITE, SITE_API) and status == 403 for label, status in answered)
    if render_lock_off:
        lines.append("HTTP 401 from Render means the edge secret check is off. The API key still protects the data.")
    if access_off:
        lines.append("HTTP 403 from the site means Cloudflare Access is off. The Worker still refuses strangers.")
    still_refused = all((label, status) == (RENDER_API, 401) or (label in (SITE, SITE_API) and status == 403)
                        for label, status in answered)
    return "\n".join([
        ("TEST: " if test else "") + (
            "One of production's locks is off:" if still_refused
            else "Production did not refuse a request that had no access token:"),
        *lines,
        ("The data is still refused, but one lock fewer protects it." if still_refused
         else "Portfolio data may be open to anyone.") + " Follow docs/ops/access_control_runbook.md, section 6.1.",
    ])


def main(argv=None, get=fetch, sleep=time.sleep, wake=warm_up):
    parser = argparse.ArgumentParser(description="Check that production refuses a request without the access token")
    parser.add_argument("--test-open-route", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    names = ("EDGE_APP_URL", "EDGE_ACCESS_TEAM_DOMAIN", "API_URL")
    missing = [name for name in names if not os.environ.get(name, "").strip()]
    if missing:
        print(f"::error::Not set: {', '.join(missing)}. Nothing was checked.")
        return 1
    site, team_domain, api = (os.environ[name].strip().rstrip("/") for name in names)

    wake(api)
    probes = [(SITE, f"{site}/", team_domain),
              (SITE_API, f"{site}/api{DATA_PATH}", team_domain),
              (RENDER_API, f"{api}{DATA_PATH}", None)]
    if args.test_open_route:
        probes.append((OPEN_ROUTE, f"{api}/health", None))
    results = [(label, *probe(label, url, domain, get, sleep)) for label, url, domain in probes]

    answered = [(label, status) for label, result, status in results if result == "answered"]
    unknown = [label for label, result, _ in results if result == "unknown"]
    if unknown:
        print(f"::error::No usable answer from {', '.join(unknown)}, so this run does not show that it refuses.")
    if answered:
        # Only the open test route answered: a test. Anything else is a real alert.
        exposed = [a for a in answered if a[0] != OPEN_ROUTE]
        message = build_message(exposed or answered, test=not exposed)
        print(f"::{'error' if exposed else 'notice'}::" + message.replace("\n", "%0A"))
        if args.dry_run:
            print("Dry run: the message was not sent.")
        else:
            try:
                send_telegram(message)
            except RuntimeError as exc:
                print(f"::error::{exc}")
                return 1
    if args.test_open_route:
        return 0 if not unknown and [label for label, _ in answered] == [OPEN_ROUTE] else 1
    return 1 if answered or unknown else 0


if __name__ == "__main__":
    sys.exit(main())
