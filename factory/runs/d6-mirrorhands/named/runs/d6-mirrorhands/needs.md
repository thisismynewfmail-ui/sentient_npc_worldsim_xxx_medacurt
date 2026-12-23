# d6-mirrorhands: needs (faults in files of others; none edited). State: repair round 1, factory-next d219a82a merged

**For everyone**
- A number passed to a function that V8 does not inline is boxed, and so is one it returns (`glowStep`, `c01`, `Color.lerp`, a `dt` argument): 16 bytes a call. Write it out, or pass the record.
- A node check that runs person.js is not repeatable by itself: her fidgets and blinks use Math.random. Seed it from `ctx.seed` (tests/kinds/mirrorhands.py, first lines of FIT).
- The scratchpad's top folder is shared (LESSON 102); keep scripts in a folder of your own.

**Open**
- **tools/hollow_devices_gallery.mjs**, `boxAt` for the anchor (line 309 ff.): it still draws a stand-in slab for the anchor block, which the game no longer draws (kitc ead6726, registry field `bare`). Fix: skip the box when the block is `bare` and the kind's model stands. My pictures show a grey slab at the seat that is not in the game.
- **The panel's Hive tab, Lines**: the line `hands` is shown by its raw key, with no level (the framework's widget; seen by the client verifier). Fix: a label for the knowledge keys ("Hand patterns") and the mean of `study.hands`.
- **Palate**: the design gives its recipe +0.5 x `study.hands.cooking`; not read when I looked. My panel shows no gain.
- **economy**: no rule for the fine plate at 0.1 x crafting; `_stale:hands` lowers every skill at once; `ECO.learn` writes no stats.
- **loom**: no public way to add a fault; this kind sets `flaw` on the loom.
- **devices**: exertion of 0.1 or more reached hyperthermia in one huge step; 0.08 is what this kind uses.

**Closed by merges since the first round**: kindspec's import of life.mind; controls_fuzz's `ECO._fail`; creative's bare `free`; panel_math's load wording (rate 1.0 now reads 0.50 Steady); the anchor block in the game.
