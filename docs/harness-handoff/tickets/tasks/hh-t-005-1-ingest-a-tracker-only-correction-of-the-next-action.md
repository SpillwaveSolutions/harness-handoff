---
id: HH-T-005-1
title: "Ingest a tracker-only correction of the next action"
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
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/47"
---

# HH-T-005-1 Ingest a tracker-only correction of the next action

Landed. When the worker has not changed the checkpoint since the last sync, the sync reads the corrected next-action text back from the Resume here section and keeps it. The tracker text stays. Q-003 is open; this is the path FR-005's acceptance describes. GitHub Issues is the only tracker in this story (OUT-004).

Parent story: HH-S-005. Proves FR-005.

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-005 holds.
- The story's definition of done for FR-005 still holds.

## Trace

- Requirement: FR-005
- Parent: HH-S-005
- Epic: HH-E-001
