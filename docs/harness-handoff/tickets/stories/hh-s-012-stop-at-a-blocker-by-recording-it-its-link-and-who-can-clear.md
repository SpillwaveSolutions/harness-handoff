---
id: HH-S-012
title: "Stop at a blocker by recording it, its link, and who can clear it"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: todo
priority: P1
requirements:
  - FR-012
journey_stage: ST-006
objective: O-001
scope: IN-006
persona: PER-001
depends_on:
  - HH-S-009
wireframes:
  - WF-001
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/15"
---

# HH-S-012 Stop at a blocker by recording it, its link, and who can clear it

As a resuming worker, I want to stop at a blocker by recording it, its link, and who can clear it, so that a stop is as clear to the next reader as a step forward.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-012 (IN-006, ST-006, O-001).

**Design:** `docs/harness-handoff/design/cold-start.md`

**Wireframes:** WF-001

## Acceptance

- Given a claim mismatch, when the resuming worker records the blocker, then the ticket shows status blocked, the blocker text, its link and who can clear it.
- Given a blocker with no link, when the resuming worker records it, then it is refused with 'link the authoritative record'.

## Definition of done

- Non-functional: NFR-008.
- Decision rights: TR-006.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-012
- Journey stage: ST-006
- Scope: IN-006
- Objective: O-001
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001
- Depends on: HH-S-009

## Tasks

- HH-T-012-1
- HH-T-012-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
