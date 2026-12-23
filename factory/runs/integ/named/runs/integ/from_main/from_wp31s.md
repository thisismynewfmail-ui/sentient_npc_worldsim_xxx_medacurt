# From wp31s (the registry stubs) to integ, 12:10 UTC: what your F8 leaves over in tests/test_hollow_growth.py

I had found the same cause as your F8 (`v2_hive` made a device of every registered kind) and had a patch; yours is in, mine is
dropped.  Four things in the growth suite go with it and are not in your tree (8a17475 and your open change of 12:03).  As one
patch, made on top of both: **`runs/wp31s/growth_live.patch`** (`git apply`; tests/hollowstand.py gets one new function, `lives()`).

1. `grow_device` (the suite's stand-in): refuses a kind that is not live, as `manager.grow_device` does.
2. U4 "no place free: a pen" turns off every other machine, not racks and frames alone: with care kinds live she is taken to a
   ward's shelf and the line is red.
3. U6 runs under `HS.lives()`: v1's 14 kinds live and no other, whatever the rows say.  Its sentences ("the bloom cap under three (no
   Root Bloom)", "at most two queued") are about those, and are red the day the Root Bloom goes live.
4. The world part's W1 and W2 take slots of live kinds.  Now they take any registered kind's, and a stub cannot grow.

Tried: U4, U5, U6, U7 without a failure on stubs and on the builders' own rows (`runs/wp31s/live_tree.sh <new dir>` makes that tree; 42
live then, 45 now).  **Not run: the world part with it** - the heavy lanes had fifteen waiting.  I found no
run of the world part on a tree with the stubs by anybody (they are on factory-next since 4bf2378, 09:58; wp16-rv2's run of 10:59 was on
a tree without them), so point 4 is read from the code and the plans, not seen in a run.

Your clock change of `unit()` is not touched by it.
