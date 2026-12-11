'use strict';

/**
 * Shared AI advisory disclaimer (BLG-FE-81).
 *
 * Consolidates the two disclaimer renderings that were previously
 * hand-duplicated in AiDailyBriefing.js ("badge" variant) and
 * AiChatWidget.js ("footer" variant). Each site independently fixed
 * disclaimer contrast in v6.4 (BLG-UX-01 / BLG-UX-02) — the slate values
 * below are those WCAG-AA-passing values, carried over unchanged. This is
 * a structural extraction only; no visual change to either consumer.
 *
 * @param {"badge"|"footer"} variant - which rendered shape to produce
 * @param {string} [testId] - data-testid applied to the disclaimer text node
 * @param {string} [caption] - "badge" variant only: the non-dismissible caption
 *   beside the badge. Defaults to the original text, so existing consumers are
 *   unchanged (ST-25, EPIC-04, v9.11 — the Monthly P&L AI summary needs its own).
 * @param {string} [badgeTestId] - "badge" variant only: data-testid on the badge span
 */
import { Link } from 'react-router-dom';
import { FOCUS_RING } from '../../lib/focusRing';

const DEFAULT_BADGE_CAPTION = 'All actions require your confirmation';

// The AI data note (ST-03, BLG-UX-18, v9.19; help.md §3.4; design record
// app-identity-and-help §5.2): one line naming what is sent and to whom, with
// a link to the "Where your data goes" section of /Help. "question" is for
// the chat (the user asks); "generate" for surfaces with no question.
const DATA_NOTE_TEXT = {
  question: 'Uses Anthropic: your question and portfolio details are sent to answer it.',
  generate: 'Uses Anthropic: portfolio details are sent to generate this.',
};

export function AiDataNote({ kind = 'generate', className = '' }) {
  return (
    <p className={`text-xs text-app-muted ${className}`.trim()} data-testid="ai-data-note">
      {DATA_NOTE_TEXT[kind]}{' '}
      <Link
        to="/Help#data"
        data-testid="ai-data-note-link"
        className={`underline underline-offset-2 hover:text-app-fg rounded-sm ${FOCUS_RING}`}
      >
        Where your data goes
      </Link>
    </p>
  );
}

/**
 * @param {boolean} [showDataNote] - show the AI data note under the
 *   disclaimer (default true). A caller hides it while its content loads
 *   (dashboard.md v4.9: ready, empty and error states only).
 * @param {"generate"|"question"} [dataNoteKind] - "badge" variant only: the
 *   note's wording. A card that also takes a typed question (the Dashboard
 *   briefing) passes "question" (dashboard.md v4.10). The footer variant is
 *   the chat, so it always uses "question".
 */
export default function AiDisclaimer({ variant = 'footer', testId, caption = DEFAULT_BADGE_CAPTION, badgeTestId, showDataNote = true, dataNoteKind = 'generate' }) {
  if (variant === 'badge') {
    return (
      <div className="space-y-1">
        <div className="flex items-center gap-2">
          <span
            className="text-xs font-semibold px-2 py-0.5 rounded bg-amber-700 text-white"
            data-testid={badgeTestId}
          >
            AI Advisory
          </span>
          <span
            className="text-xs text-slate-700 dark:text-slate-300 italic"
            data-testid={testId}
          >
            {caption}
          </span>
        </div>
        {showDataNote && <AiDataNote kind={dataNoteKind} />}
      </div>
    );
  }

  return (
    <div className="px-3 pb-2">
      <p
        className="text-xs text-slate-600 dark:text-slate-400 italic text-center"
        data-testid={testId}
      >
        AI responses are advisory only. All trade decisions require human confirmation.
      </p>
      {showDataNote && <AiDataNote kind="question" className="text-center mt-0.5" />}
    </div>
  );
}
