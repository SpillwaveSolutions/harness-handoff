---
id: HH-S-027
title: "See whether each prerequisite of the ticket is done, including prerequisites closed long ago"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-027
journey_stage: ST-005
objective: O-001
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
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/30"
---

# HH-S-027 See whether each prerequisite of the ticket is done, including prerequisites closed long ago

As a resuming worker, I want to see whether each prerequisite of the ticket is done, including prerequisites closed long ago, so that the resuming worker never starts work whose prerequisites are unfinished.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-027 (IN-005, ST-005, O-001).

**Design:** `docs/harness-handoff/design/cold-start.md`

**Wireframes:** WF-002

## Acceptance

- Given a prerequisite closed 30 days ago, when the resuming worker reads the checkpoint, then it sees the prerequisite as done and the next action as dependency-ready.
- Given one prerequisite still in progress, when the resuming worker reads the checkpoint, then it sees 'waiting on' that prerequisite with its link, and the next action is shown as not permitted.

## Definition of done

- Non-functional: NFR-008.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-027
- Journey stage: ST-005
- Scope: IN-005
- Objective: O-001
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001
- Depends on: HH-S-007

## Tasks

- HH-T-027-1
- HH-T-027-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
