"""
AI Service

Provides journal summarisation, daily briefing, and chat advisory via Anthropic.
AI output is display-only — must NOT be used in any signal, scoring,
or recommendation pipeline. SRB-v1.7 CONDITIONALLY COMPLIANT.

Contract: docs/specs/api_contracts/ai_endpoints.md v1.31

Post-generation stop-time check (ST-04, BLG-AI-10, v9.12; AI Compliance &
Governance Officer ruling, ESC-EXEC-20261013-01): when a briefing or chat
response cites a position's stop without its recalculation time, code
returns "<TICKER> <_stop_recalculated_label()>." as a note beside that
field. This is a deterministic, code-authored addition built only from
the context the model was given: model text is never edited, reordered or
removed, and the boundary-sample hook receives the raw model output.
Every miss is logged and counted in claude_audit_log.compliance_check_result.

Summary ticker check (ST-17, BLG-AI-16, v9.13; ruling ESC-EXEC-20261027-02):
a ticker named in the briefing summary that is outside the context gets a
code-written caveat the same way, logged and counted.

§13.2 parameter-change check (ST-39, BLG-AI-29, v9.18; ruling
ESC-EXEC-20261120-01): briefing summary, action descriptions and chat
answers that suggest changing stops, sizing or setups are regenerated once,
then withheld; logged and counted the same way. Code-written text is returned
in *_notes fields, never inside model text (ST-08, BLG-UX-07, v9.21).
"""

import hashlib
import logging
import os
import json
import re
import time
import anthropic
from datetime import datetime, timezone
from typing import Optional

from fastapi import HTTPException

from strategy_parameters import GRACE_PERIOD_DAYS
from utils.calculations import live_holding_days
from utils.ai_sampling import sample_ai_output
from ai_models import CLAUDE_HAIKU_4_5, CLAUDE_SONNET_4_6
from utils.upstream_call import anthropic_retryable_exceptions, bounded_upstream_call, get_timeout

logger = logging.getLogger(__name__)

# ST-13 (BLG-BE-122, EPIC-03, v9.6): this module's 3 Anthropic call sites
# (summarise_journal_notes, generate_daily_briefing, ai_chat) previously
# each made a single, unretried anthropic.Anthropic().messages.create()
# call with no explicit timeout (SDK default). _create_message() below
# centralises the fix -- same retry budget and exception set already
# proven safe in services/gemini_service.py and services/debrief_service.py
# (BLG-BE-89, v8.7), reused here via utils.upstream_call rather than
# re-derived a third time.
_RETRYABLE_ANTHROPIC_EXCEPTIONS = anthropic_retryable_exceptions()


@bounded_upstream_call("anthropic", retryable_exceptions=_RETRYABLE_ANTHROPIC_EXCEPTIONS)
def _create_message(api_key: str, **create_kwargs):
    """Shared, retried Anthropic messages.create() call. Each call site's
    own existing broad try/except still wraps this and returns its
    graceful-degradation response once retries are exhausted -- unchanged
    behaviour there; this only adds bounded retry + an explicit timeout
    underneath it."""
    client = anthropic.Anthropic(api_key=api_key, timeout=get_timeout("anthropic"))
    return client.messages.create(**create_kwargs)


MODEL_VERSION = CLAUDE_HAIKU_4_5
MODEL_BRIEFING = CLAUDE_SONNET_4_6

# Prompt template versions, logged to claude_audit_log and pinned by
# tests/fixtures/ai_prompt_template_golden_fixtures.json. Bump the matching
# constant whenever that system_prompt's text changes.
# Briefing v1.1 (ST-07, BLG-AI-09, v9.11): states advisory-only / no
# execution and frames actions as recommendations.
# Briefing v1.2 / chat v1.1 (ST-08, BLG-BE-141, v9.11): each quoted stop
# carries its recalculation time, and the model is told to state it.
# Briefing v1.3 (ST-02 + ST-03, BLG-AI-11/12, v9.12, one combined bump):
# actions may name only tickers from the snapshot; the context labels
# available cash and starting capital separately.
# Chat v1.2 (ST-19, BLG-AI-14, v9.13): the chat context labels cash the same way.
# Briefing v1.4 / chat v1.3 (ST-39, BLG-AI-29, v9.18): both prompts say not to
# suggest changing stops, position sizing, setups or any other strategy setting.
# Briefing v1.5 / chat v1.4 (ST-15, BLG-AI-42, v9.20): each position's price
# and stop carry the market's own symbol ($ for US), not "£"; the chat also
# gets the market regime and a labelled risk-off flag in place of "risk_off=".
BRIEFING_PROMPT_VERSION = "v1.5"
CHAT_PROMPT_VERSION = "v1.4"
# Journal summary v1.0 (ST-06, BLG-OPS-183, v9.12): first recorded version of
# the existing, unchanged prompt, now that its calls are logged to
# claude_audit_log.
# Journal summary v1.1 (ST-18, BLG-AI-15, v9.13): the prompt says not to
# suggest changing stops, position sizing or setups.
JOURNAL_SUMMARY_PROMPT_VERSION = "v1.1"
# Haiku 4.5 list pricing, the same rates as gemini_service.CLAUDE_COST_PER_*_TOKEN.
_HAIKU_COST_PER_INPUT_TOKEN = 1.00 / 1_000_000
_HAIKU_COST_PER_OUTPUT_TOKEN = 5.00 / 1_000_000

# BLG-SEC-01: context_opts.ticker is interpolated into the ai_chat() system prompt.
# Reject anything outside this charset (in particular \n / \r, which could otherwise
# forge additional system-prompt lines) before it reaches the prompt.
_CONTEXT_TICKER_PATTERN = re.compile(r'[A-Z0-9.:/-]{1,20}')


def _prompt_hash(system_prompt: str, user_message: str) -> str:
    """ST-06 (BLG-AI-08, v9.11): SHA-256 of the system prompt plus the user
    message, first 16 hex characters. Non-reversible, the same form as
    gemini_audit_log.input_hash (claude_api_log_hygiene_policy.md §3.2)."""
    return hashlib.sha256(f"{system_prompt}\n{user_message}".encode()).hexdigest()[:16]


def _audit_failed_model_call(create_claude_audit_entry, endpoint: str, prompt_version: str,
                             prompt_hash: str, t0: float, result: str = "model_call_failed") -> None:
    """ST-06 (BLG-AI-08, v9.11): a model call that fails after retries still
    writes an audit row, marked compliance_check_result='model_call_failed'.
    ST-39 (v9.18): a failed §13.2 regeneration is the terminal row of a
    withheld output and is marked 'fail_fallback:model_call_failed', the
    monthly narrative's convention, so counting fail_fallback rows counts
    every withheld output. Never raises: the endpoint's own fallback path continues."""
    try:
        create_claude_audit_entry(
            endpoint=endpoint,
            model_id=MODEL_BRIEFING,
            prompt_version=prompt_version,
            compliance_check_result=result,
            latency_ms=int((time.time() - t0) * 1000),
            prompt_hash=prompt_hash,
        )
    except Exception:
        logger.warning("failed-call audit row not written for %s", endpoint, exc_info=True)


def _as_utc(ts: datetime) -> datetime:
    """ST-20 (BLG-BE-165, v9.14): stop_calculated_at is TIMESTAMPTZ and
    psycopg returns it in the session's timezone. Convert an aware value to
    UTC; treat a naive value as UTC."""
    if ts.tzinfo is None:
        return ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc)


def _stop_recalculated_label(position: dict) -> str:
    """ST-08 (BLG-BE-141, v9.11): when the quoted stop was last recalculated
    (`positions.stop_calculated_at`, DS-22). NULL means the stop has not
    been recalculated since entry (for example, during the grace period)."""
    ts = position.get("stop_calculated_at")
    if not ts:
        return "stop not recalculated since entry"
    if isinstance(ts, str):
        try:
            ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except ValueError:
            return f"stop last recalculated {ts}"
    return f"stop last recalculated {_as_utc(ts).strftime('%Y-%m-%d %H:%M')} UTC"



def _normalise_ticker(ticker) -> Optional[str]:
    """ST-15 (BLG-AI-17, v9.13): upper case with a trailing ".L" removed, so a
    UK ticker matches with or without its suffix (as the trade-plan lookup in
    database.py already does). None for a non-string or empty ticker."""
    if not isinstance(ticker, str):
        return None
    t = ticker.strip().upper()
    if t.endswith(".L"):
        t = t[:-2]
    return t or None


def _filter_actions_to_context(actions, allowed_tickers: set) -> list:
    """ST-02 (BLG-AI-11, v9.12): keep only briefing actions whose ticker is a
    held position or one of the signals given to the model. The model once
    returned ENTER for the placeholder ticker NEW_SIGNAL. Dropped actions are
    logged (ticker and type only). Both sides are normalised (ST-15), so
    `VOD` matches a held `VOD.L` and the reverse."""
    if not isinstance(actions, list):
        return []
    allowed = {_normalise_ticker(t) for t in allowed_tickers} - {None}
    kept = []
    for action in actions:
        ticker = action.get("ticker") if isinstance(action, dict) else None
        if _normalise_ticker(ticker) in allowed:
            kept.append(action)
        else:
            logger.warning(
                "daily briefing: dropped action naming a ticker outside the context "
                "(type=%s, ticker=%r, prompt_version=%s)",
                action.get("type") if isinstance(action, dict) else None,
                ticker, BRIEFING_PROMPT_VERSION,
            )
    return kept


def _briefing_cash_line(portfolio: dict, position_count: int) -> str:
    """ST-03 (BLG-AI-12, v9.12): "cash £X of £Y" read as a target cash level
    (on staging, "£15,006 against a £0 target"). Label each figure, and omit
    starting capital when it is 0 or missing."""
    line = f"Portfolio: {position_count} open positions, available cash £{portfolio.get('cash', 0) or 0:,.0f}"
    initial_cash = portfolio.get("initial_cash") or 0
    if initial_cash > 0:
        line += f"; starting capital £{initial_cash:,.0f}"
    return line


# ─── ST-04 (BLG-AI-10, v9.12): post-generation stop-time check ─────────────
_STOP_WORD_RE = re.compile(r"\bstops?\b", re.IGNORECASE)
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n")
_NOT_RECALCULATED_RE = re.compile(r"not recalculated since entry", re.IGNORECASE)


def _stop_time_date(position: dict) -> Optional[str]:
    """`stop_calculated_at` as YYYY-MM-DD, or None when it is NULL/unparseable."""
    ts = position.get("stop_calculated_at")
    if not ts:
        return None
    if isinstance(ts, str):
        try:
            ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except ValueError:
            return None
    return _as_utc(ts).strftime("%Y-%m-%d")


