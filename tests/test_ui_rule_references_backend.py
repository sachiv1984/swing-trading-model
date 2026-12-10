"""ST-04 (EPIC-01, v9.19, BLG-UX-14): backend messages the UI shows carry no
strategy-rule reference (§ or strategy_rules.md). Rule: docs/reference/glossary.md
§UI Labels "Strategy-rule references" (Product Owner decision, 2026-12-10).

Covers the messages swept in ST-04. API-only messages a UI never triggers (the
stop_price 400, the Settings fixed-field 400) are outside the rule and not listed.
The fetched-ATR 400 is covered in test_add_position_stop_handling.py.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

import main  # noqa: E402
from routers import pre_entry_validation  # noqa: E402
from services import position_service, split_service  # noqa: E402


def _no_reference(text):
    assert "§" not in text and "strategy_rules" not in text, text


def test_split_pending_messages():
    _no_reference(position_service.SPLIT_PENDING_EXIT_ERROR)
    _no_reference(main.SPLIT_PENDING_TRAIL_ERROR)
    _no_reference(position_service.NO_STOP_NEXT_STEP)


def test_split_share_count_message():
    with pytest.raises(split_service.SplitSharesError) as exc:
        split_service._validate_shares_after(2.5, None)
    _no_reference(str(exc.value))
    assert str(exc.value) == "Quantity × ratio is 2.5, not a whole number: enter the post-split share count your broker shows."


def test_sizing_validity_detail():
    result = pre_entry_validation._check_sizing_validity(10.0, 0.0)
    assert result["status"] == "fail"
    assert result["detail"] == "Entry price and stop price must each be greater than zero."


def test_trade_entry_caption_ends_with_the_same_next_step():
    """The Trade Entry no-valid-stop caption and the save-time 400 give the same
    instruction (review fix, ST-04): the caption must contain NO_STOP_NEXT_STEP."""
    src = (Path(__file__).resolve().parent.parent / "src" / "pages" / "TradeEntry.js").read_text(encoding="utf-8")
    assert position_service.NO_STOP_NEXT_STEP in src


def test_split_stop_reason_and_rebalance_message():
    for path in ("services/position_service.py", "services/signal_service.py"):
        src = (Path(__file__).resolve().parent.parent / "backend" / path).read_text(encoding="utf-8")
        assert '"Split to confirm: stop paused (strategy_rules' not in src
        assert 'signals created (strategy_rules.md §8.4)"' not in src
