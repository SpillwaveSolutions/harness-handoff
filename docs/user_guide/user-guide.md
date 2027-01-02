---
doc_type: guide
slug: user-guide
title: WikiTicket SDD — User Guide
truth_state: current
wiki_key: user-guide
---
# WikiTicket SDD — User Guide

WikiTicket SDD (pronounced "wicked ticket") is a local-first, git-native work
tracking layer for teams doing AI-assisted development. This guide covers the
concepts and day-to-day workflows. See also the
[CLI Reference](cli-reference.md) for every command and flag, and the
[Plugin Guide](plugin-guide.md) for installing the Claude Code or Codex
plugin.

## What it is, and why

Three ideas drive everything:

1. **Visible WIP.** Everything in flight lives in the repo: the work items,
   the plans that produced them, the generated roadmap. When an AI agent does
   work in your codebase, that work is *fishbowled* — every plan becomes
   tracked items before the work starts, every status change is an event in
   the log, and the roadmap anyone can read is regenerated from those events.
   No hidden work, no "what did the agent do last week?"

2. **Spec-driven: plans are the spec.** A ticket says *what* and *when*; the
   plan says *why, and what we considered instead*. Plans are written once,
   committed to `docs/plans/`, and never edited — a changed design gets a NEW
   plan that supersedes the old one. Six months later, when someone asks why
   an approach was abandoned, the answer is in a dated document, not a closed
   ticket.

3. **Generic core, system-agnostic edges.** The core never knows the word
   "Jira." Your team keeps whatever tracker and wiki it already uses —
   GitHub, GitLab, Azure DevOps, Jira, Confluence — and `.work/config.yml`
   names it. Publishing and syncing are done by skills that instruct the AI
   agent to use whatever CLI or MCP tooling is available for that system.

## Concepts

### The event log

All work items live in `.work/todo.jsonl` — an append-only log where each
line is one immutable event:

```jsonl
{"ev":"01J8X2K4A0","ts":"2026-07-16T14:02:11Z","actor":"rick","git":"b446a6c","item":"01J8X0M2QQ","op":"create","set":{"level":"task","kind":"feature","title":"Extract auth middleware","status":"todo","priority":"P1"}}
{"ev":"01J8X2M900","ts":"2026-07-16T14:09:03Z","actor":"rick","git":"b446a6c","item":"01J8X0M2QQ","op":"update","set":{"status":"in_progress"}}
```

The `git` field is **provenance**: the short HEAD sha when the event was
written, so two agents in different worktrees or branches produce traceably
different events. It is a field and not part of the id, because an id is
minted once and could only ever name where the *item* was created, while a
field on every event names the origin of each one — and because entropy in an
id is not currency to spend on metadata. It is omitted outside a git repo, and
`WORKLOG_NO_GIT_PROVENANCE` turns it off.

You never edit this file by hand. Every change goes through `bin/wiki-ticket/worklog`,
which appends events. Current state is a **fold** over the events: parse,
dedupe, sort, apply in order. State is derived, never stored — which is what
makes the next two properties possible.

### ULIDs

Every event and every item gets a ULID — a sortable, timestamp-prefixed
unique ID like `01J8X0M2QQ...`. Sorting events by ULID sorts them by time, so
the fold is a plain string sort, deterministic on every machine. The ULID is
the item's primary key forever; external ticket keys (like `PROJ-412`) are
just linked identity — and that link runs one way only: **one remote ticket
has exactly one local owner.** `link` refuses a key another item already
holds (even a cancelled one), and `unlink` is the supported undo.

You rarely type all 26 characters. Every command that names an existing item
(`update`, `close`, `link`, `unlink`, `reopen`, `resolve`, `show`,
`checkpoint`, `smoke`, `review`, `readiness`) takes any
unambiguous prefix — paste the short id `worklog list` and `worklog show` print. A prefix
that matches two items is refused and the candidates are named; a prefix that
matches nothing is refused and nothing is written.

### Union merge: concurrent teammates don't conflict

`.gitattributes` marks the log files `merge=union`: a merge takes both sides,
always. Two teammates (or two AI agents on two branches) can edit the *same
item* concurrently and the merge produces zero conflicts — the fold dedupes
and sorts, so both changes survive:

```
$ git checkout -b alice && bin/wiki-ticket/worklog update $A --add-label backend --status in_progress
$ git checkout -b bob   && bin/wiki-ticket/worklog update $A --add-label urgent --priority P0
$ git merge alice && git merge bob     # no conflict
$ bin/wiki-ticket/worklog show $A
  status:   in_progress    <- alice's
  priority: P0             <- bob's
  labels:   [backend, urgent]   <- both
```

The one thing that would break this — a missing trailing newline fusing two
events into one corrupt line — is enforced away by the CLI's writer and by
the git hooks (see [CLI Reference](cli-reference.md)).

## The work taxonomy

Every work item sits on four independent axes (this replaces the single
`type` enum of v0.5 — see
[the migration note](../migrations/0001-type-split.md); `--type` survives as
a deprecated alias):

| Axis | Field | Values | Answers |
|---|---|---|---|
| Level | `level` | epic / story / task / subtask | size & place in the parent tree |
| Kind | `kind` | feature / bug / ops / triage | nature of the work |
| Milestone | `milestone` | free string (e.g. v0.6.0) or null | what ships together |
| Planned | `unplanned` + `discovered_during` | bool + ULID | deliberate vs discovered |

Level is pure decomposition — hierarchy is the `parent` chain, and an epic
is just an item with `level: epic`. Kind is the nature of the work,
independent of size: a bug is not a size, which is why it is no longer a
peer of `epic` in one enum.

Six rules (the validator enforces these):

1. Kind is free at story/task/subtask.
2. Epics are `feature` or `ops` only — a bug is never epic-sized.
3. `kind` defaults to `triage` when omitted — never silently default to
   feature.
4. `bug.parent` is optional; bugs may float free of any epic.
5. `milestone` lives on leaves (story and below); an epic's milestone
   derives from its children.
6. `triage` and `ops` both trend down: triage shrinks by classifying, ops
   by automating.

