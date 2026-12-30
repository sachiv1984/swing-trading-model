"""
ST-79 (BLG-AI-51, EPIC-06, v9.22) — the chat always says when a position's
stop has been breached.

The briefing and the chat word a breach through one function; the chat's data
states the gap between price and stop; and an answer about a breached position
that does not say so gets a stop_breach note (wording: DEL-20261230-02).
Breach: price at or below the stop. Grace: days 0 to 9 (strategy_rules.md §6.2).
Model call mocked.
"""
import json
import sys
from unittest.mock import MagicMock, patch

import pytest

# Rows as get_positions returns them: native prices, pnl in GBP, live days from holding_days here.
_WDC = {"ticker": "WDC", "market": "US", "current_price": 48.45, "current_stop": 51.0, "pnl": -20.0, "pnl_pct": -5.0,
        "holding_days": 14, "risk_off_exit": False, "stop_calculated_at": None}
_NVDA = {**_WDC, "ticker": "NVDA", "current_price": 470.0, "current_stop": 450.0, "pnl": 40.0}
_BARC = {**_WDC, "ticker": "BARC.L", "market": "UK", "current_price": 2.61, "current_stop": 2.61}

BREACHED = "{}'s price is at or below its stop."
IN_GRACE = BREACHED + " Stops are not enforced during the grace period."


@pytest.fixture
def db(database_stub):
    sys.modules["database"] = database_stub
    database_stub.get_portfolio.return_value = {"id": "p-001", "cash": 5000, "initial_cash": 10000}
    database_stub.get_signals.return_value = []
    return database_stub


def _run(db, func, positions, text, *args):
    from services import ai_service
    db.get_positions.return_value = [dict(p) for p in positions]
    resp = MagicMock()
    resp.content = [MagicMock(text=text)]
    resp.usage = MagicMock(input_tokens=1, output_tokens=1)
    with patch.object(ai_service, "_create_message", return_value=resp) as create, \
         patch.object(ai_service, "_get_regime_data", return_value=None), \
         patch.object(ai_service, "sample_ai_output"), \
         patch.dict("os.environ", {"ANTHROPIC_API_KEY": "k"}):
        result = getattr(ai_service, func)(*args)
    return result, create.call_args.kwargs


def _chat(db, positions, text="Nothing to add.", ticker=None):
    return _run(db, "ai_chat", positions, text, "How is it doing?", {"ticker": ticker} if ticker else None)


def _breach_notes(result):
    return [n["text"] for n in result["response_notes"] if n["kind"] == "stop_breach"]


def _line(prompt, ticker):
    return next(x for x in prompt.splitlines() if x.strip().lstrip("- ").startswith(f"{ticker} ("))


@pytest.mark.parametrize("change, expected", [
    ({"holding_days": 10}, "[STOP BREACH]"),
    ({"holding_days": 9}, "[STOP BREACH (grace 1d remaining — stop not enforced, do not force exit yet)]"),
    ({"holding_days": 0}, "[STOP BREACH (grace 10d remaining — stop not enforced, do not force exit yet)]"),
    ({"current_price": 51.0}, "[STOP BREACH]"),          # at the stop
    ({"current_price": 51.01}, None),
    ({"current_price": None}, None),
    ({"current_stop": None, "initial_stop": None}, None),
    ({"current_stop": None, "initial_stop": 50.0}, "[STOP BREACH]"),
    ({"split_pending": True}, None),                      # §9.1
])
def test_briefing_and_chat_mark_the_same_breach(db, change, expected):
    row = {**_WDC, **change}
    _, chat = _chat(db, [row])
    _, briefing = _run(db, "generate_daily_briefing", [row], json.dumps({"summary": "One position.", "actions": []}))
    for line in (_line(chat["system"], "WDC"), _line(briefing["messages"][0]["content"], "WDC")):
        assert (expected in line) if expected else ("STOP BREACH" not in line)


@pytest.mark.parametrize("row, expected", [
    (_WDC, "price is $2.55 (5.0% of the stop) below its stop"),
    (_NVDA, "price is $20.00 (4.4% of the stop) above its stop"),
    (_BARC, "price is exactly at its stop"),
    ({**_WDC, "current_price": 0}, "gap to stop not available"),
    ({**_WDC, "split_pending": True}, "gap to stop not available until the detected split is confirmed"),
])
def test_chat_data_states_the_gap(db, row, expected):
    _, sent = _chat(db, [row])
    assert expected in _line(sent["system"], row["ticker"])


