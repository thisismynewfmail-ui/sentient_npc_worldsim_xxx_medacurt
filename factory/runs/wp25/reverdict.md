# WP-25 Decks, the plan message, conduits, levels, tanks, buds, the map (CLIENT, I-D) - re-verification, round 2: FAIL

Re-verifier (neither the builder, the first verifier nor the repairer), own detached worktree at fp/wp25 `8b7ae75`
(repair commits 65e0a88, 8843755, 7cf595e, b2248b6, 526f82c, 8b7ae75; merge-base 380301b; factory tip 3756b6c). Runs
as `wp25-rv2` through hrun, small single probes directly at nice 12. Nothing was committed.

Seven of the ten findings are fixed at the root (F1, F2, F3, F4, F6, F7, F9). F8 is not: the car shows through its
swell on half to three quarters of every goods trip. F5 and F10 are fixed in part, one old breach of CLIENT 3.7 in the
same code was missed by the first verdict, and two of the new checks depend on the machine's load.

## Findings (most severe first)

1. BUG - F8 is not fixed at the root: the car now shows through the swell that should cover it. Its two seal rings
   (radius 0.880 at |z| 0.75) are wider than the swell there (0.836 at its least scale), so on half to three quarters
   of every goods trip, the only capsule trips the server sends, two broken black lines ride round the swell, up to 4
   cm proud of it. The swell is also a stiff, straight sleeve 3.1 m long, turned by the path's current segment: on
   bends its ends stand out of the tube as blunt cut cylinders, and its size jumps where the tube's radius changes.
   The ruling asks for the tube's own cartilage swelling round the car as it passes, like a throat swallowing; the
   code's comments say the swell clears the car and, as report.md does, that its ends stay inside any tube.
   Evidence: verify2/a8g_goods.mjs on real plans, spine_d2 and spine_d3 -> fold, places in an open hall or shaft: a
   car vertex outside both the swell and the tube at 218 of 405 (large 507), 224 of 405 (medium 285) and 293 of 415
   (small 137), up to 0.042 m; over all station pairs (a8_car.mjs) 1851 of 3693, 724 of 1290 and 239 of 325. Pictures
   in out/wp25-rv2/caps: cap_narrow_full.png against cap_narrow_nocar.png (tube 0.75, deck 3) and bend3_three.png
   (tube 0.70, deck 1: everything, the car hidden, the tube alone) - the lines go with the car's mesh. The repairer's
   own out/wp25/rep/swell_before_after.png shows them too (right half). Bends (a8b_rim.mjs): on the goods trips a rim
   stands out of the tube for 27-42 % of the way, up to 0.47 m (large, medium) and 0.59 m (small). Steps
   (a8e_turn.mjs, 60 frames a second, a 20 s trip): up to 0.12 m of radius and 23 degrees of turn in one frame (29 at
   the Fold); the turning is older than the repair, the jumps in size are new. Code: web/js/hollow/conduits.js:57,
   1473, 1480, 1502-1505. tests/test_hollow_decks.py:795-797 measures only the swell's middle and its end radius, so
   it passes.
   Fix: Profile: keep the full radius to |z| 0.95, then draw in to 0.62 at 1.55. Checked on a patched copy
   (verify2/proposed_fixes.diff: body = 0.62 + 0.38 * (0.5 + 0.5 * cos(PI * clamp((|z| - 0.95) / 0.6, 0, 1)))): the
   car outside at 0 of 5,308 places, 9 cm to spare, the suite's other checks as before. Bends: let the swell follow
   the tube - its rings set along the path, each at the path's place and direction at s + dz, or the sheath itself
   pushed out near the car (aT is metres along the run) - so it has no end that can stand out. On the goods trips'
   bends the stiff car then needs up to 1.08 m (a8f_bent.mjs): widen there, or do not draw the car's mesh while the
   opaque tube holds it. Blend the radius between path points and take the direction from a chord. Test every car
   vertex against the swell by z, and the swell's ends against the tube, along a real plan's spine_dN -> fold trip.