Two of these deserve a sentence. **Triage is the honest default:** an item
created without a deliberate kind *looks* unclassified — it lands in the
roadmap's Needs-classification queue instead of masquerading as a feature.
When unsure of the kind, `triage` plus a stated open question beats a
confident guess. **A milestone is a query, not an object:** a release is
simply the set of items where `milestone == v0.6.0` — GitHub milestone or
Jira fixVersion on the tracker side — and release-engineering work is
`kind:ops` tasks carrying that milestone. The roadmap surfaces all of this:
a Needs-classification section, the kind mix per epic, and milestone
grouping.

Fields you'll use daily:

| Field | Values | Notes |
|---|---|---|
| `status` | `todo`, `in_progress`, `blocked`, `done`, `cancelled` | `done`/`cancelled` are set by `close` |
| `level` | `epic`, `story`, `task`, `subtask` | Default `task` |
| `kind` | `feature`, `bug`, `ops`, `triage` | Omitted → folds to `triage` |
| `milestone` | free string or null | Leaves only; epics derive theirs |
| `priority` | `P0` (drop everything) … `P3` (someday) | Default `P2` |
| `depends_on` | list of item ULIDs | Blocks scheduling; distinct from `parent` |
| `labels` | free strings | Set-valued: adds from two branches merge, they don't clobber |
| `unplanned` | true/false | Discovered mid-flight, not in the plan |
| `discovered_during` | item ULID | What the unplanned work interrupted; required with `unplanned` |
| `plan` | path | The plan doc that produced this item |

### Optional fields: one log, two processes

Those are the **core** fields — fixed, never configurable, because the fold
keys on them, the roadmap renderer reads them, and sync maps them onto
tickets. On top of them sits a per-repo optional catalog, so a lightweight
team isn't carrying fields it never fills in and a heavyweight one has
somewhere to put risk, owner, or acceptance criteria without inventing
conventions inside the body text:

| Field | Default | What it's for |
|---|---|---|
| `estimate` (`XS`–`XL`) | **on** | Relative size, not time. Compare items; never sum into a schedule |
| `owner` | **on** | Who is accountable for the item moving — one name, not a team |
| `risk` (`low`/`medium`/`high`) | **on** | Chance it goes badly or blocks others. Drives planning order, not estimate size |
| `acceptance_criteria` | **on** | What must be observably true to close it |
| `value`, `confidence`, `due_date`, `severity` | off | Available, off by default — an unfilled field is worse than a missing one, because it looks like an answer |

```yaml
# .work/config.yml
work_item_fields:
  risk: off
  severity: on
```

A disabled field is **invisible, not rejected**: no flag is built for it, so
it never shows up in the CLI, in `--help`, or in anything an agent reads to
decide what to write. Run `bin/wiki-ticket/worklog fields` to see what this repo has
switched on and what each field means — the descriptions ship with the tool
so two people don't fill one field with two different meanings.

## Core workflow: plan → capture → work → close → render → commit

### 1. Plan, then capture the plan

Planning that doesn't emit tracked items is planning that evaporates. When a
plan is approved (in Claude Code, exiting plan mode triggers this
automatically via a hook), capture it:

```bash
bin/wiki-ticket/worklog plan-capture --slug auth-refactor --title "Auth refactor" --file plan.md
```

The plan file needs a `## Tasks` section with checkbox tasks:

```markdown
## Tasks

- [ ] (P1) Extract auth middleware
  - [ ] Add tests for session handling
- [ ] (P2) Migrate session store
```

This writes `docs/plans/<date>-auth-refactor.md` (front matter links it to
its items), creates an epic plus one item per task, and prints the epic's
ULID. Plans are frozen: a second capture with the same slug is refused
regardless of date — the guard scans every existing plan file for that slug,
not just today's. Design changed? Write a new plan that supersedes the old
one.

A plan's wiki banner names its state — *completed plan*, *plan in flight*,
*plan not yet started*. Normally you get this for free: `ia-normalize` derives
the plan's `status` from its items (planned until work starts, active while
open, completed when all are closed). A hand-written `status:` in the plan's
front matter overrides that derivation, and because plan status is free prose
rather than an enum, only its **leading word** is read — `completed`,
`active`, or `planned`. Prose starting with anything else renders the plain
"the current plan" banner rather than a guessed label, so if you write your
own status and want the state shown, lead with one of those three words.

### 2. Start work

```bash
bin/wiki-ticket/worklog list                              # see open items
bin/wiki-ticket/worklog update <ulid> --status in_progress
```

### 3. Close when done

```bash
bin/wiki-ticket/worklog close <ulid> --status done --resolution "merged in PR #7"
```

