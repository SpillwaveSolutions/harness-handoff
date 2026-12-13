---
id: HH-S-011
title: "Record a new checkpoint after a permitted action, keeping the earlier one in the ticket's history"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-011
journey_stage: ST-006
objective: O-001
scope: IN-006
persona: PER-001
depends_on:
  - HH-S-009
wireframes: []
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/14"
---

# HH-S-011 Record a new checkpoint after a permitted action, keeping the earlier one in the ticket's history

Landed. A permitted next action appends a checkpoint and keeps the earlier one in history. A worker who does not hold the claim is refused with "claim held by" and told they may record a blocker instead.

As a resuming worker, I want to record a new checkpoint after a permitted action, keeping the earlier one in the ticket's history, so that the next worker starts from the latest state, and the trail stays.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-011 (IN-006, ST-006, O-001).

**Design:** `docs/harness-handoff/design/checkpoint.md`

**Wireframes:** none

## Acceptance

- Given a permitted action completed, when the resuming worker records a new checkpoint, then the ticket shows it and the earlier checkpoint is in the ticket's history.
- Given the resuming worker does not hold the claim, when it tries to record a next action, then it is refused with 'claim held by' and the holder, and it is told it may record a blocker instead.

## Definition of done

- Non-functional: NFR-005.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-011
- Journey stage: ST-006
- Scope: IN-006
- Objective: O-001
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001
- Depends on: HH-S-009

## Tasks

- HH-T-011-1
- HH-T-011-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
