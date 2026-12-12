# Harness Handoff

Private backlog for [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

A fresh agent should be able to resume a ticket from the ticket alone: one next action or a named blocker, evidence tied to a revision, and no silent overwrite.

Derived from the Harness Handoff PRD, draft 0.3.0. Building waits on the sponsor's open decisions, including whether this work is a fork or an upstream change.

## Taxonomy

Issues use two label axes and a milestone.

| Axis | Labels |
| --- | --- |
| Level | `level:epic`, `level:story`, `level:task`, `level:subtask` |
| Kind | `kind:feature`, `kind:bug`, `kind:ops`, `kind:triage` |

Epics are `kind:feature`. An unclassified decision is `kind:triage`.

| Milestone | Release | Indicative target |
| --- | --- | --- |
| REL-001 | Safe handoff | 2027-03-31 |
| REL-002 | Safe parallel updates | 2027-06-30 |
| REL-003 | Sponsor steering | 2027-09-30 |

Stories are sub-issues of an epic. Tasks are sub-issues of a story. The three epics are sub-issues of planning-board #430.
