import React from "react";
import { cn } from "../../lib/utils";
import { FOCUS_RING } from "../../lib/focusRing";

/**
 * A sortable column header that works from the keyboard (ST-01, EPIC-01, v9.20,
 * BLG-FE-345; decision record docs/design/2026-12-17__release-v9.20/keyboard-and-reflow §2).
 *
 * Renders a header cell holding a <button>. Tab reaches the button, and Enter
 * and Space press it natively, so there is no custom key handling. The header
 * cell carries aria-sort only while its column is sorted; an unsorted column
 * has no attribute (APG sortable table pattern).
 *
 * The button fills the whole cell: the cell's padding moves onto the button
 * (`buttonClassName`), so the mouse hit area is the same as the old clickable
 * cell and the cell itself needs no click handler.
 *
 * The component never decides the next sort state. Each table keeps its own
 * cycling logic and passes the column's current state in.
 *
 * @param {string}   label            Visible header text (the button's name).
 * @param {"ascending"|"descending"|"none"} state  This column's sort state.
 * @param {Function} onActivate       Called when the button is pressed.
 * @param {React.ReactNode} icon      The table's existing sort icon; hidden from assistive tech.
 * @param {string}   className        Header cell classes (alignment, text, responsive). Padding is dropped.
 * @param {string}   buttonClassName  The cell padding and any button-only classes.
 * @param {"left"|"right"} align      Aligns the label and icon inside the button.
 * @param {React.ElementType} as      Header cell element or component (default "th").
 */
export default function SortableHeader({
  label,
  state = "none",
  onActivate,
  icon = null,
  className,
  buttonClassName,
  align = "left",
  as: Cell = "th",
  ...rest
}) {
  const sorted = state === "ascending" || state === "descending";
  return (
    <Cell
      className={cn(className, "p-0")}
      aria-sort={sorted ? state : undefined}
      {...rest}
    >
      <button
        type="button"
        onClick={onActivate}
        className={cn(
          "flex w-full items-center gap-1 rounded-sm cursor-pointer select-none",
          "[text-transform:inherit] [letter-spacing:inherit]",
          "hover:text-slate-900 dark:hover:text-white transition-colors",
          align === "right" ? "justify-end text-right" : "justify-start text-left",
          FOCUS_RING,
          buttonClassName
        )}
      >
        {label}
        {icon && <span aria-hidden="true" className="inline-flex">{icon}</span>}
      </button>
    </Cell>
  );
}

/** Maps a table's internal sort direction ("asc"/"desc"/other) to a SortableHeader state. */
export function sortState(active, dir) {
  if (!active) return "none";
  return dir === "asc" ? "ascending" : dir === "desc" ? "descending" : "none";
}
