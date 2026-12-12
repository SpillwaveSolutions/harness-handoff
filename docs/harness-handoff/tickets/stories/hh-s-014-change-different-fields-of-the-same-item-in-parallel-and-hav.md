---
id: HH-S-014
title: "Change different fields of the same item in parallel and have every change kept"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: todo
priority: P2
requirements:
  - FR-014
journey_stage: ST-008
objective: O-002
scope: OUT-001
persona: PER-002
depends_on:
  - HH-S-013
wireframes: []
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/17"
---

# HH-S-014 Change different fields of the same item in parallel and have every change kept

As a holding worker, I want to change different fields of the same item in parallel and have every change kept, so that the coordinator sees every worker's change to the item after combining, with who made each.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-014 (OUT-001, ST-008, O-002).

**Design:** `docs/harness-handoff/design/parallel-safety.md`

**Wireframes:** none

## Acceptance

- Given worker 1 has changed the parent's priority and worker 2 its title, when the coordinator combines their changes in either order, then the coordinator is told both changes are present and who made each.
- Given one worker's changes cannot be read, when the coordinator combines the work, then the coordinator is told which worker's changes are missing and nothing is combined.

## Definition of done

- Non-functional: NFR-002.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-014
- Journey stage: ST-008
- Scope: OUT-001
- Objective: O-002
- Persona: PER-002 (holding worker)
- Parent: HH-E-002
- Depends on: HH-S-013

## Tasks

- HH-T-014-1
- HH-T-014-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