2. MINOR - F5 is fixed only between the stair labels themselves. The deck's own title is not among the labels they
   keep clear of, and the new two-line label moved 'up to The Fold' 12 px up into it: on small hives of rotation 3
   that line is overwritten by 'The Sanguine Works - deck 2'. The new comment (map.js:771) and doc_delta.md:138 say no
   label is written over another.
   Evidence: verify2/a5_map.mjs, the real _drawDecks on 27 real plans x 3 decks x 11 scales (891 drawings): 8
   overlaps, all of this kind - small_16846_r3_choir and small_211_r3_transport, deck 2, scales 0.9, 1, 1.1 and 1.3.
   In Chromium with its real fonts: 59 px wide and 7.4, 6.0, 4.6 and 1.8 px high;
   out/wp25-rv2/map/crop_small_16846_x1.png, map_small_211_r3_transport_d2_x1.1.png. web/js/map.js:773 (taken starts
   empty) and :836 (the title drawn last, never in taken). A clashing label is also dropped though it says something
   else: over the same plans 82, 61, 61, 55, 49, 14, 7 and 7 stair runs go unnamed at scales 0.9, 1, 1.1, 1.3, 1.6, 2,
   2.5 and 3. The suite does not notice the clash rule taken out.
   Fix: Put the title's box into taken before the stairs, and try a clashing stair label just under its stair before
   dropping it. Checked on a patched copy: 0 overlaps in the 891 drawings, and 19, 19, 11, 17, 7, 0, 0 and 0 unnamed
   runs. Test it on a small rotation-3 plan, deck 2, scale 1, and with two near towers.

3. MINOR - The Vital Column counts as a well open to the surface on every real plan, though solid ground closes it:
   anywhere within 9 m of it in the courtyard, decks 1-3 count as seen and the living hall under the ground is drawn.
   CLIENT 3.7: with the camera on the surface every deck is hidden (the factory under the courtyard costs nothing)
   except well devices seen down an open well. It has been so since the builder's 67f0d64; the first verdict missed
   it, and doc_delta.md:82 now writes the rule down as a well whose top reaches the surface. It costs drawing only;
   nothing wrong is seen.
   Evidence: web/js/hollow/decks.js:366, b[4] + 1 >= P.surf - 3, is 69 >= 69 on all 27 real plans (the column's box
   ends at 69, the surface is 72). In a recorded real hive all 100 cells over the column hold flesh, dirt, grass or
   deck between y 67 and 70 (verify2/roof.py). verify2/a9_court.mjs, standing in the middle of the courtyard: 28 draws
   and 363,115 triangles (large 507), 33 and 306,224 (medium 285), 30 and 217,400 (small 137), all under the ground;
   so on 716 of the large hive's 12,463 surface cells. The suite's surface check stands 15 m off, and it notices
   neither every well opened to the surface nor none.
   Fix: b[4] + 1 >= P.surf - 1. Checked on a patched copy: 0 draws and 0 triangles in the courtyard's middle, the
   light-shaft and the spire seen from exactly the same cells as before (332 and 373 on the large hive). Add two
   checks on the real plan: the courtyard's middle (nothing drawn) and 5 m from the grate (the Drover's Ring drawn).

4. MINOR - F10 is not finished: remains of the old bud are still in the code and in the test's text, and the suite
   does not notice some of the repair's own guards broken.
   Evidence: web/js/hollow/conduits.js:246 'per deck {burl, shard, glow} InstancedMeshes' (they are knot, crust and
   seams); :770 shardGeo(), never called; :788 'seven lumps' (budGeo makes 5 large and 10 small);
   tests/test_hollow_decks.py:15 '(audit A5: a burl and a husk of shards)'. Of 37 guards broken one at a time on a
   copy of the head (verify2/mutate.py, mutate2.py, the two clock checks left out) the suite notices 29. Not noticed:
   the knot made glossy (the ruling says matte); every device treated as spanning a well (the test's plain device has
   no ox, oz or mid, so no well can reach it whatever its kind); a span device not read again when its geometry
   changes; a deck far outside the hive kept; the surface kept under deck 1's ceiling; and the three guards of
   findings 2 and 3. My own probes show the code itself right in the first five.
   Fix: Correct the two comments and the test's line, delete shardGeo, and add the cases: the knot's material is
   hollow-matte-knot; a plain device with the manager's ox, oz and mid at the Drover's anchor stays hidden; a span
   device is found again after its g changes; a deck far outside the hive is refused; a camera that falls from the
   surface to y 68 is on deck 1.

