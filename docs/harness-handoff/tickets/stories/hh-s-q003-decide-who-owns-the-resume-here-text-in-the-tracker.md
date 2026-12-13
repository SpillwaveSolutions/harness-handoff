---
id: HH-S-Q003
title: "Decide who owns the Resume here text in the tracker"
level: story
kind: triage
milestone: REL-001
parent: HH-E-001
status: todo
priority: P1
requirements:
  - FR-005
  - FR-004
  - FR-026
questions:
  - Q-003
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/33"
---

# HH-S-Q003 Decide who owns the Resume here text in the tracker

As a sponsor, I want a recorded choice between reading the Resume here section back and staying push-only, so that sync either keeps a person's correction or refuses tracker edits on purpose.

The sponsor, Richard Hightower, chose read-back on 2026-12-12: the worker reads the tracker text before it writes.

This is a decision spike for Q-003. Decider: Richard Hightower, sponsor. By: 2027-01-15.

FR-005's acceptance is the read-back path. A push-only choice would change that story.

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Acceptance

The sponsor, Richard Hightower, chose read-back on 2026-12-12: the worker reads the tracker text before it writes.

- Given the sponsor's choice, when a builder opens the decision, then it says read-back or push-only, and the FR-005 story still matches that choice.

## Trace

- Question: Q-003
- Requirements affected: FR-005, FR-004, FR-026
- Parent: HH-E-001

## Tasks

- HH-T-Q003
