---
id: HH-T-011-1
title: "Append a checkpoint after a permitted action"
level: task
kind: feature
milestone: REL-001
parent: HH-S-011
status: done
priority: P1
requirements:
  - FR-011
journey_stage: ST-006
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/59"
---

# HH-T-011-1 Append a checkpoint after a permitted action

Landed. A new checkpoint is what the ticket shows, and the earlier checkpoint stays in history after compaction.

Write a new checkpoint for the new revision and keep every earlier checkpoint addressable on the item. Compaction must not drop them while the item is open.

Parent story: HH-S-011. Proves FR-011.

**Design:** `docs/harness-handoff/design/checkpoint.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-011 holds.
- The story's definition of done for FR-011 still holds.

## Trace

- Requirement: FR-011
- Parent: HH-S-011
- Epic: HH-E-001
