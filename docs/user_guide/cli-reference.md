---
doc_type: guide
slug: cli-reference
title: WikiTicket SDD — CLI Reference
truth_state: current
wiki_key: cli-reference
---
# WikiTicket SDD — CLI Reference

Complete reference for `bin/wiki-ticket/worklog`. For concepts and workflows, start with
the [User Guide](user-guide.md); for the Claude Code plugin, see the
[Plugin Guide](plugin-guide.md).

## Global flags

| Flag | Meaning |
|---|---|
| `--actor <name>` | Who caused the event (defaults to `$USER`). Recorded on every event; goes **before** the subcommand: `bin/wiki-ticket/worklog --actor alice update …` |
| `--version` | Print the CLI version and exit |

## Item ids

Every command that names an existing item — `update`, `close`, `link`,
`unlink`, `reopen`, `resolve`, `show`, `checkpoint`, `smoke`, `review`,
`readiness` — accepts either the full 26-char ULID or any
**unambiguous prefix**, such as the short id `list` and `show` print. The
prefix is resolved to the real item before anything is written: an ambiguous
prefix is refused and the matching ids are named
(`worklog: 01KY is ambiguous — matches …`), and a prefix that matches nothing
is refused (`worklog: no item matching …`) with no event appended.

The machine-facing `ingest` and `conflict` subcommands still take the full
ULID — the sync dispatcher passes ids it already resolved.

## Subcommands

### add

Create a work item. Prints the new item's ULID.

```bash
bin/wiki-ticket/worklog add "Extract auth middleware" --level task --kind feature \
    --milestone v0.7.0 --priority P1 --parent 01J8WZZ100 --labels backend,auth
```

| Flag | Values | Default |
|---|---|---|
| `<title>` | positional, required | — |
| `--level` | `epic` `story` `task` `subtask` | `task` |
| `--kind` | `feature` `bug` `ops` `triage` | omitted — the item folds to `triage` |
| `--milestone <m>` | free string (e.g. `v0.7.0`) | none |
| `--type` | **deprecated** alias for `--level`/`--kind` | — |
| `--priority` | `P0` `P1` `P2` `P3` | `P2` |
| `--parent <ulid>` | parent item (bugs may float free of any epic) | none |
| `--plan <path>` | plan doc that produced it | none |
| `--labels a,b` | comma-separated | none |
| `--body <text>` | description a junior dev/PM can read: what and why, no ULIDs (spec §13.4) | none |
| `--unplanned` | flag; requires `--discovered-during` | — |
| `--discovered-during <ulid>` | what the unplanned work interrupted | — |
| `--depends-on a,b` | comma-separated ULIDs that block this item | none |

