---
id: HH-T-004-1
title: "Hash the Resume here block and open a both-sides conflict"
level: task
kind: feature
milestone: REL-001
parent: HH-S-004
status: done
priority: P1
requirements:
  - FR-004
journey_stage: ST-002
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/45"
---

# HH-T-004-1 Hash the Resume here block and open a both-sides conflict

Landed. A successful sync stores the block hash. When the tracker block and the local checkpoint both differ from that hash, the sync records a conflict with both texts, authors, and times, and does not write the tracker.

Parent story: HH-S-004. Proves FR-004.

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-004 holds.
- The story's definition of done for FR-004 still holds.

## Trace

- Requirement: FR-004
- Parent: HH-S-004
- Epic: HH-E-001
