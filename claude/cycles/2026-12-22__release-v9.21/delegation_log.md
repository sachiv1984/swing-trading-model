Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-29

# Delegation Log — 2026-12-22__release-v9.21

## DEL-20261223-01

- **ST Item:** ST-12 — Restore earnings dates, sectors and gap-risk warnings on production while Yahoo refuses its session token
- **EPIC:** EPIC-02
- **Classification:** delegated_backend (owner account set-up)
- **Assigned to:** Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2421
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-02-r2
- **Delegated at:** 2026-12-23T09:09:47Z
- **What is needed:** Create a free Alpha Vantage API key and set it as the environment variable `ALPHA_VANTAGE_API_KEY` on the Render staging service, then on production. The key must not be pasted into chat, a commit or an issue. The engine builds and tests the provider change (service layer) without it.
- **Spec reference:** `docs/operations/data_provider_risk_assessment.md` (YFM-02)
- **Unblock criteria:** the owner confirms the variable is set on staging; a staging earnings lookup then returns a date. Production is needed for the post-merge ACs (BLG-OPS-238).
- **Commit format required:** `[EPIC-02][ST-12] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-02-r2`
- **Status:** Unblocked. Cleared 2026-12-23T10:15:58Z. Owner confirmed in session 2026-12-23: the key was created that day, its 6-month calendar CSV downloaded, and it is saved on staging and production. The lookup that proves it needs the merged code, so it is checked after the merge under BLG-OPS-238

## DEL-20261223-02

- **ST Item:** ST-14 — Review api_call_log retention: 24 MB, 57% of the production database
- **EPIC:** EPIC-02
- **Classification:** delegated_decision
- **Assigned to:** Infrastructure & Operations Owner; FinOps & Resource Architect (the user)
- **GitHub Issue:** #2425
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-02-r2
- **Delegated at:** 2026-12-23T09:09:47Z
- **What is needed:** A ruling on the `api_call_log` window: shorter, a daily aggregate, or no change, on the production figures.
- **Spec reference:** `docs/ops/ai_audit_log_retention_policy.md`
- **Unblock criteria:** a dated ruling.
- **Commit format required:** `[EPIC-02][ST-14] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-02-r2`
- **Status:** Unblocked. Ruled in session 2026-12-23: keep 90 days, no change

## DEL-20261223-03

- **ST Item:** ST-20 — Choose an automated path for the monthly CI usage report's pull request
- **EPIC:** EPIC-02
- **Classification:** delegated_decision
- **Assigned to:** Infrastructure & Operations Owner; Cybersecurity & Trust Lead (the user)
- **GitHub Issue:** #2429
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-02-r2
- **Delegated at:** 2026-12-23T09:09:47Z
- **What is needed:** A ruling on how the monthly report reaches `main`: Actions-created PRs, a GitHub App token, or a manual PR with a reminder.
- **Spec reference:** `docs/ops/scheduled_workflows_inventory.md`
- **Unblock criteria:** a dated ruling.
- **Commit format required:** `[EPIC-02][ST-20] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-02-r2`
- **Status:** Unblocked. Ruled in session 2026-12-22: manual PR with a reminder when a report branch has no PR

## DEL-20261223-04

- **ST Item:** ST-24 — Update the Anthropic key's Scope and key type in the credential inventory and security register
- **EPIC:** EPIC-02
- **Classification:** delegated_backend (owner account read)
- **Assigned to:** Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2432
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-02-r2
- **Delegated at:** 2026-12-23T09:09:47Z
- **What is needed:** In the Anthropic console (Settings, API keys), read the workspace and the owner type (personal or service account) of the key created 2026-11-11. The key value is not needed.
- **Spec reference:** `docs/security/api_key_security_register.md`
- **Unblock criteria:** the workspace and owner type are given in session.
- **Commit format required:** `[EPIC-02][ST-24] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-02-r2`
- **Status:** Unblocked. Cleared 2026-12-23T10:04:22Z. Owner's console read, given in session 2026-12-23: the linked account is the owner; the Workspaces page lists none and offers to create one, so the key is in the default workspace

## DEL-20261223-05

