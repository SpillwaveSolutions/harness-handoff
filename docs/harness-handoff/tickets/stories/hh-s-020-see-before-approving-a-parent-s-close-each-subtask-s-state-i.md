---
id: HH-S-020
title: "See, before approving a parent's close, each subtask's state, its verdict, and whether its evidence is current"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: todo
priority: P2
requirements:
  - FR-020
journey_stage: ST-012
objective: O-004
scope: OUT-001
persona: PER-003
depends_on:
  - HH-S-019
wireframes:
  - WF-005
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/23"
---

# HH-S-020 See, before approving a parent's close, each subtask's state, its verdict, and whether its evidence is current

As a sponsor, I want to see, before approving a parent's close, each subtask's state, its verdict, and whether its evidence is current, so that the sponsor approves a close knowing the state of every part.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-020 (OUT-001, ST-012, O-004).

**Design:** `docs/harness-handoff/design/parallel-safety.md`

**Wireframes:** WF-005

## Acceptance

- Given a parent with four subtasks, when the sponsor reviews the close, then each subtask shows its state, its verdict with the revision it covers, and current or stale evidence.
- Given a subtask with no verdict, when the sponsor reviews the close, then it shows 'no verdict'.

## Definition of done

- Non-functional: NFR-008.
- Constraints: C-001.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-020
- Journey stage: ST-012
- Scope: OUT-001
- Objective: O-004
- Persona: PER-003 (sponsor)
- Parent: HH-E-002
- Depends on: HH-S-019

## Tasks

- HH-T-020-1
- HH-T-020-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
