"""
Price and currency effect of a closed US trade.

metrics_definitions.md §Price and Currency Effect (US Trades), v1.39.0
(ST-18, EPIC-02, v9.19, BLG-FEAT-102; owner approval ESC-EXEC-20261211-01).

Per trade_history row (market 'US'):

    V             = shares × exit_price ÷ fₑ                   (exit value at the entry rate, GBP)
    price effect  = round(V − (total_cost − entry_fees), 2)
    fees          = round(entry_fees + exit_fees, 2)
    fx effect     = pnl + fees − price effect                   (the remainder)

The currency effect equals gross_proceeds − V up to 3p of rounding (each stored
column is rounded to 2 dp on its own); taking it as the remainder makes
price effect + currency effect − fees equal the stored pnl to the penny, on each
row and in each total. Decimal arithmetic keeps the pennies exact.

fₑ is the position's fx_rate (6 dp, the rate add_position() converted the
entry cost at) when the row's position is linked, else trade_history.entry_fx_rate
(4 dp). The row must still have entry_fx_rate > 0 to be available.

Not available (None) for a UK row, and for a US row whose entry_fx_rate is
missing or <= 0, or with any input column missing.
"""

from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Iterable, Optional

_PENNY = Decimal("0.01")
_INPUTS = ("shares", "exit_price", "entry_fx_rate", "total_cost", "entry_fees", "exit_fees", "pnl")


def _dec(value) -> Optional[Decimal]:
    if value is None:
        return None
    try:
        d = Decimal(str(value))
    except Exception:
        return None
    # NaN/Infinity (Postgres NUMERIC allows NaN) make the row not available
    # rather than raising on comparison or reaching the JSON encoder.
    return d if d.is_finite() else None


def _gbp(value: Decimal) -> Decimal:
    return value.quantize(_PENNY, rounding=ROUND_HALF_UP)


def trade_fees_gbp(row: Dict) -> Optional[float]:
    """entry_fees + exit_fees (GBP, 2 dp) for any closed trade; None if either is missing."""
    entry, exit_ = _dec(row.get("entry_fees")), _dec(row.get("exit_fees"))
    if entry is None or exit_ is None:
        return None
    return float(_gbp(entry + exit_))


def price_fx_split(row: Dict) -> Optional[Dict[str, float]]:
    """{'price_effect_gbp', 'fx_effect_gbp', 'fees_gbp'} for one closed US trade, or None."""
    if row.get("market") != "US":
        return None
    values = {k: _dec(row.get(k)) for k in _INPUTS}
    if any(v is None for v in values.values()):
        return None
    if values["entry_fx_rate"] <= 0:
        return None
    # The entry cost was converted at the position's fx_rate (DECIMAL(10,6));
    # trade_history.entry_fx_rate keeps it to 4 dp. Use the full-precision rate
    # when the row's position is linked, so an unchanged price at an unchanged
    # rate gives a price effect of £0.00 (ST-18 review).
    position_rate = _dec(row.get("position_fx_rate"))
    rate = position_rate if position_rate is not None and position_rate > 0 else values["entry_fx_rate"]
    exit_value_at_entry_rate = values["shares"] * values["exit_price"] / rate
    price = _gbp(exit_value_at_entry_rate - (values["total_cost"] - values["entry_fees"]))
    fees = _gbp(values["entry_fees"] + values["exit_fees"])
    pnl = _gbp(values["pnl"])
    fx = pnl + fees - price
    return {"price_effect_gbp": float(price), "fx_effect_gbp": float(fx), "fees_gbp": float(fees)}


def us_split_totals(trades: Iterable[Dict]) -> Dict:
    """Period totals over the trades given (already filtered to the period).

    Each trade carries its market and either its stored columns or a precomputed
    'fx_split' (price_fx_split's result, None when unavailable). Sums are over the
    US trades with the split available; the other US trades are counted in
    us_split_excluded_count. With no available trade the sums are None.
    """
    price = fx = fees = Decimal("0")
    included = excluded = 0
    for trade in trades:
        if trade.get("market") != "US":
            continue
        split = trade["fx_split"] if "fx_split" in trade else price_fx_split(trade)
        if split is None:
            excluded += 1
            continue
        included += 1
        price += Decimal(str(split["price_effect_gbp"]))
        fx += Decimal(str(split["fx_effect_gbp"]))
        fees += Decimal(str(split["fees_gbp"]))
    return {
        "us_price_effect_gbp": float(price) if included else None,
        "us_fx_effect_gbp": float(fx) if included else None,
        "us_fees_gbp": float(fees) if included else None,
        "us_split_trade_count": included,
        "us_split_excluded_count": excluded,
    }
