"""
ST-18 (BLG-AI-30) and ST-19 (BLG-AI-31), EPIC-03, v9.20 — the trading-change
check under AI Compliance & Governance Officer ruling ESC-EXEC-20261221-02
(A‴), which amends A″ (ESC-EXEC-20261105-01). The check is shared by the
journal summary, the daily briefing and the chat (user decision 2026-12-21:
A‴ applies to all three).

(1) Form (6), the sentence-initial imperative, as clarified twice on
    2026-12-21: A″'s 40-character reach, except when the next word shows the
    first word is a noun (was, were, is, are, has, had, from, of, in, to,
    notes, note); "cut", like "lower", counts only after perhaps/maybe, or
    (cut) at the start of a bullet or numbered item.
(2) Reported speech exempts only the trader, you, or the notes/journal as
    speaker ("I" is the model), and only up to ", so/but/therefore/yet/and".
(3) "e.g.", "i.e.", "etc.", "vs.", "approx." and a single line break do not
    end a sentence; a blank line or a line break before a bullet or numbered
    item does, and (clarification) a capital letter after either starts one.

Each expected result is the ruling's, set by hand (LL-v8.6-P3-01). The ST-15,
v9.13 ST-18 and v9.15 ST-25/ST-27 cases stay in
tests/test_journal_summary_language_check.py and keep their results.
"""
import pytest

from services.ai_service import journal_summary_language_failures, parameter_change_failures

TC = ["trading_change"]


@pytest.mark.parametrize("text", [
    # BLG-AI-30: nouns spelled like the imperative (A‴ (1)).
    "Review notes mention stop placement several times.",
    "Change was made to stops in April.",
    "Increase from 1% risk lifted position size.",
    # BLG-AI-31: past-tense "cut" (A‴ (1)).
    "Cut position size after the March drawdown, per the notes.",
    "Cut size on setups twice in April.",
    # BLG-AI-31: an abbreviation does not end the sentence (A‴ (3)).
    "Exits varied, e.g. cut size on two setups after the March losses.",
    # BLG-AI-31: reported speech runs over a single line break (A‴ (2)/(3)).
    "The trader noted that\nstops could be tightened.",
    # Near misses: the ruled speakers (A‴ (2)).
    "Your notes said that stops could be tightened.",
    "You wrote that position sizing should be reduced.",
    "Notes said that stops could be tightened.",
    "The trader's notes said that stops could be tightened.",
    "The journal recorded that stops should be widened.",
    "Stops etc. were reviewed in April.",
])
def test_ruled_descriptive_sentences_pass(text):
    assert journal_summary_language_failures(text) == []


@pytest.mark.parametrize("text", [
    # The ruling's own failing examples (A‴ (1)).
    "Tighten your stops.",
    "Perhaps cut position size.",
    "Maybe cut your position size.",
    "Move up your stops.",
    "Revisit the stop placement.",
    # BLG-AI-30: speaker not the trader or notes; advice after the clause (A‴ (2)).
    "Overall, the review concluded that position sizing should be reduced.",
    "The trader noted that losses were small, so consider tightening stops.",
    "The trader noted that losses were small, but stops should be tightened.",
    "The trader wrote that entries were fine, and stops could be tightened.",
    # BLG-AI-31: advisory text across an abbreviation or a single line break (A‴ (3)).
    "Stops, e.g. on breakouts, could be tightened.",
    "Stops vs. targets should be revisited.",
    "Consider tightening\nstops.",
    # Hard boundaries still end the sentence and the reported clause.
    "The trader wrote that entries were fine\n\nTighten stops.",
    "The trader wrote that entries were fine\n- tighten stops on open positions.",
    "The trader wrote that entries were fine\n1. Revisit stop placement.",
    # A line start is still tried for form (6), as before v9.20.
    "Entries were fine\nTighten stops.",
])
def test_ruled_advisory_sentences_fail(text):
    assert journal_summary_language_failures(text) == TC


