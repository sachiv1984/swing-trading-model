/**
 * Help — the "How this works" view (ST-01, BLG-UX-16, EPIC-01, v9.19).
 *
 * Static page: what the app does, the daily routine, the core terms and
 * (ST-03) where the user's data goes. No API call, so no loading, empty or
 * error state. Term numbers come from src/constants/strategy.js, the same
 * constants the Settings strategy block reads.
 *
 * Spec: docs/specs/frontend/pages/help.md v0.1;
 *       docs/specs/frontend/pages/navigation.md v2.8 §How This Works Route.
 * Design: docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md §3.
 */
import { useEffect } from "react";
import { Link, useLocation } from "react-router-dom";
import PageHeader from "../components/ui/PageHeader";
import { PAGE_LABELS } from "../lib/pageLabels";
import {
  ATR_PERIOD_DAYS,
  GRACE_PERIOD_DAYS,
  INITIAL_ATR_MULTIPLIER,
  PROFIT_ATR_MULTIPLIER,
} from "../constants/strategy";

const LINK_CLASS =
  "text-cyan-700 dark:text-cyan-400 hover:text-cyan-800 dark:hover:text-cyan-300 underline underline-offset-2";

const SECTION_CLASS = "space-y-3";
const H2_CLASS = "text-lg font-semibold text-app-fg";
const BODY_CLASS = "text-sm text-app-fg leading-relaxed";

// In the Dashboard Today list's group order (dashboard.md §1B).
const ROUTINE_STEPS = [
  { text: "Check the market regime for the US and UK.", to: "/", label: PAGE_LABELS.DashboardHome },
  { text: "Review any exits due.", to: "/Positions", label: PAGE_LABELS.Positions },
  { text: "Note stops that moved and grace periods that end.", to: "/Positions", label: PAGE_LABELS.Positions },
  {
    text: "Look at today's new signals, and plan any trade before you enter it.",
    to: "/Signals",
    label: PAGE_LABELS.Signals,
  },
];

export const HELP_TERMS = [
  {
    id: "r",
    term: "R",
    definition:
      "The amount you risk on a trade: the distance from your entry to your initial stop, times the shares. A result of 2R means you made twice what you risked.",
  },
  {
    id: "atr",
    term: "ATR (Average True Range)",
    definition: `How much a share price typically moves in a day, averaged over ${ATR_PERIOD_DAYS} days. Stops are set a number of ATRs below the price: ${INITIAL_ATR_MULTIPLIER}× for new and losing positions, ${PROFIT_ATR_MULTIPLIER}× for profitable ones.`,
  },
  {
    id: "grace",
    term: "Grace period",
    definition: `The first ${GRACE_PERIOD_DAYS} calendar days after entry. The stop is calculated but not enforced, so normal early swings do not stop you out.`,
  },
  {
    id: "regime",
    term: "Market regime",
    definition:
      "Whether the market's index is above its 200-day moving average (risk-on) or below it (risk-off): the S&P 500 (SPY) for the US and the FTSE 100 for the UK. New entries are not made in a risk-off market, and open positions in it meet an exit rule.",
  },
  {
    id: "heat",
    term: "Portfolio heat",
    definition:
      "The total you would lose if every open position hit its stop, as a percentage of the portfolio.",
  },
];

export default function Help() {
  const location = useLocation();

  // HashRouter keeps "#data" in location.hash, which the browser does not
  // scroll to by itself (help.md §2: the AI data note links to /Help#data).
  useEffect(() => {
    const id = (location.hash || "").replace(/^#/, "");
    if (!id) return;
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ block: "start" });
  }, [location.hash]);

  return (
    <div className="p-4 md:p-6 lg:p-8 max-w-3xl mx-auto" data-testid="help-page">
      <PageHeader
        title={PAGE_LABELS.Help}
        description="What this app does, the daily routine and the terms it uses."
      />

      <div className="space-y-8">
        <section className={SECTION_CLASS} data-testid="help-section-what" aria-labelledby="help-what">
          <h2 id="help-what" className={H2_CLASS}>What this app does</h2>
          <p className={BODY_CLASS}>
            This app runs one rules-based momentum strategy with you. Each day it tells you what the
            rules say to do: check the market regime, exit positions that meet an exit rule, follow
            the stops, and consider new signals. It computes and checks; it never places a trade or
            decides for you. Every trade is your decision.
          </p>
        </section>

        <section className={SECTION_CLASS} data-testid="help-section-routine" aria-labelledby="help-routine">
          <h2 id="help-routine" className={H2_CLASS}>The daily routine</h2>
          <ol className={`${BODY_CLASS} list-decimal pl-5 space-y-2`}>
            {ROUTINE_STEPS.map((step) => (
              <li key={step.text} data-testid="help-routine-step">
                {step.text}{" "}
                <Link to={step.to} className={LINK_CLASS}>
                  {step.label}
                </Link>
              </li>
            ))}
          </ol>
          <p className={BODY_CLASS}>
            Signals are generated daily at 4 PM UTC on weekdays. Stops are recalculated by the
            nightly run.
          </p>
        </section>

        <section className={SECTION_CLASS} data-testid="help-section-terms" aria-labelledby="help-terms">
          <h2 id="help-terms" className={H2_CLASS}>Core terms</h2>
          <dl className="space-y-4">
            {HELP_TERMS.map((t) => (
              <div key={t.id} data-testid={`help-term-${t.id}`}>
                <dt className="text-sm font-semibold text-app-fg">{t.term}</dt>
                <dd className={`${BODY_CLASS} mt-1`}>{t.definition}</dd>
              </div>
            ))}
          </dl>
        </section>
      </div>
    </div>
  );
}
