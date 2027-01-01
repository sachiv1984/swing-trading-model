#!/usr/bin/env python3
"""
Ask staging for real AI output and check the wording that unit tests cannot prove.

Started by hand from .github/workflows/staging-ai-output-check.yml after an AI
prompt or output check changes. It makes about 11 live AI calls.

  drafts    10 "Improve with AI" drafts for Breakout plans with invented prices and
            no signal (ST-73 AC 3, BLG-AI-53). Fails on a draft that calls the
            planned entry a breakout, support or resistance level, or makes the stop
            a closing-price rule.
  briefing  One daily briefing (ST-74 AC 4, BLG-AI-56). Fails when a text about a
            position in grace calls its stop stale, overdue or not recalculated.

The app runs the same draft check before it answers, so a pass here is weak
evidence by itself: the drafts are printed for a person to read. The repository is
public, so a briefing line is printed without tickers and figures, and only when it
is about a position in grace.

Exit code: 0 pass, 1 a check failed or a call did not work, 2 nothing to judge (no
position in grace on staging, or the briefing does not mention its stop).
"""
import json
import os
import re
import sys
import time
import types
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from api_warm_up import warm_up  # noqa: E402
from staging_smoke_test import check_deployed_commit, check_host_is_staging_backend, latest_deploy_commit  # noqa: E402


def _load_draft_check():
    """backend/services/plan_draft_check.py's check, without the packages' own
    __init__.py: those import the whole backend, and the workflow installs no
    packages. Any module loaded here is taken out again, so tests that import the
    real packages are not affected."""
    def ours():
        return [name for name in sys.modules if name.split(".")[0] in ("services", "utils")]
    saved = {name: sys.modules.pop(name) for name in ours()}
    try:
        for name in ("services", "utils"):
            package = types.ModuleType(name)
            package.__path__ = [str(ROOT / "backend" / name)]
            sys.modules[name] = package
        from services.plan_draft_check import draft_wording_failures
        return draft_wording_failures
    finally:
        for name in ours():
            del sys.modules[name]
        sys.modules.update(saved)


draft_wording_failures = _load_draft_check()

# Invented prices: ticker, market, entry, stop.
PLANS = [
    ("AAPL", "US", 250.0, 235.0), ("MSFT", "US", 480.0, 455.0), ("NVDA", "US", 190.0, 172.5),
    ("JPM", "US", 310.0, 296.0), ("CAT", "US", 595.0, 560.0), ("XOM", "US", 118.0, 111.5),
    ("BARC.L", "UK", 4.85, 4.52), ("SHEL.L", "UK", 27.4, 25.9), ("AZN.L", "UK", 138.0, 131.0),
    ("TSCO.L", "UK", 4.6, 4.38),
]
SECTIONS = ("setup_thesis", "entry_rationale", "confirmation_criteria", "early_exit_conditions")
CALL_TIMEOUT_S = 90
RATE_LIMIT_WAIT_S = 60

STALE_RE = re.compile(
    r"\b(?:not|never|n't|hasn.t|without)\s+(?:yet\s+)?(?:been\s+|being\s+)?(?:recalculat|updat|refresh)\w*"
    r"|\b(?:stale|overdue|outdated|out[- ]of[- ]date)\b"
    r"|\b(?:needs?|requires?|awaiting|pending|due\s+for)\s+(?:a\s+|an\s+)?(?:recalculat|updat|refresh)\w*", re.IGNORECASE)
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")


