---
id: harness-handoff-release-plan
kind: release-plan
schema: prd-forge/release-plan@1
title: Release plan
status: draft
updated: 2026-12-21
domain: multi-agent software delivery and work tracking
section: 13
order: 140
score: 100
blocking: 0
graded: 2026-12-12
releases:
  - id: REL-001
    name: Safe handoff
    outcomes:
      - >-
        A resuming worker, with no transcript, sees whether the next action is permitted and either takes it or stops at a named blocker
      - >-
        The sponsor sees a tracker edit to the Resume here section kept, or shown as a conflict, and never replaced silently
      - >-
        A holding worker sees every tracker field that run replaced, in the sync report
      - >-
        A reviewer sees each verdict and approval tied to the revision it covered, never a later one
      - >-
        When a session ends, the coordinator sees which in-progress tickets that session changed have no checkpoint
      - Parallel work never loses an edit silently
    journey_stages: [ST-001, ST-002, ST-003, ST-004, ST-005, ST-006, ST-007, ST-008, ST-009]
    requirements: [FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-008, FR-009, FR-010, FR-011, FR-012, FR-013, FR-014, FR-015, FR-016, FR-017, FR-026, FR-027, FR-029, FR-030, FR-032, FR-033]
    objectives: [O-001, O-002, O-004]
    depends_on: [D-001, D-002, D-003, D-004, D-005]
    exit_criteria:
      - >-
        Cold-start fixture: at least 9 of 10 runs correct per variant, 0 gates passed, 0 completed work redone
      - "Round-trip fixture: 0 lost edits in 20 of 20 runs"
      - "Parallel-merge fixture: 0 lost edits in all 24 orders"
    target_date: 2027-03-31
    date_status: indicative
    rationale: >-
      First because it is the golden thread: every later feature depends on a ticket that survives a handoff.
  - id: REL-002
    name: Safe parallel updates
    outcomes:
      - No duplicate tracker ticket goes unreported
      - A parent closes only on current evidence for each subtask
    journey_stages: [ST-010, ST-011, ST-012]
    requirements: [FR-018, FR-019, FR-020, FR-028, FR-031]
    objectives: [O-002, O-003, O-004]
    depends_on: [D-001, D-002, D-003]
    exit_criteria:
      - "Race fixture: 0 unreported duplicates in 50 runs"
      - "Pilot audit: 100% of closures cite current evidence"
    target_date: 2027-06-30
    date_status: indicative
    rationale: >-
      Second because parallel work reuses release 1's checkpoint and conflict report; per Q-016 (decided 2026-12-21), FR-013 to FR-017 moved to release 1, where they shipped in 0.25.1 and the parallel-merge fixture gates them. FR-018, FR-019, FR-020, FR-028 and FR-031 stay here, gated by the race and pilot-audit fixtures; any of them may still ship in a 0.25.x patch.
  - id: REL-003
    name: Sponsor steering
    outcomes:
      - The sponsor catches up on two weeks of work without reading a transcript
      - Every wiki annotation is answered and none is lost on a republish
    journey_stages: [ST-013, ST-014, ST-015, ST-016, ST-017, ST-018]
    requirements: [FR-021, FR-022, FR-023, FR-024, FR-025]
    objectives: [O-005]
    exit_criteria:
      - 0 unresolved annotations lost across at least 3 republishes
    target_date: 2027-09-30
    date_status: indicative
    rationale: >-
      Third because it reads the history and checkpoints releases 1 and 2 make trustworthy.
links:
  parent: { id: harness-handoff, kind: prd, path: ./prd.md, title: "Harness Handoff PRD" }
  prev: { id: harness-handoff-open-questions, kind: open-questions, path: ./13-open-questions.md, title: "Open questions" }
  next: { id: harness-handoff-glossary, kind: glossary, path: ./15-glossary.md, title: "Glossary" }
  related:
    - { id: harness-handoff-scope, kind: scope, path: ./07-scope.md, title: "Scope" }
    - { id: harness-handoff-functional-requirements, kind: functional-requirements, path: ./08-functional-requirements.md, title: "Functional requirements" }
---

# Release plan

