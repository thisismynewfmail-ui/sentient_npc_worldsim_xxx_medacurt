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

## State after repair 1 (Dec 23, 13:20 UTC)
- Closed: 3 (now read per deck; see 13), 4 (registry green), 11 (it was this kind's own input).
- 8 changed: `ECO._fail` is no longer the fault. **S4 finds 0 verbs for every new kind** (carillon too): `twin_world` builds the saved plan, which holds none of them. Fix: add one device of each asked kind to that hive, somebody in it (worked example: verify/fuzz_s4b.py).
- 9 open: F2 is cantor2's only red here.
- 6 open: the panel now shows `ECO._grip_f`; `holds._crown_grip` still reads no nerve.
- 10: in the game the block is hidden; tools/hollow_devices_gallery.mjs still draws it.
13. **test_hollow_kind.py made_line**: reads the nerve after six hours of one shift, when the design's own strain leaves 0.55 against 0.50 empty. REACH["U-E"] holds her strain at 0 for it. For the designer: past strain 0.5 a relay is worse than an empty seat.
14. **devices.release_record**: no door for what a kind keeps of her body (energy). Fix: a hook `body_owed(dev, slot, nid) -> {"energy": x}` read by `_body_told` before `on_free`. Work-round: `Ganglion._owe` / `_repay`.
15. **economy.lines_settle**: broken relays are left out of `built`, so a deck whose only knot is broken reads 1.0; with no maker left whole the line stands still. Fix: count them as built and unstaffed. Work-round: `Ganglion.carry_line`.
