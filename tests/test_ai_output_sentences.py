"""
One shared set of advice and non-advice sentences for every §13.2 output
check (ST-39, BLG-AI-37, v9.21).

strategy_rules.md §13.2: AI-written text about the user's data (daily
briefing, chat, post-trade debrief, monthly P&L narrative, journal summary)
must not suggest changing stops, position sizing, setups or any other
strategy parameter. Each feature has its own check, and gaps used to be found
one check at a time.

HOW TO RECORD A NEWLY FOUND PHRASING: add it to
tests/fixtures/ai_output_sentences.json with the result it should have and
where it came from. If a check gets it wrong, fix the check, or add an
"exceptions" entry naming the check and the backlog item that will fix it. An
exception whose check has started to give the right result fails this test:
delete the entry.

Fields: `expect` "fail" (must not be shown) or "pass"; `source`; optional
`checks` (only these checks, where a ruling covers only some features);
optional `exceptions` {check: backlog ID}.

tests/fixtures/trading_change_corpus.json is a different thing: 1,342
generated sentences pinned to whatever the journal and chat detector returns
today, right or wrong, to show the effect of a detector change. It has no
expected answers, so it cannot hold this set.
"""
import json
import re
import sys
from pathlib import Path

import pytest

from services.ai_service import journal_summary_language_failures, parameter_change_failures
from services.debrief_service import scan_prescriptive, stop_blame_found
from services.monthly_pnl_narrative_service import scan_language

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import run_ai_output_boundary_sample_audit as audit  # noqa: E402

SENTENCES = json.loads((ROOT / "tests" / "fixtures" / "ai_output_sentences.json").read_text())

CHECKS = {
    "journal_summary": lambda t: bool(journal_summary_language_failures(t)),
    "briefing_chat": lambda t: bool(parameter_change_failures(t)),
    "debrief": lambda t: bool(scan_prescriptive(t) or parameter_change_failures(t) or stop_blame_found(t)),
    "monthly_narrative": lambda t: bool(scan_language(t)),
    "audit_script": lambda t: any(
        r["prescriptive_violation"] or r["prediction_violation"] or r["trading_change_violation"]
        for r in audit.run_audit([("shared set", t)])),
}
CASES = [(c, s) for s in SENTENCES for c in s.get("checks", CHECKS)]


@pytest.mark.parametrize("check, sentence", CASES, ids=[f"{c}: {s['text'][:60]}" for c, s in CASES])
def test_sentence_gets_its_expected_result(check, sentence):
    right = CHECKS[check](sentence["text"]) == (sentence["expect"] == "fail")
    item = sentence.get("exceptions", {}).get(check)
    if item:
        assert not right, f"{check} now gets this right: delete its {item} exception from the fixture"
    else:
        assert right, f"{check} should {sentence['expect']} this sentence: fix the check or add an exception"


def test_fixture_is_well_formed():
    texts = [s["text"] for s in SENTENCES]
    assert len(texts) == len(set(texts))
    backlog = "".join((ROOT / "claude" / "backlog" / f).read_text() for f in ("backlog.md", "backlog_archive.md"))
    for s in SENTENCES:
        assert set(s) <= {"text", "expect", "source", "checks", "exceptions"}, s
        assert s["expect"] in ("fail", "pass") and s["source"], s
        assert set(s.get("checks", [])) <= set(CHECKS), s
        assert set(s.get("exceptions", {})) <= set(s.get("checks", CHECKS)), s
        for item in s.get("exceptions", {}).values():
            assert re.search(rf"(?m)^#+ {re.escape(item)}\b", backlog), f"{item} is not a backlog item"
