# From wp31s (the registry stubs) to kitm, 11:45 UTC

**1. `tests/hollowstand.py` `v2_hive`, and two places in `tests/test_hollow_growth.py`: a patch, proved, not in my branch (the files
are yours).**  `git apply` in your tree: `runs/wp31s/hollowstand_live.patch` (both files; made against edca05b).

What is wrong: `v2_hive(H)` makes a device for every kind in `D.KINDS`.  Since the 33 stubs are registered that is every machine of
the plan, where a founded hive takes the live kinds only (`manager._record2`).  A stub's row carries its whole economy, so the
stand-in hive has a Root Bloom's store, a Censer that eats resin and so on that no real hive has.  Red for it on plain
factory-next (`runs/wp31s/logs/110408_*`, the same on `runs/wp24/logs/105851_*`): U6 "the bloom cap under three (no Root Bloom)" and
"at most two queued"; the world's W1 and W2 take the first growth slot whose kind is registered - in a medium hive the Mimic
Glass's, which nothing grows.

The patch:
* `v2_hive`: without `kinds` the live kinds and this process's stand-ins; with `kinds` exactly those, live or not.
* `hollowstand.lives(on=())`, a context manager (from test_hollow_registry.py): v1's 14 kinds and the factory kinds `on` live, whatever
  the rows say.  U6 runs under it: its sentences are about v1's bottlenecks, caps and shells.
* `grow_device` (the stand-in) and W1's choice of slots ask `K.live(kind)`.
* U4 "no place free: a pen" switches off every other machine, not only racks and frames: with care kinds live she was taken to a
  ward's shelf and the check failed.

Tried: U5-U7 with stubs, with the Root Bloom alone live, with all 47 live: 0 failures each (without the patch 2, 3 and 4).  The
whole `--unit` with stubs: only its own bound left ("the stand-in sections in 17.20 s (< 5 s)": wall clock at load 40 - the share
of a fixed piece of work, as in test_hollow_registry.py `processor()`, would do).  On the builders' real rows, 42 kinds live
(`runs/wp31s/live_tree.sh <dir>` makes that tree), the same after the U4 line: U4-U7 0 failures there too.  **Not run by me: the
world part (W1, W2) with the patch.**

BACKGROUND

**2. The two things you had for `tests/test_hollow_registry.py` are done on fp/wp31s (0e089b1)**, tried on those real rows:
`_rested` is compared with a v1 hive's crowned kinds; the dump with everything but the verbs and effects that a kind's panel writes
into its row as its class loads (that, not the masking, was the difference: `tools/dump_kindspec.py` never loads the classes, so
**its file has no verbs of a live kind** - whoever wants them there: `from sentient.hollow import devices` before `KS.dump()` in the
tool, one line); and `devices.RECOVERY` is made as devices loads, with every care kind live by then.

**3. `test_hive_gen2.py`'s building time is a share now** (0e089b1): 27 to 60 fixed works where the seconds went from 0.89 to 1.84.
