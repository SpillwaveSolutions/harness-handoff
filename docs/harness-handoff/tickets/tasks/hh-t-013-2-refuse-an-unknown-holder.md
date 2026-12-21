---
id: HH-T-013-2
title: "Refuse an unknown holder"
level: task
kind: feature
milestone: REL-002
parent: HH-S-013
status: done
priority: P2
requirements:
  - FR-013
journey_stage: ST-007
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/64"
---

# HH-T-013-2 Refuse an unknown holder

If the holder matches no known worker, create nothing and show the name that failed. The product does not assign work by itself (TR-008).

Parent story: HH-S-013. Proves FR-013.

**Design:** `docs/harness-handoff/design/parallel-safety.md`

## Done when

- The remaining acceptance bullets of HH-S-013 hold.
- The story's definition of done for FR-013 still holds.

## Trace

- Requirement: FR-013
- Parent: HH-S-013
- Epic: HH-E-002
