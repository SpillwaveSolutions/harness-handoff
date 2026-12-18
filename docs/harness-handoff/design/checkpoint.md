---
title: Checkpoint
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [FR-001, FR-007, FR-011, FR-012, NFR-004, NFR-005, NFR-006, NFR-007, C-003, C-004, TR-001]
---

# Checkpoint

The checkpoint is the structured record on a work item that a resuming worker reads instead of a transcript. Release 1 (HH-E-001) starts here. The field schema is in `tech-docs/checkpoint-schema.md`. The tracker rendering is in `resume-here-sync.md`.

Derived from PRD draft 0.3.0 and [planning-board #430](https://github.com/SpillwaveSolutions/planning-board/issues/430). Re-derive if the PRD changes.

## Parts

Required on every checkpoint a worker records:

- **Baseline.** The revision that last passed its smoke check, the check command, the result (green or red), and when it ran.
- **Revision.** The current artifact as a full URL plus the exact revision. A bare number such as "PR #5" is refused with "give the full link" (FR-001).
- **Next.** Exactly one next action, or exactly one blocker. A blocker has text, a link to the authoritative record, and who can clear it. Two next actions are refused with "name one next action or one blocker" (FR-001, TR-001).
- **Evidence.** Zero or more rows. Each row has the check, the result, the revision it ran on, and a link. A row is stale when its revision is not the checkpoint's current revision (FR-002).
- **Who and when.** The worker who wrote it, and the time.

Shown before acting, from records the checkpoint points at:

- **Gates.** Each pending gate, the revision it covers, its link, and the time those records were last brought back.
- **Claim.** Who holds the claim, who is reading, whether they match, and a link to the board's claim record. The product reports a mismatch. Reconciling it stays on the board (OUT-002, TR-006).
- **Prerequisites.** Each dependency, done or waiting, including items closed long ago and items that have moved to the archive (FR-027, D-003).
- **Verdicts and approvals.** Each with the revision it covers. A verdict with no revision covers nothing. A verdict is never shown as covering a later revision (FR-010).

Optional:

- **factory_ref.** A workflow stage reference. The product does not run the workflow (OUT-003). It may also record what each imported worker or blueprint resolved to on that run, and which gates applied (#156), so evidence for blueprint A is never read as covering blueprint B.
- **links.** PRD, ADR, design.

## Rules

- A credential or token is refused with "remove the secret", and nothing is stored (FR-001, NFR-006).
- The checkpoint carries only its listed parts. It does not carry transcript text (NFR-007).
- The checkpoint is a place to resume. Approvals and claims keep their own authoritative records (TR-005, TR-006).
- Recording a next action requires the claim. The refusal names the holder and says the worker may record a blocker instead (FR-011). Recording a blocker does not require the claim (FR-012). A blocker with no link is refused with "link the authoritative record".
- A new checkpoint is appended. Earlier checkpoints stay on the item (FR-011). Compaction keeps them for an open item, and also keeps open conflicts, unresolved blockers, unsynced changes, and referenced prerequisites (NFR-004). Issue 430's earlier note that compaction would keep only the latest checkpoint is superseded by FR-011 and NFR-004.
- A ticket with no checkpoint reads "no checkpoint: ask the coordinator". The product invents no next action (FR-007).
- When a session ends, every ticket still in progress that the session changed either has a checkpoint from that session or is marked "no checkpoint" until its next checkpoint, and the next session is told (FR-032). The session's changes are the log events added since the commit it started from. The mark is an event in the log, so it survives a round trip and reaches the coordinator through the same log.
- Public fixtures use the Northstar and Lumenfield sample names and carry no live client facts (C-003). Planning-board #270 is the shape of the cold-start fixture (a bare pull-request number and a claim mismatch), not text to copy.
- Q-004 still decides how long a closed item's last checkpoint stays in the local log. Until then, NFR-005's provisional bar stands: recoverable on day 7 inside a 14-day window, and on day 30 from the archive. The archive is never deleted (C-004).
