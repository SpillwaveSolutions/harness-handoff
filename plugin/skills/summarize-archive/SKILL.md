---
name: summarize-archive
metadata:
  version: "0.25.3"
description: Manually roll worklog archive entries older than two calendar months into a Markdown summary.
---

From the project root, run `bin/wiki-ticket/worklog summarize-archive`. Pass `--months N` to override the two-month default. The UTC cutoff includes the time of day and clamps to the last day of a shorter month. Entries exactly at the cutoff stay in the archive.

Read the moved tickets in `.work/archive-summary.md`. Each heading identifies a dated record and its linked tracker when available. The indented event beneath it preserves the complete checkpoint for worklog readers. Commit the summary and `.work/archive.jsonl` together. Repeating the command only moves entries that have since aged out.