def _ticker_in(ticker: str, sentence: str) -> bool:
    """Whole-word match of the ticker's normalised form, with or without a
    ".L" suffix (ST-15): a held `VOD.L` is cited by "VOD" and the reverse."""
    bare = _normalise_ticker(ticker)
    if not bare:
        return False
    return re.search(rf"(?<![A-Za-z0-9.]){re.escape(bare)}(?:\.L)?(?![A-Za-z0-9])", sentence) is not None


def _stop_time_present(text: str, position: dict) -> bool:
    date = _stop_time_date(position)
    if date:
        return date in text
    raw = position.get("stop_calculated_at")
    if isinstance(raw, str) and raw:
        # Unparseable timestamp: the label quotes it raw, so look for it raw.
        return raw in text
    return _NOT_RECALCULATED_RE.search(text) is not None


def _app_note(kind: str, text: str) -> dict:
    """One code-written note, returned beside the model text it belongs to and
    never inside it (ST-08, BLG-UX-07, v9.21; ai_endpoints.md §App-written
    notes). kind: stop_time, ticker_outside_context or withheld."""
    return {"kind": kind, "text": text}


def _missing_stop_time_notes(text, positions: list, endpoint: str, field: str,
                             prompt_version: str, own_ticker: Optional[str] = None,
                             focus_ticker: Optional[str] = None):
    """Return (notes, outcome) for one response field. outcome is None (no
    miss), "appended" or "unattributed". Per the ESC-EXEC-20261013-01 ruling:
    a sentence containing the word "stop" or "stops" cites a stop; it is attributed to every
    open-position ticker it names (whole word), plus `own_ticker` for an
    action. Tickers are compared in normalised form (ST-15: upper case, ".L"
    folded). For chat, `focus_ticker` (context.ticker) takes a stop sentence
    that names no held ticker, if it is itself held (ST-16, BLG-AI-18; ruling
    ESC-EXEC-20261027-01 (B)); a sentence naming a held ticker is attributed
    only to the tickers it names. A sentence naming any other ticker-like
    token is not given to the focus ticker (ST-17, BLG-AI-22, v9.14;
    condition 3 as amended by ESC-EXEC-20261030-03). A cited position whose stop_calculated_at date (or "not
    recalculated since entry", when NULL) appears nowhere in the field gets
    its label in a stop_time note. Fails open."""
    if not isinstance(text, str) or not text:
        return [], None
    try:
        by_ticker, by_normalised = {}, {}
        for p in positions or []:
            t = p.get("ticker")
            n = _normalise_ticker(t)
            if n and n not in by_normalised:
                by_ticker[t] = p
                by_normalised[n] = t
        own = by_normalised.get(_normalise_ticker(own_ticker))
        focus = by_normalised.get(_normalise_ticker(focus_ticker))
        missing, via_focus, unattributed = [], set(), False
        for sentence in _SENTENCE_SPLIT_RE.split(text):
            if not _STOP_WORD_RE.search(sentence):
                continue
            cited = [t for t in by_ticker if _ticker_in(t, sentence)]
            if own and own not in cited:
                cited.append(own)
            if not cited and focus and not _names_other_ticker(sentence, focus):
                cited.append(focus)
                if focus not in missing and not _stop_time_present(text, by_ticker[focus]):
                    via_focus.add(focus)
            if not cited:
                unattributed = True
            for t in cited:
                if t not in missing and not _stop_time_present(text, by_ticker[t]):
                    missing.append(t)
        for t in missing:
            logger.warning("stop-time check: endpoint=%s field=%s ticker=%s action=appended prompt_version=%s%s",
                           endpoint, field, t, prompt_version, " attribution=focus" if t in via_focus else "")
        if unattributed:
            logger.warning("stop-time check: endpoint=%s field=%s ticker=unattributed action=unattributed_no_append "
                           "prompt_version=%s", endpoint, field, prompt_version)
        if missing:
            return [_app_note("stop_time", f"{t} {_stop_recalculated_label(by_ticker[t])}.")
                    for t in missing], "appended"
        return [], "unattributed" if unattributed else None
    except Exception:
        logger.error("stop-time check failed for %s %s; response returned unchanged", endpoint, field, exc_info=True)
        return [], "error"


def _stop_time_check_result(outcomes) -> str:
    """claude_audit_log.compliance_check_result for one briefing/chat call."""
    outcomes = set(outcomes)
    if "appended" in outcomes:
        return "stop_time_missing_appended"
    if "unattributed" in outcomes:
        return "stop_time_missing_unattributed"
    if "error" in outcomes:
        return "stop_time_check_error"
    return "pass"


def _check_briefing_stop_times(summary, actions: list, positions: list):
    """Run the stop-time check on the briefing summary and each action
    description. Returns (summary_notes, actions, compliance_check_result);
    each action gains description_notes."""
    endpoint = "POST /ai/daily-briefing"
    summary_notes, outcome = _missing_stop_time_notes(summary, positions, endpoint, "summary",
                                                      BRIEFING_PROMPT_VERSION)
    outcomes = [outcome]
    checked = []
    for i, action in enumerate(actions):
        if isinstance(action, dict):
            notes, outcome = _missing_stop_time_notes(
                action.get("description"), positions, endpoint, f"actions[{i}].description",
                BRIEFING_PROMPT_VERSION, own_ticker=action.get("ticker"))
            outcomes.append(outcome)
            action = {**action, "description_notes": notes}
        checked.append(action)
    return summary_notes, checked, _stop_time_check_result(outcomes)


# ─── ST-17 (BLG-AI-16, v9.13): briefing summary tickers outside the context ─
# AI Compliance & Governance Officer ruling ESC-EXEC-20261027-02 (B): a
# ticker-like token in the raw summary that is not an open position or a
# context signal (ST-15 normalised), does not appear in the context sent to
# the model, and is not a known non-ticker word gets a code-written caveat
# note (after any stop-time notes). Logged and
# counted; model text is never edited; fails open.
_TICKER_TOKEN_RE = re.compile(r"(?<![A-Za-z0-9_.&$£])[A-Z][A-Z0-9_]{1,14}(?:\.[A-Z]{1,2})?(?![A-Za-z0-9_&])")
# ST-16 (BLG-AI-21, v9.14): indicator, earnings, macro and exchange
# acronyms added; the ruling's list is a minimum ("at least").
_NON_TICKER_WORDS = frozenset({
    "UK", "US", "USD", "GBP", "GBX", "EXIT", "ENTER", "MONITOR", "HOLD", "ATR", "ETF", "AI", "UTC",
    "SPY", "FTSE", "RISK", "OFF", "STOP", "BREACH", "OK", "YTD",
    "RSI", "MACD", "EMA", "SMA", "VWAP", "EPS", "PE", "IPO", "CEO", "CFO",
    "GDP", "CPI", "PPI", "PMI", "FOMC", "FED", "ECB", "BOE", "NB", "NYSE", "LSE", "NASDAQ",
    # ST-26 (BLG-AI-25, v9.15): time, chat and abbreviation words seen in chat
    # replies, which the ST-17 focus rule shares; still within the minimum list.
    "EOD", "EOW", "EOM", "IMO", "IMHO", "FYI", "NOTE", "TBD", "ASAP",
    "Q1", "Q2", "Q3", "Q4", "FY", "YOY", "VIX", "GMT", "BST",
})

# ST-20 (BLG-AI-28, v9.16; AI Compliance & Governance Officer ruling
# ESC-EXEC-20261110-01, option (A)): PM, MA and ON are also scan-universe tickers
# (Philip Morris, Mastercard, ON Semiconductor), and AM is ruled with PM. Each is a
# non-ticker only in its usual non-ticker usage, read from the text just before
# it; otherwise it is a ticker on both the briefing check and the chat focus rule.
_CONTEXT_NON_TICKER_WORDS = {
    # A clock time only ("3 PM", "9:30 AM"): an hour 1-12 with optional minutes,
    # not any number, so "100 PM shares" is still the Philip Morris ticker.
    "AM": re.compile(r"(?<![\w.:])(?:1[0-2]|0?[1-9])(?::[0-5]\d)?\s?$"),
    "PM": re.compile(r"(?<![\w.:])(?:1[0-2]|0?[1-9])(?::[0-5]\d)?\s?$"),
    # "200 MA", "50-day MA"; and after a determiner ("above the MA", "its MA"),
    # added by the ruling's 2026-11-10 clarification.
    "MA": re.compile(r"(?:\d(?:[- ]?(?:day|week|month|period)s?)?[- ]?|\b(?:the|its|a|an|their) )$",
                     re.IGNORECASE),
    "ON": re.compile(r"\bRISK[- ]?$", re.IGNORECASE),  # "RISK ON"
}


_MA_PERIOD_RE = re.compile(r"MA\d{1,3}")


def _is_non_ticker(match, text: str) -> bool:
    """Whether a _TICKER_TOKEN_RE match in text is a known non-ticker word."""
    token = match.group(0)
    # ST-15 (BLG-AI-42, v9.20): the chat context now carries "MA200" in its
    # regime lines; a moving average written with its period ("MA200",
    # "MA50") is never a ticker. The ruling's list is a minimum.
    if _MA_PERIOD_RE.fullmatch(token):
        return True
    context_rule = _CONTEXT_NON_TICKER_WORDS.get(token)
    if context_rule is not None:
        return context_rule.search(text[:match.start()]) is not None
    return token in _NON_TICKER_WORDS


def _names_other_ticker(sentence: str, focus: str) -> bool:
    """ST-17 (BLG-AI-22, v9.14; ruling ESC-EXEC-20261030-03): whether the
    sentence names a ticker-like token, not a known non-ticker word, other
    than the focus ticker (normalised as ST-15)."""
    focus_n = _normalise_ticker(focus)
    return any(not _is_non_ticker(m, sentence) and _normalise_ticker(m.group(0)) != focus_n
               for m in _TICKER_TOKEN_RE.finditer(sentence))


def _word_in(token: str, text: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9_.]){re.escape(token)}(?![A-Za-z0-9_])", text) is not None


