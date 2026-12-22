# Evidence audit for Release 2

`01MAFGZTB5XZJ9YR45126AH2TF` · epic/feature · **open**

Evidence audit for Release 2

## Children

- [[Ticket-01MAFGZTBG6YN9D345MMKZQXVM]] Refuse closing a task with acceptance criteria and no current evidence — Refuse closing a task with acceptance criteria and no current evidence (done)
- [[Ticket-01MAFGZTBG6YN9D345MMKZQXVP]] Add a read-only audit of the evidence behind each close — Release 2 is finished when the next 20 tickets have closed on evidence. (in-progress)
- [[Ticket-01MAFGZTBG6YN9D345MMKZQXVR]] Work the next 20 tickets through checkpoints and independent verdicts — Work the next 20 tickets through checkpoints and independent verdicts (in-progress)
- [[Ticket-01MAFGZTBG6YN9D345MMKZQXVT]] Run the audit after the 20th close and publish every result — Run the audit after the 20th close and publish every result (open)
- [[Ticket-01MAFR9M20ZM4CXWH22RZD7746]] Tell an empty answer about one ticket from an unreadable one — When a sync retries a close, some trackers answer a question about a deleted ticket with success and no text. (in-progress)
- [[Ticket-01MAFR9M52R1G2F6D9VZ6J80YM]] Name the closes the evidence audit did not judge — The audit counts the closes that came after the target number of tickets, but it does not name them, and it does not mention closes from before the start date. (open)
- [[Ticket-01MAFR9M7N9FKCHAG6ZGR6VE3F]] Test the evidence audit on a fixed copy of real logs — One test reads this repository's live logs, so its result depends on what is in them on that day. (in-progress)
- [[Ticket-01MAFR9MA1Y6ZT54TMH45JX549]] Test close results through merge-rescue — When one branch has compacted the log and another still has the original lines, merge-rescue writes the lost lines again. (in-progress)
- [[Ticket-01MAFT5A5HE5S04ZM47J0GPA5D]] Refuse a done status set by hand with ingest — worklog ingest is for changes from a tracker. (in-progress)
- [[Ticket-01MAFT5A84BQF1FC65B2KD7P4Y]] Give the evidence audit's functions clearer names — Names such as words, note, bare and stands in the audit and in the fold are short and do not say what they do. (in-progress)
- [[Ticket-01MAFV1Z8YGX5A3VA9221NM3PM]] Split the archive pruning in compaction into smaller steps — The function that drops spare archive lines reads the archive, finds the newest snapshots, picks candidates, gathers the other events and tests each candidate, all in one body. (in-progress)
- [[Ticket-01MAFVP1WJEYK2MQR0NGS8PJ6S]] Bound the time that archive pruning takes with a test — Pruning folds an item again for each archive line it might drop, with every compaction mark. (in-progress)
- [[Ticket-01MAFWZMN6Z0HHF95QS081TQ9V]] Make a late cancel read the same before and after a compaction — When a branch brings in an old canceled state of an item, the evidence audit can finish or not finish depending on whether an older copy was already cleaned out of the archive. (in-progress)
- [[Ticket-01MAFWZMQXG63DPBEJV746NZJT]] Ignore a hand-written change to the recorded close results — The record of what each close rested on should only grow. (in-progress)
- [[Ticket-01MAG003NDTG8NS68M7JCPACZD]] Keep the time an item was last not done in its snapshot — When the log is compacted, a cancel and a later close become one line, and the time of the cancel is lost. (in-progress)

Progress: 1/15 done
