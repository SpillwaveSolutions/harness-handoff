---
id: HH-S-025
title: "Read a republished snapshot that shows every annotation still unresolved"
level: story
kind: feature
milestone: REL-003
parent: HH-E-003
status: todo
priority: P2
requirements:
  - FR-025
journey_stage: ST-017
objective: O-005
scope: OUT-005
persona: PER-003
depends_on:
  - HH-S-024
wireframes:
  - WF-007
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/28"
---

# HH-S-025 Read a republished snapshot that shows every annotation still unresolved

As a sponsor, I want to read a republished snapshot that shows every annotation still unresolved, so that no feedback is lost by publishing again.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-025 (OUT-005, ST-017, O-005).

**Design:** `docs/harness-handoff/design/sponsor-steering.md`

**Wireframes:** WF-007

## Acceptance

- Given 1 unresolved annotation, when the snapshot is republished, then the annotation is visible on the new snapshot.
- Given an annotation whose paragraph was rewritten, when the snapshot is republished, then it appears in a 'notes whose text moved' list.

## Definition of done

- Non-functional: NFR-008.
- Decision rights: TR-018.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-025
- Journey stage: ST-017
- Scope: OUT-005
- Objective: O-005
- Persona: PER-003 (sponsor)
- Parent: HH-E-003
- Depends on: HH-S-024

## Tasks

- HH-T-025-1
- HH-T-025-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