5. MINOR - Two checks the repair added read the wall clock once, so the package's own suite fails on a busy machine
   though the code is right. The suite had no clock check before the repair. In a trunk sweep beside other work it
   will be red without cause.
   Evidence: tests/test_hollow_decks.py:770 (the slowest of 56 trips under 60 ms) and :780 (one build's steps: median
   at most 2, p90 at most 6 ms). The same browser code: rc 0 at 08:52 on a quiet machine (10.9 ms; 0.52 and 2.1 ms);
   at a load of 35-40 rc 1 in the light lane on the merged tree (67.8 ms; p90 20.6) and rc 1 in the timed lane on the
   branch (156.9 ms; p90 25.3), and one or both in five more runs of copies. The times themselves are right: the least
   of 28 warm builds a step gives a median of 0.27-0.29, a p90 of 1.0-1.1 and at most 3.4 ms (a6b).
   Fix: Take each step's least time over several builds and each trip's least of three, or bound the work instead of
   the clock (points or vertices a step).

## The first verdict's ten findings, one by one

| finding | state | how it was attacked |
|---|---|---|
| F1 the bud (boundary) | fixed | my own pictures of 4 real buds, 4 stages, 2 lights, up to 3 angles, sinking and gone |
| F2 the graph splits | fixed | every station pair of 31 real plans; the first verdict's 24 missing pairs now route |
| F3 stair climbs | fixed | 59,520 continuous climbs, 12,400 jumps, both eye heights, both ways |
| F4 wells and KIND.span | fixed | every span device and well on 31 plans, inside and just past 9 m, a late g, walkers |
| F5 stair labels | in part | 891 drawings; Chromium's own fonts: the title writes over a label (finding 2) |
| F6 build steps | fixed | each step's least time over 28 warm builds, three sizes, before and after |
| F7 wild numbers | fixed | one wild value at each kind of number, 3,315 plans; 75 whole builds |
| F8 the car in transit | not fixed | every car vertex against swell and tube on real trips; pictures with and without the car (finding 1) |
| F9 the double walker | fixed | id in and out of the world mid-leg; ids checked against the snapshot's |
| F10 comments and gaps | in part | 37 guards broken one at a time; stale words searched (finding 4) |

## What holds

* Commits: 12 of 12 signed, both attribution lines on each; owncheck CLEAN (8 files, all listed); no .pyc. The branch
  merges cleanly into factory 3756b6c (tree f52e1241), where web/ is the branch's and every server file the trunk's
* F1 (the bud) FIXED: 4 buds of real plans, rendered by me at four stages in natural and full light (two of them from
  above and low as well), then sinking and gone: a low, lumpy, matte knot, wider than tall, crystals in clumps, thin
  seams lit only near the end; no egg, dome, petals or opening
