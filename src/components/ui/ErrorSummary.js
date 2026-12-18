import { cn } from "../../lib/utils";
import { FOCUS_RING } from "../../lib/focusRing";

/**
 * Error summary for a form (ST-05, EPIC-01, v9.20, BLG-FE-342; design_system.md
 * §Error Messages 1–4; decision record
 * docs/design/2026-12-17__release-v9.20/form-errors/decision_record.md §2).
 *
 * Renders nothing when `errors` is empty. Otherwise a focusable alert box,
 * "There is a problem", then one link per error, in field order. A link's text
 * is the field's message; activating it focuses the field, with no navigation.
 * The form calls `summaryRef.current.focus()` on a blocked submit.
 *
 * Each field it names carries `aria-invalid="true"` and
 * `aria-describedby="{fieldId}-error"` while its message shows (see
 * `fieldErrorProps`), and the message is a `<p id="{fieldId}-error">` below it.
 *
 * @param {Array<{fieldId: string, message: string}>} errors
 * @param {React.Ref} summaryRef
 */
export default function ErrorSummary({ errors, summaryRef, className, testId = "error-summary" }) {
  if (!errors || errors.length === 0) return null;
  const focusField = (event, fieldId) => {
    event.preventDefault();
    const field = document.getElementById(fieldId);
    if (field) field.focus();
  };
  return (
    <div
      ref={summaryRef}
      role="alert"
      tabIndex={-1}
      data-testid={testId}
      className={cn(
        "rounded-lg border border-l-4 border-rose-200 border-l-rose-600 bg-rose-50 p-3 dark:border-rose-500/30 dark:border-l-rose-600 dark:bg-rose-500/10",
        FOCUS_RING,
        className
      )}
    >
      <h2 className="text-sm font-semibold text-rose-700 dark:text-rose-400">There is a problem</h2>
      <ul className="mt-1 space-y-1">
        {errors.map(({ fieldId, message }) => (
          <li key={fieldId}>
            <a
              href={`#${fieldId}`}
              onClick={(event) => focusField(event, fieldId)}
              className={cn("text-sm text-rose-700 underline underline-offset-2 dark:text-rose-400", FOCUS_RING)}
            >
              {message}
            </a>
          </li>
        ))}
      </ul>
    </div>
  );
}

/**
 * Props for a field and its message: `aria-invalid` and `aria-describedby`
 * (kept alongside any hint id) while `message` is set.
 */
export function fieldErrorProps(fieldId, message, describedBy) {
  const ids = [describedBy, message ? `${fieldId}-error` : null].filter(Boolean).join(" ");
  return {
    "aria-invalid": message ? "true" : undefined,
    "aria-describedby": ids || undefined,
  };
}

/** The message below a field; nothing when there is no message. */
export function FieldError({ fieldId, message, className }) {
  if (!message) return null;
  return (
    <p id={`${fieldId}-error`} className={cn("mt-1 text-xs text-rose-700 dark:text-rose-400", className)}>
      {message}
    </p>
  );
}
