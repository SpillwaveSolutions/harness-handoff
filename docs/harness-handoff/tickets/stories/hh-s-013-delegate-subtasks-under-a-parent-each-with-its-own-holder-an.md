---
id: HH-S-013
title: "Delegate subtasks under a parent, each with its own holder and its own checkpoint"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: todo
priority: P2
requirements:
  - FR-013
journey_stage: ST-007
objective: O-002
scope: OUT-001
persona: PER-004
depends_on:
  - HH-S-001
wireframes: []
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/16"
---

# HH-S-013 Delegate subtasks under a parent, each with its own holder and its own checkpoint

As a coordinator, I want to delegate subtasks under a parent, each with its own holder and its own checkpoint, so that parallel work starts with every subtask traceable to its parent and holder.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-013 (OUT-001, ST-007, O-002).

**Design:** `docs/harness-handoff/design/parallel-safety.md`

**Wireframes:** none

## Acceptance

- Given a parent ticket, when the coordinator delegates four subtasks, then each names the parent, its holder and an empty checkpoint.
- Given a holder name that matches no known worker, when the coordinator delegates, then it is refused and the name is shown.

## Definition of done

- Decision rights: TR-008.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-013
- Journey stage: ST-007
- Scope: OUT-001
- Objective: O-002
- Persona: PER-004 (coordinator)
- Parent: HH-E-002
- Depends on: HH-S-001

## Tasks

- HH-T-013-1
- HH-T-013-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
