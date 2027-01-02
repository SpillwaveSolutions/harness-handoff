---
id: HH-T-008-1
title: "Re-run the recorded smoke check at the recorded revision"
level: task
kind: feature
milestone: REL-001
parent: HH-S-008
status: done
priority: P1
requirements:
  - FR-008
journey_stage: ST-004
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/53"
---

# HH-T-008-1 Re-run the recorded smoke check at the recorded revision

Check out or address the baseline revision named in the checkpoint and run the recorded command. The view works with no network beyond what the command itself needs; the checkpoint read stays local (NFR-003).

Parent story: HH-S-008. Proves FR-008.

**Design:** `docs/harness-handoff/design/cold-start.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-008 holds.
- The story's definition of done for FR-008 still holds.

## Trace

- Requirement: FR-008
- Parent: HH-S-008
- Epic: HH-E-001
