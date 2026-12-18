---
id: harness-handoff
kind: prd
schema: prd-forge/prd-root@1
title: Harness Handoff PRD
status: draft
updated: 2026-12-12
domain: multi-agent software delivery and work tracking
score: 92
blocking: 0
graded: 2026-12-12
product: Harness Handoff
slug: harness-handoff
version: "0.4.1"
owner: Richard Hightower, sponsor (proposed; Q-001)
stakeholders:
  - Sponsor and backlog owner (Richard Hightower)
  - Coordinator agent (codex/chief-of-staff)
  - Worker agents on the planning board
  - Wiki Ticket SDD maintainers
  - "People reading the team's tracker"
created: 2026-12-12
golden_thread: J-001
primary_persona: PER-001
summary:
  problem: >-
    A coding-agent worker that resumes a ticket in a fresh session cannot tell where the work stopped, which revision was checked, or what it may do next; and parallel workers and tracker edits can lose each other's changes without a report.
  users: >-
    Resuming and holding workers, the coordinator, independent reviewers, the sponsor, and people reading the team's tracker (section 4).
  why_now: >-
    On 2026-12-10 the Book Harness handoff on Board #270 named 'PR #5' without a link and then stalled on a claim mismatch; issue 430 of 2026-12-11 asks for a handoff a fresh agent can resume from.
  bet: >-
    A resuming worker can take exactly the next permitted action, or stop at a named blocker, from one ticket with no transcript.
  objective: O-001
  measure: >-
    Share of cold-start fixture runs with the correct first action; today unmeasured (Q-008, no runnable fixture on 2026-12-12), target at least 9 of 10 runs per variant by 2027-03-31.
links:
  parent: null
  children:
    - { id: harness-handoff-problem-opportunity, kind: problem-opportunity, path: ./01-problem-opportunity.md, title: "Problem and opportunity", section: 1, order: 10, status: draft }
    - { id: harness-handoff-customer-market, kind: customer-market, path: ./02-customer-market.md, title: "Target customer and market", section: 2, order: 20, status: draft }
    - { id: harness-handoff-objectives-metrics, kind: objectives-metrics, path: ./03-objectives-metrics.md, title: "Business objectives and success metrics", section: 3, order: 30, status: draft }
    - { id: harness-handoff-personas, kind: personas, path: ./04-personas.md, title: "Users and personas", section: 4, order: 40, status: draft }
    - { id: harness-handoff-journeys, kind: journeys, path: ./05-user-journeys.md, title: "User journeys", section: 5, order: 50, status: draft }
    - { id: harness-handoff-scenarios, kind: scenarios, path: ./06-scenarios.md, title: "Scenarios", section: 5, order: 60, status: draft }
    - { id: harness-handoff-scope, kind: scope, path: ./07-scope.md, title: "Scope", section: 6, order: 70, status: draft }
    - { id: harness-handoff-functional-requirements, kind: functional-requirements, path: ./08-functional-requirements.md, title: "Functional requirements", section: 7, order: 80, status: draft }
    - { id: harness-handoff-wireframes, kind: wireframes, path: ./08-wireframes.md, title: "Wireframes", section: 7, order: 85, status: draft }
    - { id: harness-handoff-nonfunctional-requirements, kind: nonfunctional-requirements, path: ./09-nonfunctional-requirements.md, title: "Non-functional requirements", section: 8, order: 90, status: draft }
    - { id: harness-handoff-constraints, kind: constraints, path: ./10-constraints.md, title: "Constraints", section: 9, order: 100, status: draft }
    - { id: harness-handoff-decision-rights, kind: decision-rights, path: ./11-decision-rights.md, title: "Decision rights and trust rules", section: 10, order: 110, status: draft }
    - { id: harness-handoff-assumptions-risks-dependencies, kind: assumptions-risks-dependencies, path: ./12-assumptions-risks-dependencies.md, title: "Assumptions, risks and dependencies", section: 11, order: 120, status: draft }
    - { id: harness-handoff-open-questions, kind: open-questions, path: ./13-open-questions.md, title: "Open questions", section: 12, order: 130, status: draft }
    - { id: harness-handoff-release-plan, kind: release-plan, path: ./14-release-plan.md, title: "Release plan", section: 13, order: 140, status: draft }
    - { id: harness-handoff-glossary, kind: glossary, path: ./15-glossary.md, title: "Glossary", section: 14, order: 150, status: draft }
    - { id: harness-handoff-change-log, kind: change-log, path: ./16-change-log.md, title: "Change log and approvals", section: 15, order: 160, status: draft }
