# Split the archive pruning in compaction into smaller steps

`01MAFV1Z8YGX5A3VA9221NM3PM` · task/ops · **in-progress**

The function that drops spare archive lines reads the archive, finds the newest snapshots, picks candidates, gathers the other events and tests each candidate, all in one body.

## Hierarchy

- epic: [[Ticket-01MAFGZTB5XZJ9YR45126AH2TF]] Evidence audit for Release 2 — Evidence audit for Release 2