def test_chat_prompt_instructions(db):
    _, sent = _chat(db, [_WDC])
    assert "never calculate one yourself" in sent["system"]
    assert "If a position is marked STOP BREACH, say that its price is at or below its stop whenever" in sent["system"]


@pytest.mark.parametrize("text, noted", [
    ("WDC is down 5% since entry.", ["WDC"]),
    ("WDC's stop was last raised in March.", ["WDC"]),
    ("WDC is near its stop.", ["WDC"]),
    ("WDC has not breached its stop.", ["WDC"]),
    ("If WDC falls below its stop, §8.1 applies.", ["WDC"]),
    ("NVDA is steady while WDC slipped.", ["WDC"]),
    ("NVDA is below its stop and WDC slipped.", ["WDC"]),
    ("WDC slipped. NVDA is below its stop.", ["WDC"]),
    ("WDC's risk at its current stop is £50.", ["WDC"]),
    ("WDC is safe; exits happen at the stop.", ["WDC"]),
    ("WDC is down. TSLA breached its stop last week.", ["WDC"]),
    ("WDC slipped while TSLA is below its stop.", ["WDC"]),
    ("A stop breach has not occurred for WDC.", ["WDC"]),
    ("WDC is approaching a stop breach.", ["WDC"]),
    ("WDC has avoided a stop breach.", ["WDC"]),
    ("WDC hit its stop last month but recovered.", ["WDC"]),
    ("WDC isn\u2019t below its stop.", ["WDC"]),
    ("NVDA is down 5%, and there is a stop breach on WDC.", []),
    ("WDC is down 5%, and there is a stop breach on NVDA.", ["WDC"]),
    ("WDC\u2019s price is below WDC\u2019s stop.", []),
    ("WDC is below its stop, but stops are not enforced during grace.", []),
    ("WDC is at its stop.", []),
    ("WDC is at or below its stop.", []),
    ("WDC's price is $2.55 below its stop.", []),
    ("**WDC** has a **stop breach**.", []),
    ("WDC is at $48.45. Its stop has been breached.", []),
    ("WDC fell through its $51.00 stop.", []),
    ("WDC's stop was hit.", []),
    ("Breached stops: WDC.", []),
    ("NVDA and WDC are both below their stops.", []),
    # Playing the breach down is not saying it.
    ("WDC is far from breaching its stop.", ["WDC"]),
    ("WDC is $2.55 away from breaching its stop.", ["WDC"]),
    ("A breach is unlikely for WDC.", ["WDC"]),
    ("WDC is safe from a breach.", ["WDC"]),
    ("WDC hit its stop last month and has since rallied.", ["WDC"]),
    ("WDC has breached its stop and is no longer protected by the grace period.", []),
    ("NVDA is above its stop.", []),
    ("Your cash is £5,000.", []),
])
def test_note_when_the_answer_leaves_the_breach_out(db, text, noted):
    result, _ = _chat(db, [_NVDA, _WDC], text)
    assert result["response"] == text
    assert _breach_notes(result) == [BREACHED.format(t) for t in noted]


def test_note_in_grace_and_on_the_ninth_and_tenth_day(db):
    for days, wording in ((0, IN_GRACE), (9, IN_GRACE), (10, BREACHED)):
        result, _ = _chat(db, [{**_WDC, "holding_days": days}], "WDC is down 5%.")
        assert _breach_notes(result) == [wording.format("WDC")]


def test_one_note_per_position_before_the_stop_time_notes(db):
    text = "WDC slipped and BARC.L fell. WDC's stop was set at entry."
    result, _ = _chat(db, [_WDC, _BARC], text)
    assert [n["kind"] for n in result["response_notes"]] == ["stop_breach", "stop_breach", "stop_time"]
    assert _breach_notes(result) == [BREACHED.format("WDC"), BREACHED.format("BARC.L")]


def test_uk_ticker_named_without_its_suffix(db):
    result, _ = _chat(db, [_BARC], "BARC is down 5%.")
    assert _breach_notes(result) == [BREACHED.format("BARC.L")]