---

# Harness Handoff PRD

**Executive summary.** A coding-agent worker that resumes a ticket in a fresh session cannot tell where the work stopped, which revision was checked, or what it may do next; and parallel workers and tracker edits can lose each other's changes without a report. The bet: a resuming worker can take exactly the next permitted action, or stop at a named blocker, from one ticket with no transcript. Release 1 is the golden thread, a ticket that survives a handoff: a checkpoint on the ticket, a Resume here section people can correct in their tracker without the next publish overwriting it, a report of every tracker field a sync replaces, and verdicts and approvals shown only for the revision they cover. Release 2 makes parallel work safe: same-field conflicts shown instead of last-write-wins, late changes kept, duplicate tickets from a racing create reported in the same run, and a parent closed only on current evidence. Release 3 adds sponsor steering: recent activity and wiki feedback that is never lost. Success measure: Share of cold-start fixture runs with the correct first action; today unknown (Q-008), target at least 9 of 10 runs per variant by 2027-03-31.

This is a draft written from planning-board issue 430 and its comments, following prd-forge 0.14.0 by hand. Rick's decisions are open questions in section 12: no approver is named yet (Q-001), and stage satisfaction scores are his to give (Q-012). The three upstream fixes in wiki_ticket_sdd PRs 456, 457 and 458 are treated as landing (section 11, D-001 to D-003).

## Contents

| Section | Document |
| --- | --- |
| 1 | [Problem and opportunity](./01-problem-opportunity.md) |
| 2 | [Target customer and market](./02-customer-market.md) |
| 3 | [Business objectives and success metrics](./03-objectives-metrics.md) |
| 4 | [Users and personas](./04-personas.md) |
| 5 | [User journeys](./05-user-journeys.md) |
| 5 | [Scenarios](./06-scenarios.md) |
| 6 | [Scope](./07-scope.md) |
| 7 | [Functional requirements](./08-functional-requirements.md) |
| 7 | [Wireframes](./08-wireframes.md) |
| 8 | [Non-functional requirements](./09-nonfunctional-requirements.md) |
| 9 | [Constraints](./10-constraints.md) |
| 10 | [Decision rights and trust rules](./11-decision-rights.md) |
| 11 | [Assumptions, risks and dependencies](./12-assumptions-risks-dependencies.md) |
| 12 | [Open questions](./13-open-questions.md) |
| 13 | [Release plan](./14-release-plan.md) |
| 14 | [Glossary](./15-glossary.md) |
| 15 | [Change log and approvals](./16-change-log.md) |

<!-- prd-forge:details -->

## Details

What an approver needs from every section, then each field of this document.

### Scope

**In scope:**

- IN-001: Record a checkpoint on the ticket, one next action or blocker, evidence tied to revisions
- IN-002: Sync the checkpoint as a Resume here section, report every replaced field, show and resolve conflicts
- IN-003: Keep a tracker reader's correction to the Resume here section
- IN-004: Read the checkpoint cold after compactions and round trips, and re-run the baseline smoke check
- IN-005: Mark evidence, verdicts and approvals by revision; show prerequisites, gates and claim mismatches before acting
- IN-006: Act and record a new checkpoint, or stop at a linked blocker

**Out of scope:**

- OUT-001: Parallel safety, journey J-002 (FR-013 to FR-020, FR-028 and FR-031): keeping distinct-field changes, showing and resolving same-field conflicts, keeping a late change to an open item, refusing to apply a late change to a closed item, reporting duplicate tracker tickets, and closing a parent on current evidence
- OUT-005: Recent activity (J-003, FR-021, ST-013 and ST-018) and the wiki annotation loop (J-004, FR-022 to FR-025)
- OUT-002: Reconciling a claim mismatch; the checkpoint reports the mismatch and links the board's claim record, and the board's own process reconciles it
- OUT-003: Running a workflow definition (factory) or adopting a workflow-spec adapter; a checkpoint may carry an optional reference to a workflow stage
- OUT-004: Keeping tracker edits to the Resume here section for trackers other than GitHub Issues

