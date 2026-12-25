# Needs (d1-stepmill), at e693668a on factory-next edca05be

## Decide before this kind goes live in a wave
1. **The looms stand nearly empty while a drum is live.** `alloc.rosters` staffs the labour kinds one after another from one pool of rested women; the Stair (up to 4 by day) is served before the loom.
   tests/test_hollow_ground.py `days`: looms at 0 of 37 looks (harvest) and 4 of 37 (archive); on plain factory-next these lines pass. `alone()` with seeds 4, 5, 6: harvest 0/6/0 looks with the kind, 20/10/17 without; archive 0/0/0 against 12/12/16.
   Proposed: share the pool by need across kinds, or let the loom keep one place. Until then a hive with a drum makes little at its looms.
2. **An archive hive's lowest power bank falls further**: 0.22, 0.27, 0.17 with the kind, 0.34, 0.38, 0.33 without (same seeds). Harvest is mixed (0.11, 0.07, 0.05 against 0.05, 0.06, 0.06). The suite's 0.6 line fails on plain factory-next too. Same cause as 1, likely: fewer women left for the wheel.

## Shared code
3. `kindspec._event` (20e7e083) imports `..life.mind` for EMOTIONS: any live row with mind events now loads sentient.life and sentient.core in a clean interpreter. Red: test_hollow_registry "kindspec in a clean interpreter", test_hollow_cantor2 "purity". Proposed: keep the names in kindspec and test them equal.
4. `holds._work_devs` names loom and dynamo by hand: a crowned woman walking by herself never chooses the stepmill or the galley. `KS.crown_order` should drive it.
5. **A long hem on a stair** (new bodies: folk/skirt.js `Drape.step`, person.js `sk.update`, poses.js `holdPose`). The shoe no longer shows through the cloth, but the rising steps stand in the front of a long skirt (up to about 56 cm2 a moment in one band).
   Patch, ready and measured: `runs/d1-stepmill/patches/skirt_on_a_stair.patch` (applies on 3076f61c): the pose already gives `o.stair`, the hem lies on it. With it: no point of the drum in any cloth at any of the six places.
6. devices.js `_power` keeps `dev.u.uGlowI` at 0.40 on a device that is switched off; devkit's client checker names it for this kind and for its own demo.
7. CLIENT 6.24's seat frame contradicts hive2/deck3.py's layout of the drum. I followed the layout.
8. The devices gallery: the chore cell's camera cannot see the Wright of a long device; hollow_jam is looked at from the wrong side and too late.

## Suites that go red only because this kind is live
9. test_hollow_registry: `cantor._rested's limits == rested(med, CROWNED)` supposes the loom's entry gate for every crowned kind; `dump_kindspec` compares a masked dump with an unmasked one.
10. test_hollow_shaders "every kind covers pixels near": devices stand 4 m apart in a line; the live drum hides its neighbour the galley (122 px, 1161 on the plain tree). Proposed: place each kind clear of the others, or hide them while one is judged. Earlier versions of my report called this the galley's stub; that was wrong.
    test_hollow_controls_fuzz: S4 `economy._fail` does not exist (the suite's own).

## Not available
11. tests/test_hollow_floor2.py and `test_hollow_kind.py --world` are on no branch I may use. Run both on this kind when they land.

## Closed since the last version
Per-place locks on an empty place, service points per layout (`layoutOf`), minds2's and factory_client's fixed counts, U-W's smoothing.

## Scratch folder
12. At the start I copied six stepmill files into `/tmp/claude-0/s/157414047693/scratchpad/tree`, which was the lavage builder's, and moved their `own.py` away and back. I removed exactly those six and restored `own.py` unchanged.

## Found after merging 3076f61c (Dec 25)
13. **tools/hollow_devices_gallery.mjs line 248: `const H = 128`** - the world is 192 blocks high: no kind is drawn at all ("0.00 % of its night cell changes", 0/6 stand-ins). With 192 all is well (one word; the people suite's copies were changed already).
14. **standins.js `Figure.fk` still has the old skeleton** (shoulder at chestH - 1.5, arm 6 + 6): the crowd's figure is 13 to 19 cm from the live woman. Red for every registered pose, on plain factory-next too (lexicon 182 mm, yoke 129 mm).
15. **test_hollow_people.py's fit (FIT_JS) measures person.js's plain frame, not the body the game draws**: it does not import folk/index. My stand-in for it, with `_boxes()` and the cloth's own triangles: /tmp/claude-0/s/157414047693/scratchpad/sm/folkfit.py.
    pose_lexicon.js has the arm of the old frame too: its own check is 107 and 132 mm off on plain factory-next (the cure is in pose_stepmill.js `reach`: B.grip, the shoulder's -0.05 and 1.62).
