---
id: HH-E-002
title: "Safe parallel updates"
level: epic
kind: feature
milestone: REL-002
parent: null
status: done
priority: P1
requirements:
  - FR-013
  - FR-014
  - FR-015
  - FR-016
  - FR-017
  - FR-018
  - FR-019
  - FR-020
  - FR-028
journey: J-002
objectives:
  - O-002
  - O-003
  - O-004
depends_on:
  - D-001
  - D-002
  - D-003
  - HH-E-001
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/2"
---

# HH-E-002 Safe parallel updates

Parallel work keeps every distinct-field edit, shows same-field conflicts, reports duplicate tickets in the same run, and closes a parent only on current evidence.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Derived from PRD draft 0.3.0 (`docs/harness-handoff/prd.md`) while that PRD is still a draft. Re-derive these tickets if the PRD changes.

The worklog parent of an epic is empty. GitHub additionally nests this issue under planning-board #430.

An epic's milestone is derived from its children in the worklog taxonomy. Every child of this epic ships in REL-002, so the GitHub issue carries that milestone.

**Journey:** J-002 (ST-007, ST-008, ST-009, ST-010, ST-011, ST-012)

**Objectives:** O-002, O-003, O-004

**Depends on:** D-001, D-002, D-003, HH-E-001

**Target:** 2027-06-30 (indicative)

**Why this order:** Second, because parallel work reuses release 1's checkpoint and conflict report. Q-016 may pull parts of this epic into release 1.

## Outcomes

- Parallel work never loses an edit silently.
- No duplicate tracker ticket goes unreported.
- A parent closes only on current evidence for each subtask.

## Exit

- Parallel-merge fixture: 0 lost edits in all 24 orders.
- Race fixture: 0 unreported duplicates in 50 runs.
- Pilot audit: 100% of closures cite current evidence.

## End state

The parent is closed with every subtask closed on evidence for its revision, every same-field disagreement resolved by a named person, and one tracker ticket per item.

## Requirements

FR-013, FR-014, FR-015, FR-016, FR-017, FR-018, FR-019, FR-020, FR-028

## Children

- HH-S-013
- HH-S-014
- HH-S-015
- HH-S-016
- HH-S-017
- HH-S-018
- HH-S-019
- HH-S-020
- HH-S-028
- HH-S-Q005
