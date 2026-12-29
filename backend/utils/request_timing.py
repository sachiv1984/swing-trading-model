"""
Where a request's time goes, as a Server-Timing response header (ST-38,
BLG-BE-257, EPIC-03, v9.22). Read it in the browser's network panel or with
`curl -i`. docs/ops/api_performance_baseline.md §56 uses it.

    Server-Timing: total;dur=412.0, connect;dur=0.0;desc="0", db;dur=301.2;desc="3", provider;dur=95.1;desc="1"

`connect` is opening database connections, `db` running queries, `provider`
market-data calls; desc is the count. Work done in parallel is added up, so a
part can exceed the total.
"""
import contextvars
import threading
import time
from contextlib import contextmanager
from typing import Dict, List

PARTS = ("connect", "db", "provider")


class RequestTiming:
    def __init__(self) -> None:
        self._started = time.perf_counter()
        self._lock = threading.Lock()
        self._parts: Dict[str, List[float]] = {part: [0.0, 0] for part in PARTS}

    def add(self, part: str, seconds: float) -> None:
        with self._lock:
            self._parts[part][0] += seconds
            self._parts[part][1] += 1

    def header(self) -> str:
        total = (time.perf_counter() - self._started) * 1000
        with self._lock:
            parts = [f'{name};dur={spent * 1000:.1f};desc="{count}"' for name, (spent, count) in self._parts.items()]
        return ", ".join([f"total;dur={total:.1f}", *parts])


_current: contextvars.ContextVar = contextvars.ContextVar("request_timing", default=None)


@contextmanager
def track_request():
    timing = RequestTiming()
    token = _current.set(timing)
    try:
        yield timing
    finally:
        _current.reset(token)


@contextmanager
def timed(part: str):
    """Add the block's duration to the current request, if there is one."""
    timing = _current.get()
    if timing is None:
        yield
        return
    started = time.perf_counter()
    try:
        yield
    finally:
        timing.add(part, time.perf_counter() - started)
