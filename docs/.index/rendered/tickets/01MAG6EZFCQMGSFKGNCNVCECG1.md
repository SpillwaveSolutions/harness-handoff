# Stop done.jsonl from growing for a closed item with an open conflict

`01MAG6EZFCQMGSFKGNCNVCECG1` · task/bug · **in-progress**

Each compaction writes the snapshot and the conflicts of a closed item with an open conflict again, and keeps the old lines in done.jsonl.
