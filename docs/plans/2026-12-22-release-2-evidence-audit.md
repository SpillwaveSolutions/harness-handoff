---
date: 2026-12-22
slug: release-2-evidence-audit
title: Evidence audit for Release 2
epic: 01MAFGZTB5XZJ9YR45126AH2TF
items: [01MAFGZTBG6YN9D345MMKZQXVM, 01MAFGZTBG6YN9D345MMKZQXVP, 01MAFGZTBG6YN9D345MMKZQXVR, 01MAFGZTBG6YN9D345MMKZQXVT]
git_hash: "6d5292bea4bb74c9ffda333055a63a0e9331e5d6"
merged_in: c62a7293451a1d65db2e2135b9f4f618ee4d4e04
---


# Evidence audit for Release 2

The sponsor approved this plan on 2026-12-22. Release 2 (epic #2) needs proof
that every close cites evidence for the revision it covers: 100% of at least
20 closures (objective O-004). None of the 111 finished items in the harness
log has a checkpoint, so an audit of past closes would fail. The audit
therefore covers the next 20 tickets closed in this repository.

## Decisions

- **Where.** The glossary defines the pilot as Release 1 used on the planning
  board. The sponsor chose to run it in harness-handoff instead, because the
  next work happens here and its log is already here. The glossary changes to
  match.
- **Which closes need evidence.** An item with acceptance criteria. The
  sponsor decided on 2026-12-13 (Q-005) that such a close requires a citation,
  but `worklog close` checks evidence only for parents.
- **How strict.** The same line as the parent close (FR-028): stale or failing
  evidence always refuses. Missing evidence refuses only where
  `handoff.sponsors` is set, so a repository that keeps no checkpoints closes
  as before. The sponsor can override with `--force`, which is recorded.
- **What the audit passes.** Every check passed on the closed revision, an
  accepting verdict for that revision from somebody who did not do the work,
  and for a parent the sponsor's name and date with no subtask changed since.
  An override counts as a failure. One failure restarts the count.

## Alternatives not chosen

- Audit past closes. They would fail, because the proof is in pull requests
  and not in the log.
- Run it on the planning board. It needs access to that repository, and the
  work there starts later.

## Tasks

- [ ] (P1) Refuse closing a task with acceptance criteria and no current evidence
- [ ] (P1) Add a read-only audit of the evidence behind each close
- [ ] (P2) Work the next 20 tickets through checkpoints and independent verdicts
- [ ] (P2) Run the audit after the 20th close and publish every result
