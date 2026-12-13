---
id: HH-S-004
title: "See a conflict, with both texts and their authors, when the Resume here section changed on both sides"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-004
journey_stage: ST-002
objective: O-002
scope: IN-002
persona: PER-002
depends_on:
  - HH-S-003
wireframes:
  - WF-003
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/7"
---

# HH-S-004 See a conflict, with both texts and their authors, when the Resume here section changed on both sides

Landed. A both-sides change opens a conflict and leaves the tracker text unchanged. A worker-only change writes the worker's text and opens no conflict.

As a holding worker, I want to see a conflict, with both texts and their authors, when the Resume here section changed on both sides, so that no one's text is replaced without a report.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-004 (IN-002, ST-002, O-002).

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

**Wireframes:** WF-003

## Acceptance

- Given the section was changed in the tracker at 09:10 and by the holding worker at 09:40, when the holding worker syncs, then it sees a conflict with both texts, their authors and times, and the tracker text is unchanged.
- Given only the holding worker changed the section, when the holding worker syncs, then no conflict is shown and the tracker shows the worker's text.

## Definition of done

- Non-functional: NFR-008, NFR-009.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-004
- Journey stage: ST-002
- Scope: IN-002
- Objective: O-002
- Persona: PER-002 (holding worker)
- Parent: HH-E-001
- Depends on: HH-S-003

## Tasks

- HH-T-004-1
- HH-T-004-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