* F2 (the trachea's graph) FIXED: 1,120 station pairs on 31 real plans all have a path, the largest gap 0.50 m;
  cleanPlan loses nothing of any real plan
* F3 (stair climbs) FIXED: 59,520 continuous climbs (16.1 million steps) and 12,400 jumps on 31 real plans, both eye
  heights: never the wrong deck, no flicker
* F4 (wells) FIXED: on 31 real plans every Drover's Ring is seen through the light-shaft and every Spark Gallery up
  its spire, within 9 m and not beyond; a device of no span with the manager's full record at the same anchor stays
  hidden
* F5 in part: one label a tower, up over down; no stair label over another or over a hall's name in 891 drawings
* F6 (build steps) FIXED: least time a step over 28 warm builds: median 1.15-1.50 -> 0.27-0.29 ms, p90 2.6-3.3 ->
  1.0-1.1, longest 7-18 -> 3.4; the first cold build is stated as a known limit
* F7 (wild numbers) FIXED: 3,315 wild values, one at a time, over the 25 kinds of number in a real plan: none throws,
  none leaves a point, box or bud outside the hive's room, no run total over 595 m, at most 4.1 ms to clean; 75 whole
  builds with a capsule and frames: no error, no NaN
* F8 in part: the car at one size, the trachea 0.70-1.00, the swell matte, unlit from inside and lit as its deck's
  tubes are; no rider drawn
* F9 (the walker drawn twice) FIXED: let go when her id is in the world, taken again when it leaves; the ids match the
  snapshot's
* F10 in part: checks for findings 2-4 and a case for each deck's own power in the shader test, both real
* No check removed or loosened by the repair; every repair commit read in full
* Content boundaries: the word suite passes on the merged tree; the added lines, doc_delta.md and every picture read
  clean

## Runs

| run | result |
|---|---|
| hrun light, branch head, quiet machine (08:52): decks, factory_client, hud --no-browser, standins, devices, ufo_client, biomech, panel_client, people --no-browser | all rc 0 (decks: 89 checks) |
| hrun browser test_hollow_shaders.py, branch head | rc 0, ALL OK |
| hrun light, merged tree f52e1241, load 35-40: words, devices, standins, ufo_client, biomech, hud --no-browser, people --no-browser, client_state | all rc 0 |
| hrun light, merged tree, load 35-40: test_hollow_decks.py, test_hollow_factory_client.py, test_hollow_panel_client.py | rc 1 each, by clock checks alone |
| hrun timed test_hollow_panel_client.py, merged tree | rc 0 |
| hrun timed test_hollow_decks.py, branch head | rc 1, its two clock checks alone (finding 5) |
| hrun timed test_hollow_factory_client.py, merged tree once and factory 3756b6c itself twice, load 45-55 | rc 1 each time, on the trunk too: the frame() clock check alone; not this package's |
| hrun light test_map_creative.py, merged tree, load 40 | rc 1, 16 checks (chunks not loaded in time): it reads nothing of web/, and the merged tree's server files are the trunk's; not this package's |
| hrun light, the repaired test on the code before the repair (a573885) | 16 FAILED, as the repairer says: F2, F3, F4, F5, F7 and F9 by their own checks; the conduit and bud sections (F1, F6, F8) stop at functions the old code does not have |
| 37 guards broken one at a time on a copy of the head | 29 noticed, 8 not (findings 2, 3 and 4) |
| the first verifier's probes p1, p2, p4, p6, p7, p9 on the head | as they should be: 16 of 16 climbs right, branches joined, far points dropped, no build error |
| the suite and my probes on a copy with the fixes proposed for findings 1 (profile), 2 and 3 | only the two clock checks fail; the car, map and courtyard probes are clean |

## Notes

Prose: runs/wp25/reverdict.md. Probes and scripts: runs/wp25/verify2/; pictures, plans and logs: out/wp25-rv2/ and
runs/wp25-rv2/logs/. factory-next already holds this branch as a preview merge with these 8 files unchanged, so the
fixes apply there too. For the coordinator, no change needed now: on large hives hub_blood -> hub_works goes 79 m by
the column, a trip the server does not send; at r 1.0 the trachea swallows a few more metres of neighbouring mains
than at 0.7 (large: 18.5 m of haem against 15), mostly the generator's routes; while a finished bud sinks, its crown
shows through the standing device for about a second; the dark slots at a run's end, where the root flare's neck has
the tube's own radius, were there before the repair; a wholly invented plan at the 20 km cap still gives merge steps
of about a third of a second at this load, no single wild value does.
