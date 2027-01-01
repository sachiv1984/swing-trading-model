**Owner:** Director of HR
**Class:** Operational Record (Class 3)
**Status:** Active
**Last Updated:** 2026-12-31 (created at the user's request)

# AI Agent Register

## What Counts as an Agent Here

The app is built and maintained by **one Claude Code session**. It plays 23 chartered roles by reading prompts. No role is configured as an agent of its own: neither `.claude/agents` nor `~/.claude/agents` exists.

A role runs separately only when the session launches a general-purpose subagent and gives it a charter. That happens at some quality sign-offs and in the EPIC pull request review.

The register therefore has three parts: what actually runs, the 23 roles, and the supporting parts.

**Technology and model, for every entry:** Claude Code. Transcripts show `claude-opus-5-5` until 2026-12-22 and `claude-opus-5-6` after that. None of the 48 subagent launches found set a different model.

**Not covered:** the app's own AI features (trade plans, debrief, chat, briefing, summaries, P&L narrative). They are product features, not workforce. The role that oversees them is covered.

## Agents That Actually Run

| Agent | Purpose | How it runs | Tools and limits |
|-------|---------|-------------|------------------|
| Main session ("Sprint Execution Engine" and the other engines) | Plans, designs, builds, tests, documents and records everything | Interactive session, driven by about 12 engine prompts | Full tools; project hooks; no charter |
| Code review agents | Look for bugs in a diff before or after a pull request | Started by `/code-review`; 97 of 156 subagent transcripts since 2026-12-10 | Inherit the session's tools |
| EPIC review pair (Director of Quality, Product Owner) | Review each EPIC pull request and post one comment | `/epic-pr-review`, two subagents (skill created 2026-12-29) | Told not to edit or merge; not technically prevented from editing |

## The 23 Chartered Roles

**Activity** covers October to December 2026. The first figure is lines recording an agent-mediated sign-off by the role. The second is open backlog items it owns, including shared ownership and name variants. Both are approximate.

| Role | Main responsibility | Secondary responsibility | Activity | How it runs |
|------|--------------------|--------------------------|----------|-------------|
| Product Owner | Scope, priority, acceptance | Release content | 181 / 22 | Main session; subagent for EPIC review; the user decides |
| Head of Engineering | Technical design and engineering standards | Implementation intake | 1 / 62 | Main session |
| Backend Engineering Patterns Owner | Backend structure and patterns | Coding handbook | 0 / 23 | Main session |
| Base44 Frontend Prompt Owner | Prompts for the Base44 page builder | Frontend integration rules | 4 / 11 | Main session |
| Infrastructure & Operations Owner | Operations documents | In practice: CI, deploys, scheduled jobs | 9 / 22 | Main session; the user does dashboard steps |
| Cybersecurity & Trust Lead | Threat model and security review | Credentials policy | 7 / 5 | Main session |
| Director of Quality | Quality standard and sign-off | Merge gate | 348 / 12 | Subagent for some sign-offs; otherwise main session |
| QA Lead | Test execution and evidence | QA process | 8 / 6 | Main session |
| QA & Testing Owner | Test scenarios and strategy | Test documents | 2 / 28 | Main session |
| Head of Specs Team | Specifications and prompt governance | Document lifecycle | 66 / 26 | Main session; the user decides |
| API Contracts & Documentation Owner | API contracts and OpenAPI | API changelog | 4 / 12 | Main session |
| Data Model & Domain Schema Owner | Schema and migrations | Domain definitions | 9 / 17 | Main session; the user runs SQL |
| Metrics Definitions & Analytics Owner | Metric formulas and meaning | Analytics lineage | 6 / 9 | Main session |
| Strategy Rules & System Intent Owner | Trading rules as documented | §13 boundary reviews | 77 / 10 | Main session, sometimes a subagent |
| Frontend Specs & UX Documentation Owner | Page and component specs | Spec upkeep | 14 / 59 | Main session |
| Head of UX & Design | Design direction and design gate | Usability review | 59 / 41 | Main session |
| Financial Reporting & Records Owner | Financial and tax reporting | Record accuracy | 1 / 3 | Main session |
| FinOps & Resource Architect | Cost and capacity | Capacity baselines | 3 / 6 | Main session |
| AI Compliance & Governance Officer | AI feature compliance | AI output review | 38 / 7 | Main session, sometimes a subagent |
| PMO Lead | Cycle control and records | Lessons learnt | 25 / 14 | Main session |
| Facilitator | Runs roadmap discussion | Artefact records | 0 / 0 | Main session |
| Challenger | Challenges proposals | Independent assurance | 1 / 1 | Main session, same context as the proposer |
| Director of HR | Role definitions and charters | Workforce balance | 13 / 5 | Main session |

Charters are in `claude/agents/`. All 23 were read in full.

## Supporting Parts

| Part | Role in the workforce |
|------|----------------------|
| `claude/system/*.md` | Engine prompts, shared standards and the operational guide. With charters, strategy and `CLAUDE.md`, about 2.1 MB |
| `CLAUDE.md` | 23.8 KB, loaded in every session |
| Project skills (9) | Backlog filing, commit check, first-time-right, EPIC review and others |
| Hooks | Pre-commit scripts, commit message check, commit gates, lint feedback, EPIC review reminder |
| Memory | One shared store for the repository, not split by role |
| GitHub Actions | About 65 workflows: tests, gates, scheduled jobs |
| Read-only Supabase connection | Production reads, with the query shown to the user first |
| **The user** | Holds every human role: Product Owner, quality sign-off, merges, dashboards, SQL |