- **ST Item:** ST-07 — Plain-language guidance when Trade Entry has no valid stop, and no internal references in stop-rule errors
- **EPIC:** EPIC-01
- **Classification:** delegated_decision
- **Assigned to:** Strategy Rules & System Intent Owner (agent-mediated, execution_prompt.md §5.3)
- **GitHub Issue:** #2418
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-01
- **Delegated at:** 2026-12-23T14:37:24Z
- **What is needed:** Confirmation that the plain-language copy left the reject behaviour unchanged.
- **Spec reference:** `docs/specs/frontend/components/position_form.md`; `docs/specs/api_contracts/portfolio_endpoints.md`
- **Unblock criteria:** a dated confirmation.
- **Commit format required:** `[EPIC-01][ST-07] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-01`
- **Status:** Unblocked 2026-12-23. Approved, agent-mediated: the typed and fetched guards have the same conditions at `6c079c9aa^`, `6c079c9aa` and HEAD; that commit changed only the message; no floor exists; `tests/test_add_position_stop_handling.py` 19 passed. Since v9.20 Create Position stays enabled, and `handleSubmit` refuses the entry with a message

## DEL-20261223-06

- **ST Item:** ST-31 — Rule which open §13.2 output-check items the BLG-AI-43 rebuild subsumes
- **EPIC:** EPIC-04
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2441
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-04
- **Delegated at:** 2026-12-23T17:41:02Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** A ruling on each open BLG-AI check item: subsumed by BLG-AI-43, or independent.
- **Spec reference:** `strategy_rules.md` §13.2 (AI-text sentence)
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Commit format required:** `[EPIC-04][ST-31] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-04`
- **Status:** Unblocked. Ruled in session 2026-12-23: BLG-AI-32, 33, 34 and 40 are subsumed, so ST-36, ST-37, ST-38 and ST-42 return to the backlog. Their sentences go into the ST-39 shared set with the result each item asks for, as named exceptions BLG-AI-43 must clear. All other items are independent

## DEL-20261223-07

- **ST Item:** ST-41 — Rule-cited trailing-stop and sizing wording is withheld by the briefing and chat check
- **EPIC:** EPIC-04
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2450
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-04
- **Delegated at:** 2026-12-23T17:41:02Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Whether wording that cites the strategy's own rule for a stop or sizing change passes, and on what evidence.
- **Spec reference:** `strategy_rules.md` §13.2 (AI-text sentence); §13.5 BLG-FEAT-50/51 row
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Commit format required:** `[EPIC-04][ST-41] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-04`
- **Status:** Unblocked. Ruled in session 2026-12-23: it stays withheld. The model is given only the stored stop, never a computed next stop, so the figure cannot be verified

## DEL-20261223-08

- **ST Item:** ST-35 — Debrief focus sentence on a gap through the stop implies the unmoved stop caused the loss
- **EPIC:** EPIC-04
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2445
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-04
- **Delegated at:** 2026-12-23T17:41:02Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Whether blaming an unmoved stop for a loss is a §13.2 failure, and a check form or prompt wording.
- **Spec reference:** `strategy_rules.md` §13.2 (AI-text sentence); §13.5 ST-06 row
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Commit format required:** `[EPIC-04][ST-35] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-04`
- **Status:** Unblocked. Ruled in session 2026-12-23: it is a failure. A debrief sentence saying the stop allowed, let, permitted or caused the loss fails, is regenerated once, then omitted; the prompt gets the computed gap below the stop and is told to state it. Debrief only

## DEL-20261223-09

- **ST Item:** ST-40 — Withheld briefing and chat copy hints at the advice it hides and invites rephrasing
- **EPIC:** EPIC-04
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2452
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-04
- **Delegated at:** 2026-12-23T17:41:02Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** A re-ruling of the withheld strings (ruled verbatim in `ESC-EXEC-20261120-01`).
- **Spec reference:** `docs/design/2026-12-22__release-v9.21/ai-system-text/decision_record.md` §5
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Commit format required:** `[EPIC-04][ST-40] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-04`
- **Status:** Unblocked. Ruled in session 2026-12-23: the five draft strings in the design record §5 are approved as drafted

## DEL-20261223-10

