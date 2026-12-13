---
id: HH-S-005
title: "Have a correction made to the Resume here section in the tracker kept, so the next worker reads it"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-005
journey_stage: ST-003
objective: O-002
scope: IN-003
persona: PER-006
depends_on:
  - HH-S-003
wireframes:
  - WF-001
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/8"
---

# HH-S-005 Have a correction made to the Resume here section in the tracker kept, so the next worker reads it

Landed. A tracker-only next-action correction is kept and the resuming worker reads it. A missing Resume here section opens a conflict and is not restored.

As a tracker reader, I want to have a correction made to the Resume here section in the tracker kept, so the next worker reads it, so that a person's correction survives the next sync and reaches the resuming worker.

The sponsor chose read-back on 2026-12-12: the worker reads the tracker text before it writes.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-005 (IN-003, ST-003, O-002).

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

**Wireframes:** WF-001

## Acceptance

The sponsor chose read-back on 2026-12-12: the worker reads the tracker text before it writes.

- Given the next action was corrected in the tracker and no worker has changed it since the last sync, when the next sync runs, then the tracker still shows the correction and the resuming worker reads the correction.
- Given the whole section is missing from the tracker, when the next sync runs, then a conflict is shown instead of the section being restored silently.

## Definition of done

- Non-functional: NFR-008, NFR-009.
- Decision rights: TR-001.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-005
- Journey stage: ST-003
- Scope: IN-003
- Objective: O-002
- Persona: PER-006 (tracker reader)
- Parent: HH-E-001
- Depends on: HH-S-003

## Tasks

- HH-T-005-1
- HH-T-005-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
