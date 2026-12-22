"""
ST-18/ST-19 (BLG-AI-30/BLG-AI-31), EPIC-03, v9.20 — pinned corpus for the
§13.2 trading-change check (journal summary, daily briefing, chat).

The check is one system of regexes and sentence-boundary rules: a change to
one form or boundary moves results the change never mentions (ruling A‴
needed two clarifications and four high review rounds; a differential sweep
against main found the rest). This test pins the result of every sentence in
a generated corpus (prefix x join x sentence) for both entry points, so any
future change shows its whole effect as a fixture diff.

To accept an intended change: run with REGENERATE_TRADING_CHANGE_CORPUS=1,
then review every changed line of the fixture against the governing ruling
before committing it.
"""
import itertools
import json
import os
from pathlib import Path

from services.ai_service import journal_summary_language_failures, parameter_change_failures

FIXTURE = Path(__file__).parent / "fixtures" / "trading_change_corpus.json"

PREFIXES = ["", "The trader noted that entries were fine", "The review concluded that entries were fine",
            "Your notes said that exits were late", "I noted that entries were fine", "Entries were fine"]
JOINS = [". ", "; ", ", so ", ", but ", ", and ", " e.g. ", " etc. ", "\n", "\n\n", "\n- ", ": 1. ", " vs. "]
SENTENCES = [
    "Tighten your stops.", "tighten stops.", "Consider tightening stops.", "consider tightening stops.",
    "Stops should be tightened.", "stops should be tightened.", "Perhaps cut position size.",
    "Cut position size.", "cut size on setups.", "Reduce NVDA position size.",
    "Review notes mention stop placement.", "Change was made to stops.",
    "Increase from 1% risk lifted position size.", "Stops were tightened in March.",
    "NVDA should move higher.", "The index might need a move higher.", "Lower stops led to fewer exits.",
    "Revisit setups.", "Move from a 10% stop to a 5% stop.",
    # PR review (2026-12-21): "from" + an -ed adjective; a numbered "Cut".
    "Move from a fixed stop to a trailing stop.", "Change from fixed stops to trailing stops.",
    "2. Cut position size.",
]


def _corpus():
    seen = set()
    for p, j, s in itertools.product(PREFIXES, JOINS, SENTENCES):
        text = (p + j + s) if p else s
        if text not in seen:
            seen.add(text)
            yield text


def _results():
    return {t: {"journal": "trading_change" in journal_summary_language_failures(t),
                "chat": parameter_change_failures(t, "POST /ai/chat", "response") == ["trading_change"]}
            for t in _corpus()}


def test_corpus_results_are_pinned():
    got = _results()
    if os.environ.get("REGENERATE_TRADING_CHANGE_CORPUS") == "1":
        FIXTURE.write_text(json.dumps(got, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    want = json.loads(FIXTURE.read_text())
    changed = {t: (want.get(t), got[t]) for t in got if want.get(t) != got[t]}
    assert not changed, f"{len(changed)} corpus results changed (pinned, then now): {list(changed.items())[:10]}"
    assert set(want) == set(got)
