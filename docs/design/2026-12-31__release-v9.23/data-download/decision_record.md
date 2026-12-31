**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-31__release-v9.23
**Stories:** ST-33 (BLG-FEAT-104) — EPIC-02; ST-41 (BLG-FE-337) — EPIC-03

# Decision Record — Settings: Data Download and Unsaved Edits

Spec impact: `pages/settings.md` v1.16 (§7 Your Data, §Unsaved Edits).

## 1. Download all my data

*Covers ST-33.*

- A last section, "Your data": "Download a copy of your trading records as a zip of CSV files." and a secondary button "Download all my data" (`data-testid="download-all-data"`). It is not part of Save.
- While it runs the button reads "Preparing…" and is disabled. On success the browser saves `trading-data-{YYYY-MM-DD}.zip` (UTC date). On failure: "The download failed. Please try again." (`role="alert"`).
- **In the zip:** one CSV per record type, plus `manifest.json` with the export time, schema version and row count of each file. A type with no rows still has a file with its headings.

| Record type | Stored in |
|---|---|
| Positions, open and closed | `positions` |
| Closed trades | `trade_history` |
| Trade plans | `trade_plans` |
| Journal notes and reflections | `trade_history` note fields, `trade_reflections` |
| Red-flag events | `red_flag_events` |
| Cash transactions | `cash_transactions` |
| Portfolio snapshots | `portfolio_history` |
| Stock splits | `position_split_adjustments` |
| Signals | `signals` |
| Watchlist | `watchlist` |
| Settings and their change log | `settings`, `settings_change_log` |

- **Left out:** keys and tokens, API and AI call logs, caches, job records and test-run tables.

## 2. Unsaved edits

*Covers ST-41.*

Leaving Settings with unsaved edits asks first: title "Leave without saving?", text "Your changes to Settings haven't been saved.", buttons **Stay** (focused first) and **Leave**. Escape means Stay.

- It covers in-app links, sidebar items, palette choices and keyboard shortcuts. Closing or reloading the tab uses the browser's own prompt.
- **Stated limit:** the browser's Back and Forward buttons do not ask. The app's router (`HashRouter`) cannot hold them.
- Edits that are put back to the saved values do not count.

## 3. Pre-approval checks (design gate STEP 2.2)

**Data sources:** a new endpoint returns the zip; its contract, `openapi.yaml` entry and `backend/routers/test.py` entry land in the same commit. **Gap closed by ST-33.** Every type is read for the whole portfolio, with no date filter.

**Writers:** the endpoint only reads. No writer changes.

**Worked examples**

| Data | Zip |
|---|---|
| no trades yet | `closed_trades.csv` with headings only; manifest count 0 |
| 1 trade | 1 row; count 1 |
| a trade with no P&L | blank cell, not 0 |
| notes with commas, quotes or line breaks | quoted CSV |
| a note starting with `=`, `+`, `-` or `@` | escaped, so a spreadsheet does not run it |
| downloaded at 23:59 or 00:01 UTC | file name uses the UTC date |

| Settings edit, then | Result |
|---|---|
| Theme changed, "Ticker Universe" clicked | asks |
| Theme changed and changed back | leaves |
| Theme changed and saved | leaves |
| Save in progress | asks until it succeeds |
| Save failed | asks |
| Stay | same page, edits kept |

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Ask before leaving | form compared with saved values | same / different | no / yes |
| Download button | request | idle / running / failed | enabled / disabled / enabled with message |

A download while edits are unsaved does not leave the page and does not ask. The file holds the saved settings.

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| In-app navigation | links; `Layout.js:356`; `CommandPalette.js:116–139` | One shared guard, used by all three |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-31. Product Owner: approved (the user, in session, 2026-12-31).
