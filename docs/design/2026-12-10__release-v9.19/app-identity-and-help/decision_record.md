**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-10__release-v9.19
**Stories:** ST-01 (BLG-UX-16), ST-02 (BLG-FE-309), ST-03 (BLG-UX-18) — EPIC-01

# Decision Record — One Product Name, a "How this works" View, and Saying Where Data Goes

## 1. Scope of this record

Three EPIC-01 stories that say in the app what it is and where data goes. Order: ST-01 → ST-02 → ST-03 (slice sequencing). Design direction: `docs/ux/site_structure_rereview_2026-11-17.md` §8.1–§8.2 (value proposition, FAQs), §12.1 (privacy communication, misleading patterns) and §14.1 (positioning), adopted by DL-089.

Spec impact: `pages/navigation.md` v2.7 → v2.8 (§Browser Tab Title, §Sidebar Footer and Height, new §How This Works Route); new `pages/help.md` v0.1; `pages/positions.md` v2.31 → v2.32 (§AI chat widget name); `pages/ticker_universe.md` v1.3 → v1.4 (§Deactivate confirmation); `pages/dashboard.md` v4.8 → v4.9 and `pages/trade_history.md` v1.19 → v1.20 (AI data line).

## 2. Product name — Product Owner decision, 2026-12-10

**Name: "Momentum Trading Assistant".** The Product Owner chose it in session on 2026-12-10, from three options. It is already the name in the changelog and backlog. It names the strategy and the decision-support role, and it avoids "Advisor" (re-review §12.1, §14.1).

