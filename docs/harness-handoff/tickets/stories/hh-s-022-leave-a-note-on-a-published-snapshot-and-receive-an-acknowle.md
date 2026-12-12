---
id: HH-S-022
title: "Leave a note on a published snapshot and receive an acknowledgement with an identifier"
level: story
kind: feature
milestone: REL-003
parent: HH-E-003
status: todo
priority: P2
requirements:
  - FR-022
journey_stage: ST-014
objective: O-005
scope: OUT-005
persona: PER-006
depends_on: []
wireframes: []
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/25"
---

# HH-S-022 Leave a note on a published snapshot and receive an acknowledgement with an identifier

As a tracker reader, I want to leave a note on a published snapshot and receive an acknowledgement with an identifier, so that feedback given on the page is recorded where it was given.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-022 (OUT-005, ST-014, O-005).

**Design:** `docs/harness-handoff/design/sponsor-steering.md`

**Wireframes:** none

## Acceptance

- Given a published snapshot, when the reader adds a note, then the note is acknowledged with an identifier.
- Given a note on a snapshot that has since been replaced, when the reader adds it, then the reader is told which newer snapshot exists.

## Definition of done

- Decision rights: TR-015.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-022
- Journey stage: ST-014
- Scope: OUT-005
- Objective: O-005
- Persona: PER-006 (tracker reader)
- Parent: HH-E-003

## Tasks

- HH-T-022-1
- HH-T-022-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
