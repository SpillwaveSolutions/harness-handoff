# Release 2 evidence audit

The audit passed on 2026-12-23: all 20 tickets closed since the window opened rest on passing evidence and an accepting verdict for the revision they closed on. None of the 20 was a forced close, which is what the plan calls an override. The sponsor approved closing epic #2 the same day, on a decision card.

It ran `worklog audit --since 2026-12-22T23:31:21Z` on main at `bbe7989` and exited 0. The plan is [2026-12-22-release-2-evidence-audit](../plans/2026-12-22-release-2-evidence-audit.md), for objective O-004.

## The 20 closes

| # | Ticket | Title | PR | Revision | Verdict by (council) |
| --- | --- | --- | --- | --- | --- |
| 1 | `01MAFWZMQXG63DPBEJV746NZJT` | Ignore a hand-written change to the recorded close results | #247 | `64335cba` | claude seat, consolidator, host |
| 2 | `01MAFR9M20ZM4CXWH22RZD7746` | Tell an empty answer about one ticket from an unreadable one | #247 | `64335cba` | claude seat, consolidator, host |
| 3 | `01MAFR9M7N9FKCHAG6ZGR6VE3F` | Test the evidence audit on a fixed copy of real logs | #247 | `64335cba` | claude seat, consolidator, host |
| 4 | `01MAFWN7P6HVB1M4SPNMRZK8XD` | Cover items with acceptance criteria in the close --force help | #247 | `64335cba` | host, claude seat |
| 5 | `01MAFWN7S3CX5TW0J3BH9YSTJ4` | Replace the old post-merge job name in messages and comments | #247 | `64335cba` | host |
| 6 | `01MAFWN7KHTV9SAWEP0KN12AGE` | Make init's compaction note right when the old workflow is kept | #247 | `64335cba` | claude seat, consolidator, host |
| 7 | `01MAFT5A5HE5S04ZM47J0GPA5D` | Refuse a done status set by hand with ingest | #247 | `64335cba` | host |
| 8 | `01MAFGZTBG6YN9D345MMKZQXVP` | Add a read-only audit of the evidence behind each close | #247 | `64335cba` | host |
| 9 | `01MAG39JKY3A9MEE2ETB1B16WG` | Repeated compaction hides a change that a branch still has to merge | #248 | `26b7ff41` | host, claude seat, grok seat |
| 10 | `01MAFT5A84BQF1FC65B2KD7P4Y` | Give the evidence audit's functions clearer names | #249 | `91b97862` | host (Mac session) |
| 11 | `01MAFVP1WJEYK2MQR0NGS8PJ6S` | Bound the time that archive pruning takes with a test | #249 | `91b97862` | host (Mac session) |
| 12 | `01MAG2DVDKAM0JPPB3P6Q15RBM` | merge-rescue stops when a branch changed an open item that main compacted | #249 | `91b97862` | host (Mac session) |
| 13 | `01MAFR9MA1Y6ZT54TMH45JX549` | Test close results through merge-rescue | #249 | `91b97862` | host (Mac session) |
| 14 | `01MAG2M5YDW8CGW3K98BBMYR8K` | Ignore a close result that names another close | #249 | `91b97862` | host (Mac session) |
| 15 | `01MAG2M65M8KQ8QNDFEQNP1QCN` | Compact a log whose not_done_at is not text | #249 | `91b97862` | host (Mac session) |
| 16 | `01MAG2M6CKH4X2XFW1PF300D2R` | Test an empty tracker answer through the fake tracker | #249 | `91b97862` | host (Mac session) |
| 17 | `01MAG3ZKTJZR48HX4DT2FTFRF4` | Keep the copy of an open conflict in place with its snapshot | #249 | `91b97862` | host (Mac session) |
| 18 | `01MAG6EZFCQMGSFKGNCNVCECG1` | Stop done.jsonl from growing for a closed item with an open conflict | #249 | `91b97862` | host (Mac session) |
| 19 | `01M73MV8GGW2N7Z8J71NGMQXDJ` | Install the CLI under bin/wiki-ticket | #249 | `91b97862` | host (Mac session) |
| 20 | `01MAG04DDYR8XHY730SSMRW3JV` | Keep wiki publishes from overwriting the hand-written Home and Roadmap | #252 | `aaf686b3` | claude, grok and host (codex's fail overruled) |

