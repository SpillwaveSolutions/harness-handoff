---
id: HH-S-028
title: "Have a parent's close refused while any subtask is open or rests on stale evidence"
level: story
kind: feature
milestone: REL-002
parent: HH-E-002
status: done
priority: P2
requirements:
  - FR-028
journey_stage: ST-012
objective: O-004
scope: OUT-001
persona: PER-003
depends_on:
  - HH-S-020
wireframes:
  - WF-005
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/31"
---

# HH-S-028 Have a parent's close refused while any subtask is open or rests on stale evidence

As a sponsor, I want to have a parent's close refused while any subtask is open or rests on stale evidence, so that a parent closes only when its parts are done on current evidence.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-028 (OUT-001, ST-012, O-004).

**Design:** `docs/harness-handoff/design/parallel-safety.md`

**Wireframes:** WF-005

## Acceptance

- Given a parent with one subtask in progress, when closing is requested, then the close is refused and that subtask is named.
- Given all subtasks done but one verdict covers an older revision, when closing is requested, then the close is refused and that subtask is named as stale.
- Given all subtasks done with verdicts for their current revisions, when the sponsor approves, then the parent closes and the approval names the sponsor and the date.

## Definition of done

- Non-functional: NFR-008.
- Constraints: C-001.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-028
- Journey stage: ST-012
- Scope: OUT-001
- Objective: O-004
- Persona: PER-003 (sponsor)
- Parent: HH-E-002
- Depends on: HH-S-020

## Tasks

- HH-T-028-1
- HH-T-028-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
