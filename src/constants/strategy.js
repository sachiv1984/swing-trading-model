// Frontend strategy constants: the display mirror of the fixed
// strategy_rules.md §11 parameters. The source is backend/strategy_parameters.py
// (ST-01, BLG-BE-138, v9.10, parameter-authority ruling (a));
// tests/test_strategy_parameter_parity.py fails if these values drift from it.
//
// ST-21 (BLG-GOV-369, v9.12): the one place page text takes strategy numbers
// from (moved here from src/lib/strategyParameters.js, Head of Specs Team
// interpretation 2026-10-13). scripts/check_strategy_copy.py (CI job
// strategy-copy) flags text in src/ that contradicts §5–§11 and literals in
// the pages ST-21 names.
//
// ST-42 ruling (b), BLG-GOV-389 (Head of Specs Team with the Frontend
// Specifications & UX Documentation Owner, agent-mediated, 2026-12-14): the
// 200-day regime moving average has no constant here. It is the
// strategy_rules.md §8.2 regime definition, not a §11 parameter, and its backend
// source is backend/config.py MA_PERIOD. The FE Specs owner's duty to confirm
// frontend copy when §5–§11 changes covers it (charter §7). Revisit only if the
// §8.2 length becomes a §11 parameter.

export const GRACE_PERIOD_DAYS = 10;
// ST-25 (BLG-BE-183, v9.20): the grace warning's window, the last N days of
// the grace period (notifications.md v0.19). A window length, not a day number.
export const GRACE_WARNING_DAYS = 2;
export const ATR_PERIOD_DAYS = 14;
export const INITIAL_ATR_MULTIPLIER = 5.0;
export const PROFIT_ATR_MULTIPLIER = 2.0;
