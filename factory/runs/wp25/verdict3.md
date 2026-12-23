# WP-25 re-verification, round 3: PASS

Branch head 51fbf0b0 (repair 2 plus the merge of factory-next be88ae38). No bug or boundary finding left; one minor.

## Findings

- MINOR: Where a trachea meets another in a knot of bone, a collar that is buried in the knot at rest opens farther than the knot does and pokes through its surface while a car passes (roughly the 1 to 1.5 m of the trip round the corner).
  Evidence: out/wp25-rv3/corner_b/sheet.png (medium 285, spine_d3 -> fold, the car at 27.5 to 28.5 m, shot from [3.4, 1.2, 2.4] off the tube at 27.5 m): a short ribbed black bar stands out of the knot's face; it is not there at 27 m or at 29.5 m. It stays when the car or the swell is hidden and goes with the 'chitin' mesh, so it is not the car. web/js/hollow/conduits.js gripsOf/_grip: each grip opens by its own points' distance from the wall. Bare tubes, no rock: how much a player sees of it in a real hive was not checked.
  Fix: Leave out the collar that lies inside a knot when the network is built, or let a grip within a knot open no farther than the knot does there.

## What holds

- Finding 1 (the swell, bug) FIXED at the root: the suite's triangle judge on 6 plans the repairer never used (small 7001, 7002; medium 7003, 7004; large 7005, 7006): the goods trips and half the ordered station pairs, car showing at 0 places, rim points out 0
- Finding 1 attacked from another side: eight cars nose to tail 0, 0.4, 1 and 2 m apart, then 1,500 uneven frames of random trips and reroutes with the plan sent again twice under way, on the same 6 plans: car showing 0, NaN 0, errors 0; afterwards no car, no swell, no rider left. One plan reported a grip that differs from its first network; compared with a fresh network of the same final plan all 108 grips are identical, so that was the probe (the second plan sent leaves out the heat runs), not a leak
- Finding 1 in time, 60 frames a second, both ways, 5 plans: a 12 s trip turns the car at most 4.8 degrees a frame, what grips the tube moves at most 0.17 m a frame while the car goes up to 0.13 m; a 4 s trip 14.1 degrees and 0.43 m, in step with a car going 0.39 m a frame
- Finding 1 in pictures, my own renders in Chromium: ribs swell along the bend, no black lines on the swell, no cut cylinders; hiding the car's mesh changes nothing that is seen at the two corners looked at
- Finding 2 (map labels) FIXED: 198 drawings of the 6 new plans: 0 overlaps, 0 unnamed of 600 stair runs at scales 0.9 and up
- Finding 3 (Vital Column) FIXED: on the 6 new plans no surface cell sees the column, the light-shaft still from 83 cells each
- Finding 4 (leftovers, unnoticed guards) FIXED: shardGeo and the stale words gone; mutate4.py re-run by me in two filtered calls: every guard it broke was noticed but two (SW_R smaller, SW_FULL shorter), which the repairer declares and explains: the wall widens by what the car needs. I accept that
- Finding 5 (clock checks) FIXED: the decks suite passed while about a dozen runs shared the 4 cores (load average up to 11); least time of three trips and of five builds, limits unchanged
- Tests: the old swell checks were replaced by stricter ones that measure what is drawn; I found no check loosened in the test diff
- All five commits and the merge signed with both attribution lines; owncheck CLEAN (4 files); worktree clean after the runs
- The merge 51fbf0b0 has no hand-made change (empty remerge diff); against factory-next only this package's four files differ; the trunk's wave() and socketsStand in conduits.js and their checks are kept and pass
- Content boundaries: the four files' added lines and the pictures I rendered read clean

## Runs

- hrun light, branch head 51fbf0b0: decks, factory_client, standins, devices, ufo_client, biomech, hud --no-browser, people --no-browser: all rc 0
- hrun browser test_hollow_shaders.py: rc 0
- test_hollow_panel_client.py: light lane beside the others rc 1 on one clock check (lab 64.06 ms, limit 60); once in the timed lane rc 0; this package's diff does not touch the panel
- test_hollow_words.py: rc 1, one hit: 'undressed' in docs/hollow.md:21; the same rc 1 and the same hit on factory-next be88ae38 itself; not this package's file
- test_client_state.py: rc 0 (my first call named test_hollow_client_state.py, which does not exist: rc 2)
- verify3/allplans.py, mapcourt.py, multi.py on 6 new plans; jump.py on 5; corner.mjs and corner_b.mjs in Chromium; repair2/mutate4.py: as given in checked_ok

## Notes

No bug or boundary finding is left. For the coordinator: test_hollow_words.py is red on factory-next itself (docs/hollow.md:21 'undressed' needs an allow-list line or another word). needs_routed.md, from_*.md and coordinator_look.md do not exist for this package. Not re-run: the first verifier's p1-p9 probes and the 27 older plans (the repairer's figures for those are its own; my plans are different ones). The timed panel run was a single one. Prose: runs/wp25/verdict3.md; probes: runs/wp25/verify3/; pictures and plans: out/wp25-rv3/; logs: runs/wp25-rv3/logs/.
