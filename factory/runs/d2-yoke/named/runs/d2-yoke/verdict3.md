# WP-D2.1 Twin Yoke: verdict 3: FAIL (1 minor)

## Finding 1 [minor]
Half of the new one-long-step check tests nothing. The last verdict asked for strain AND water to be compared in one step and in 400. The water line compares 0 with 0, because Bed.far runs no ledger and bed.made('water') therefore never moves. The repair report says water is compared within 1 %; it is not. The strain half works, and the device code itself is right.

Evidence: The suite's own output: 'the same shift in one step and in 400: the water: got 0, want 0 (off by +0, allowed 0)'. tests/kinds/__init__.py, Bed.far: '(no ledger, no other device)'. Two mutants of dev_yoke.py eco_units leave test_hollow_kind --kind yoke fully green (rc 0): (a) pr['e'] in place of pr['em'], the step's mean: a long step in which she tires then books 0.00 water instead of 13.63 (w5.py: energy 0.4, bias 0.4, 7.5 h); (b) the factor (0.5 + 0.5 * bias) removed: the bias dial then has no direct effect on the water rate.

Fix: tests/kinds/yoke.py, _edges, the 1-against-400 block: take the water from eco_units instead of the ledger. After each bed.far(7.5 * GH / steps) add 8 * 7.5 / steps * k.eco_units(bed.hive, bed.dev, 'water', occ), with occ = [{'med': a.med}, {'med': b.med}]; compare the two sums within 1 % and also require them to be > 0. Use energy 0.4, so that she tires inside the step (13.6310 in both today, 0 with mutant a). Add one line that the bias at 0.4 gives (0.5 + 0.5 * 0.4) of the units at 1.0 for the same stroke. Working form: out/d2-yoke-rv3/v/w5.py. No change to the device.

## Checked, no fault
- Finding 1 (knees through a long skirt): fixed. The verifier's c8 sheet rendered again on ddc66c88 and read: no knee in any of the 12 cells. Skin-coloured pixels in the skirt, carrying / hanging: 1/4, 1/2, 1/15 at 1.92, 1.67, 1.50 m (31/31, 9/16, 1/9 before). The 15 lie in two rows at the waistband.
- Attacked from another side: a slim woman of 1.92 m in the long skirt, robes at 1.92 and 1.67 m, a yukata at 1.67 m, each working, carrying, let off and hanging: 16 cells read, no leg seen.
- The repairer's measurement repeated over 60 garments: long_skirt skin -0.24 cm at worst (behind the cloth). Robes, yukata and similar still have up to 0.99 cm of leg before the cloth, and the over-layer (boots, stockings) up to 2.95 cm, as the report says. The cause is Skirt.update in web/js/person.js, which is not this package's file; routed in needs.md 26.
- Finding 2, strain half: the mutant without the bias in the wear time turns the suite red (0.1065 against 0.1350). 24 cases of my own (bias 0.4 to 1.3, equal and unequal energies, 2 and 7.5 h, in 1, 7 and 400 steps): strain identical in all.
- The drink's offer: removing the awake test from the offer alone turns 'the offer itself asks' red; the three older mutants (guard in do_drink, fainted woman, far session end) are still caught.
- Water with the ledger, a whole shift: 31.8 / 31.5 / 31.1 at beats of 1 / 5 / 10 s with bias 0.4; 41.1 at every beat from 0.5 to 20 s with bias 1.
- needs.md 28 (banks in test_hollow_ground) TRACED: the suite fills a hive to 45 % of its capacity, and the live Yoke's places bring one or two more women in. With factory-next's number of women the lowest and mean banks over 6 seeds x 3 hives equal factory-next's to the digit. Nobody is yoked there, because the stand-in women have no ties. Not a fault of the device.
- The three own commits and three merges of the round: gpgsig header and attribution lines on each (cryptographic validity not checked). The merges differ from factory-next only in the seven files. owncheck CLEAN. Since the last verdict no server file of the package has changed.
- Boundaries, in the repair's changes and the pictures I read: women clothed and upright, neutral poses, an animal's skull, nothing sexual or wet, no new verb.

## Tests
- **test_hollow_kind --kind yoke; --world (real session, 17 ok); --live**: PASS
- **test_hollow_panel_kind --kind yoke**: One red under load (held tab 0.302 ms against 0.300), then PASS 3 of 3 in the timed lane. Earlier runs gave 0.283 to 0.298: the margin is thin.
- **panel, controls_fuzz, minds2 (--kind yoke), captive_mind --no-world, lines, words, devices, shaders, standins, registry, chores, economy, safety, nopreg, kept, factory_client, people (browser)**: PASS
- **Client check (run.py), check_mind, check_pose, check_fit**: PASS, 0 failures each
- **test_hollow_cantor2 --kind yoke**: RED: 1, defy_with (no gentler rest kind is live yet; wave order, proved by the first server verifier). The timing line was green in my run.
- **test_hollow_ground**: RED: 5 lines; factory-next has 6. Cause traced, see checked_ok.
- **Mutations**: 5 older ones caught, unmutated green; 2 new ones in the water NOT caught (the finding)
- **Pictures**: Read: device sheet, c8, my k1, holds, stand-ins, fx, panel hold, empty and failing. Not read: together, panel main, lock and seq.
- **background, hive_gen, hive_gen2, seams, floor2, castes2, balance**: NOT RUN by me

## Notes
FAIL on one minor point, in a test only: about ten lines in tests/kinds/yoke.py, no change to device, model or pose. For the coordinator: (1) factory-next has one commit the branch lacks (90af7d5a, society.py: a held woman is no longer pushed out of her place); it does not touch the package's files. (2) In a hive whose women have no ties nobody is ever yoked, and in my lone stand-in hives the water then stood at 0. When I gave the women ties in pairs, beams were staffed at 4 to 21 % of the looks and water was lifted, but the mean bank fell (harvest 0.76 to 0.53, archive 0.78 to 0.58, labor 0.85 to 0.80, 6 seeds). That follows the design (pairs from ties) and is for the Cantor and the balance package; the plan's wave scenario 'cisterns never empty for drinking' depends on it. (3) The stroke is now about 7 cm at each end, and she who carries bends about 1 cm deeper than usual; the other's bowed head is the clearer sign, as the page now says. It can grow once needs.md 26 is in. (4) Still to be confirmed by the coordinator: the beam moves in a dark hall, and no in/out points because only water leaves, by the main. My worktree is removed, nothing was committed, fp/d2-yoke stands at ddc66c88. Probes and pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv3/.