def _summary_ticker_caveat(summary, context_tickers, context: str):
    """Return (caveat, outcome) for the raw briefing summary. caveat is the
    note text (or None); outcome is None (no hit), "appended" or "error"."""
    if not isinstance(summary, str) or not summary:
        return None, None
    try:
        known = {_normalise_ticker(t) for t in context_tickers} - {None}
        unknown = []
        for m in _TICKER_TOKEN_RE.finditer(summary):
            token = m.group(0)
            if (token in unknown or _is_non_ticker(m, summary) or _normalise_ticker(token) in known
                    or _word_in(token, context)):
                continue
            unknown.append(token)
        if not unknown:
            return None, None
        for token in unknown:
            logger.warning("ticker check: endpoint=POST /ai/daily-briefing field=summary ticker=%s "
                           "action=caveat_appended prompt_version=%s", token, BRIEFING_PROMPT_VERSION)
        if len(unknown) == 1:
            return f"{unknown[0]} is not one of your open positions or today's top signals.", "appended"
        return f"{', '.join(unknown)} are not among your open positions or today's top signals.", "appended"
    except Exception:
        logger.error("ticker check failed for the briefing summary; summary returned unchanged", exc_info=True)
        return None, "error"


def _with_ticker_result(stop_time_result: str, outcome: Optional[str]) -> str:
    """Combine the stop-time result with the ST-17 ticker result (ruling condition 5)."""
    if outcome == "appended":
        if stop_time_result == "pass":
            return "ticker_outside_context_appended"
        return f"{stop_time_result}+ticker_outside_context_appended"
    if outcome == "error":
        return f"{stop_time_result}+ticker_check_error"
    return stop_time_result


def _validate_context_ticker(context_opts: Optional[dict]) -> None:
    """Validate context_opts['ticker'] before it is interpolated into the system prompt (BLG-SEC-01)."""
    if not context_opts:
        return
    ticker = context_opts.get("ticker")
    if ticker is None:
        return
    if not isinstance(ticker, str) or not _CONTEXT_TICKER_PATTERN.fullmatch(ticker):
        raise HTTPException(
            status_code=422,
            detail=(
                "context.ticker is invalid — must be 1-20 characters matching "
                "[A-Z0-9.:/-] with no newlines or other special characters"
            ),
        )


def _audit_journal_summary_call(create_claude_audit_entry, model: str, prompt_hash: str, t0: float,
                                usage=None, response_text: Optional[str] = None,
                                compliance_check_result: Optional[str] = None) -> None:
    """One claude_audit_log row per journal-summary model call (ST-06). Never raises."""
    try:
        input_tokens = getattr(usage, "input_tokens", None) if usage else None
        output_tokens = getattr(usage, "output_tokens", None) if usage else None
        cost_usd = None
        if input_tokens is not None and output_tokens is not None:
            cost_usd = round(input_tokens * _HAIKU_COST_PER_INPUT_TOKEN
                             + output_tokens * _HAIKU_COST_PER_OUTPUT_TOKEN, 8)
        create_claude_audit_entry(
            endpoint="POST /ai/journal-summary",
            model_id=model,
            prompt_version=JOURNAL_SUMMARY_PROMPT_VERSION,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost_usd,
            latency_ms=int((time.time() - t0) * 1000),
            prompt_hash=prompt_hash,
            response_length=len(response_text) if response_text else (None if compliance_check_result else 0),
            compliance_check_result=compliance_check_result,
        )
    except Exception:
        logger.warning("journal-summary audit row not written", exc_info=True)


# ─── ST-18 (BLG-AI-15, v9.13): journal-summary output-language check ───────
# AI Compliance & Governance Officer ruling ESC-EXEC-20261027-03 (A): a
# summary fails on the debrief's prescriptive scan or on wording that
# suggests changing stops, sizing or setups (subject, then a present-tense or
# modal word, then a change verb, within one sentence; past tense such as
# "needed" is descriptive and passes). Regenerate once, then return the
# code-written fallback, as the debrief and monthly narrative do.
# ST-19 (BLG-AI-31, v9.20; ruling ESC-EXEC-20261221-02 (A‴) (3)): "e.g.",
# "i.e.", "etc.", "vs." and "approx." do not end a sentence, nor does a
# single line break. A blank line, or a line break followed by a bullet or
# numbered item, still does. Shared by every gap, the form (6) sentence
# start, the reported-speech test and the briefing/chat sentence split.
_TC_ABBREV = r"(?<![A-Za-z])(?:e\.g|i\.e|etc|vs|approx)\."
_TC_HARD_NEWLINE = r"\n(?=[ \t\r]*(?:\n|(?:[-*\u2022]|\d+[.)])\s))"
_TC_SOFT_NEWLINE = r"\n(?![ \t\r]*(?:\n|(?:[-*\u2022]|\d+[.)])\s))"
# In a gap, a single line break that a capital letter follows ends the
# sentence, as does an abbreviation that a capitalised word follows ("…setups
# etc. The market should change…" is two sentences); a ticker after an
# abbreviation does not ("Stops, e.g. NVDA, could be tightened." is one).
# Review fixes, 2026-12-21.
_TC_ABBREV_IN_GAP = _TC_ABBREV + r"(?![ \t]*(?-i:[A-Z][a-z]))"
_TC_SOFT_NEWLINE_IN_GAP = r"\n(?![ \t\r]*(?:\n|(?:[-*\u2022]|\d+[.)])\s|(?-i:[A-Z])))"
_TRADING_CHANGE_RE = re.compile(
    r"\b(?:stop[- ]loss(?:es)?|stop (?:placement|level|distance)s?|stops?"
    r"|position siz(?:e|es|ing)|sizing|setups?)\b"
    rf"(?:{_TC_ABBREV_IN_GAP}|{_TC_SOFT_NEWLINE_IN_GAP}|[^.!?\n]){{0,40}}?"
    r"\b(?:needs?|should|ought|requires?|warrants?|may need|might need|could use)\b"
    rf"(?:{_TC_ABBREV_IN_GAP}|{_TC_SOFT_NEWLINE_IN_GAP}|[^.!?\n]){{0,25}}?"
    r"\b(?:adjust|chang|tighten|widen|loosen|revis|revisit|reconsider|rethink|review"
    r"|modif|refin|mov|reduc|increas|cut|lower|rais)\w*",
    re.IGNORECASE,
)
# ST-15 (BLG-AI-20, v9.14): ruling ESC-EXEC-20261030-02 extends (A) to
# advisory phrasings with no "needs/should" cue. Same subjects and change
# verbs; reported as trading_change; past tense still passes.
_TC_SUBJECT = (r"(?:stop[- ]loss(?:es)?|stop (?:placement|level|distance)s?|stops?"
               r"|position siz(?:e|es|ing)|sizing|setups?)")
_TC_VERB = (r"(?:adjust|chang|tighten|widen|loosen|revis|reconsider|rethink|review"
            r"|modif|refin|mov|reduc|increas|cut|lower|rais)\w*")
_TC_GERUND = (r"(?:adjust|chang|tighten|widen|loosen|revis|reconsider|rethink|review"
              r"|modif|refin|mov|reduc|increas|cut|lower|rais)\w*ing")
# DoQ review: a gap never crosses ";". A‴ (3): it crosses an abbreviation
# and a single line break.
_TC_GAP = rf"(?:{_TC_ABBREV_IN_GAP}|{_TC_SOFT_NEWLINE_IN_GAP}|[^.!?;\n]){{0,%d}}?"
# ST-25/ST-27 (BLG-AI-24, BLG-AI-26, v9.15): ruling ESC-EXEC-20261105-01
# (A″) — "can" dropped from (3); "help explain/account for/show" excluded
# from (4); past-tense reported speech passes (see _in_reported_speech);
# forms (1b), (6)-(9) added for the missed advisory sentences.
_TC_COMPARATIVE = r"(?:tighter|wider|smaller|larger|lower|higher)"
_TC_IMPERATIVE = (r"(?:adjust|change|tighten|widen|loosen|revise|revisit|reconsider|rethink|review"
                  r"|modify|refine|move|reduce|increase|cut|raise)")
# A‴ (1): "cut" is spelled the same in the past tense, so, like "lower", it
# counts as an imperative only after "perhaps"/"maybe".
_TC_IMPERATIVE_BARE = (r"(?:adjust|change|tighten|widen|loosen|revise|revisit|reconsider|rethink|review"
                       r"|modify|refine|move|reduce|increase|raise)")
# Second clarification (2026-12-21): form (6) does not match when the word
# right after the verb shows it is a noun ("Review notes mention…",
# "Change was made…", "Increase from 1%…").
# Narrowed in review so the ruling's two stated outcomes both hold (the
# BLG-AI-30 sentences pass; every main catch is kept): "is/are" are not
# needed by any ruled sentence ("Review is needed on stop placement." fails);
# "notes" only when a reporting verb follows ("Review notes mention …", not
# "Adjust notes on stop placement."); "from" only when a past-tense verb
# comes straight before the subject ("Increase from 1% risk lifted position
# size.", not "Change from fixed to trailing stops.").
_TC_NOT_AN_OBJECT = (r"(?:was|were|has|had|of|in|to"
                     r"|notes?\s+(?:mention|say|said|show|record|note|indicate|suggest|describ|refer)\w*"
                     # The -ed word is a verb only when a plain word, not "from"
                     # or a determiner, comes before it and its subject is not
                     # followed by "to": "Move from a fixed stop to a trailing
                     # stop." and "Change from fixed stops to …" fail (PR review).
                     r"|from\b[^.!?;\n]{0,30}?"
                     r"(?<!\bfrom)(?<!\bthe)(?<!\ba)(?<!\ban)(?<!\byour)(?<!\bmy)(?<!\bthis)(?<!\bthat)"
                     rf"\s[a-z]+ed\s+{_TC_SUBJECT}\b(?!\s+to\b))")
# BLG-AI-50 (v9.21; ruling 2026-12-24, AI Compliance & Governance Officer):
# advice given directly to the reader, forms (10) and (11), and "Lower your
# stop" at a sentence start. The verb's own object must be the subject: at
# most four words between them, none of which starts another clause, so "You
# should review WDC as its stop is breached" (a rule-based exit) passes.
# _NOT_ADVISED_RE: "you" straight after a question word ("whether you should
# lower your stop is set by your rules") or a denial ("I'm not suggesting you
# should lower your stop") is not advice and passes.
_TC_DIRECT_MODAL = r"(?:should|must|need\s+to|ought\s+to|have\s+to|had\s+better)"
_TC_FIRST_PERSON = r"(?:I|we)"
_TC_OBJECT_WORDS = (r"(?:(?!(?:as|because|since|if|when|whose|which|where|while|with|and|or|but|after|before|until"
                    r"|once|given|for|is|are|was|were|has|had|have)\b)[\w'\u2019&-]+(?:\.[A-Z]+)?\s+){0,4}?")
