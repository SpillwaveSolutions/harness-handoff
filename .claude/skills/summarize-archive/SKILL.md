---
name: summarize-archive
metadata:
  version: "0.25.4"
description: Manually roll worklog archive entries older than two calendar months into a Markdown summary.
---

**Before the first run, check that every copy is upgraded.** Version 0.25.3 and older cannot see summarized items. If one compacts the log after a late change to such an item, the item loses its status, parent and kind. The plugin on every machine, the `bin/wiki-ticket` copy in every clone and open branch (`/worklog:init`), and the copy that CI runs from `main` must all have this command. The command stops until you confirm this with `--every-copy-upgraded`. Pass the flag only when you checked each copy or the user told you that all are upgraded. Otherwise ask the user first.

From the project root, run `bin/wiki-ticket/worklog summarize-archive --every-copy-upgraded`. Pass `--months N` to override the two-month default. The UTC cutoff includes the time of day and clamps to the last day of a shorter month. Entries exactly at the cutoff stay in the archive.

The age counts from the entry's own `ts`, which is when compaction recorded the closed item, not from when it moved to the archive. With the default retention, tasks reach the archive after 90 days, so the next run moves nearly all of them.

Read the moved tickets in `.work/archive-summary.md`. Each heading identifies a dated record and its linked tracker when available. The indented event beneath it preserves the complete checkpoint for worklog readers. Commit both files together, and name a work item in the message:

    git add -f .work/archive.jsonl .work/archive-summary.md

`git add -u` leaves out a new summary file. The pre-commit hook refuses that commit, because the moved entries would be missing for everyone else.

Repeating the command only moves entries that have since aged out.
