# help.md

**Owner:** Frontend Specifications & UX Documentation Owner
**Class:** Supporting Document (Class 2)
**Status:** Active
**Version:** 0.5
**Last Updated:** 2026-12-23 (BLG-FE-365, EPIC-01, v9.21 — §3.2 month-end step; §3.3 four new terms); prior — 2026-12-23 (BLG-FE-373, EPIC-03, v9.21 — §3.4: Cloudflare replaces GitHub Pages; GitHub added for backups and scheduled jobs); prior — 2026-12-23 (ST-12, EPIC-02, v9.21, BLG-OPS-238 — §3.4: Alpha Vantage row added); prior history retained — see prior entries in version control
**Design Source (v0.1):** docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md

---

## 1. Purpose and User Goals

A short in-app page that says what the app is for, the daily routine, the strategy's core terms, and where the user's data goes. Before it existed, nothing in the app said what it was for, and the core terms were explained only piecemeal (`docs/ux/site_structure_rereview_2026-11-17.md` §8.1, §12.1).

Users should be able to:
- Learn in one place what the app does and what it does not do (it never places a trade or decides)
- Follow the daily routine in the same order as the Dashboard Today list
- Look up the strategy's core terms (§3.3) in plain words
- See which outside services receive their data, and when

## 2. Route and Entry Points

- **Route:** `/Help`. **Page label:** "How this works" (`glossary.md` §UI Labels). Tab title: "How this works · Momentum Trading Assistant" (`navigation.md` §Browser Tab Title).
- **Entry points:** the sidebar footer link "How this works" (`navigation.md` §Sidebar Footer and Height), the command palette, and the AI data note's "Where your data goes" link (`/Help#data`).
- **Header:** the shared `PageHeader`, with title "How this works" and description "What this app does, the daily routine and the terms it uses." No parent link.

## 3. Layout

One column, `max-w-3xl`, four sections in this order, each an `h2` under the page's single `h1`. `data-testid="help-page"`; sections `data-testid="help-section-{what|routine|terms|data}"`.

### 3.1 What this app does

"This app runs one rules-based momentum strategy with you. Each day it tells you what the rules say to do: check the market regime, exit positions that meet an exit rule, follow the stops, and consider new signals. It computes and checks; it never places a trade or decides for you. Every trade is your decision."

### 3.2 The daily routine

An ordered list in the Dashboard Today list's order, with one link per step:

1. "Check the market regime for the US and UK." → `/`
2. "Review any exits due." → `/Positions`
3. "Near month end, check which holdings are outside the momentum ranking, before the rebalance on the last trading day." → `/Positions`
4. "Note stops that moved and grace periods that end." → `/Positions`
5. "Look at today's new signals, and plan any trade before you enter it." → `/Signals`

Then: "Signals are generated daily at 4 PM UTC on weekdays. Stops are recalculated by the nightly run."

### 3.3 Core terms

A definition list (`<dl>`). Each term is `data-testid="help-term-{r|open-r|atr|grace|profit-stop|regime|rebalance|outside-ranking|heat}"`. Numbers are read from `src/constants/strategy.js`, not typed as literals.

| Term | Definition |
|------|-----------|
| R | "The amount you risk on a trade: the distance from your entry to your initial stop, times the shares. A result of 2R means you made twice what you risked." |
| Open R | "An open position's profit or loss so far, measured in R. +0.50R means the price has risen by half the distance from your entry to your initial stop." |
| ATR (Average True Range) | "How much a share price typically moves in a day, averaged over {ATR_PERIOD_DAYS} days. Stops are set a number of ATRs below the price: {INITIAL_ATR_MULTIPLIER}× for new and losing positions, {PROFIT_ATR_MULTIPLIER}× for profitable ones." |
| Grace period | "The first {GRACE_PERIOD_DAYS} calendar days after entry. The stop is calculated but not enforced, so normal early swings do not stop you out." |
| Profit-aware stop | "After the grace period, once a position is in profit, its stop follows more closely ({PROFIT_ATR_MULTIPLIER}× ATR instead of {INITIAL_ATR_MULTIPLIER}×) and is never set below your entry. A stop can rise but never falls." |
| Market regime | "Whether the market's index is above its 200-day moving average (risk-on) or below it (risk-off): the S&P 500 (SPY) for the US and the FTSE 100 for the UK. New entries are not made in a risk-off market, and open positions in it meet an exit rule." |
| Month-end rebalance | "On the last trading day of each month, a holding that is not in that day's momentum ranking meets an exit rule, even in its grace period. It appears on Signals as \"Month-End Exit\" that night or the next morning. You confirm the exit yourself." |
| Outside ranking | "A marker on Positions for a holding that is not in the latest momentum ranking: the top 5 tickers by 12-month momentum that are above their 200-day average in a risk-on market. It is an early view of the month-end test; the ranking can change before then." |
| Portfolio heat | "The total you would lose if every open position hit its stop, as a percentage of the portfolio." |

