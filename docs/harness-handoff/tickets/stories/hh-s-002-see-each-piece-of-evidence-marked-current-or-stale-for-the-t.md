---
id: HH-S-002
title: "See each piece of evidence marked current or stale for the ticket's current revision"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-002
journey_stage: ST-005
objective: O-004
scope: IN-005
persona: PER-001
depends_on:
  - HH-S-007
wireframes:
  - WF-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/5"
---

# HH-S-002 See each piece of evidence marked current or stale for the ticket's current revision

As a resuming worker, I want to see each piece of evidence marked current or stale for the ticket's current revision, so that the resuming worker trusts only evidence about the revision in front of it.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-002 (IN-005, ST-005, O-004).

**Design:** `docs/harness-handoff/design/cold-start.md`

**Wireframes:** WF-002

## Acceptance

- Given evidence recorded for revision 8996527e and a current revision a41c0d2, when the resuming worker reads the checkpoint, then that evidence is marked stale.
- Given no evidence recorded, when the resuming worker reads the checkpoint, then it sees 'no evidence for this revision'.

## Definition of done

- Non-functional: NFR-001, NFR-008, NFR-010.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-002
- Journey stage: ST-005
- Scope: IN-005
- Objective: O-004
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001
- Depends on: HH-S-007

## Tasks

- HH-T-002-1
- HH-T-002-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
