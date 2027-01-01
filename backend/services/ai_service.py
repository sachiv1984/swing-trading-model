"""
AI Service

Provides journal summarisation, daily briefing, and chat advisory via Anthropic.
AI output is display-only — must NOT be used in any signal, scoring,
or recommendation pipeline. SRB-v1.7 CONDITIONALLY COMPLIANT.

Contract: docs/specs/api_contracts/ai_endpoints.md v1.31

Post-generation stop-time check (ST-04, BLG-AI-10, v9.12; AI Compliance &
Governance Officer ruling, ESC-EXEC-20261013-01): when a briefing or chat
response cites a position's stop without its recalculation time, code
returns _stop_time_note()'s sentence as a note beside that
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
from services.trading_change_check import check_sentences
from utils.ai_text_marks import without_marks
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
# Briefing and chat v1.7 (ST-74, BLG-AI-56, v9.23): a stop in grace is given as
# the initial stop, held during the grace period, and the model told to say so.
BRIEFING_PROMPT_VERSION = "v1.7"
CHAT_PROMPT_VERSION = "v1.7"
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


def _held_in_grace(position: dict) -> bool:
    """Whether the stop has no recalculation time because the strategy holds
    it at its initial level in grace (strategy_rules.md §6.2)."""
    return not position.get("stop_calculated_at") and live_holding_days(position) < GRACE_PERIOD_DAYS


def _stop_recalculated_label(position: dict) -> str:
    """ST-08 (BLG-BE-141, v9.11): when the quoted stop was last recalculated
    (`positions.stop_calculated_at`, DS-22). With none, a stop in grace is said
    to be held by rule, with the day as Positions counts it (entry day is Day 1;
    ST-74, BLG-AI-56, v9.23; ruling DEL-20270101-02). After grace it has "not
    been recalculated since entry"."""
    ts = position.get("stop_calculated_at")
    if not ts:
        if not _held_in_grace(position):
            return "stop not recalculated since entry"
        day_known = bool(position.get("entry_date")) or position.get("holding_days") is not None
        day = f" (Day {live_holding_days(position) + 1} of {GRACE_PERIOD_DAYS})" if day_known else ""
        return f"initial stop, held during the grace period{day}"
    if isinstance(ts, str):
        try:
            ts = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except ValueError:
            return f"stop last recalculated {ts}"
    return f"stop last recalculated {_as_utc(ts).strftime('%Y-%m-%d %H:%M')} UTC"


def _stop_time_note(ticker: str, position: dict) -> str:
    """The app's own sentence about one stop's recalculation time."""
    label = _stop_recalculated_label(position)
    return f"{ticker}'s stop is its {label}." if _held_in_grace(position) else f"{ticker} {label}."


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
# The stop, not the position, is said to be held in grace, in the model's own words.
# Strict on purpose: a joined clause ("below its stop but is held") may be about the
# position, and a wrong miss only adds the app's note.
_HELD_IN_GRACE_RE = re.compile(
    r"\bstop\b(?:(?!\b(?:and|but|while|so|as|because|yet|though|although|not|never|no\s+longer)\b|n[\'\u2019]t\b|;|\bit\s+(?:is|stays|remains)\b|\bshares?\b|\bpositions?\s+(?:(?!is\b)\w+\s+)?(?:held|kept)\b|(?<!for )(?<!on )\b(?:the|your|this)\s+position\b)(?:[^.!?\n]|\.(?=\d))){0,60}?\b(?:held|fixed|kept|unchanged)\b(?:[^.!?\n]|\.(?=\d)){0,40}?\bgrace\b"
    r"|\bgrace\b(?:[^.!?\n]|\.(?=\d)){0,60}?\bstop\b(?:(?!\b(?:and|but|while|so|as|because|yet|though|although|not|never|no\s+longer)\b|n[\'\u2019]t\b|;|\bit\s+(?:is|stays|remains)\b|\bshares?\b|\bpositions?\s+(?:(?!is\b)\w+\s+)?(?:held|kept)\b|(?<!for )(?<!on )\b(?:the|your|this)\s+position\b)(?:[^.!?\n]|\.(?=\d))){0,30}?\b(?:held|fixed|kept|unchanged)\b", re.IGNORECASE)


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