The host is the session on the sponsor's Mac that runs the council. It is a separate Claude session from the worker, on the same model, and the claude seat uses that model too. For rows 10 to 19, the council's seats voted at `b78c37e`, where codex failed rows 14 and 17. Only the host checked those ten rows at the revision they closed on, `91b97862`.

## What the result does not prove

- **Failed tickets stayed open and are not in the count.** The council turned down five tickets that were first in these batches, and others took their place. 20 of 20 is not a success rate for all the work tried.
- **One worker did all 20.** Claude did the work and typed in every verdict that the council gave. The audit shows this, and cannot prove that the named reviewer said it.
- **A disagreement is not in the pass mark.** In rows 14, 17 and 20 the codex seat voted to fail, and the host overruled it.
- **13 of the 20 rest on the host alone at the revision they closed on.** They are rows 5, 7 and 8, and rows 10 to 19. The seats voted on rows 10 to 19 only at the earlier `b78c37e`.
- **Row 20 closed with a known defect.** Some valid ways to write the list of hand-written pages are dropped without a message, and those pages are then offered for publish. `01MAGA1AYMYPWJAQ3987PAZBWY` holds the fix, which must come before the next release.
- **Most tickets are about the work log itself.** The audit has not been tried on product work, on several workers at once, or in another repository.
- **The Release 2 subtasks themselves are not in the 20.** 18 of them finished before checkpoints were in use, and the harness log has no verdict or evidence for them. Their proof is in the pull requests. The next section says how the epic's close is recorded.
- **A close written into the log by hand can pass** (`01MAG6EZCC4KG2E98A1KM3S72A`).
- **One order of merges reads differently**: a canceled state that arrives after an open item was compacted no longer stops the audit (`01MAG6EZ9F5XKW494TYHB0M1W5`). The audit of this log reads the same before and after a compaction.

- **Later closes are counted, not named.** At the head of the pull request that adds this report, the audit gives the same 20 results and one more line: "Not judged: 2 later closes, past the target". They are the two tasks of the audit plan that this pull request closes. The audit also does not mention closes from before the start date (`01MAFR9M52R1G2F6D9VZ6J80YM`).
- **The archive has no size limit.** The audit relies on it to keep every snapshot of a closed item, and nothing bounds how many there are (`01MAG7SY9RW08D8KRVEQA3NPKV`).

## How the epic's close is recorded

The harness log records the close of the epic, `01M9PHYJ4A818GEJHEDCK9XEF8`, as a forced close by the sponsor, because of the 18 subtasks above. It is not one of the 20 counted closes, and the count does not restart for it: the audit covers the `.work` log, and the epic is in the harness log.

- **The approval.** On 2026-12-23 the sponsor approved closing the epic on one decision card, and chose "Record it under my name" for this forced close on a second. Claude typed the command as `RichardHightower`.
- **The words "no sponsor's approval" in the event.** The command stores only the forced close when `--force` and `--approve` are given together and subtasks are not ready. The approval is in the event's resolution. `01MAHMZRD9E13DHRZT0V0FQ1Q6` asks whether to store both.
- **What it passed over.** The event names 12 of the 18 subtasks, each with "no verdict" and "evidence none", and counts 12 more problems. Those belong to the other six: `01M9PHYVH0S9HZFH01YYEC2R01`, `01M9PHYVNR3PM5SAPCC1EH4G2A`, `01M9PHYVZ7HJXX46GD4ZMMR6AC`, `01M9PHYW3W7G5SDB38MPV31P37`, `01M9PHYWDMHKQTD4S2555FWDBN` and `01M9PHYWJJCSJNY2XXBDHWJAA1`.

The audit plan shows as completed, while its own epic, `01MAFGZTB5XZJ9YR45126AH2TF`, stays open on purpose for the follow-up tickets under it.

## Tickets the council turned down

| Ticket | State |
| --- | --- |
| `01MAFWZMN6Z0HHF95QS081TQ9V`, `01MAG003NDTG8NS68M7JCPACZD` | Wait for the decision in `01MAG6EZ9F5XKW494TYHB0M1W5` |
| `01MAG7SY5KH4S5AR36718WSJ5N` | One case left, about changes that merge late |
| `01MAG1JJ6BAHHK9T08VE8K8PXZ` | The plan hook and `wiki-publish` must be narrowed first |
| `01MAFV1Z8YGX5A3VA9221NM3PM` | Three tests changed, and its criterion says none do |

## Full output on main at `bbe7989`

