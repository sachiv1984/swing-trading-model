"""
Database connection reuse (ST-38, BLG-BE-257, EPIC-03, v9.22).

Opening a connection costs several network round trips (TCP, TLS, login).
Between the staging service and its database that is about 0.75 s, against under
1 ms for a typical query, and get_db() used to pay it on every call. See
docs/ops/api_performance_baseline.md §56.

- acquire()/release(): keep finished connections and hand them out again. A
  connection is never handed out while in use, and the pool never makes a caller
  wait: when none is free, a new one is opened, as before.
- shared_reads(): one autocommit connection for all the reads of a request, so
  each query costs one round trip instead of three (BEGIN, query, COMMIT). Only
  for read endpoints: each statement commits on its own, so a multi-statement
  write inside the block would not be atomic.

No code here sets session state (`SET` without LOCAL), and none may: a pooled
connection carries it to the next user.
"""
import contextvars
import functools
import logging
import select
import threading
import time
from contextlib import contextmanager
from typing import Callable, List, Tuple

import psycopg2
from psycopg2.extensions import TRANSACTION_STATUS_IDLE
from psycopg2.extensions import connection as PgConnection

logger = logging.getLogger(__name__)

# Idle connections kept. The Performance page sends about 15 requests at once.
MAX_IDLE = 15
# An idle connection older than this is checked with a query before use, in case
# the network dropped it without telling us; past MAX_IDLE_SECONDS it is closed.
CHECK_AFTER_SECONDS = 60
MAX_IDLE_SECONDS = 600

_idle: List[Tuple[float, str, object]] = []  # (returned at, dsn, connection), newest last
_lock = threading.Lock()


def _close(conn) -> None:
    try:
        conn.close()
    except Exception:
        pass


def _usable(conn, idle_for: float) -> bool:
    """False when the server has closed the connection or it no longer answers."""
    if conn.closed or idle_for > MAX_IDLE_SECONDS:
        return False
    try:
        # Nothing should arrive on an idle connection: readable means closed.
        if select.select([conn], [], [], 0)[0]:
            return False
        if idle_for > CHECK_AFTER_SECONDS:
            conn.autocommit = True
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
            conn.autocommit = False
        return True
    except Exception:
        return False


def acquire(dsn: str, connect: Callable[[], object]):
    """An idle connection to `dsn`, else a new one from connect()."""
    while True:
        with _lock:
            index = next((i for i in range(len(_idle) - 1, -1, -1) if _idle[i][1] == dsn), None)
            entry = _idle.pop(index) if index is not None else None
        if entry is None:
            return connect()
        returned_at, _, conn = entry
        if _usable(conn, time.monotonic() - returned_at):
            return conn
        _close(conn)


def release(dsn: str, conn) -> None:
    """Take back a connection whose transaction the caller has ended. Closes it
    instead when it is broken, or when enough are idle already."""
    # Only real connections are kept: a test's stand-in must not reach another test.
    if not isinstance(conn, PgConnection):
        conn.close()
        return
    try:
        if not conn.closed:
            if conn.info.transaction_status != TRANSACTION_STATUS_IDLE:
                conn.rollback()
            if conn.autocommit:
                conn.autocommit = False
    except psycopg2.Error:
        _close(conn)
        return
    now = time.monotonic()
    with _lock:
        # The newest is always reused first, so unneeded ones age at the front.
        expired = [entry[2] for entry in _idle if now - entry[0] > MAX_IDLE_SECONDS]
        del _idle[:len(expired)]
        kept = not conn.closed and len(_idle) < MAX_IDLE
        if kept:
            _idle.append((now, dsn, conn))
    for unwanted in expired + ([] if kept else [conn]):
        _close(unwanted)


def close_all() -> None:
    """Close every idle connection (shutdown, tests)."""
    with _lock:
        entries, _idle[:] = list(_idle), []
    for _, _, conn in entries:
        _close(conn)


class SharedReads:
    """The connection of a shared_reads() block, opened by its first get_db()."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._dsn = self._conn = None

    def connection(self, dsn: str, connect: Callable[[], object]):
        with self._lock:
            if self._conn is not None and self._conn.closed:
                self._conn = None
            if self._conn is None:
                conn = acquire(dsn, connect)
                conn.autocommit = True
                self._dsn, self._conn = dsn, conn
            return self._conn

    def end(self) -> None:
        with self._lock:
            conn, self._conn = self._conn, None
        if conn is not None:
            release(self._dsn, conn)


_shared: contextvars.ContextVar = contextvars.ContextVar("db_shared_reads", default=None)


def current_shared_reads():
    return _shared.get()


@contextmanager
def shared_reads():
    """Give every get_db() in this block, on this thread, the same autocommit
    connection. Read endpoints only (module docstring). Nested blocks join in."""
    if _shared.get() is not None:
        yield
        return
    shared = SharedReads()
    token = _shared.set(shared)
    try:
        yield
    finally:
        _shared.reset(token)
        shared.end()


def run_unshared(fn, *args):
    """Run fn without the caller's shared connection: for a worker thread running
    in a copy of the request's context, which may outlive the block."""
    token = _shared.set(None)
    try:
        return fn(*args)
    finally:
        _shared.reset(token)


def unshared(fn):
    """Decorator: run fn on its own transactions even inside shared_reads(). For
    schema steps, whose DROP and ADD must commit together."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        return run_unshared(lambda: fn(*args, **kwargs))
    return wrapper
