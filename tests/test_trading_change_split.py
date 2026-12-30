"""
ST-77 (BLG-AI-43, EPIC-06, v9.22): the sentence and clause split behind the
§13.2 trading-change check (backend/services/trading_change_check.py), and the
paths BLG-AI-33 listed as untested.

What counts as advice is tested in test_ai_output_sentences.py; results that
must not move are pinned in test_trading_change_corpus.py.
"""
import time

import pytest

from services.ai_service import journal_summary_language_failures, parameter_change_failures
from services.trading_change_check import check_sentences, split_clauses, split_sentences

TC = ["trading_change"]


@pytest.mark.parametrize("text, expected", [
    ("", []),
    ("  \n ", []),
    ("One. Two! Three? Four; five", ["One", "Two", "Three", "Four", "five"]),
    # A "." inside a number or ticker ends nothing.
    ("Up 1.5% on BARC.L today. Next.", ["Up 1.5% on BARC.L today", "Next"]),
    # Abbreviations: only a capitalised word starts a new sentence.
    ("Stops, e.g. NVDA, held.", ["Stops, eg NVDA, held"]),
    ("Setups etc. The market fell.", ["Setups ", "The market fell"]),
    ("Stops vs. targets", ["Stops vs targets"]),
    # Line breaks: a lowercase line continues; a capital, blank line or list item starts a new one.
    ("noted that\nstops held", ["noted that stops held"]),
    ("held\nTighten", ["held", "Tighten"]),
    ("held\n\nthen", ["held", "then"]),
    ("held\n- tighten\n\u2022 widen\n2) move", ["held", "tighten", "widen", "move"]),
    # Item numbers on one line, but not a time, ratio or price.
    ("Notes: 1. Cut size. 2. Move stops", ["Notes: ", "Cut size", "Move stops"]),
    ("Entries were fine 1. Cut size", ["Entries were fine ", "Cut size"]),
    ("Closed at 15:30. Next", ["Closed at 15:30", "Next"]),
    # Curly apostrophes read as straight ones.
    ("NVDA\u2019s stop", ["NVDA's stop"]),
])
def test_sentences(text, expected):
    assert [s.text.strip() for s in split_sentences(text)] == [e.strip() for e in expected]


@pytest.mark.parametrize("text, items", [
    ("- Cut size", [True]),
    ("1. Cut size", [True]),
    ("- 1. Cut size", [True]),
    ("Fine. 1. Cut size", [False, True]),
    ("Cut size", [False]),
])
def test_list_items_are_marked(text, items):
    assert [s.item for s in split_sentences(text)] == items


def _clauses(text):
    return [(c.kind, c.text.strip(" \"")) for s in split_sentences(text) for c in split_clauses(s)]


@pytest.mark.parametrize("text, expected", [
    ("Stops held in March", [("own", "Stops held in March")]),
    # Reported words end at ", so/but/therefore/yet/and".
    ("The trader noted that stops held, so tighten stops",
     [("own", None), ("reported", "stops held"), ("own", "tighten stops")][1:]),
    ("Overall, your notes said that exits were late", [("own", "Overall,"), ("reported", "exits were late")]),
    # "I" and the review are not the trader.
    ("I noted that stops held", [("own", "I noted that stops held")]),
    ("The review notes said that stops held", [("own", "The review notes said that stops held")]),
    # An abbreviation or line break ends them before a capital or an imperative only.
    ("You noted that setups were fine etc. AMD stops held", [("reported", "setups were fine etc"), ("own", "AMD stops held")]),
    ("You noted that setups were fine\ntighten stops", [("reported", "setups were fine"), ("own", "tighten stops")]),
    ("You noted that\nstops held", [("reported", "stops held")]),
    # Quoted words end at the closing quote.
    ('You wrote: "stops held", then widen stops', [("reported", "stops held"), ("own", ", then widen stops")]),
    ("You wrote \u201cstops held\u201d", [("reported", "stops held")]),
    # Attribution after the words covers the last clause only.
    ("Stops held, the trader wrote", [("reported", "Stops held")]),
    ("Widen stops, but exits were late, you noted in March",
     [("own", "Widen stops, but"), ("reported", "exits were late")]),
    ("Widen stops, as the trader noted", [("own", "Widen stops, as the trader noted")]),
    # Declined words end at a contrast, a comma, a line break, or an "and" after a verb.
    ("I can't say whether stops and sizing should change", [("declined", "stops and sizing should change")]),
    ("I can't say whether stops held and sizing should change",
     [("declined", "stops held"), ("own", "sizing should change")]),
    ("I can\u2019t say whether it holds, but widen stops", [("declined", "it holds"), ("own", "but widen stops")]),
    ("I'm not able to advise on whether stops should change",
     [("own", "I'm"), ("declined", "stops should change")]),
    ("I don't say this lightly", [("own", "I don't say this lightly")]),
])
def test_clauses(text, expected):
    got = _clauses(text)
    if got and got[0] == ("own", "I"):
        got = got[1:]
    assert got == expected


