# d6-mirrorhands: needs (faults in files of others; none edited)

**For everyone**
- For everyone: `kindspec` dump test. Loading a live kind makes `panel.py:1238` add the framework's `ov_open`, `ov_push` and hive verbs to its row, so `K.dump()` in the suite differs from `tools/dump_kindspec.py`, which loads no kinds. test_hollow_registry's dump check fails for the first live v2 kind.
- For everyone: suites with fixed expectations of no live factory kind: registry `live_kinds(): the 14`, minds2 `no factory kind is live yet`, factory_client N-5b `n == 40` (44 with this kind; nothing moved, no error).
- For everyone: never call a helper that returns a fraction inside frame() (`glowStep`, `c01`, `Color.lerp`, `D._raise` with a computed light): when V8 does not inline it, the number is boxed, 16 bytes a call. Write it out. Mine went from 82 to 0 bytes a frame.
- For everyone: `test_hollow_people.py --no-browser` copies poses without the stub ones, so `poses_all` cannot import (`pose_carousel.js`). Fails on bare factory-next too.

**Others**
- tests/test_hollow_controls_fuzz.py:994 calls `ECO._fail`, which does not exist. Fails on bare factory-next too.
- test_hollow_factory_client: the arbour's pose list differs from HOLD_KINDS. Fails on bare factory-next too.
- **Palate**: the design gives its recipe +0.5 x `study.hands.cooking`; neither economy.py nor fp/d2-palate reads it. The machine does learn cooking and cranks the spool, to no effect. My panel shows no gain; add a row when it exists.
- **economy**: no rule for the fine plate at 0.1 x crafting.
- **economy**: `_stale:hands` lowers every skill at once; `ECO.learn` writes no stats.
- **devices**: a woman with exertion of 0.1 or more reaches hyperthermia in one huge step; 0.08 is what a kind can use.
- **panel gate (devkit)**: its walk is too short for a two-hour spool, so with few walks it can report `spool never offered` (--walks 5: 1 run in 2; 20 walks: offered).
- **loom**: no public way to add a fault; this kind sets `flaw` on the loom.
- **med drift**: strain falls 0.2 a day centrally, against a held woman's strain (med_drift False here, as for the loom).
- `hand_spool` drew as a magenta stand-in in the gallery's panel (the gallery loads no item sprites); check it in the game.
