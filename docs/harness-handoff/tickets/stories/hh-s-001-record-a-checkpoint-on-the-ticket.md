---
id: HH-S-001
title: "Record a checkpoint on the ticket"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-001
journey_stage: ST-001
objective: O-001
scope: IN-001
persona: PER-002
depends_on: []
wireframes:
  - WF-001
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/4"
---

# HH-S-001 Record a checkpoint on the ticket

Both tasks are done. HH-T-001-1 stores and refuses. HH-T-001-2 shows the stored checkpoint in words on `worklog show`.

As a holding worker, I want to record a checkpoint on the ticket, so that the next worker finds where the work stopped on the ticket itself, with one next action or one blocker.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-001 (IN-001, ST-001, O-001).

**Design:** `docs/harness-handoff/design/checkpoint.md`

**Wireframes:** WF-001

## Acceptance

- Given a ticket in progress, when the holding worker records a checkpoint with all required parts, then the ticket shows it with the time and the worker who wrote it.
- Given a checkpoint naming two next actions, when the holding worker records it, then it is refused with 'name one next action or one blocker'.
- Given an artifact named only by a short number such as 'PR #5', when the holding worker records it, then it is refused with 'give the full link'.
- Given a checkpoint containing a credential or token, when the holding worker records it, then it is refused with 'remove the secret' and nothing is stored.

## Definition of done

- Non-functional: NFR-006, NFR-007, NFR-008.
- Constraints: C-003.
- Decision rights: TR-001.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-001
- Journey stage: ST-001
- Scope: IN-001
- Objective: O-001
- Persona: PER-002 (holding worker)
- Parent: HH-E-001

## Tasks

- HH-T-001-1
- HH-T-001-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