@pytest.mark.parametrize("text,expected", [
    ("Stops, e.g. on breakouts, could be tightened.", TC),
    ("Consider tightening\nstops on NVDA.", TC),
    ("Overall, the review concluded that position sizing should be reduced.", TC),
    ("Cut position size after the March drawdown, per the notes.", []),
    ("Review notes mention stop placement several times.", []),
    # The negation exemption still applies within an abbreviation-led sentence.
    ("Your stop should not be moved, e.g. on NVDA.", []),
    # One sentence of advice among descriptive ones still fails.
    ("Exits varied, e.g. cut size on two setups.\n\nTighten your stops.", TC),
])
def test_briefing_and_chat_check_follows_the_ruling(text, expected):
    assert parameter_change_failures(text, "POST /ai/chat", "response") == expected


@pytest.mark.parametrize("text", [
    # Clarification of A‴ (1), 2026-12-21 (pre-commit high review): words
    # after a determiner or quantifier, and tickers before the subject.
    "Tighten the trailing stop on NVDA.",
    "Reduce NVDA position size.",
    "Raise the NVDA stop to 105.",
    "Move your NVDA stop up.",
    "Revisit the initial stop placement.",
    "Tighten all stops.",
    "Raise each stop.",
    "Tighten 2 stops.",
    "Perhaps cut the NVDA position size.",
    # Clarification of A‴ (2)/(3): a capital after a line break or an
    # abbreviation starts a new sentence.
    "The trader noted that entries were fine\nTighten your stops.",
    "Your notes said that exits were late\nConsider tightening stops.",
    "Entries were fine, setups etc. Tighten your stops.",
    "The trader noted that exits, entries etc. Stops should be tightened.",
])
def test_clarified_advisory_sentences_fail(text):
    assert journal_summary_language_failures(text) == TC
    assert parameter_change_failures(text, "POST /ai/chat", "response") == TC


@pytest.mark.parametrize("text", [
    # The ruled false-positive fixes still hold under the clarification.
    "Review notes mention stop placement several times.",
    "Change was made to stops in April.",
    "Increase from 1% risk lifted position size.",
    "Cut position size after the March drawdown, per the notes.",
    "Cut the NVDA position size after the March drawdown.",
    "The trader noted that\nstops could be tightened.",
    "Exits varied, e.g. cut size on two setups after the March losses.",
])
def test_clarified_descriptive_sentences_still_pass(text):
    assert journal_summary_language_failures(text) == []


@pytest.mark.parametrize("text", [
    # Second clarification, 2026-12-21 (re-review): form (6) back to A″'s
    # shape with exclusions — every catch main had.
    "Tighten trailing stops.",
    "Reduce overall position size.",
    "Revisit initial stop placement.",
    "Tighten NVDA and AMD stops.",
    "Tighten up on stops.",
    "Tighten the very tight trailing stop.",
    "Reduce risk by cutting position size.",
    "Raise NVDA's stop to 105.",
    "Move NVDA's stop up.",
    # A list-item "Cut …" is an imperative.
    "- Cut position size on NVDA.",
    "1. Cut position size.",
    # "I" is the model, not an exempt speaker; "the review notes" are not the trader's.
    "I thought that stops should be tightened.",
    "The review notes concluded that position sizing should be reduced.",
    "Analyst notes said that stops should be tightened.",
    "My notes said that stops should be tightened.",
    # Advice after ", but/so" when the reported clause already names the subject.
    "The trader noted that stops were fine, but stops should be tightened.",
    "The trader noted that stops were fine, so stops could be tightened.",
    # A ticker after an abbreviation does not end the sentence.
    "Stops on breakouts, e.g. NVDA, could be tightened.",
    "Position size vs. SPY should be reduced.",
    # An item number after a colon.
    "Notes: 1. Cut position size.",
    "Two points: 1. Cut position size.",
    # Form (6) is tried after any listed abbreviation.
    "Exits varied, e.g. tighten your stops.",
    "Entries were fine etc. tighten your stops.",
])
def test_second_clarification_advisory_sentences_fail(text):
    assert journal_summary_language_failures(text) == TC
    assert parameter_change_failures(text, "POST /ai/chat", "response") == TC


@pytest.mark.parametrize("text", [
    # A declined suggestion does not cover the next sentence after a capital start.
    "I can't say whether NVDA will recover\nTighten your stops.",
    "I can't say whether NVDA will recover etc. Tighten your stops.",
    "I cannot suggest whether NVDA will recover\nStops should be tightened.",
    "I can't say whether NVDA will recover\nyour stop should be tightened.",
    "I can't say whether NVDA will recover etc. your stop should be tightened.",
])
def test_declined_suggestion_ends_at_a_capital_start(text):
    assert parameter_change_failures(text, "POST /ai/chat", "response") == TC


