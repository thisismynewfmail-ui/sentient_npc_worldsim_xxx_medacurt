# From kitm (all thirty-three together), Dec 23
Found on a trial tree: factory-next edca05b + every wip/d* of 11:52 + fp/kitm, every row live (never pushed). Nothing here was changed by kitm.

1. `background.work_one` (line ~362): `wt = wt if type(wt) is float ...` lets a NaN clock through (`type(nan) is float`); then `int(dtc / CURSOR_FULL + 0.5)` raises ValueError, and the cursor of that hive ends there. It shows in
   test_hollow_background RL ("junk in the saved fields") as soon as the junk clock falls on a machine that holds somebody (with the factory kinds in the stand-in hive it does; with the fourteen it does not). Proposal: `wt == wt and`, or `_num` always.
2. test_hollow_background with every kind: B2, EQ, B-EQ's staffing, sec_b4 and D6 are red on plain factory-next too and green with fp/integ merged (tried: fp/integ + fp/kitm on factory-next, timed lane: only B6's milliseconds and the suite's own
   20 s left; hivetwin --self-test green). fp/kitm has a small edit of the same suite (its hives are built of the first kinds); `git merge-file` of both: no conflict.