Plus one flag per **enabled optional field** — by default `--estimate`,
`--owner`, `--risk`, `--acceptance-criteria`. See
[fields](#fields) for the catalog and how to switch them on and off; a
disabled field has no flag at all.

`--depends-on` is scheduling, not hierarchy — use `--parent` for the tree. The
roadmap renders these in its **Blocked by** column and counts the item as
blocked. ULID shape is validated but existence is not: an append-only log has
to stay writable when the blocker is filed a minute later. An item may not
depend on itself.

A `#123` in the **title** prints a warning (never a refusal): the item's own
ticket number is minted by the tracker at the next sync, so a number typed
into the title is either a reference to some *other* ticket or a guess that
will be wrong. Cite the ULID if you meant this item. `plan-capture` warns the
same way on task titles.

Taxonomy rules are checked at write time
(see [the work taxonomy](user-guide.md#the-work-taxonomy)):

- Omitting `--kind` is deliberate: the fold classifies the item `triage` —
  it never silently becomes `feature`.
- `--level epic --kind bug` (or `triage`) fails:
  `worklog: an epic cannot be kind:bug — epics are feature or ops (taxonomy §2.2)`
- `--level epic --milestone …` fails:
  `worklog: milestone lives on leaves; epic milestones are derived (taxonomy §2.5)`
- `--unplanned` without `--discovered-during` fails:
  `worklog: --unplanned requires --discovered-during (section 5.4)`
- `--type` still works — it maps to the same (`level`, `kind`) pair the fold
  applies to old events (`bug` → `task`/`bug`, the rest → `feature`) and
  prints on stderr: `worklog: --type is deprecated; use --level/--kind`.
  See [the migration note](../migrations/0001-type-split.md).

### update

Change status, priority, title, kind, milestone, body, estimate, labels, or
dependencies on an open item.

```bash
bin/wiki-ticket/worklog update 01J8X0M2QQ --status in_progress --kind bug --add-label urgent
bin/wiki-ticket/worklog update 01J8X0M2QQ --body "What and why a junior dev/PM can read"
```

| Flag | Values |
|---|---|
| `<item>` | positional ULID or unambiguous prefix, required |
| `--status` | `todo` `in_progress` `blocked` |
| `--priority` | `P0`–`P3` |
| `--title` | new title |
| `--kind` | `feature` `bug` `ops` `triage` |
| `--milestone <m>` | free string |
| `--body` | human-readable description (what/why; no ULIDs — spec §13.4) |
| `--add-label a,b` / `--del-label a,b` | comma-separated |
| `--add-depends-on a,b` / `--del-depends-on a,b` | comma-separated ULIDs |

`update` carries the same optional-field flags as `add` — by default
`--estimate`, `--owner`, `--risk`, `--acceptance-criteria` (see
[fields](#fields)).

Dependencies take the same add/remove shape as labels rather than whole-field
replacement, and for the same reason: the fold treats both as set-valued, so
two branches that each add a blocker both survive a union merge.

At least one change flag is required. `--kind`/`--milestone` are validated
against the item's current level with the same taxonomy rules (and error
messages) as `add` — you cannot update an epic to `kind:bug` or put a
milestone on it. `--status` on a closed item is refused — it would leave
the stale resolution behind; use `reopen`. `--body` is the durable prose
source that `ticket-body` and ticket-sync push to the remote tracker.

### close

Close an item as done or cancelled.

```bash
bin/wiki-ticket/worklog close 01J8X0M2QQ --status done --resolution "merged in PR #7"
```

`--status` is `done` (default) or `cancelled`; `--resolution` is optional
free text. Closing is just an event — nothing moves files at runtime.

A parent whose children (or deeper descendants) are still open is refused:
the command writes nothing and lists each open descendant's id, status, and
title. Close or cancel them first, or pass `--force` to close the parent
anyway — the children stay open and keep their parent link.

*(0.25.2, HH-S-028)* A parent also closes only on current evidence. The close
is refused, and each subtask in the way is named, when a finished subtask has:

- a verdict for another revision than its latest checkpoint's, or checks that
  all ran on another revision (`stale`), or
- a failing check, or a verdict that does not accept the work. `accept`,
  `accepted`, `approve`, `approved`, and the words that pass a check (`pass`,
  `passed`, `green`, `ok`, `success`) accept it, in any letter case. Any other
  word, such as `LGTM`, does not.

When `.work/config.yml` names `handoff.sponsors`, two more rules apply. A
finished subtask with no verdict, no evidence, or only its holder's own
verdict is refused too. And the sponsor makes the close:

```bash
bin/wiki-ticket/worklog --actor rick close 01J8X0M2QQ --approve
```

The close records the sponsor's name, the time, and the revision approved for
each subtask under `close_approval`. `--force` past a problem is also the
sponsor's, and is recorded under `close_forced` with what it passed over.
Canceled subtasks need no evidence, canceling a parent needs no approval,
and a repository with no sponsors and no checkpoints closes parents as before.
The one difference there is that `--force` past an open child or a stale
subtask now also records `close_forced`, and so does canceling a parent past
open children. Where sponsors are named, a forced close without `--approve`
also lists `no sponsor's approval`, and a parent that is ready is approved, not
forced. A check that ran only on an older revision does not refuse the close
while others passed on the current one; `readiness` names it. One log event has
a fixed size, so for a large parent the record lists what fits and counts the
rest under `more`. The record leaves less room for the rest of the event: keep
a parent's `--resolution` under about 3,000 bytes, or the close is refused as
too large.

*(0.25.2, Q-005)* An item that is not a parent needs evidence too when it has
acceptance criteria. The close is refused while a check failed on the revision
of its latest checkpoint, or while every check ran on another revision. A check
that ran only on an older revision does not refuse the close when others passed
on the current one. Where sponsors are named, no evidence at all is refused as
well. `--force` is then the sponsor's and is
recorded under `close_forced`. Canceling the item needs no evidence. Record the
evidence first:

```bash
bin/wiki-ticket/worklog checkpoint 01J8X0M2R2 ... --evidence-check pytest \
    --evidence-revision <sha> --evidence-result pass
```

The log trusts the actor name it is given, and the files under `.work/` can be
written by anyone who can write the repository. The approval is therefore a
rule that people and agents follow, not a lock: agents must not pass a
sponsor's name or `--approve`. The same holds for `--from-tracker`, which only
`sync` passes: `close` checks it against `.work/sync-state.json`, and anyone who
can write that file can get past the check.

`sync` still mirrors a parent that was closed in the tracker. Its report names
each subtask that was not ready, and how to undo the close. `combine` reports a
parent that a worker's log closed in the same way. A status conflict on a
parent, or on an item that lacks the evidence it needs, cannot be resolved to
`done`: resolve it to an open status, then close the item. `ingest` leaves the
status of such an item as it is instead of setting it to `done`, says so, and
still applies the other fields. A parent canceled here
stays canceled when its ticket is closed as done. `readiness` lists what a
closed parent passed over when no sponsor approved or forced its close. A parent
closed before 0.25.2 has no record, so where sponsors are named it shows
`no sponsor's approval`; nothing needs to be done about it. The check reads the
sponsors named now, so removing a sponsor also shows it for the parents that
person closed. When a subtask is
added, dropped, or changed after a sponsor's close, it says `the subtasks
changed after the close` and lists every problem there is now.

### review

What a reviewer reads before giving a verdict (HH-S-019): each check with its
result and revision, and the verdict that covers the revision under review.
A check is `current` when it passed on that revision, `failing` when it ran
there and did not pass, and `stale` when it ran on another. It changes nothing.

```bash
bin/wiki-ticket/worklog review 01J8X0M2QQ --revision a41c0d2
```

```
01J8X0M2QQ4T7N0B6V5C3D2E1F  Combine the workers' changes
Revision under review: a41c0d2011111111111111111111111111111111
Evidence: no evidence for a41c0d20
  pytest: pass at 8996527e, stale
Verdict: pass by bea at 8996527e; a41c0d20 not reviewed
```

`--revision` takes the full commit id or its first 7 or more characters, and
defaults to the latest checkpoint's revision. A verdict counts only for the
revision it names. When the person who held the work also recorded a verdict,
the independent one is shown, with a note when the holder later recorded
another result. A verdict given by the person who held the work at the time is
marked as not a review (C-002). When the holder typed in somebody else's
verdict, it counts and the line says so: `recorded by ada, who held the work`.
`inferred from an older checkpoint` means the log did not record the holder
then, and the last claim or the owner was used. `nobody is recorded as holding
the work` means the log cannot show that the reviewer did not do it.

### readiness

Every subtask before a parent's close (HH-S-020): its state, its verdict with
the revision that verdict covers, and whether its evidence is current. It
changes nothing.

```bash
bin/wiki-ticket/worklog readiness 01J8X0M2QQ
```

```
01J8X0M2QQ4T7N0B6V5C3D2E1F  Ship the resume check
2 subtasks
  01J8X0M2R1...  Write the check
    State: done
    Verdict: pass by bea at a41c0d20
    Evidence: current at a41c0d20
  01J8X0M2R2...  Document it
    State: in progress
    Verdict: no verdict
    Evidence: none
Close: refused
  01J8X0M2R2...  Document it: open (in progress)
```

A subtask that has its own subtasks and no checkpoint is judged by them.
Verdicts are marked as in `review`, and the second line counts the ones the
holder recorded for a reviewer. A check that ran only on an older revision is
named, as in `partial at a41c0d20; lint at 8996527e, stale`. A canceled
subtask needs no verdict.

### audit

*(0.25.3)* Whether each close cites evidence for the revision it covers. It
changes nothing.

```bash
bin/wiki-ticket/worklog audit --since 2026-12-23 --first 20
```

```
Audit of closes: 3 counted on 3 tickets, target 20 tickets
pass: 01J8X0M2R1...  Write the check
  closed 2026-12-23, revision a41c0d20...
  pass by bea at a41c0d20
fail: 01J8X0M2R2...  Document it
  closed 2026-12-24, revision a41c0d20..., no longer done
  no verdict
pass: 01J8X0M2QQ...  Ship the resume check
  closed 2026-12-26
  approved by the sponsor rick at 2026-12-26T15:02:11Z
Not counted:
  01J8X0M2R3...  Tidy the changelog: no acceptance criteria
Result: failed, 1 of 3 closes failed
```

It takes the first `N` tickets closed as done since the start that have
acceptance criteria or subtasks, and judges every close of those tickets. A task passes when every check passed
on its latest checkpoint's revision and somebody who did not do the work
accepted that revision, so the log must also show who held the work (an owner or
a claim). A parent passes when a sponsor approved the close and its subtasks are
still as the sponsor approved them. A forced close fails.

Any later difference in the subtasks fails the parent's earlier close, even when
the parent was reopened first. A subtask that you add to a closed parent is such
a difference. After branches merge or the log is compacted, the
log cannot always show which came first. Start a new audit after you reopen a
parent and change its subtasks.

`worklog` judges each close when it happens and records the result on the item.
Evidence added later does not repair a close, a reopened close still counts, and
compaction keeps the result. Closing an item that is already done is not a new
close. A ticket closed twice is judged twice and counts once toward the target, even
when its second close comes after the last ticket counted. A change to the list of
sponsors does not change an earlier result.

`Not counted` names the closes with no acceptance criteria, up to the last
ticket counted. `Not judged` says how many closes of other tickets came later.
Those do not change the result. Closes before `--since` are not mentioned.

A close that `sync` finds in the tracker is judged with the evidence this log has
when `sync` runs, so record the checkpoint and the verdict before you close the
ticket there.

A close with no result cannot pass or fail, so the audit names it and does not
finish. An older `worklog` records none, and neither does a done status set with
`worklog ingest` by hand. `worklog sync` closes the item instead. Start the
audit after such a close with `--since`.

A version before 0.25.3 can also hide a close when it compacts the log. The audit
names every item that such a version compacted, open or done, with the date of
the item's last event at the time. Those before `--since` do not count, and those
past the target still do. Update
every machine before you start an audit: one that compacts later with an older
version keeps the audit from finishing.

`--log PATH` reads another log, and can be repeated.

| Exit code | Meaning |
|---|---|
| 0 | Passed: enough tickets closed, and every counted close passed |
| 1 | A close failed, even when part of a log cannot be read |
| 2 | Bad input, or no close failed and part of a log cannot be read |
| 3 | Not finished: a close has no result or may be hidden, or too few tickets closed |

### reopen

Reopen a closed item: moves it back to `todo` and drops the stale
`resolution` in one event. Prints the full ULID. Refuses items that aren't
closed.

```bash
bin/wiki-ticket/worklog reopen 01J8X0M2QQ
```

### link

Attach an external identity (ticket key, URL) to an item as a link event.
Sync calls this for you; it's here for manual wiring.

```bash
bin/wiki-ticket/worklog link 01J8X0M2QQ --system github --key "owner/repo#412" --url <url>
```

`--system` and `--key` are required; `--url`, `--rev`, `--hash` optional.

**One item per ticket.** `link` refuses a key another item already owns, and
names that item so you can see which one is real:

```
worklog: ado:294 already belongs to 01KYA99TVCGX79HFNHN1DVT7Y6
  ('T1.4 Mike MVP page list') — two items owning one ticket makes every sync
  overwrite it with whichever changed last (github#226).
```

The check ignores status: a *cancelled* owner still counts, because sync pushes
a full update against its key and then closes the ticket — that is how a
duplicate marked a live ticket Done. Re-linking an item to the key it already
owns is fine (that is how you add a `--url` later).

`--force` skips the check. Prefer `unlink` then `link` for a deliberate move:
after `--force` the previous owner still holds the key, so sync will skip both
until you unlink it.

### unlink

Retract a link. Use it when an item was pointed at the wrong ticket — this is
the supported undo for `link`.

```bash
bin/wiki-ticket/worklog unlink 01J8X0M2QQ
```

The item stops owning the ticket, which frees the key for another item. What
happens on the next sync:

| The unlinked item is… | Next sync |
|---|---|
| open | files a **new** ticket for it — it genuinely owns none now |
| closed or cancelled | inert; never pushed, never re-created |

Repairing the log does not repair the tracker. Two things to do by hand:

- the ticket may still carry the `worklog:<ulid>` marker (trackers that merge
  tags rather than overwrite keep both), so remove it there;
- run `bin/wiki-ticket/worklog sync --keys <key>` to push the surviving owner back over the
  damage. Nothing else will: an item's change detection is content-based, and
  the surviving owner's content never changed.

### adopt

Create a local work item from an existing remote ticket that has no
worklog marker, link it, and stamp the ULID marker so the next sync
updates that ticket instead of ignoring it (#385).

```bash
bin/wiki-ticket/worklog adopt --system github --key 93
bin/wiki-ticket/worklog adopt --system github --key 93 --dry-run
```

| Flag | Meaning |
|---|---|
| `--system` | Tracker name; defaults to the configured adapter |
| `--key` | Remote ticket key (GitHub issue number, `FAKE#N`, …) |
| `--dry-run` | Print what would happen; write nothing |

Use this when `sync` reports **unmarked remote tickets**. Do not `gh issue
create` / `gh issue edit` on a worklog-managed tracker — add or update in
the log, then sync. Child worktrees either get a `worklog add` the parent
syncs, or they do not file tracker issues at all.

Refuses a key another item already owns (same rule as `link`).

### ingest

Record a remote-originated change (pull side). The event ID is
deterministic — built from `--system/--key/--rev` — so identical polls
dedupe across clones. Accepts `level`, `kind`, and `milestone` (plus
status, priority, title, …) in `--set FIELD=VALUE`. `--edited-by` names the
tracker account that made the change and becomes the event's actor; without
it the actor is the system. Normally the sync dispatcher runs this, not you.

`--set status=done` on an item that is not done is left out, and the other fields
are written. The command says so and still exits 0, also when nothing is left to
write. Use `worklog close`, which records what the close rests on.
`--allow-done` writes it anyway, except where `worklog close` has checks to make.
`worklog audit` then cannot finish until it
starts after that close.

Sync ingests only from the item's own linked ticket. Another ticket that
carries the item's marker is named in the sync report ("carries the marker
of ... nothing ingested") and nothing from it reaches the log.

```bash
bin/wiki-ticket/worklog ingest 01J8X0M2QQ --system github --key "owner/repo#412" \
    --rev 2026-07-18T16:02:11Z --rev-ts-ms 1789142531000 --set status=in_progress
```

### conflict

Record a sync conflict on a field (the dispatcher emits these when local
and remote both changed). The fold files it under `_conflicts` until a
later write clears it. Flags: `--field`, `--local`, `--remote`,
`--remote-rev`, all required. For a Resume here conflict the dispatcher also
passes who wrote each side and when (`--local-by`, `--local-at`,
`--remote-by`, `--remote-at`), and `--remote-verified` when the tracker
itself reported the editor. Only a verified editor can count as the sponsor
in `resolve`.

Text that looks like a credential is refused with `remove the secret`, by the
same rule as `checkpoint`, and the log stays unchanged. `keep-next` and
`resolve --field resume_here` refuse it too. When a sync finds such text in
the Resume here section of a ticket, it names the ticket without repeating
the text, leaves the ticket and the log alone, and goes on with the other
tickets. Remove the text from the ticket, replace the credential, and sync
again. The check looks for known token shapes and for words such as `token:`
with a value, so it does not catch every credential. Titles and descriptions
written with `add`, `update` or `ingest` are not checked.

### resolve

Resolve the last open conflict on a field:

```bash
bin/wiki-ticket/worklog resolve 01J8X0M2QQ --field status --take local
```

`--take local` re-asserts the local value; `--take remote` accepts the
remote one. Either way it's a normal update event that outsorts the
conflict, so the fold clears it. Open conflicts surface in `worklog list`
(stderr warning), `worklog show`, and the status report.

A Resume here conflict needs `--reason`, and the text not chosen is kept
as a note. The tracker side's author is the editor the tracker reports; when
the tracker reports none, the name on the block's `Resume here (who, when)`
line is shown with `(unverified)`. On GitHub the reported editor is the last
editor of the whole issue body, not necessarily the person who wrote the
Resume here block: an edit anywhere in the body changes it. The tracker text stands over the
worker's only when that reported editor is one of `handoff.sponsors`:

```yaml
handoff:
  sponsors: [RichardHightower, rick]   # every name the sponsor goes by
```

Then `--take local` is refused with `refused: a text the sponsor wrote
stands`. A name marked `(unverified)`, the bare tracker, or any other editor
is not the sponsor, and the worker may take either side. A conflict
recorded before the tracker reported editors is treated as unverified.

List only accounts that a person uses under `handoff.sponsors`. If a worker
or bot syncs with a sponsor's token, the tracker reports the sponsor as the
editor of every change it makes.

A combine conflict (two workers wrote one field in parallel, see `combine`)
is resolved by choosing a value and saying why:

```bash
bin/wiki-ticket/worklog resolve 01J8X0M2QQ --field title --value "Beta" \
    --reason "matches the PRD"
```

A missing or blank reason is refused with `give a reason`, and a missing
`--value` names the values on offer. The write records who chose and why
under `conflict_resolutions` on the item. The sponsor may override a choice
already made with the same command: the actor must be one of
`handoff.sponsors`, a reason is required, and the new entry records the
choice it `overrides` (value, who, when, why), and the `current` value when
an ordinary update had changed the field since. Anyone else is refused and
shown the choice that stands. Only `resolve` closes a combine
conflict: an ordinary update of the field joins it as one more value.

### combine

Bring workers' changes into this log and report them (HH-S-014, HH-S-015).
Each argument is a worker's event log, optionally named:

```bash
bin/wiki-ticket/worklog combine worker-1=../w1/.work/todo.jsonl \
    worker-2=../w2/.work/todo.jsonl
```

Every worker is read before anything is written. A log that is missing,
unreadable, or has no readable line stops the combine with `nothing
combined: cannot read the changes of NAME`. Otherwise each event this log
lacks is appended, and the report names each changed field with its value,
author and time. The order of the files never matters.

Each `update` names, per field, the write it replaced (`base`). Two writes of
one field with the same base and different values are a conflict: the report
lists every value with its author and time, the field keeps the value from
before, and `combine` exits 1. The same value written twice is not a
conflict. Writes with no `base`, including every event written before this
release, and an update racing a close or reopen, stay last-writer-wins.

Late changes (HH-S-017, #117). A change that sorts below this log's
compaction of its item would be dropped by the fold. If the item is still
open, `combine` re-issues it above the compaction with its author, and the
report marks it `(a late change, applied)`. If the item has closed since,
archived or not, the change is not applied: it is held as a decision and
the report says `is closed: a late change is held for a decision`. Decide
it with:

```bash
bin/wiki-ticket/worklog resolve 01J8X0M2QQ --field late:01K... \
    --reason "the rename was right" --apply
```

`--apply` writes the held change onto the closed item; without it the
change stays out. A reason is required either way, and the decision is
kept under `conflict_resolutions` with the change and its author. A held
status change or checkpoint cannot be applied: reopen the item first.
`combine` tells a late change from one this log already compacted by the
log's git history; outside a repository, after a compaction, it combines
nothing and says so. `compact.py --merge-check` now reads the archive's
snapshots too, and `merge-rescue` holds a late change to a closed item the
same way instead of re-applying it.

### wiki-add

Register a document in the wiki publish set used by the wiki-publish skill.

```bash
bin/wiki-ticket/worklog wiki-add docs/plans/2026-07-18-work-taxonomy.md \
    --key work-taxonomy --title "Work taxonomy plan"
```

### wiki-plan

Publish dispatcher: frozen-guard + render-hash skip. Reads
`docs/.index/publish-manifest.json` and the folded ledger; prints JSON
`{publish, skip, frozen_violations}`. Exit 1 on frozen `source_hash`
drift — do not publish. wiki-publish runs this instead of hashing files.

To keep a page that people write on the wiki itself, name its wiki key in
`.work/config.yml`. `wiki-plan` then puts it in `skip` and never offers the
generated page. It warns about a key that names no page. When it cannot read
the setting or the config file, it stops with a message and prints no plan.

```yaml
wiki:
  hand_written: [home, roadmap]
```

```bash
bin/wiki-ticket/worklog wiki-plan
```

`--manifest PATH` overrides the default.

### triggers

Per-event artifact routing from `.work/config.yml`. Prints JSON
`{event, actions}` for one event, or every event as a dict. Skills and
the compaction and derived-docs CI jobs read this instead of hardcoding
when to ticket-sync / wiki-publish / regenerate docs.

Events: `plan-capture`, `pr-open`, `pr-merge`, `release`, `status-report`.
An event key that is present (even as `[]`) is the authority. Missing keys
fall back to defaults, then to the legacy knobs (`release.sync_docs`,
`sync.push_on_capture`, `status.publish`).

```bash
bin/wiki-ticket/worklog triggers pr-merge
bin/wiki-ticket/worklog triggers
```

### wiki-get

Fold the published.jsonl ledger. One key, or every page as a JSON dict.

```bash
bin/wiki-ticket/worklog wiki-get plan/x
```

### list

List open items, sorted by priority. `--all` includes closed ones.

```bash
bin/wiki-ticket/worklog list --all
```

Output: short id, priority, status, external key (or `-`), title. Prints a
warning to stderr if any items carry unresolved sync conflicts.

### checkpoint

Append one checkpoint. Exactly one of `--next-action` or `--blocker`. A
refusal writes nothing, and the status stays as it was.

```bash
bin/wiki-ticket/worklog checkpoint 01J8X0M2 \
    --url https://github.com/org/repo/pull/104 \
    --sha <40-char sha> \
    --baseline-revision <40-char sha> \
    --baseline-command smoke \
    --baseline-result green \
    --next-action "write the fold"
```

A blocker does not require the claim. The ticket status becomes `blocked`.
The command prints the status, the blocker text, its link, and who can clear
it. The claim holder stays as it was.

```bash
bin/wiki-ticket/worklog checkpoint 01J8X0M2 \
    --url https://github.com/org/repo/pull/104 \
    --sha <40-char sha> \
    --baseline-revision <40-char sha> \
    --baseline-command smoke \
    --baseline-result green \
    --blocker "waiting on the board" \
    --blocker-link https://github.com/org/planning-board/issues/430 \
    --cleared-by bea
```

A blocker with no link is refused with `link the authoritative record`. A
next action by someone other than the claim holder is refused with
`claim held by {holder}` and `you may record a blocker instead`. Two next
actions, or none, are refused with `name one next action or one blocker`. A
bare number such as `PR #5` is refused with `give the full link`. A
credential is refused with `remove the secret`.

Each write appends. `checkpoint_history` keeps the earlier record, and
compaction leaves that history in place. `worklog show` names the latest
checkpoint.

| Flag | Required | Meaning |
|---|---|---|
| `<item>` | yes | ULID or unambiguous prefix |
| `--url` | yes | absolute URL of the artifact |
| `--sha` | yes | full revision of the artifact |
| `--baseline-revision` | yes | full revision that last ran the smoke check |
| `--baseline-command` | yes | name of the check under `handoff.checks` |
| `--baseline-result` | yes | `green` or `red` |
| `--baseline-detail` | no | extra text stored on the baseline |
| `--baseline-ran-at` | no | when the baseline ran; defaults to the record time |
| `--next-action` | one of these | the one next action. Repeat the flag and the write is refused |
| `--blocker` | one of these | the one blocker, in place of a next action |
| `--blocker-link` | with `--blocker` | absolute `https://` URL of the authoritative record |
| `--cleared-by` | with `--blocker` | who can clear it |
| `--evidence-check` | no | evidence check name. Repeat with `--evidence-result` and `--evidence-revision`, once per row |
| `--evidence-result` | with the check | result text for that row |
| `--evidence-revision` | with the check | full revision the row ran on |
| `--claim-holder` | with the other claim flags | identity that holds the claim |
| `--claim-reader` | with the other claim flags | identity reading the claim |
| `--claim-match` | with the other claim flags | `true` or `false` |
| `--claim-link` | with the other claim flags | absolute `https://` URL of the claim record |
| `--claim-as-of` | with the other claim flags | when the claim was last brought back. Shown as-is; no maximum age |
| `--gate-name` | no | gate. Repeat with `--gate-link` and `--gate-as-of` |
| `--gate-link` | with the gate | absolute URL of that gate |
| `--gate-as-of` | with the gate | when that gate was last brought back |
| `--gate-state` | no | `pending` or `passed`, once per gate. Omitted: every gate is pending |
| `--gate-revision` | for a passed gate | full revision the gate passed on, once per gate when given |
| `--prereq-id` | no | prerequisite recorded on the checkpoint. Repeat with `--prereq-state` and `--prereq-link` |
| `--prereq-state` | with the id | `done` or `waiting` |
| `--prereq-link` | with the id | absolute URL |
| `--verdict-kind` | no | `verdict` or `approval`. Repeat with `--verdict-by`, `--verdict-result`, and `--verdict-revision` |
| `--verdict-by` | with the kind | who gave it |
| `--verdict-result` | with the kind | result text |
| `--verdict-revision` | with the kind | full revision it covers. Empty covers nothing |

`--factory-spec`, `--factory-revision` and `--factory-stage` record the
workflow stage the work stopped at. `--factory-import NAME=RESOLVED` (repeat
per import) records the version or digest each imported worker or blueprint
resolved to on this run, and `--factory-gate NAME` (repeat) each gate that
applied. On resume, `worklog show --factory-import NAME=RESOLVED` names what
the import resolves to now; a different resolution is shown as not covered by
the recorded evidence, and the next action is not permitted.

A next action that follows a not-permitted read (the latest checkpoint's
`worklog show` said `Next action: not permitted`) is refused with
`the gate says not permitted: record a blocker, or pass --override-gate with a
reason`. `--override-gate REASON` records it anyway and logs who, when and why
on the checkpoint as `gate_override`. A blocker is never gated.

`--baseline-command` is a lookup name. The checkpoint text is never executed
as a shell command. `worklog smoke` resolves the name through
`handoff.checks`.

### delegate

Create subtasks under a parent (HH-S-013). Each `--title` pairs with a
`--holder`. Every child names the parent and its holder and starts with an
empty checkpoint. Holders are checked first: one not in `handoff.workers`
(or, with no list configured, not seen in the log) is refused with
`unknown holder: NAME` and nothing is written.

```bash
bin/wiki-ticket/worklog delegate 01J8X0M2 --title "Fold" --holder ada --title "Render" --holder bea
```

```yaml
# .work/config.yml
handoff:
  workers: [ada, bea, cy, dee]
```

### show

Print one item's full folded state as JSON, including `checkpoint_words`
from the latest checkpoint. The read uses the local log (`todo.jsonl`,
`done.jsonl`, `archive.jsonl`, and `archive-summary.md`). It does not start the adapter, and it
does not change who holds the claim. A checkpoint recorded earlier is shown
unchanged after a tracker round trip and after compaction.

```bash
bin/wiki-ticket/worklog show 01J8X0M2
```

An item with no checkpoint has `checkpoint_words` equal to
`no checkpoint: ask the coordinator`.

When a checkpoint is present, the words name:

- The recorded time and worker, the next action or the blocker, the artifact
  URL and revision, and the baseline result. A blocker is
  `Status: blocked`, the text, the link, and who can clear it.
- Each evidence row against the checkpoint's current revision. A matching
  revision is `current`. Any other revision is `stale`. The words name the
  check, the result, the revision, and the mark. No evidence rows produce
  `no evidence for this revision` and no invented result. Rows are recorded
  with `--evidence-check`, `--evidence-result`, and `--evidence-revision`.
- A claim and each gate, when the checkpoint recorded them. A claim
  held under another identity says `claim mismatch`, both identities, and
  the link to the claim record. A pending gate says `gate pending: {name}`
  and its link. A passed gate says `gate passed: {name} at {revision}` and
  its link; passed on another revision, it adds `{current} not checked`.
  Claim and gates carry `as of` the time they were last
  brought back, with no maximum age. The next action is `permitted` only
  when the baseline is green, every evidence row is current, every
  prerequisite recorded on the checkpoint is done, no gate is pending,
  every passed gate passed on the current revision, and the claim matches. Otherwise it is `not permitted`. A checkpoint with no
  claim, no gate, and no recorded prerequisite keeps the words it already
  had for that part.
- Each verdict and approval with the revision it covers. A passing verdict
  on an older revision says `verdict at` that revision and that the current
  revision is `not reviewed`. The sponsor's approval of the current revision
  says `approved by the sponsor at` that revision. Only a `--verdict-by`
  name listed under `handoff.sponsors` in `.work/config.yml` (any case) is
  the sponsor, and only when a sponsor recorded the checkpoint (the
  `--actor` writing it). A sponsor's name typed by someone else says
  `approval naming <name> at` that revision, `recorded by` that writer, and
  `not verified as the sponsor's`. Anyone else's approval says
  `approval by <name> at` that revision and `not the sponsor`. With no sponsors configured, nobody is the
  sponsor. A verdict with no
  revision says `verdict: revision unknown` and covers nothing. A verdict is
  never shown as the sponsor's approval. A checkpoint with no verdicts keeps
  the words it already had. Rows are recorded with `--verdict-kind`,
  `--verdict-by`, `--verdict-result`, and `--verdict-revision`.
- Each `depends_on` prerequisite, including one closed and later moved to
  the archive. A prerequisite whose status is `done` is named done, and the
  next action is `dependency-ready` when every prerequisite is done. An
  unfinished prerequisite is `waiting on` that item with its link, and the
  next action is `not permitted`. A ticket with no prerequisites keeps the
  checkpoint words it already had.

### smoke

Re-run the recorded smoke check at the baseline revision. `worklog show`
does not run the check.

```bash
bin/wiki-ticket/worklog smoke 01J8X0M2
```

The checkpoint names the check. The command that runs is the argv
`.work/config.yml` defines under `handoff.checks`, in a detached worktree at
that revision. The worktree is removed when the run finishes. The checkpoint
text is never executed as a shell command.

```yaml
# .work/config.yml
handoff:
  checks:
    smoke: pytest -q
```

A pass prints `baseline green` and the revision. A failure prints
`baseline red: stop new work` and the failing check. An unknown name is
refused. A revision that is not already in this clone is refused, and the
command does not fetch. An item with no checkpoint prints
`no checkpoint: ask the coordinator`.

A baseline revision is a full 40 or 64 character hex SHA, in either case.
`worklog checkpoint` and `worklog smoke` use the same rule, so a checkpoint
that is accepted can always be smoked.

Each check has a time limit: `handoff.timeouts.<name>`, then
`handoff.timeout`, then 600 seconds. A check that runs longer is stopped and
reported red with `Timed out`. A failing check prints its exit code and the
last 20 lines of its output.

```yaml
handoff:
  timeout: 300
  timeouts:
    smoke: 900
```

`--record` writes the observed result back as the checkpoint baseline (a new
checkpoint, the earlier one kept). A refusal records nothing. `worklog show`
then says `Baseline source: worklog smoke at <time>.`; a baseline typed with
`worklog checkpoint` says `Baseline source: typed by hand.`

```bash
bin/wiki-ticket/worklog smoke 01J8X0M2 --record
```

### session-check

Name each ticket still in progress that this session changed, and whether the
session recorded a checkpoint on it (FR-032). The session's changes are the
events added to `.work/todo.jsonl` since the commit it started from: `--since`
names it, `--session` reads it from the session registry, and HEAD is the
fallback. Exits 1 when any ticket has no checkpoint.

```bash
bin/wiki-ticket/worklog session-check --session "$SESSION_ID" --record
```

`--record` marks each ticket without a checkpoint. `worklog show` then leads
with `no checkpoint` and names the session end that left it, until the next
checkpoint on the ticket clears the mark. The SessionEnd hook runs this with
`--record`, and the SessionStart doctor names every in-progress ticket still
marked. Running it twice writes one mark.

### fold

Print the full folded state of every item (open and closed) as JSON. The
read-only building block other tooling (like the plan-next skill) consumes.

```bash
bin/wiki-ticket/worklog fold
```

### fields

Print the item field model: the fixed core, then every optional field with
`[on ]`/`[off]` and what it means. Read this before writing a field you
haven't used — the descriptions ship with the tool so two people don't fill
the same field with two different meanings.

```bash
bin/wiki-ticket/worklog fields
```

The **core** is not configurable, ever: `id`, `title`, `status`, `level`,
`kind`, `priority`, `milestone`, `labels`, `parent`, `body`, `plan`,
`depends_on`, `unplanned`, `discovered_during`, `external`, `resolution`. The
fold keys on them, the roadmap renderer reads them, sync maps them onto
tickets — a knob that could switch `priority` off is a knob that can break the
roadmap.

The **optional** catalog, switched per repo in `.work/config.yml`:

| Field | Values | Default | Meaning |
|---|---|---|---|
| `estimate` | `XS` `S` `M` `L` `XL` | **on** | Relative size, not time. Compare items; never sum into a schedule |
| `owner` | free text | **on** | Who is accountable for the item moving — one name, not a team. Not who does the work |
| `risk` | `low` `medium` `high` | **on** | Chance this goes badly or blocks others. Drives what gets planned first, not what gets estimated bigger |
| `acceptance_criteria` | free text | **on** | What must be observably true to close this. Written before the work, checked at close |
| `value` | free text | off | Expected benefit. Off by default so it doesn't become a field everyone fills with "high" |
| `confidence` | `low` `medium` `high` | off | How much to trust this item's estimate and value. Meaningless alone |
| `due_date` | `YYYY-MM-DD` | off | External hard date — a conference, an audit, a contract. Not a wish, not a substitute for a milestone |
| `severity` | `sev1`–`sev4` | off | For bugs: production impact, independent of priority. Off unless the team runs an incident process |

```yaml
# .work/config.yml
work_item_fields:
  risk: off
  severity: on
```

A disabled field is **invisible, not rejected**: its flag is never built, so
it never appears in the CLI, in `--help`, or in anything an agent reads to
decide what to write. `worklog add --risk high` in a repo with `risk: off` is
an argparse error naming an unrecognised option. An unreadable value in
config falls back to the documented default rather than failing every
command.

### promote

Promote a classifier suggestion from `.work/suggestions.jsonl` into exactly
one `create` event, then mark the suggestion consumed so it is never
re-proposed. The proposed `level`/`kind`/`milestone` are honored as
proposed (including `triage`) and pass the same taxonomy checks as `add`.

```bash
bin/wiki-ticket/worklog promote <suggestion-id>
```

See [the classifier](user-guide.md#the-classifier-off-by-default) — the
classifier is propose-only and off by default; `promote` is the only path
from a suggestion to the event log.

### plan-capture

Turn an approved plan into a frozen plan doc plus tracked items: one epic,
one item per `- [ ]` task under a `## Tasks` heading (indented checkboxes
become subtasks; a `(P0)`–`(P3)` token sets priority). Writes
`docs/plans/<YYYY-MM-DD>-<slug>.md` and prints the path and the epic ULID.

```bash
bin/wiki-ticket/worklog plan-capture --slug auth-refactor --title "Auth refactor" --file plan.md
```

| Flag | Meaning |
|---|---|
| `--slug` | required; kebab-case, becomes the filename |
| `--title` | required; the epic's title |
| `--file` | plan markdown (reads stdin if omitted) |
| `--priority` | epic priority, default `P1` |

Refuses if any `docs/plans/*-<slug>.md` already exists, for any date — plans
are never rewritten; pick a new slug to supersede.

### roadmap-render

Regenerate `docs/roadmap.md` from the log. Run it after any item change and
commit the roadmap together with the log. The render reads `todo.jsonl`,
`done.jsonl`, `archive.jsonl`, and `archive-summary.md`, so archiving or
summarizing a closed item does not change it. An open epic whose members are all
done stays in its section as N of N done, with an empty item table.

```bash
bin/wiki-ticket/worklog roadmap-render
```

### roadmap-snapshot

Freeze the current roadmap as a dated snapshot:
copies `docs/roadmap.md` to `docs/roadmap/<YYYY-MM-DD>_<name>.md`.

```bash
bin/wiki-ticket/worklog roadmap-snapshot --name v0.2-roadmap
```

Snapshots are frozen — the command refuses to overwrite an existing snapshot
file. `docs/roadmap.md` stays the live, regenerated view; snapshots are the
"what did the roadmap say at release time" record.

### sync

Run ticket sync through the typed adapter contract. The dispatcher
(`bin/wiki-ticket/sync_dispatch.py`) owns every invariant — scope, canonical hash-skip,
create-vs-update, idempotency markers, echo suppression on pull, conflict
detection; the per-system adapter is a dumb translator (see `adapter`
below). No adapter configured → the run is local-only, which is a mode,
not an error.

```bash
bin/wiki-ticket/worklog sync --dry-run
bin/wiki-ticket/worklog sync --report    # alias of --dry-run
```

| Flag | Meaning |
|---|---|
| `--dry-run` | Report what would happen; write nothing |
| `--report` | Alias of `--dry-run`. Spec §10.5 / the `worklog-derived-docs` CI job. |
| `--keys k1,k2` | **Adds** these external keys to the run's scope; never narrows it |
| `--push-only` / `--pull-only` | One direction only (mutually exclusive) |
| `--retry-base-delay <s>` | Base backoff for transient adapter failures |
| `--explain <ULID>` | Print which key source answers for one item, then stop. Pushes, pulls, and writes nothing. |
| `--force` | Push even when `ticketing.sync_owner` is `ci` (see below) |

*(0.24.11, #413)* **CI can own sync.** Two keys in the `ticketing:` block of
`.work/config.yml`:

```yaml
ticketing:
  system: github
  project: owner/repo
  sync_owner: ci           # human (default) | ci
  ci_dedupe_check: true    # default false
```

With `sync_owner: ci`, the `worklog-compact` job runs
`worklog sync --push-only --force` after every merge to `main` with the
bot token, before it compacts, and the link events ride the compaction
PR. The `worklog-derived-docs` job runs the same sync on demand and when a
release is published, before it renders the roadmap, and its link events
ride the derived-docs PR (#190). A manual `worklog sync` that would push is
refused with exit 1 unless you pass `--force`; `--report`, `--explain`, and
`--pull-only` stay open, and `session-doctor` says the repo is CI-owned at
session start. With `ci_dedupe_check: true`, `worklog-invariants` runs
`worklog dedupe --dry-run --check` on every PR and fails on any agreed
duplicate group (skipped, not failed, when the token is absent). Both need
the `WORKLOG_BOT_PAT` secret with issues read and write.

*(0.24.11, #412)* **Create-vs-update consults the remote.** `remembered_key`
has three sources, in order: the log's `external.key`, the per-clone
`last_pushed_key` in `.work/sync-state.json`, and the **marker probe**: the
listing that `observe_remote` already makes on every run, kept as a
marker-to-key map. A clone with no link event and no state file therefore
updates the ticket that carries the item's marker and records the missing
link event, instead of filing a second ticket. Colliding markers resolve to
the `dedupe` survivor. A probe hit that is closed on the remote closes the
item locally. When the listing fails and the clone has no push memory,
creates are skipped for that run and the report says so. A deliberate
`worklog unlink` is never undone by the probe. The probe sees what the
adapter's pull returns (GitHub: `--state all`, capped at 1000, through
search that can lag a create by seconds), so a capped or lagging listing can
still let a duplicate through. The run that creates one reports it (below).

*(0.25.2, FR-018)* **A duplicate is reported by the run that made it.** Two
sync runs can both see no ticket and both create one. A run that created a
ticket lists the tracker again before it ends. If an item has more than one
ticket, the report names each one with its link and says which it proposes to
keep, by the rule `dedupe` uses. Nothing is closed: the coordinator confirms
with `worklog dedupe --collapse-agreed`, and until then every report lists the
duplicate again. When some of the tickets are open and some are closed,
`dedupe` leaves them alone, and the report says to close the extra in the
tracker. When the listing fails, is capped, holds a line that
cannot be read, or does not show the ticket this run just made, the report says `duplicates could not be checked`
and why.

```
duplicate tickets (one item, more than one ticket):
  - 01KYA99TVCGX79HFNHN1DVT7Y6  Ship the resume check
    461 (https://github.com/owner/repo/issues/461), open
    462 (https://github.com/owner/repo/issues/462), open, created by this run
    proposed to keep: 462, because the log links the item to it
    nothing was closed. When the coordinator agrees: worklog dedupe --collapse-agreed
    another sync run may have linked the other ticket: merge its log before collapsing
```

*(0.24.3)* `--keys` is additive, not a filter: the scope is *open* ∪
*hash-dirty* ∪ `--keys`, so naming one key does not stop the rest of a dirty
log from syncing. There is deliberately no flag that narrows a run — a sync
that skipped dirty items would leave the tracker further from the log, which
is the drift `sync` exists to close. Use `--dry-run` to see what a run will
touch before it writes.

Every run ends with the drift report — one counts line, then the fields it
overwrote on live tickets, then first-class remote drift (#385), then a
`drift:` list of anything else a human should see (conflicts, unsupported
fields on the platform, deferred items, degraded mappings):

```
sync report: created=1 updated=2 closed=1 skipped=14 pulled=1 conflicts=0 deferred=0 relinked=1
1 item(s) already had tickets (marker probe); link events recorded
hint: 1 ticket(s) created; if any might already exist, run `worklog dedupe --dry-run`
overwrote live ticket fields:
  - owner/repo#412 (01KYA99T): title: 'Old title' -> 'New title'; status: 'todo' -> 'in_progress'
  (read 2 tickets in 0.31s to report the above)
unmarked remote tickets (no worklog marker):
  - github:93  Session A filed this
    adopt with: worklog adopt --system github --key 93
closed on remote, still open in the log:
  - 01KYA99T (50)  Epic title — closed locally
drift:
  - fields not synced on github: depends_on
```

The overwrite block comes **before** drift on purpose: `updated=2` is not the
line that catches damage — naming the field a push replaced on a live ticket
is. It costs one read per pushed ticket, and the report says how much that
cost.

*(0.22.0)* `--dry-run` reports the overwrites a **close** would cause too. A
close is not always only a close: an item with unsynced field changes pushes
its final shape before closing, and that push can rewrite a ticket somebody
else filed. The dry run used to return early on the close path and print only
`would close #123` — silent in exactly the case where a field write is least
expected. It now predicts what the real run does on both paths.

*(0.24.8)* Create-vs-update is decided by `remembered_key`: folded
`external.key` if present, otherwise `last_pushed_key` in the gitignored
`.work/sync-state.json`. A checkout that throws away an uncommitted `link`
event used to mint a second ticket (#382); the remembered key updates the
original and `record_link` restores the folded pointer. `worklog unlink`
clears `last_pushed_*` so a deliberate unlink still files fresh.

*(0.24.9, #385)* `--push-only` still does not ingest remote title/body
edits, but it **does** observe the tracker for two gaps a log-as-source-of-truth
run otherwise cannot see:

- **Unmarked remotes** (no `worklog:` marker in the body) print as their own
  block, not as "new work arriving". Absorb one with `worklog adopt --system
  github --key N`.
- **Closed on remote, still open in the log.** Sync closes the log item
  (`worklog close`, resolution `closed remotely`) and does **not** push the
  open state back. If that close fails, the item waits and is not pushed until
  it succeeds or the ticket is open again. When the ticket was not found, end
  the wait with `worklog close` or `worklog unlink`. `--dry-run` names the `worklog close <id>` instead of
  writing.

A ticket the adapter reports **gone** (definitely not found, not a transient
failure) is marked and not retried on later runs; re-`link`ing the item to a
new key clears the mark and puts it back in scope. If several tickets report
gone and *nothing* in the run succeeded, sync aborts rather than condemning
the backlog — that pattern is a bad token or a wrong project, not a deleted
ticket (ADR-0004).

**Contested tickets are never pushed.** If more than one item claims the same
ticket, sync skips *those items* — the corruption needs both of them pushed —
finishes the rest of the run, and exits non-zero. It prints as its own block,
not a `drift:` line, and `--dry-run` fails the same way:

```
sync: 1 ticket(s) claimed by more than one item — NOT pushed (github#226)
  ado:294
    <- 01KYA99TVCGX79HFNHN1DVT7Y6  T1.4 Mike MVP page list
    <- 01KYMYTNJAWW89RB418CVSE049  AB#294 — MVP page-list sign-off
  the later link is usually the mistake:
    worklog unlink 01KYMYTNJAWW89RB418CVSE049
    worklog sync --keys 294   # re-push the surviving owner over the damage
```

Do run that last command. Unlinking the impostor does not by itself repair the
ticket: change detection is content-based and the surviving owner's content
never changed, so it stays out of scope until `--keys` forces it in.

### dedupe

Find remote tickets that share a worklog marker — the inverse of github#226
(one item, many keys). Default is a dry-run report. `--check` exits 1 when
any agreed group exists and collapses nothing; it is the opt-in CI gate
behind `ticketing.ci_dedupe_check` (#413). Agreed groups (all open
or all closed) can be collapsed; mixed Done/To-Do groups are reported as
conflicts and never auto-collapsed. Same title without a shared marker is
low-confidence and never auto-collapsed (#383).

```bash
bin/wiki-ticket/worklog dedupe
bin/wiki-ticket/worklog dedupe --show-conflicts
bin/wiki-ticket/worklog dedupe --collapse-agreed
```

| Flag | Meaning |
|---|---|
| `--dry-run` | Print decisions; close nothing (the default when `--collapse-agreed` is omitted) |
| `--collapse-agreed` | Close extras in agreed groups; re-link the survivor; write a pointer in the extra's resolution |
| `--show-conflicts` | Ask for mixed-state groups by name (they are listed either way) |

Collapse never deletes. The survivor is the folded key, else `last_pushed_key`, else the earliest key. Run `--dry-run` first on a live board.

### adapter

`bin/wiki-ticket/worklog adapter init` prints the authoring path for a new adapter:
adapters are *adapted* from the shipped worked example
(`adapters/github/adapter`), never written from scratch — read
`adapters/README.md`, have the model generate one for your
`ticketing.system`, then validate it. `bin/wiki-ticket/worklog adapter check [path]`
validates an adapter against the contract (`schema/*.schema.json`) in a
throwaway sandbox; nothing activates until `adapter check` is green. With
no path it checks the adapter for the configured system, falling back to
the shipped fake (the CI test double).

*(0.25.2)* An adapter may declare two more optional capabilities for the
duplicate check in [`sync`](#sync). `fresh_listing` says that
`pull --since <rev> --fresh` lists tickets without the tracker's search index.
`listing_cap` is the most tickets one `pull --since` returns. An adapter that
declares neither keeps working: `sync` repeats the ordinary listing until the
new ticket shows up, or says duplicates could not be checked. The rules are in
`adapters/README.md`.

### adr

Architecture Decision Records in `docs/adr/NNNN-slug.md`, schema-validated
front matter (`schema/adr.schema.json`).

```bash
bin/wiki-ticket/worklog adr new "Green-gates merge policy" --status proposed \
  --deciders rick,claude --tags ci,process --supersedes 2
bin/wiki-ticket/worklog adr list
bin/wiki-ticket/worklog adr check
```

`adr new <title>` picks the next 4-digit number, scaffolds the file
(front matter plus Context / Decision / Consequences sections), registers it
in the wiki-publish ledger (key `adr/NNNN-slug`, page `ADR-NNNN-slug`,
republish-on-change), and prints the path. Flags: `--status` (default
`proposed`), `--deciders a,b`, `--tags x,y`, `--supersedes N`. `adr list`
prints an id / status / title table. `adr check` validates every ADR —
schema, unique ids, filename↔front-matter agreement, consistent
`supersedes`/`superseded_by` pairs, required body sections — and exits
nonzero naming each problem; the pre-commit hook runs it whenever
`docs/adr/` exists.

### status

Generate a status report from the log.

```bash
bin/wiki-ticket/worklog status --kind weekly --write
```

`--kind` is `daily`, `weekly`, or `timecard`. By default it prints;
`--write` saves `docs/status/<date>-<kind>.md` (frozen once published —
corrections go in the next report), `--emit-facts` prints the underlying
JSON facts, `--since`/`--until` override the window, `--dry-run` previews,
`--force` overwrites an unpublished draft.

`kind` is required on a status record by the document schema, and since 0.20.0
rendering one without it raises `KeyError: 'kind'` instead of quietly printing
"status report" in the banner. A publish that fails this way is reporting a
record that was already malformed — fix the record's frontmatter or its
sidecar, do not restore a default.

### compact

Compact the event log per spec §7, verifying `fold(new) == fold(old)`
before writing. Requires `--yes`. Meant for CI (the `worklog-compact` job on
the main branch, which `/worklog:init` installs as
`.github/workflows/worklog-compact.yml`; this repository's own copy is
`.github/workflows/compact.yml`), not day-to-day use — compaction is
also what physically migrates old `type` events to `level`/`kind`.

The job runs after every merge to `main`, nightly, and by hand. A merge
compacts only when `triggers.pr-merge` in `.work/config.yml` lists `compact`,
which is the default when the key is missing. Without it, the merge still runs
ticket sync, and compaction waits for the nightly run. *(0.25.2)* The job asks
the GitHub API which PR was merged and skips the merge of a bot PR. When it
cannot tell, it warns and leaves compaction to the nightly run.

*(0.25.2, #201)* Compaction does not change `docs/roadmap.md`. Each line it
writes keeps the provenance of the log it folded (`prov_ev`, and `prov_git`
when there is a git sha).
The first compaction of a log written before 0.25.2 still re-renders the
roadmap once. With `ticketing.sync_owner: ci`, the link events that ticket
sync writes are real changes, and they move the roadmap in the same PR.

Compaction replaces an item's events with a **snapshot** plus a watermark
(`{"op":"compact","through":<ulid>}`), and the fold drops any raw event at or
below its own item's watermark. That watermark is per item, not global
(ADR-0007): an event for an item that was never snapshotted is never dropped.
A `checkpoint` appends to `checkpoint_history` and keeps the earlier record.
The snapshot carries that list, so compaction leaves the earlier checkpoint
in history and `show` still names the latest one.

Compaction also **archives** old closed items. After the rewrite, closed
snapshots in `done.jsonl` older than their level's age move to
`.work/archive.jsonl` (`merge=union`), then a FIFO cap trims the closed items
that remain in `done.jsonl`, oldest first. Nothing is deleted: `worklog show`
and `list --all` fold all three files and the
[archive summary](#summarize-archive), and a reopened item leaves the archive
on the next compaction (an entry in the summary stays there). The archive keeps every snapshot of a closed item
(0.25.3), because a branch may still need an older one. An item already in the archive is never aged, counted
against the cap, or copied back into `done.jsonl`. A parent stays while a
child is still in `done.jsonl` or open. Unparseable `ts` is kept and takes no
cap slot. Closed items with no `level` age as tasks.

```yaml
# .work/config.yml (defaults shown; omit the block to use them)
retention:
  epic_days: 730
  story_days: 180
  task_days: 90
  subtask_days: 90
  cap: 1000      # 0 archives every closed item with a parseable ts and no live child
```

A negative, non-integer, or unknown value prints a warning and keeps the
default.

### summarize-archive

*(0.25.4)* Move old archive entries into a Markdown summary, so that
`.work/archive.jsonl` stays short. Run it by hand; nothing runs it for you.

```bash
bin/wiki-ticket/worklog summarize-archive
bin/wiki-ticket/worklog summarize-archive --months 6
```

| Flag | Meaning |
|---|---|
| `--months <n>` | calendar months to keep in the archive (default: 2) |

**Upgrade every copy before the first run:** the plugin on every machine,
`/worklog:init` in every clone and open branch, and the copy that CI runs from
`main`. Version 0.25.3 and older cannot see the entries in the summary. If one
of them compacts the log after a late change to such an item, every field that
the change did not set is lost: the title, body, kind, level, status, parent,
and the rest. [Upgrading from 0.25.3](user-guide.md#upgrading-from-0253) says
what can be set again.

**Commit first.** If a compaction ran and is not committed, commit it before you
run this command.

The age counts from the date on the entry, which is when compaction recorded
the closed item, not from when it moved to the archive. By default a task
reaches the archive after 90 days, so the next run moves it right away. To keep
entries in the archive longer, pass a larger `--months`.

Nothing is deleted. Each entry in `.work/archive-summary.md` has a heading with
the item, its title, status, date, and ticket, and below it the full event.
`show`, `list --all`, the roadmap, and compaction still read it. Do not edit
the file by hand.

Commit both files together. The command prints the line to run:

```bash
git add -f .work/archive.jsonl .work/archive-summary.md
```

`git add -u` leaves out a new summary file, and everyone else would then miss
the moved entries. (`-f` is there in case your `.gitignore` covers the file.)
The pre-commit hook refuses that commit in most cases, but do not rely on it. It
looks for a new summary only when the staged archive differs from the last
commit. If the last commit has an empty archive, a compaction fills it, and this
command empties it again, the archive looks unchanged and the hook passes.
Always run the printed line.

#### Recover a lost summary

**Before the commit.** The hook refuses the commit and prints the commands for
your case. Do not restore the summary alone: the committed one lacks what the
last run moved. The hook prints one command joined by `&&`, so nothing is
restored when the copy fails. The steps are:

1. Copy the logs to a new folder:
   `copy=$(mktemp -d ../work-log-copy.XXXXXX) && cp -R .work "$copy"`. If this
   fails, stop, and use another folder. Also run `git diff -- .work`. A line that
   it shows as removed is staged but no longer in the file, so the copy lacks it.
   Save that output too.
2. Restore the archive and the summary together:

   ```bash
   git restore --source=HEAD --staged --worktree .work/archive.jsonl .work/archive-summary.md
   ```

   If `git status` lists `.work/done.jsonl`, a compaction also ran since the last
   commit. Then add `.work/todo.jsonl .work/done.jsonl` to the same command.
   Leave out a file that the last commit does not have.
3. Run `summarize-archive` again, then `git add -A .work`, then
   `git add -f .work/archive.jsonl .work/archive-summary.md`. The last command is
   needed when your `.gitignore` covers the summary, because `git add -A` skips it.
4. If you undid a compaction in step 2, record again, from the copy, each change
   made to the log after it, and run the two `git add` commands again.

**After the commit.** The hook misses two cases: a new summary that was left out
while the archive looked unchanged (see above), and a first summary that is gone
from both the index and the working tree before its first commit, even if it was
staged earlier. The last commit then lacks the entries, so the steps above do
not bring them back.

If the summary is still in the folder of the person who ran the command, and
`worklog list --all` shows every item there, that person only has to run
`git add -f .work/archive.jsonl .work/archive-summary.md` and commit.
Otherwise, restore from the commit **before** the bad one:

1. Pick one missing item and use its full id. If you do not know one, compare
   `worklog list --all` here with the same list in an older checkout. Then trace
   the item:

   ```bash
   git log --oneline -S'"item":"<id>"' -- .work/todo.jsonl .work/done.jsonl .work/archive.jsonl .work/archive-summary.md
   ```

   The list has every commit that added or moved the item, newest first. For each
   one, from the top, run these two commands:

   ```bash
   git grep -c '"item":"<id>"' <sha>^ -- .work/
   git grep -c '"item":"<id>"' <sha> -- .work/
   ```

   The commit you want is the one where the first command names a file and the
   second prints nothing. Below, `<sha>` is that commit and `<sha>^` is the one
   before it. Do not go by which file got shorter: a normal `summarize-archive`
   shortens the archive, and a compaction after a reopen does too.
2. Copy the logs, and check `git diff -- .work`, as in step 1 above. If the copy
   fails, stop.
3. Check whether a compaction ran since then:
   `git diff --stat <sha>^ -- .work/done.jsonl`. That command does not list a file
   that git does not track yet. If `<sha>^` has no `done.jsonl` and your folder has
   one, a compaction ran: restore all the logs, as in the second case. Leave that
   file in place, because it can hold items that were closed later.
   - It prints nothing, and that exception does not apply: restore only the
     archive. Your later changes stay.

     ```bash
     git restore --source=<sha>^ --staged --worktree .work/archive.jsonl
     ```

   - It lists the file, or the exception applies: restore all the logs.

     ```bash
     git restore --source=<sha>^ --staged --worktree .work/todo.jsonl .work/done.jsonl .work/archive.jsonl
     ```

   Leave out a file that `<sha>^` does not have, because git stops on it:
   `git ls-tree --name-only <sha>^ .work/` lists what it has. Add
   `.work/archive-summary.md` if it is in that list.
4. Run `summarize-archive` again, then `git add -A .work`, then
   `git add -f .work/archive.jsonl .work/archive-summary.md`. If it moves 0
   entries and the folder has no summary, leave out the last command. The items
   are then in the logs you restored.
5. If you restored all the logs, record again, from the copy, each change made to
   the log since `<sha>^` that `worklog list --all` and `worklog show` do not show
   yet. Then run the two `git add` commands again.

In both cases, check two things before you commit. `worklog list --all` shows the
number of items you expect, and the item you traced is one of them.
If the folder has `.work/archive-summary.md`, `git ls-files .work/archive-summary.md`
prints it. If that prints nothing, the commit leaves the summary out, and everyone
else still misses the items.

To undo a committed `summarize-archive` on purpose, use
`git revert --no-edit <sha>`. With `git revert --no-commit` and then
`git commit`, the hook refuses the deletion, although nothing is lost.

### merge-rescue

Resolve a merge the **resurrection guard** blocked, without losing events.

```bash
bin/wiki-ticket/worklog merge-rescue
```

Reach for this in exactly one situation: a compaction (after every
merge, and nightly) landed on `main` while you were working, you merged
`main` into your branch, and the merge was refused with *"N event(s) at/below their item's compact watermark
are back … Run: worklog merge-rescue"*. Union merge takes both sides, so the
merge brought back lines compaction had already folded into a snapshot — and,
worse, any event **your branch** authored below that watermark now sorts under
the snapshot and would be silently discarded on the next read.

Recompacting does not fix this and is not safe: `compact` verifies
`fold(new) == fold(old)`, and the fold has *already* discarded your branch's
sub-watermark events, so the check passes while making the loss permanent
(ADR-0005, ADR-0006). `merge-rescue` instead keeps the compacted side's log
and re-applies your branch's own events above the watermark under fresh ids
(each carrying `rescued_from: <old ev>`), using the merge base to tell "already
folded, safe to drop" from "never folded, must be replayed". It verifies before
it writes: the guard must now pass, and every item either side knew about must
still fold to a state — otherwise it aborts and leaves the logs untouched.

*(0.22.0)* Re-issuing is **contagious forward within an item**: once one of an
item's events is re-issued, every later event of that item is re-issued too.
Fresh ids are stamped at *now*, so a partially re-stamped item inverted its
own history — its create and update sorted above a close that kept its
original id, and the item folded back to its pre-close state. Losing nothing
is necessary and not sufficient, so a third check now verifies the whole log:
sorting by the new ids must give each item the same sequence its original ids
did, or the rescue refuses and writes nothing. **Ran `merge-rescue` on 0.21.0
or earlier and an item looks reopened? That is this bug** — the close event is
still in the log, so re-closing the item is a complete repair.

Run it **from the blocked merge**, before `git merge --abort`; the merge state
is what makes the repair precise. It exits 1 with an explanation if no merge
is in progress, or if neither side has ever been compacted.

**Known gap:** if your branch compacted the log by hand and also has a late
change to an item that `main` closed and archived, the rescue can reopen the
item and lose the held change. Compact only on `main`, and this cannot happen.

The rescue prints what it did, then:

```bash
bin/wiki-ticket/worklog roadmap-render
git add -A && git commit          # undo with: git merge --abort
```

The same guard runs a second time in CI (`bin/wiki-ticket/compact.py --merge-check`),
standalone, because the hook's copy only fires with a merge in flight and a CI
checkout has none.

### changelog-draft

Draft the unreleased CHANGELOG section from `git log` since the last tag,
grouped by commit type, with log/index-only commits excluded. Markdown on
stdout, the exclusion list on stderr.

```bash
bin/wiki-ticket/worklog changelog-draft --version 0.20.0 >> /tmp/draft.md
bin/wiki-ticket/worklog changelog-draft --since v0.18.0
```

| Flag | Meaning |
|---|---|
| `--version <v>` | version for the heading (default: the literal `X.Y.Z`) |
| `--since <ref>` | default: the last tag |

A starting point for release notes, not the release notes. The release skill
uses it as the first draft and a human edits what ships.

## Information architecture (IA) commands

These implement the IA & content model (plan
`docs/plans/2026-07-22-ia-content-model.md`, plugin 0.13.0) plus artifact
pages (plan `docs/plans/2026-07-24-artifact-pages.md`, plugin 0.14.0).
Storage paths stay the same; the commands add a **reader plane** — stable
`wiki_key` identity, `truth_state`, generated Home/Sidebar/indexes, a
generated page per ticket/PR/release, a publish manifest, and a typed-edge
traceability graph. Concepts are covered in
the [User Guide](user-guide.md#information-architecture--content-model).

### wiki-key

Print the stable `wiki_key` for a document path (legacy keys are seeded
from the publish ledger; new docs use the §5.5 derivation rules).

```bash
bin/wiki-ticket/worklog wiki-key docs/plans/2026-07-22-ia-content-model.md
```

`-v` / `--verbose` adds derivation detail.

### ia-normalize

Backfill `wiki_key` + `truth_state`: **sidecars** under `docs/.index/` for
frozen docs (never edits the frozen file), **in-place frontmatter** for
sanctioned-live docs, and self-description on the publish ledger.
Idempotent.

```bash
bin/wiki-ticket/worklog ia-normalize
bin/wiki-ticket/worklog ia-normalize --check   # report pending normalizations only
```

### ia-inventory

Generate `docs/.index/_inventory.json` — one metadata record per doc
(`wiki_key`, `doc_type`, `truth_state`, relationships).

```bash
bin/wiki-ticket/worklog ia-inventory
bin/wiki-ticket/worklog ia-inventory --check   # validate + freshness only
```

### ia-render / ia-manifest

Render the reader plane into `docs/.index/rendered/` (Home, Sidebar,
Decisions / Releases / Status / Traceability indexes) plus
`publish-manifest.json` and `aliases.json`. Deterministic.
`ia-manifest` is an alias of `ia-render`.

```bash
bin/wiki-ticket/worklog ia-render
bin/wiki-ticket/worklog ia-render --check      # report stale files instead of writing
```

The wiki-publish skill consumes `publish-manifest.json`: each page has a
`source`, `page_name`, and either `render: as-is` or `render: doc+banner`
(banner prepended at publish time, never written into frozen sources). For
GitHub Wiki, YAML frontmatter is stripped in the wiki copy so Gollum does
not show the `---` block.

### ia-index

Convenience wrapper: `ia-normalize` → `ia-inventory` → `ia-render`. Run
after plan-capture, release, or any doc set change that should refresh
navigation.

```bash
bin/wiki-ticket/worklog ia-index
```

### ia-graph

Build `docs/.index/_graph.json` — the typed-edge traceability graph
(plan → item → ticket → PR/commit → release, plus ADR/design edges).

```bash
bin/wiki-ticket/worklog ia-graph
bin/wiki-ticket/worklog ia-graph --seed   # propose decides/implements edges into
                             # .work/suggestions.jsonl (propose-only)
```

### link-pr

Record a PR or commit code edge on an item as a **sidecar overlay** (the
event log still owns item state). Prefer this over hand-editing richness
only on the remote ticket.

```bash
bin/wiki-ticket/worklog link-pr 01J8X0M2QQ --pr 104
bin/wiki-ticket/worklog link-pr 01J8X0M2QQ --commit abcdef1
```

### pr-sync

Fetch live PR metadata — state, review decision, a one-word check rollup,
merge time, and the changed-file list — into `docs/.index/pr/<N>.yml`, which
`ia-render` then reads when it writes the PR page. A PR that has never been
synced still renders, saying `not tracked`.

This is the **only** network step in the IA pipeline, and that is deliberate.
`ia-render --check` regenerates every page and byte-compares it, so a
renderer that called GitHub would flap against whatever the remote said that
minute. Fetch writes a committed file; render reads it.

```bash
bin/wiki-ticket/worklog pr-sync 104
bin/wiki-ticket/worklog ia-render          # the page now carries real state
```

Re-running overwrites the sidecar, so sync again after a PR merges to
capture its final state. The `--json` fields come straight from `gh pr view`,
so `gh` must be authenticated.

### ticket-body

Print the rich issue body for an item — summary, epic/plan/milestone
context, and traceability — for ticket-sync / the issue-description skill
to push. Enrich the **source** (`update --body`, `link-pr`, relationships)
and let sync carry it out.

```bash
bin/wiki-ticket/worklog ticket-body 01J8X0M2QQ
```

### ia-ticket

Preview the generated **ticket page** for an item — the same page
`ia-render` writes to `docs/.index/rendered/tickets/<ULID>.md` and publishes
as wiki page `Ticket-<ULID>`: own description/status, upward hierarchy to
the epic, downward children/subtasks with a progress rollup, linked PRs
(`PR-<num>`), and the linked release (`Release-<tag>`). Releases and PRs get
matching generated pages (`releases/<tag>.md`, `prs/<num>.md`) — there's no
separate preview subcommand for those, only for tickets.

```bash
bin/wiki-ticket/worklog ia-ticket 01J8X0M2QQ
```

### trace-check

Unlinked-evidence report: closed items missing plan / ticket / PR links.
Warns by default; `--strict` exits 1 (use pre-release).

```bash
bin/wiki-ticket/worklog trace-check
bin/wiki-ticket/worklog trace-check --strict
```

**Scope** — the check covers items that are evidence for a release, and only
those:

| Item | In scope? |
|---|---|
| Closed, has a `milestone` | yes |
| Open, or `cancelled` | no |
| No `milestone` | no — it shipped in nothing named |
| `kind:ops` | no — release cuts, status reports, compactions and worktree cleanup have no plan, ticket or PR by design |
| `unplanned` | yes, but exempt from the **plan** check only — being discovered mid-flight excuses the plan, not the ticket and the PR |

Before 0.20.0 the scope was computed, printed in every message, and then
filtered on nothing, so the gate swept every closed item in the log. Applying
it took this repo from 401 gaps to 16. **Nothing was removed** — the graph and
its edges are untouched; the gate stopped asking about items it was never
scoped to ask about. A large drop after upgrading is the fix, not data loss.

### doc-verify

*(0.21.0)* Resolve every code citation in `docs/` — `path — symbol(), lines
N–M` and its variants — **at the commit that document was written against**,
read from its `git_hash` front matter. Warns by default; `--strict` exits 1
(used pre-release and inside the design-docs skill).

```bash
bin/wiki-ticket/worklog doc-verify
bin/wiki-ticket/worklog doc-verify --strict
```

Six verdicts, and the whole point is the first two:

| Verdict | Meaning |
|---|---|
| `ok` | the citation resolves in the author's tree |
| `fabricated` | wrong **already** in the tree the author had open — a defect, fix it |
| `drift` | right when written, the code has moved since — **not** a defect in a frozen document |
| `unstamped` | no `git_hash` (anything written before 0.21.0) — unverifiable, skipped |
| `unresolvable` | the stamped commit is not in this clone (squash-merge, shallow checkout) — skipped |
| `stale` | *(0.24.11)* a live design doc's `git_hash` predates the latest tag, or that tag has no freeze record in `docs/designs/`; reported as `STALE`, repo-wide runs only |

`--strict` fails on **any** fabrication, and on drift only in
`current_design_doc.md` / `current_code_walkthrough.md` — the only two
documents that claim to describe the tree as it is now. A frozen document is
allowed to age; failing on that would make the gate un-passable by design.

`--strict` also fails on any `STALE` finding: the freshness gate checks that
each live doc's `git_hash` descends from the latest tag and that the tag has
a freeze record (`<date>_<tag>-release.md`, or the historical dated pair).
It runs only on repo-wide invocations, never under `--staged`, so the
pre-commit hook does not fail every commit between a tag and the doc PR
that follows it. The fix is the design-docs skill in release mode, not a
hand edit of the stamp.

**It never falls back to HEAD.** An unstamped or unresolvable document is
reported and skipped, never re-checked against the current tree — that
fallback is the exact assumption that produced the bad citations (#294): it
reports drift as fabrication and re-introduces the wrong-tree failure. The
same reasoning is why the pre-commit hook skips it outright on a shallow
clone, where `git show <sha>:<path>` can resolve nothing. ADR-0008 records
the consequence: under squash-merge the authoring commit never reaches the
default branch, so the verifier must report `unresolvable` and refuse.

Fix fabrications in **live** documents. In a frozen one (a plan, an ADR, a
dated design pair) the fabrication stays — a frozen document records what
someone believed at a point in time, and editing it to silence a gate both
destroys the record and trips the publish ledger's frozen-source guard. Name
the correction in the current document instead.

### provenance-backfill

*(0.21.0)* Stamp `merged_in` — the merge commit that brought a document to
the default branch — on frozen documents that have landed. A document cannot
know the merge that will carry it, so this runs afterwards, from the release
skill's post-release step. `--check` reports what would be stamped and exits
1, writing nothing.

```bash
bin/wiki-ticket/worklog provenance-backfill
bin/wiki-ticket/worklog provenance-backfill --check
```

Frozen documents only, and that is the whole judgement: a live document
(`docs/roadmap.md`, the `current_*` pair, an ADR whose status flips) has been
edited many times since it landed, so the merge that *first* carried it names
a version of the file that no longer exists. Safe to re-run — anything
already stamped is skipped. Run `worklog ia-index` and commit its output in
the **same** commit as the stamps, or the freshness gate rejects the result.

It is not a git hook because `post-merge` fires on the default branch, where
the branch guard forbids committing.

### find

Search the generated inventory and graph: documents by text / type /
truth-state, one node's edges in both directions, or every edge of one type.
Read-only, no network — it reads `docs/.index/_inventory.json` and
`_graph.json`, so run `ia-index` / `ia-graph` first if they're stale.

```bash
bin/wiki-ticket/worklog find compaction                 # substring, case-insensitive
bin/wiki-ticket/worklog find --type plan watermark      # narrow by doc_type
bin/wiki-ticket/worklog find --links item/01KYZ5CY9P    # edges in and out of one node
bin/wiki-ticket/worklog find --edge supersedes          # every edge of one type
bin/wiki-ticket/worklog find --type adr --json          # machine-readable
```

| Flag | Meaning |
|---|---|
| `<query>` | positional; case-insensitive substring |
| `--type <t>` | `doc_type` filter — `plan`, `adr`, `item`, `pr`, … |
| `--truth <t>` | `truth_state` filter — `current`, `frozen`, … |
| `--links <key>` | edges into and out of one node |
| `--edge <type>` | list every edge of one type, e.g. `supersedes` |
| `--json` | JSON instead of the text table |

## Git hooks

Installed via `git config core.hooksPath hooks` (done for you by
`/worklog:init`). An absolute path to the same directory is equally valid and
is what a **git worktree** needs — a relative `hooks` resolves against the
worktree's own root. The session doctor accepts either form.

- **`hooks/pre-commit`** — on every commit:
  1. Every `.work/*.jsonl` file ends with a trailing newline (the invariant
     that keeps union merge safe).
     A commit that stages `.work/archive.jsonl` must also have the current
     `.work/archive-summary.md`: the hook refuses it while the summary is
     untracked or has unstaged changes. It also refuses any commit that
     deletes a summary that git already has. See
     [`summarize-archive`](#summarize-archive).
  2. Every log line parses as JSON and carries the required event fields
     (`ev`, `ts`, `actor`, `op`, and `item` except on `compact` events).
  3. **Conflict-marker guard**: no staged file may contain `<<<<<<<`,
     `=======`, or `>>>>>>>` at the start of a line. **There is no merge
     exemption, deliberately** — a merge is exactly when this happens, and
     nothing else catches it: `commit-msg` exempts merge commits from its
     item-reference rule, and no other check parses `tests/` or `plugin/`, so
     a resolution that missed one hunk used to commit cleanly and only turn
     up when someone ran the suite. Staged content only; an unstaged conflict
     elsewhere in the tree is not this commit's problem. Resolve, re-stage,
     commit again.
  4. `docs/roadmap.md` is fresh: the hook regenerates it and diffs — a stale
     or hand-edited roadmap blocks the commit
     (`Run: worklog roadmap-render`).
  5. The fold test suite passes (only in repos that carry `tests/`).
  6. **Merge integrity** (only with a merge in flight): the resurrection
     guard — a union merge that brought back events a compaction already
     folded into a snapshot, repaired with
     [`worklog merge-rescue`](#merge-rescue) — and duplicate ticket
     ownership, two merged branches each claiming one external key
     (`worklog unlink <id-to-drop>`). CI re-runs both standalone.
  7. **IA gates** (only in repos that have a `docs/.index/`): `wiki_key`
     present and unique, schema-valid frontmatter, fresh inventory, fresh
     rendered pages and manifest. These are **hard failures** as of v0.19.0 —
     the warn-only cycle is over. `trace-check` stays warn-level here
     forever; `--strict` runs at release time. [`doc-verify`](#doc-verify)
     joined it at that same tier in 0.21.0, for the same reason — it reports
     on documents this commit may not touch, so blocking here would punish
     the wrong commit — and is skipped outright on a shallow clone, where
     every answer would be `unresolvable`. A freshly scaffolded repo has
     no `docs/.index/` and so is never blocked from its first commit.
  8. **Branch guard**: rejects a commit authored directly on `main`/`master`
     — those branches are pull-only, land work via a PR instead. A real
     reconciliation merge (`git merge origin/main`) is exempt via
     `WORKLOG_MERGE_COMMIT`, set by `pre-merge-commit` before it exec's into
     `pre-commit` (`MERGE_HEAD` isn't on disk yet at that point in git's
     merge sequence). `WORKLOG_SKIP_BRANCH_GUARD` covers the tool's own bare,
     non-commit invocations (`worklog doctor`, CI's `--no-verify` backstop)
     that would otherwise false-positive on `main`.
- **`hooks/commit-msg`** — every commit message must reference a worklog
  item (26-char Crockford ULID) or a ticket (`#123`). Merge commits are
  exempt (detected via `MERGE_HEAD`, reliably present by this point in the
  sequence). A compaction commit is also exempt when its author is
  `worklog-bot` and every path is a work log (`.work/todo.jsonl`,
  `.work/done.jsonl`, `.work/archive.jsonl`) or a file under `docs/`.
  CI passes `--commit <sha>` so that decision sees the commit itself,
  not the sentence in the subject.
- **`hooks/pre-merge-commit`** — exec's into `pre-commit` with
  `WORKLOG_MERGE_COMMIT` set, so every check above runs and only the branch
  guard is exempted. Git does *not* run `pre-commit` for merge auto-commits,
  so without this a merge could silently land a stale roadmap, a smuggled
  corrupt line, or an unresolved conflict marker. If it blocks your merge on
  the roadmap: `bin/wiki-ticket/worklog roadmap-render && git add -A && git commit
  --no-edit`. If it blocks on resurrected events: `bin/wiki-ticket/worklog merge-rescue`.

CI runs the same checks — including a PR-scoped step that validates every
commit message in the PR range — on every push and PR, so bypassing a local
hook with `--no-verify` only defers the failure.

## Environment variables

| Variable | Effect |
|---|---|
| `WORKLOG_NO_GIT_PROVENANCE` | Set to anything to stop stamping the `git` field on new events (see below) |
| `WORKLOG_MERGE_COMMIT` | Set by `pre-merge-commit`; tells `pre-commit` this is a merge, not authored work |
| `WORKLOG_SKIP_BRANCH_GUARD` | Skips only the `main`/`master` branch guard — for the tool's own bare invocations (`worklog doctor`, CI's backstop) |

## Invariants worth knowing

- **Every event carries its origin commit.** Each new event gets a `git`
  field holding the short HEAD sha at the moment it was written, so two
  agents in different worktrees or branches produce traceably different
  events. It is a separate field on purpose: the **id keeps its full 80 bits
  of entropy** (v0.19.0 briefly spent five characters of it on the hash;
  v0.19.1 reverted that), and an item's id is minted once, so only a
  per-event field can name where each event actually came from. The sha is
  omitted entirely — not written empty — outside a git repo or before the
  first commit, and `WORKLOG_NO_GIT_PROVENANCE` suppresses it.
- **Every generated document carries the tree it was written against.**
  Plans, status reports, ADRs, `docs/roadmap.md` and its snapshots get a
  `git_hash` in front matter as they are written (0.21.0), and the publish
  manifest carries one build-level `git_hash` rather than stamping every
  rendered page with the same fact. It means *the commit this was written
  against*, which at generation time is the commit **before** the one the
  document lands in — a commit cannot know its own sha. The roadmap takes
  the value from the newest event's `git` field instead of shelling out,
  because it is regenerate-and-diffed in CI and a HEAD-derived value would
  differ on the very next run. A line that compaction wrote counts as the
  event it folded, so compaction does not move the value (0.25.2). `merged_in` — the merge commit that landed a
  frozen document — is filled in afterwards by
  [`provenance-backfill`](#provenance-backfill).
  Neither field is required by `schema/doc.schema.json`, deliberately:
  `merged_in` cannot be (a document on a branch has not merged, so requiring
  it would reject the commit that creates any plan) and `git_hash` is not
  (documents predating 0.21.0 cannot be honestly stamped, and guessing one
  is the very error class the verifier exists to catch). Both are always
  written **quoted** — an all-digit short sha would otherwise be read back as
  an int — and omitted entirely rather than written empty, because an empty
  value opens a block list in the front-matter parser and swallows the
  closing fence.
- **One session per working directory.** `worklog` warns when more than one
  assistant session is active in the same checkout: they share one worktree,
  so one can switch branches under the other mid-operation and both can "fix"
  the same thing differently. The warning is **advisory and after the fact** —
  it never blocks a write, and a missing or corrupt registry is silently
  treated as empty. The actual fix is a `git worktree` per session. The
  registry (`.work/.sessions`) is heartbeated by the `UserPromptSubmit` hook
  and pruned by `SessionEnd`, because the harness is the only thing that knows
  a session is one session — a short-lived CLI cannot tell.
- **Merging is gated by `merge-when-green.sh`**, which arms
  `gh pr merge --auto --merge` (ADR-0010) and polls at 60s as fallback.
  Auto-merge on green is on by default; teams that want a human on the
  trigger set `features.auto_merge_on_green: false` in `.work/config.yml`
  (advisory mode: the script reports green, a human merges). Never squash
  (ADR-0008).
- **Never hand-edit `.work/*.jsonl`** — no editors, no `echo >>`. The CLI's
  `append()` is the only writer; it does a single atomic newline-terminated
  write and self-heals a missing trailing newline left by a hand edit.
- **Never hand-edit `docs/roadmap.md`.** It's generated; change the work
  items and re-render.
- **Every `.jsonl` write is newline-terminated.** A missing final newline is
  how two events fuse into one corrupt, unparseable line.
- **Item bodies are capped at 2 KB** in the log (keeps appends atomic under
  `PIPE_BUF`). Longer prose belongs in the plan doc.
- **`--type` is deprecated.** It maps to `level`/`kind` and warns on
  stderr; prefer the new flags. Old events in the log stay valid — the fold
  normalizes them on load.
