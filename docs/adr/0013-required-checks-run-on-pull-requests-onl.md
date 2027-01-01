---
id: 13
slug: required-checks-run-on-pull-requests-onl
title: Required checks run on pull requests only
date: 2027-01-01
status: accepted
git_hash: "3503609437b440dfbeeb6c1ae778bf8de60ce018"
wiki_key: adr/0013-required-checks-run-on-pull-requests-onl
truth_state: current
---

# ADR-0013: Required checks run on pull requests only

<!-- body is written once; only status/superseded_by change after acceptance -->

## Context

`worklog-invariants` ran on every push and on every pull request. A commit on
an open pull request was tested twice, and each merge tested `main` once more.
ADR-0011 counted on that last run: it gave every merge commit on `main` its
own check history. In December 2026 the runs used up the Actions budget, and
the workflow was turned off.

## Decision

`invariants` and `coverage` run on the `pull_request` event only, plus manual
runs. The run on `main` after a merge is gone. The rest of ADR-0011 stands.

This is safe only while the ruleset on `main` keeps these three rules:

1. **Branches must be up to date.** The merge result that the pull request
   tested is then the content that `main` gets.
2. **Nobody can bypass the rules.** Every change to `main` has a tested pull
   request.
3. **Merge commits only.** The commit that lands is the kind that was tested
   (ADR-0008).

If one of them is dropped, put the `push` trigger for `main` back first.

## Consequences

- A merge commit on `main` has no check results of its own. Look at its pull
  request.
- Compaction and derived-docs pull requests get their checks from their own
  `pull_request` run, because the bot opens them with a maintainer PAT.
- The compaction job no longer runs the suites. If compaction breaks one, its
  pull request turns red, and so does the next one until the cause is fixed.
  Somebody has to watch for that.
- A suite failure shows in `coverage` only. Both checks are required, so it
  blocks the merge as before.
- The live design docs describe the old runs until the next release
  regenerates them.

## Alternatives

- **Keep the run on `main` and drop the one on branches.** It tests the same
  content as the pull request, after it is too late to stop the merge.
- **A merge queue.** It tests waiting pull requests together and would also
  cut the runs that each compaction costs the others. It is a larger change
  and stays open as 01MAG3ZM3H0WQ5HF57192630VZ.
