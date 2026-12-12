---
id: HH-E-003
title: "Sponsor steering"
level: epic
kind: feature
milestone: REL-003
parent: null
status: todo
priority: P1
requirements:
  - FR-021
  - FR-022
  - FR-023
  - FR-024
  - FR-025
journey: J-003
objectives:
  - O-005
depends_on:
  - HH-E-001
  - HH-E-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/3"
---

# HH-E-003 Sponsor steering

The sponsor catches up from a read-only activity view, and wiki notes are answered without being lost on a republish.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Derived from PRD draft 0.3.0 (`docs/harness-handoff/prd.md`) while that PRD is still a draft. Re-derive these tickets if the PRD changes.

The worklog parent of an epic is empty. GitHub additionally nests this issue under planning-board #430.

An epic's milestone is derived from its children in the worklog taxonomy. Every child of this epic ships in REL-003, so the GitHub issue carries that milestone.

**Journey:** J-003 (ST-013, ST-014, ST-015, ST-016, ST-017)

**Objectives:** O-005

**Depends on:** HH-E-001, HH-E-002

**Target:** 2027-09-30 (indicative)

**Why this order:** Third, because the view reads the history and checkpoints that releases 1 and 2 make trustworthy. Q-006 decides whether the annotation loop stays in this release.

## Outcomes

- The sponsor catches up on two weeks of work without reading a transcript.
- Every wiki annotation is answered and none is lost on a republish.

## Exit

- 0 unresolved annotations lost across at least 3 republishes.

## End state

The sponsor has seen recent handoffs, status changes, and blockers, each linked to its ticket, and every open wiki note is still visible after a republish.

## Requirements

FR-021, FR-022, FR-023, FR-024, FR-025

## Children

- HH-S-021
- HH-S-022
- HH-S-023
- HH-S-024
- HH-S-025
- HH-S-Q006
