---
id: HH-T-005-2
title: "Treat a missing Resume here section as a conflict"
level: task
kind: feature
milestone: REL-001
parent: HH-S-005
status: done
priority: P1
requirements:
  - FR-005
journey_stage: ST-003
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/48"
---

# HH-T-005-2 Treat a missing Resume here section as a conflict

Landed. When the delimited block is gone and the worker has not changed the checkpoint, the sync opens a conflict and does not write a fresh block over the gap.

Parent story: HH-S-005. Proves FR-005.

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

## Done when

- The remaining acceptance bullets of HH-S-005 hold.
- The story's definition of done for FR-005 still holds.

## Trace

- Requirement: FR-005
- Parent: HH-S-005
- Epic: HH-E-001