| Place | Today | After ST-01 |
|-------|-------|-------------|
| Sidebar brand (desktop, `Layout.js` ~541) | "Position Manager" | "Momentum Trading Assistant" |
| Mobile header brand (`Layout.js` ~689) | "Position Manager" | "Momentum Trading Assistant" |
| `APP_TITLE` (`src/lib/pageLabels.js:80`), so every tab title | "{label} · Position Manager" | "{label} · Momentum Trading Assistant" |
| `public/index.html` `<title>` (pre-render) | "Position Manager" | "Momentum Trading Assistant" |
| `public/index.html` meta description | "Swing Trading Position Manager" | "Momentum Trading Assistant: a daily checklist for one rules-based momentum strategy" |
| PDF export header (`ExportModal.js:159`) | "Position Manager - Performance Report" | "Momentum Trading Assistant — Performance Report" |
| `design_system.md` §Overview ("the Position Manager Web App") | — | Updated in-story (outside this gate's write scope) |

The sidebar brand may wrap to two lines at the sidebar's width. It must not be truncated with an ellipsis. Tests that assert the old title (`browser-tab-title.spec.js` SC-BTT-01..06, `ticker-universe.spec.js:132`, `sidebar-nav-groups.spec.js:292`) change in the same commit.

## 3. The "How this works" view

### 3.1 Route, entry point and label

- **Route:** `/Help`. **Page label:** "How this works", which goes into `glossary.md` §UI Labels in-story (outside this gate's write scope). Tab title: "How this works · Momentum Trading Assistant".
- **Entry point:** the sidebar footer link (§4). Also listed in the command palette under the label "How this works". It is not a sidebar area item: it is reference, not a job.
- **Shell:** the standard `PageHeader`, with title "How this works" and description "What this app does, the daily routine and the terms it uses." There is no parent link.

### 3.2 Content (sections in order, each an `h2`)

1. **What this app does.** "This app runs one rules-based momentum strategy with you. Each day it tells you what the rules say to do: check the market regime, exit positions that meet an exit rule, follow the stops, and consider new signals. It computes and checks; it never places a trade or decides for you. Every trade is your decision."
2. **The daily routine.** An ordered list matching the Dashboard Today list's group order (`dashboard.md` §1B), with one link each:
   1. "Check the market regime for the US and UK." → `/` (Dashboard)
   2. "Review any exits due." → `/Positions`
   3. "Note stops that moved and grace periods that end." → `/Positions`
   4. "Look at today's new signals, and plan any trade before you enter it." → `/Signals`
   
   Then one sentence on timing, taken from the copy the app already shows: "Signals are generated daily at 4 PM UTC on weekdays. Stops are recalculated by the nightly run."
3. **Core terms.** A definition list (`<dl>`), one entry per term, in this order. The numbers come from `src/constants/strategy.js`, so they are not typed as literals.
   - **R** — "The amount you risk on a trade: the distance from your entry to your initial stop, times the shares. A result of 2R means you made twice what you risked."
   - **ATR (Average True Range)** — "How much a share price typically moves in a day, averaged over {ATR_PERIOD_DAYS} days. Stops are set a number of ATRs below the price: {INITIAL_ATR_MULTIPLIER}× for new and losing positions, {PROFIT_ATR_MULTIPLIER}× for profitable ones."
   - **Grace period** — "The first {GRACE_PERIOD_DAYS} calendar days after entry. The stop is calculated but not enforced, so normal early swings do not stop you out."
   - **Market regime** — "Whether the market's index is above its 200-day moving average (risk-on) or below it (risk-off): the S&P 500 (SPY) for the US and the FTSE 100 for the UK. New entries are not made in a risk-off market, and open positions in it meet an exit rule."
   - **Portfolio heat** — "The total you would lose if every open position hit its stop, as a percentage of the portfolio."
4. **Where your data goes** (ST-03; §5). Anchor `id="data"`.

Copy rules: no § references in the visible text (ST-04 decision); each term may carry its § reference in a tooltip under ST-04's rule. All copy must pass `scripts/check_ui_copy_forbidden_phrases.py`. No AI content and no figures from the user's own data appear on this page, so it has no data source and no loading or error state.

### 3.3 Markup

- `data-testid="help-page"`; each section `data-testid="help-section-{what|routine|terms|data}"`; each term `data-testid="help-term-{r|atr|grace|regime|heat}"`.
- One `h1` (from `PageHeader`) and four `h2`s, per ST-07's heading rule.

## 4. The sidebar "Docs" link

The footer's "Docs" link (`Layout.js` ~829–835: `href="#"` with an external-link icon) becomes an internal router link:

- Text: "How this works". No external-link icon, because it does not leave the app.
- Target: `/Help` (router-relative; `/#/Help` in the address bar).
- `data-testid="sidebar-footer-help"`; same `text-xs` muted styling as today, with the shared focus ring (ST-08).
- AC check: no element in the sidebar has `href="#"`.

## 5. Where your data goes

### 5.1 The "Where your data goes" section (on `/Help`, §3.2 item 4)

An intro sentence followed by a table (`data-testid="help-data-table"`):

"Your data is stored and processed by these services. Nothing is sold or shared for advertising."

| Service | What it receives | When |
|---------|------------------|------|
| Anthropic (AI provider) | Your question, and portfolio details the AI needs: positions, cash, P&L and journal notes | Only when you use an AI feature: the daily briefing, Ask the AI, a trade debrief, the monthly summary or the journal summary |
| Telegram | Alert messages and the weekly digest, including P&L and compliance figures | When an alert fires or the digest is sent, for the alert types you turn on in Notification Preferences |
| Supabase (database) | All your data: positions, trades, plans, journal, settings | Always: it is where the data is stored |
| Render (app server) | Every request the app makes | Always: it runs the app's server |
| GitHub Pages | Nothing of yours; it serves the app's files to your browser | When the app loads |
| Yahoo Finance | Ticker symbols the app looks up | When prices, history, earnings or splits are fetched |

The Telegram row links to `/notifications/preferences` ("Notification Preferences").

### 5.2 One line in the AI disclaimer

`AiDisclaimer` (`src/components/shared/AiDisclaimer.js`) gains one line in both variants, under the existing text:

"Uses Anthropic: your question and portfolio details are sent to answer it. Where your data goes"

- "Where your data goes" is a router link to `/Help#data` (`data-testid="ai-data-note-link"`). The line is `text-xs text-app-muted`, not italic, `data-testid="ai-data-note"`.
- The badge variant's wording is "Uses Anthropic: portfolio details are sent to generate this. Where your data goes", because the briefing and the monthly summary have no question.
- **AI surfaces that do not use `AiDisclaimer` today** (callers check, §7.5): the Trade History AI Journal Summary (`TradeHistory.js` ~225, `POST /ai/journal-summary`) and the Post-Trade Debrief (`TradeDebrief.js`, `POST /trades/{id}/debrief`). Each gains the same line, via an `AiDataNote` component exported from `AiDisclaimer.js`, placed under its existing advisory text. After ST-03, all five AI surfaces show it.

### 5.3 Chat name — Product Owner and AI Compliance & Governance Officer decision, 2026-12-10

**Name: "Ask the AI".** The user chose it in session on 2026-12-10, holding both roles named in the story. It says what the feature is without claiming to advise, and it matches the label the Dashboard briefing card already uses for the same `POST /ai/chat` call.

| Place (`AiChatWidget.js`) | Today | After |
|---------------------------|-------|-------|
| Launcher pill (~243) | "Ask Advisor" | "Ask the AI" |
| Panel header (~138) | "AI Trade Advisor" | "Ask the AI" |
| Close button `aria-label` (~147) | "Close AI Trade Advisor" | "Close Ask the AI" |
| Amber "Advisory" badge | unchanged | unchanged |

Code comments that name the widget (`Signals.js:442`, `Positions.js:1577`) are renamed in-story so a search for the old name finds nothing user-facing. `positions.md` §AI Trade Advisor Widget is renamed §Ask the AI Widget (v2.32).

### 5.4 Deactivate confirmation (Ticker Universe)

`TickerUniverse.js:279` `window.confirm` text: "Permanently deactivate {TICKER}? (It can be re-added later.)" → **"Deactivate {TICKER}? You can re-add it later."** The `window.confirm` mechanism is unchanged (a shared `ConfirmationModal` is not in scope). The wording is true: `DELETE /ticker-universe/{ticker}` is a soft delete (`active = FALSE`, `backend/routers/ticker_universe.py` `delete_ticker`). This gate also corrected `ticker_universe.md` §7, which still described an inline "Remove {TICKER} from the universe? This cannot be undone." confirmation that the code no longer shows (spec drift, fixed in v1.4).

## 6. §13 and compliance notes

- The help view and the data note are factual descriptions of the system. They make no recommendation (§13.1, §13.2). "It never places a trade or decides for you" restates §13's decision-support boundary.
- The chat rename removes the "Advisor" framing; no AI behaviour changes, so the BLG-FEAT-50/51 §13 review (`docs/product/decisions/decisions--2026-06-24__release-v6.2--BLG-FEAT-50-51-section13-review.md`) still covers the chat.
- The "Uses Anthropic" line is not the advisory disclaimer. It does not replace or weaken "AI responses are advisory only…", which stays first.

## 7. Pre-approval checks (design gate STEP 2.2)

### 7.1 Data sources

| Field shown | View and population | Source | Whole population? | Gap |
|-------------|--------------------|--------|-------------------|-----|
| Term definitions' numbers (10, 14, 5×, 2×) | `/Help`, every term | `src/constants/strategy.js` (`GRACE_PERIOD_DAYS`, `ATR_PERIOD_DAYS`, `INITIAL_ATR_MULTIPLIER`, `PROFIT_ATR_MULTIPLIER`) | Yes: constants | None |
| Data-flow table | `/Help` | Static copy, checked against `alerts_service.py` (Telegram), `si05_digest_service.py` (digest), `backend/routers/ai.py` (Anthropic), `database.py` (Supabase), `deploy.yml` (Pages) | n/a | None |
| Version label in footer | unchanged | unchanged | — | — |

No new API field is displayed.

### 7.2 Writers

| Claim | Writers found | Holds? |
|-------|---------------|--------|
| "Alert messages and the weekly digest go to Telegram" | `alerts_service.py` (Telegram send on notification), `si05_digest_service.py` (digest send) — re-review §12.1 citations; there is no email sending in `backend/` (re-review §12.1, v9.18 ST-03) | Yes |
| "AI features send portfolio details to Anthropic" | `backend/routers/ai.py` (`/ai/daily-briefing`, `/ai/chat`, `/ai/journal-summary`), the debrief and monthly narrative services | Yes |
| "Only the five named surfaces call the AI" | Front-end callers of `/ai/*` that send content: `AiDailyBriefing.js`, `AiChatWidget.js`, `TradeHistory.js` (journal summary), `MonthlyNarrativeCard.js`, `TradeDebrief.js`; `Settings.js` calls `/ai/monthly-cost` and `/ai/spend-trend`, which send nothing to the provider | Yes |

### 7.3 Worked examples

None in scope: no value shows on two surfaces and no rule has a threshold. The term definitions read the same constants the Settings strategy block reads, so they cannot disagree with it.

### 7.4 Dependent states

| Rule | Depends on | State | Result |
|------|-----------|-------|--------|
| `AiDataNote` shows | the AI surface rendering its content or its empty state | loading | not shown (the surface shows its skeleton) |
| | | ready / empty (e.g. "no briefing yet") | shown |
| | | error | shown (the user may retry, which sends data) |

### 7.5 Callers

| Changed | Callers (`file:line`) | Covered |
|---------|-----------------------|---------|
| `AiDisclaimer` (new line, both variants) | `AiChatWidget.js:6` (footer), `AiDailyBriefing.js:147` (badge), `MonthlyNarrativeCard.js:154` (badge) | All three, §5.2 |
| `APP_TITLE` (`pageLabels.js:80`) | `Layout.js` tab-title effect; tests `browser-tab-title.spec.js`, `ticker-universe.spec.js:132`, `sidebar-nav-groups.spec.js:292` | §2 |
| Sidebar footer link | `Layout.js` ~829 only | §4 |

## 8. Approval

- **Head of UX & Design:** approved 2026-12-10 (agent-mediated, Design Gate Engine).
- **Product Owner:** product name and chat name decided in session 2026-12-10; artefact approval recorded in `claude/cycles/2026-12-10__release-v9.19/design_gate.md`.
- **AI Compliance & Governance Officer:** chat name decided in session 2026-12-10 (the user holding the role).
