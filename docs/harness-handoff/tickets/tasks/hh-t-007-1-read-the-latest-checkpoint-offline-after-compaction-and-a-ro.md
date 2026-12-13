---
id: HH-T-007-1
title: "Read the latest checkpoint offline after compaction and a round trip"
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
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/51"
---

# HH-T-007-1 Read the latest checkpoint offline after compaction and a round trip

Landed. Opening the ticket with the network off, after a tracker round trip and compaction, shows a checkpoint written 20 days ago unchanged. A correction ingested from the tracker is what that read shows. Earlier checkpoints stay in history.

Opening a ticket with the network off shows the latest checkpoint, including a correction ingested by FR-005, after housekeeping has run. Earlier checkpoints remain in history (NFR-004). The read does not wait on the tracker.

Parent story: HH-S-007. Proves FR-007.

**Design:** `docs/harness-handoff/design/cold-start.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-007 holds.
- The story's definition of done for FR-007 still holds.

## Trace

- Requirement: FR-007
- Parent: HH-S-007
- Epic: HH-E-001