- **ST Item:** ST-39 — One shared set of advice and non-advice sentences for every §13.2 output check
- **EPIC:** EPIC-04
- **Classification:** autonomous (one ruling needed mid-story)
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2448
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-04
- **Delegated at:** 2026-12-23T17:41:02Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** The debrief and the monthly narrative, both named in §13.2, run no stop/sizing/setup check: fix, or list as exceptions.
- **Spec reference:** `strategy_rules.md` §13.2 (AI-text sentence); §13.5 ST-06 row; `decisions--2026-10-08__release-v9.11--ST-25-monthly-pnl-narrative-section13-review.md`
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Commit format required:** `[EPIC-04][ST-39] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-04`
- **Status:** Unblocked. Ruled in session 2026-12-23: both features run the briefing's check (negations pass) inside their existing regenerate-once step

## DEL-20261223-11

- **ST Item:** ST-39 — One shared set of advice and non-advice sentences for every §13.2 output check
- **EPIC:** EPIC-04
- **Classification:** autonomous (one ruling needed mid-story)
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2448
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-04
- **Delegated at:** 2026-12-23T17:50:31Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Whether the journal summary shares the briefing's exemption for negated and declined changes (BLG-AI-48). Asked together with BLG-AI-49 and BLG-BE-252, as "may I file these".
- **Spec reference:** `strategy_rules.md` §13.2 (AI-text sentence)
- **Unblock criteria:** a dated ruling, recorded before the commit.
- **Commit format required:** `[EPIC-04][ST-39] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-04`
- **Status:** Unblocked. The user answered "Fix all three" in session 2026-12-23. Read as: the journal summary shares the exemption, and BLG-AI-48, BLG-AI-49 and BLG-BE-252 are fixed in this EPIC (unplanned additions at the user's direction)

## DEL-20261224-01

- **ST Item:** ST-46 — Decide whether checklist_skipped should count plans rather than saves
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** Product Owner; Strategy Rules & System Intent Owner (the user)
- **GitHub Issue:** #2457
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-05
- **Delegated at:** 2026-12-24T10:00:01Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** One event per save, per plan, or only when the unticked count changes.
- **Spec reference:** `red_flag_journal.md` (contract v1.2.0)
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Commit format required:** `[EPIC-05][ST-46] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-05`
- **Status:** Unblocked. Ruled in session 2026-12-24: once per plan. The entry keeps the unticked count from the first such save

## DEL-20261224-02

- **ST Item:** ST-47 — Monthly P&L narrative treats missing restatement fields as "not restated"
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** Backend Engineering Patterns Owner; Strategy Rules & System Intent Owner (the user)
- **GitHub Issue:** #2458
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-05
- **Delegated at:** 2026-12-24T10:00:01Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Refuse during a snapshot outage, or write the summary with the restatement status marked unavailable.
- **Spec reference:** `reports_endpoints.md` §POST /reports/monthly-pnl/narrative
- **Unblock criteria:** a dated ruling, recorded before the code change.
- **Commit format required:** `[EPIC-05][ST-47] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-05`
- **Status:** Unblocked. Ruled in session 2026-12-24: refuse: 503 before any model call; the prompt does not change

## DEL-20261224-03

- **ST Item:** ST-53 — Upgrade lucide-react from 0.563 to 1.x with a design check
- **EPIC:** EPIC-05
- **Classification:** delegated_qa
- **Assigned to:** Head of UX & Design (the user)
- **GitHub Issue:** #2463
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-05
- **Delegated at:** 2026-12-24T11:00:40Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Whether to accept the new shape of 17 of the 120 icons used: BookOpen, Calendar, CalendarDays, CalendarRange, CheckCircle2, CreditCard, DollarSign, FileQuestion, HelpCircle, Inbox, Mountain, Rocket, Send, ThumbsDown, ThumbsUp, Trophy, Zap. The slice addendum returns any change of icon shape to this role before merge.
- **Spec reference:** `stage4_backlog_slice_addendum.md` §ST-52 and ST-53
- **Unblock criteria:** a dated ruling, recorded before the upgrade is committed.
- **Commit format required:** `[EPIC-05][ST-53] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-05`
- **Status:** Unblocked. Ruled in session 2026-12-24 from an old/new picture of each: accept all 17. The staging design check is still to be done

## DEL-20261224-04

- **ST Item:** ST-44 — Link override events to their position, and bound the AI debrief's flags to the trade's window
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** Data Model & Domain Schema Owner (the user)
- **GitHub Issue:** #2455
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-05
- **Delegated at:** 2026-12-24T11:00:40Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Whether to back-fill the 6 production override events that match, by timing, a plan now linked to a position.
- **Spec reference:** `data_model.md` DS-51
- **Unblock criteria:** a dated ruling, then the back-fill run by the user (the engine's production access is read-only).
- **Commit format required:** `[EPIC-05][ST-44] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-05`
- **Status:** Unblocked. Ruled in session 2026-12-24: prepare one SQL statement, limited to the 6 rows, with an undo, for the user to run. Run by the user in production 2026-12-29; 6 rows confirmed by a read-only count

## DEL-20261229-01

- **ST Item:** ST-71 — Remove the retired generate-thesis endpoint from live documents
- **EPIC:** EPIC-07
- **Classification:** delegated_decision
- **Assigned to:** Metrics Definitions & Analytics Canonical Owner (the user)
- **GitHub Issue:** #2480
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-07
- **Delegated at:** 2026-12-29T11:13:53Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Redefine the thesis adoption rate on `POST /trade-plans/generate-plan`, or retire it.
- **Spec reference:** `metrics_definitions.md` §Thesis Adoption Rate
- **Unblock criteria:** a dated ruling, recorded before the documents change.
- **Commit format required:** `[EPIC-07][ST-71] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-07`
- **Status:** Unblocked. Ruled in session 2026-12-29: retire the metric. The live endpoint records no plan id, so the rate has no denominator, and nothing ever displayed it

## DEL-20261229-02

- **ST Item:** ST-74 — Open-position unrealised pnl uses a different basis from realised pnl
- **EPIC:** EPIC-07
- **Classification:** delegated_decision
- **Assigned to:** Data Model & Domain Schema Owner (the user)
- **GitHub Issue:** #2485
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-07
- **Delegated at:** 2026-12-29T11:13:53Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Whether open-position `pnl` moves to the realised basis.
- **Spec reference:** `data_model_positions_dictionary.md` §5.2; `metrics_definitions.md` §Realized / Unrealized P&L Split
- **Unblock criteria:** a dated ruling, recorded before the documents change.
- **Commit format required:** `[EPIC-07][ST-74] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-07`
- **Status:** Unblocked. Ruled in session 2026-12-29: keep both bases; documentation only, no code change

## DEL-20261229-03

- **ST Item:** ST-75 — positions.pnl_pct is the native price change, not pnl / total_cost as the dictionary says
- **EPIC:** EPIC-07
- **Classification:** delegated_decision
- **Assigned to:** Data Model & Domain Schema Owner (the user)
- **GitHub Issue:** #2484
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-07
- **Delegated at:** 2026-12-29T11:13:53Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** Whether the code or the dictionary is canonical.
- **Spec reference:** `data_model_positions_dictionary.md` §5.3
- **Unblock criteria:** a dated ruling, recorded before the documents change.
- **Commit format required:** `[EPIC-07][ST-75] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-07`
- **Status:** Unblocked. Ruled in session 2026-12-29, with ST-74: the code is canonical; the dictionary changes to the native price change

## DEL-20261229-04

- **ST Item:** ST-81 — Run the first §13.5 semi-annual re-attestation and decide the weekend-gap deviation by 2027-02-06
- **EPIC:** EPIC-08
- **Classification:** delegated_decision
- **Assigned to:** Strategy Rules & System Intent Owner (the user)
- **GitHub Issue:** #2491
- **Branch:** exec/2026-12-22__release-v9.21/EPIC-08
- **Delegated at:** 2026-12-29T15:10:24Z (asked and answered in the same session; the clock read was taken after the answer)
- **What is needed:** The decision on `BLG-BE-136`'s weekend-gap deviation; how to re-attest SI-01 and the AI chat, which now store data; how to re-attest AI trade-plan generation, which has no review of its own.
- **Spec reference:** `strategy_rules.md` §13.3, §13.5
- **Unblock criteria:** a dated ruling on each, recorded in `section13_reattestation_log.md`.
- **Commit format required:** `[EPIC-08][ST-81] <description>` pushed to `exec/2026-12-22__release-v9.21/EPIC-08`
- **Status:** Unblocked. Ruled in session 2026-12-29: (1) resolved, the trigger is retired; (2) SI-01 and chat re-attested within their clearance, with the reading noted; (3) trade-plan generation re-attested on its contract note, with a P3 review item filed (`BLG-AI-54`)
