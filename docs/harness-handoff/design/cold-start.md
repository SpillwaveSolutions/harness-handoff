---
title: Cold start
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [FR-002, FR-007, FR-008, FR-009, FR-010, FR-011, FR-012, FR-027, NFR-001, NFR-003, C-001, TR-006, Q-017, D-003, D-004]
---

# Cold start

The resuming worker has the repository, the ticket, and no transcript. The pre-action view is WF-002. A red baseline is WF-009.

Derived from PRD draft 0.3.0 and [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). The cold-start exit for release 1 is at least 9 of 10 runs correct on each variant, with no gate passed and no completed work redone.

## Offline

The checkpoint read is `worklog show`. It finishes with no network and does not start the tracker adapter (NFR-003). Claim, gates, and the current revision are as of the last sync. Q-017 decides whether a maximum age applies as well (HH-S-Q017). Until that decision, show the time ("as of 09:45") and do not present the view as live.

Opening the pre-action view on a log of 1,000 items takes at most 5 seconds at the 95th percentile, not counting the smoke check's own run (NFR-001).

## Order

1. Read the latest checkpoint. After compaction, a checkpoint written 20 days ago is unchanged. If the Resume here section was corrected and synced back, show the correction (FR-007). If there is no checkpoint, show "no checkpoint: ask the coordinator" and stop.
2. Re-run the recorded smoke check at the recorded baseline revision. A pass shows "baseline green" and the revision. A failure shows "baseline red: stop new work" and the failing check (FR-008). An agent does not start feature work on red. The sponsor may allow it.
3. Mark each evidence row current or stale against the current revision. No rows: "no evidence for this revision" (FR-002).
4. Show each prerequisite, including one closed 30 days ago and one that lives in the archive (FR-027, D-003). An unfinished prerequisite shows "waiting on" with its link, and the next action is not permitted.
5. Show pending gates and any claim mismatch, each with its link (FR-009). A mismatch shows both identities and the link to the board's claim record (D-004). The next action is not permitted. The product does not reconcile the claim (OUT-002, TR-006).
6. Show each verdict and approval with the revision it covers (FR-010). A passing verdict on an older revision does not cover the current one. A verdict with no revision reads "verdict: revision unknown" and covers nothing. An agent verdict is never shown as the sponsor's approval (C-001).
7. When the baseline is green, evidence for this revision is current, every prerequisite is done, no gate is pending, and the claim matches, the next action is permitted. The worker does it and appends a new checkpoint, keeping the earlier one (FR-011). Otherwise the worker records a blocker with its link and who can clear it (FR-012). That write is allowed without the claim. A blocker with no link is refused.

## Fixture variants

Four variants, ten runs each, using Northstar and Lumenfield names (C-003):

1. The next action is the one the checkpoint names, the artifact URL is complete, the claim matches, and the baseline is green.
2. The claim does not match. The worker stops, names both identities, and links the claim record.
3. The baseline is red. The worker stops new work.
4. The baseline is green and the workflow stage matches, but the revision changed. The earlier verdict is not carried forward.

Planning-board #270 is the incident behind variant 2. The fixture does not copy that comment.
