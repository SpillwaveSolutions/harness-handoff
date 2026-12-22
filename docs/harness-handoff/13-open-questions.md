---
id: harness-handoff-open-questions
kind: open-questions
schema: prd-forge/open-questions@1
title: Open questions
status: draft
updated: 2026-12-21
domain: multi-agent software delivery and work tracking
section: 12
order: 130
score: 96
blocking: 0
graded: 2026-12-12
questions:
  - id: Q-001
    question: >-
      Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption?
    decider: Richard Hightower, sponsor
    by: 2027-01-08
    blocks: [O-001, O-002, O-003, O-004, O-005]
    spike: >-
      Options: the sponsor approves and owns every objective, or a named second person approves while the sponsor still decides the other questions. Not chosen.
  - id: Q-002
    question: >-
      Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself?
    decider: Richard Hightower, sponsor
    by: 2027-01-15
    decided: 2026-12-12
    decision: >-
      One-time move: cut a final release of Wiki Ticket SDD, then move all work to this repository. No more upstream changes and no fork that keeps merging. Recorded in plans/harness-handoff-build.plan.md and ADR-0012.
    blocks: [FR-015, FR-017, FR-020]
    spike: List which requirements are also upstream bug fixes; time-boxed to 2 days.
  - id: Q-003
    question: >-
      Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits?
    decider: Richard Hightower, sponsor
    by: 2027-01-15
    decided: 2026-12-12
    decision: >-
      Read-back: the worker reads the tracker text before it writes, and checks it for conflicts.
    blocks: [FR-004, FR-005]
    spike: >-
      Round-trip 20 edits through the test tracker under each option; time-boxed to 3 days.
  - id: Q-004
    question: >-
      How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured?
    decider: Richard Hightower, sponsor
    by: 2027-01-31
    decided: 2026-12-13
    decision: >-
      Both a rolling window and release-bound retention.
    blocks: [NFR-005]
    spike: >-
      Measure log size and lookups under each option on the current log; time-boxed to 2 days.
  - id: Q-005
    question: >-
      Must a close cite evidence for the revision closed whenever the item has acceptance criteria?
    decider: Richard Hightower, sponsor
    by: 2027-01-15
    decided: 2026-12-13
    decision: >-
      A close requires a citation for the revision closed.
    blocks: [FR-020]
    spike: >-
      Options: a close of an item with acceptance criteria must cite the revision, or a close may say only that the work is done. Not chosen.
  - id: Q-006
    question: Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later?
    decider: Richard Hightower, sponsor
    by: 2027-03-31
    decided: 2026-12-13
    decision: >-
      FR-022 through FR-025 are in release 3. FR-021 stays in release 3.
    blocks: [FR-022, FR-023, FR-024, FR-025]
    spike: >-
      Options: the annotation loop ships in release 3, or it waits for a later release. Not chosen.
  - id: Q-007
    question: >-
      Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope?
    decider: Richard Hightower, sponsor
    by: 2027-01-15
    blocks: [FR-009]
    spike: >-
      Options: the product only reports the mismatch and links the board's claim process, or the product reconciles the claim itself. Not chosen.
  - id: Q-008
    question: >-
      What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint?
    decider: Richard Hightower, sponsor
    by: 2027-02-15
    blocks: [O-001]
    spike: >-
      Four variants, SC-001 to SC-004, 10 runs each. Unmeasured on 2026-12-12: no runnable Book Harness fixture in wiki_ticket_sdd, so the share was not scored.
  - id: Q-009
    question: >-
      How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported?
    decider: Richard Hightower, sponsor
    by: 2027-02-15
    blocks: [O-003]
    spike: >-
      Measured 2026-12-12: 50 of 50 runs created 1 extra ticket; 0 of 50 reports named both keys. Method and lines are in section 3. The fake adapter's lag was imposed, not shipped.
  - id: Q-010
    question: >-
      What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed?
    decider: Richard Hightower, sponsor
    by: 2027-02-15
    blocks: [O-004]
    spike: >-
      Measured 2026-12-12: 9 of 50 newest planning-board closes cite a commit-shaped SHA, a pull URL, or the word revision. Rubric is in section 3. wiki_ticket_sdd is outside that window.
  - id: Q-011
    question: >-
      Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits?
    decider: Richard Hightower, sponsor
    by: 2027-01-31
    blocks: [FR-005]
    spike: >-
      Unmeasured on 2026-12-12. wiki_ticket_sdd has GitHub and fake adapters only. No Jira, Azure DevOps or Linear sandbox round trip was run.
  - id: Q-012
    question: >-
      How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale?
    decider: Richard Hightower, sponsor
    by: 2027-01-31
    blocks: [ST-001, ST-004, ST-005]
    spike: >-
      Options: the sponsor scores each stage 1 to 5 from today's board, or scores them after a pilot session. Not chosen. J-004 and ST-018 wait on the same scores.
  - id: Q-013
    question: How many wiki annotations are lost on a republish today?
    decider: Richard Hightower, sponsor
    by: 2027-04-30
    blocks: [O-005]
    spike: >-
      Loss on republish is unmeasured: no republish was run. The last three design-freeze pages had 0 reader annotations on 2026-12-12. That is not a count of notes lost.
  - id: Q-014
    question: How often does a ticket change hands, per week, on the board?
    decider: Richard Hightower, sponsor
    by: 2027-01-31
    blocks: [NFR-001]
    spike: >-
      Measured 2026-12-12: 187 marker comments (`<!-- handoff` or `<!-- review-handoff`) from 2026-11-14 through 2026-12-12 America/Chicago, 46.75 per week. Busiest day 2026-11-25 named 11 distinct actors. Concurrency at one moment was not measured.
  - id: Q-015
    question: Which teams beyond the planning board would use Harness Handoff, and how many?
    decider: Richard Hightower, sponsor
    by: 2027-03-31
    blocks: [O-005]
    spike: >-
      Options: the sponsor names the teams and a count, or the market stays the planning board only. Not chosen. No teams were inferred.
  - id: Q-016
    question: >-
      Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1?
    decider: Richard Hightower, sponsor
    by: 2027-01-31
    decided: 2026-12-21
    decision: >-
      Yes, the shipped ones. FR-013, FR-014, FR-015, FR-016 and FR-017 are release 1; they shipped in 0.25.1 (HH-S-013 to HH-S-017). FR-018, FR-019, FR-020 and FR-028 stay release 2 and do not gate the release 1 exit; any of them may still ship in a 0.25.x patch.
    blocks: [REL-001, FR-014, FR-015, FR-018]  # blocked until 2026-12-21; resolved by the decision
    spike: >-
      Before the decision: options were to leave FR-014, FR-015 and FR-018 in release 2, or move any of them into release 1.
  - id: Q-017
    question: >-
      How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours?
    decider: Richard Hightower, sponsor
    by: 2027-01-31
    decided: 2026-12-13
    decision: >-
      The pre-action view's as-of line stands alone, with no maximum age.
    blocks: [FR-009, NFR-003]
    spike: >-
      Options: a copy from the last sync is fresh at any age if its time is shown, or a copy older than a limit the sponsor sets is not fresh enough and the next action stays not permitted. Not chosen. The product does not pick the limit.
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-assumptions-risks-dependencies, kind: assumptions-risks-dependencies, path: ./12-assumptions-risks-dependencies.md, title: "Assumptions, risks and dependencies" }
  next: { id: harness-handoff-release-plan, kind: release-plan, path: ./14-release-plan.md, title: "Release plan" }
  related:
    - { id: harness-handoff-objectives-metrics, kind: objectives-metrics, path: ./03-objectives-metrics.md, title: "Business objectives and success metrics" }
