---
id: HH-S-032
title: "Be asked, when a session ends, for a checkpoint on every in-progress ticket the session changed"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-032
journey_stage: ST-001
objective: O-001
persona: PER-002
prd: docs/harness-handoff/prd.md
prd_version: "0.4.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/159"
---

# HH-S-032 Be asked, when a session ends, for a checkpoint on every in-progress ticket the session changed

Landed. `worklog session-check` names each ticket still in progress that the session changed, and whether the session recorded a checkpoint on it. The SessionEnd hook runs it with `--record`: a ticket with none shows 'no checkpoint' on `worklog show` until its next checkpoint, and the next SessionStart doctor names it. This is the session-end check R-001's mitigation relies on.

As a holding worker, I want to be asked, when a session ends, for a checkpoint on every ticket still in progress that the session changed, so that a ticket cannot go quiet without the coordinator seeing that its checkpoint is missing.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-032 (ST-001, O-001).

**Design:** `docs/harness-handoff/design/checkpoint.md`

## Acceptance

- Given a session that changed a ticket still in progress and recorded no checkpoint, when the session ends, then the ticket shows 'no checkpoint' and the coordinator is told.
- Given a checkpoint recorded in that session, when the session ends, then the check says the ticket has a checkpoint and does not ask again.

## Definition of done

- Plain-text reports name every fact in words (NFR-008).
- `bin/wiki-ticket` and `plugin/scripts` stay byte-identical; so do `hooks/` and `plugin/hooks/scripts/`.

## Trace

- Requirement: FR-032
- Journey stage: ST-001
- Objective: O-001
- Persona: PER-002 (holding worker)
- Parent: HH-E-001

## Tasks

- HH-T-032-1
- HH-T-032-2

Derived from PRD draft 0.4.0.
