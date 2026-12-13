# Harness Handoff

Private backlog for [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430).

A fresh agent should be able to resume a ticket from the ticket alone: one next action or a named blocker, evidence tied to a revision, and no silent overwrite.

Derived from the Harness Handoff PRD, draft 0.4.0. The code tree is this repository. The base is wiki_ticket_sdd v0.24.14. The build queue is the [build plan](plans/harness-handoff-build.plan.md).

## Documents

- [PRD](docs/harness-handoff/prd.md), draft 0.4.0, with sections 01 to 16, wireframes, and the change log
- [Grades](docs/harness-handoff/grades/), including the engineer review
- [Diagrams](docs/harness-handoff/diagrams/) (PlantUML) and [rendered export](docs/harness-handoff/export/) (SVG, PNG, Word, PDF)
- [Design](docs/harness-handoff/design/), [ADRs](docs/harness-handoff/adrs/), and [tech docs](docs/harness-handoff/tech-docs/)
- [Tickets](docs/harness-handoff/tickets/README.md) mapped to the issues already in this repo
- [PRD forge plan](plans/harness-handoff-prd-forge.plan.md), [earlier implementation plan](plans/harness-handoff-implementation.plan.md), and [build plan](plans/harness-handoff-build.plan.md)

The forge plan and the earlier implementation plan keep their todo statuses. Follow the build plan.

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