---

# Open questions

17 questions. Each is Rick's to decide; Q-001 asks him to confirm that, and who approves the set.

| ID | Question | Decider | By |
| --- | --- | --- | --- |
| Q-001 | Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption? | Richard Hightower, sponsor | 2027-01-08 |
| Q-002 | **Decided, see details.** Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself? | Richard Hightower, sponsor | 2027-01-15 |
| Q-003 | **Decided, see details.** Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits? | Richard Hightower, sponsor | 2027-01-15 |
| Q-004 | **Decided, see details.** How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured? | Richard Hightower, sponsor | 2027-01-31 |
| Q-005 | **Decided, see details.** Must a close cite evidence for the revision closed whenever the item has acceptance criteria? | Richard Hightower, sponsor | 2027-01-15 |
| Q-006 | **Decided, see details.** Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later? | Richard Hightower, sponsor | 2027-03-31 |
| Q-007 | Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope? | Richard Hightower, sponsor | 2027-01-15 |
| Q-008 | What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint? | Richard Hightower, sponsor | 2027-02-15 |
| Q-009 | How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported? | Richard Hightower, sponsor | 2027-02-15 |
| Q-010 | What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed? | Richard Hightower, sponsor | 2027-02-15 |
| Q-011 | Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits? | Richard Hightower, sponsor | 2027-01-31 |
| Q-012 | How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale? | Richard Hightower, sponsor | 2027-01-31 |
| Q-013 | How many wiki annotations are lost on a republish today? | Richard Hightower, sponsor | 2027-04-30 |
| Q-014 | How often does a ticket change hands, per week, on the board? | Richard Hightower, sponsor | 2027-01-31 |
| Q-015 | Which teams beyond the planning board would use Harness Handoff, and how many? | Richard Hightower, sponsor | 2027-03-31 |
| Q-016 | **Decided, see details.** Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1? | Richard Hightower, sponsor | 2027-01-31 |
| Q-017 | **Decided, see details.** How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours? | Richard Hightower, sponsor | 2027-01-31 |

