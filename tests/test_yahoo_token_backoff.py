"""
ST-20 (BLG-OPS-226, EPIC-04, v9.20): Yahoo token back-off.

From 2026-12-02 04:51 UTC Yahoo refused every session-token ("getcrumb")
request from production, so every Ticker.info and calendar lookup failed and,
not being cached, was sent again on every page load: 286 and 317 Yahoo
failures in the weeks to 2026-12-14 and 2026-12-21 against a baseline of 21.

Once token requests have failed on two lookups 60 s to 6 h apart with no
token in between, utils/yahoo_info sends no lookup until 24 hours after the
latest refusal (Infrastructure & Operations Owner ruling, 2026-12-22):
`call_with_slot` raises YahooTokenBackoff, a YahooInfoBusy, which callers
already show as "unknown". One lookup's failures (a network blip) do not
start it, nor do two unrelated blips hours apart. A token issued later ends it. The token results are also read from
api_call_log, so the window survives the free instance's sleep and restart;
a failed read sends lookups as before.

No network and no database: database reads are patched. The SQL itself is
in tests/test_yahoo_token_results_postgres.py (Phase B).
"""
import threading
import time
from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

import pytest

import services.earnings_service as earnings_service
import services.sector_service as sector_service
from utils import api_attribution, yahoo_info

DAY = yahoo_info.TOKEN_BACKOFF_SECONDS
T0 = 1_800_000_000.0  # a fixed epoch second
CRUMB_URL = "https://query1.finance.yahoo.com/v1/test/getcrumb"
QUOTE_SUMMARY_URL = "https://query2.finance.yahoo.com/v10/finance/quoteSummary/WDC"
USABLE_INFO = {"quoteType": "EQUITY", "sector": "Technology", "industry": "Computer Hardware"}


def _stored(refusals=(), ok=None):
    """A get_yahoo_token_results answer: epoch seconds -> UTC datetimes."""
    def to_dt(value):
        return None if value is None else datetime.fromtimestamp(value, tz=timezone.utc)
    return {"last_ok": to_dt(ok), "refusals": [to_dt(t) for t in refusals]}


def _refuse_confirmed(at=None):
    """Two refused lookups a minute apart, the second at `at` (default now)."""
    at = time.time() if at is None else at
    yahoo_info.note_token_refused(now=at - yahoo_info.TOKEN_CONFIRM_SECONDS)
    yahoo_info.note_token_refused(now=at)


@pytest.fixture(autouse=True)
def nothing_stored():
    """By default api_call_log holds no token result; tests that need one patch it."""
    with patch("database.get_yahoo_token_results", return_value=_stored()):
        yield


# ---------------------------------------------------------------------------
# The window: when a back-off is active
# ---------------------------------------------------------------------------

C = 60  # TOKEN_CONFIRM_SECONDS
H6 = 6 * 3600  # TOKEN_CONFIRM_MAX_SECONDS


@pytest.mark.parametrize("events,now,active", [
    ([], T0, False),                                                  # nothing seen
    ([("refused", T0)], T0, False),                                   # one lookup: not confirmed
    ([("refused", T0), ("refused", T0 + 2)], T0 + 3, False),          # one lookup's 3 attempts (a blip)
    ([("refused", T0), ("refused", T0 + C - 1)], T0 + C, False),      # 59 s apart: not confirmed
    ([("refused", T0), ("refused", T0 + C)], T0 + C, True),           # exactly 60 s apart: confirmed
    ([("refused", T0), ("refused", T0 + C)], T0 + C + DAY - 1, True), # last second of the window
    ([("refused", T0), ("refused", T0 + C)], T0 + C + DAY, False),    # exactly 24 h after the latest: over
    ([("refused", T0), ("refused", T0 + C), ("ok", T0 + 2 * C)], T0 + 3 * C, False),  # a later token ends it
    ([("ok", T0), ("refused", T0 + C), ("refused", T0 + 2 * C)], T0 + 3 * C, True),   # an earlier token does not
    ([("refused", T0), ("ok", T0 + 1), ("refused", T0 + C)], T0 + C, False),          # a token between restarts the run
    ([("refused", T0), ("refused", T0 + C), ("ok", T0 + C)], T0 + C + 1, False),      # same instant: ok wins
    ([("refused", T0), ("refused", T0 + C), ("refused", T0 + 3600)], T0 + C + DAY + 1, True),  # a later refusal extends it
    ([("refused", T0), ("refused", T0 + H6)], T0 + H6, True),           # exactly 6 h apart: confirmed
    ([("refused", T0), ("refused", T0 + H6 + 1)], T0 + H6 + 1, False),  # two blips more than 6 h apart
    ([("refused", T0), ("refused", T0 + 2), ("refused", T0 + 7 * 3600)], T0 + 7 * 3600, False),  # blip, then another 7 h later
], ids=["none", "one-lookup", "blip", "59s", "60s", "last-second", "exactly-24h",
        "ok-after", "ok-before", "ok-between", "same-instant", "extended",
        "6h", "over-6h", "blips-7h-apart"])
