**Owner:** Head of UX & Design
**Class:** Design Decision Record
**Status:** Approved
**Cycle:** 2026-12-29__release-v9.22
**Stories:** ST-02 (BLG-FE-366) — EPIC-01

# Decision Record — Share-Matching Statement on the Tax-Year Report

Spec impact: `pages/reports.md` v0.36 (§Disclaimer Banner).

## 1. Statement

"Each trade's profit is worked out on its own. HMRC's same-day, 30-day and share-pooling rules are not applied, so your gains for Capital Gains Tax may differ. This does not matter for shares held in an ISA."

It states what the figures are. It gives no tax advice, and the existing disclaimer stays above it.

## 2. Placement

- Page: second line of the disclaimer banner.
- PDF: second paragraph under the disclaimer, same style.
- CSV: sixth metadata row, key "Share Matching". The blank row and headings move down one row. The headings move from row 7 to row 8, so anyone reading the file by row number must adjust; `reports_endpoints.md` says so in the same commit.

## 3. Pre-approval checks (design gate STEP 2.2)

**Data sources**

| Field shown | View and population | Endpoint | Contract | Whole population? | How closed |
|---|---|---|---|---|---|
| Statement | Tax Year page, PDF, CSV; every year | static text | none needed | Yes | One backend constant for PDF and CSV; a test checks the page's text is the same |

**Writers**

| Claim | Writers found | Holds? | How closed |
|---|---|---|---|
| "Profit is per trade, with no matching or pooling" | `reports_service.py:880–886` (cost basis note), `get_tax_year_report` | Yes | — |

**Worked examples**

| Case | Page | PDF | CSV |
|---|---|---|---|
| year with trades | statement | statement | row 6, headings on row 8 |
| year with no trades | statement | statement | row 6, headings on row 8, no data rows |
| restated year | statement and the restated notice | both | as above |

No date rule: the text does not depend on the year.

**Dependent states**

| Rule | Depends on | State | Result |
|---|---|---|---|
| Statement shown | page state | loading / error / ready or empty | as the disclaimer banner in each |

**Callers**

| Changed | Callers | Covered |
|---|---|---|
| `build_tax_year_pdf` | `main.py:1136` | Yes |
| `build_tax_year_csv` | `main.py:1145` | Yes |
| `_DISCLAIMER` | `reports_service.py:802` only | Unchanged; the statement is a new constant |
| `build_monthly_pnl_csv` | its own cost-basis note (`:920`) | No change: not a tax report |
| Tests | CSV layout tests that read rows by number | Updated in-story |

## Approval

Head of UX & Design: approved (agent-mediated, Design Gate Engine), 2026-12-29. Product Owner: with the gate's artefacts.
