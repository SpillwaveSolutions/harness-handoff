---
id: HH-T-001-2
title: "Show the stored checkpoint on the ticket"
level: task
kind: feature
milestone: REL-001
parent: HH-S-001
status: done
priority: P1
requirements:
  - FR-001
journey_stage: ST-001
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/40"
---

# HH-T-001-2 Show the stored checkpoint on the ticket

`worklog show` puts the latest checkpoint in `checkpoint_words`: the time, the worker, the next action or the blocker, the revision, and the baseline. An empty ticket says "no checkpoint: ask the coordinator". A refused write leaves that sentence unchanged.

The local ticket shows the checkpoint that was just stored, including who wrote it and when. A refused write leaves the previous checkpoint unchanged.

Parent story: HH-S-001. Proves FR-001.

**Design:** `docs/harness-handoff/design/checkpoint.md`

## Done when

- The remaining acceptance bullets of HH-S-001 hold.
- The story's definition of done for FR-001 still holds.

## Trace

- Requirement: FR-001
- Parent: HH-S-001
- Epic: HH-E-001
