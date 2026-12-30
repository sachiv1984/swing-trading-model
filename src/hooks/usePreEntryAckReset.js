import { useCallback, useRef, useState } from "react";
import { preEntryResultKey } from "../lib/preEntryChecks";

/**
 * trade_plan.md §5e / position_form.md §Pre-Entry Checks: the acknowledgement
 * resets when the check result changes. Shared by Trade Plan (ST-12, BLG-FE-278,
 * v9.17) and Trade Entry (ST-18, BLG-FE-269, v9.22). Option (a), clear on change
 * (Strategy Rules & System Intent Owner, 2026-11-12).
 *
 * - ticked: whether the box is ticked now.
 * - clearTick(): unticks it in the caller's own state. Must be stable.
 *
 * Returns:
 * - resetReason: "changed" | "no-snapshot" | null, for the panel's reset note. It
 *   shows only when a reset cleared a tick (BLG-FE-298, v9.17).
 * - onResult(snapshot): call with each result the panel reports.
 * - onTicked(): call when the user ticks the box.
 * - startFrom(snapshot): the stored result the acknowledgement was given against
 *   (an edited plan). Without a snapshot no first result can match it.
 */
export function usePreEntryAckReset({ ticked, clearTick }) {
  const [resetReason, setResetReason] = useState(null);
  // undefined until the first result; "none" for an edited plan saved without one.
  const lastKey = useRef(undefined);
  const tickedRef = useRef(false);
  tickedRef.current = !!ticked;
  // A tick cleared by a PASS result still counts as cleared when WARN/FAIL returns.
  const clearedByPass = useRef(false);

  const onResult = useCallback((snapshot) => {
    const key = preEntryResultKey(snapshot);
    if (key == null) return; // no shares, loading or endpoint error: not a result
    const previous = lastKey.current;
    lastKey.current = key;
    if (snapshot.advisory_status === "pass") {
      // The box is hidden on pass and saved as false.
      if (tickedRef.current) clearedByPass.current = true;
      clearTick();
      setResetReason(null);
      return;
    }
    if (previous === undefined || previous === key) return;
    const clearsATick = tickedRef.current || clearedByPass.current;
    clearedByPass.current = false;
    clearTick();
    setResetReason(clearsATick ? (previous === "none" ? "no-snapshot" : "changed") : null);
  }, [clearTick]);

  const onTicked = useCallback(() => {
    setResetReason(null);
    clearedByPass.current = false;
  }, []);

  const startFrom = useCallback((snapshot) => {
    lastKey.current = preEntryResultKey(snapshot) ?? "none";
    clearedByPass.current = false;
    setResetReason(null);
  }, []);

  return { resetReason, onResult, onTicked, startFrom };
}
