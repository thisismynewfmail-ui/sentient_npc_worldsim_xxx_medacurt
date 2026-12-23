# needs.md - WP-D1.3 galvanic: what the infrastructure lacks (each with a way to see it; nothing of others was edited)

## Proven
1. **tests/test_hollow_economy.py stands in for `galvanic` itself** (STANDINS, line 98: a row without a mind) before `captive_mind` is first imported. `load_klines` (captive_mind.py:523) then raises
   `ValueError: klines/galvanic.py: WORDS names 'endure', not one of the kind's modes`, reported four times: "nothing went wrong" FAILS on a tree where the real galvanic has words.
   See: run the suite on this branch. Fix, either: the suite does `from sentient.hollow import captive_mind` before `register_standins()`; or `load_klines` skips a kind whose row has no mind (a warning, no raise). Better still both, and rename the stand-in `sx_string`.
2. **tests/test_hollow_controls_fuzz.py S4** calls `economy._fail` (line 994), which does not exist: `AttributeError` on factory-next itself (4bf2378, `--kind galvanic`, log 102224).
3. **The fuzz's Walker has an empty pack**: `lay` needs metal or a chitin plate, so I-OUT's search and I-PREFIX (4 lines) cannot walk galvanic's way out. With a plate in the pack all pass (proved in my own tree). Fix: give the Walker what the verbs of the kind `need`.
4. **demo/panel/gate.py's drive** offers `override` first in a round, it frees her, and `lay/closec/lift/free` read "never offered". Driven in the order of the sequence every verb is "ok". Fix: a pass without `override` and `open` first.
5. **tests/test_hollow_captive_mind.py `sec_modes`** wants every kind's every mode reached by ONE woman alone, with its own table of scenarios: `share` (a will toward a neighbour) cannot be. Fix: factory kinds' modes from tests/kinds/<key>.py `REACH`.
6. **tests/test_hollow_captive_mind.py and test_hollow_minds2.py** check "no factory kind is live yet": red with the first live kind.
7. **tests/test_hollow_people.py** copies the web modules without pose_*.js: `ERR_MODULE_NOT_FOUND pose_carousel.js` since the stubs landed.
8. **tests/test_hollow_factory_client.py N-5b** expects `ax` for `['dynamo']` only: any live kind of several places adds itself. And "arbour: pose arbour,healer" is red on factory-next.
9. **tests/test_hollow_registry.py**: 10 lines expect 14 kinds; red on factory-next.

*(7, 9 and the captive-mind half of 6 are put right by wp31s 3da8272 and hot1 919cd4f, both in factory-next; minds2 still says "no factory kind is live yet"; N-5b in 8 stands: it counts 40 cases for ten kinds and `ax` for the dynamo alone, 44 now.)*
15. **`devices.REFUSED` is bounded at 500 words** and tests/test_hollow_safety.py's own fuzz fills it first: "each refusal is counted (dynamo unjam)" reads 0 once one more kind with a dozen verbs is live. Proven: with the bound at 50,000 in a private tree the line passes (log 104239), the other three failures are factory-next's own. Fix: the suite clears REFUSED before that section.
16. **tests/test_hollow_chores.py "the hub's fallback ... 0 named"** takes for granted that no holding kind names a service point for any of its 15 jobs; galvanic names `restart` (its 6.1 chore), so 8 cases are "named". The rows themselves pass section B (reach, caste, footprint). Fix: count only jobs the kind has no row for.
17. **tests/test_hollow_work_devices.py, gallery (8 lines)**: takes a woman in a berth, else the first active one, for the stand. With a String in the hive the women sit elsewhere: nobody is in a berth, the first is at the Loom, crowned, and `gallery.place` rightly answers "crowned" (log 104409, line PICK). Fix: pick one who wears no crown.

## Read in the code
10. **The String's stand is out of reach of its own switch.** `hive2/deck3.py coil()` puts it 2 cells in front of the FIFTH seat (`x + 2 dx, zs + 8`): 1.5 m before and 1 m beside the switch on the middle column, so a Wright who restarts the string only watches it (chores.js FAR_OUT). A hand's work in front of the fifth seat itself would be at a woman, which is forbidden. Fix: `(x + dx, F3, zs + 7)`: the free gap between the fourth and fifth seats, a step before the switch, brine funnel and all three service points. (Read in the code, not tried in a hive; the footprint `fp` would have to spare that cell.)
11. **`stool` blocks are 0.625 m high**, `SEATS.stool.h` is 0.48. This kind sits her at 0.64 by its own number (LESSONS 17).
12. **`beacons` and `pick` know no variant**: a machine with something at one end carries a beacon at both, one of them 0 (`d.kv`).
13. **The glow shader does not read vertex colour**: `ribbonStrips`' colour `k` does nothing under `S.m.glow`; one InstancedMesh with instance colours does what one wants (this kind's lights).
14. **The device gallery** stands the anchor's block in the middle of the row, where the hive builds it at the first seat: the grey-green slab behind the middle column in the pictures is that block.

