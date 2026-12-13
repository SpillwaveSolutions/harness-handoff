---
id: HH-S-003
title: "Sync the checkpoint to the tracker ticket as a Resume here section that people can read"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-003
journey_stage: ST-002
objective: O-002
scope: IN-002
persona: PER-002
depends_on:
  - HH-S-001
wireframes:
  - WF-001
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/6"
---

# HH-S-003 Sync the checkpoint to the tracker ticket as a Resume here section that people can read

Landed. A sync writes the Resume here section, and a sync that cannot reach the tracker says the ticket was not updated and leaves the recorded checkpoint unchanged.

As a holding worker, I want to sync the checkpoint to the tracker ticket as a Resume here section that people can read, so that people see where the ticket stands in their usual tracker.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-003 (IN-002, ST-002, O-002).

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

**Wireframes:** WF-001

## Acceptance

- Given a checkpoint, when the holding worker syncs, then the tracker ticket shows the same Resume here section.
- Given the tracker cannot be reached, when the holding worker syncs, then the report says the ticket was not updated and the checkpoint the holding worker recorded is unchanged.

## Definition of done

- Non-functional: NFR-006, NFR-008.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-003
- Journey stage: ST-002
- Scope: IN-002
- Objective: O-002
- Persona: PER-002 (holding worker)
- Parent: HH-E-001
- Depends on: HH-S-001

## Tasks

- HH-T-003-1
- HH-T-003-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