def test_backoff_window(events, now, active):
    for kind, at in events:
        (yahoo_info.note_token_refused if kind == "refused" else yahoo_info.note_token_ok)(now=at)
    until = yahoo_info.token_backoff_until(now=now, refresh=False)
    assert (until is not None) is active
    if active:
        last_refusal = max(at for kind, at in events if kind == "refused")
        assert until == last_refusal + DAY


def test_an_unconfirmed_later_refusal_does_not_extend_the_window():
    """The window runs from the latest *confirmed* refusal."""
    for at in (T0, T0 + C, T0 + C + 7 * 3600):    # the third has no partner within 6 h
        yahoo_info.note_token_refused(now=at)
    assert yahoo_info.token_backoff_until(now=T0 + C + 8 * 3600, refresh=False) == T0 + C + DAY


# ---------------------------------------------------------------------------
# What the lookups do during a back-off
# ---------------------------------------------------------------------------

def test_no_lookup_is_sent_during_a_backoff():
    _refuse_confirmed()
    load = MagicMock(return_value=USABLE_INFO)
    with pytest.raises(yahoo_info.YahooTokenBackoff):
        yahoo_info.get_info("WDC", load)
    with pytest.raises(yahoo_info.YahooTokenBackoff):
        yahoo_info.call_with_slot(load)
    load.assert_not_called()


def test_backoff_is_a_failed_lookup_for_existing_handlers():
    assert issubclass(yahoo_info.YahooTokenBackoff, yahoo_info.YahooInfoBusy)


def test_lookups_are_sent_without_a_refusal():
    load = MagicMock(return_value=USABLE_INFO)
    assert yahoo_info.get_info("WDC", load) == USABLE_INFO
    load.assert_called_once()


def test_cached_answer_is_still_served_during_a_backoff():
    load = MagicMock(return_value=USABLE_INFO)
    yahoo_info.get_info("WDC", load)
    _refuse_confirmed()
    assert yahoo_info.get_info("WDC", load) == USABLE_INFO
    load.assert_called_once()


def test_lookups_resume_after_a_token_is_issued():
    _refuse_confirmed(at=time.time() - 1)
    yahoo_info.note_token_ok()
    load = MagicMock(return_value=USABLE_INFO)
    assert yahoo_info.get_info("WDC", load) == USABLE_INFO


def test_earnings_shows_unknown_and_sector_shows_none_during_a_backoff():
    _refuse_confirmed()
    ticker = MagicMock()
    with patch.object(earnings_service.yf, "Ticker", return_value=ticker), \
         patch.object(sector_service.yf, "Ticker", return_value=ticker):
        earnings = earnings_service.get_earnings("WDC", "US")
        sector = sector_service.get_sector_and_industry("WDC", "US")
    assert earnings["data_status"] == earnings_service.DATA_STATUS_UNAVAILABLE
    assert earnings["next_earnings_date"] is None
    assert sector == (None, None)
    # Neither touched Ticker.info or Ticker.calendar.
    assert ticker.mock_calls == []


