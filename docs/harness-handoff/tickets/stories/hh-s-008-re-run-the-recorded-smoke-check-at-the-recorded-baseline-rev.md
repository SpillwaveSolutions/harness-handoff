---
id: HH-S-008
title: "Re-run the recorded smoke check at the recorded baseline revision and see whether the baseline is green or red"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: todo
priority: P1
requirements:
  - FR-008
journey_stage: ST-004
objective: O-001
scope: IN-004
persona: PER-001
depends_on:
  - HH-S-007
wireframes:
  - WF-002
  - WF-009
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/11"
---

# HH-S-008 Re-run the recorded smoke check at the recorded baseline revision and see whether the baseline is green or red

As a resuming worker, I want to re-run the recorded smoke check at the recorded baseline revision and see whether the baseline is green or red, so that the resuming worker never builds on a broken baseline.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-008 (IN-004, ST-004, O-001).

**Design:** `docs/harness-handoff/design/cold-start.md`

**Wireframes:** WF-002, WF-009

## Acceptance

- Given a recorded smoke check that passes, when the resuming worker re-runs it, then it sees 'baseline green' and the revision.
- Given a recorded smoke check that fails, when the resuming worker re-runs it, then it sees 'baseline red: stop new work' and the failing check.

## Definition of done

- Non-functional: NFR-003, NFR-008.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-008
- Journey stage: ST-004
- Scope: IN-004
- Objective: O-001
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001
- Depends on: HH-S-007

## Tasks

- HH-T-008-1
- HH-T-008-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