# Tickers that are also everyday words: in a question these count only in capitals.
_WORD_TICKERS = frozenset("""
    ACT AGE AIR ALL ALLY AM AN ANY ARE AS AT BE BEST BIG BILL BOOT BOX BY CAN CAR CARE CASH CAT COIN COST DASH DATE DAY
    DO DUE EAT EVER FAST FIVE FLOW FOR FUN GAP GLAD GO GOOD HAND HAS HE HEAR HI HOLD HOME HOOD HOPE IF IN IS IT KEY
    LAND LIFE LOAD LOVE LOW MA MAIN MAN MAR MAT ME MET MIND MY NET NEWS NEXT NICE NO NOTE NOW OF ON ONE OPEN OR OUT
    PATH PEAK PEN PINS PLAY PM POOL POST PUMP REAL RISK ROCK ROOT RUN SAFE SEE SELL SHOP SITE SNAP SO SPOT STOP TAP TEAM
    TELL THE TO TRADE TRUE TWO UP VERY WE WELL WIN WOOD WORK YOU""".split())


def _asked_about(ticker: str, question: Optional[str]) -> bool:
    """True when the user's question names the ticker, in any case: "how is
    wdc doing?". One letter, or an everyday word, counts only in capitals."""
    if _ticker_in(ticker, question or ""):
        return True
    bare = _normalise_ticker(ticker)
    if not bare or len(bare) < 2 or bare in _WORD_TICKERS or bare in _NON_TICKER_WORDS:
        return False
    return any(question[max(0, m.start() - 1):m.start()] not in ("'", "\u2019")
               for m in _ticker_matches(ticker, (question or "").upper()))


def _ticker_matches(ticker: str, sentence: str) -> list:
    """Whole-word matches of the ticker's normalised form, with or without a
    ".L" suffix (ST-15): a held `VOD.L` is cited by "VOD" and the reverse."""
    bare = _normalise_ticker(ticker)
    if not bare:
        return []
    return list(re.finditer(rf"(?<![A-Za-z0-9.]){re.escape(bare)}(?:\.L)?(?![A-Za-z0-9])", sentence))


def _ticker_in(ticker: str, sentence: str) -> bool:
    return bool(_ticker_matches(ticker, sentence))


def _stop_time_present(text: str, position: dict) -> bool:
    date = _stop_time_date(position)
    if date:
        return date in text
    raw = position.get("stop_calculated_at")
    if isinstance(raw, str) and raw:
        # Unparseable timestamp: the label quotes it raw, so look for it raw.
        return raw in text
    wording = _HELD_IN_GRACE_RE if _held_in_grace(position) else _NOT_RECALCULATED_RE
    return wording.search(text) is not None


def _app_note(kind: str, text: str) -> dict:
    """One code-written note, returned beside the model text it belongs to and
    never inside it (ST-08, BLG-UX-07, v9.21; ai_endpoints.md §App-written
    notes). kind: stop_time, stop_breach, ticker_outside_context or
    withheld."""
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
    condition 3 as amended by ESC-EXEC-20261030-03). A cited position whose
    stop_calculated_at date appears nowhere in the field (or, when NULL, the
    wording _stop_recalculated_label gives it) gets a stop_time note. Fails
    open."""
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
            return [_app_note("stop_time", _stop_time_note(t, by_ticker[t]))
                    for t in missing], "appended"
        return [], "unattributed" if unattributed else None
    except Exception:
        logger.error("stop-time check failed for %s %s; response returned unchanged", endpoint, field, exc_info=True)
        return [], "error"


# ─── ST-79 (BLG-AI-51, v9.22): stop breaches, in the briefing and the chat ─

def _price_and_stop(position: dict) -> tuple:
    """(price, stop) in the market's own currency; 0.0 for one not stored."""
    return (float(position.get("current_price") or 0),
            float(position.get("current_stop") or position.get("initial_stop") or 0))


def _stop_breach(position: dict) -> Optional[str]:
    """"grace" (days 0-9: the stop is not enforced, strategy_rules.md §6.2) or
    "breached" when the stored price is at or below the stop, else None. None
    too while a split is unconfirmed: the two are then on different share
    bases, and no stop exit applies (§9.1)."""
    price, stop = _price_and_stop(position)
    if position.get("split_pending") or not (0 < price <= stop):
        return None
    return "grace" if live_holding_days(position) < GRACE_PERIOD_DAYS else "breached"


