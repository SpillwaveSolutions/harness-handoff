---
id: HH-S-026
title: "Resolve a conflict on the Resume here section by choosing which text stands"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-026
journey_stage: ST-002
objective: O-002
scope: IN-002
persona: PER-002
depends_on:
  - HH-S-004
wireframes:
  - WF-003
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/29"
---

# HH-S-026 Resolve a conflict on the Resume here section by choosing which text stands

Landed. The holding worker resolves a Resume here conflict by a named choice that keeps the other text as a note. A resolution with no reason is refused with "give a reason".

As a holding worker, I want to resolve a conflict on the Resume here section by choosing which text stands, so that every Resume here conflict ends in a named choice, and neither text is lost.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-026 (IN-002, ST-002, O-002).

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

**Wireframes:** WF-003

## Acceptance

- Given a conflict between the sponsor's text and the holding worker's, when the holding worker resolves it, then the sponsor's text stands, the worker's text is kept as a note, and the sync report records who chose and why.
- Given a resolution with no reason, when the holding worker records it, then it is refused with 'give a reason'.

## Definition of done

- Non-functional: NFR-009.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-026
- Journey stage: ST-002
- Scope: IN-002
- Objective: O-002
- Persona: PER-002 (holding worker)
- Parent: HH-E-001
- Depends on: HH-S-004

## Tasks

- HH-T-026-1
- HH-T-026-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
