---
id: 12
slug: harness-handoff-replaces-wiki-ticket-sdd
title: harness-handoff replaces wiki_ticket_sdd in a one-time move
date: 2026-12-16
status: accepted
git_hash: "8d3186ee6e37636f6785995103011a6b5fdc6108"
deciders: [rick]
tags: [fork, process]
wiki_key: adr/0012-harness-handoff-replaces-wiki-ticket-sdd
truth_state: current
---

# ADR-0012: harness-handoff replaces wiki_ticket_sdd in a one-time move

<!-- body is written once; only status/superseded_by change after acceptance -->

## Context

Q-002 asked whether Harness Handoff is a fork of wiki_ticket_sdd or a set
of changes made upstream. Richard Hightower decided it on 2026-12-12, and
the build plan records it (`plans/harness-handoff-build.plan.md`, "Q-002,
recorded", HH-T-Q002 #95 and HH-S-Q002 #32). The decision was not in
`docs/adr/` or in `13-open-questions.md`, so a review on 2026-12-16 read
the fork as undeclared. This ADR puts the decision where readers look for
it.

The import commit (`3400153`) brought in wiki_ticket_sdd `5964d42`, which
is tag `v0.24.14` (`cf7aab6`) plus the design-freeze note. Release v0.25.0
(2026-12-13) then added the checkpoint, Resume here sync, cold read,
pre-action view, and `worklog smoke` here only.

## Decision

The move is one-time. wiki_ticket_sdd cuts a final release and takes no
more changes, and harness-handoff does not keep merging from it. All
further work, including fixes to the inherited worklog code, happens in
this repository.

## Consequences

- There is no upstream merge procedure, and none is needed. Commits that
  land in wiki_ticket_sdd after `5964d42` (such as the `581a0af`
  compaction on 2026-12-13) are not brought over.
- `.work/config.yml` still names `SpillwaveSolutions/wiki_ticket_sdd` as
  the ticketing project and wiki. It should point at this repository.
- wiki_ticket_sdd's README should say that work moved here, so users of the
  plugin find the newer releases.
- The `bin/wiki-ticket/` and `plugin/scripts/` mirrors stay identical;
  `tests/test_plugin.py` enforces it.

## Alternatives

- **Make the changes upstream in wiki_ticket_sdd.** Not chosen: the
  harness work encodes sponsor decisions that do not belong in the generic
  tool.
- **A fork that keeps merging from upstream.** Not chosen: two live
  copies of the same large files would need a merge at every release.
