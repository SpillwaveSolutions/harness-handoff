---
id: HH-T-014-2
title: "Stop the combine when one worker's changes cannot be read"
level: task
kind: feature
milestone: REL-002
parent: HH-S-014
status: todo
priority: P2
requirements:
  - FR-014
journey_stage: ST-008
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/66"
---

# HH-T-014-2 Stop the combine when one worker's changes cannot be read

Name the missing worker and apply nothing from that combine.

Parent story: HH-S-014. Proves FR-014.

**Design:** `docs/harness-handoff/design/parallel-safety.md`

## Done when

- The remaining acceptance bullets of HH-S-014 hold.
- The story's definition of done for FR-014 still holds.

## Trace

- Requirement: FR-014
- Parent: HH-S-014
- Epic: HH-E-002