def test_a_lookup_queued_behind_the_refused_one_is_not_sent():
    """The check runs after the slot is taken, so waiters stop too."""
    holders = [threading.Event() for _ in range(yahoo_info.MAX_CONCURRENT_LOOKUPS)]
    started = threading.Barrier(yahoo_info.MAX_CONCURRENT_LOOKUPS + 1)

    def hold(event):
        def load():
            started.wait()
            event.wait(5)
            return USABLE_INFO
        yahoo_info.call_with_slot(load)

    threads = [threading.Thread(target=hold, args=(e,)) for e in holders]
    for t in threads:
        t.start()
    started.wait(5)                      # every slot is now held
    waiter_load = MagicMock(return_value=USABLE_INFO)
    outcome = {}

    def wait_for_slot():
        try:
            outcome["value"] = yahoo_info.call_with_slot(waiter_load)
        except Exception as exc:  # noqa: BLE001
            outcome["error"] = exc

    waiter = threading.Thread(target=wait_for_slot)
    waiter.start()
    time.sleep(0.05)
    _refuse_confirmed()                  # a held lookup confirmed a refusal
    for e in holders:
        e.set()
    for t in threads + [waiter]:
        t.join(5)
    assert isinstance(outcome.get("error"), yahoo_info.YahooTokenBackoff)
    waiter_load.assert_not_called()


# ---------------------------------------------------------------------------
# The stored state: surviving a restart
# ---------------------------------------------------------------------------

def test_a_refusal_stored_before_a_restart_starts_the_backoff():
    now = time.time()
    with patch("database.get_yahoo_token_results", return_value=_stored([now - 7200, now - 3600])):
        load = MagicMock()
        with pytest.raises(yahoo_info.YahooTokenBackoff):
            yahoo_info.get_info("WDC", load)
    load.assert_not_called()


def test_a_stored_single_lookup_refusal_is_not_confirmed():
    now = time.time()
    with patch("database.get_yahoo_token_results", return_value=_stored([now - 62, now - 61])):
        assert yahoo_info.token_backoff_until(now=now) is None


def test_a_stored_success_after_the_refusals_means_no_backoff():
    now = time.time()
    with patch("database.get_yahoo_token_results", return_value=_stored(ok=now - 60)):
        yahoo_info.note_token_refused(now=now - 7200)   # this process, before the token
        yahoo_info.note_token_refused(now=now - 3600)
        assert yahoo_info.token_backoff_until(now=now) is None


def test_this_process_and_stored_refusals_together_confirm_it():
    """One refused lookup before a restart, one after: confirmed."""
    now = time.time()
    with patch("database.get_yahoo_token_results", return_value=_stored([now - 600, now - 599])):
        yahoo_info.note_token_refused(now=now)
        assert yahoo_info.token_backoff_until(now=now) == now + DAY


def test_stored_state_is_read_once_per_ttl():
    with patch("database.get_yahoo_token_results", return_value=_stored()) as read:
        yahoo_info.token_backoff_until(now=T0)
        yahoo_info.token_backoff_until(now=T0 + yahoo_info.TOKEN_STATE_TTL_SECONDS - 1)
        assert read.call_count == 1
        yahoo_info.token_backoff_until(now=T0 + yahoo_info.TOKEN_STATE_TTL_SECONDS)
        assert read.call_count == 2
    read.assert_called_with(30)  # the 24 h window plus the 6 h confirmation limit


def test_only_one_thread_reads_the_stored_state_at_a_time():
    gate = threading.Event()
    calls = []

    def slow_read(hours):
        calls.append(hours)
        gate.wait(5)
        return _stored()

    with patch("database.get_yahoo_token_results", side_effect=slow_read):
        threads = [threading.Thread(target=yahoo_info.token_backoff_until) for _ in range(5)]
        for t in threads:
            t.start()
        time.sleep(0.1)
        gate.set()
        for t in threads:
            t.join(5)
    assert len(calls) == 1


def test_lookups_arriving_during_the_first_read_wait_for_it():
    """After a wake, parallel lookups must not reach Yahoo before the stored
    refusals are known."""
    now = time.time()
    gate = threading.Event()

    def slow_read(hours):
        gate.wait(5)
        return _stored([now - 7200, now - 3600])

    outcomes = []

    def lookup():
        load = MagicMock(return_value=USABLE_INFO)
        try:
            yahoo_info.call_with_slot(load)
            outcomes.append("sent")
        except yahoo_info.YahooTokenBackoff:
            outcomes.append("backoff")

    with patch("database.get_yahoo_token_results", side_effect=slow_read):
        threads = [threading.Thread(target=lookup) for _ in range(4)]
        for t in threads:
            t.start()
        time.sleep(0.1)
        gate.set()
        for t in threads:
            t.join(10)
    assert outcomes == ["backoff"] * 4


