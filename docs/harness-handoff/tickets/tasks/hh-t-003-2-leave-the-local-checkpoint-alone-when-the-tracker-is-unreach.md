---
id: HH-T-003-2
title: "Leave the local checkpoint alone when the tracker is unreachable"
level: task
kind: feature
milestone: REL-001
parent: HH-S-003
status: done
priority: P1
requirements:
  - FR-003
journey_stage: ST-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/44"
---

# HH-T-003-2 Leave the local checkpoint alone when the tracker is unreachable

Landed. If the push cannot reach the tracker, the report says the ticket was not updated and the local checkpoint is unchanged. The stored checkpoint stays byte-for-byte the same.

Parent story: HH-S-003. Proves FR-003.

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

## Done when

- The remaining acceptance bullets of HH-S-003 hold.
- The story's definition of done for FR-003 still holds.

## Trace

- Requirement: FR-003
- Parent: HH-S-003
- Epic: HH-E-001
