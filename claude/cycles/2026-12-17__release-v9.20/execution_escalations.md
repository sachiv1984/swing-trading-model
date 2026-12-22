Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-21

# Execution Escalations — 2026-12-17__release-v9.20

## ESC-EXEC-20261221-01

- **Raised at:** 2026-12-21T14:06:14Z (raised and resolved in the same session; the clock read was taken after the answer)
- **Routine:** Sprint Execution
- **Cycle ID:** 2026-12-17__release-v9.20
- **Step:** STEP 3.1.D (EPIC-03; ST-17 is `delegated_decision` at seal: its tolerance is set before the code change)
- **ST/EPIC item:** ST-17 / EPIC-03 (BLG-BE-246)
- **Trigger type:** Lifecycle
- **Blocking statement:** `_build_summary_text()` names the stop as hit for any stop-type exit. The Metrics Definitions & Analytics Owner sets a tolerance `T`: a recorded stop counts as the exit level when the exit reason is a stop exit and `exit_price ≤ stop_at_exit × (1 + T)` (`trade-figures` §3.1). Options put: 2% (recommended, the design record's suggestion), 1%, 5%.
- **Owning authority:** Metrics Definitions & Analytics Owner
- **Unblock criteria:** a dated value of `T`, recorded in `metrics_definitions.md` before the code change.
- **SLA due-by:** 2026-12-22T14:06:14Z (24h — Lifecycle)
- **Blocks execution:** No
- **Disposition:** Resolved
- **Resolution summary (2026-12-21T14:06:14Z):** the user, who holds the role, ruled in session: **T = 2%**, inclusive at the boundary, applied to both stop sentences (`stage4_backlog_slice_addendum.md` §ST-17). Recorded in `metrics_definitions.md` in the ST-17 commit. ST-17 reclassified to `autonomous`.

## ESC-EXEC-20261221-02

- **Raised at:** 2026-12-21T14:06:14Z (raised and resolved in the same session; the clock read was taken after the answer)
- **Routine:** Sprint Execution
- **Cycle ID:** 2026-12-17__release-v9.20
- **Step:** STEP 3.1.D (EPIC-03; ST-18 and ST-19 are `delegated_decision` at seal: the ruling comes before the code)
- **ST/EPIC item:** ST-18, ST-19 / EPIC-03 (BLG-AI-30, BLG-AI-31)
- **Trigger type:** Lifecycle
- **Blocking statement:** Three questions about the journal-summary trading-change check (ruling `ESC-EXEC-20261105-01` (A″)), in `backend/services/ai_service.py`: (1) how to narrow form (6), the sentence-initial change verb, so that it stops failing descriptive sentences that start with a noun spelled like the verb, and how it treats "cut", whose past tense is spelled like the imperative; (2) whether to limit the A″ (ii) reported-speech exemption to the trader or the notes as speaker, and to the reported clause only; (3) whether abbreviations and single line breaks end a sentence.
- **Owning authority:** AI Compliance & Governance Officer
- **Unblock criteria:** a dated ruling on all three, recorded before the code change, that answers §13.2's AI-text sentence and the §13.5 AI journal summary row.
- **SLA due-by:** 2026-12-22T14:06:14Z (24h — Lifecycle)
- **Blocks execution:** No
- **Disposition:** Resolved
- **Resolution summary (2026-12-21T14:06:14Z):** the user, who holds the role, ruled in session, choosing the recommended option on each question (ruling **(A‴)**, which amends A″):
  1. **Form (6) narrowed.** The sentence-initial verb counts only when followed directly by the subject, or by a determiner or possessive (the, your, a, an, these, those, this, that, my, its, their, some, any, our) or the particle "up"/"back", and then the subject. "cut" counts only after "perhaps"/"maybe", as "lower" already does. So "Review notes mention stop placement several times.", "Change was made to stops in April.", "Increase from 1% risk lifted position size.", "Cut position size after the March drawdown, per the notes." and "Cut size on setups twice in April." pass; "Tighten your stops." and "Perhaps cut position size." still fail.
  2. **Reported speech limited by speaker and clause.** The exemption applies only when the speaker is the trader, you, I, or the notes or journal (e.g. "your notes"), and it ends at a ", so", ", but", ", therefore", ", yet" or ", and" after the reported clause. "Overall, the review concluded that position sizing should be reduced." and "The trader noted that losses were small, so consider tightening stops." then fail.
  3. **Neither abbreviations nor single line breaks end a sentence.** "e.g.", "i.e.", "etc.", "vs." and "approx." do not end a sentence, and nor does a single line break. A blank line, or a line break followed by a bullet or numbered item, still does.

  §13 answer: the change narrows and tightens the journal summary's output-language check, which is the check §13.2's AI-text sentence and the §13.5 AI journal summary row rely on (`decisions--2026-11-03__release-v9.15--ST-28-journal-summary-section13-reread.md`). No §13 clause changes. ST-18 and ST-19 reclassified to `autonomous`.
- **Clarification (A‴ (1) and (3), 2026-12-21T15:10:25Z):** the pre-commit high code review of the ST-18/ST-19 change found that the ruling as worded let imperative advice through that `main` withholds ("Tighten the trailing stop on NVDA.", "Reduce NVDA position size.", "Raise the NVDA stop to 105.", "Tighten all stops.", "Raise each stop.", "Tighten 2 stops."), and that the reported-speech exemption and a skipped form (6) try ran on across "…fine\nTighten your stops." and "…setups etc. Tighten your stops.". The AI Compliance & Governance Officer (the user, in session) ruled, choosing the recommended option on each:
  1. **Form (6) widened, false-positive fixes kept.** After the verb (and an optional up/back): a determiner, possessive or quantifier (adds all, each, every, both and a number) then up to 2 words, then the subject; or, with no determiner, up to 2 all-caps tickers, then the subject. The six sentences above fail; "Review notes mention stop placement several times.", "Change was made to stops in April.", "Increase from 1% risk lifted position size." and the past-tense "Cut …" sentences still pass.
  2. **A capital letter starts a new sentence.** A line break, or a listed abbreviation, followed by a capital letter starts a new sentence for form (6) and ends the reported-speech exemption. Lowercase continuations keep the ruled result ("The trader noted that\nstops could be tightened." and "…e.g. cut size on two setups…" pass).
- **Second clarification (A‴ (1) and (2), 2026-12-21T15:18:22Z):** the re-review of the clarified change found that a list of what may sit between the verb and the subject keeps leaking advice `main` withholds ("Tighten trailing stops.", "Reduce overall position size.", "Revisit initial stop placement.", "Tighten NVDA and AMD stops.", "Tighten up on stops.", "Reduce risk by cutting position size."). The AI Compliance & Governance Officer (the user, in session) ruled, choosing the recommended option on each, superseding clarification 1 above:
  1. **Form (6) returns to A″'s shape with exclusions.** A sentence-initial change verb, then the subject within 40 characters in the same sentence, except when the word right after the verb is was, were, is, are, has, had, from, of, in, to, notes or note. "cut" still counts only after perhaps/maybe, and "lower" as before. This restores every catch `main` has; "Review notes mention stop placement several times.", "Change was made to stops in April." and "Increase from 1% risk lifted position size." still pass.
  2. **A list-item "Cut …" fails.** At the start of a bullet or numbered item, "cut" counts as an imperative ("- Cut position size on NVDA.", "1. Cut position size."); a journal-summary bullet describing a past cut is withheld (fails safe).
  3. **"I" is dropped as an exempt speaker.** In model output "I" is the model, so "I thought that stops should be tightened." fails. Only the trader, you, or the notes or journal (after the, your, my or the trader's, or opening the clause) are exempt, so "The review notes concluded that …" fails.
- **Implementation note (second clarification, 2026-12-21, before the code change was committed):** the fourth pre-commit review showed the exclusion list as worded in (1) above (is, are, from, notes) dropped catches `main` makes ("Change from fixed to trailing stops.", "Review is needed on stop placement.", "Adjust notes on stop placement."), contradicting the clarification's own stated outcome "restores every catch `main` has". The list was narrowed so both stated outcomes hold: is/are removed; "notes"/"note" only before a reporting verb; "from" only when a past-tense verb comes directly before the subject. A differential sweep of `main`'s check against the new one (12 joins × 6 prefixes × 19 sentences, journal summary and chat) shows every remaining difference is a ruled one: the three BLG-AI-30 sentences and past-tense "Cut …" now pass; advice after ", so/but/and" or from a non-trader speaker now fails; and a lowercase modal continuation of the trader's reported clause passes (clarification 1 (2)).


## ESC-EXEC-20261222-01

- **Raised at:** 2026-12-22T10:00:42Z (raised and resolved in the same session; the clock read was taken after the answer)
- **Routine:** Sprint Execution
- **Cycle ID:** 2026-12-17__release-v9.20
- **Step:** STEP 3.1.D (EPIC-04; ST-21 is `delegated_decision` at seal: the FinOps & Resource Architect decides the plan and the wake-up rule)
- **ST/EPIC item:** ST-21 / EPIC-04 (BLG-OPS-227)
- **Trigger type:** Lifecycle
- **Blocking statement:** production runs on Render's free plan (user-confirmed 2026-12-14), which sleeps after 15 idle minutes, while about 15 documents say Starter. Whether to stay on the free plan, and if so whether scheduled jobs that call the API must wake it first, is the FinOps & Resource Architect's decision. Evidence put to the owner: the ST-20 volume-check run took 48.6 s to wake the instance; over each workflow's last 30 runs, 13 of 15 scheduled API workflows succeeded at least 29 times (their first call allows 120 s), while `post-deploy-stop-health.yml` (its script reads `GET /positions` with a 60 s timeout and no wake-up; the question put to the owner wrongly said 30 s, corrected in session) failed with "could not read positions: The read operation timed out" (run 50853025307).
- **Owning authority:** FinOps & Resource Architect (with the Infrastructure & Operations Owner)
- **Unblock criteria:** a dated plan decision and wake-up rule, recorded in `docs/ops/` with the deciding owner.
- **SLA due-by:** 2026-12-23T10:00:42Z (24h — Lifecycle)
- **Blocks execution:** No
- **Disposition:** Resolved
- **Resolution summary (2026-12-22T10:00:42Z):** the user, who holds the role, ruled in session: **stay on the free plan**. Every scheduled job that calls the production API first wakes it (`GET /health`, up to 3 attempts of 60 s, as `market-data-volume-check.yml` does) or allows at least 120 s for its first call; no keep-alive pinging. Apply the rule now to `post-deploy-stop-health.yml`, the one job breaking it. Recorded in `docs/ops/` in the ST-21 commit; ST-21 reclassified to `autonomous`.
- **Post-ruling finding (2026-12-22T10:25:13Z):** reading the logs of the scheduled checks with first calls under 120 s showed two more jobs breaking the rule while their runs show green: `nightly-stop-update-staleness-check.yml` (30 s read; timed out in 28 of its last 30 runs) and `api-key-cross-environment-check.yml` (15 s probes; 29 of 30). The ruled rule covers every scheduled job, so ST-21 applies it to both (shared `scripts/api_warm_up.py`), as well as to `post-deploy-stop-health.yml`. No new decision was needed; recorded in `docs/ops/render_free_plan_decision_2026-12-22.md`.

## ESC-EXEC-20261222-02

- **Raised at:** 2026-12-22T10:36:53Z (raised and resolved in the same session; the clock read was taken after the answer)
- **Routine:** Sprint Execution
- **Cycle ID:** 2026-12-17__release-v9.20
- **Step:** STEP 3.1.A (EPIC-04; ST-22 first-time-right pass A, check 7: spec premise)
- **ST/EPIC item:** ST-22 / EPIC-04 (BLG-OPS-53)
- **Trigger type:** Lifecycle
- **Blocking statement:** ST-22's scope says to cite the existing `claude_audit_log` policy, `docs/governance/ai_audit_log_retention_policy.md` ("12 months rolling"). That document (Class 1, v1.0, 2026-06-09) still says 12 months and that the purge is not wired, while the code has purged at 730 days daily since v9.3 (ST-13, BLG-OPS-94; `docs/ops/ai_audit_log_retention_policy.md`). Which retention stands is the AI Compliance & Governance Officer's decision.
- **Owning authority:** AI Compliance & Governance Officer
- **Unblock criteria:** a ruling on which retention is in force.
- **SLA due-by:** 2026-12-23T10:36:53Z (24h — Lifecycle)
- **Blocks execution:** No
- **Disposition:** Resolved
- **Resolution summary (2026-12-22T10:36:53Z):** the user, who holds the role, ruled in session: **730 days stands**. ST-22 cites `docs/ops/ai_audit_log_retention_policy.md` and adds a superseded note to the governance policy. No data or code change.