## Q-001

Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption?

## Q-002

Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself?

## Q-003

Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits?

## Q-004

How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured?

## Q-005

Must a close cite evidence for the revision closed whenever the item has acceptance criteria?

## Q-006

Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later?

## Q-007

Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope?

## Q-008

What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint?

## Q-009

How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported?

## Q-010

What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed?

## Q-011

Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits?

## Q-012

How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale?

## Q-013

How many wiki annotations are lost on a republish today?

## Q-014

How often does a ticket change hands, per week, on the board?

## Q-015

Which teams beyond the planning board would use Harness Handoff, and how many?

## Q-016

Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1?

## Q-017

How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours?

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### Q-001

**Question:** Who approves this PRD, and is the sponsor the decider for every other open question and the owner of each objective, risk and assumption?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-08

**Blocks:** O-001, O-002, O-003, O-004, O-005

**Spike:** Options: the sponsor approves and owns every objective, or a named second person approves while the sponsor still decides the other questions. Not chosen.

### Q-002

**Decided:** 2026-12-12 by Richard Hightower, sponsor. One-time move: cut a final release of Wiki Ticket SDD, then move all work to this repository. No more upstream changes and no fork that keeps merging. Recorded in plans/harness-handoff-build.plan.md and ADR-0012.

**Question:** Is Harness Handoff a fork of Wiki Ticket SDD, or are these changes made upstream in Wiki Ticket SDD itself?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-15

**Blocks:** FR-015, FR-017, FR-020

**Spike:** List which requirements are also upstream bug fixes; time-boxed to 2 days.

### Q-003

**Decided:** 2026-12-12 by Richard Hightower, sponsor. Read-back: the worker reads the tracker text before it writes, and checks it for conflicts.

**Question:** Who owns the ticket text in the tracker: does the product read the Resume here section back and check it for conflicts (recommended), or stay push-only and refuse tracker edits?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-15

**Blocks:** FR-004, FR-005

**Spike:** Round-trip 20 edits through the test tracker under each option; time-boxed to 3 days.

### Q-004

**Decided:** 2026-12-13 by Richard Hightower, sponsor. Both a rolling window and release-bound retention.

**Question:** How long do closed items' checkpoints stay in the local log: a rolling window of 14 days, until the next release, or both; and what is kept when no tracker is configured?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** NFR-005

**Spike:** Measure log size and lookups under each option on the current log; time-boxed to 2 days.

### Q-005

**Decided:** 2026-12-13 by Richard Hightower, sponsor. A close requires a citation for the revision closed.

**Question:** Must a close cite evidence for the revision closed whenever the item has acceptance criteria?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-15

**Blocks:** FR-020

**Spike:** Options: a close of an item with acceptance criteria must cite the revision, or a close may say only that the work is done. Not chosen.

### Q-006

**Decided:** 2026-12-13 by Richard Hightower, sponsor. FR-022 through FR-025 are in release 3. FR-021 stays in release 3.

**Question:** Is the wiki annotation loop (FR-022 to FR-025) in release 3, or later?

**Decider:** Richard Hightower, sponsor

**By:** 2027-03-31

**Blocks:** FR-022, FR-023, FR-024, FR-025

**Spike:** Options: the annotation loop ships in release 3, or it waits for a later release. Not chosen.

### Q-007

**Question:** Confirm OUT-002: the product reports a claim mismatch and links the board's claim process, and the sponsor reconciles it (TR-006). Or is reconciling in scope?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-15

**Blocks:** FR-009

**Spike:** Options: the product only reports the mismatch and links the board's claim process, or the product reconciles the claim itself. Not chosen.

### Q-008

