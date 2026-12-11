Owner: PMO Lead
Class: Planning Document (Class 4)
Status: Active
Last Updated: 2026-12-10

# Execution Escalations — 2026-12-10__release-v9.19

## ESC-EXEC-20261210-01

- **Raised at:** 2026-12-10T16:15:30Z
- **Routine:** Sprint Execution
- **Cycle ID:** 2026-12-10__release-v9.19
- **Step:** STEP 3.1.D (EPIC-01; ST-06 is `delegated_decision` at seal: its AC is a dated Head of UX & Design approval)
- **ST/EPIC item:** ST-06 / EPIC-01 (BLG-SPEC-240)
- **Trigger type:** Lifecycle
- **Blocking statement:** ST-06's AC is a dated Head of UX & Design approval of the new `design_system.md` §Error Messages section (drafted by the engine on `exec/2026-12-10__release-v9.19/EPIC-01`: inline message with `aria-invalid`/`aria-describedby`; an error summary for multi-field forms; wording rules with no "invalid"/"please"; toasts only for non-form actions; a 12-form non-conforming list). One rule in the draft changes an existing rule and needs an explicit choice: §Error Messages 2 says a submit button is **not** disabled to signal invalid input (GOV.UK practice: a disabled button gives no reason), which contradicts §Disabled States ("Used when required fields are incomplete"). Options: **(a)** approve the draft, including that rule, and amend §Disabled States to match; **(b)** approve the draft but keep disabled submits allowed, provided the form says next to the button what is missing; **(c)** changes needed.
- **Engine recommendation (non-binding):** (a). The re-review (§9.1 "Error handling") found forms relying on a disabled submit with no field message, which is the failure the standard exists to prevent; (b) would keep that pattern legal.
- **Owning authority:** Head of UX & Design
- **Unblock criteria:** a dated approval (with option a or b, or the requested changes) recorded in `design_system.md` §Error Messages.
- **SLA due-by:** 2026-12-11T16:15:30Z (24h — Lifecycle)
- **Blocks execution:** No
- **Disposition:** Resolved
- **Resolution summary (2026-12-10T16:22:07Z):** Head of UX & Design approval, given by the user in session (holds the role), 2026-12-10: **option (a)**. The §Error Messages standard is approved as written, including the rule that a submit is not disabled to signal invalid input; §Disabled States amended to match (disable only while a request is in flight, or when an action is unavailable and the reason is shown). Recorded in `design_system.md` v1.30 §Error Messages and §Disabled States. ST-06 done.