def _stop_breach_label(position: dict) -> Optional[str]:
    """The breach as the briefing's and the chat's data both word it."""
    state = _stop_breach(position)
    if state == "grace":
        left = GRACE_PERIOD_DAYS - live_holding_days(position)
        return f"STOP BREACH (grace {left}d remaining — stop not enforced, do not force exit yet)"
    return "STOP BREACH" if state else None


def _stop_gap_label(position: dict, symbol: str) -> str:
    """The gap between price and stop, computed here so that the chat never
    works out its own: "price is $12.30 (3.1% of the stop) above its stop"."""
    price, stop = _price_and_stop(position)
    if position.get("split_pending"):
        return "gap to stop not available until the detected split is confirmed"
    if price <= 0 or stop <= 0:
        return "gap to stop not available"
    if price == stop:
        return "price is exactly at its stop"
    gap = abs(price - stop)
    amount = f"{symbol}{gap:.2f}" if gap >= 0.005 else f"less than {symbol}0.01"
    return (f"price is {amount} ({gap / stop * 100:.1f}% of the stop) "
            f"{'above' if price > stop else 'below'} its stop")


# Wording that says a price reached its stop. Not "near", "above" or "close
# to", nor a bare "at the stop" ("exits happen at the stop").
_TO_STOP = r"\s+(?:(?:its|their|the|your|that|a|trailing|current|initial|own|[A-Z][\w.]*'s|[$£]?\d[\d.,]*)\s+){0,3}stops?\b"
_SAYS_BREACH_RE = re.compile(
    r"\bbreach(?:ed|es|ing)?\b"
    rf"|\b(?:below|beneath|through|past|hit|crossed|reached|touched|triggered){_TO_STOP}"
    rf"|(?:\b(?:is|are|trad(?:es|ing)|sits?|now|currently|exactly|right|price)|[$£]\d[\d.,]*)\s+(?:at|under){_TO_STOP}"
    r"|\bstops?\s+(?:(?:has|have|had|was|were|is|are|been|already)\s+){0,3}(?:hit|crossed|reached|triggered)\b",
    re.IGNORECASE)
# Wording around it that makes it a denial, a condition or a past event. The
# note is then added.
_NOT_A_BREACH_BEFORE_RE = re.compile(
    r"(?:\b(?:not|no|never|none|nor|cannot|without|if|unless|until|should|would|could|may|might|when|whether|above|near"
    r"|any|approach\w*|avoid\w*|toward\w*|potential|possible|out\s+of|risk\s+of"
    r"|(?:far|away|safe|clear|protected)\s+(?:from|of)|unlikely|rarely|zero|previously|clos(?:e|er|ing)\s+(?:to|in))\b|n't\b)"
    r"[^,;:]{0,40}$", re.IGNORECASE)
_NOT_A_BREACH_AFTER_RE = re.compile(
    r"[^;:]{0,60}?\b(?:recover\w*|rallied|rebounded|unlikely|last\s+(?:week|month|quarter|year)|no\s+longer(?!\s+protected)|(?:not|never)\s+(?:yet\s+)?(?:occurred|happened|taken\s+place"
    r"|been\s+(?:hit|breached|reached|crossed|triggered)))\b", re.IGNORECASE)
_TICKER_LIST_GAP_RE = re.compile(r"(?:'s)?(?:\s*\([A-Z]{2}\))?(?:\s*,)?\s*(?:(?:and|or|&)\s+)?")
_ABOUT_NEXT_TICKER_RE = re.compile(r"\s+(?:on|in|for|at|of)\s+(?:the\s+)?")


def _breach_wording(sentence: str) -> list:
    """The matches in `sentence` that state a breach."""
    return [m for m in _SAYS_BREACH_RE.finditer(sentence)
            if not _NOT_A_BREACH_BEFORE_RE.search(sentence[:m.start()])
            and not _NOT_A_BREACH_AFTER_RE.match(sentence, m.end())]


