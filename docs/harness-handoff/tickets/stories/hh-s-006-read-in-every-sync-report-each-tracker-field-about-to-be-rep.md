---
id: HH-S-006
title: "Read, in every sync report, each tracker field about to be replaced, with its old and new value"
level: story
kind: feature
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-006
journey_stage: ST-002
objective: O-002
scope: IN-002
persona: PER-002
depends_on:
  - HH-S-003
wireframes:
  - WF-003
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/9"
---

# HH-S-006 Read, in every sync report, each tracker field about to be replaced, with its old and new value

Landed. A dry run names each field that would change, with the old value and the new value. A run that replaces nothing says no fields replaced.

As a holding worker, I want to read, in every sync report, each tracker field about to be replaced, with its old and new value, so that every overwrite of a live ticket is visible before or as it happens.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Traces FR-006 (IN-002, ST-002, O-002).

**Design:** `docs/harness-handoff/design/resume-here-sync.md`

**Wireframes:** WF-003

## Acceptance

- Given a sync that will change a ticket's text, when the holding worker asks what the sync would change, then the report names that ticket's text as changing with before and after, and nothing is changed.
- Given a sync that changes nothing, when it runs, then the report says 'no fields replaced'.

## Definition of done

- Non-functional: NFR-008, NFR-009.
- Plain-text reports name every fact in words (NFR-008) wherever this story renders a report.

## Trace

- Requirement: FR-006
- Journey stage: ST-002
- Scope: IN-002
- Objective: O-002
- Persona: PER-002 (holding worker)
- Parent: HH-E-001
- Depends on: HH-S-003

## Tasks

- HH-T-006-1
- HH-T-006-2

Derived from PRD draft 0.3.0. Re-derive this story if that requirement changes.
