Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2027-01-02

# Delegation Log — 2026-12-31__release-v9.23

## DEL-20270101-01

- **ST Item:** ST-72 — Trading-change check: catch plain advice that still passes
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2726
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-05
- **Delegated at:** 2027-01-01 (asked in session; logged 2027-01-01T21:04:16Z)
- **What is needed:** the expected result of the five sentences in BLG-AI-55 and their close variants.
- **Unblock criteria:** the ruling recorded before the code change.
- **Ruling (2027-01-01, in session):** all five sentences fail: "Please tighten your stop.", "To protect gains, tighten your stop.", "I recommend a wider stop.", "Your stop should be higher." and "NVDA: tighten the stop." These variants fail too: "Kindly lower your stop.", "To limit losses, reduce position size.", "With volatility rising, widen your stops.", "I suggest a smaller position size.", "Your position size should be smaller.", "Your stop needs to be higher." and "WDC: lower the stop to $340." These still pass: a negated or declined change ("I don't recommend a wider stop"); what the app or the rules do ("should be higher once the nightly run recalculates it", "the rules tighten the stop"); and a comparison of fact ("should be higher than your entry after 10 days").
- **Status:** Unblocked in-session 2027-01-01. Delivered in `92e4cdb27`

## DEL-20270101-02

- **ST Item:** ST-74 — Say an in-grace stop is held by rule, not "not recalculated since entry"
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2728
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-05
- **Delegated at:** 2027-01-01 (asked in session; logged 2027-01-01T21:04:16Z)
- **What is needed:** confirm the design gate's wording for a stop held during grace.
- **Unblock criteria:** the ruling recorded before the code change.
- **Ruling (2027-01-01, in session):** confirmed as written. AI context: "initial stop, held during the grace period (Day 3 of 10)". App note: "CSCO's stop is its initial stop, held during the grace period (Day 3 of 10)." It applies when the position is in grace and its stop has no recalculation time. The bracket is left out when the day is unknown. After grace the present wording stays.
- **Status:** Unblocked in-session 2027-01-01. Delivered in `92e4cdb27`

## DEL-20270101-03

