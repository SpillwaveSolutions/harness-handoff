---
id: HH-T-007-2
title: "Refuse to invent a next action when no checkpoint exists"
level: task
kind: feature
milestone: REL-001
parent: HH-S-007
status: done
priority: P1
requirements:
  - FR-007
journey_stage: ST-004
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/52"
---

# HH-T-007-2 Refuse to invent a next action when no checkpoint exists

Landed. Main already does this. A ticket with no checkpoint shows "no checkpoint: ask the coordinator" and invents no next action.

A ticket with no checkpoint shows 'no checkpoint: ask the coordinator' and offers no next action.

Parent story: HH-S-007. Proves FR-007.

**Design:** `docs/harness-handoff/design/cold-start.md`

## Done when

- The remaining acceptance bullets of HH-S-007 hold.
- The story's definition of done for FR-007 still holds.

## Trace

- Requirement: FR-007
- Parent: HH-S-007
- Epic: HH-E-001
