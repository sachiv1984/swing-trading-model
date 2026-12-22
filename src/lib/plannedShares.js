// ST-29 (BLG-FE-277, EPIC-05, v9.20): trade_plan.md §5e v1.37.
// The Pre-Entry Validation panel runs only with a positive Planned Shares
// (PreEntryValidationPanel hasInputs), so without one the form has no result
// because the user removed the input, not because the check is loading or
// failed. Only then does an edit send a null snapshot, which clears it.
export function hasPlannedShares(value) {
  if (value === null || value === undefined || String(value).trim() === "") return false;
  const n = Number(value);
  return Number.isFinite(n) && n > 0;
}