An item with acceptance criteria, or a parent with subtasks, can be refused
here until its evidence is current. See
[Closing on current evidence](#closing-on-current-evidence).

### 4. Regenerate the roadmap and commit together

```bash
bin/wiki-ticket/worklog roadmap-render
git add .work/todo.jsonl docs/roadmap.md
git commit -m "auth: middleware extracted"
```

Always commit the log and the roadmap **together** — the pre-commit hook
rejects a stale roadmap, so this isn't optional, it's enforced.

An open epic whose members are all done stays in its roadmap section as
N of N done, with an empty item table.

## Handoff checkpoint

`worklog checkpoint` appends one next action or one blocker, with a full
artifact link and a baseline revision plus its smoke check. A refusal writes
nothing. A blocker does not require the claim: the ticket status becomes
`blocked`, the command and `worklog show` name the status, the blocker text,
its link, and who can clear it, and the claim holder stays as it was. A
blocker with no link is refused with `link the authoritative record` and the
status stays as it was. A next action by someone other than the claim holder
is refused with `claim held by` that holder; a blocker may be recorded
instead. Each permitted next action appends a checkpoint and keeps the
earlier one. Compaction leaves that earlier checkpoint in history.

`worklog show` prints the folded item as JSON, including `checkpoint_words`
for the latest checkpoint. It reads the local log, including the archive, and
does not start the adapter. The words name a claim mismatch and each pending
gate before the worker acts, each verdict and approval with the revision it
covers, each prerequisite (a done item that compaction has moved to the
archive still counts as done), and whether each evidence row is current or
stale. The next action is `permitted` only when the baseline is green, every
evidence row is current, every prerequisite is done, no gate is pending, and
the claim matches. Otherwise it is `not permitted`. The read leaves the claim
holder unchanged. Flags, refusal text, and the exact words are in the
[CLI Reference](cli-reference.md).

`worklog smoke` re-runs the check the checkpoint names, at the baseline
revision. The argv comes from `handoff.checks` in `.work/config.yml`, and it
runs in a detached worktree that is removed when the run finishes. A pass
prints `baseline green` and the revision. A failure prints
`baseline red: stop new work` and the failing check. `worklog show` does not
run the check.

When a session ends, the SessionEnd hook runs `worklog session-check
--record`. Each ticket still in progress that the session changed either has a
checkpoint from that session, or it is marked: `worklog show` on it leads with
`no checkpoint`, and the next session's start names it. The next checkpoint
clears the mark.

### Closing on current evidence

*(0.25.2)* A close is checked against the checkpoints. Evidence and verdicts
count only for the revision they name. Once a checkpoint names a newer
revision, the older results are stale. Two commands show where an item stands,
and neither changes anything:

```bash
bin/wiki-ticket/worklog review <ulid> --revision <sha>   # one item's checks and verdict
bin/wiki-ticket/worklog readiness <parent-ulid>          # every subtask before a parent closes
```

How strict the close is depends on whether `.work/config.yml` names a sponsor:

```yaml
handoff:
  sponsors: [RichardHightower, rick]   # every name the sponsor goes by
```

| Closing as done | No sponsors named | Sponsors named |
|---|---|---|
| An item with no acceptance criteria and no subtasks | closes | closes |
| An item with acceptance criteria | refused when its evidence is stale or failing | also refused when it has no evidence |
| A parent | refused when a subtask is open, or a finished one has a stale or failing check or verdict | also refused when a finished subtask has no evidence or no independent verdict. With nothing in the way, the sponsor closes it with `--approve`. Past a problem, only the sponsor's `--force` closes it |
| `--force` past a problem | anyone | the sponsor only |

A close forced past a problem is recorded on the item with what it passed
over. To satisfy the check instead, record a checkpoint on the current
revision:

```bash
bin/wiki-ticket/worklog checkpoint <ulid> \
    --url https://github.com/org/repo/pull/104 --sha <sha> \
    --baseline-revision <sha> --baseline-command smoke --baseline-result green \
    --next-action "close it" \
    --evidence-check pytest --evidence-revision <sha> --evidence-result pass \
    --verdict-kind verdict --verdict-by bea --verdict-result pass --verdict-revision <sha>
```

If the last checkpoint said the next action was not permitted, for example
because a check had failed, this write is refused with `the gate says not
permitted`. Add `--override-gate "recording passing evidence for <sha>"`. The
reason is logged with the checkpoint.

The sponsor then closes the parent:

```bash
bin/wiki-ticket/worklog --actor rick close <parent-ulid> --approve
```

Agents must not pass a sponsor's name or `--approve`. The log trusts the name
it is given, so this is a rule to follow and not a lock. List only accounts
that a person uses. A parent closed in the tracker is still closed here, and
the sync report names what was not ready.

*(0.25.3)* `worklog` also records on the item what each close rested on.
`bin/wiki-ticket/worklog audit --since <date>` reads those records and says
whether every counted close cites current evidence. It changes nothing. It asks
for more than the close does: a task needs a verdict from somebody who did not do
the work. See [audit](cli-reference.md#audit).

The sponsor also has the last word on a combine conflict that is already
resolved: `worklog resolve <ulid> --field <f> --value <v> --reason "..."`
replaces the earlier choice and records which one it replaced. The full rules
are in the CLI Reference under [close](cli-reference.md#close) and
[resolve](cli-reference.md#resolve).

## Unplanned work: record it BEFORE doing it

You're mid-task and discover a bug, a missing migration, a "we also need
to…". Do not silently absorb it. Record it first, then do it:

```bash
bin/wiki-ticket/worklog add "Session table missing index" --kind bug \
    --unplanned --discovered-during <current-item-ulid>
```

`--unplanned` requires `--discovered-during` — attribution to what it
interrupted is the point. "38% of last week's items were unplanned, mostly
interrupting the auth epic" is the most useful number a team can have, and it
falls out of this field for free.

## The PR flow

Work happens on branches, like everything else:

```bash
git checkout -b feature/auth-refactor
# ... plan-capture, update, close, roadmap-render, commit as above ...
git push -u origin feature/auth-refactor    # open the PR
```

On every commit, the git hooks check: trailing newline on the logs, event
schema, no unresolved conflict markers in any staged file, roadmap freshness,
the fold test suite, and — in repos that have a `docs/.index/` — the IA gates
(`wiki_key` present and unique, valid frontmatter, fresh inventory and
rendered pages), which are hard failures as of v0.19.0. CI runs the same
checks, so a `--no-verify` commit doesn't get far.

Two more checks enforce branch discipline. `pre-commit` rejects a commit
authored directly on `main`/`master` (`main`/`master` is pull-only — branch,
then merge via PR); a real reconciliation merge (`git merge origin/main`) is
exempt via `WORKLOG_MERGE_COMMIT`, set by `pre-merge-commit` before it
exec's into `pre-commit`. A separate `commit-msg` hook requires every commit
message to reference a worklog item (26-char Crockford ULID) or a ticket
(`#123`). Merge commits are exempt. So is a compaction commit authored by
`worklog-bot` that only touches the work logs and generated docs: the
compaction job has no work item to cite, and the subject line is not what
decides it. CI runs a PR-scoped step validating every commit message in
the PR range, so a `--no-verify` local commit still gets caught before
merge.

### Merging: generated files stay out of the way

The event logs union-merge with **zero conflicts** — that's the guarantee.
`docs/roadmap.md` and `docs/.index/**` are generated, so they use git's
`ours` merge driver (`git config merge.ours.driver true`, installed by
init and by the commit hook): two branches that each added a work item
never conflict on a file nobody edited by hand. `pre-merge-commit` then
regenerates both from the union-merged log and stages the result before
the freshness gate runs, so the merge commit carries the combined picture
rather than whichever side happened to be checked out (#381).

If a merge still stops on a generated file (an older clone whose
`.gitattributes` is missing the `ours` lines, or a conflict from before
this driver landed), recovery is the same two steps it always was:

```bash
bin/wiki-ticket/worklog roadmap-render      # regenerate from the merged log
git add -A
git commit --no-edit            # finish the merge commit
```

The merge is parked, not lost — regenerate and finish. Never resolve a
roadmap conflict by hand-picking hunks; the log is the truth, the roadmap is
its rendering.

### Merging across a compaction: `worklog merge-rescue`

Compaction runs in CI on `main` after every merge, and nightly. If it
lands while you're working, your next `git merge main` can be refused
with:

```
.work/todo.jsonl: 12 event(s) at/below their item's compact watermark are
back … Run: worklog merge-rescue
```

This is the one merge failure union merge cannot shrug off, and you *will*
hit it eventually. Compaction replaces an item's events with a snapshot plus
a watermark, and the fold drops any raw event at or below that item's
watermark. Union merge takes both sides — so the merge brings the compacted
lines back (harmless: the file just grows to its old size) *and* puts any
event **your branch** authored below that watermark underneath the snapshot,
where the next read silently discards it. That is the part that loses work.

```bash
bin/wiki-ticket/worklog merge-rescue        # from inside the blocked merge
bin/wiki-ticket/worklog roadmap-render
git add -A && git commit        # undo with: git merge --abort
```

Do not try to fix this by recompacting. `compact` verifies
`fold(new) == fold(old)`, and the fold has already discarded your branch's
sub-watermark events — the check passes while making the loss permanent
(ADR-0005, ADR-0006). `merge-rescue` keeps the compacted side's log and
re-applies your branch's own events *above* the watermark under fresh ids
(each tagged `rescued_from`), using the merge base to tell "already folded,
safe to drop" from "never folded, must be replayed". It verifies before it
writes and aborts with the logs untouched if anything would vanish.

Run it **from the blocked merge**, before `git merge --abort` — the merge
state is what makes the repair precise. Details and the exact guarantees:
[CLI Reference](cli-reference.md#merge-rescue). The watermark is per item, not
global, so an event for an item that was never snapshotted is never at risk
(ADR-0007).

**If you ran `merge-rescue` on 0.21.0 or earlier and an item looks reopened,
that is a bug, fixed in 0.22.0.** Re-issued events are stamped at *now*, so
they sorted above every event that kept its original id — including later
events of the *same item*, which sat above the watermark and were left alone.
An item whose create and update moved but whose close did not folded back to
its pre-close state: no event lost, every guard green, wrong answer. The close
event is still in your log, so **re-closing the item is a complete repair**.
From 0.22.0 re-issuing is contagious forward within an item — once one event
moves, every later event of that item moves with it — and a second,
independent check refuses the whole rescue unless sorting by the new ids gives
every item the same sequence its original ids did.

### Conflict markers never commit

The pre-commit hook rejects any staged file containing `<<<<<<<`, `=======`,
or `>>>>>>>` at the start of a line, and — unlike the branch guard — **there
is no merge exemption**. That looks harsh right up until you see why: a merge
is precisely when a missed hunk happens, and nothing else catches it.
`commit-msg` exempts merge commits from its item-reference rule, and no other
check parses `tests/` or `plugin/`, so a half-finished resolution used to
commit cleanly and only surface when someone ran the suite. An exemption here
would be an exemption exactly where the check earns its keep. Resolve the
file, re-stage, commit again.

### When GitHub reports merge conflicts

GitHub's server-side merge does not run merge drivers — the union merge that
makes the logs conflict-free only applies locally — so concurrent PRs can
conflict in the web UI on `docs/roadmap.md`, `.work/published.jsonl`, or even
`.work/todo.jsonl`. Recover on the PR branch locally:

1. `git merge main` — on the PR branch; union merge applies locally, so the
   logs merge clean.
2. `bin/wiki-ticket/worklog roadmap-render` — regenerate the roadmap from the merged log.
3. `.work/published.jsonl` is `merge=union` locally — fold it (`worklog wiki-get`) after merging the base branch; GitHub's server-side merge still will not run the driver, so recover locally the same way as the work log.
4. `git add -A && git commit` — finish the merge commit.
5. Push the branch.
6. Merge the PR in the UI — it's conflict-free now.

## One session per working directory

Two assistant sessions in one checkout is a specific, reproducible failure:
one switches branches out from under the other mid-operation, and both
independently "fix" the same problem in different ways. `worklog` now notices
and says so:

```
WARNING: 2 assistant sessions are active in this working directory
(branches: feature/auth, main). They share one checkout, so one can switch
branches under the other mid-operation and both can 'fix' the same thing
differently. Give each session its own git worktree.
```

Read that as a smoke alarm, not a fix. The warning is **advisory and arrives
after the fact** — it never blocks a write, and a missing or corrupt registry
is silently treated as "no opinion", because a bad advisory file must never be
the reason someone cannot record work. The actual fix is one `git worktree`
per session:

```bash
git worktree add ../repo-auth feature/auth-refactor
```

Why the detection lives where it does: `worklog` is a short-lived CLI with a
fresh pid on every invocation, so it cannot tell one session from another. The
harness is the only thing that knows, and it hands a stable session id to its
hooks — so the `UserPromptSubmit` hook heartbeats into `.work/.sessions` and
`SessionEnd` prunes on the way out (without that, a finished session cries
wolf at the next one for a full hour).

## Frozen artifacts: what never gets edited

| Artifact | Rule |
|---|---|
| `docs/plans/*.md` | Written once, never edited or regenerated. Designs change by **superseding**: a new dated plan, old one stays as the record of why |
| `docs/roadmap.md` | Generated, never hand-edited. To change the roadmap, change the work items and re-render |
| `docs/roadmap/*.md` | Dated snapshots (see `roadmap-snapshot`), frozen the moment they're written |
| `docs/designs/current_*.md` | Live. Regenerated at each release. |
| `docs/designs/<DATE>_vX.Y.Z-release.md` | Freeze note: tag + git_hash + a short delta from the previous freeze. Frozen. Not a copy of the live pair. |
| `docs/designs/<DATE>_*_design_doc.md` and `*_code_walkthrough.md` | Legacy full copies (pre-cap). Frozen forever. Never regenerate, never edit. |
| `.work/*.jsonl` | Only `bin/wiki-ticket/worklog` writes them. No editors, no `echo >>` |

"Frozen" means the **prose** is frozen. Front matter is metadata about the
document, not the document, so the tooling may still stamp it — `wiki_key`
when the normalizer runs, `superseded_by` when a later ADR lands,
`merged_in` when `provenance-backfill` learns which merge carried the file.
Since 0.21.0 the publish manifest hashes each document below its front
matter, so none of those stamps look like an edit to the frozen-source guard.
A change to the body still does, and still stops the publisher.

### Architecture decisions

A plan is the why of a piece of work (written once, superseded not edited); an ADR is the why of a standing decision (body frozen, status mutates).

Significant decisions get an ADR in `docs/adr/NNNN-slug.md` (`worklog adr
new` scaffolds one; `worklog adr check` validates them all). ADRs follow
Nygard rules: the body (Context / Decision / Consequences / Alternatives) is
written once and never edited; only the `status` field mutates afterward
(`proposed` → `accepted` → `deprecated`/`superseded`). If a decision is
revisited, write a NEW ADR with `--supersedes N` — the tooling pairs
`supersedes`/`superseded_by` and flips the old ADR's status; the old file
stays as the record of why. ADRs are in the wiki-publish default set as
`ADR-NNNN-slug` pages, republished on change so a status flip reaches the
wiki.

## Design docs and code walkthroughs

Releases regenerate two live artifacts under `docs/designs/` —
`current_design_doc.md` plus `current_code_walkthrough.md`, rewritten in
place at every release; besides `docs/roadmap.md` they are the only docs
that are. A freeze is a short dated note,
`docs/designs/<date>_vX.Y.Z-release.md`: the tag, the git_hash, pointers at
the live pair and the roadmap snapshot, and a delta from the previous
freeze. It is not a 250KB copy of the live pair. Full dated copies already
in the tree stay frozen forever (same rule as roadmap snapshots); do not
delete them and do not write new ones. The design-docs skill generates the
live pair from the actual code; at tag time the release skill spawns
background agents to regenerate them and refresh the user guide and README.
Since 0.24.11 `doc-verify --strict` reports `STALE` when the live pair's
`git_hash` predates the latest tag or the tag has no freeze note, so the
next release blocks until that regeneration PR lands.
`worklog triggers release` is the opt-in/out: what's
listed gets synced at release, what isn't doesn't. `release.sync_docs` is
the legacy fallback.

These are the documents that cite code by file and line, which is why 0.21.0
added a check for it — see below.

## Document provenance and citation checking

*(0.21.0)* A generated document that cites code as `<path> — <symbol>(),
lines N–M` is making a claim about a specific tree. Before 0.21.0 nothing
checked it, and a hand audit of the 0.20.0 design docs found **12 of 26 line
citations wrong**: each written by an agent that had the file open and copied
the previous edition's numbers forward. One wrong claim was introduced while
hand-fixing another — correcting citations by hand without a check relocates
the error instead of removing it.

Two fields make the check possible:

| Field | Meaning |
|---|---|
| `git_hash` | The commit the document was **written against**. Stamped at authoring time on plans, status reports, ADRs, `docs/roadmap.md` and its snapshots, and once per build on the publish manifest. At generation time that is the commit *before* the one the document lands in — a commit cannot know its own sha. |
| `merged_in` | The merge commit that brought a frozen document to the default branch. Filled in after the fact by `worklog provenance-backfill`. |

Neither is required. `merged_in` cannot be — a document on a branch has not
merged, so requiring it would reject the commit that creates any plan — and
`git_hash` is not, because documents written before 0.21.0 cannot be honestly
stamped, and backfilling a guessed commit is the exact error this exists to
prevent.

[`worklog doc-verify`](cli-reference.md#doc-verify) then resolves every
citation at that commit. It separates a **fabricated** citation (wrong
already in the tree the author had open — a defect) from **drift** (right
when written, the code moved since — expected in a frozen document, not a
defect), which nothing could tell apart before. It runs warn-level in
`pre-commit`, `--strict` at release, and — the placement that actually
prevents the bug — inside the design-docs skill, before an agent may report a
regeneration complete. That is the moment the error is made and the only
moment fixing it is free.

Expect findings on your existing documents, and expect most of them not to be
yours to fix: anything written before 0.21.0 reports `unstamped`, and
fabrications inside frozen files stay frozen. Fix them in live documents;
name them in prose for frozen ones.

`doc-verify` **never falls back to HEAD** — that fallback is the wrong-tree
assumption that caused the problem. ADR-0008 records the consequence: the
whole mechanism depends on this repository using merge commits, because under
squash-merge the authoring commit never reaches the default branch and `git
show <sha>:<path>` fails in a fresh clone. At that point the verifier reports
`unresolvable` and refuses, rather than degrading to a check it can pass.

## Information architecture & content model

Storage is organized by how docs are produced; **navigation is a generated
reader plane on top** (plugin 0.13.0, plan
`docs/plans/2026-07-22-ia-content-model.md`). Paths under `docs/` do not
move. What is added:

| Idea | Meaning |
|---|---|
| `wiki_key` | Stable logical identity for a doc (the same key the publish ledger uses). Path, title, and wiki page name can change; the key does not. |
| `truth_state` | What kind of truth the page is for a reader: `current`, `snapshot`, `superseded`, or `archived`. Orthogonal to lifecycle `status` on ADRs/plans. |
| Doc types | Unified frontmatter via `schema/doc.schema.json` — plans, roadmap, snapshots, status, design, ADR, guide, and related types share required fields (`wiki_key`, `doc_type`, `truth_state`, …). Work items use a separate entity schema. |
| Sidecars | Frozen docs are never rewritten to add metadata. `ia-normalize` writes `docs/.index/<wiki_key>.yml` sidecars instead. Live docs (`roadmap.md`, `current_*` designs) may get in-place frontmatter. |
| Reader plane | `worklog ia-render` generates Home, Sidebar, and indexes (Decisions, Releases, Status archive, Traceability) under `docs/.index/rendered/`, plus `publish-manifest.json`. |
| Artifact pages | `ia-render` also generates one page per **ticket** (`Ticket-<ULID>`), **release** (`Release-<tag>`), and **PR** (`PR-<num>`) — hierarchy, subtasks/progress, linked PRs, and release for tickets; a graph-derived Change Log and Release Tree for releases; linked tickets and related release for PRs. All derived from existing graph edges at render time, no new stored fields. Preview a ticket page with `worklog ia-ticket <ULID>` (plan `docs/plans/2026-07-24-artifact-pages.md`). PR pages carry real state — files changed, review decision, CI rollup, merge time — once `worklog pr-sync <N>` has fetched it into `docs/.index/pr/<N>.yml`; a PR never synced renders as `not tracked`. Fetch writes a committed file, render only reads it, which is what keeps `ia-render --check` byte-deterministic. |
| Traceability | `worklog ia-graph` builds a typed-edge graph; `link-pr` records PR/commit edges; `trace-check` reports closed items missing plan/ticket/PR links (warn by default, `--strict` pre-release) — scoped to closed items carrying a milestone, with `kind:ops` exempt outright and `unplanned` exempt from the plan check only. Upgrading to 0.20.0 makes that count drop sharply (401 → 16 here) because the scope is finally applied; no edges were removed. `worklog find` searches the inventory and graph — by text, `--type`, `--truth`, a node's `--links`, or every `--edge` of one type. |
| Provenance | Documents carry `git_hash` (the tree they were written against) and, once landed, `merged_in` (the merge that carried them, stamped by `worklog provenance-backfill`). `worklog doc-verify` resolves their code citations at that commit — never at HEAD. See [Document provenance](#document-provenance-and-citation-checking). |

Day-to-day: after plan-capture or a release doc set change, run
`bin/wiki-ticket/worklog ia-index` (normalize → inventory → render). Wiki publish
reads the **publish manifest**, not a hand-curated page list: each entry
has `source`, `page_name`, and either publish-as-is or doc-plus-banner
(banners are applied at publish time so frozen sources stay frozen). For
GitHub Wiki, frontmatter is stripped in the wiki copy only.

```bash
bin/wiki-ticket/worklog ia-index                 # refresh inventory + Home/Sidebar/indexes
bin/wiki-ticket/worklog ia-graph                 # rebuild traceability graph
bin/wiki-ticket/worklog link-pr <ulid> --pr 104  # attach code evidence
bin/wiki-ticket/worklog pr-sync 104              # fetch live PR state into the sidecar
bin/wiki-ticket/worklog ia-ticket <ulid>         # preview a generated ticket page
bin/wiki-ticket/worklog find watermark           # search the inventory and graph
bin/wiki-ticket/worklog trace-check              # unlinked-evidence report
bin/wiki-ticket/worklog doc-verify               # check citations at each doc's own commit
bin/wiki-ticket/worklog provenance-backfill      # stamp merged_in on frozen docs that landed
```

Full command flags: [CLI Reference](cli-reference.md#information-architecture-ia-commands).

## System-agnostic edges: your tracker, your wiki

`.work/config.yml` names your team's systems:

```yaml
ticketing:
  system: github               # github | gitlab | jira | ado | linear | codecatalyst | other | none
wiki:
  system: github-wiki          # github-wiki | gitlab-wiki | ado-wiki | confluence | other | none
```

The core never branches on these names. Publishing and syncing are done by
**skills** — instructions the AI agent follows using whatever tooling is
available for the configured system: `gh` and git for GitHub, a Confluence
MCP server or CLI for Confluence, the ADO CLI for Azure DevOps, and so on.
If the tooling isn't installed, the agent researches it at runtime and, when
a step needs a human (e.g. creating a GitHub wiki's first page in the web
UI), it says so. The wiki-publish skill keeps a ledger in
`.work/published.jsonl` so republishing updates pages instead of duplicating
them. When `docs/.index/publish-manifest.json` exists (from `ia-render`),
that file **is** the publish set — including generated Home/Sidebar,
indexes, and the per-ticket/release/PR artifact pages — and ledger skip
uses `render_hash` so a frozen page can still
republish when only its banner changed.

**Correction to what this guide said at 0.20.0:** a banner change does *not*
invalidate every frozen page at once. A page's `render_hash` moves only when
that page's **own** banner text changes, so the 0.20.0 plan-banner fix
republished 18 pages here, not the whole site. If you upgraded and saw a
small publish, nothing failed.

*(0.25.3)* Some pages belong to the people who write them on the wiki, such as a
Home page. Name their wiki keys, and `wiki-plan` never offers the generated page:

```yaml
wiki:
  system: github-wiki
  hand_written: [home, roadmap]
```

`wiki-plan` warns about a key that names no page. When it cannot read this
setting, it stops and prints no plan, because a guess could replace the page.

Since 0.21.0 both hashes in the manifest are taken **below the front
matter**. Publishing strips front matter for Gollum-style wikis, so two files
differing only there produce byte-identical pages; hashing the whole file
moved `render_hash` anyway and tripped the frozen-source guard on every
metadata stamp — the normalizer writing `wiki_key`, an ADR status flip, a
`provenance-backfill`. The guard now means **the prose changed**, which is
what it was always protecting. That is why stamping 73 documents with
provenance moved the republish backlog by two pages instead of by 89. The
publisher copies `source_hash` and `render_hash` from the manifest rather
than hashing files itself, so it cannot hash the wrong thing.

Per-system guidance (GitHub,
GitLab, ADO, Confluence) lives in the wiki-publish skill itself; the ledger
shape is identical everywhere — only how each system fills
`url`/`rev`/`page_id` differs. Missing tooling degrades to local-only; it
never fails a command.

## CI wiring

`worklog init` writes one CI file for the host it detects from the origin
remote (#413). The steps are the same everywhere: the pre-commit hook with
`WORKLOG_SKIP_BRANCH_GUARD=1` (trailing newline, event schema, roadmap
freshness), the commit-message hook over the PR's non-merge commits, and
nothing else, because an installed project has no Worklog test suite. The
tracker adapter (`ticketing.system`) and the CI host are separate axes: an
Azure DevOps repo can track tickets on GitHub, and the reverse.

| Origin host | File written |
|---|---|
| `github.com` (and any host not listed) | `.github/workflows/worklog.yml` |
| `dev.azure.com`, `*.visualstudio.com` | `azure-pipelines.yml` |

An existing file is never overwritten. `worklog uninstall` removes the one
it wrote. Another forge (GitLab, Bitbucket, CodeCommit, Cloud Source
Repositories) copies the closest template by hand; the table below is the
translation.

| Concept | GitHub Actions (`worklog.yml`) | Azure Pipelines (`azure-pipelines.yml`) |
|---|---|---|
| Trigger | `on: [push, pull_request]` | `trigger:` + `pr:` with `branches: include: ['*']` |
| Runner | `runs-on: ubuntu-latest` | `pool: vmImage: ubuntu-latest` |
| Full history | `actions/checkout@v4` with `fetch-depth: 0` | `checkout: self` with `fetchDepth: 0` |
| Shell step | `run:` | `script:` (`displayName:` is the step name) |
| PR-only step | `if: github.event_name == 'pull_request'` | `condition: eq(variables['Build.Reason'], 'PullRequest')` |
| PR base ref | `${{ github.event.pull_request.base.sha }}` | `origin/${SYSTEM_PULLREQUEST_TARGETBRANCH#refs/heads/}` |
| Secret in env | `env: X: ${{ secrets.X }}` | `env: X: $(X)` from a variable group or pipeline secret |
| Failure propagation | non-zero exit fails the step | same; `set -e` is on by default in `script:` |

The Azure template is verified live in a consuming Azure DevOps project,
not in this repository's CI (this repository ships no ADO adapter). The
bot jobs (`worklog-compact`, `worklog-derived-docs`) are GitHub-only
today; an ADO deployment that wants roadmap regeneration runs
`worklog roadmap-render`, `ia-inventory`, and `ia-manifest` from a pipeline
on the default branch and lands the result through a PR.

## Sync in depth

Ticket sync (`bin/wiki-ticket/worklog sync`) runs through a typed adapter contract. The
dispatcher (`bin/wiki-ticket/sync_dispatch.py`) owns every invariant — scope, change
detection (the canonical hash *and* the ticket the item last pushed to),
one-owner-per-ticket, create-vs-update, idempotency markers, echo suppression
on pull, conflict detection — and a per-system adapter is a generated dumb
translator that just maps canonical JSON to the platform's API and back.
`worklog adapter check` gates any adapter: nothing activates until it
validates green against the contract, and a missing adapter means the
dispatcher runs local-only (a mode, not an error). Every run ends with the
drift report — counts plus anything a human should see (conflicts,
unsupported fields, deferred items). That report is the sync's voice; read
it. Conflicts it detects are resolved with
`bin/wiki-ticket/worklog resolve <item> --field <f> --take local|remote`.

`--push-only` still does not ingest remote title/body edits, but it does
observe the tracker for two gaps a log-as-source-of-truth run otherwise
cannot see (#385):

- **Unmarked remotes** (no worklog marker) print as their own block.
  Absorb one with `bin/wiki-ticket/worklog adopt --system github --key N`. Never
  `gh issue create` or `gh issue edit` on a worklog-managed tracker —
  child worktrees add via `worklog` or they file nothing.
- **Closed on remote, still open in the log.** Sync closes the log item
  and does not push the open state back. `--dry-run` names
  `worklog close <id>` instead of writing. When that close fails, the report
  names it, and every later sync tries it again (0.25.3).
- **Ticket exists, clone has no link memory** (#412). The same listing is
  kept as a marker-to-key map, so a fresh clone updates the ticket that
  carries the item's marker and records the missing link event instead of
  filing a duplicate. `worklog sync --explain <ULID>` prints which source
  answered and changes nothing.
- **Two tickets for one item** (0.25.2). Two sync runs at the same moment can
  still both create a ticket. A run that created one lists the tracker again
  before it ends, names each ticket of the item, and proposes which to keep.
  It closes nothing. Later reports repeat the duplicate until somebody runs
  `worklog dedupe --collapse-agreed`. When some of the tickets are open and
  some are closed, that command leaves them alone, and you close the extra
  ticket in the tracker by hand. When the check was not possible, the
  report says `duplicates could not be checked` and why.

One thing does not go in the drift report: a ticket claimed by more than one
item. Sync refuses to push *those* items (corruption needs both of them
pushed), finishes the rest of the run, prints the claimants and the repair as
its own block, and **exits non-zero** — under `--dry-run` too. The repair
ends with `worklog sync --keys <key>`, because unlinking the impostor does not
by itself make the surviving owner dirty enough to re-push over the damage.
See the [CLI Reference](cli-reference.md#unlink).

Remote ticket **bodies** are composed from the local source via
`bin/wiki-ticket/worklog ticket-body <ulid>` (issue-description skill): summary,
epic/plan context, milestone, and traceability edges. Enrich items with
`worklog update --body "…"` and `worklog link-pr` rather than editing only
the remote description.

### Let CI own ticket sync

Two checkouts that both sync by hand can both observe a ticket's absence
and both create it (#412). The marker probe closes the common case; the
structural answer is one syncer. Set `ticketing.sync_owner: ci` in
`.work/config.yml` and the `worklog-compact` job becomes that syncer:
after every merge to `main` it runs `worklog sync --push-only --force` with
the `WORKLOG_BOT_PAT` secret, records the link events, and lands them
through the compaction PR (#190). The `worklog-derived-docs` job runs
the same sync on demand and when a release is published, and lands its
link events through the derived-docs PR. A manual
`worklog sync` that would push is refused unless you pass `--force`
(`--report`, `--explain`, and `--pull-only` still work), and
`session-doctor` reminds you at session start. Add
`ticketing.ci_dedupe_check: true` and every PR also runs
`worklog dedupe --dry-run --check`, which fails on an agreed duplicate
group. This repository keeps the default, `sync_owner: human`; a deployment
with several agent checkouts is the case that opts in.

## The classifier (off by default)

The default path for keeping work tracked is inline: when trackable work
surfaces in conversation, the agent proposes an item as part of its normal
response and creates it only on your assent — with `kind:triage` and the
open question stated when unsure. For teams where work keeps escaping the
log anyway, a flag-gated classifier (`classifier:` in `.work/config.yml`)
can sweep conversations: it is propose-only, staging suggestions to
`.work/suggestions.jsonl` (gitignored, never the event log). A suggestion
becomes real only when promoted — `bin/wiki-ticket/worklog promote <suggestion-id>`
creates exactly one item and marks the suggestion consumed.

## Upgrading from 0.25.3

0.25.4 fixes three ways the work log could lose or reopen an open conflict when
branches and compactions mix, and adds
[summarize-archive](cli-reference.md#summarize-archive). Updating the plugin on
your machine is not enough, because compaction runs from the copy in each
repository.

1. Update the plugin on every machine.
2. In each repository, run `/worklog:init` and commit what it changes.
3. Merge that commit to `main`. From then on, `main` and its CI compact with
   0.25.4.
4. Merge `main` into each open branch, so that it gets the new copy too.
5. Pull `main` in every other clone and worktree.

Then check these points:

- **Do not run `summarize-archive` before all five steps are done everywhere.**
  Version 0.25.3 and older cannot see the entries it moves. If somebody then
  changes such an item and an older version compacts the log, every field that the
  change did not set is lost: the title, body, kind, level, status, parent, and
  the rest. Upgrading later does not bring them back. Versions after 0.25.4 stop
  until you confirm this with `--every-copy-upgraded`.
- **If that happened, part of the item can be repaired.** The full entry is still
  in `.work/archive-summary.md`. Copy the values from there. `worklog update` sets
  the title, body, kind, priority, milestone, labels, and dependencies again, and
  `worklog close` sets the status to done. No command sets the parent or the level
  of an existing item. Do not edit the log files by hand to add them.
- **The conflict fixes need the new version on both sides.** When one of two
  compactions comes from an older version, the merge can still drop a conflict.
- **Commit the archive and its summary together.** Commit any compaction before
  you run `summarize-archive`, and always run the `git add -f` line that it prints.
  The pre-commit hook refuses most commits that leave the summary out, but not
  all: it passes when the last commit has an empty archive and the new one is
  empty too.

If you come from 0.25.2 or earlier, also follow steps 4 and 5 and the points in
the next section.

## Upgrading from 0.25.2

0.25.3 fixes a bug that could lose work: when `main` compacted its log twice
before a branch merged, the branch's change to an open item could disappear.
Every version since 0.19 has the bug. The fix works only where the new code
runs, and compaction runs from the copy in each repository. Updating the plugin
on your machine is not enough.

1. Update the plugin on every machine.
2. In each repository, run `/worklog:init` and commit what it changes.
3. Merge that commit to `main`. From then on, `main` and its CI compact with
   0.25.3.
4. Take each branch that changed the work log before step 3, and merge `main`
   into it on your machine before it lands. The merge hook runs the check. To run
   it by hand:

   ```bash
   git merge --no-commit main
   python3 bin/wiki-ticket/compact.py --merge-check
   ```

   If the check reports a problem, run `bin/wiki-ticket/worklog merge-rescue`
   while the merge is still open. If that refuses, take `main`'s `.work` logs,
   repeat the branch's changes with `worklog`, and commit.
5. To look for a change that was lost before the upgrade, read
   `git log -p -- .work/todo.jsonl`. Look for a branch's `update` or `close` line
   whose value `worklog show` does not show, and that no later line replaced.
   Repeat the change with `worklog`.

Then check these points:

- **Do not mix versions.** An older version can show an open conflict twice, and
  it records no close result, which keeps `worklog audit` from finishing.
- **Start an audit after the upgrade.** Pass `--since` with a date after every
  machine and repository has 0.25.3.
- **`worklog ingest --set status=done` no longer closes an item by hand.** Use
  `worklog close`. A script that needs the old behavior passes `--allow-done`.
- **`archive.jsonl` may hold more lines.** Compaction now keeps every snapshot of
  a closed item, because a branch may still need an older one.

## Upgrading from 0.25.1

If you come from 0.25.1 or earlier, first follow the numbered steps in
[Upgrading from 0.25.2](#upgrading-from-0252). They include `/worklog:init`, and
you run it once. Then check the points there and these:

- **`handoff.sponsors` is new, and it is your choice.** With no sponsors
  named, the new refusals are for stale or failing results: a check on an item
  with acceptance criteria, or a check or verdict on a parent's subtask. Work
  that has no checkpoints closes as before.
- **Naming a sponsor makes closing stricter, for open work too.** An open item
  that has acceptance criteria then needs a checkpoint with evidence before it
  closes. A parent needs evidence and an independent verdict on every finished
  subtask. A parent whose subtasks never had checkpoints needs the sponsor:
  `worklog --actor <sponsor> close <ulid> --force`. Run
  `worklog readiness <ulid>` on each open parent first to see what is missing.
- **With no sponsor named, nobody is the sponsor.** Approvals then read
  `not the sponsor` in `worklog show`. In a Resume here conflict the tracker's
  text no longer wins by itself, and the worker may take either side.
- **Parents closed before the upgrade stay closed.** Where sponsors are named,
  `readiness` shows `no sponsor's approval` for them. Nothing needs to be done.
- **Replace the compaction workflow.** `/worklog:init` does not overwrite
  `.github/workflows/worklog-compact.yml`. To get the 0.25.2 version, delete
  that file, run `/worklog:init` again, and commit. Redo any edits you made to
  it. Until you do, ignore a note from init that says compaction is only nightly
  and by hand. The old workflow does not read `triggers.pr-merge`, and it
  compacts on every merge.
- **Check `triggers.pr-merge`.** With the new workflow, a merge compacts only
  when that list in `.work/config.yml` has `compact`. Init prints a note when it
  is missing. A config with no `pr-merge` key needs no change.
- **Expect one more roadmap change from compaction.** The first compaction of
  an older log re-renders `docs/roadmap.md` once. After that, compaction leaves
  it alone unless CI owns ticket sync.

## Where to next

- [CLI Reference](cli-reference.md) — every `worklog` subcommand, the git
  hooks, and the invariants.
- [Plugin Guide](plugin-guide.md) — installing the Claude Code plugin,
  `/worklog:init`, the skills and hooks.
- `docs/worklog-spec.md` — the full specification, if you want the why
  behind every design decision.
