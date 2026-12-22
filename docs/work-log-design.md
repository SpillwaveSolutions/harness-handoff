---
doc_type: guide
slug: work-log-design
title: Work Log Design: todo, done, archive
truth_state: current
wiki_key: work-log-design
---
# Work Log Design: todo, done, archive

This page states what the work log is for and how its parts fit together. It
is the short, intent-level companion to [worklog-spec.md](worklog-spec.md),
which holds the exact event schema, fold rules and compaction algorithm.
Where this page and the spec disagree on mechanics, the spec wins; where they
disagree on intent, this page records what Rick decided and the spec needs a
follow-up.

Ticket: #191.

## Where the idea came from

The design started from published work on long-running agents. In that work,
an agent keeps a plain todo file in the repository, picks the next item,
finishes it, records what it did, and repeats until the list is empty. The
file outlives any one session, so a fresh agent (or a person) can pick up
where the last one stopped.

The work log takes that idea and makes it safe for many agents and people at
once: the file is an append-only event log, git merges it with a union
driver, and state is derived by folding the events.

## The three files

| File | Holds | Who writes it |
|---|---|---|
| `.work/todo.jsonl` | Every current task for a release or sprint, with links to its tickets. This is the list an agent works through. | `worklog` commands, agents, people |
| `.work/done.jsonl` | The work log: what was finished, as closed-item snapshots. | The compactor only |
| `.work/archive.jsonl` | Older closed history, kept for reference. The target window is roughly the last 90 days. | The compactor only |

Closing an item is just an event in `todo.jsonl`. Nothing moves at runtime;
compaction is the only step that relocates state between files (spec §7).
`worklog show` and `list --all` fold all three files; the roadmap folds
`todo.jsonl + done.jsonl`.

**Built today:** all three files, union merge, fold, per-level aging from
`done.jsonl` into `archive.jsonl` (task and subtask 90 days, story 180,
epic 730, FIFO cap 1000; overridable in `.work/config.yml` `retention:`).
See [plans/2026-08-30-retention.md](plans/2026-08-30-retention.md).

## What each todo entry carries

Each entry lists enough for an agent to work the whole list without a person
steering it:

- **Dependencies** (`depends_on`). An agent picks only work whose blockers
  are done. `plan-next` already filters open, unblocked items this way.
- **Ticket links** (`external`: system, key, URL). The entry points at the
  ticket in the team's own tracker.
- **Related tickets.** Tickets that touch the same area but do not block. An
  agent reads them so it does not redo or contradict work already filed
  elsewhere.

**Built today:** `depends_on`, `external`, `parent`, `plan`.
**Gap:** there is no `related` field. Today the only places to put a related
ticket are `labels` or the body. A set-valued `related` field (ULIDs or
external keys, add/del like `depends_on`, never blocking) would close this.

## Agents add work mid-ticket

An agent working a ticket can add entries as it goes:

- **Follow-up steps inside the ticket's scope** become new subtasks under the
  current item.
- **Work outside the ticket's scope** is added as its own item and flagged as
  unplanned, with a pointer to the item that surfaced it. It is not folded
  into the current ticket. The ticket stays the size it was planned at, and
  the extra work stays visible.

**Built today:** `worklog add --unplanned --discovered-during <ULID>`, and the
house rule that it runs before the work starts (CLAUDE.md, user guide
"Unplanned work").

## One task list for every planner

Plans come from many places: GSD phases, plain Claude Code planning,
Superpowers `writing-plans`, or a person. Whatever the source, the plan's
tasks are ingested into `todo.jsonl`. This makes `todo.jsonl` the universal
task list. A large plan can then be split across several agents working in
parallel, because dependencies and parents are in the log rather than in one
planner's private state.

**Built today:** `plan-capture` reads a `## Tasks` checklist (with subtasks
and priorities) and writes `docs/plans/<date>-<slug>.md` plus the items. The
integration guides in [integrations/](integrations/) say how GSD,
Superpowers, SpecKit and OpenSpec plans reach `plan-capture`. The exit-plan
hook captures Claude Code plans.

## When todo.jsonl gets populated

The work log is not tied to any particular software factory. When to fill
`todo.jsonl` depends on how a team works:

- **With a software factory.** `todo.jsonl` is part of the work breakdown
  structure, and it is generated when a sprint starts. Before that, work
  lives upstream: a backlog, PRDs, stories and features. Sprint planning
  decides which stories and features go into the sprint, and that is the
  moment those items are broken down into `todo.jsonl`.
- **Without one.** A team using GSD, Superpowers, plain Claude Code planning,
  or a person with a plan fills `todo.jsonl` whenever a plan is captured.
  There is no sprint step; the plan is the trigger.

Either way, the file looks the same afterward, and the same agents and
commands work against it.

## Claims live with the orchestrator, not in the log

Deciding which agent takes which ticket is the orchestrator's job. An
example is a separate software factory project. Claims are not stored in the
todo files.

The todo files are tool-agnostic. They do not know a factory exists. A person
can drive them with the `worklog` CLI just as well as a fleet of agents can.
This keeps the log simple and keeps one source of truth for claims, in the
system that assigns work.

**Consistent with:** the Harness Handoff PRD, which keeps claim
reconciliation out of scope (OUT-002) and has the checkpoint only report a
claim mismatch, never own the claim.

## Archive cleanup

The archive should not grow forever. An archive cleanup command:

1. Takes a retention window (90 days, 6 months, or any set value).
2. Summarizes every archived item older than the window into a markdown file,
   so the history stays readable and searchable in the repo.
3. Trims `archive.jsonl` to the window.

It runs on demand by default and can be scheduled.

**Gap:** not built. Today the archive is never trimmed ("archive, never
delete" in the retention plan). The cleanup command changes that rule: the
markdown summary becomes the long-term record, and the JSONL archive keeps
only the window. It must keep the spec's safety rule, verify before it
writes and abort with every file untouched if anything would be lost that the
summary does not record. Decide where summaries live (for example
`docs/worklog-history/<date>.md`) and what each entry keeps (ULID, title,
level, kind, milestone, close date, resolution, ticket link).

## When things run

Rule decided 2026-12-18:

- **Compaction runs on every merge to main.** `done.jsonl` then always
  reflects what has merged, instead of lagging up to a day.
- **The roadmap is regenerated only on demand and at release.** It is no
  longer rewritten on every merge.

**Built:** compaction runs nightly, by hand, and on every merge to `main`
when `triggers.pr-merge` in `.work/config.yml` lists `compact` (this repo's
does; `.github/workflows/compact.yml`, #190). Per-merge ticket sync runs
either way. The roadmap job (`.github/workflows/derived-docs.yml`) runs on
demand and when a release is published. Every line compaction writes
carries the provenance of the log it folded, and the roadmap folds the
archive too, so a compaction commit touches only `.work/` (#201). The one
exception is the first compaction of a log written before #201: its old
compact lines count as themselves, so that run re-renders the roadmap once.

## Summary of gaps

| Gap | Where it would land |
|---|---|
| `related` field on items | spec §5.4, `worklog add/update`, fold |
| Archive cleanup command with markdown summary | `bin/wiki-ticket/compact.py` or a new `worklog archive-clean`, spec §7 |
