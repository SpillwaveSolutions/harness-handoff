---
id: HH-T-001-1
title: "Validate and store a checkpoint"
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
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/39"
---

# HH-T-001-1 Validate and store a checkpoint

Done in wiki_ticket_sdd v0.24.14 (`worklog checkpoint`, pull request 460). The import into this repo must keep that command.

Accept a checkpoint only when it has one next action or one blocker, a full artifact link and revision, a baseline revision with its smoke check, and no secret. Refuse with the words the requirement names. Append it on the item with the time and the worker. Do not store transcript text.

Parent story: HH-S-001. Proves FR-001.

**Design:** `docs/harness-handoff/design/checkpoint.md`

## Done when

- The behavior in the first acceptance bullet of HH-S-001 holds.
- The story's definition of done for FR-001 still holds.

## Trace

- Requirement: FR-001
- Parent: HH-S-001
- Epic: HH-E-001
