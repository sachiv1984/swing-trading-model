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