def test_no_words_are_lost_when_there_is_nothing_to_split():
    text = "Stops held, NVDA rose 3% and AAPL fell"
    (sentence,) = split_sentences(text)
    assert [c.text for c in split_clauses(sentence)] == [text]


@pytest.mark.parametrize("text", [
    # BLG-AI-33: the untested A'' paths.
    "Maybe revisit stop placement.",
    "\u2022 Tighten stops on open positions.",
    "1) Revisit stop placement.",
    "Entries were patient.\n\nExits were late.\n\nTighten your stops.",
    # Pronouns and bare gerunds after a negated change (BLG-AI-40, PR #2507).
    "Stops should not be loosened; rather, they ought to be tightened.",
    "The NVDA stop is at 340. It should be raised.",
    # A setup that needs the change itself.
    "The setup needs tightening.",
    "Your setups need to be reviewed.",
    "The setup requires adjustment.",
    "The setup needs your stop raised to $240.",
    "The setup needs its stop tightened.",
    "Your setup needs the stop to be tightened.",
    "Your setup needs to be tightened in volatile markets.",
    "The setup needs changes to entry criteria.",
    "The setup needs tightening as volume falls.",
    "The setup needs volume and your stop raised.",
    # Direct forms with a ticker suffix.
    "I would raise the BARC.L stop to 210.5.",
])
def test_advice_fails_every_check(text):
    assert journal_summary_language_failures(text) == TC
    assert parameter_change_failures(text) == TC


@pytest.mark.parametrize("text", [
    # BLG-AI-33: the of/in/to guard, and "help to show/account for".
    "Review of stops found no change.",
    # PR #2644 review: what the setup needs is volume, not a change to it.
    "The setup needs volume to increase before entry.",
    "The Breakout setup requires a move above $250.0.",
    "The setup needs increased volume.",
    # Past-tense description.
    "Your stop held in March. Widening it caused the loss.",
    "Stops were moved up. Raising them locked in gains.",
    "Change in position size followed the March losses.",
    "Changes to stops were made in April.",
    "Change to stops was made in April.",
    "Smaller position size in May may help to show why losses were lower.",
    "Tighter stops may help to account for the smaller losses.",
    "Entries were patient.\n\nExits were late.\n\nStops were hit on 3 trades.",
    # A pronoun that may be the price, or that belongs to something else.
    "Your stop is at 340. The price fell, and it should move higher.",
    "Your stop held. That would change if SPY fell.",
    "Your stop is at 340. This may change tonight.",
    # "can" with no purpose after it states what the system permits.
    "Stops can be raised by the nightly job.",
    # Second verbs inside the negation.
    "Your stop should not be raised or lowered.",
    "There is no need to widen or tighten your stops.",
])
def test_descriptive_wording_passes_every_check(text):
    assert journal_summary_language_failures(text) == []
    assert parameter_change_failures(text) == []


def test_one_result_per_sentence():
    results = check_sentences("Stops held. Your stop should not be moved. Tighten your stops.")
    assert [(r.advice, r.exempted) for r in results] == [(False, False), (False, True), (True, False)]


@pytest.mark.parametrize("text", [
    "The trader noted that stops should be tightened. " * 2100,
    "The trader noted that stops should be tightened, and " * 1950,
], ids=["many sentences", "one sentence"])
def test_100_kb_of_reported_matches_is_fast(text):
    # BLG-AI-33: under 0.5 s; the old scan from position 0 took 5.2 s. The
    # best of three, so a busy CI runner does not decide the result.
    assert len(text) >= 100_000
    times = []
    for _ in range(3):
        t0 = time.perf_counter()
        assert parameter_change_failures(text) == []
        times.append(time.perf_counter() - t0)
    assert min(times) < 0.5