def test_question_from_a_position_when_the_answer_names_no_ticker(db):
    result, _ = _chat(db, [_NVDA, _WDC], "It is down 5% since entry.", ticker="WDC")
    assert _breach_notes(result) == [BREACHED.format("WDC")]
    result, _ = _chat(db, [_NVDA, _WDC], "It is below its stop.", ticker="WDC")
    assert _breach_notes(result) == []
    result, _ = _chat(db, [_NVDA, _WDC], "NVDA is up.", ticker="WDC")
    assert _breach_notes(result) == []


def test_question_that_names_the_position_when_the_answer_does_not(db):
    from services.ai_service import _stop_breach_notes
    def kinds(answer, question):
        return [n["text"] for n in _stop_breach_notes(answer, [_NVDA, _WDC, _BARC], None, question)]
    assert kinds("It is down 5% since entry.", "How is WDC doing?") == [BREACHED.format("WDC")]
    assert kinds("It is below its stop.", "How is WDC doing?") == []
    assert kinds("One is below its stop.", "How are WDC and BARC doing?") == [
        BREACHED.format("WDC"), BREACHED.format("BARC.L")]
    assert kinds("It is up.", "How is NVDA doing?") == []
    # In any case, and whatever acronym the answer holds.
    for answer, question in (("It is down 5%.", "how is wdc doing?"), ("It is down 5%.", "should i exit wdc?"),
                             ("It is down 5% since the FDA news.", "How is WDC doing?"),
                             ("TSLA is below its stop.", "how are wdc and tsla?"),
                             ("TSLA is down 3%. It is below its stop.", "how are wdc and tsla?")):
        assert kinds(answer, question) == [BREACHED.format("WDC")], answer
    it = {**_WDC, "ticker": "IT"}
    assert _stop_breach_notes("Cash is fine.", [it], None, "how is it going?") == []
    assert len(_stop_breach_notes("Down 5%.", [it], None, "How is IT doing?")) == 1
    for ticker, question in (("T", "why don't you know my cash?"), ("MET", "has my target been met?"),
                             ("PM", "any news at 3 pm?"), ("MA", "is it over the 200-day ma?"),
                             ("LL", "what'll happen?")):
        assert _stop_breach_notes("Cash is fine.", [{**_WDC, "ticker": ticker}], None, question) == [], ticker


@pytest.mark.parametrize("days, wording", [(14, BREACHED), (3, IN_GRACE)])
def test_two_positions_sharing_a_ticker(db, days, wording):
    rows = [{**_WDC, "current_price": 60.0}, {**_WDC, "holding_days": days}]
    result, _ = _chat(db, rows, "WDC is down.")
    assert _breach_notes(result) == [wording.format("WDC")]


def test_the_route_returns_every_note_kind():
    from fastapi.testclient import TestClient
    from main import app
    from routers import ai
    kinds = ["stop_breach", "stop_time", "ticker_outside_context", "withheld"]
    answer = {"response": "WDC is down 5%.", "advisory": True, "model": "m",
              "response_notes": [{"kind": k, "text": "t"} for k in kinds]}
    with patch.object(ai, "ai_chat", return_value=answer, create=True), \
         patch("services.ai_service.ai_chat", return_value=answer):
        r = TestClient(app, raise_server_exceptions=False).post("/ai/chat", json={"question": "How is WDC doing?"})
    assert r.status_code == 200, r.text
    assert [n["kind"] for n in r.json()["response_notes"]] == kinds


def test_no_note_while_a_split_is_unconfirmed(db):
    result, _ = _chat(db, [{**_WDC, "split_pending": True}], "WDC is down 5%.")
    assert _breach_notes(result) == []


def test_no_note_on_a_withheld_answer(db):
    result, _ = _chat(db, [_WDC], "You should lower the WDC stop.")
    assert result["response"] == ""
    assert [n["kind"] for n in result["response_notes"]] == ["withheld"]


def test_check_fails_open(db):
    from services import ai_service
    with patch.object(ai_service, "_tickers_said_breached", side_effect=RuntimeError("boom")):
        result, _ = _chat(db, [_WDC], "WDC is down 5%.")
    assert result["response"] == "WDC is down 5%." and _breach_notes(result) == []