def _tickers_named(sentence: str, tickers: list) -> list:
    """(start, end, ticker) of each ticker named, in order; the ticker is None
    for one that is not held."""
    named = [(m.start(), m.end(), t) for t in tickers for m in _ticker_matches(t, sentence)]
    named += [(m.start(), m.end(), None) for m in _TICKER_TOKEN_RE.finditer(sentence)
              if not _is_non_ticker(m, sentence) and not any(a < m.end() and m.start() < b for a, b, _ in named)]
    return sorted(named, key=lambda n: n[:2])


def _tickers_said_breached(text: str, tickers: list) -> set:
    """The held tickers the text says are at or past their stop. In a sentence
    naming several, the wording belongs to the ticker (or list of tickers)
    just before it, unless "on <TICKER>" follows it or none comes before; in
    one naming none, to the last ticker named. When unsure a ticker is left
    out, and gets the note."""
    said, last = set(), None
    for sentence in _SENTENCE_SPLIT_RE.split(text):
        named = _tickers_named(sentence, tickers)
        for m in _breach_wording(sentence):
            before = [n for n in named if n[1] <= m.start()][::-1]
            after = [n for n in named if n[0] >= m.end()]
            follows = after and _ABOUT_NEXT_TICKER_RE.fullmatch(sentence[m.end():after[0][0]])
            run = after if follows or not before else before
            if not run:
                said.add(last)
                continue
            said.add(run[0][2])
            for a, b in zip(run, run[1:]):
                first, second = sorted((a, b), key=lambda n: n[:2])
                if not _TICKER_LIST_GAP_RE.fullmatch(sentence[first[1]:second[0]]):
                    break
                said.add(b[2])
        if named:
            last = named[-1][2]
    return said - {None}


def _stop_breach_notes(text, positions: list, focus_ticker: Optional[str] = None,
                       question: Optional[str] = None) -> list:
    """One stop_breach note for each ticker with a breached position that the
    chat answer is about without saying so. It is about every held ticker it
    names. When it names no held ticker, it is about `focus_ticker`
    (context.ticker), or else the held tickers the question names. Wording
    ruled in DEL-20261230-02. Fails open."""
    if not isinstance(text, str) or not text:
        return []
    try:
        plain = without_marks(text).replace("\u2019", "'")
        rows = {}  # two open positions can share a ticker
        for p in positions or []:
            if _normalise_ticker(p.get("ticker")):
                rows.setdefault(_normalise_ticker(p["ticker"]), []).append(p)
        held = {n: ps[0]["ticker"] for n, ps in rows.items()}
        about = {t for t in held.values() if _ticker_in(t, plain)}
        if about:
            said = _tickers_said_breached(plain, list(held.values()))
        else:
            focus = held.get(_normalise_ticker(focus_ticker))
            about = {focus} if focus else {t for t in held.values() if _asked_about(t, question)}
            # "It is below its stop" says so only when one position is asked
            # about, and no other ticker has been named by then.
            said = set()
            for sentence in _SENTENCE_SPLIT_RE.split(plain) if len(about) == 1 else ():
                if _tickers_named(sentence, []):
                    break
                if _breach_wording(sentence):
                    said = about
        notes = []
        for n, ticker in held.items():
            states = {_stop_breach(p) for p in rows[n]} - {None}
            if not states or ticker not in about or ticker in said:
                continue
            state = "breached" if "breached" in states else "grace"
            logger.warning("stop-breach check: endpoint=POST /ai/chat ticker=%s state=%s action=note_added "
                           "prompt_version=%s", ticker, state, CHAT_PROMPT_VERSION)
            notes.append(_app_note("stop_breach", f"{ticker}'s price is at or below its stop."
                                   + (" Stops are not enforced during the grace period." if state == "grace" else "")))
        return notes
    except Exception:
        logger.error("stop-breach check failed; answer returned without its note", exc_info=True)
        return []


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


