---
title: Sync and fold
status: draft
prd: ../prd.md
prd_version: "0.3.0"
traces: [FR-003, FR-004, FR-005, FR-006, FR-014, FR-015, FR-016, FR-017, FR-018, FR-026, FR-028]
---

# Sync and fold

How the Resume here block, same-field conflicts, late events, duplicates, and parent close behave. This is the contract for the feature tasks. The ADR worker owns the decision records for field-level conflicts (FR-014, FR-015), the body round trip (FR-005, FR-026), and duplicate create (FR-018). If an ADR lands with a different mechanism, follow the ADR and update the tasks.

Derived from PRD draft 0.3.0.

## Resume here hash

On a successful push of the block, store `block_hash` and `synced_at` on the item.

On the next sync, read the delimited block from the tracker:

| Tracker block | Local checkpoint since `synced_at` | Result |
| --- | --- | --- |
| Same hash | unchanged | no fields replaced |
| Same hash | changed | push the rendered block; report the field change |
| Different hash, next action only | unchanged | ingest the next-action text; tracker text stays |
| Different hash, any other edit, or the block is missing | unchanged | conflict; do not restore or overwrite |
| Different hash | changed | conflict with both texts, authors, and times; tracker text stays |

A dry run (FR-006) computes the same table and writes nothing. The report lists every tracker field that would change, old value then new value, including the ticket text and the Resume here section.

A resolution (FR-026) stores the chosen text as the next action, stores the other text as a note on the conflict, and requires a non-empty reason. A missing reason and a whitespace-only reason are the same refusal: the report says "give a reason", the conflict stays open, and both texts remain. The sync report names who chose and why. A resolution that drops the other text is refused with "keep the other text as a note". When the remote text is the sponsor's, the holding worker's own text does not stand. Another field still resolves without a reason.

## Same-field fold

Each field write carries `base_ev`, the event id of the value it replaces, or empty when the field was unset.

On fold:

- The field's current event id equals `base_ev`: apply the write.
- The current event id differs and the new value equals the current value: apply nothing further, and do not open a conflict.
- The current event id differs and the values differ: append a conflict with both values, authors, and times, and do not apply the write.

Resolving (FR-016) applies the chosen value, marks the conflict resolved, and stores who and why. An empty reason is refused with "give a reason" and the conflict stays open.

If a worker's branch cannot be read, the combine reports that worker and applies no event from the batch (FR-014).

## Late events

After compaction, an event for an item that is still open applies, and the item shows who made the change (FR-017). An event for an item that has closed does not apply. It becomes a decision naming the item, the change, and the author. Closed history in the archive stays (C-004).

## Parent close

1. Refuse if any child is open, and name that child (D-001).
2. Refuse if any child's verdict revision is missing or is not that child's current revision, and name that child as stale (FR-028).
3. Otherwise require the approving identity to be the sponsor (C-001). Record the sponsor's name and the date on the close.

Q-005 may add a citation requirement to every close, including items that are not parents. Step 2 stays either way.

## Duplicate create

After a create, search for the item's marker.

- Two or more issues: the report lists every link and names the issue this run created as the proposed survivor (FR-018). Do not close the others.
- The list call fails: the report says duplicates could not be checked. Do not claim the create was unique.

The fake adapter must be able to hide a just-created issue from the second syncer's search until that run finishes (D-005).
