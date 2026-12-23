# needs.md of d5-ganglion

## For everyone
1. **The session scratchpad is shared by all builders of a wave.** Two of us (d5-ganglion, d6-mindseye) both used `<scratchpad>/tree` and overwrote each other's
   registration there between 09:46 and 09:55. I took my files and my registration out of it again and moved to `<scratchpad>/d5-ganglion/`. d6-mindseye: your registration in
   that tree's `kspec/__init__.py` and `klines/__init__.py` is back at factory-next's state (no factory kind listed); register again there. Use a folder of your own name.
2. The mind demo imports `from ..util import clamp`: there is no `sentient.util`; it is `from ..core.rng import clamp`.

## Faults in shared code (found while finishing; none edited by me)
3. **tests/test_hollow_kind.py `made_line` (U-E)**: reads the maximum over all three decks of a per-deck line. `nerve` is 1.0 on every deck without a relay, so full and empty both read 1.00. Reproduce: `tests/test_hollow_kind.py --kind ganglion`. Fix: for lines in ECO.DECKED read the device's own deck (`bed.line(res)`). The kind's own check shows 0.5 empty.
4. **kindspec.py `_event` (about line 958)** imports `..life.mind` to check emotion names, so any live kind with `mind.events` breaks "kindspec in a clean interpreter" (test_hollow_registry) and "purity: alloc" (test_hollow_cantor2). Fix: a plain tuple of the emotion names in kindspec, checked against life.mind in a test.
5. **economy.py, the nerve line** reads only 1 - ah.ns of the women in the world: no alertness, damping or shunt, and nothing out of the world. Worked round in `Ganglion.carry_line` with holds. Fix: a kind hook (`eco_signal(hive, dev)`).
6. **holds.py `_crown_grip`** does not read the nerve line (design: x (0.7 + 0.3 nerve)); the panel's "What the crowns get" shows the design's number, which no crown obeys yet. The screams' slack is worked round by a one-time rise of the crowned women's will.
7. **economy.py `resume`** always writes `st["on"] = True`, a key this row does not declare; `Ganglion.restart` pops it again.
8. **tests/test_hollow_controls_fuzz.py S4** calls `ECO._fail`, which does not exist; red on factory-next too.
9. **tests/test_hollow_cantor2.py F2** (live registry) wants a rest kind gentler than ganglion live. A12's timing is red on factory-next too.
10. **The anchor's grey stool** is still drawn inside the model (kitc's `bare`). The seat stands without it.
11. **panel_math `_l_ganglion`**: "Load on her" is the dial's rate, 1.00, so a calm woman just seated reads "At the limit" in red.
12. LESSON 138: this kind makes nothing solid, so it has no `in`/`out` for the loading arms.