def test_a_later_refresh_makes_no_one_wait():
    """Only the first read after start holds other callers."""
    with patch("database.get_yahoo_token_results", return_value=_stored()):
        yahoo_info.token_backoff_until(now=T0)          # first read done
    gate = threading.Event()
    with patch("database.get_yahoo_token_results", side_effect=lambda h: gate.wait(5) or _stored()):
        reader = threading.Thread(
            target=yahoo_info.token_backoff_until, kwargs={"now": T0 + yahoo_info.TOKEN_STATE_TTL_SECONDS})
        reader.start()
        time.sleep(0.05)
        started = time.monotonic()
        yahoo_info.token_backoff_until(now=T0 + yahoo_info.TOKEN_STATE_TTL_SECONDS + 1)
        waited = time.monotonic() - started
        gate.set()
        reader.join(5)
    assert waited < 1


def test_the_stored_state_is_read_before_a_slot_is_taken():
    """A slow database read must not hold one of the lookup slots."""
    free_during_read = []

    def read(hours):
        free_during_read.append(yahoo_info._slots._value)
        return _stored()

    with patch("database.get_yahoo_token_results", side_effect=read):
        yahoo_info.call_with_slot(lambda: USABLE_INFO)
    assert free_during_read == [yahoo_info.MAX_CONCURRENT_LOOKUPS]


def test_a_refusal_in_this_process_counts_before_it_is_written():
    """api_call_log writes are buffered, so the stored read can lag."""
    with patch("database.get_yahoo_token_results", return_value=_stored()):
        yahoo_info.token_backoff_until(now=T0)   # reads: nothing stored
        _refuse_confirmed(at=T0 + C)
        assert yahoo_info.token_backoff_until(now=T0 + C + 1) == T0 + C + DAY


@pytest.mark.parametrize("answer", [
    pytest.param(RuntimeError("connection refused"), id="read-raises"),
    pytest.param(MagicMock(), id="not-a-dict"),
    pytest.param({"last_ok": None, "refusals": None}, id="no-refusal-list"),
    pytest.param({"last_ok": None, "refusals": ["2026-12-21", "2026-12-22"]}, id="not-datetimes"),
])
def test_an_unreadable_stored_state_sends_lookups_as_before(answer):
    kwargs = {"side_effect": answer} if isinstance(answer, Exception) else {"return_value": answer}
    with patch("database.get_yahoo_token_results", **kwargs):
        load = MagicMock(return_value=USABLE_INFO)
        assert yahoo_info.get_info("WDC", load) == USABLE_INFO
    load.assert_called_once()


# ---------------------------------------------------------------------------
# The hook: api_attribution sees each token request
# ---------------------------------------------------------------------------

@pytest.fixture
def no_flush():
    with patch("database.log_api_calls"):
        api_attribution.flush()
        yield
        api_attribution.flush()


@pytest.mark.parametrize("url,success,confirmed", [
    (CRUMB_URL, False, True),
    (CRUMB_URL.replace("query1", "query2"), False, True),
    (QUOTE_SUMMARY_URL, False, False),            # a token-dependent call, not the token request
    ("https://example.com/v1/test/getcrumb", False, False),  # not a provider
    (CRUMB_URL, True, False),
], ids=["crumb-refused", "query2-crumb-refused", "quote-summary-failed", "other-host", "crumb-ok"])
def test_record_call_drives_the_backoff(no_flush, url, success, confirmed):
    """Two lookups a minute apart send the same token result."""
    with patch.object(yahoo_info.time, "time", return_value=T0):
        api_attribution.record_call(url, success)
    with patch.object(yahoo_info.time, "time", return_value=T0 + C):
        api_attribution.record_call(url, success)
    assert (yahoo_info.token_backoff_until(now=T0 + C + 1, refresh=False) is not None) is confirmed


def test_a_token_issued_later_ends_the_backoff(no_flush):
    for at in (T0, T0 + C):
        with patch.object(yahoo_info.time, "time", return_value=at):
            api_attribution.record_call(CRUMB_URL, False)
    assert yahoo_info.token_backoff_until(now=T0 + C + 1, refresh=False) is not None
    with patch.object(yahoo_info.time, "time", return_value=T0 + C + 2):
        api_attribution.record_call(CRUMB_URL, True)
    assert yahoo_info.token_backoff_until(now=T0 + C + 3, refresh=False) is None