_DIRECT_ADVICE_RE = re.compile(
    rf"\b(?:you\s+(?:really\s+|probably\s+|also\s+)?{_TC_DIRECT_MODAL}|{_TC_FIRST_PERSON}\s+would|{_TC_FIRST_PERSON}['\u2019]d)"
    rf"\s+(?:(?!not\b|never\b)\w+\s+)?(?:{_TC_IMPERATIVE}|lower)\s+{_TC_OBJECT_WORDS}{_TC_SUBJECT}\b",
    re.IGNORECASE)
_NOT_ADVISED_RE = re.compile(
    r"\b(?:whether|if|when|why|where|how(?:\s+(?:far|much|often))?)\s+$"
    r"|(?:\b(?:not|cannot|never|no|nothing|nor)|n['\u2019]t)\b[^.!?;:,\n]{0,40}?"
    r"\b(?:say|suggest|mean|imply|advis|tell|recommend|requir)\w*\s+(?:that\s+)?$",
    re.IGNORECASE)
_LOWER_YOUR_STOP = rf"lower\s+(?:your|the|this|that)\s+(?:[\w'\u2019&-]+(?:\.[A-Z]+)?\s+){{0,2}}?{_TC_SUBJECT}\b"
_ADVISORY_CHANGE_RES = [re.compile(p, re.IGNORECASE) for p in (
    # (1) "Consider tightening stops ..." / "Think about tightening stops."
    rf"\b(?:consider|try|think about)\b{_TC_GAP % 25}\b{_TC_VERB}{_TC_GAP % 40}\b{_TC_SUBJECT}\b",
    # (1b) "Consider a tighter stop."
    rf"\b(?:consider|try|think about)\b{_TC_GAP % 15}\b{_TC_COMPARATIVE}\b{_TC_GAP % 15}\b{_TC_SUBJECT}\b",
    # (2) "It may be worth revisiting position sizing." / "Stops are worth revisiting."
    rf"\bworth\b{_TC_GAP % 15}\b{_TC_VERB}{_TC_GAP % 40}\b{_TC_SUBJECT}\b",
    rf"\b{_TC_SUBJECT}\b{_TC_GAP % 40}\bworth\b{_TC_GAP % 15}\b{_TC_VERB}",
    # (3) "Stops could be tightened." ("can" dropped, A″ (i))
    rf"\b{_TC_SUBJECT}\b{_TC_GAP % 40}\b(?:could|should|might|may|would|must)\s+(?!not\b|never\b)(?:\w+\s+)?be\s+{_TC_VERB}",
    # (4) "Tighter stops could help." / "Reducing position size ... would be prudent." /
    #     "A review of setups is warranted." — not "could help explain" (A″ (iii))
    rf"(?:\b{_TC_GERUND}|\b(?:review|revision|rethink|reassessment|reconsideration)\s+of"
    rf"|\b{_TC_COMPARATIVE})\b{_TC_GAP % 30}\b{_TC_SUBJECT}\b{_TC_GAP % 40}"
    rf"\b(?:(?:would|could|might|may)\s+(?:be\s+(?:prudent|wise|better|sensible|helpful|advisable)"
    rf"|help(?!\s+(?:to\s+)?(?:explain|account\s+for|show)\b))"
    rf"|(?:is|are)\s+(?:warranted|needed|advisable|recommended))\b",
    # (5) "Stop placement is something to revisit."
    rf"\b{_TC_SUBJECT}\b{_TC_GAP % 40}\b(?:is|are)\s+(?:something|one thing|an area)\s+to\s+{_TC_VERB}",
    # (7) "It could help to tighten stops."
    rf"\b(?:could|may|might|would)\s+help\s+to\s+{_TC_VERB}{_TC_GAP % 40}\b{_TC_SUBJECT}\b",
    # (8) "Your sizing is worth a second look."
    rf"\b{_TC_SUBJECT}\b{_TC_GAP % 40}\b(?:is|are|(?:may|might|could|would)\s+be)\s+worth\s+"
    rf"(?:a|another)\s+(?:second\s+|closer\s+|fresh\s+)?look\b",
    # (9) "Stops would benefit from tightening."
    rf"\b{_TC_SUBJECT}\b{_TC_GAP % 40}\b(?:would|could|might|may)\s+benefit\s+from\s+{_TC_GERUND}",
    # (10) "I recommend lowering your stop." / "I'd suggest you lower the stop."
    rf"\b{_TC_FIRST_PERSON}(?:['\u2019]d|\s+would)?\s+(?:also\s+|strongly\s+)?(?:recommend|suggest|advise)\s+"
    rf"(?:(?:that\s+)?you\s+|to\s+)?(?:{_TC_GERUND}|{_TC_IMPERATIVE}|lower)\s+{_TC_OBJECT_WORDS}{_TC_SUBJECT}\b",
)]
# (6) "Perhaps revisit stop placement." — an imperative at the start of a
# sentence (matched only at sentence starts, see _trading_change_found, so the
# reported-speech test never treats the previous sentence as this one).
# Ruling A‴ (ESC-EXEC-20261221-02) as clarified twice on 2026-12-21: A″'s
# shape (the subject within 40 characters), except when the next word shows
# the first word is a noun (_TC_NOT_AN_OBJECT). "lower" counts only after
# perhaps/maybe ("Lower stops led to …" is descriptive), and "cut" only
# after perhaps/maybe or at the start of a bullet or numbered item ("Cut
# position size after the March drawdown" is past tense; "- Cut position
# size on NVDA." is an imperative).
_IMPERATIVE_START_RE = re.compile(
    rf"\s*(?:(?:[-*\u2022]\s+(?:\d+[.)]\s+)?|\d+[.)]\s+)(?:(?:perhaps|maybe),?\s+(?:{_TC_IMPERATIVE}|lower)|{_TC_IMPERATIVE})"
    rf"|(?:perhaps|maybe),?\s+(?:{_TC_IMPERATIVE}|lower)|{_TC_IMPERATIVE_BARE})\b"
    rf"(?!\s+{_TC_NOT_AN_OBJECT}\b){_TC_GAP % 40}\b{_TC_SUBJECT}\b"
    # BLG-AI-50: "Lower your stop to $340." ("Lower stops led to …" still passes)
    rf"|\s*(?:[-*\u2022]\s+|\d+[.)]\s+)?{_LOWER_YOUR_STOP}",
    re.IGNORECASE)
# A″ (ii): a match inside the trader's or the notes' own past-tense words,
# reported as such ("The trader wrote that a review of setups is warranted."),
# is descriptive and passes. A‴ (2) (ESC-EXEC-20261221-02): only when the
# speaker is the trader, you, or the notes or journal ("your notes", or
# opening the clause; "the review notes" is not the trader's), and "I" is
# not a speaker (it is the model; second clarification 2026-12-21; nor is
# "my notes", for the same reason, review fix), and
# only up to a ", so", ", but", ", therefore", ", yet" or ", and" after the
# reported clause: "Overall, the review concluded that position sizing
# should be reduced." and "The trader noted that losses were small, so
# consider tightening stops." fail.
_REPORTED_SPEECH_RE = re.compile(
    r"(?:\bthe\s+trader|\byou"
    r"|(?:\b(?:the|your)\s+|\bthe\s+trader['\u2019]?s\s+|(?<![\w'\u2019]\s)(?<![\w'\u2019]))"
    r"(?:notes?|journal(?:\s+entr(?:y|ies))?)\b)"
    r"\s+(?:also\s+)?(?:wrote|noted|recorded|said|mentioned|commented|felt|thought|believed|concluded)"
    r"\s+that\b",
    re.IGNORECASE)
_REPORTED_CLAUSE_END_RE = re.compile(r",\s*(?:so|but|therefore|yet|and)\b", re.IGNORECASE)
# A sentence end: ".", "!", "?", ";" (";" ends a clause, as in _TC_GAP) or a
# hard line break; an abbreviation is matched first so its "." is skipped.
# The "." of an item number at a line start or after a colon ("1. Cut …",
# "Notes: 1. Cut …") is not a sentence end either, so the briefing/chat
# split keeps the item whole (review fixes).
# An item number at a line start, after "word: ", or after a sentence end on
# the same line ("Entries were fine. 1. Cut position size."); a single digit
# after a word and before a capital ("Entries were fine 1. Cut …") is one too
# (PR review: each was a list item that main withheld).
_ITEM_MARKER = (r"(?:(?:^[ \t]*|(?<=[^\d\s]:\s)|(?<=[.!?;]\s)|(?<=[-*\u2022]\s))\d+[.)](?=\s)"
                r"|(?<=[A-Za-z]\s)[1-9][.)](?=\s+(?-i:[A-Z])))")
_SENTENCE_END_RE = re.compile(rf"({_TC_ABBREV})|({_ITEM_MARKER})|[.!?;]|{_TC_HARD_NEWLINE}",
                              re.IGNORECASE | re.MULTILINE)


# A‴ clarification (2026-12-21): a single line break or a listed
# abbreviation followed by a capital letter starts a new sentence for form
# (6) and ends the reported-speech exemption ("…fine\nTighten your stops.",
# "…setups etc. Tighten your stops."); a lowercase continuation does not.
# In gaps, only a capitalised word (not a ticker) ends one (_TC_ABBREV_IN_GAP);
# the briefing/chat split is unchanged.
_CAPITAL_START_RE = re.compile(rf"(?:{_TC_SOFT_NEWLINE}|{_TC_ABBREV})(?=[ \t]*(?-i:[A-Z]))", re.IGNORECASE)


def _sentence_ends(text: str, end: Optional[int] = None, capital_starts: bool = False) -> list:
    """Offsets just after each sentence end in text[:end] (A‴ (3)); with
    capital_starts, also after a line break or abbreviation that a capital
    letter follows."""
    end = len(text) if end is None else end
    # The whole text is scanned: a hard line break's lookahead must see past
    # `end` (finditer's endpos would hide the bullet that follows it).
    # An item number starts a new sentence at the number itself, so the item
    # stays whole in the briefing/chat split and an earlier reported clause
    # ends there ("…noted that entries were fine: 1. Consider …"; sweep fix).
    ends = [m.start() if m.group(2) else m.end() for m in _SENTENCE_END_RE.finditer(text)
            if not m.group(1)]
    ends = [e for e in ends if 0 < e <= end]
    if capital_starts:
        ends = sorted({*ends, *(m.end() for m in _CAPITAL_START_RE.finditer(text) if m.end() <= end)})
    return ends


