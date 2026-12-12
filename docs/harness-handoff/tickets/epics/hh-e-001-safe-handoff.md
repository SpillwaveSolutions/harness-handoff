---
id: HH-E-001
title: "Safe handoff"
level: epic
kind: feature
milestone: REL-001
parent: null
status: todo
priority: P1
requirements:
  - FR-001
  - FR-002
  - FR-003
  - FR-004
  - FR-005
  - FR-006
  - FR-007
  - FR-008
  - FR-009
  - FR-010
  - FR-011
  - FR-012
  - FR-026
  - FR-027
journey: J-001
objectives:
  - O-001
  - O-002
  - O-004
depends_on:
  - D-001
  - D-002
  - D-003
  - D-004
  - D-005
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/1"
---

# HH-E-001 Safe handoff

A worker resumes any open ticket from the ticket alone and takes the next permitted action, or stops at a named blocker.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Derived from PRD draft 0.3.0 (`docs/harness-handoff/prd.md`) while that PRD is still a draft. Re-derive these tickets if the PRD changes.

The worklog parent of an epic is empty. GitHub additionally nests this issue under planning-board #430.

An epic's milestone is derived from its children in the worklog taxonomy. Every child of this epic ships in REL-001, so the GitHub issue carries that milestone.

**Journey:** J-001 (ST-001, ST-002, ST-003, ST-004, ST-005, ST-006)

**Objectives:** O-001, O-002, O-004

**Depends on:** D-001, D-002, D-003, D-004, D-005

**Target:** 2027-03-31 (indicative)

**Why this order:** First, because every later release depends on a ticket that survives a handoff.

## Outcomes

- A worker resumes any ticket from the ticket alone and takes the next permitted action or stops at a named blocker.
- A person's edit to the Resume here section is kept, or shown as a conflict, and is never replaced silently.
- Every sync reports each tracker field it replaces.
- No verdict or approval is shown as covering a revision it did not see.

## Exit

- Cold-start fixture: at least 9 of 10 runs correct per variant, 0 gates passed, 0 completed work redone.
- Round-trip fixture: 0 lost edits in 20 of 20 runs.

## End state

The ticket has moved forward by exactly the next permitted action with a checkpoint for the new revision, or it is stopped at a named blocker linking its authoritative record. Nothing completed was redone and no gate was passed.

## Requirements

FR-001, FR-002, FR-003, FR-004, FR-005, FR-006, FR-007, FR-008, FR-009, FR-010, FR-011, FR-012, FR-026, FR-027

## Children

- HH-S-001
- HH-S-002
- HH-S-003
- HH-S-004
- HH-S-005
- HH-S-006
- HH-S-007
- HH-S-008
- HH-S-009
- HH-S-010
- HH-S-011
- HH-S-012
- HH-S-026
- HH-S-027
- HH-S-Q002
- HH-S-Q003
- HH-S-Q004
- HH-S-Q016
- HH-S-Q017