def test_record_call_still_buffers_the_row_when_the_hook_fails(no_flush):
    with patch.object(yahoo_info, "note_token_refused", side_effect=RuntimeError("boom")):
        api_attribution.record_call(CRUMB_URL, False)
    with api_attribution._buffer_lock:
        rows = list(api_attribution._buffer)
    assert rows and rows[-1][1] == "/v1/test/getcrumb" and rows[-1][3] is False


# ---------------------------------------------------------------------------
# Third review (2026-12-22): a token answer is judged by its body, and a stuck
# stored-state read does not stop later refreshes.
# ---------------------------------------------------------------------------

class _TokenResponse:
    def __init__(self, status_code, text):
        self.status_code = status_code
        self.text = text


@pytest.mark.parametrize("text,issued", [
    ("AbCdEfGh.iJ", True),
    ("", False),
    ("   \n", False),
    ("<html><body>Sorry</body></html>", False),
    ("<HTML>blocked</HTML>", False),
    ("Too Many Requests", False),
    ('<!DOCTYPE html><html lang="en-us"><head>', False),
    ("<!doctype html>", False),
    ("x" * 64, True),
    ("x" * 65, False),
    ("Ab/Cd.Ef", True),
    (None, False),
])
def test_token_issued_judges_the_body_as_yfinance_does(text, issued):
    assert api_attribution.token_issued(_TokenResponse(200, text)) is issued


def test_an_empty_200_token_answer_is_recorded_as_a_refusal(no_flush):
    url = "https://query1.finance.yahoo.com/v1/test/getcrumb"
    original = MagicMock(return_value=_TokenResponse(200, ""))
    wrapped = api_attribution._wrap_request(original)
    with patch.object(api_attribution, "record_call") as record:
        wrapped(object(), "GET", url)
    record.assert_called_once_with(url, False)


def test_a_200_with_a_token_is_recorded_as_issued(no_flush):
    url = "https://query2.finance.yahoo.com/v1/test/getcrumb"
    wrapped = api_attribution._wrap_request(MagicMock(return_value=_TokenResponse(200, "AbCdEfGh.iJ")))
    with patch.object(api_attribution, "record_call") as record:
        wrapped(object(), "GET", url)
    record.assert_called_once_with(url, True)


def test_other_yahoo_answers_are_not_judged_by_body(no_flush):
    url = "https://query2.finance.yahoo.com/v10/finance/quoteSummary/WDC"
    wrapped = api_attribution._wrap_request(MagicMock(return_value=_TokenResponse(200, "")))
    with patch.object(api_attribution, "record_call") as record:
        wrapped(object(), "GET", url)
    record.assert_called_once_with(url, True)


def test_empty_200_answers_confirm_the_back_off():
    """The failure scenario: Yahoo refuses with 200 and an empty body."""
    url = "https://query1.finance.yahoo.com/v1/test/getcrumb"
    wrapped = api_attribution._wrap_request(MagicMock(return_value=_TokenResponse(200, "")))
    with patch.object(api_attribution, "flush"), patch.object(yahoo_info.time, "time", side_effect=[T0, T0 + C]):
        wrapped(object(), "GET", url)
        wrapped(object(), "GET", url)
    assert yahoo_info.token_backoff_until(now=T0 + C + 1, refresh=False) == T0 + C + DAY


def test_a_stuck_read_does_not_stop_later_refreshes():
    with patch("database.get_yahoo_token_results", return_value=_stored()):
        yahoo_info.token_backoff_until(now=T0)            # first read done
    with yahoo_info._token_lock:                            # a read that never returned
        yahoo_info._token_state.update(reading=True, checked_at=T0 + 400)
    with patch("database.get_yahoo_token_results", return_value=_stored()) as read:
        yahoo_info.token_backoff_until(now=T0 + 400 + 30)   # still within the stuck limit
        assert read.call_count == 0
        yahoo_info.token_backoff_until(now=T0 + 400 + yahoo_info.READ_STUCK_SECONDS)
        assert read.call_count == 1