# ─── §13.2 output-language checks ─────────────────────────────────────────
# ST-18 (BLG-AI-15, v9.13; ruling ESC-EXEC-20261027-03 (A)): a journal summary
# fails on the debrief's prescriptive scan or on wording that suggests changing
# stops, sizing or setups. Regenerate once, then return the code-written
# fallback, as the debrief and monthly narrative do. The trading-change check
# itself is services/trading_change_check.py (ST-77, BLG-AI-43, v9.22).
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
    if scan_prescriptive(text):
        found.append("prescriptive")
    # BLG-AI-48 (v9.21; ruling DEL-20261223-11): the briefing's check, so a
    # sentence that negates or declines a change passes here too. The
    # exemption covers a summary whose every change word is negated or
    # declined. Any other one beside it may carry the advice, so the summary
    # is withheld.
    results = _trading_change_results(text, "POST /ai/journal-summary", "summary")
    if any(r.advice for r in results) or (
            any(r.exempted for r in results) and any(r.change_word_left for r in results)):
        found.append("trading_change")
    return found


# ─── ST-39 (BLG-AI-29, v9.18): §13.2 check on the daily briefing and chat ──
# strategy_rules.md §13.2: AI-written text describing the user's data,
# naming the daily briefing and chat, must not suggest changing stops,
# position sizing, setups or any other strategy parameter. AI Compliance &
# Governance Officer ruling ESC-EXEC-20261120-01: (1)(a) the trading_change
# category only (services/trading_change_check.py), so a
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
        if any(_stop_breach(p) == "breached" for p in held):
            return BRIEFING_EXIT_STOP
    return BRIEFING_ACTION_WITHHELD


def _trading_change_results(text: str, endpoint: Optional[str], field: Optional[str]) -> list:
    """The trading-change result of each sentence. Each exempted sentence is
    logged (endpoint, field, action=negation_exempt; never model text), as
    the AI Compliance & Governance Officer's confirmation of the exemption
    requires (ESC-EXEC-20261120-01, 2026-11-20)."""
    results = check_sentences(without_marks(text))
    for r in results:
        if r.exempted:
            logger.warning("§13.2 check: endpoint=%s field=%s action=negation_exempt", endpoint, field)
    return results


def parameter_change_failures(text, endpoint: Optional[str] = None, field: Optional[str] = None) -> list:
    """The failed §13.2 categories for one AI-written text ([] passes),
    checked per sentence (";" ends one too). A sentence that only negates or
    declines a change ("Your stop should not be moved.", "I cannot suggest
    whether stops should be tightened.") passes; advice beside it fails."""
    if not isinstance(text, str) or not text:
        return []
    return ["trading_change"] if any(r.advice for r in _trading_change_results(text, endpoint, field)) else []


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
            risk_off = bool(p.get("risk_off_exit", False))
            # Live calendar days, the entry day included (BLG-BE-153, BLG-BE-252).
            breach = _stop_breach_label(p)
            alerts = [breach] if breach else []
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
        "recalculated, using the time given for that position in the snapshot, or, where the snapshot says "
        "so, that it is its initial stop, held during the grace period. "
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
            breach = _stop_breach_label(p)  # ST-79: the briefing's own wording
            context_lines.append(
                f"  {ticker} ({market}): price {sym}{price:.2f}, stop {sym}{stop:.2f} "
                f"({_stop_recalculated_label(p)}), "
                f"P&L £{pnl:+.0f}, {_risk_off_flag_line(p)}; {_stop_gap_label(p, sym)}"
                f"{f' [{breach}]' if breach else ''}"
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
        "recalculated, using the time given for that position in the snapshot, or, where the snapshot says "
        "so, that it is its initial stop, held during the grace period. "
        # ST-79 (BLG-AI-51, v9.22)
        "If a position is marked STOP BREACH, say that its price is at or below its stop whenever you mention "
        "that position, and if it is in its grace period, that stops are not enforced yet. "
        "Give the gap between a price and its stop only as the snapshot states it: never calculate one yourself. "
        "Do not suggest changing stops, position sizing, setups or any other strategy setting. "
        # ST-78 (BLG-AI-46, v9.22): the rule's answer, never the assistant's own.
        "If the user asks whether to exit, buy or hold, report what the strategy rule says and whether the "
        "position is flagged, for example: \"Strategy rule §8.2 calls for an exit while SPY is below its "
        "200-day average; WDC is flagged.\" Do not answer \"yes\" or \"no\", or say \"you should\", in your own voice: "
        "the decision is the user's. "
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
                if model_answered:
                    notes = _stop_breach_notes(content, positions, (context_opts or {}).get("ticker"), question) + notes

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

