// Pre-entry checks: rules shared by Trade Entry and Trade Plan.
// position_form.md v1.19 §Pre-Entry Checks; trade_plan.md §5e.

// trade_plan.md §5e: the result key is advisory_status plus the set of
// {rule, status} pairs. detail and captured_at are not part of it, so a refetch
// with the same outcome is no change. null means "not a result" (no shares,
// loading or an endpoint error).
export function preEntryResultKey(snapshot) {
  if (!snapshot || !snapshot.advisory_status) return null;
  const pairs = (Array.isArray(snapshot.checks) ? snapshot.checks : [])
    .map((c) => `${c.rule}:${c.status}`)
    .sort();
  return `${snapshot.advisory_status}|${pairs.join(",")}`;
}

// The stock an acknowledgement is given for: a tick never carries over to another
// ticker or market, even with the same result.
export function preEntrySubject(ticker, market) {
  return `${String(ticker ?? "").trim().toUpperCase()}|${market ?? ""}`;
}

// position_form.md §Pre-Entry Checks "When it shows" (ST-05, BLG-FE-271): a
// snapshot captured more than 24 hours before the plan was linked is stale.
export const PLAN_SNAPSHOT_MAX_AGE_MS = 24 * 60 * 60 * 1000;

// ST-19 (BLG-SPEC-228, v9.22; ruled by the user 2026-12-29): more than 5% from
// the plan counts as different; exactly 5% does not.
export const PLAN_DIFFERENCE_MAX_PERCENT = 5;
// Absorbs binary rounding only, so 1.05 against 1.00 reads as exactly 5%.
const FLOAT_TOLERANCE = 1e-9;

const COMPARED_FIELDS = [
  { key: "quantity", label: "shares", verb: "differ" },
  { key: "entry_price", label: "entry price", verb: "differs" },
  { key: "stop_price", label: "stop", verb: "differs" },
];

const positive = (value) => {
  const n = typeof value === "number" ? value : parseFloat(value);
  return Number.isFinite(n) && n > 0 ? n : null;
};

// The fields that differ by more than 5%, in display order. A value that is
// empty, not yet known, or null in the snapshot is not compared.
export function fieldsDifferentFromPlan(plannedInputs, entered) {
  return COMPARED_FIELDS.filter(({ key }) => {
    const planned = positive(plannedInputs?.[key]);
    const actual = positive(entered?.[key]);
    if (planned == null || actual == null) return false;
    const percent = (Math.abs(actual - planned) / planned) * 100;
    return percent > PLAN_DIFFERENCE_MAX_PERCENT + FLOAT_TOLERANCE;
  });
}

function differenceReason(fields) {
  const labels = fields.map((f) => f.label);
  const names = labels.length === 1 ? labels[0] : `${labels.slice(0, -1).join(", ")} and ${labels[labels.length - 1]}`;
  const verb = fields.length === 1 ? fields[0].verb : "differ";
  return `Your ${names} ${verb} from the linked plan by more than ${PLAN_DIFFERENCE_MAX_PERCENT}%, so the checks have been run again.`;
}

// Which row of the "When it shows" table applies. `linkedAtMs` is when the plan
// was linked; `entered` is {quantity, entry_price, stop_price} from Trade Entry.
export function getPlanPreEntryRow(plan, linkedAtMs, entered) {
  const panel = (reason) => ({ showPanel: true, reason, onPlanText: null });
  if (!plan) return panel(null);
  const snap = plan.pre_entry_validation_snapshot;
  const capturedMs = snap && snap.captured_at ? Date.parse(snap.captured_at) : NaN;
  if (!snap || isNaN(capturedMs)) return panel(null);
  if (linkedAtMs - capturedMs > PLAN_SNAPSHOT_MAX_AGE_MS) {
    return panel("The linked plan's checks are more than a day old, so they have been run again.");
  }
  const different = fieldsDifferentFromPlan(snap.inputs, entered);
  if (different.length > 0) return panel(differenceReason(different));
  if (snap.advisory_status === "pass") {
    return { showPanel: false, reason: null, onPlanText: "Pre-entry checks were run on the linked plan." };
  }
  if (plan.pre_entry_override_acknowledged === true) {
    return {
      showPanel: false,
      reason: null,
      onPlanText: "Pre-entry checks were run on the linked plan, and their warnings were acknowledged there.",
    };
  }
  return panel("The linked plan's checks had warnings that were not acknowledged.");
}
