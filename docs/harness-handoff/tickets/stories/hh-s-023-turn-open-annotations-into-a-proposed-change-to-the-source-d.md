---
id: HH-S-023
title: "Turn open annotations into a proposed change to the source document"
level: story
kind: feature
milestone: REL-003
parent: HH-E-003
status: todo
priority: P2
requirements:
  - FR-023
journey_stage: ST-015
objective: O-005
scope: OUT-005
persona: PER-004
depends_on:
  - HH-S-022
wireframes: []
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/26"
---

# HH-S-023 Turn open annotations into a proposed change to the source document

As a coordinator, I want to turn open annotations into a proposed change to the source document, so that feedback becomes a reviewable change.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-023 (OUT-005, ST-015, O-005).

**Design:** `docs/harness-handoff/design/sponsor-steering.md`

**Wireframes:** none

## Acceptance

- Given 2 open annotations, when the coordinator proposes changes, then each part names its annotation.
- Given an annotation that needs a decision rather than an edit, when the coordinator proposes changes, then it becomes an open question naming the annotation.

## Definition of done

- Decision rights: TR-016.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-023
- Journey stage: ST-015
- Scope: OUT-005
- Objective: O-005
- Persona: PER-004 (coordinator)
- Parent: HH-E-003
- Depends on: HH-S-022

## Tasks

- HH-T-023-1
- HH-T-023-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
