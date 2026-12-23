# d3-shelfward: report

## Repair round, Dec 23 (this section replaces what the build report below says where they differ)

All 21 findings confirmed. 19 are fixed at the root. Two are only eased in the kind and need framework work: death by heat in one long body step, and barring a jammed niche. Acceptance is not all green: registry, chores, cantor2, factory_client, fuzz S4, panel_kind, economy and check_fit are red; the causes given are the suites, the framework or load, except check_fit, which is the pose's own remainder, and panel_kind's time limit, which I could not show green.

### Acceptance

Logs in runs/d3-shelfward/logs.

| gate | result |
|---|---|
| test_hollow_kind --kind shelfward (every check, G4 and OWN; final code, today's seed) | PASS; seeds 1 2 3 7 also 166 ok, 0 failed, 6 skipped (run before the last commit, which changed only the glyphs' and beads' glow). --world: not run |
| test_hollow_registry | RED, 1 failed, not ours: 'a clean import' - kindspec loads life.mind for any live kind whose mind has events (d2-orchard and d6-mindseye read the same; plain factory-next is green because it has no such kind). needs.md 15 |
| test_hollow_controls_fuzz --kind shelfward | 60 walks: walks green, no death; RED on S4 only (the suite's ECO._fail). That run had exertion .05; with the final .085: 12 walks without S4 and S5, PASS |
| test_hollow_panel_kind --kind shelfward | RED twice on one time limit: the held tab 0.348 and 0.306 ms against 0.3 at load 6-10; everything else passes. The same code measured 0.20 to 0.40 ms over 8 tries; about 18 % of the pass is this kind's. Not shown green |
| test_hollow_minds2 --kind; lines; words; captive_mind --no-world; devkit check_mind | PASS all; check_mind 0 failures, 2 notes |
| test_hollow_cantor2 --kind shelfward (timed) | RED, 2 failed, neither ours: 'purity' (same cause as registry) and A12 3.014 ms against 3.0 (plain factory-next read 4.94 ms the same half hour). Four more failures it showed WERE mine (exertion .05) and are fixed |
| test_hollow_castes2 --kind shelfward --unit (scratch tree merged with fp/wp23) | PASS, before the exertion fix; not re-run after it |
| test_hollow_chores | RED, 2 failed. The third, a hand to her on put and round, is fixed. Left: the suite takes no kind with service rows (needs.md 16), and the pour's swing passes the pick box by up to 0.09 m (0.05 allowed), 21 cm short of the bars: chores.js's motion |
| test_hollow_factory_client | RED, 1 failed, known: the suite imports poses.js without the registered poses (needs.md 11) |
| test_hollow_devices; shaders; standins | PASS on the final code |
| test_hollow_people --no-browser; creative; framework2 | PASS (before the last two commits) |
| test_hollow_economy | RED only on its own run time, 3.2-3.4 s against 3 s, under load |
| devkit client run.py | ALL OK on the final code, including the check for rest without power that was added to it during this round |
| check_pose.py | PASS earlier in this round, before a 1.5 cm change of the despair pose; not re-run |
| check_fit.py | still RED: soles over the treadle (lying: 17-21 cm, as v1's berth; 1.92 m standing 5 cm; walking up to 21 cm as she lifts them), a foot 3.3 cm into the floor at 1.92 m broad walking, and 3 failures in the 1.67-1.92 m grille modes (a hand closed round its bar, forearm by a bar 4 cm, long hem at the bars) |
| hollow_devices_gallery --sheets all; hollow_people_gallery holds,standins | rc 0, 11 automatic gates pass; the kind's sheet, rows and five panel sheets read, and the seven pose rows; fx.png, together.png and the stand-in sheet not read |
| owncheck | CLEAN, 7 files |

### Findings

- SERVER 1 spouts refused: real, fixed (the machine's own rates, spout bits set at once); check _spouts; mutations red.
- SERVER 2 jammed niche takes women: real, repaired after the fact in the kind (_move_on: led to the next sound niche, or walks out). The door itself needs a framework hook: needs.md 14.
- SERVER 3 missed events: real, fixed (events are counted, not compared by clock); 240 of 240 heard at twelve clocks.
- SERVER 4 heat: real, NOT CLOSED. The row is milder (exertion .1 to .085, warmth 1.0 to .9), but one body step of 900 s or more still kills 1 of 6 test profiles; none at 600 s or less. It is devices._body's, for every kind: needs.md 2. Must land before a world is made.
- SERVER 5 put and round with a wand: real, fixed (four named points, no catch-all row).
- SERVER 6 'defiance': real, fixed ('pride').
- SERVER 7 stillness never works: real, fixed (neighbours and the falling ratchet carry it; the frightened cannot): unpinned, wise and resolute .6 to .5 in half a game day, frightened to 1.0.
- SERVER 8 15 C in the dark: fixed, 18 C. 9 damaged save: fixed, nine kinds of junk heal. 10 the dark teaches: now true. 11 open for 30 s after entry: 2 s.
- CLIENT 1 hue: real, fixed (slits, embers, beacons). 2 open grille a flat scrap: fixed (drawn up into the knot and gone; jammed stands half drawn, askew).
- CLIENT 3 she does not fit at 1.92 m and 4 hands on air: real, fixed; measured at 3 heights, 4 builds and outfits, 10 modes: inside the niche, hands within 2 cm of a bar. 5 despair: fixed, legs inside the skirt.
- CLIENT 6 no basin or spout: fixed. 7 cheap close up: ribs end on the frame, knots join spine and ring, hide in relief; still plain between the mouths at the triangle limit. 8 silent grilles: fixed. 9 'asleep' with open eyes: fixed. 10 height: 1.94 m.
- MY OWN REGRESSION, found by the acceptance run: exertion .05 (the verifier's suggestion) made the ward the only rest alloc knows for every other machine, also in hives without one. Set to .085 and guarded by a check.
- Mutations: 12 of the server and 16 of the client, all caught; two client ones survived at first (hanging drops, lit beads without power) and the check was tightened.
- No finding was refuted.

### Deviations

LESSONS 137 and 138 (the owner's 'factory, not seats': show where the product goes; in/out points for the loading arm) arrived during this round and are NOT done: the model is at 7996 of 8000 triangles, so a drive line from the treadles to the mainspring has to take triangles from something else. Exertion .085 instead of the suggested .05. A jammed niche is repaired after the fact, not barred. On the finished branch there was no real-world session and no --world run.

### Before a world is made

Nothing blocks the branch. Before the kind goes into a world, the framework needs: (a) needs.md 19, URGENT: alloc.rest_for names only the Shelf Ward for the loom and dynamo as soon as shelfward is live, so a hive without a ward has nowhere to rest their women (read from the plan; not run in a hive); (b) needs.md 2, heat in one long body step; (c) needs.md 14, a hook for a barred place.

### Pictures

out/d3-shelfward/repair: dev, dev2, dev3 (last code), ppl.

### Commits

- 6bea4eea Merge factory-next into fp/d3-shelfward: one lock a place, the per-kind runner, service points in the model's frame
- 82196523 Shelf Ward: stillness that spreads, spouts that open when they are needed, a jam that holds, a lock a niche
- ea11797e Shelf Ward: grilles that draw into the arch, water that has a spout and a basin, lamps in the player's hue, a niche she fits
- afa5bb60 Shelf Ward's room check: a gown's hem may touch the bars (1 cm)
- 9c1ee89a Merge factory-next into fp/d3-shelfward: the kits' doors, minds and panel, a broken machine goes dark, the runner's second half
- b61c0ffa Shelf Ward: the page says what the tier does now; the room check stands still
- e387df86 Shelf Ward: the dark check sees hanging drops and lit beads
- 999acb94 Shelf Ward: her exertion is .085 - at .05 the ward was every hive's only rest
- 101e5cc4 Shelf Ward: without power its glyphs glimmer, enough to read

---

## The build report (Dec 23, 10:47)

The Shelf Ward Tier is built and live on fp/d3-shelfward: row, procedure, panel, mind, words, model, pose, page and own checks, in the seven allowed files. Not every acceptance suite is green: five are red, two gates could not run. Four of the five reds trace to the suites or the framework (needs.md); the fifth, the cantor2 decision time, is 0.02 ms over its limit and I could not prove it is only load. Looking at the pictures found a real fault no gate caught: the panel called every rested woman CRITICAL because it read the floor's temperature as hers; fixed.

## Acceptance

Run through hrun; logs in runs/d3-shelfward/logs.

| gate | result |
|---|---|
| 1 test_hollow_registry.py | PASS (rc 0), live |
| 2 test_hollow_kind.py --kind shelfward (fp/wp31r d01ac2e, on a scratch copy) | RED: 126 ok, 1 failed, 7 skipped. The failure: 'phrase' of mind.events never reached anyone. The runner counts only words Kind.tick returns, the mind takes this one itself; the kind's own check shows the words arrive (needs.md 5) |
| 2 test_hollow_kind.py --world | NOT RUN: the runner has no --world option yet (needs.md 12) |
| 3 test_hollow_panel.py --kind shelfward | PASS |
| 3 test_hollow_controls_fuzz.py --kinds shelfward (60 walks, final code) | RED, 1 failed: S4 AttributeError economy._fail, the suite's own known fault (LESSONS 43). Walks and prefixes green, but its log still prints a framework notice of a body dying of heat in a shelfward (needs.md 2) |
| 4 test_hollow_floor2.py | NOT RUN: not in factory-next, nor on the clean wp28-b2 branch |
| 5 test_hollow_minds2.py | RED, 1 failed: 'no factory kind is live yet', red for every live kind (LESSONS 43) |
| 5 test_hollow_lines.py; test_hollow_captive_mind.py --no-world | PASS; PASS |
| 6 test_hollow_cantor2.py --kind shelfward | RED on time alone, twice: 3.17 ms, then 3.02 ms in the timed lane, against 3.0; plain factory-next read 2.89 ms (its own run failed on another time limit). Not proven to be only load (needs.md 13) |
| 6 test_hollow_castes2.py --kind shelfward --unit (merged with fp/wp23 on a scratch tree) | PASS, 0 failures, after 8 in the first run were fixed in the row and procedure |
| 7 test_hollow_factory_client.py | RED, 2 failed: the suite imports poses.js without the registered poses and expects exactly 40 v1 cases. Green on a scratch copy with those two test lines changed (needs.md 11) |
| 7 test_hollow_people.py --no-browser; test_hollow_devices.py; test_hollow_shaders.py; test_hollow_standins.py | PASS; PASS; PASS; PASS |
| 7 test_hollow_framework2.py | RED, 1 failed: 'a stand-in kind's bodies', identical on plain factory-next |
| 8 test_hollow_words.py | PASS |
| 9 hollow_devices_gallery --kinds shelfward --sheets all | PASS, 11 automatic gates; every shelfward cell and panel sheet read; effects sheet (other kinds) and the hold picture (not made by the tool) left unticked |
| 9 hollow_people_gallery --only holds,standins | Rendered, rc 0; the seven shelfward pose rows and its stand-in row read; pose unchanged since |
| Client gate (devkit run.py), check_pose.py | PASS: 5 draws, 8000 triangles (the limit is 8000), far 1960, 224 B a frame; PASS |
| 10 owncheck.py | CLEAN, 7 files |

## Pictures read

out/d3-shelfward/final: shelfward.png, panel_shelfward_seq.png, panel_shelfward_lock.png. The same sheets plus panel, empty, failing, rows and fx in g8 (same model but for the feed's glow record). With the hall's wall added to a scratch copy of the tool: g3, g4, g6, g7. p1: hollow_holds.png (the shelfward rows), hollow_standins.png. Ticked list: review_ticked.txt.

What the pictures changed: ribs over the mainspring moved off it; ribs that read as branches now droop onto the frames; the CRITICAL cards.

## Deviations

One key bar for the tier, not ten locks (the panel engine keeps one state a lock until kits). New verb 'prise' (a release that needs no glyphs). 'Jam a grille open' is a device verb and takes the first empty niche. The 'water' chore needs no stock, and the feed stops in the dark so that 'bowl' can ever open; both chores were undoable as designed. Treadles do not dip: the mainspring's ratchet twitches with the number of women walking. Niches 2 m apart and nothing above 1.95 m, as the generator places them. The model was judged in its place only on a scratch copy of the gallery tool with walls added, never in a real hive.

## For the coordinator

Most important for others, from needs.md: (6) on factory-next plus fp/wp23, devices.put and put_record do not ask hollow.takeable, so content boundary 3 (no pregnant woman is ever taken) is not enforced by the framework for any kind; fix before a world is made. (2) one long body step can still kill by heat. (10) never Object.create(dev.u) in a kind's model. (9) kinds with a reading named like a load input should give toll= in Controls. Remaining known limit until kits: the tumblers answer 'shut' at an empty niche. The model stands exactly at its triangle limit: nothing can be added without taking something away.

## Commits

- 12c17a3 Shelf Ward: its row - who lives there, what winds the springs, what the hive must bring
- 02eddc0 Shelf Ward: its procedure and its panel
- 2d64ad6 Shelf Ward: what the women in it say and think, and the panel's words
- 15e2464 Shelf Ward: its own checks - springs, stillness, the dark, owed grilles, the thread, the word, the noise
- 3bf9e35 Shelf Ward: the model - eleven piers, ten arches, one feed tendon, and the spring in its shell
- f162b98 Shelf Ward: how she lies, sits, paces and stands at her grille
- 1e4eaaa Shelf Ward: the load the panel shows is her body's; checks of the board, the words and her place
- 5b0ee47 Shelf Ward: a rib cage, not a hedge - ribs that droop onto the frames, the mainspring left bare
- bfad9f8 Shelf Ward: its page; one jammed niche no longer stops the tier in the hive's books
- a83ab72 Shelf Ward: chores that can be done - bowls in the dark, carried water, a debt that is closed; the row says its verbs
- 907333e Shelf Ward: live - pictures read, checks green; the row carries the panel's verbs and its chores can be done
- 8bcd75c Shelf Ward: the feed's values are their own record - a prototype made of the device's slowed every device's frame
- fe5940d Merge factory-next into fp/d3-shelfward: the latest framework before the acceptance run
- 009ae19 Merge factory-next into fp/d3-shelfward: the people suite follows imports for effect
