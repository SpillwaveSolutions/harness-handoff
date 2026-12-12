---
id: HH-S-024
title: "Accept or decline each part of a proposed change, giving a reason for each decline"
level: story
kind: feature
milestone: REL-003
parent: HH-E-003
status: todo
priority: P2
requirements:
  - FR-024
journey_stage: ST-016
objective: O-005
scope: OUT-005
persona: PER-003
depends_on:
  - HH-S-023
wireframes: []
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/27"
---

# HH-S-024 Accept or decline each part of a proposed change, giving a reason for each decline

As a sponsor, I want to accept or decline each part of a proposed change, giving a reason for each decline, so that each annotation gets an answer.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-024 (OUT-005, ST-016, O-005).

**Design:** `docs/harness-handoff/design/sponsor-steering.md`

**Wireframes:** none

## Acceptance

- Given a proposed change answering 2 annotations, when the sponsor declines one with a reason, then that annotation shows 'declined' and the reason.
- Given a decline with no reason, when the sponsor records it, then it is refused with 'give a reason'.

## Definition of done

- Decision rights: TR-017.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-024
- Journey stage: ST-016
- Scope: OUT-005
- Objective: O-005
- Persona: PER-003 (sponsor)
- Parent: HH-E-003
- Depends on: HH-S-023

## Tasks

- HH-T-024-1
- HH-T-024-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