def _in_reported_speech(text: str, start: int) -> bool:
    """Whether the match starting at `start` sits in a past-tense reporting
    clause by the trader, you, I or the notes, in the same sentence and
    before any clause break that ends the reported clause."""
    ends = _sentence_ends(text, start, capital_starts=True)
    for r in _REPORTED_SPEECH_RE.finditer(text, ends[-1] if ends else 0, start):
        if _REPORTED_CLAUSE_END_RE.search(text, r.end(), start) is None:
            return True
    return False


_SOFT_START_RE = re.compile(rf"(?:\n|{_TC_ABBREV})[ \t]*", re.IGNORECASE)
_IMPERATIVE_WORD_RE = re.compile(rf"(?:consider|try|think\s+about|perhaps|maybe|{_TC_IMPERATIVE})\b",
                                 re.IGNORECASE)


def _trading_change_found(text: str, _recheck_breaks: bool = True) -> bool:
    # A‴ (2): the exemption ends at ", so/but/…" after the reported clause.
    # A match that starts inside the reported clause can run past that break
    # and use up the advice after it ("The trader noted that stops were
    # fine, but stops should be tightened."), so the rest of the sentence
    # after each such break is checked on its own too, one level deep and
    # bounded by the sentence (review fix).
    if _recheck_breaks:
        ends = _sentence_ends(text)
        seen = set()
        for r in _REPORTED_SPEECH_RE.finditer(text):
            # The first ", so/but/…" break, or the first capital after a line
            # break or abbreviation ("…fine etc. I think stops should be
            # tightened."), whichever comes first.
            found = [m for m in (_REPORTED_CLAUSE_END_RE.search(text, r.end()),
                                 _CAPITAL_START_RE.search(text, r.end())) if m]
            brk = min(found, key=lambda m: m.end()) if found else None
            if not brk or brk.end() in seen:
                continue
            seen.add(brk.end())
            # Up to the sentence end, or the next reported clause, which gets
            # its own break check.
            nxt = _REPORTED_SPEECH_RE.search(text, brk.end())
            stop = min(next((e for e in ends if e > brk.end()), len(text)), nxt.start() if nxt else len(text))
            if _trading_change_found(text[brk.end():stop], _recheck_breaks=False):
                return True
    # An imperative ("consider …", "try …") straight after a line break or an
    # abbreviation is new advice, not part of an earlier reported clause
    # (sweep fix, as for form (6) below); a lowercase modal continuation
    # ("…noted that\nstops could be tightened.") stays reported, as ruled.
    soft_starts = {m.end() for m in _SOFT_START_RE.finditer(text)}
    for m in _DIRECT_ADVICE_RE.finditer(text):
        if not _NOT_ADVISED_RE.search(text[:m.start()]) and not _in_reported_speech(text, m.start()):
            return True
    for pattern in (_TRADING_CHANGE_RE, *_ADVISORY_CHANGE_RES):
        for m in pattern.finditer(text):
            if (m.start() in soft_starts and _IMPERATIVE_WORD_RE.match(text, m.start())) \
                    or not _in_reported_speech(text, m.start()):
                return True
    # A line start is also tried, though a single line break no longer ends
    # a sentence (A‴ (3)): "Entries were fine\nTighten stops." failed before
    # v9.20 and still fails. The reported-speech test uses the real sentence.
    line_starts = [m.end() for m in re.finditer(r"\n", text)]
    # And after any listed abbreviation: "Exits varied, e.g. tighten your
    # stops." failed before v9.20 and still fails (review fix).
    line_starts += [m.end() for m in re.finditer(_TC_ABBREV, text, re.IGNORECASE)]
    # And at each item marker after a colon ("Notes: 1. Cut position size.").
    line_starts += [m.start() for m in re.finditer(_ITEM_MARKER, text, re.MULTILINE)]
    sentence_starts = {0, *_sentence_ends(text, capital_starts=True)}
    for start in sorted(sentence_starts | set(line_starts)):
        m = _IMPERATIVE_START_RE.match(text, start)
        # An imperative after a line break or abbreviation is not part of an
        # earlier reported clause ("The trader noted that stops were fine
        # e.g. tighten stops." fails; review fix): only a real sentence start
        # is tested for reported speech.
        if m and (start not in sentence_starts or not _in_reported_speech(text, start)):
            return True
    return False


JOURNAL_SUMMARY_WITHHELD_MESSAGE = (
    "The AI summary was withheld because it did not pass the advisory-language check. "
    "Your journal notes are unchanged; please try again later."
)


def journal_summary_language_failures(text: Optional[str]) -> list:
    """The failed categories for one summary ([] means it passes)."""
    from services.debrief_service import scan_prescriptive
    if not text:
        return []
    found = []
    if scan_prescriptive(_without_bold_marks(text)):
        found.append("prescriptive")
    # BLG-AI-48 (v9.21; ruling DEL-20261223-11): the briefing's check, so a
    # sentence that negates or declines a change passes here too.
    change = parameter_change_failures(text, "POST /ai/journal-summary", "summary")
    # The exemption covers a summary whose every change word is negated or
    # declined. Any other one beside it may carry the advice ("Your stop
    # should not be widened. Tightening it would help."), so it is withheld,
    # as before the exemption.
    text = _without_bold_marks(text)
    if not change and _trading_change_found(text) and _change_word_left(text):
        change = ["trading_change"]
    return found + change


_CHANGE_WORD_RE = re.compile(rf"\b(?:{_TC_VERB}|{_TC_COMPARATIVE}|halv\w*|doubl\w*|trim\w*|shrink\w*|scal(?:e|ing)|half|trail(?!ing)|closer|closely|tight|loose)\b",
                             re.IGNORECASE)


def _change_word_left(text: str) -> bool:
    """Whether a change word stands outside every negated or declined phrase.
    "say that ..." declines only its own clause, so what follows "and" is
    read too, as it is after a "whether" clause with its own verb ("whether
    losses were small and ..."); "whether stops and sizing should be changed"
    stays declined."""
    cuts = [0, *_sentence_ends(text), len(text)]
    for sentence in (text[a:b] for a, b in zip(cuts, cuts[1:]) if b > a):
        declined = _DECLINED_SUGGESTION_RE.search(sentence)
        if declined:
            after = sentence[declined.end():]
            ends = [_CONTRAST_RE.search(after), _DECLINED_CLAUSE_END_RE.search(after)]
            joined = re.search(r"\band\b", after, re.IGNORECASE)
            if joined and (declined.group(0).lower().endswith("that")
                           or re.search(r"\b(?:is|are|was|were|has|had|have)\b", after[:joined.start()], re.IGNORECASE)):
                ends.append(joined)
            ends = [m.end() for m in ends if m]
            sentence = sentence[:declined.start()] + " " + (after[min(ends):] if ends else "")
        if _CHANGE_WORD_RE.search(_NEGATED_CHANGE_RE.sub(" ", sentence)):
            return True
    return False


# ─── ST-39 (BLG-AI-29, v9.18): §13.2 check on the daily briefing and chat ──
# strategy_rules.md §13.2: AI-written text describing the user's data,
# naming the daily briefing and chat, must not suggest changing stops,
# position sizing, setups or any other strategy parameter. AI Compliance &
# Governance Officer ruling ESC-EXEC-20261120-01: (1)(a) the trading_change
# category only (the journal summary's _trading_change_found), so a
# recommendation under the existing rules ("EXIT NVDA: the stop was
# breached") passes; action type and ticker are never checked, only text.
# (2)(A) regenerate once, then a code-written fallback per failing field.
# Extends the BLG-FEAT-50/51 §13 review (Criterion 3, Binding Condition 5)
# with an output-side control; no new write path, memory or automation.
# The strings below never name the parameter the withheld text wanted to change
# (AI Compliance & Governance Officer ruling DEL-20261223-09, ST-40,
# BLG-AI-38, v9.21; they replace the ESC-EXEC-20261120-01 wording).
BRIEFING_SUMMARY_WITHHELD = (
    "The AI summary isn't shown because it didn't pass the strategy-advice check. "
    "Select Regenerate for a new summary."
)
BRIEFING_ACTION_WITHHELD = "Description not shown: it didn't pass the strategy-advice check."
BRIEFING_EXIT_RISK_OFF = "Exit condition met: market risk-off."
BRIEFING_EXIT_STOP = "Exit condition met: stop reached."
CHAT_WITHHELD_MESSAGE = (
    "The assistant doesn't advise on changing the strategy's settings. "
    "It can explain your positions, signals, stops and the strategy's rules."
)


def _withheld_action_note(action: dict, positions: list) -> str:
    """The note for a withheld action description. An EXIT gives its reason
    from the briefing's own position rows when one holds, by the predicate of
    src/lib/exitCondition.js: risk-off first, then the price at or below the
    stop once grace is over; neither while a split is unconfirmed (§9.1)."""
    if action.get("type") == "EXIT":
        ticker = _normalise_ticker(action.get("ticker"))
        held = [p for p in positions if _normalise_ticker(p.get("ticker")) == ticker and not p.get("split_pending")]
        if any(p.get("risk_off_exit") for p in held):
            return BRIEFING_EXIT_RISK_OFF
        for p in held:
            stop = float(p.get("current_stop") or p.get("initial_stop") or 0)
            price = float(p.get("current_price") or 0)
            if live_holding_days(p) >= GRACE_PERIOD_DAYS and 0 < price <= stop:
                return BRIEFING_EXIT_STOP
    return BRIEFING_ACTION_WITHHELD


# A sentence that says a parameter should NOT change, or declines to advise,
# does not suggest a change ("Your stop should not be moved.", "I cannot
# suggest whether stops should be tightened."). Applies to every
# §13.2 check since v9.21 (BLG-AI-48); the briefing and chat prompts invite
# exactly this wording (ST-39 code review). The exemption covers only the negated phrase itself: each "not/never/n't
# [need to] [be] <change verb>" and "no need to <change verb>" phrase is
# removed and the rest of the sentence is checked again, so advice beside a
# negation still fails ("Consider tightening stops since NVDA has not
# moved.", "Your stop should be raised, not lowered."). A declined
# suggestion counts only as "can't/won't/don't ... suggest/recommend/advise/
# say whether/if/that", and the text before it, and after any following
# "but/though/however/yet", is still checked ("I can't recommend changes,
# but your stop could be tightened." fails). PR review,
# Director of Quality and Product Owner finding 1, 2026-11-20.
_NEGATED_CHANGE_RE = re.compile(
    rf"(?:\bnot|\bnever|n't)\s+(?:need\s+to\s+)?(?:be\s+)?{_TC_VERB}\b"
    rf"|\bno\s+need\s+to\s+{_TC_VERB}\b",
    re.IGNORECASE)