### Sections

| Section | Title | Status | Grade | Blocking |
| --- | --- | --- | --- | --- |
| 1 | Problem and opportunity | draft | 96/100 | — |
| 2 | Target customer and market | draft | 70/100 | — |
| 3 | Business objectives and success metrics | draft | 88/100 | — |
| 4 | Users and personas | draft | 86/100 | — |
| 5 | User journeys | draft | 81/100 | — |
| 5 | Scenarios | draft | 89/100 | — |
| 6 | Scope | draft | 92/100 | — |
| 7 | Functional requirements | draft | 84/100 | — |
| 7 | Wireframes | draft | 97/100 | — |
| 8 | Non-functional requirements | draft | 93/100 | — |
| 9 | Constraints | draft | 95/100 | — |
| 10 | Decision rights and trust rules | draft | 88/100 | — |
| 11 | Assumptions, risks and dependencies | draft | 100/100 | — |
| 12 | Open questions | draft | 96/100 | — |
| 13 | Release plan | draft | 100/100 | — |
| 14 | Glossary | draft | 85/100 | — |
| 15 | Change log and approvals | draft | 67/100 | — |

### Undecided

- Q-001: Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption? Decider: Richard Hightower, sponsor. By: 2027-01-08.
- Q-002: Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself? Decider: Richard Hightower, sponsor. By: 2027-01-15.
- Q-003: Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits? Decider: Richard Hightower, sponsor. By: 2027-01-15.
- Q-004: How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-005: Must a close cite evidence for the revision closed whenever the item has acceptance criteria? Decider: Richard Hightower, sponsor. By: 2027-01-15.
- Q-006: Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later? Decider: Richard Hightower, sponsor. By: 2027-03-31.
- Q-007: Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope? Decider: Richard Hightower, sponsor. By: 2027-01-15.
- Q-008: What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint? Decider: Richard Hightower, sponsor. By: 2027-02-15.
- Q-009: How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported? Decider: Richard Hightower, sponsor. By: 2027-02-15.
- Q-010: What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed? Decider: Richard Hightower, sponsor. By: 2027-02-15.
- Q-011: Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-012: How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-013: How many wiki annotations are lost on a republish today? Decider: Richard Hightower, sponsor. By: 2027-04-30.
- Q-014: How often does a ticket change hands, per week, on the board? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-015: Which teams beyond the planning board would use Harness Handoff, and how many? Decider: Richard Hightower, sponsor. By: 2027-03-31.
- Q-016: Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1? Decider: Richard Hightower, sponsor. By: 2027-01-31.
- Q-017: How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours? Decider: Richard Hightower, sponsor. By: 2027-01-31.

### Blocking defects

None.

**Version:** 0.4.0

**Owner:** Richard Hightower, sponsor (proposed; Q-001)

**Stakeholders:**

- Sponsor and backlog owner (Richard Hightower)
- Coordinator agent (codex/chief-of-staff)
- Worker agents on the planning board
- Wiki Ticket SDD maintainers
- People reading the team's tracker

**Created:** 2026-12-12

**Golden thread:** J-001

**Primary persona:** PER-001

**Summary:**

- **Problem:** A coding-agent worker that resumes a ticket in a fresh session cannot tell where the work stopped, which revision was checked, or what it may do next; and parallel workers and tracker edits can lose each other's changes without a report.
- **Users:** Resuming and holding workers, the coordinator, independent reviewers, the sponsor, and people reading the team's tracker (section 4).
- **Why now:** On 2026-12-10 the Book Harness handoff on Board #270 named 'PR #5' without a link and then stalled on a claim mismatch; issue 430 of 2026-12-11 asks for a handoff a fresh agent can resume from.
- **Bet:** A resuming worker can take exactly the next permitted action, or stop at a named blocker, from one ticket with no transcript.
- **Objective:** O-001
- **Measure:** Share of cold-start fixture runs with the correct first action; today unmeasured (Q-008, no runnable fixture on 2026-12-12), target at least 9 of 10 runs per variant by 2027-03-31.

<!-- /prd-forge:details -->
