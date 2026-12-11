/**
 * signTone — the text colour class for a signed money or percent figure.
 *
 * A figure is coloured by its own sign, never by the list it sits in: a
 * winning trade in a "losing trades" or "worst" list is still a gain
 * (BLG-FE-349, v9.19). Zero, null and non-numbers are neutral.
 */
export const POSITIVE_TONE = "text-app-positive";
export const NEGATIVE_TONE = "text-app-negative";
export const NEUTRAL_TONE = "text-slate-700 dark:text-slate-300";

export function signTone(value) {
  if (value === null || value === undefined || value === "") return NEUTRAL_TONE;
  const n = typeof value === "number" ? value : Number(value);
  if (!Number.isFinite(n) || n === 0) return NEUTRAL_TONE;
  return n > 0 ? POSITIVE_TONE : NEGATIVE_TONE;
}