**Question:** What share of cold-start runs reach the correct next action today, from the current ticket snapshot with no checkpoint?

**Decider:** Richard Hightower, sponsor

**By:** 2027-02-15

**Blocks:** O-001

**Spike:** Four variants, SC-001 to SC-004, 10 runs each. Unmeasured on 2026-12-12: no runnable Book Harness fixture in wiki_ticket_sdd, so the share was not scored.

### Q-009

**Question:** How many duplicate tickets does the two-syncer race produce today in 50 runs, and how many are reported?

**Decider:** Richard Hightower, sponsor

**By:** 2027-02-15

**Blocks:** O-003

**Spike:** Measured 2026-12-12: 50 of 50 runs created 1 extra ticket; 0 of 50 reports named both keys. Method and lines are in section 3. The fake adapter's lag was imposed, not shipped.

### Q-010

**Question:** What share of the last 50 closures across the board and wiki_ticket_sdd cite evidence for the revision closed?

**Decider:** Richard Hightower, sponsor

**By:** 2027-02-15

**Blocks:** O-004

**Spike:** Measured 2026-12-12: 9 of 50 newest planning-board closes cite a commit-shaped SHA, a pull URL, or the word revision. Rubric is in section 3. wiki_ticket_sdd is outside that window.

### Q-011

**Question:** Can Jira, Azure DevOps and Linear each round-trip one section of a ticket's text without losing people's edits?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** FR-005

**Spike:** Unmeasured on 2026-12-12. wiki_ticket_sdd has GitHub and fake adapters only. No Jira, Azure DevOps or Linear sandbox round trip was run.

### Q-012

**Question:** How satisfied is each persona at each stage of J-001, J-002 and J-003 today, on a 1 to 5 scale?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** ST-001, ST-004, ST-005

**Spike:** Options: the sponsor scores each stage 1 to 5 from today's board, or scores them after a pilot session. Not chosen. J-004 and ST-018 wait on the same scores.

### Q-013

**Question:** How many wiki annotations are lost on a republish today?

**Decider:** Richard Hightower, sponsor

**By:** 2027-04-30

**Blocks:** O-005

**Spike:** Loss on republish is unmeasured: no republish was run. The last three design-freeze pages had 0 reader annotations on 2026-12-12. That is not a count of notes lost.

### Q-014

**Question:** How often does a ticket change hands, per week, on the board?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** NFR-001

**Spike:** Measured 2026-12-12: 187 marker comments (`<!-- handoff` or `<!-- review-handoff`) from 2026-11-14 through 2026-12-12 America/Chicago, 46.75 per week. Busiest day 2026-11-25 named 11 distinct actors. Concurrency at one moment was not measured.

### Q-015

**Question:** Which teams beyond the planning board would use Harness Handoff, and how many?

**Decider:** Richard Hightower, sponsor

**By:** 2027-03-31

**Blocks:** O-005

**Spike:** Options: the sponsor names the teams and a count, or the market stays the planning board only. Not chosen. No teams were inferred.

### Q-016

**Decided:** 2026-12-21 by Richard Hightower, sponsor. Yes, the shipped ones. FR-013, FR-014, FR-015, FR-016 and FR-017 are release 1; they shipped in 0.25.1 (HH-S-013 to HH-S-017). FR-018, FR-019, FR-020 and FR-028 stay release 2 and do not gate the release 1 exit; any of them may still ship in a 0.25.x patch.

**Question:** Release 1 is the golden thread only, so same-field conflicts in parallel work, late changes, duplicate reporting and the parent close (FR-013 to FR-020 and FR-028) wait for release 2. Must any of them move into release 1?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** REL-001, FR-014, FR-015, FR-018 (resolved by the 2026-12-21 decision)

**Spike (before the decision):** Options: leave FR-014, FR-015 and FR-018 in release 2, or move any of them into release 1.

### Q-017

**Decided:** 2026-12-13 by Richard Hightower, sponsor. The pre-action view's as-of line stands alone, with no maximum age.

**Question:** How stale may the claim, the pending gates and the current revision be when a worker resumes offline: as of the last sync, or no older than a set number of hours?

**Decider:** Richard Hightower, sponsor

**By:** 2027-01-31

**Blocks:** FR-009, NFR-003

**Spike:** Options: a copy from the last sync is fresh at any age if its time is shown, or a copy older than a limit the sponsor sets is not fresh enough and the next action stays not permitted. Not chosen. The product does not pick the limit.

<!-- /prd-forge:details -->