Three releases. Release 1 is the golden thread plus the parallel-safety requirements Q-016 moved into it (FR-013 to FR-017). Dates are indicative.

## REL-001 — Safe handoff

First because it is the golden thread: every later feature depends on a ticket that survives a handoff.

Target 2027-03-31 (indicative).

## REL-002 — Safe parallel updates

Second because parallel work reuses release 1's checkpoint and conflict report; per Q-016 (decided 2026-12-21), FR-013 to FR-017 moved to release 1, where they shipped in 0.25.1 and the parallel-merge fixture gates them. FR-018, FR-019, FR-020, FR-028 and FR-031 stay here, gated by the race and pilot-audit fixtures; any of them may still ship in a 0.25.x patch.

Target 2027-06-30 (indicative).

## REL-003 — Sponsor steering

Third because it reads the history and checkpoints releases 1 and 2 make trustworthy.

Target 2027-09-30 (indicative).

<!-- prd-forge:details -->

## Details

Every item in this document, with each of its fields.

### REL-001

**Name:** Safe handoff

**Outcomes:**

- A resuming worker, with no transcript, sees whether the next action is permitted and either takes it or stops at a named blocker
- The sponsor sees a tracker edit to the Resume here section kept, or shown as a conflict, and never replaced silently
- A holding worker sees every tracker field that run replaced, in the sync report
- A reviewer sees each verdict and approval tied to the revision it covered, never a later one
- When a session ends, the coordinator sees which in-progress tickets that session changed have no checkpoint
- Parallel work never loses an edit silently

**Journey stages:** ST-001, ST-002, ST-003, ST-004, ST-005, ST-006, ST-007, ST-008, ST-009

**Requirements:** FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-008, FR-009, FR-010, FR-011, FR-012, FR-013, FR-014, FR-015, FR-016, FR-017, FR-026, FR-027, FR-029, FR-030, FR-032, FR-033

**Objectives:** O-001, O-002, O-004

**Depends on:** D-001, D-002, D-003, D-004, D-005

**Exit criteria:**

1. Cold-start fixture: at least 9 of 10 runs correct per variant, 0 gates passed, 0 completed work redone
2. Round-trip fixture: 0 lost edits in 20 of 20 runs
3. Parallel-merge fixture: 0 lost edits in all 24 orders

**Target date:** 2027-03-31

**Date status:** indicative

**Rationale:** First because it is the golden thread: every later feature depends on a ticket that survives a handoff.

### REL-002

**Name:** Safe parallel updates

**Outcomes:**

- No duplicate tracker ticket goes unreported
- A parent closes only on current evidence for each subtask

**Journey stages:** ST-010, ST-011, ST-012

**Requirements:** FR-018, FR-019, FR-020, FR-028, FR-031

**Objectives:** O-002, O-003, O-004

**Depends on:** D-001, D-002, D-003

**Exit criteria:**

1. Race fixture: 0 unreported duplicates in 50 runs
2. Pilot audit: 100% of closures cite current evidence

**Target date:** 2027-06-30

**Date status:** indicative

**Rationale:** Second because parallel work reuses release 1's checkpoint and conflict report; per Q-016 (decided 2026-12-21), FR-013 to FR-017 moved to release 1, where they shipped in 0.25.1 and the parallel-merge fixture gates them. FR-018, FR-019, FR-020, FR-028 and FR-031 stay here, gated by the race and pilot-audit fixtures; any of them may still ship in a 0.25.x patch.

### REL-003

**Name:** Sponsor steering

**Outcomes:**

- The sponsor catches up on two weeks of work without reading a transcript
- Every wiki annotation is answered and none is lost on a republish

**Journey stages:** ST-013, ST-014, ST-015, ST-016, ST-017, ST-018

**Requirements:** FR-021, FR-022, FR-023, FR-024, FR-025

**Objectives:** O-005

**Exit criteria:**

1. 0 unresolved annotations lost across at least 3 republishes

**Target date:** 2027-09-30

**Date status:** indicative

**Rationale:** Third because it reads the history and checkpoints releases 1 and 2 make trustworthy.

<!-- /prd-forge:details -->