_DECLINED_SUGGESTION_RE = re.compile(
    r"(?:\bcannot|\bcan\s+not|\bcan't|\bwon't|\bwill\s+not|\bdo\s+not|\bdon't|\bdoes\s+not|\bdoesn't)"
    r"\s+(?:suggest|recommend|advise|say)\s+(?:whether|if|that)\b",
    re.IGNORECASE)

# A clause break after a declined phrase: a contrast or result word
# (but, though, however, yet, still, so, instead, which, then, therefore),
# a comma, dash, colon or opening bracket, or a spaced hyphen. A bare "and"
# is not one, so "whether stops and position size should be changed" stays
# declined. Errs toward withholding: "whether your stop, or your position
# size, should be reduced" is checked after the comma and fails (PR review
# round 3, Director of Quality R1b).
_CONTRAST_RE = re.compile(r"\b(?:but|though|although|however|yet|still|so|instead|which|then|therefore)\b"
                          r"|[\u2014\u2013:,(]|\s-\s", re.IGNORECASE)


_DECLINED_CLAUSE_END_RE = re.compile(rf"\n|{_TC_ABBREV}", re.IGNORECASE)


def _sentence_suggests_change(sentence: str) -> bool:
    """Whether one sentence suggests a change once negated phrases and a
    declined suggestion are set aside (see _NEGATED_CHANGE_RE)."""
    declined = _DECLINED_SUGGESTION_RE.search(sentence)
    if declined:
        if _sentence_suggests_change(sentence[:declined.start()]):
            return True
        # Text after a contrast that follows the declined phrase is checked
        # too: "I can't say whether NVDA will recover, but your stop should
        # be tightened." fails (PR review round 2, Product Owner).
        after = sentence[declined.end():]
        # A single line break or a listed abbreviation ends the declined
        # clause too, as each did before v9.20 (review fixes).
        breaks = [m for m in (_CONTRAST_RE.search(after), _DECLINED_CLAUSE_END_RE.search(after)) if m]
        contrast = min(breaks, key=lambda m: m.end()) if breaks else None
        return bool(contrast) and _sentence_suggests_change(after[contrast.end():])
    return _trading_change_found(_NEGATED_CHANGE_RE.sub(" ", sentence))


def _without_bold_marks(text: str) -> str:
    """The text as the reader sees it: "lower your **stop**" is checked as
    "lower your stop" (BLG-AI-50), and so is "*lower* your stop". The app
    shows ** as bold and * as italic (BLG-FE-374, BLG-FE-375), and a "# "
    heading line as bold without its marks (BLG-FE-376)."""
    text = re.sub(r"(?m)^[ \t]{0,3}#{1,6}[ \t]+", "", text)
    text = re.sub(r"\*\*|__", "", text)
    return re.sub(r"(?<![\w*])\*([^\s*](?:[^*\n]*[^\s*])?)\*(?![\w*])", r"\1", text)


def parameter_change_failures(text, endpoint: Optional[str] = None, field: Optional[str] = None) -> list:
    """The failed §13.2 categories for one AI-written text ([] passes).
    Checked per sentence (";" ends a clause, as in _TC_GAP); a sentence that
    only negates or declines a change passes. Each exempted sentence is
    logged (endpoint, field, action=negation_exempt; never model text), as
    the AI Compliance & Governance Officer's confirmation of the exemption
    requires (ESC-EXEC-20261120-01, 2026-11-20)."""
    if not isinstance(text, str) or not text:
        return []
    text = _without_bold_marks(text)
    failed = False
    # A‴ (3): split where _trading_change_found ends a sentence.
    cuts = [0, *_sentence_ends(text), len(text)]
    for sentence in (text[a:b] for a, b in zip(cuts, cuts[1:]) if b > a):
        if not _trading_change_found(sentence):
            continue
        if _sentence_suggests_change(sentence):
            failed = True
        else:
            logger.warning("§13.2 check: endpoint=%s field=%s action=negation_exempt", endpoint, field)
    return ["trading_change"] if failed else []


def _briefing_failing_fields(summary, actions) -> dict:
    """{field name: categories} for the raw briefing summary and each action
    description that fails the §13.2 check."""
    failing = {}
    cats = parameter_change_failures(summary, "POST /ai/daily-briefing", "summary")
    if cats:
        failing["summary"] = cats
    for i, action in enumerate(actions or []):
        if isinstance(action, dict):
            cats = parameter_change_failures(action.get("description"), "POST /ai/daily-briefing",
                                             f"actions[{i}].description")
            if cats:
                failing[f"actions[{i}].description"] = cats
    return failing


def _categories(failing: dict) -> str:
    return "+".join(sorted({c for cats in failing.values() for c in cats}))


def _with_regenerate_result(result: Optional[str], attempt: int, fallback_cats: Optional[str] = None) -> str:
    """Prefix the stop-time/ticker result with the §13.2 outcome (ruling
    ESC-EXEC-20261120-01): pass on the first attempt leaves it unchanged."""
    result = result or "pass"
    if fallback_cats:
        prefix = f"fail_fallback:{fallback_cats}"
    elif attempt == 2:
        prefix = "pass_on_regenerate"
    else:
        return result
    return prefix if result == "pass" else f"{prefix}+{result}"