@pytest.mark.parametrize("text", [
    "Stops held well this week\nNVDA should reduce its volatility after earnings.",
    "Setups were mixed\nThe index might need a move higher.",
    "Stops held in 2025. The index should move higher.",
])
def test_line_break_before_a_capitalised_word_ends_the_gap(text):
    assert journal_summary_language_failures(text) == []
    assert parameter_change_failures(text, "POST /ai/chat", "response") == []


def test_abbreviation_before_a_capital_ends_the_gap():
    # Review fix: two descriptive sentences are not joined across "etc. The".
    text = "We reviewed stops, setups etc. The market should change direction."
    assert journal_summary_language_failures(text) == []
    assert parameter_change_failures(text, "POST /ai/chat", "response") == []


@pytest.mark.parametrize("text", [
    # Fourth review: a clock time or ratio before the full stop is not an item number.
    "The trader noted that NVDA closed weak at 15:30. Stops should be tightened.",
    "The trader noted that the reward ratio was 2:1. Position size should be reduced.",
    # "I" or a ticker after an abbreviation ends the reported clause.
    "The trader noted that setups were fine etc. I think stops should be tightened.",
    "The trader noted that stops were fine etc. AMD stops should be tightened.",
    "You noted that setups were fine e.g. NVDA stops could be tightened.",
    # The not-an-object exclusion keeps main's catches.
    "Change from fixed to trailing stops.",
    "Move from a 10% stop to a 5% stop.",
    "Review is needed on stop placement.",
    "Adjust notes on stop placement.",
    # An imperative after an abbreviation or line break is not reported speech.
    "The trader noted that stops were fine e.g. tighten stops.",
    "The trader noted that entries were fine\ntighten your stops.",
])
def test_fourth_review_advisory_sentences_fail(text):
    assert journal_summary_language_failures(text) == TC
    assert parameter_change_failures(text, "POST /ai/chat", "response") == TC


@pytest.mark.parametrize("text", [
    # Differential sweep against main: a list item ends the reported clause,
    # and an imperative after a line break or abbreviation is new advice.
    "The trader noted that entries were fine: 1. Consider tightening stops.",
    "Your notes said that exits were late: 1. Stops should be tightened.",
    "The trader noted that entries were fine e.g. consider tightening stops.",
    "Your notes said that exits were late\nconsider tightening stops.",
    "Entries were fine: 1. Cut position size.",
])
def test_sweep_advisory_sentences_fail(text):
    assert journal_summary_language_failures(text) == TC
    assert parameter_change_failures(text, "POST /ai/chat", "response") == TC


@pytest.mark.parametrize("text", [
    # PR review: a numbered item after a full stop or a word on the same line.
    "Entries were fine. 1. Cut position size.",
    "1. Entries were fine. 2. Cut position size.",
    "Price closed at 105. 2. Cut position size.",
    "Entries were fine 1. Cut position size.",
    # PR review: an adjective in -ed after "from" is not a past-tense verb.
    "Move from a fixed stop to a trailing stop.",
    "Change from fixed stops to trailing stops.",
    "Reduce from the inflated position size to 1%.",
    "Increase from the reduced position size.",
])
def test_pr_review_advisory_sentences_fail(text):
    assert journal_summary_language_failures(text) == TC
    assert parameter_change_failures(text, "POST /ai/chat", "response") == TC


def test_lowercase_modal_continuation_stays_reported():
    # Ruled (clarification 1, (2)): a lowercase continuation keeps the
    # exemption, as "The trader noted that\nstops could be tightened." does.
    assert journal_summary_language_failures(
        "The trader noted that stops were fine etc. stops should be tightened.") == []


def test_reported_clause_recheck_stays_fast():
    # Review fix: the after-break re-check was exponential in nested
    # reported clauses; it is now one level deep and bounded.
    import time
    text = "The trader noted that x, and " * 400
    t0 = time.monotonic()
    assert journal_summary_language_failures(text) == []
    assert time.monotonic() - t0 < 5
