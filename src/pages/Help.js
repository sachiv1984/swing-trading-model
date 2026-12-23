/**
 * Help — the "How this works" view (ST-01, BLG-UX-16, EPIC-01, v9.19).
 *
 * Static page: what the app does, the daily routine, the core terms and
 * where the user's data goes (ST-03, BLG-UX-18). If a service is added or
 * removed, DATA_SERVICES changes in the same story (help.md §3.4). No API call, so no loading, empty or
 * error state. Term numbers come from src/constants/strategy.js, the same
 * constants the Settings strategy block reads.
 *
 * Spec: docs/specs/frontend/pages/help.md v0.2;
 *       docs/specs/frontend/pages/navigation.md v2.8 §How This Works Route.
 * Design: docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md §3.
 */
import { useEffect } from "react";
import { Link, useLocation } from "react-router-dom";
import PageHeader from "../components/ui/PageHeader";
import { PAGE_LABELS } from "../lib/pageLabels";
import { FOCUS_RING } from "../lib/focusRing";
import {
  ATR_PERIOD_DAYS,
  GRACE_PERIOD_DAYS,
  INITIAL_ATR_MULTIPLIER,
  PROFIT_ATR_MULTIPLIER,
} from "../constants/strategy";

const LINK_CLASS = `text-cyan-700 dark:text-cyan-400 hover:text-cyan-800 dark:hover:text-cyan-300 underline underline-offset-2 rounded-sm ${FOCUS_RING}`;

const SECTION_CLASS = "space-y-3";
const H2_CLASS = "text-lg font-semibold text-app-fg";
const BODY_CLASS = "text-sm text-app-fg leading-relaxed";

// In the Dashboard Today list's group order (dashboard.md §1B).
const ROUTINE_STEPS = [
  { text: "Check the market regime for the US and UK.", to: "/", label: PAGE_LABELS.DashboardHome },
  { text: "Review any exits due.", to: "/Positions", label: PAGE_LABELS.Positions },
  {
    text: "Near month end, check which holdings are outside the momentum ranking, before the rebalance on the last trading day.",
    to: "/Positions",
    label: PAGE_LABELS.Positions,
  },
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
    id: "open-r",
    term: "Open R",
    definition:
      "An open position's profit or loss so far, measured in R. +0.50R means the price has risen by half the distance from your entry to your initial stop.",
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
    id: "profit-stop",
    term: "Profit-aware stop",
    definition: `After the grace period, once a position is in profit, its stop follows more closely (${PROFIT_ATR_MULTIPLIER}× ATR instead of ${INITIAL_ATR_MULTIPLIER}×) and is never set below your entry. A stop can rise but never falls.`,
  },
  {
    id: "regime",
    term: "Market regime",
    definition:
      "Whether the market's index is above its 200-day moving average (risk-on) or below it (risk-off): the S&P 500 (SPY) for the US and the FTSE 100 for the UK. New entries are not made in a risk-off market, and open positions in it meet an exit rule.",
  },
  {
    id: "rebalance",
    term: "Month-end rebalance",
    definition:
      "On the last trading day of each month, a holding that is not in that day's momentum ranking meets an exit rule, even in its grace period. It appears on Signals as \"Month-End Exit\" that night or the next morning. You confirm the exit yourself.",
  },
  {
    id: "outside-ranking",
    term: "Outside ranking",
    definition:
      "A marker on Positions for a holding that is not in the latest momentum ranking: the top 5 tickers by 12-month momentum that are above their 200-day average in a risk-on market. It is an early view of the month-end test; the ranking can change before then.",
  },
  {
    id: "heat",
    term: "Portfolio heat",
    definition:
      "The total you would lose if every open position hit its stop, as a percentage of the portfolio.",
  },
];