## From the per-kind runner (fp/wp31r at d01ac2e), `--kind galvanic`
1. **U5 `hollow_where`** (tests/test_hollow_kind.py, fx_names): a key of her record, taken for an effect. Known (runs/wp31r/from_coordinator.md 4).
2. **U-E counts per place what the design counts per string** (`ue`, `it_drinks`: `v * units`): economy_minds.md 2.5.1 and the tables at lines 177, 206, 860 say salt 0.02 and water 0.1 *a running string*, heat 0.05 *a string*. The kind says so through `eco_units` (1.0 for the whole device; heat live/8). Reproduce: `--only U-E`: heat 0.0487 for 0.05, salt 0.0199 for 0.02, water 0.1 for 0.1 are right and called 88 % off. Fix: expect `v * eco_units(...)` where the kind has the hook and answers a number, or a word in the row for "a device".
3. **U-E power 0.42 for 0.6**: the runner's fit women have no `med.grade`; an ungraded stamina is 0.5 and the cell's quality 0.7 (the row's 0.075 is at quality 1). Fix: `FIT` with `grade` all 1.0.
4. **U-C "brine was done without water"**: water is the cisterns' line, not a stock; the check empties `eco.stock.water`, which nothing reads. Fix: `line["water"] = 0` there, and let the chore's need of water be taken from the line (`do_chore` and chores.do), as it is for `lumen`.

## After merging c838d9c
18. **tests/test_hollow_cantor2.py**: "A6 never below rested-lite" and "finding 4" are red on factory-next itself since kits N2 (2f68811). The A12 and 3 s lines are the loaded machine's.
19. **tests/test_hollow_factory_client.py** "frame() at most 0.05 ms": the Nexus, 0.054 ms on the loaded machine; not this kind.

## After merging 46b0af4 (the runner is in)
20. **IMPORTANT, balance: with the String live nobody sits at the looms of a medium hive.** tests/test_hollow_ground.py `days` (4 game days, seed 3), factory-next 46b0af4 without / with this kind live:
    | hive | lowest bank | wheel staffed | looms staffed |
    |---|---|---|---|
    | small labor | 0.97 / 0.95 | 35 / 30 of 37 | 34 / 15 |
    | medium harvest | 0.12 / 0.13 | 25 / 22 | 19 / **0** |
    | medium archive | 0.27 / 0.62 | 27 / 14 | 16 / **0** |
    Two bank lines are red without it (one of them turns green with it); three staffing lines turn red. The wanted cells come from `alloc.shift_targets` (5.6: whatever power the wheels leave over, at 0.065 a cell), and both kinds look for the same rested women (fit stamina x tone). Read in the output and that function; no fix was tried. For the allocator's owner or the balance package: a floor of one woman at the loom before the second half of a string is filled, or a check that knows the String.
21. **The runner's U-C at `brine`** now also stops with `KeyError: 'water'` (same cause as "4" above: water is a line, not a stock).
22. **`--world`** is not there yet in tests/test_hollow_kind.py: this kind's real session is still to be run.

## After the first check (state of 6197211b, on factory-next edca05be)
Put right by others since, struck out here: 4 (the panel suite replaces gate.py), 5 and 6 (captive_mind and minds2 pass), 7, 8 (factory_client passes), 9, 12 (`layoutOf`; used now), "runner 1".
Still there: 1 (economy suite: the stand-in named galvanic; now only a line, the suite passes), 2, 3 (also in test_hollow_panel_kind: 5 lines), 10, 15 (safety: this branch has four failures, factory-next three; the fourth is this bound), 16, 17, 18, "runner 2, 3, 4 / 21".
22. **test_hollow_kind.py --world** is described in its help text and refused by its own parser ("unrecognized arguments: --world", log 115510): no real session of this kind was run by it.
23. **The runner's five red lines are its own: `runner.patch` (beside this file) turns all of them green**, tried in a private tree (log 115447: rc 0, 0 failures): whole-machine units through `eco_units` for heat, salt and water; `water` not looked up in the stock that was spent; `Bed.woman` drops age and sex when it calls REACH "woman". With it, tests/kinds/galvanic.py wants one more REACH line: `"woman": lambda bed, her, t: her.set(grade={"stamina": 1.0}),` - not committed, because without the patch it breaks G4.
24. **Looms (20)**: two changes to alloc.py tried in private trees, `days` of test_hollow_ground:
    | tried | harvest: bank / looms | archive: bank / looms | small labor looms |
    |---|---|---|---|
    | as it is | 0.23 / 0 of 37 | 0.56 / 0 | 15 |
    | rosters fill the shortest target first | 0.23 / 0 | 0.56 / 0 | 15 |
    | `alloc_floor.patch` (beside this file): with no rosters running, a labour kind whose places all stand empty is wanted at 1.0 | 0.09 / 13 | 0.83 / 22 | 24 |
    The second is the right place (these hives have no Somnarium, so orders staff labour, not rosters) and turns the archive green, but costs the harvest hive's bank, which is red without this kind too (0.12). A decision for the allocator's or the balance package.
25. **devices.py, a release out of the world** has no hook before her record is closed (`_body_told`): energy she spent since the last settle is lost there. This kind keeps the debt itself (`proc.owed`); by reading, loom and dynamo have the same loss. A hook `on_release(H, hive, dev, slot, n)` would serve all.
26. **The seat's block is drawn as a solid cube 0.625 m each way** (web/js/shapes.js, 'stool'). A long skirt at 1.50 m meets it: check_fit on the bare cube alone gives 351 cm2 (side) and 118 cm2 (back). So no hull over it can be clear of the cloth and no waist can be cut into a stalk. A `carpet` block for the String (blocks.py, textures.js HDEV_BODY) would allow both.
27. **kindspec._event imports sentient.life.mind** (also told by palate and bloom): registry's "clean interpreter" line is red with any live row that has mind events.
