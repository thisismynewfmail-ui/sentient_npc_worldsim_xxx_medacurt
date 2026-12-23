# PADS: verdict PASS (fp/pads f3b66638)

## Notes
FOR THE COORDINATOR AND THE OWNER, NOT A PADS FINDING: a boundary breach rides in the merged head. The merge of factory-next (be88ae38) carries the Breeder: web/js/breeder.js, breeder_pose.js, breedermenu.js, sentient/sim/breeder.py and more (7 files with that name). Its own comments describe a woman held legs spread in a frame, forcibly impregnated and made to give birth, 'unwanted and humiliating'. That is sexual and reproductive violence, against rule 1 (and 4 and 6) of dark.md section 2. It came from main (commit 3fcfc27c on that path), is on origin/main and factory-next too, is not in the pads diff and was not in fp/pads before the merge. The package's file list does not allow it to be touched, so it does not fail PADS, but passing PADS does not clear it: it needs a decision before this head is pushed or merged further. I changed nothing there and did not review it further. Limits: software WebGL pictures only; the pads were judged on bare seats, apart from the cradle; the seated-women sheet used the builder's scratch gallery, which draws from the fp-pads worktree (same commit). Also seen, not this package's: the cradle's cords and other 'flesh' are still glossy dark red.

## Findings (all minor)
- The stool's three legs stop short of its tray: the old cushion and tray ribs hid their blunt tops, the thin hide does not. Seen from beneath only; no live kind uses a stool yet.
  Evidence: runs/pads/verify/gap.mjs: leg to nearest bone 13-24 mm near (5 seeds/sizes); out/pads-v/beneath_both.png, row 1 against row 3 (factory-next)
  Fix: biomech.js seatGeo, line 1240: give the stool's leg() calls an `at` on the front/back rail or an end rib, as the four-legged seats have
- With one seed in 90 a rib comes up to 5.5 mm through the hide of a spined back (throne, seatN), at 2 sampled points.
  Evidence: Test 3a widened to 90 seeds: ['throne', 1, 2553, [2, 5.5, 1503]], ['seatN', 1, 2553, [2, 5, 1503]]; the shipped 12 seeds are clean
  Fix: Clear the hide at seed 2553 as well, and add that seed to test 3a
- The trough's last hide rib hangs clear of the cage: its claws hook on nothing at that end.
  Evidence: gap.mjs: 151-165 mm from the last rib to the cage, 4 seeds (others in the row up to 74 mm); the old cushion overhung there too
  Fix: End the hide at the cage's last rib pair, or carry the last rib's claws down to it

## Checked
- All 15 commits of factory-next..fp/pads are signed and carry the attribution; owncheck CLEAN (5 files)
- Diffs of biomech.js, bmat.js, devices.js and the two tests looked through; the long biomech.js and test_hollow_biomech.py diffs were only partly displayed to me, so not every line was read
- Every seat type drawn afresh on the merged head, near, above, night, low side, 5 m and far part: matte veined hide on ribs with tendons; none glossy, pink or upholstered
- Hush Cradle's 12 gallery cells, and women on couch, board and bench: neutral poses, clothed, nobody enclosed, no forbidden form in the pads
- The merge changed only the gullet's falling item under web/js/hollow (devices.js): no new Hollow kind or pad material came with it, and no live kind calls seatGeo yet

## Runs
- test_hollow_biomech.py: pass
- test_hollow_factory_client.py: pass
- test_hollow_devices.py: pass
- test_hollow_standins.py: pass
- test_hollow_decks.py: failed once under load (network build step 66.9 ms), passed on the timed rerun; passes on factory-next
- test_hollow_chores.py: 1 FAIL (skirt in the Hush Cradle, floor rule); the same check fails on factory-next: not this package's
- test_hollow_shaders.py (browser): pass
- test_hollow_people.py (browser): pass
- devices gallery: cradle, loom, memory: exit 2: only the loom's draw gates (7 <= 3 near, 2 <= 1 far); identical on factory-next. No browser errors
- verifier probe: test 3a with 90 seeds: 1 FAIL, see the second finding