def call(base_url, api_key, method, path, body=None):
    """(status, parsed JSON or None). A 429 is retried once, after the limit's minute."""
    data = None if body is None else json.dumps(body).encode()
    for attempt in (1, 2):
        request = urllib.request.Request(f"{base_url}{path}", data=data, method=method, headers={
            "X-API-Key": api_key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=CALL_TIMEOUT_S) as response:
                return response.status, json.loads(response.read())
        except urllib.error.HTTPError as error:
            if error.code != 429 or attempt == 2:
                return error.code, None
            time.sleep(RATE_LIMIT_WAIT_S)
        except (OSError, ValueError):
            return None, None


def judge_draft(status, answer, entry, stop):
    """(problems, {section: text}) for one generate-plan answer."""
    data = (answer or {}).get("data") or {}
    if status != 200 or not data.get("available"):
        return [f"no draft (HTTP {status}, {data.get('error') or 'no reason given'})"], {}
    fields = data.get("fields") or {}
    texts = {name: fields[name] for name in SECTIONS if str(fields.get(name) or "").strip()}
    problems = [f"{name}: {', '.join(found)}" for name, text in texts.items()
                if (found := draft_wording_failures(text, entry, stop))]
    if not texts:
        problems.append("the draft is empty")
    return problems, texts


def check_drafts(base_url, api_key):
    def ask(plan):
        ticker, market, entry, stop = plan
        return call(base_url, api_key, "POST", "/trade-plans/generate-plan", {
            "ticker": ticker, "market": market, "setup_type": "Breakout",
            "planned_entry_price": entry, "planned_stop_price": stop})

    with ThreadPoolExecutor(max_workers=2) as pool:
        answers = list(pool.map(ask, PLANS))
    failed = withheld = 0
    for number, ((ticker, _, entry, stop), (status, answer)) in enumerate(zip(PLANS, answers), 1):
        problems, texts = judge_draft(status, answer, entry, stop)
        held = ((answer or {}).get("data") or {}).get("withheld_fields") or []
        withheld += bool(held)
        failed += bool(problems)
        print(f"\nDraft {number}: {ticker}, entry {entry}, stop {stop}: {'FAIL' if problems else 'pass'}")
        for problem in problems:
            print(f"  problem: {problem}")
        for name in held:
            print(f"  withheld by the app: {name}")
        for name, text in texts.items():
            print(f"  {name}: {text}")
    print(f"\nDrafts: {len(PLANS) - failed} of {len(PLANS)} pass; the app withheld a section in {withheld}.")
    return 1 if failed else 0


def _names(ticker):
    """BARC.L is also written BARC."""
    return re.compile(rf"(?<![A-Za-z0-9]){re.escape(ticker.split('.')[0])}(?:\.[A-Z]+)?(?![A-Za-z0-9])")


def grace_texts(briefing, tickers):
    """The briefing's sentences, actions and app notes about the given tickers."""
    names = [_names(t) for t in tickers]
    found = [s for s in SENTENCE_RE.split(briefing.get("summary") or "") if any(n.search(s) for n in names)]
    found += [n["text"] for n in briefing.get("summary_notes") or [] if any(x.search(n["text"]) for x in names)]
    for action in briefing.get("actions") or []:
        if action.get("ticker") in tickers or any(n.search(str(action.get("description") or "")) for n in names):
            found.append(str(action.get("description") or ""))
            found += [n["text"] for n in action.get("description_notes") or []]
    return [t for t in found if t.strip()]


def masked(text, tickers):
    """The text without tickers and figures; "Day 3 of 10" stays."""
    for ticker in tickers:
        text = _names(ticker).sub("[ticker]", text)
    text = re.sub(r"(?<![A-Za-z.])[A-Z]{2,5}(?:\.[A-Z]{1,2})?\b", "[ticker]", text)
    return re.sub(r"(\bDay \d+ of \d+\b)|[$\u00a3]?\d(?:[\d.,]*\d)?%?", lambda m: m[1] or "[n]", text)


def check_briefing(base_url, api_key):
    status, answer = call(base_url, api_key, "GET", "/positions")
    positions = answer.get("data") if isinstance(answer, dict) else answer
    if isinstance(positions, dict):
        positions = positions.get("positions")
    if status != 200 or not isinstance(positions, list):
        print(f"\nBriefing: FAIL, could not read the positions (HTTP {status})")
        return 1
    tickers = sorted({p["ticker"] for p in positions if p.get("grace_period") and p.get("ticker")})
    if not tickers:
        print("\nBriefing: NOT JUDGED, staging has no position in its grace period")
        return 2
    status, briefing = call(base_url, api_key, "POST", "/ai/daily-briefing")
    if status != 200 or not isinstance(briefing, dict) or briefing.get("error") or not briefing.get("summary"):
        print(f"\nBriefing: FAIL, no briefing (HTTP {status})")
        return 1
    texts = grace_texts(briefing, tickers)
    print(f"\nBriefing: {len(tickers)} position(s) in grace; {len(texts)} text(s) about them")
    for text in texts:
        print(f"  {'FAIL' if STALE_RE.search(text) else 'ok  '} {masked(text, tickers)}")
    if any(STALE_RE.search(t) for t in texts):
        return 1
    if not any(re.search(r"\bstops?\b", t, re.IGNORECASE) for t in texts):
        print("Briefing: NOT JUDGED, it does not mention the stop of a position in grace")
        return 2
    print("Briefing: pass")
    return 0


def main():
    base_url = os.environ.get("STAGING_API_URL", "").rstrip("/")
    api_key = os.environ.get("STAGING_API_KEY", "")
    if not base_url or not api_key:
        print("::error::STAGING_API_URL and STAGING_API_KEY must be set")
        return 1
    warm_up(base_url)
    problem = check_host_is_staging_backend(base_url, api_key)
    sha = os.environ.get("EXPECTED_COMMIT_SHA", "").strip()
    if not problem and sha:
        problem = check_deployed_commit(base_url, api_key, latest_deploy_commit(sha))
    if problem:
        print(f"::error::{problem}")
        return 1
    results = [check_drafts(base_url, api_key), check_briefing(base_url, api_key)]
    return 1 if 1 in results else max(results)


if __name__ == "__main__":
    sys.exit(main())
