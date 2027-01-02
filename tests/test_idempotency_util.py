"""
ST-03 (BLG-BE-76, EPIC-01, v7.10): Idempotency-key pattern for state-mutating
POST endpoints.

Covers utils/idempotency.py::replay_or_create in isolation:
- RISK-02: when idempotency_key is absent, create_fn() is called and its
  result returned with zero access to the idempotency_keys table.
- When idempotency_key is present and no prior record exists, create_fn()
  runs once and the result is stored.
- When idempotency_key is present and a prior record exists, create_fn() is
  NOT called again — the cached response is replayed verbatim (dedup).

CI-safe: no live DB or network connections.
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from utils.idempotency import replay_or_create


class TestReplayOrCreate(unittest.TestCase):

    def test_no_key_calls_create_fn_with_no_db_access(self):
        create_fn = MagicMock(return_value={"status": "ok", "data": {"id": "abc"}})
        with patch("database.ensure_idempotency_keys_table") as ensure, patch("database.claim_idempotency_key") as claim:
            result = replay_or_create("portfolio-1", "POST /portfolio/position", None, create_fn)

        create_fn.assert_called_once()
        ensure.assert_not_called()
        claim.assert_not_called()
        self.assertEqual(result, {"status": "ok", "data": {"id": "abc"}})

    def test_empty_string_key_treated_as_absent(self):
        create_fn = MagicMock(return_value={"status": "ok"})
        result = replay_or_create("portfolio-1", "POST /trade-plans", "", create_fn)
        create_fn.assert_called_once()
        self.assertEqual(result, {"status": "ok"})

    def _replay(self, create_fn, response=None, store=None):
        claim = MagicMock(response=response)
        claim.store.side_effect = store
        manager = MagicMock()
        manager.return_value.__enter__.return_value = claim
        manager.return_value.__exit__.return_value = False
        with patch("database.ensure_idempotency_keys_table"), patch("database.claim_idempotency_key", manager):
            try:
                return replay_or_create("portfolio-1", "POST /portfolio/position", "key-123", create_fn), claim
            finally:
                manager.assert_called_once_with("portfolio-1", "POST /portfolio/position", "key-123")

    def test_first_call_with_key_stores_result(self):
        body = {"status": "ok", "data": {"id": "new-1"}}
        create_fn = MagicMock(return_value=body)
        result, claim = self._replay(create_fn)
        create_fn.assert_called_once()
        claim.store.assert_called_once_with(body)
        self.assertEqual(result, body)

    def test_retried_call_replays_the_stored_response(self):
        create_fn = MagicMock()
        cached = {"status": "ok", "data": {"id": "original-1"}}
        result, claim = self._replay(create_fn, response=cached)
        create_fn.assert_not_called()
        claim.store.assert_not_called()
        self.assertEqual(result, cached)

    def test_a_failed_create_is_raised(self):
        with self.assertRaises(ValueError):
            self._replay(MagicMock(side_effect=ValueError("no cash")))

    def test_a_created_resource_is_returned_even_when_its_key_cannot_be_stored(self):
        body = {"status": "ok"}
        with self.assertLogs("utils.idempotency", "ERROR"):
            result, _ = self._replay(MagicMock(return_value=body), store=RuntimeError("connection lost"))
        self.assertEqual(result, body)


if __name__ == "__main__":
    unittest.main()