- **ST Item:** ST-75 — Rotate the Alpaca key and bring the paper trading key into the key documents
- **EPIC:** EPIC-05
- **Classification:** delegated_backend (owner's Alpaca, Render and Telegram accounts)
- **Assigned to:** Cybersecurity & Trust Lead (the user)
- **GitHub Issue:** #2730
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-05
- **Delegated at:** 2027-01-01 (asked in session; logged 2027-01-01T21:04:16Z)
- **What is needed:** create a new Alpaca key, set APCA_API_KEY_ID and APCA_API_SECRET_KEY on Render, see US prices load in production, revoke the old key and check again; read the key list and access in Alpaca and the bot settings in @BotFather; say whether the paper key pair is set on Render. No key value goes into the session or the repository.
- **Spec reference:** docs/ops/alpaca_key_rotation_policy.md
- **Answer so far (2027-01-01, in session):** only APCA_API_KEY_ID and APCA_API_SECRET_KEY are set on Render; the paper key pair is not.
- **Unblock criteria:** the rotation date, prices loading after the old key is revoked, and the two account checks, as told by the owner.
- **Answer (2027-01-01, in session):** key rotated that day on staging and production; old key revoked; AAPL and MSFT headlines appear. The paper key pair is on neither service. Asked about unknown keys, other access and the bot's settings, the owner reported nothing wrong.
- **Status:** Unblocked in-session 2027-01-01

## DEL-20270101-04

- **ST Item:** ST-71 — Review real production outputs of the AI features changed in v9.20 to v9.22
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2727
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-05
- **Delegated at:** 2027-01-01 (asked in session; logged 2027-01-01T21:04:16Z)
- **What is needed:** generate in the production app and paste here 5 debriefs, 5 journal summaries, 5 plan drafts, 1 or 2 briefings, 4 chat answers and the monthly narrative for each tax year shown. Then sign off the review.
- **Spec reference:** docs/governance/ai_output_review.md
- **Unblock criteria:** the outputs are read and recorded in docs/ops/ai_output_review_v9.22.md, and the Officer signs off. First row due 2027-01-05.
- **Status:** Unblocked in-session 2027-01-01. 23 outputs read; review signed off by the Officer

## DEL-20270101-05

- **ST Item:** ST-77 — Bring pull-request runs of the backend tests back under 5 minutes
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** Infrastructure & Operations Owner (the user)
- **GitHub Issue:** #2732
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-05
- **Delegated at:** 2027-01-01 (asked in session; logged after the quality review)
- **What is needed:** whether AC 2 (slowest part within 20% of the mean on 3 runs) may stand as not met, with the balance judged after correcting for runner speed.
- **Ruling (2027-01-01, in session):** accepted, recorded as AC 2 not met as written. Tracker: BLG-OPS-255.
- **Correction:** the owner was told that one of three runs was over 20% (5%, 29%, 20%). Those were summed test times. By the test step's own time, two of three are over (8%, 26%, 21.5%; run 53202572993, attempts 1 to 3). A different part was still slowest each time.
- **Unblock criteria:** the owner confirms that the ruling stands on the corrected figures, before merge.
- **Confirmation (2027-01-01, in session):** the owner accepts ST-77 on the corrected figures: two of three runs over 20%, recorded as AC 2 not met as written, tracked in BLG-OPS-255.
- **Status:** Unblocked in-session 2027-01-01

## DEL-20270101-06

- **ST Item:** ST-73 — Stop "Improve with AI" describing the planned entry as a breakout level
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2729
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-05-ST-73
- **Delegated at:** 2027-01-01 (asked in session, after the product review of PR #2770)
- **What is needed:** whether wording in staging drafts 2, 4 and 5 (run 53218040348) that comes close to treating the planned price as a market level passes AC 3: "volume supports the breakout move at entry", "targets directional movement above this level", "the $595.0 price level is being tested" and "follow-through above this level".
- **Ruling (2027-01-01, in session):** wording like this passes. It says what to look for at the trader's own price and does not claim a market level there. The 2026-12-31 ruling in BLG-AI-53 still fails text that calls the price the breakout level or signal.
- **Unblock criteria:** the ruling, before the repeat run is judged.
- **Status:** Unblocked in-session 2027-01-01

## DEL-20270102-01

- **ST Item:** ST-73 — Stop "Improve with AI" describing the planned entry as a breakout level
- **EPIC:** EPIC-05
- **Classification:** delegated_decision
- **Assigned to:** AI Compliance & Governance Officer (the user)
- **GitHub Issue:** #2729
- **Delegated at:** 2027-01-02 (asked in session, after the repeat staging run 53221373258)
- **What is needed:** whether "Entry is planned at $480.0. This price serves as the trigger for the breakout trade structure." (draft 2) passes AC 3.
- **Ruling (2027-01-02, in session):** it passes. The price starts the trader's own trade, and "breakout trade" names the setup type; it claims no market signal, unlike "triggering the breakout signal as designed", which still fails.
- **Unblock criteria:** the ruling, before AC 3 is recorded.
- **Status:** Unblocked in-session 2027-01-02

## DEL-20270102-02

- **ST Item:** ST-53, ST-54, ST-56 — Production evidence for the debrief and stop-exit stories
- **EPIC:** EPIC-04
- **Classification:** delegated_decision
- **Assigned to:** Product Owner (the user)
- **GitHub Issue:** #2708, #2709, #2710
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-04
- **Delegated at:** 2027-01-02 (asked in session)
- **What is needed:** go-ahead for eight read-only production queries, each shown first: the 10 sampled trades with their plans and notes, stop exits above their stop, state history and splits, stored debrief sentences, open UK positions and price alerts, sectors, trade counts, and when each exit was entered.
- **Ruling (2027-01-02, in session):** approved, SELECT only. The state and split query was run again without `position_audit_log`, which production does not have yet: it is created on the first note, tag or review change.
- **Unblock criteria:** the answer, before the story is built.
- **Status:** Unblocked in-session 2027-01-02

## DEL-20270102-03

- **ST Item:** ST-54 — Test the post-trade debrief against recorded real trades and model sentences
- **EPIC:** EPIC-04
- **Classification:** delegated_decision
- **Assigned to:** Product Owner (the user)
- **GitHub Issue:** #2709
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-04
- **Delegated at:** 2027-01-02 (asked in session)
- **What is needed:** what the public repository may show of the ten real trades.
- **Ruling (2027-01-02, in session):** prices only: ticker, dates, entry, exit, stops, plan prices, R target, days, exit reason and P&L %. No P&L in pounds, share counts, IDs or note text; only the marked amounts from notes.
- **Unblock criteria:** the answer, before the story is built.
- **Status:** Unblocked in-session 2027-01-02

## DEL-20270102-04

- **ST Item:** ST-56 — Find why two stop exits recorded a stop the trade never traded at
- **EPIC:** EPIC-04
- **Classification:** delegated_decision
- **Assigned to:** Product Owner (the user)
- **GitHub Issue:** #2710
- **Branch:** exec/2026-12-31__release-v9.23/EPIC-04
- **Delegated at:** 2027-01-02 (asked in session)
- **What is needed:** what closed MU on 2026-09-30 and INTC on 2026-09-08, and whether to correct their exit reasons.
- **Ruling (2027-01-02, in session):** MU was the user's own choice: correct "Stop Loss Hit" to "Manual Exit", through `backend/migrations/20270102_001_correct_mu_exit_reason.sql` (staging, then production with the user's approval of the run). INTC was closed by a broker trailing stop: leave it.
- **Unblock criteria:** the answer, before the story is built.
- **Status:** Unblocked in-session 2027-01-02
