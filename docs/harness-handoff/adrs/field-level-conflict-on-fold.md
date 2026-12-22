---
cursor:
  subagentId: "bc-5b1c127a-9ffb-513e-8b6c-17b9d9a65180"
id: HH-001
slug: field-level-conflict-on-fold
title: Field-level conflict detection when folding the log
date: 2026-12-12
status: accepted
accepted: 2026-12-22
deciders: [Richard Hightower]
requirements: [FR-014, FR-015]
related: [FR-016, TR-010, P-002, ADR-0001, ADR-0005]
supersedes: null
code:
  repo: SpillwaveSolutions/wiki_ticket_sdd
  commit: 3898aa810e225349667c0e88373d6378d1d4e5c0
---

# Field-level conflict detection when folding the log

**Status: accepted** by Richard Hightower on 2026-12-22. Q-016 (decided 2026-12-21) moved FR-014 and FR-015 into release 1; they shipped in 0.25.1. This does not supersede ADR-0001.

## Context

Several workers can change one item at the same time. The log is an append-only bag of events, git union-merges the files, and the fold is the only thing that decides what the bag means (ADR-0001). For a scalar field the fold is last-writer-wins: events sort by ULID, and each `set` replaces the field.

That rule already does the right thing for two different fields. A priority edit and a title edit both survive, in either order, because each write touches only its own field. It does the wrong thing for one field. Two different titles become one title, the one with the later ULID, and the fold records nothing. A conflict event exists, but only when someone appends one on purpose, and a later write to that field clears it.

The four-worker check recorded on planning-board issue 430 matches the code. Different-field updates survived all 24 combine orders. Two different title edits kept the later event in all 24, with no report. ULIDs are wall-clock derived, so the winner is whichever clock was ahead (worklog spec §6). The next reader acts on a value the other worker never agreed to.

FR-014 asks that every distinct-field change still be kept, whatever the combine order, and that the coordinator be told both changes and who made each. FR-015 asks that two different values for one field produce a conflict listing both values, their authors, and when each was made, in any of the 24 orders, and that two writes of the same value produce no conflict. Neither value is applied until someone chooses (TR-010, FR-016). FR-015 no longer assumes git branches. "Combine" means bringing the workers' changes together in any order.

PRs #456, #457, and #458 did not change this. They guard a parent close, make nightly compaction fold the archive, and teach the roadmap to see archived prerequisites. `fold.py` is unchanged since `daa9a04`, the commit the PRD read.

Set-valued fields are already a different rule. `labels` and `depends_on` use `add` and `del`, so two workers adding different labels do not clobber each other (spec §5.5). This decision does not touch that.

## Decision

Keep union merge, the append-only log, and per-field last-writer-wins for a single causal chain. Add a base check so two parallel scalar writes are not a chain.

Every new scalar `set` records the event it was written against: the `ev` of the write that produced the value the author saw. The fold then treats two `set`s of the same field as follows.

- One side changed the field, or the later event names the earlier event as its base. The later value stands. This is an ordinary edit, including one worker changing a title twice. The combine report names the field, the value, the actor, and the time. That is the "who made each" half of FR-014. Distinct fields keep today's last-writer-wins result.
- Both sides changed the field to the same value. The value stands. No conflict (FR-015).
- Both sides changed the field to different values, and neither event's base is the other event (they forked from the same earlier value, or from each other's siblings). Append one `conflict` event. List every distinct value with its actor and its timestamp. Apply none of them. The field stays at the shared base until a reasoned choice (FR-016, TR-010).
- One worker's events cannot be read. Do not fold the others into a result that looks complete. Report which worker's changes are missing (FR-014).

A conflict born this way stays open until an explicit resolution names it and gives a reason. A later `set` does not clear it merely by sorting later. That narrows spec §10.6 for this class of conflict. Section 10.6 still says a sync conflict (local versus tracker since `last_pushed_hash`) clears when a later event writes the field. Log-combine conflicts are a different cause, and clearing them on any later write would put last-writer-wins back.

