**Owner:** Head of Engineering; Infrastructure & Operations Owner
**Class:** Operational Record (Class 3)
**Status:** Active
**Version:** 1.1
**Last Updated:** 2026-12-14 (ST-37, BLG-TECH-24, EPIC-05, v9.19 — pinned-Python resolve step added; numpy held at 2.4.x); prior — 2026-08-04 (created, ST-19, EPIC-04, v8.2)
**Lifecycle Guide:** claude/charter/document_lifecycle_guide.md
**Created by:** ST-19 (BLG-OPS-116, EPIC-04, v8.2)

---

# Backend Dependency Upgrade Cadence

## Purpose

`backend/requirements.txt` pins every dependency to an exact version (`==`). Exact pinning gives reproducible builds but means no dependency ever updates itself — without a deliberate review cadence, pinned versions drift indefinitely behind upstream, accumulating unpatched CVEs and eventually forcing a large, risky multi-version jump instead of small, regular ones. This document defines that cadence.

## Cadence

**Quarterly**, aligned to calendar quarters (Jan–Mar, Apr–Jun, Jul–Sep, Oct–Dec). Review during the first completed sprint cycle of each new quarter — do not block a specific sprint's scope on it; fold it into that sprint's operations/CI-hardening-type EPIC if one exists, or file it as a standalone backlog item (`BLG-OPS-*`, Type: Operations / Infrastructure) if none does.

**Rationale for quarterly (not monthly or annual):** `backend/requirements.txt` currently pins 16 dependencies (`fastapi`, `starlette`, `uvicorn`, `pandas`, `numpy`, `requests`, `python-dateutil`, `pydantic`, `psycopg2-binary`, `sqlalchemy`, `httpx`, `anthropic`, `pytest`, `pytest-cov`, `reportlab`, `yfinance`). Monthly is disproportionate overhead for a dependency set this size with no history of urgent CVEs (the existing `Dependency CVE Scan (pip-audit)` CI gate already catches urgent security issues continuously, independent of this cadence). Annual is too infrequent — it risks exactly the large-jump problem this cadence exists to prevent, and several of these packages (`fastapi`, `pydantic`, `anthropic`) ship frequent minor releases.

## Review Procedure

1. Run `backend/.venv/bin/python3 -m pip list --outdated` (per `CLAUDE.md` §9 — the project virtualenv, not system Python) to list every dependency with a newer version available.
2. For each outdated dependency, check its changelog/release notes for the versions between the pinned version and latest — flag any breaking (major-version) changes.
3. Upgrade patch and minor versions directly (low risk, run the full test suite after). Major-version upgrades get their own backlog item if breaking changes are found — do not bundle a breaking major upgrade into the routine quarterly pass.
3a. **Check every bump resolves on the pinned Python** before committing it: run `python3 scripts/check_requirements_resolve_pinned_python.py --pip backend/.venv/bin/python3`. It resolves `backend/requirements.txt` and `backend/requirements-dev.txt`, with every dependency, for the version in `backend/.python-version` (3.11.0; `render.yaml` and CI use the same), not for the venv's own Python. A newer release that needs a newer Python stays at the last release that supports the pin; add it to **Held Pins** below. The same check runs in CI on every PR that changes a requirements file (`.github/workflows/requirements-resolve-pinned-python.yml`, ST-37), so a bump that skips this step still fails before merge. *(The 2026-10-06 review listed numpy 2.4.6 → 2.5.3; numpy 2.5 needs Python 3.12, and the bump failed the Render build and CI — BLG-TECH-24.)*
4. Re-run `backend/.venv/bin/python3 -m pip_audit` (per `sprint_planning_notes.md`'s existing Pre-Sprint Vulnerability Scan convention) after upgrading, to confirm no new CVEs were introduced by the upgrade itself.
5. Run the full backend test suite (`backend/.venv/bin/python3 -m pytest`) to confirm no regressions.
6. Record the review outcome in this document's Review Log below (date, versions changed, any deferred major-version items filed as backlog items).

## Held Pins

Pins held below the latest release because the latest needs a newer Python than `backend/.python-version`. Each quarterly review re-checks them: release a hold only when the pinned Python moves (in `backend/.python-version`, `render.yaml` and CI together).

| Package | Held at | Latest blocked | Needs | Held since | Release when |
|---------|---------|----------------|-------|------------|--------------|
| numpy | 2.4.x (2.4.6) | 2.5.x | Python ≥ 3.12 | 2026-10-15 (ST-28, v9.12; recorded ST-37, v9.19) | The backend moves to Python 3.12+. Record in the Q1 2027 review (due 2027-01-01). |

## Review Log

| Date | Reviewed by | Outcome |
|------|--------------|---------|
| 2026-08-04 | Sprint Execution Engine (ST-19, EPIC-04, v8.2) | Cadence established (this document). First scheduled review: **2026-10-01** (start of Q4 2026 — the next full quarter boundary after this document's creation; Q3 2026 is already 2/3 elapsed and does not warrant a review this close to Q4). |

## First Review Scheduled

**2026-10-01** (start of Q4 2026), per the Cadence section above. Owner: Head of Engineering. To be actioned at the first sprint of that quarter, or filed as a standalone `BLG-OPS-*` backlog item if no sprint EPIC naturally covers it.