// help.md §3.4. Checked against the senders: backend/routers/ai.py and the
// debrief and monthly narrative services (Anthropic), alerts_service.py and
// si05_digest_service.py (Telegram), database.py (Supabase), edge/worker.js
// (Cloudflare), production-db-backup.yml (GitHub).
export const DATA_SERVICES = [
  {
    service: "Anthropic (AI provider)",
    receives: "Your question, and portfolio details the AI needs: positions, cash, P&L and journal notes",
    when: "Only when you use an AI feature: the daily briefing, Ask the AI, a trade debrief, the monthly summary or the journal summary",
  },
  {
    service: "Telegram",
    receives: "Alert messages and the weekly digest, including P&L and compliance figures",
    when: "When an alert fires or the digest is sent, for the alert types you turn on in",
    link: { to: "/notifications/preferences", label: PAGE_LABELS.NotificationPreferences },
  },
  {
    service: "Supabase (database)",
    receives: "All your data: positions, trades, plans, journal, settings",
    when: "Always: it is where the data is stored",
  },
  {
    service: "Render (app server)",
    receives: "Every request the app makes",
    when: "Always: it runs the app's server",
  },
  {
    service: "Cloudflare (sign-in and app delivery)",
    receives: "Your sign-in, and everything that passes between your browser and the app, including your data",
    when: "Always: it checks who you are, and every page and request from your browser goes through it",
  },
  {
    service: "GitHub (backups and scheduled jobs)",
    receives: "A daily backup copy of all your data, and the results of the app's scheduled jobs",
    when: "Every day, when the backup and scheduled jobs run",
  },
  {
    service: "Yahoo Finance",
    receives: "Ticker symbols the app looks up",
    when: "When prices, history, earnings dates, sectors or splits are fetched (US price history comes from Alpaca first)",
  },
  {
    service: "Alpha Vantage",
    receives: "Nothing of yours; it sends the app a list of US earnings dates",
    when: "Once a day, when an earnings date is needed",
  },
  {
    service: "Alpaca (US market data and paper trading)",
    receives: "The ticker and share count of each US position you open, and the ticker when you close it, to mirror it in a paper-trading account; US ticker symbols for price history and news",
    when: "When you open or close a US position, and when US prices, history or news are fetched",
  },
];

const CELL = "px-3 py-2 align-top text-left";

export default function Help() {
  const location = useLocation();

  // HashRouter keeps "#data" in location.hash, which the browser does not
  // scroll to by itself (help.md §2: the AI data note links to /Help#data).
  useEffect(() => {
    const id = (location.hash || "").replace(/^#/, "");
    if (!id) return;
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ block: "start" });
    // location.key: a repeat visit to the same /Help#data link scrolls again.
  }, [location.hash, location.key]);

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

        <section
          id="data"
          className={`${SECTION_CLASS} scroll-mt-20`}
          data-testid="help-section-data"
          aria-labelledby="help-data"
        >
          <h2 id="help-data" className={H2_CLASS}>Where your data goes</h2>
          <p className={BODY_CLASS}>
            Your data is stored and processed by these services. Nothing is sold or shared for
            advertising.
          </p>
          <div className="overflow-x-auto rounded-lg border border-slate-200 dark:border-slate-700">
            <table className="w-full text-sm text-app-fg" data-testid="help-data-table">
              <thead className="bg-slate-100 dark:bg-slate-800">
                <tr>
                  <th scope="col" className={`${CELL} font-semibold`}>Service</th>
                  <th scope="col" className={`${CELL} font-semibold`}>What it receives</th>
                  <th scope="col" className={`${CELL} font-semibold`}>When</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
                {DATA_SERVICES.map((row) => (
                  <tr key={row.service} data-testid="help-data-row">
                    <th scope="row" className={`${CELL} font-medium`}>{row.service}</th>
                    <td className={CELL}>{row.receives}</td>
                    <td className={CELL}>
                      {row.when}
                      {row.link && (
                        <>
                          {" "}
                          <Link to={row.link.to} className={LINK_CLASS}>
                            {row.link.label}
                          </Link>
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </div>
  );
}