Events already in the log have no base. They stay last-writer-wins. Re-folding history must not invent conflicts for writes that were accepted under ADR-0001.

The same `op: conflict` is reused. It still changes no field value. Its payload for this case names both writers. It does not pretend one of them is "remote".

## Consequences

- A coordinator combining four workers sees both a priority change and a title change, with who made each, in either order. Two titles produce a conflict in all 24 orders, and the item keeps the title from before the fork.
- Equal values stay quiet, which is what keeps the conflict report readable (R-002).
- ADR-0001 stands. Union merge still keeps every line. ADR-0005 stands. There is no custom merge driver. The check is in the fold, which is why it does not depend on a branch or on GitHub running a merge driver.
- Writers of scalar fields must record a base `ev`. A write with no base, including every event already in the log, remains last-writer-wins.
- Spec §10.6's "any later write clears the conflict" becomes false for a combine conflict. `worklog resolve` today writes a plain update and relies on that clearing rule (`cmd_resolve`). Resolution of a combine conflict has to be a different event, one that names the conflict and carries the reason FR-016 requires, or the next ordinary update will either be blocked or will wipe the record.
- The folded item still does not store an actor per field. The report is built from the events. Compaction must keep the conflict events above the snapshot, which it already does for `_conflicts`.
- A corrupt line inside an otherwise readable log is still skipped (spec §6). "Cannot be read" in FR-014 means a worker's contribution is missing, not a single bad line.
- Choosing the winning value, and what happens to a change that arrives after the item has closed, stay FR-016 and FR-017. This decision only detects the disagreement and refuses to pick.

## Code this is grounded in

Read at `3898aa810e225349667c0e88373d6378d1d4e5c0` on `main`. `plugin/scripts/fold.py` is the same file as `bin/wiki-ticket/fold.py`.

- `bin/wiki-ticket/fold.py` `_apply_mutations` (lines 269–295). Each `set` does `item[field] = value`. The comment at lines 286–288 is spec §10.6: a write removes any earlier conflict on that field. The actor on the event is not copied onto the item.
- `bin/wiki-ticket/fold.py` `fold` (lines 334–336). `op: conflict` appends to `_conflicts` and continues. It changes no field.
- `docs/worklog-spec.md` §6 step 5 (line 323) states the rule as "per-field last-writer-wins". The paragraph after the algorithm says a fast clock wins ties. §5.5 (lines 285–293) is the add/del exception for labels and dependencies. §10.6 (lines 595–613) defines a conflict as both sides changed since `last_pushed_hash`, and says any later write clears it. That definition is the sync case, not two workers' log events.
- `bin/wiki-ticket/worklog` `cmd_conflict` (lines 485–493) and `cmd_resolve` (lines 496–509). A conflict is recorded only when this command, or the sync dispatcher, appends one. Resolve takes `local` or `remote`, writes a normal update, and does not ask for a reason.

The PRD's evidence line is the same code at `daa9a04` (`fold.py` lines 286–335). Those lines have not moved.

## Alternatives

- **Leave last-writer-wins in place.** Rejected for this PRD. Issue 430 and P-002 keep the silent loss in scope. The fast-clock tie-break that ADR-0001 accepted for v1 is the bug FR-015 names.
- **Detect only at a two-parent git merge.** Rejected as the mechanism. FR-015 was rewritten so it does not assume branches, and the acceptance check is 24 combine orders, not one merge. A `MERGE_HEAD` check cannot see a three-worker combine that is already one bag. A base `ev` can.
- **A CRDT, or a custom merge driver.** Already rejected by ADR-0001 and ADR-0005. The base check is a fold rule on events the log already stores.
- **Treat every pair of different values as a conflict, with no base.** Rejected. One worker setting a title and then correcting it would conflict with themselves.