Each term may carry its strategy-rule § reference in a tooltip, under the ST-04 rule (`docs/design/2026-12-10__release-v9.19/plain-language-copy/decision_record.md` §2). No § appears in the visible text.

### 3.4 Where your data goes

Anchor `id="data"`. The intro reads "Your data is stored and processed by these services. Nothing is sold or shared for advertising.", followed by a table (`data-testid="help-data-table"`):

| Service | What it receives | When |
|---------|------------------|------|
| Anthropic (AI provider) | Your question, and portfolio details the AI needs: positions, cash, P&L and journal notes | Only when you use an AI feature: the daily briefing, Ask the AI, a trade debrief, the monthly summary or the journal summary |
| Telegram | Alert messages and the weekly digest, including P&L and compliance figures | When an alert fires or the digest is sent, for the alert types you turn on in Notification Preferences (link → `/notifications/preferences`) |
| Supabase (database) | All your data: positions, trades, plans, journal, settings | Always: it is where the data is stored |
| Render (app server) | Every request the app makes | Always: it runs the app's server |
| Cloudflare (sign-in and app delivery) | Your sign-in, and everything that passes between your browser and the app, including your data | Always: it checks who you are, and every page and request from your browser goes through it |
| GitHub (backups and scheduled jobs) | A daily backup copy of all your data, and the results of the app's scheduled jobs | Every day, when the backup and scheduled jobs run |
| Yahoo Finance | Ticker symbols the app looks up | When prices, history, earnings dates, sectors or splits are fetched (US price history comes from Alpaca first) |
| Alpha Vantage | Nothing of yours; it sends the app a list of US earnings dates | Once a day, when an earnings date is needed |
| Alpaca (US market data and paper trading) | The ticker and share count of each US position you open, and the ticker when you close it, to mirror it in a paper-trading account; US ticker symbols for price history and news | When you open or close a US position, and when US prices, history or news are fetched |

If a service is added or removed, this table changes in the same story. The writers checked for v0.2: `backend/services/alpaca_paper_sync_service.py` (called from `backend/main.py` on US position open and close; skipped when no Alpaca paper key is set), `backend/services/news_service.py` (US only) and `screener_data_service.py` (Alpaca first for US history, Yahoo for UK). Its Twelve Data and Stooq fetchers have no callers, so neither service receives anything and neither is listed.

## 4. States

Static content only: no API call, so no loading, empty or error state. Any number in it comes from constants.

## 5. Strategy Constraints (§13)

Factual description only, with no recommendation (§13.1, §13.2). "It never places a trade or decides for you" restates the decision-support boundary. All copy must pass `scripts/check_ui_copy_forbidden_phrases.py`.

## 6. Acceptance Criteria

*From ST-01 (BLG-UX-16) and ST-03 (BLG-UX-18).*

| ID | Criterion | Evidence |
|----|-----------|----------|
| HW-01 | `/Help` renders the four sections, with one `h1` and four `h2`s | Playwright |
| HW-02 | The nine terms in §3.3 are each defined, in order; the grace period shows `GRACE_PERIOD_DAYS` | Playwright |
| HW-03 | The sidebar footer link "How this works" opens `/Help`; no sidebar link has `href="#"` | Playwright |
| HW-04 | The data table lists Anthropic, Telegram, Supabase, Render, Cloudflare, GitHub, Yahoo Finance, Alpha Vantage and Alpaca | Playwright |
| HW-05 | The AI data note's link opens `/Help#data` with the data section in view | Playwright |

## 7. Changelog

| Version | Date | Change |
|---------|------|--------|
| 0.5 | 2026-12-23 | BLG-FE-365, EPIC-01, v9.21: §3.2 gains the month-end step; §3.3 gains Open R, Profit-aware stop, Month-end rebalance and Outside ranking. |
| 0.4 | 2026-12-23 | BLG-FE-373, EPIC-03, v9.21: §3.4 data table names Cloudflare in place of GitHub Pages, and gains GitHub, which holds the daily database backup and runs the scheduled jobs. Since 2026-12-21 the owner's sign-in and all browser traffic pass through Cloudflare (`docs/ops/access_control_runbook.md` §2). |
| 0.3 | 2026-12-23 | ST-12, EPIC-02, v9.21, BLG-OPS-238: §3.4 data table gains Alpha Vantage, the new source of US earnings dates. |
| 0.1 | 2026-12-10 | v9.19 design gate. New spec: the "How this works" view (ST-01, BLG-UX-16) and its "Where your data goes" section (ST-03, BLG-UX-18). Design source: `docs/design/2026-12-10__release-v9.19/app-identity-and-help/decision_record.md` |
