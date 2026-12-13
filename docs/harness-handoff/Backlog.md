# Backlog

Existing GitHub issues, in the order [the generated roadmap](Roadmap) lists them. No new issues. Closed items are omitted from the open tables: [#32](https://github.com/SpillwaveSolutions/harness-handoff/issues/32), [#39](https://github.com/SpillwaveSolutions/harness-handoff/issues/39), [#43](https://github.com/SpillwaveSolutions/harness-handoff/issues/43), [#44](https://github.com/SpillwaveSolutions/harness-handoff/issues/44), [#45](https://github.com/SpillwaveSolutions/harness-handoff/issues/45), [#46](https://github.com/SpillwaveSolutions/harness-handoff/issues/46), [#47](https://github.com/SpillwaveSolutions/harness-handoff/issues/47), [#49](https://github.com/SpillwaveSolutions/harness-handoff/issues/49), [#50](https://github.com/SpillwaveSolutions/harness-handoff/issues/50), and [#95](https://github.com/SpillwaveSolutions/harness-handoff/issues/95).

The build plan's import of Wiki Ticket SDD at `5964d42` has no GitHub issue. It comes before issue 40. Epics [#1](https://github.com/SpillwaveSolutions/harness-handoff/issues/1), [#2](https://github.com/SpillwaveSolutions/harness-handoff/issues/2), and [#3](https://github.com/SpillwaveSolutions/harness-handoff/issues/3) stay open until their release exits.

Work proceeds through Now, then Next. Later starts when the build plan says the previous release has exited. The out-of-scope questions stay unstarted. Their defaults are in the build plan.

## Now

### Safe handoff

1. [40](https://github.com/SpillwaveSolutions/harness-handoff/issues/40) Show the stored checkpoint on the ticket (task, P0, in progress; blocked by none)

## Next

### Safe handoff

1. [4](https://github.com/SpillwaveSolutions/harness-handoff/issues/4) Record a checkpoint on the ticket (story, P1, todo; blocked by none)

2. [6](https://github.com/SpillwaveSolutions/harness-handoff/issues/6) Sync the checkpoint to the tracker ticket as a Resume here section that people can read (story, P1, todo; blocked by none)

3. [9](https://github.com/SpillwaveSolutions/harness-handoff/issues/9) Read, in every sync report, each tracker field about to be replaced, with its old and new value (story, P1, todo; blocked by none)

4. [7](https://github.com/SpillwaveSolutions/harness-handoff/issues/7) See a conflict, with both texts and their authors, when the Resume here section changed on both sides (story, P1, todo; blocked by none)

5. [8](https://github.com/SpillwaveSolutions/harness-handoff/issues/8) Have a correction made to the Resume here section in the tracker kept, so the next worker reads it (story, P1, todo; blocked by none)

6. [48](https://github.com/SpillwaveSolutions/harness-handoff/issues/48) Treat a missing Resume here section as a conflict (task, P1, todo; blocked by none)

7. [29](https://github.com/SpillwaveSolutions/harness-handoff/issues/29) Resolve a conflict on the Resume here section by choosing which text stands (story, P1, todo; blocked by none)

8. [89](https://github.com/SpillwaveSolutions/harness-handoff/issues/89) Resolve a Resume here conflict without dropping either text (task, P1, todo; blocked by [48](https://github.com/SpillwaveSolutions/harness-handoff/issues/48))

9. [90](https://github.com/SpillwaveSolutions/harness-handoff/issues/90) Refuse a Resume here resolution that has no reason (task, P1, todo; blocked by [89](https://github.com/SpillwaveSolutions/harness-handoff/issues/89))

10. [10](https://github.com/SpillwaveSolutions/harness-handoff/issues/10) Open a ticket in a fresh session and read its checkpoint with no transcript (story, P1, todo; blocked by none)

11. [51](https://github.com/SpillwaveSolutions/harness-handoff/issues/51) Read the latest checkpoint offline after compaction and a round trip (task, P1, todo; blocked by [90](https://github.com/SpillwaveSolutions/harness-handoff/issues/90))

12. [52](https://github.com/SpillwaveSolutions/harness-handoff/issues/52) Refuse to invent a next action when no checkpoint exists (task, P1, todo; blocked by [51](https://github.com/SpillwaveSolutions/harness-handoff/issues/51))

13. [11](https://github.com/SpillwaveSolutions/harness-handoff/issues/11) Re-run the recorded smoke check at the recorded baseline revision and see whether the baseline is green or red (story, P1, todo; blocked by none)

14. [53](https://github.com/SpillwaveSolutions/harness-handoff/issues/53) Re-run the recorded smoke check at the recorded revision (task, P1, todo; blocked by [52](https://github.com/SpillwaveSolutions/harness-handoff/issues/52))

15. [54](https://github.com/SpillwaveSolutions/harness-handoff/issues/54) Show baseline green or baseline red (task, P1, todo; blocked by [53](https://github.com/SpillwaveSolutions/harness-handoff/issues/53))

16. [5](https://github.com/SpillwaveSolutions/harness-handoff/issues/5) See each piece of evidence marked current or stale for the ticket's current revision (story, P1, todo; blocked by none)

17. [41](https://github.com/SpillwaveSolutions/harness-handoff/issues/41) Mark evidence current or stale against the current revision (task, P1, todo; blocked by [54](https://github.com/SpillwaveSolutions/harness-handoff/issues/54))

18. [42](https://github.com/SpillwaveSolutions/harness-handoff/issues/42) Show an empty evidence list plainly (task, P1, todo; blocked by [41](https://github.com/SpillwaveSolutions/harness-handoff/issues/41))

19. [30](https://github.com/SpillwaveSolutions/harness-handoff/issues/30) See whether each prerequisite of the ticket is done, including prerequisites closed long ago (story, P1, todo; blocked by none)

20. [91](https://github.com/SpillwaveSolutions/harness-handoff/issues/91) Resolve open, closed, and archived prerequisites (task, P1, todo; blocked by [42](https://github.com/SpillwaveSolutions/harness-handoff/issues/42))

21. [92](https://github.com/SpillwaveSolutions/harness-handoff/issues/92) Name the unfinished prerequisite and block the next action (task, P1, todo; blocked by [91](https://github.com/SpillwaveSolutions/harness-handoff/issues/91))

22. [12](https://github.com/SpillwaveSolutions/harness-handoff/issues/12) See each pending gate and any claim mismatch, with a link, before acting (story, P1, todo; blocked by none)

23. [55](https://github.com/SpillwaveSolutions/harness-handoff/issues/55) Show gates and a claim mismatch with their links (task, P1, todo; blocked by [92](https://github.com/SpillwaveSolutions/harness-handoff/issues/92))

24. [56](https://github.com/SpillwaveSolutions/harness-handoff/issues/56) Stamp claim and gates with the last sync time (task, P1, todo; blocked by [55](https://github.com/SpillwaveSolutions/harness-handoff/issues/55))

25. [13](https://github.com/SpillwaveSolutions/harness-handoff/issues/13) See every verdict and approval with the revision it covers (story, P1, todo; blocked by none)

26. [57](https://github.com/SpillwaveSolutions/harness-handoff/issues/57) Bind each verdict and approval to one revision (task, P1, todo; blocked by [56](https://github.com/SpillwaveSolutions/harness-handoff/issues/56))

27. [58](https://github.com/SpillwaveSolutions/harness-handoff/issues/58) Show a revision-less verdict as covering nothing (task, P1, todo; blocked by [57](https://github.com/SpillwaveSolutions/harness-handoff/issues/57))

28. [14](https://github.com/SpillwaveSolutions/harness-handoff/issues/14) Record a new checkpoint after a permitted action, keeping the earlier one in the ticket's history (story, P1, todo; blocked by none)

29. [59](https://github.com/SpillwaveSolutions/harness-handoff/issues/59) Append a checkpoint after a permitted action (task, P1, todo; blocked by [58](https://github.com/SpillwaveSolutions/harness-handoff/issues/58))

30. [60](https://github.com/SpillwaveSolutions/harness-handoff/issues/60) Refuse a next-action write from a worker who does not hold the claim (task, P1, todo; blocked by [59](https://github.com/SpillwaveSolutions/harness-handoff/issues/59))

31. [15](https://github.com/SpillwaveSolutions/harness-handoff/issues/15) Stop at a blocker by recording it, its link, and who can clear it (story, P1, todo; blocked by none)

32. [61](https://github.com/SpillwaveSolutions/harness-handoff/issues/61) Record a blocker without holding the claim (task, P1, todo; blocked by [60](https://github.com/SpillwaveSolutions/harness-handoff/issues/60))

33. [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62) Refuse a blocker that has no link (task, P1, todo; blocked by [61](https://github.com/SpillwaveSolutions/harness-handoff/issues/61))

## Later

### Safe parallel updates

1. [16](https://github.com/SpillwaveSolutions/harness-handoff/issues/16) Delegate subtasks under a parent, each with its own holder and its own checkpoint (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

2. [63](https://github.com/SpillwaveSolutions/harness-handoff/issues/63) Create subtasks that name a parent, a holder, and an empty checkpoint (task, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

3. [64](https://github.com/SpillwaveSolutions/harness-handoff/issues/64) Refuse an unknown holder (task, P2, todo; blocked by [63](https://github.com/SpillwaveSolutions/harness-handoff/issues/63))

4. [17](https://github.com/SpillwaveSolutions/harness-handoff/issues/17) Change different fields of the same item in parallel and have every change kept (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

5. [65](https://github.com/SpillwaveSolutions/harness-handoff/issues/65) Keep distinct-field writes in either fold order (task, P2, todo; blocked by [64](https://github.com/SpillwaveSolutions/harness-handoff/issues/64))

6. [66](https://github.com/SpillwaveSolutions/harness-handoff/issues/66) Stop the combine when one worker's changes cannot be read (task, P2, todo; blocked by [65](https://github.com/SpillwaveSolutions/harness-handoff/issues/65))

7. [18](https://github.com/SpillwaveSolutions/harness-handoff/issues/18) See a conflict whenever parallel work gives one field two different values (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

8. [67](https://github.com/SpillwaveSolutions/harness-handoff/issues/67) Record a same-field conflict when two writes share a base and differ (task, P2, todo; blocked by [66](https://github.com/SpillwaveSolutions/harness-handoff/issues/66))

9. [68](https://github.com/SpillwaveSolutions/harness-handoff/issues/68) Skip the conflict when both workers wrote the same value (task, P2, todo; blocked by [67](https://github.com/SpillwaveSolutions/harness-handoff/issues/67))

10. [19](https://github.com/SpillwaveSolutions/harness-handoff/issues/19) Resolve a same-field conflict by choosing a value and recording who chose it and why (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

11. [69](https://github.com/SpillwaveSolutions/harness-handoff/issues/69) Resolve a conflict with a value, a person, and a reason (task, P2, todo; blocked by [68](https://github.com/SpillwaveSolutions/harness-handoff/issues/68))

12. [70](https://github.com/SpillwaveSolutions/harness-handoff/issues/70) Refuse a resolution that has no reason (task, P2, todo; blocked by [69](https://github.com/SpillwaveSolutions/harness-handoff/issues/69))

13. [20](https://github.com/SpillwaveSolutions/harness-handoff/issues/20) Have a late change reach an open item, or come back as a decision if the item has closed (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

14. [71](https://github.com/SpillwaveSolutions/harness-handoff/issues/71) Apply a late event onto an item that is still open (task, P2, todo; blocked by [70](https://github.com/SpillwaveSolutions/harness-handoff/issues/70))

15. [72](https://github.com/SpillwaveSolutions/harness-handoff/issues/72) Hold a late event for a closed item as a decision (task, P2, todo; blocked by [71](https://github.com/SpillwaveSolutions/harness-handoff/issues/71))

16. [21](https://github.com/SpillwaveSolutions/harness-handoff/issues/21) Read, in the same sync run, any duplicate tracker ticket a race created (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

17. [73](https://github.com/SpillwaveSolutions/harness-handoff/issues/73) Report both tickets and a proposed survivor in the same run (task, P2, todo; blocked by [72](https://github.com/SpillwaveSolutions/harness-handoff/issues/72))

18. [74](https://github.com/SpillwaveSolutions/harness-handoff/issues/74) Say when duplicates could not be checked (task, P2, todo; blocked by [73](https://github.com/SpillwaveSolutions/harness-handoff/issues/73))

19. [22](https://github.com/SpillwaveSolutions/harness-handoff/issues/22) See, for each subtask under review, the evidence for the revision named in the review request (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

20. [75](https://github.com/SpillwaveSolutions/harness-handoff/issues/75) Show the reviewer evidence judged against the requested revision (task, P2, todo; blocked by [74](https://github.com/SpillwaveSolutions/harness-handoff/issues/74))

21. [76](https://github.com/SpillwaveSolutions/harness-handoff/issues/76) Name the revision when no evidence matches it (task, P2, todo; blocked by [75](https://github.com/SpillwaveSolutions/harness-handoff/issues/75))

22. [23](https://github.com/SpillwaveSolutions/harness-handoff/issues/23) See, before approving a parent's close, each subtask's state, its verdict, and whether its evidence is current (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

23. [77](https://github.com/SpillwaveSolutions/harness-handoff/issues/77) Assemble the parent-close view (task, P2, todo; blocked by [76](https://github.com/SpillwaveSolutions/harness-handoff/issues/76))

24. [78](https://github.com/SpillwaveSolutions/harness-handoff/issues/78) Show a missing verdict as 'no verdict' (task, P2, todo; blocked by [77](https://github.com/SpillwaveSolutions/harness-handoff/issues/77))

25. [31](https://github.com/SpillwaveSolutions/harness-handoff/issues/31) Have a parent's close refused while any subtask is open or rests on stale evidence (story, P2, todo; blocked by [62](https://github.com/SpillwaveSolutions/harness-handoff/issues/62))

26. [93](https://github.com/SpillwaveSolutions/harness-handoff/issues/93) Refuse a parent close for an open or stale subtask (task, P2, todo; blocked by [78](https://github.com/SpillwaveSolutions/harness-handoff/issues/78))

27. [94](https://github.com/SpillwaveSolutions/harness-handoff/issues/94) Close the parent only with the sponsor's approval (task, P2, todo; blocked by [93](https://github.com/SpillwaveSolutions/harness-handoff/issues/93))

### Sponsor steering

28. [24](https://github.com/SpillwaveSolutions/harness-handoff/issues/24) See recent activity across tickets for a chosen window, 14 days by default (story, P2, todo; blocked by [94](https://github.com/SpillwaveSolutions/harness-handoff/issues/94))

29. [79](https://github.com/SpillwaveSolutions/harness-handoff/issues/79) Build a read-only activity view over existing events (task, P2, todo; blocked by [94](https://github.com/SpillwaveSolutions/harness-handoff/issues/94))

30. [80](https://github.com/SpillwaveSolutions/harness-handoff/issues/80) Show the empty window in words (task, P2, todo; blocked by [79](https://github.com/SpillwaveSolutions/harness-handoff/issues/79))

31. [25](https://github.com/SpillwaveSolutions/harness-handoff/issues/25) Leave a note on a published snapshot and receive an acknowledgement with an identifier (story, P2, todo; blocked by [94](https://github.com/SpillwaveSolutions/harness-handoff/issues/94))

32. [81](https://github.com/SpillwaveSolutions/harness-handoff/issues/81) Acknowledge a note on a published snapshot with an identifier (task, P2, todo; blocked by [80](https://github.com/SpillwaveSolutions/harness-handoff/issues/80))

33. [82](https://github.com/SpillwaveSolutions/harness-handoff/issues/82) Point a note on a replaced snapshot at the newer one (task, P2, todo; blocked by [81](https://github.com/SpillwaveSolutions/harness-handoff/issues/81))

34. [26](https://github.com/SpillwaveSolutions/harness-handoff/issues/26) Turn open annotations into a proposed change to the source document (story, P2, todo; blocked by [94](https://github.com/SpillwaveSolutions/harness-handoff/issues/94))

35. [83](https://github.com/SpillwaveSolutions/harness-handoff/issues/83) Propose a source change whose parts name their annotations (task, P2, todo; blocked by [82](https://github.com/SpillwaveSolutions/harness-handoff/issues/82))

36. [84](https://github.com/SpillwaveSolutions/harness-handoff/issues/84) Turn a note that needs a decision into an open question (task, P2, todo; blocked by [83](https://github.com/SpillwaveSolutions/harness-handoff/issues/83))

37. [27](https://github.com/SpillwaveSolutions/harness-handoff/issues/27) Accept or decline each part of a proposed change, giving a reason for each decline (story, P2, todo; blocked by [94](https://github.com/SpillwaveSolutions/harness-handoff/issues/94))

38. [85](https://github.com/SpillwaveSolutions/harness-handoff/issues/85) Record accept or decline per part (task, P2, todo; blocked by [84](https://github.com/SpillwaveSolutions/harness-handoff/issues/84))

39. [86](https://github.com/SpillwaveSolutions/harness-handoff/issues/86) Refuse a decline that has no reason (task, P2, todo; blocked by [85](https://github.com/SpillwaveSolutions/harness-handoff/issues/85))

40. [28](https://github.com/SpillwaveSolutions/harness-handoff/issues/28) Read a republished snapshot that shows every annotation still unresolved (story, P2, todo; blocked by [94](https://github.com/SpillwaveSolutions/harness-handoff/issues/94))

41. [87](https://github.com/SpillwaveSolutions/harness-handoff/issues/87) Carry unresolved annotations onto the new snapshot (task, P2, todo; blocked by [86](https://github.com/SpillwaveSolutions/harness-handoff/issues/86))

42. [88](https://github.com/SpillwaveSolutions/harness-handoff/issues/88) List notes whose text moved (task, P2, todo; blocked by [87](https://github.com/SpillwaveSolutions/harness-handoff/issues/87))

### Out of scope for now

43. [33](https://github.com/SpillwaveSolutions/harness-handoff/issues/33) Decide who owns the Resume here text in the tracker (story, P3, todo; blocked by none)

44. [34](https://github.com/SpillwaveSolutions/harness-handoff/issues/34) Decide how long a closed item's checkpoint stays in the local log (story, P3, todo; blocked by none)

45. [35](https://github.com/SpillwaveSolutions/harness-handoff/issues/35) Decide whether a close must cite evidence whenever the item has acceptance criteria (story, P3, todo; blocked by none)

46. [36](https://github.com/SpillwaveSolutions/harness-handoff/issues/36) Decide whether the wiki annotation loop is in release 3 (story, P3, todo; blocked by none)

47. [37](https://github.com/SpillwaveSolutions/harness-handoff/issues/37) Decide whether any parallel-safety work moves into release 1 (story, P3, todo; blocked by none)

48. [38](https://github.com/SpillwaveSolutions/harness-handoff/issues/38) Decide how stale a claim, a gate, and the current revision may be when resuming offline (story, P3, todo; blocked by none)

49. [96](https://github.com/SpillwaveSolutions/harness-handoff/issues/96) Record the decision for Q-003 (task, P3, todo; blocked by none)

50. [97](https://github.com/SpillwaveSolutions/harness-handoff/issues/97) Record the decision for Q-004 (task, P3, todo; blocked by none)

51. [98](https://github.com/SpillwaveSolutions/harness-handoff/issues/98) Record the decision for Q-005 (task, P3, todo; blocked by none)

52. [99](https://github.com/SpillwaveSolutions/harness-handoff/issues/99) Record the decision for Q-006 (task, P3, todo; blocked by none)

53. [100](https://github.com/SpillwaveSolutions/harness-handoff/issues/100) Record the decision for Q-016 (task, P3, todo; blocked by none)

54. [101](https://github.com/SpillwaveSolutions/harness-handoff/issues/101) Record the decision for Q-017 (task, P3, todo; blocked by none)
