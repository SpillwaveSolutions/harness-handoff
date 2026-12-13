---
id: HH-S-007
title: "Open a ticket in a fresh session and read its checkpoint with no transcript"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-007
journey_stage: ST-004
objective: O-001
scope: IN-004
persona: PER-001
depends_on:
  - HH-S-001
  - HH-S-005
wireframes:
  - WF-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/10"
---

# HH-S-007 Open a ticket in a fresh session and read its checkpoint with no transcript

Landed. A fresh session reads the checkpoint from the ticket alone. A checkpoint written 20 days ago is unchanged after compaction and a round trip. A tracker correction is what that read shows. A ticket with no checkpoint says "no checkpoint: ask the coordinator" and invents no next action.

As a resuming worker, I want to open a ticket in a fresh session and read its checkpoint with no transcript, so that the resuming worker starts from the ticket alone.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-007 (IN-004, ST-004, O-001).

**Design:** `docs/harness-handoff/design/cold-start.md`

**Wireframes:** WF-002

## Acceptance

- Given a checkpoint written 20 days ago, when the resuming worker opens the ticket, then the checkpoint is shown unchanged.
- Given the Resume here section was corrected in the tracker and synced back, when the resuming worker opens the ticket, then it sees the corrected text.
- Given a ticket with no checkpoint, when the resuming worker opens it, then it sees 'no checkpoint: ask the coordinator' and no next action is invented.

## Definition of done

- Non-functional: NFR-001, NFR-003, NFR-004, NFR-008.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-007
- Journey stage: ST-004
- Scope: IN-004
- Objective: O-001
- Persona: PER-001 (resuming worker)
- Parent: HH-E-001
- Depends on: HH-S-001, HH-S-005

## Tasks

- HH-T-007-1
- HH-T-007-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
