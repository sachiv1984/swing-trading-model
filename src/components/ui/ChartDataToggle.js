import { useId, useState } from "react";
import { cn } from "../../lib/utils";
import { FOCUS_RING } from "../../lib/focusRing";

/**
 * "Show data" for a chart (ST-03, EPIC-01, v9.20, BLG-FE-350; design_system.md
 * §Accessibility, Chart text alternatives; decision record
 * docs/design/2026-12-17__release-v9.20/chart-text-alternatives §3.3).
 *
 * A right-aligned text-xs ghost button under the chart, collapsed by default
 * and not remembered between visits. It toggles "Show data" / "Hide data"
 * (aria-expanded, aria-controls) and reveals a compact table: one column for
 * the x value and one per plotted series, one row per data point in the
 * chart's order, values formatted as the chart's tooltip formats them. The
 * table scrolls inside a max-h-64 region with a sticky header; the region is
 * focusable so it scrolls from the keyboard.
 *
 * Renders nothing when there are no rows: an empty chart's empty-state text
 * is its alternative.
 *
 * @param {string}   name     The chart's accessible name; the region is "{name} data".
 * @param {Array<{key: string, header: string, format?: Function, align?: "left"|"right"}>} columns
 * @param {object[]} rows     One per data point, in the chart's order.
 * @param {string}   testId   Optional data-testid prefix.
 */
export default function ChartDataToggle({ name, columns, rows, testId = "chart-data", className }) {
  const [open, setOpen] = useState(false);
  const regionId = useId();
  if (!rows || rows.length === 0) return null;

  return (
    <div className={cn("mt-2", className)}>
      <div className="flex justify-end">
        <button
          type="button"
          aria-expanded={open}
          aria-controls={regionId}
          onClick={() => setOpen((o) => !o)}
          data-testid={`${testId}-toggle`}
          className={cn(
            "rounded px-2 py-1 text-xs font-medium text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors",
            FOCUS_RING
          )}
        >
          {open ? "Hide data" : "Show data"}
        </button>
      </div>
      {open && (
        <div
          id={regionId}
          role="region"
          aria-label={`${name} data`}
          tabIndex={0}
          data-testid={`${testId}-table`}
          className={cn("mt-2 max-h-64 overflow-auto rounded-lg border border-app-line", FOCUS_RING)}
        >
          <table className="w-full text-xs">
            <thead className="sticky top-0 bg-app-raised">
              <tr>
                {columns.map((c) => (
                  <th
                    key={c.key}
                    scope="col"
                    className={cn("px-3 py-2 font-medium text-slate-700 dark:text-slate-300", c.align === "right" ? "text-right" : "text-left")}
                  >
                    {c.header}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 dark:divide-slate-700/50">
              {rows.map((row, i) => (
                <tr key={i}>
                  {columns.map((c, j) => {
                    const raw = row[c.key];
                    const text = c.format ? c.format(raw, row) : (raw ?? "—");
                    const Cell = j === 0 ? "th" : "td";
                    return (
                      <Cell
                        key={c.key}
                        {...(j === 0 ? { scope: "row" } : {})}
                        className={cn(
                          "px-3 py-1.5 tabular-nums",
                          j === 0 ? "font-normal text-slate-700 dark:text-slate-300" : "text-app-fg",
                          c.align === "right" ? "text-right" : "text-left"
                        )}
                      >
                        {text}
                      </Cell>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
