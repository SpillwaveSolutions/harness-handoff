---
id: HH-S-Q004
title: "Decide how long a closed item's checkpoint stays in the local log"
level: story
kind: triage
milestone: REL-001
parent: HH-E-001
status: done
priority: P1
requirements:
  - FR-011
questions:
  - Q-004
prd: docs/harness-handoff/prd.md
prd_version: "0.3.0"
prd_status: draft
source: https://github.com/SpillwaveSolutions/planning-board/issues/430
issue_url: "https://github.com/SpillwaveSolutions/harness-handoff/issues/34"
---

# HH-S-Q004 Decide how long a closed item's checkpoint stays in the local log

As a sponsor, I want a recorded retention rule for closed checkpoints, including what is kept when no tracker is configured, so that compaction has a number to enforce instead of a provisional window.

The sponsor, Richard Hightower, chose both a window and release-bound retention on 2026-12-13.

This is a decision spike for Q-004. Decider: Richard Hightower, sponsor. By: 2027-01-31.

NFR-005 is provisional on this answer: recoverable at day 7 inside a 14-day window, and at day 30 from the archive. The archive is never deleted (C-004).

Source: [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

## Acceptance

The sponsor, Richard Hightower, chose both a window and release-bound retention on 2026-12-13.

- Given the sponsor's choice, when a builder opens the decision, then it names the window, or release-bound retention, or both, and what remains when no tracker is configured.

## Trace

- Question: Q-004
- Requirements affected: FR-011
- Parent: HH-E-001

## Tasks

- HH-T-Q004