```text
Audit of closes: 20 counted on 20 tickets, target 20 tickets
pass: 01MAFWZMQXG63DPBEJV746NZJT  Ignore a hand-written change to the recorded close results
  closed 2026-12-22, revision 64335cba75d7f5f8031c9c2b4ad3a53f17b0069a
  pass by council: claude seat, consolidator, host at 64335cba; recorded by claude, who held the work
pass: 01MAFR9M20ZM4CXWH22RZD7746  Tell an empty answer about one ticket from an unreadable one
  closed 2026-12-22, revision 64335cba75d7f5f8031c9c2b4ad3a53f17b0069a
  pass by council: claude seat, consolidator, host at 64335cba; recorded by claude, who held the work
pass: 01MAFR9M7N9FKCHAG6ZGR6VE3F  Test the evidence audit on a fixed copy of real logs
  closed 2026-12-22, revision 64335cba75d7f5f8031c9c2b4ad3a53f17b0069a
  pass by council: claude seat, consolidator, host at 64335cba; recorded by claude, who held the work
pass: 01MAFWN7P6HVB1M4SPNMRZK8XD  Cover items with acceptance criteria in the close --force help
  closed 2026-12-22, revision 64335cba75d7f5f8031c9c2b4ad3a53f17b0069a
  pass by council: host, claude seat at 64335cba; recorded by claude, who held the work
pass: 01MAFWN7S3CX5TW0J3BH9YSTJ4  Replace the old post-merge job name in messages and comments
  closed 2026-12-22, revision 64335cba75d7f5f8031c9c2b4ad3a53f17b0069a
  pass by council: host at 64335cba; recorded by claude, who held the work
pass: 01MAFWN7KHTV9SAWEP0KN12AGE  Make init's compaction note right when the old workflow is kept
  closed 2026-12-22, revision 64335cba75d7f5f8031c9c2b4ad3a53f17b0069a
  pass by council: claude seat, consolidator, host at 64335cba; recorded by claude, who held the work
pass: 01MAFT5A5HE5S04ZM47J0GPA5D  Refuse a done status set by hand with ingest
  closed 2026-12-22, revision 64335cba75d7f5f8031c9c2b4ad3a53f17b0069a
  pass by council: host at 64335cba; recorded by claude, who held the work
pass: 01MAFGZTBG6YN9D345MMKZQXVP  Add a read-only audit of the evidence behind each close
  closed 2026-12-22, revision 64335cba75d7f5f8031c9c2b4ad3a53f17b0069a
  pass by council: host at 64335cba; recorded by claude, who held the work
pass: 01MAG39JKY3A9MEE2ETB1B16WG  Repeated compaction hides a change that a branch still has to merge
  closed 2026-12-23, revision 26b7ff417bef1c951d8b9400ec4cf930bfa86bc8
  pass by council: host, claude seat, grok seat at 26b7ff41; recorded by claude, who held the work
pass: 01MAFT5A84BQF1FC65B2KD7P4Y  Give the evidence audit's functions clearer names
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAFVP1WJEYK2MQR0NGS8PJ6S  Bound the time that archive pruning takes with a test
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAG2DVDKAM0JPPB3P6Q15RBM  merge-rescue stops when a branch changed an open item that main compacted
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAFR9MA1Y6ZT54TMH45JX549  Test close results through merge-rescue
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAG2M5YDW8CGW3K98BBMYR8K  Ignore a close result that names another close
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAG2M65M8KQ8QNDFEQNP1QCN  Compact a log whose not_done_at is not text
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAG2M6CKH4X2XFW1PF300D2R  Test an empty tracker answer through the fake tracker
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAG3ZKTJZR48HX4DT2FTFRF4  Keep the copy of an open conflict in place with its snapshot
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAG6EZFCQMGSFKGNCNVCECG1  Stop done.jsonl from growing for a closed item with an open conflict
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01M73MV8GGW2N7Z8J71NGMQXDJ  Install the CLI under bin/wiki-ticket
  closed 2026-12-23, revision 91b978623045f91672a359bebe835c5b6b9ca202
  pass by council: host (Mac session) at 91b97862; recorded by claude, who held the work
pass: 01MAG04DDYR8XHY730SSMRW3JV  Keep wiki publishes from overwriting the hand-written Home and Roadmap
  closed 2026-12-23, revision aaf686b3c573bc4a0afb6b21ecc2c8f4e72580bf
  pass by council: claude, grok and host (codex's fail overruled) at aaf686b3; recorded by claude, who held the work
Result: passed, every counted close rests on current evidence or a sponsor's approval
```