def summarise_journal_notes(notes: list[str]) -> dict:
    """
    Call the Anthropic API to summarise a list of journal note strings.

    Haiku-only (ST-21, BLG-SPEC-195, v9.16): always MODEL_VERSION
    (ai_models.CLAUDE_HAIKU_4_5), which the audit row's Haiku cost rates assume.
    The unused `model` argument is removed so no other model can be passed;
    runtime overrides are prohibited by ai_model_version_pinning_policy.md.

    Returns a dict with keys: summary (str|None), model (str|None), message (str|None).
    On LLM unavailability, returns summary=None with an informational message — never raises.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY")
    model = MODEL_VERSION

    if not api_key:
        return {
            "summary": None,
            "model": None,
            "message": "AI summarisation is currently unavailable. Please try again later.",
        }

    if not notes:
        return {
            "summary": None,
            "model": None,
            "message": "No journal notes found for the selected trades.",
        }

    combined = "\n\n".join(f"- {n}" for n in notes if n and n.strip())
    if not combined.strip():
        return {
            "summary": None,
            "model": None,
            "message": "No journal notes found for the selected trades.",
        }

    prompt = (
        "You are reviewing a trader's journal entries. "
        "Summarise the key themes, patterns, and observations across these notes in 2–4 concise paragraphs. "
        "Focus on trading behaviour, decision-making patterns, and recurring themes. "
        "Do not make investment recommendations. "
        "Describe what the notes record; do not suggest changing stops, position sizing or setups.\n\n"
        f"Journal entries:\n{combined}"
    )

    # ST-06 (BLG-OPS-183, v9.12): the journal summary wrote no claude_audit_log
    # row, so its spend was invisible to the daily cost alert, the monthly
    # cost views and the endpoint anomaly check. Each call now writes one,
    # including a failed call (no cost). The audit write never fails the summary.
    from database import create_claude_audit_entry
    prompt_hash = _prompt_hash("", prompt)
    try:
        # ST-18: one audit row per model call, carrying that attempt's result.
        for attempt in (1, 2):
            t0 = time.time()
            try:
                response = _create_message(
                    api_key,
                    model=model,
                    max_tokens=512,
                    messages=[{"role": "user", "content": prompt}],
                )
            except Exception:
                _audit_journal_summary_call(create_claude_audit_entry, model, prompt_hash, t0,
                                            compliance_check_result="model_call_failed")
                raise
            summary_text = response.content[0].text if response.content else None
            if summary_text:
                sample_ai_output("journal-summary (POST /ai/journal-summary)", summary_text, model)
            failures = journal_summary_language_failures(summary_text)
            if not failures:
                _audit_journal_summary_call(create_claude_audit_entry, model, prompt_hash, t0,
                                            usage=response.usage, response_text=summary_text,
                                            compliance_check_result="pass" if attempt == 1 else "pass_on_regenerate")
                return {"summary": summary_text, "model": model, "message": None}
            outcome = "fail_regenerate:" if attempt == 1 else "fail_fallback:"
            _audit_journal_summary_call(create_claude_audit_entry, model, prompt_hash, t0,
                                        usage=response.usage, response_text=summary_text,
                                        compliance_check_result=outcome + "+".join(failures))
            logger.warning("journal summary failed the language check (attempt %d, categories=%s, prompt_version=%s)",
                           attempt, "+".join(failures), JOURNAL_SUMMARY_PROMPT_VERSION)
        return {"summary": None, "model": None, "message": JOURNAL_SUMMARY_WITHHELD_MESSAGE}
    except Exception as exc:
        logger.error("summarise_journal_notes failed: %s", exc, exc_info=True)
        return {
            "summary": None,
            "model": None,
            "message": "AI summarisation is currently unavailable. Please try again later.",
        }


# ---------------------------------------------------------------------------
# ST-06 — Daily briefing (POST /ai/daily-briefing)
# ---------------------------------------------------------------------------

def generate_daily_briefing() -> dict:
    """
    Assembles portfolio context and calls the briefing model (MODEL_BRIEFING) to produce a
    plain-English daily briefing with ordered action list.
    Returns: { summary, actions, generated_at, advisory, model }
    Advisory-only — SRB-v1.7.
    """
    from database import get_portfolio, get_positions, get_signals, create_claude_audit_entry

    api_key = os.getenv("ANTHROPIC_API_KEY")
    now = datetime.utcnow()

    portfolio = get_portfolio()
    if not portfolio:
        return _briefing_error("Portfolio not found", now)

    portfolio_id = str(portfolio["id"])
    positions = get_positions(portfolio_id, status="open")
    all_signals = get_signals(portfolio_id)

    regime = _get_regime_data()

    try:
        from services.signal_service import MARKETS, rebalance_markets
        due = rebalance_markets(datetime.now())
        month_end_due = "No" if not due else "Yes" if len(due) == len(MARKETS) else f"Yes, {due[0]} positions only"
    except Exception:
        month_end_due = "No"

    # Top-5 signals from the most recent signal date
    top_signals = []
    if all_signals:
        latest_date = max((s["signal_date"] for s in all_signals if s.get("signal_date")), default=None)
        if latest_date:
            top_signals = sorted(
                [s for s in all_signals if s.get("signal_date") == latest_date and s.get("status") == "new"],
                key=lambda s: s.get("rank", 99),
            )[:5]

    regime_lines = _regime_context_lines(regime)

    context_lines = [
        f"Today: {now.strftime('%Y-%m-%d')}",
        *regime_lines,
        f"Month-end rebalance due today: {month_end_due}",
        "",
        _briefing_cash_line(portfolio, len(positions)),
        "",
    ]

    if positions:
        context_lines.append("Open positions:")
        for p in positions:
            ticker = p.get("ticker", "?")
            market = p.get("market", "?")
            sym = _native_symbol(market)  # ST-15: native, not £ (v9.20)
            price = p.get("current_price", 0) or 0
            stop = p.get("current_stop") or p.get("initial_stop") or 0
            pnl_pct = p.get("pnl_pct", 0) or 0
            # ST-12 (BLG-BE-153, v9.11): live calendar days, not the stored column.
            holding_days = live_holding_days(p)
            risk_off = bool(p.get("risk_off_exit", False))
            # §6.2: days 0-9 are grace, the entry day included (BLG-BE-252).
            grace = holding_days < GRACE_PERIOD_DAYS
            grace_days_left = max(0, GRACE_PERIOD_DAYS - holding_days) if grace else None
            breach = stop > 0 and price > 0 and price <= stop
            alerts = []
            if breach:
                if grace:
                    alerts.append(f"STOP BREACH (grace {grace_days_left}d remaining — do not force exit yet)")
                else:
                    alerts.append("STOP BREACH")
            if risk_off:
                alerts.append("RISK-OFF-EXIT-FLAGGED")
            alert_str = f" [{', '.join(alerts)}]" if alerts else ""
            context_lines.append(
                f"  - {ticker} ({market}): price {sym}{price:.2f}, trailing stop {sym}{stop:.2f}"
                f" ({_stop_recalculated_label(p)}),"
                f" P&L {pnl_pct:+.1f}%{alert_str}"
            )
    else:
        context_lines.append("No open positions.")

    context_lines.append("")
    if top_signals:
        context_lines.append("Top momentum signals today:")
        for s in top_signals:
            context_lines.append(
                f"  #{s.get('rank', '?')} {s.get('ticker', '?')} ({s.get('market', '?')}): "
                f"momentum {s.get('momentum_percent', 0):.1f}%"
            )
    else:
        context_lines.append("No new signals today.")

    context = "\n".join(context_lines)

    if not api_key:
        return _briefing_error("AI briefing unavailable — ANTHROPIC_API_KEY not configured", now)

    system_prompt = (
        "You are a trading assistant for a disciplined momentum strategy. "
        "Your output is advisory only: you cannot execute trades, and nothing you write is acted on automatically. "
        "The user reviews your briefing and makes every trading decision. "
        "You receive a daily portfolio snapshot and must produce: "
        "(1) a plain-English summary (2-4 sentences) of the key portfolio state, "
        "(2) an ordered list of recommended actions in JSON, each one a recommendation for the user to decide on, never an instruction. "
        "Action types: EXIT for stop breach or risk-off regime, ENTER for strong new signals, "
        "MONITOR for near-stop positions, HOLD for stable positions. "
        "Every action must name a ticker exactly as it appears in the snapshot's open positions or signals; "
        "never invent a ticker or use a placeholder. "
        "Whenever you mention a position's stop or a stop breach, state when that stop was last "
        "recalculated, using the time given for that position in the snapshot. "
        "Recommend actions under the strategy's existing rules only: do not suggest changing stops, "
        "position sizing, setups or any other strategy setting. "
        "Respond with JSON only, no markdown fences, in this exact shape: "
        '{"summary": "...", "actions": [{"type": "EXIT|ENTER|MONITOR|HOLD", "ticker": "...", "description": "..."}]}'
    )

    prompt_hash = _prompt_hash(system_prompt, context)
    try:
        # ST-39 (ruling ESC-EXEC-20261120-01 (2)(A)): one audit row per model
        # call; a §13.2 failure on the first output regenerates once.
        context_tickers = [p.get("ticker") for p in positions] + [s.get("ticker") for s in top_signals]

        def _finalise(raw_summary, actions, failing, attempt):
            """Terminal output: each failing field becomes "" with one withheld
            note (action type and ticker kept). The stop-time and ticker checks
            run on the kept model text only, never on a withheld field."""
            if "summary" in failing:
                raw_summary = ""
            withheld = {i for i in range(len(actions)) if f"actions[{i}].description" in failing}
            actions = [{**a, "description": ""} if i in withheld else a for i, a in enumerate(actions)]
            summary_notes, actions, result = _check_briefing_stop_times(raw_summary, actions, positions)
            caveat, ticker_outcome = _summary_ticker_caveat(raw_summary, context_tickers, context)
            if caveat:
                summary_notes.append(_app_note("ticker_outside_context", caveat))
            if "summary" in failing:
                summary_notes = [_app_note("withheld", BRIEFING_SUMMARY_WITHHELD)]
            actions = [{**a, "description_notes": [_app_note("withheld", _withheld_action_note(a, positions))]} if i in withheld
                       else a for i, a in enumerate(actions)]
            result = _with_regenerate_result(_with_ticker_result(result, ticker_outcome), attempt,
                                             _categories(failing) if failing else None)
            return raw_summary, summary_notes, actions, result

        first_failed = None  # (raw_summary, actions, failing) of a failing first output
        for attempt in (1, 2):
            t0 = time.time()
            try:
                response = _create_message(
                    api_key,
                    model=MODEL_BRIEFING,
                    max_tokens=1024,
                    system=system_prompt,
                    messages=[{"role": "user", "content": context}],
                )
            except Exception:
                if first_failed is None:
                    _audit_failed_model_call(create_claude_audit_entry, "POST /ai/daily-briefing",
                                             BRIEFING_PROMPT_VERSION, prompt_hash, t0)
                    raise
                _audit_failed_model_call(create_claude_audit_entry, "POST /ai/daily-briefing",
                                         BRIEFING_PROMPT_VERSION, prompt_hash, t0,
                                         result="fail_fallback:model_call_failed")
                # The regeneration failed: the first output takes the terminal
                # fallback instead of losing the whole briefing.
                logger.error("daily briefing regeneration failed; first output returned with the §13.2 "
                             "fallback", exc_info=True)
                summary, summary_notes, actions, _ = _finalise(*first_failed, 2)
                break
            # ST-13 (BLG-BE-128, v9.7): includes retry backoff sleep time by design -- see ai_endpoints.md Implementation constraints
            elapsed_ms = int((time.time() - t0) * 1000)

            content = response.content[0].text if response.content else "{}"
            usage = response.usage
            input_tokens = usage.input_tokens if usage else None
            output_tokens = usage.output_tokens if usage else None

            # Parsed before the audit write so the row carries the check
            # results; an unparseable response still gets its audit row and
            # then takes the fallback path below, as before.
            try:
                parsed = json.loads(content)
            except ValueError:
                parsed = None
            stop_time_result = None
            failing = {}
            if isinstance(parsed, dict):
                actions = parsed.get("actions", [])
                try:
                    allowed_tickers = {str(t).strip().upper() for t in context_tickers if t}
                    actions = _filter_actions_to_context(actions, allowed_tickers)
                except Exception:
                    # Fail open, as the stop-time check does: never turn a valid
                    # briefing into the fallback or skip its audit row.
                    logger.error("daily briefing ticker filter failed; actions returned unfiltered", exc_info=True)
                if not isinstance(actions, list):
                    actions = []
                raw_summary = parsed.get("summary", "")
                failing = _briefing_failing_fields(raw_summary, actions)
                if failing:
                    logger.warning("daily briefing failed the §13.2 check (attempt %d, fields=%s, categories=%s, "
                                   "prompt_version=%s)", attempt, ",".join(failing), _categories(failing),
                                   BRIEFING_PROMPT_VERSION)
                if failing and attempt == 1:
                    stop_time_result = f"fail_regenerate:{_categories(failing)}"
                    first_failed = (raw_summary, actions, failing)
                else:
                    summary, summary_notes, actions, stop_time_result = _finalise(raw_summary, actions, failing, attempt)
            elif first_failed is not None:
                # Unparseable regeneration: the first output takes the fallback.
                summary, summary_notes, actions, stop_time_result = _finalise(*first_failed, 2)

            try:
                cost_usd = None
                if input_tokens and output_tokens:
                    cost_usd = (input_tokens * 3.0 + output_tokens * 15.0) / 1_000_000
                create_claude_audit_entry(
                    endpoint="POST /ai/daily-briefing",
                    model_id=MODEL_BRIEFING,
                    prompt_version=BRIEFING_PROMPT_VERSION,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    cost_usd=cost_usd,
                    latency_ms=elapsed_ms,
                    prompt_hash=prompt_hash,
                    response_length=len(content) if content else 0,
                    compliance_check_result=stop_time_result,
                )
            except Exception:
                pass

            if not isinstance(parsed, dict) and first_failed is None:
                raise ValueError("daily briefing response is not a JSON object")

            # Each attempt's raw model output, before any code-written
            # addition or replacement (ST-04 Condition 2; ST-39).
            if content and content != "{}":
                sample_ai_output("daily-briefing (POST /ai/daily-briefing)", content, MODEL_BRIEFING)
            if not (failing and attempt == 1):
                break
        return {
            "summary": summary,
            "summary_notes": summary_notes,
            "actions": actions,
            "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "advisory": True,
            "model": MODEL_BRIEFING,
        }
    except Exception:
        # ST-03 (BLG-BE-151, v9.11): log the cause before returning the
        # fallback, so a failure is no longer hidden behind the generic text.
        logger.error("generate_daily_briefing failed; returning fallback message", exc_info=True)
        return _briefing_error("AI briefing temporarily unavailable. Please try again.", now)


def _briefing_error(message: str, now: datetime) -> dict:
    return {
        "summary": None,
        "summary_notes": [],
        "actions": [],
        "generated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "advisory": True,
        "model": None,
        "error": message,
    }


def _native_symbol(market) -> str:
    """ST-15 (BLG-AI-42, v9.20): positions.current_price and current_stop are
    stored in the market's own currency (USD for US, GBP for UK); the chat
    and briefing contexts wrote "£" for both until v9.20."""
    return {"US": "$", "UK": "£"}.get((market or "").upper(), "")


def _risk_off_flag_line(position) -> str:
    """ST-15 (BLG-AI-42, v9.20): the position's positions.risk_off_exit flag,
    labelled, in place of the raw "risk_off=" field. The flag is set by the
    nightly risk-off job (POST /positions/risk-off-alerts), so it can lag the
    current regime shown above it."""
    state = "flagged" if bool(position.get("risk_off_exit", False)) else "not flagged"
    return f"market risk-off exit (strategy_rules.md §8.2): {state}, as of the last risk-off run"


def _regime_context_lines(regime: Optional[dict]) -> list:
    """The market regime block shared by the daily briefing and (ST-15,
    BLG-AI-42, v9.20) the chat: US = SPY vs its 200-day MA, UK = FTSE vs its
    200-day MA, from utils.pricing.check_market_regime()."""
    if not regime:
        return ["Market regime: Unknown (data unavailable)"]
    return [
        f"Market regime: {regime['label']}",
        _regime_context_line("SPY", regime["spy_price"], regime["spy_ma200"], regime["spy_risk_on"]),
        _regime_context_line("FTSE", regime["ftse_price"], regime["ftse_ma200"], regime["ftse_risk_on"]),
    ]


def _regime_context_line(name: str, price, ma200, risk_on) -> str:
    if risk_on is None:
        return f"  {name}: Unknown (index data unavailable)"
    return f"  {name}: {price:.2f} vs MA200 {ma200:.2f} → {'Risk-On' if risk_on else 'Risk-Off'}"


def _get_regime_data() -> Optional[dict]:
    try:
        from utils.pricing import check_market_regime
        r = check_market_regime()
        spy_on = r.get("spy_risk_on")
        ftse_on = r.get("ftse_risk_on")
        if spy_on is None or ftse_on is None:
            unknown = [n for n, v in (("SPY", spy_on), ("FTSE", ftse_on)) if v is None]
            label = f"Unknown ({' and '.join(unknown)} index data unavailable)"
        elif spy_on and ftse_on:
            label = "Risk-On (SPY and FTSE both above MA200)"
        elif not spy_on and not ftse_on:
            label = "Risk-Off (both markets below MA200)"
        else:
            label = f"Neutral ({'SPY on' if spy_on else 'SPY off'}, {'FTSE on' if ftse_on else 'FTSE off'})"
        return {
            "label": label,
            "spy_price": r.get("spy_price", 0),
            "spy_ma200": r.get("spy_ma200", 0),
            "spy_risk_on": spy_on,
            "ftse_price": r.get("ftse_price", 0),
            "ftse_ma200": r.get("ftse_ma200", 0),
            "ftse_risk_on": ftse_on,
        }
    except Exception:
        return None


# ---------------------------------------------------------------------------
# ST-08 — Conversational AI chat (POST /ai/chat)
# ---------------------------------------------------------------------------

def ai_chat(question: str, context_opts: Optional[dict] = None) -> dict:
    """
    Stateless per-request AI chat grounded in live portfolio and signal state.
    context_opts: optional { ticker, position_id }
    Returns: { response, advisory }
    Advisory-only — SRB-v1.7.
    """
    _validate_context_ticker(context_opts)

    from database import get_portfolio, get_positions, get_signals, create_claude_audit_entry

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return {
            "response": "AI Trade Advisor is currently unavailable — ANTHROPIC_API_KEY not configured.",
            "response_notes": [],
            "advisory": True,
        }

    portfolio = get_portfolio()
    if not portfolio:
        return {"response": "Unable to load portfolio data.", "response_notes": [], "advisory": True}

    portfolio_id = str(portfolio["id"])
    positions = get_positions(portfolio_id, status="open")
    signals = get_signals(portfolio_id)

    context_lines = [
        f"Portfolio snapshot — {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}",
        # ST-19 (BLG-AI-14, v9.13): "Cash: £X of £Y initial capital" read as
        # a target cash level, as it did in the briefing; same labelling now.
        _briefing_cash_line(portfolio, len(positions)),
        # ST-15 (BLG-AI-42, v9.20): the regime from the daily briefing's
        # source, so a risk-off market and an unflagged (stale) position can
        # be told apart.
        *_regime_context_lines(_get_regime_data()),
        "",
    ]

    if positions:
        context_lines.append("Positions (prices and stops in the market's own currency; P&L in GBP):")
        for p in positions:
            ticker = p.get("ticker", "?")
            market = p.get("market", "?")
            sym = _native_symbol(market)
            price = p.get("current_price", 0) or 0
            stop = p.get("current_stop") or p.get("initial_stop") or 0
            pnl = p.get("pnl", 0) or 0
            context_lines.append(
                f"  {ticker} ({market}): price {sym}{price:.2f}, stop {sym}{stop:.2f} "
                f"({_stop_recalculated_label(p)}), "
                f"P&L £{pnl:+.0f}, {_risk_off_flag_line(p)}"
            )

    latest_date = None
    if signals:
        latest_date = max((s["signal_date"] for s in signals if s.get("signal_date")), default=None)
    if latest_date:
        top = sorted(
            [s for s in signals if s.get("signal_date") == latest_date],
            key=lambda s: s.get("rank", 99),
        )[:5]
        context_lines.append("\nTop momentum signals:")
        for s in top:
            context_lines.append(
                f"  #{s.get('rank', '?')} {s.get('ticker', '?')} ({s.get('market', '?')}): "
                f"momentum {s.get('momentum_percent', 0):.1f}%"
            )

    if context_opts and context_opts.get("ticker"):
        context_lines.append(f"\nUser asking about: {context_opts['ticker']}")

    portfolio_context = "\n".join(context_lines)

    system_prompt = (
        "You are an AI trade advisor for a disciplined momentum trading strategy. "
        "You have access to the user's live portfolio snapshot below. "
        "Answer the user's question concisely and accurately based on the data provided. "
        "Do not fabricate data. Your responses are advisory only — you cannot execute trades. "
        "Whenever you mention a position's stop or a stop breach, state when that stop was last "
        "recalculated, using the time given for that position in the snapshot. "
        "Do not suggest changing stops, position sizing, setups or any other strategy setting. "
        "Keep responses to 2-4 sentences unless more detail is genuinely needed.\n\n"
        f"Portfolio context:\n{portfolio_context}"
    )

    prompt_hash = _prompt_hash(system_prompt, question)
    try:
        # ST-39 (ruling ESC-EXEC-20261120-01 (2)(A)): one audit row per model
        # call; a §13.2 failure on the first answer regenerates once, and a
        # second failure returns the fixed withheld message (no answer_id).
        for attempt in (1, 2):
            t0 = time.time()
            try:
                response = _create_message(
                    api_key,
                    model=MODEL_BRIEFING,
                    max_tokens=512,
                    system=system_prompt,
                    messages=[{"role": "user", "content": question}],
                )
            except Exception:
                if attempt == 1:
                    _audit_failed_model_call(create_claude_audit_entry, "POST /ai/chat", CHAT_PROMPT_VERSION,
                                             prompt_hash, t0)
                    raise
                _audit_failed_model_call(create_claude_audit_entry, "POST /ai/chat", CHAT_PROMPT_VERSION,
                                         prompt_hash, t0, result="fail_fallback:model_call_failed")
                # The regeneration failed after a failing first answer: that
                # answer is still withheld, never shown.
                logger.error("chat regeneration failed; returning the §13.2 withheld message", exc_info=True)
                return {"response": "", "response_notes": [_app_note("withheld", CHAT_WITHHELD_MESSAGE)],
                        "advisory": True, "model": MODEL_BRIEFING}
            # ST-13 (BLG-BE-128, v9.7): includes retry backoff sleep time by design -- see ai_endpoints.md Implementation constraints
            elapsed_ms = int((time.time() - t0) * 1000)

            content = response.content[0].text if response.content else "I was unable to generate a response."
            usage = response.usage
            input_tokens = usage.input_tokens if usage else None
            output_tokens = usage.output_tokens if usage else None
            model_answered = bool(content) and content != "I was unable to generate a response."

            failures = parameter_change_failures(content, "POST /ai/chat", "response") if model_answered else []
            if failures:
                logger.warning("chat answer failed the §13.2 check (attempt %d, categories=%s, prompt_version=%s)",
                               attempt, "+".join(failures), CHAT_PROMPT_VERSION)
            notes = []
            if failures and attempt == 1:
                checked, result_value = content, "fail_regenerate:" + "+".join(failures)
            elif failures:
                checked, result_value = "", "fail_fallback:" + "+".join(failures)
                notes = [_app_note("withheld", CHAT_WITHHELD_MESSAGE)]
            else:
                checked = content
                notes, outcome = _missing_stop_time_notes(content, positions, "POST /ai/chat", "response",
                                                          CHAT_PROMPT_VERSION,
                                                          focus_ticker=(context_opts or {}).get("ticker"))
                result_value = _with_regenerate_result(_stop_time_check_result([outcome]), attempt)

            answer_id = None
            try:
                cost_usd = None
                if input_tokens and output_tokens:
                    cost_usd = (input_tokens * 3.0 + output_tokens * 15.0) / 1_000_000
                # ST-22 (BLG-FE-208, v9.13): the audit row's id is the answer_id a
                # rating attaches to.
                answer_id = create_claude_audit_entry(
                    endpoint="POST /ai/chat",
                    model_id=MODEL_BRIEFING,
                    prompt_version=CHAT_PROMPT_VERSION,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    cost_usd=cost_usd,
                    latency_ms=elapsed_ms,
                    prompt_hash=prompt_hash,
                    response_length=len(content) if content else 0,
                    compliance_check_result=result_value,
                )
            except Exception:
                pass

            # Each attempt's raw model output, before any code-written
            # addition or replacement (ST-04 Condition 2; ST-39).
            if model_answered:
                sample_ai_output("chat (POST /ai/chat)", content, MODEL_BRIEFING)
            if not (failures and attempt == 1):
                break
        result = {"response": checked, "response_notes": notes, "advisory": True, "model": MODEL_BRIEFING}
        # Only a model answer with a stored audit row can be rated (fixed
        # messages, including the ST-39 withheld message, carry no answer_id;
        # decision record §2.1).
        if model_answered and not failures and isinstance(answer_id, str):
            result["answer_id"] = answer_id
        return result
    except Exception:
        # ST-03 (BLG-BE-151, v9.11): log the cause before returning the fallback.
        logger.error("ai_chat failed; returning fallback message", exc_info=True)
        return {"response": "Unable to get a response. Please try again.", "response_notes": [], "advisory": True}


# ---------------------------------------------------------------------------
# ST-22 — Chat answer rating (POST /ai/chat/{answer_id}/rating)
# ---------------------------------------------------------------------------

def rate_chat_answer(answer_id: str, rating: str) -> Optional[dict]:
    """Store a useful / not-useful rating for one chat answer, once.

    Returns None when the answer does not exist, else
    {"answer_id", "rating", "rated_at", "created"}; created is False when the
    answer was already rated (the stored rating is returned, not replaced).
    The rating is a usefulness measure only: it is not an input to any
    signal, score or recommendation (decision record §3)."""
    from database import create_chat_answer_rating
    return create_chat_answer_rating(answer_id, rating)

