#!/usr/bin/env python3
"""
Wake a Render free-plan API before a scheduled check's first real call.

ST-21 (BLG-OPS-227, EPIC-04, v9.20). Production and staging run on Render's
free plan, which sleeps after 15 idle minutes; the first request then waits
while the instance starts (48.6 s on 2026-12-21). A check whose first call
allows less than that times out and reports nothing useful: before this
module, nightly-stop-update-staleness-check timed out in 28 of its last 30
runs and api-key-cross-environment-check in 29 of 30 (2026-12-22).

The wake-up rule is in docs/ops/render_free_plan_decision_2026-12-22.md.
GET /health is open without the edge secret (backend/main.py), so no
headers are sent. Standard library only, so workflows need no install.
check_market_data_volume.py keeps its own requests-based copy (ST-29).
"""
import time
import urllib.error
import urllib.request

WARMUP_ATTEMPTS = 3
WARMUP_TIMEOUT_S = 60
WARMUP_RETRY_DELAY_S = 5
# What Render's proxy answers while the instance starts or redeploys.
WARMUP_RETRY_STATUSES = (502, 503, 504)
# 429 comes back at once (0.3 s, run 52780311011), so retrying after 5 s would
# meet the same limit: wait out the attempt's own time instead (ST-78, v9.23).
WARMUP_RATE_LIMITED = 429


def wait_after(status, elapsed, timeout, retry_delay):
    """Seconds to wait before retrying `status`, or None when it is an answer.
    Attempt plus wait is never longer than a timed-out attempt plus its wait."""
    if status == WARMUP_RATE_LIMITED:
        return max(retry_delay, timeout - elapsed)
    return retry_delay if status in WARMUP_RETRY_STATUSES else None


def warm_up(api_url, attempts=WARMUP_ATTEMPTS, timeout=WARMUP_TIMEOUT_S,
            retry_delay=WARMUP_RETRY_DELAY_S, sleep=None, opener=None, label="API"):
    """GET {api_url}/health until it answers.

    A timeout, a connection error, or a 429, 502, 503 or 504 is retried. Any
    other answer, including a 500 from the app, means the instance is up.
    Prints each attempt's duration. Never raises: if the API stays
    unreachable, the check's own first call fails as it did before.
    Returns True if /health answered."""
    url = f"{api_url.rstrip('/')}/health"
    opener = opener or urllib.request.urlopen
    for attempt in range(1, attempts + 1):
        started = time.monotonic()
        try:
            with opener(urllib.request.Request(url), timeout=timeout) as resp:
                status = resp.status
        except urllib.error.HTTPError as exc:
            status = exc.code
        except Exception as exc:  # timeout, connection refused or reset
            print(f"[INFO] {label} warm-up GET /health attempt {attempt}/{attempts}: no answer after "
                  f"{time.monotonic() - started:.1f} s ({type(exc).__name__})")
            if attempt < attempts:
                (sleep or time.sleep)(retry_delay)
            continue
        elapsed = time.monotonic() - started
        print(f"[INFO] {label} warm-up GET /health attempt {attempt}/{attempts}: HTTP {status} "
              f"in {elapsed:.1f} s")
        wait = wait_after(status, elapsed, timeout, retry_delay)
        if wait is None:
            return True
        if attempt < attempts:
            (sleep or time.sleep)(wait)
    return False
