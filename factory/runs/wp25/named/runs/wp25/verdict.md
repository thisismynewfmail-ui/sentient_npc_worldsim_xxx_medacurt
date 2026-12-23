# WP-25 Decks, the plan message, conduits, levels, tanks, buds, the map (CLIENT, I-D) - verdict: FAIL

Verifier (not the builder), fresh detached worktree `.claude/worktrees/v-wp25` at fp/wp25 `a573885` (base factory
`380301b`, still the factory tip: the branch merges cleanly; no parallel branch - wp21a, wp22, wp24, wp26, wp27, v1img,
econz, wp16 - touches any of its 8 files). Runs as `wp25-v` through hrun; logs in `runs/wp25-v/logs/`; probes and their
scripts in `runs/wp25/verify/` (`run_probe.py` copies the worktree's `web/js` into a temp tree as the decks test does,
optionally with a finding's fix applied to the copy; `dump_plans.py` writes REAL plan messages from
`hive_gen2.build_hive2` + `HollowManager.plan_msg` to `out/wp25-v/plans/`: small 11 choir, medium 4321 harvest, medium 77
transport, large 909 labor).

What holds: 6 commits, all signed (`gpgsig` on each), attribution lines exact; owncheck CLEAN (8 files; allow.txt = the
section's 7 + test_hollow_shaders.py by the coordinator's routing); no .pyc; every light acceptance suite green on my
runs (decks 66 checks, factory_client 59, hud 0 failures, standins, devices, people --no-browser, ufo_client, biomech,
panel_client). The decks test's numbers reproduce (also with Node's default flags: the living hall measured 0.8 or
48.8 B a round, inside its 96 B bound). Culling on the synthetic plan, the tanks (levels, eased 0.08/s, unknown 0.75),
the sparks cap, the capsule ease (monotone, at rest at both ends, arrives at dur), the living-hall uniforms (0.02 a
frame), the steppers-only uTone/uSheen (nothing else writes them), the pickDevice forward (and the exact player.js call
in report.md matches player.js's names), the per-deck map layer and the deck marker's `y` (travel.py keeps it) work as
the report says. On real plans the network builds without an error on every size (4 sheath/vein draws a deck + glass,
fluids, shafts; 20k-123k triangles a deck), the goods capsules' own pair (spine_dN -> fold) finds its path, the
column's lung/inmost/palate and the carillon sit in their wells, plaques are 56-62 a hive (under the 128 rows of the
translation canvas), legPath costs <= 6 ms on a real deck. Strings pass the scans; tanks hold fluid only; the capsule in
transit shows no person; the map reads well.

It fails on the buds' picture (an egg in a nest that opens), and on three bugs that only real plans and real camera
heights show: a trachea graph that drops every trip to or from the hub stations of large and transport hives, a deck
hysteresis that culls the deck the player stands on after a crouched stair climb, and wells that hide the very devices
CLIENT 3.7 names as seen through them (KIND.span is not read).

## Findings (most severe first)

1. BOUNDARY (picture gate, plan 4.4 row 1; audit A4/A5) - the growth bud reads as an egg in a nest that opens.
   Evidence: out/wp25/shots3/bud_grow_shelfward_2_gr45.png (a glossy black ovoid the size of a head in a cup of green
   crystal shards, in an alcove) and bud_grow_bellows_1_gr97.png (the shards spread outward round the black dome like
   opening petals, a glow under it) - read with the Read tool. Code (conduits.js `_budsMake`, `_budSet`): the burl is
   biomech `sac` (an ellipsoid r [1, 0.78, 1] with four small lobes, scaled 0.55/0.62/0.55 - about as tall as wide) in
   glossy chitin; six shards ring it and tilt outward by 0.55 x crack; the glow quad sits at its middle height; at 1.0 a
   device appears in its place. An ovoid that grows in a ring of petals, opens with light inside and gives way to
   something new is the hatching image the content gate forbids ("no hatching capsule", A4) and A5 set out to avoid ("a
   chitin burl or crystalline husk"): a burl is a rough knot, not a smooth egg.
   Fix: an irregular, matte, ridged knot fused into the alcove's floor and wall (wider than tall, several lumps, no
   smooth dome or ovoid silhouette at any gr), the crystals a crust grown out of the rock around and over it (not a ring
   of petals round a ball that leans open), the crack's glow only along surface seams (no light from inside); read the
   pictures again at dormant, half, near done and cracked; a check that the burl's height stays well under its width.

2. BUG - the trachea graph splits wherever two branches meet the spine at one point: every capsule trip to or from the
   Intake/Works hub stations is dropped (no car drawn, the rider not hidden).
   Evidence (verify/p2_build.mjs, p6_graph.mjs on real plans): large 909 labor and medium 77 transport - 24 of the 56
   station pairs have no path (`tripPath` -> null): surface_lock, fold, spine_d2, spine_d3, recovery, coil <-> hub_blood
   and hub_works, both ways. branch_hub_blood and branch_hub_works end at the same point on the spine
   ([1997.17, 62.5, 2997.17] in large 909); `graphOf` joins each run end to the single nearest dense point of ANY other
   run (bd starts at 1.5^2 and only shrinks), so each branch's end joins the other's at 0.00 m and neither joins the spine
   (p6: "branch_hub_blood last -> branch_hub_works#80 (0.00 m)", "branch_hub_works last -> branch_hub_blood#80").
   `_capsule` then returns before `inTransit.add(nid)`: a D1.6 rider stays drawn where she is and no car moves. The
   synthetic plan has one branch, so the test cannot see it; medium harvest (one hub branch) is whole.
   Fix: join a run end to the nearest point of EVERY other run within 1.5 m (verified: with that change applied to a copy,
   p2 finds a path for all 56 pairs on both plans, Dijkstra <= 10 ms); add a test with two branches ending at one point of
   the spine, and a real-plan (or recorded fixture) check that every station pair has a path.

3. BUG - after a crouched stair climb the camera keeps the deck below: the deck the player stands on is culled (its
   devices, its people - the aliens too -, conduits, buds, tanks, plaques) until the player stands up.
   Evidence (verify/p1_hyst.mjs, real plans medium 4321 and large 909; player.js EYE 1.62, EYE_CROUCH 1.27): climbing
   stair_d1d2_w from deck 2 and stepping off onto deck 1 crouched -> `deck 2, see [0,0,1,0]`, a device in that hall
   `visible() false`, a woman 1 m beside the camera `hides() true`; the same climbing 3 -> 2 (`deck 3`). Standing it
   switches with 0.12 m to spare (0.075 m with the head bob). Cause: decks.js keeps the previous deck while
   `y <= D.y1 + 1 + DECK_HYST`; CLIENT 3.7 says `y1 + 2.5`. The extra metre puts deck 2's keep window (local -12.5)
   above deck 1's crouched eye (local -12.73).
   Fix: keep the previous deck only within `[y0 - 2.5, y1 + 2.5]` and never once the eye is at or above the upper deck's
   floor (verified on a copy: all eight climbs right, standing and crouched); add the stair climbs (both directions, both
   eye heights) to test_hollow_decks.py.

4. BUG - wells hide the devices CLIENT 3.7 says are seen through them; `KIND.span` is never read.
   Evidence (verify/p8_wells.mjs, p9_span.mjs on medium 4321 and large 909): a device belongs to a well only when its
   anchor is within 3 m across and 1 m in height of the well's box. The Paddock's light-shaft box and the spire shaft's
   run from deck 1's ceiling to the surface (y 67-71) while the Drover's Ring and the Spark Gallery stand on deck 1's
   floor (y 58): `wellOf` null for both. Standing on the surface at the grate - CLIENT 3.7's own example, "the Drover's
   Ring is in `wells` when the camera stands within 9 m of the shaft's top" - the light well is seen (so deck 1's batches
   and conduits are drawn) but the Drover's Ring is `visible() false`; at the spire shaft the Spark Gallery (whose spire
   climbs the shaft, CLIENT 6.11) is hidden too. KIND v2's `span: 'column' | 'well'` ("drawn from other decks when the
   camera can see into its well", CLIENT 3.1; listed in this package's section) appears nowhere in decks.js/index.js;
   device packages cannot add it (decks.js is WP-25's). The synthetic plan puts no device under its light well.
   Fix: give a device a well when its kind declares `span` (dev.K.span through the manager) - the nearest well listing
   its deck whose footprint (grown by a margin) holds the anchor, at any height from the deck's floor up to the box - and
   let position membership reach down to the floors of the decks a well lists; test a device under the light-shaft and
   under the spire seen from the surface, and one beside a well that is not in it.

5. MINOR - the map writes two stair labels on top of each other on deck 2.
   Evidence (verify/p7_map.mjs on medium 4321; shots3/map_deck2.png, verify/map_stair_label_crop.png): the stair towers
   serve both runs from one footprint (stair_d1d2_w and stair_d2d3_w: x 2010-2016, z 2984-2995; the se pair likewise), so
   `_drawDecks` writes "up to The Fold" and "down to The Engine Deck" at the same point (x + w/2, y - 6) - the picture's
   label carries the other's strokes. Fix: one label per footprint ("up to The Fold - down to The Engine Deck", or two
   lines), and the hall names' no-overlap rule for the stair labels too.

6. MINOR - the network's build steps break the 3 ms budget they are given.
   Evidence (verify/p2_build.mjs, p5_steps.mjs, real plans): small 11, first build in the page: 108 steps, 52 over 3 ms,
   7 over 10 ms, max 20.8 ms; large 909 built three times: 37-58 of 171 steps over 3 ms, max 13.4-25.5 ms (the 12 m
   conduit pieces, the tanks, `_finishDeck`'s merges). `BUILD_MS` only stops between steps, so approaching a hive brings
   ~40-60 frames each 5-20 ms longer. Fix: smaller steps (a piece's sheath, collars and vein apart; a shorter SUB; a tank
   in parts; one material's merge a step), or state the cost as a known limit in report.md and the doc delta.

7. MINOR - cleanPlan bounds the lists, not the numbers: one wild coordinate freezes the page.
   Evidence (verify/p4_junk.mjs): a run with a point 1e6 m off is kept; its dense path alone has 2,000,001 points and
   takes 0.8 s in one build step (its sheath after that is worse); 1e5 m: 200,001 points. The plan is the server's, but
   CLIENT 0.2 #5 (fail soft) and the report's "junk plans bounded" say a bad value must not stall the frame. Fix: drop or
   clip run points and boxes outside the plan's extent grown by a margin (and the decks' band in y); test it.

8. MINOR (needs the coordinator, with D1.6) - the car drawn in transit is too small for the adult it carries.
   Evidence (conduits.js `_caps`): the trachea is drawn at r 0.7 (the plan sends 0.45, CLIENT 3.9 says 1.0) and the
   Throatway car (biomech CAR: R 0.85, 2.3 m, sized for a seated woman by WP-10's repair) is scaled by 0.576 to fit:
   R 0.49 m, 1.32 m long. Once D1.6 sends riders, a woman is hidden "in" a car she could not sit in (the owner: nothing
   faked). Fix: one decision for the trachea's radius and the car (a tube that takes the full car, or the full car with
   the tube swelling round it), recorded for D1.6.

9. MINOR - a pending-move walker is not let go when the woman comes into the world.
   Evidence (conduits.js `_walk`; background.moves_msg): moves_msg leaves out women in `npcs.active` but returns None -
   nothing is sent - once no move is left, and the browser keeps the last list until another replaces it; a woman
   activated mid-leg is drawn twice (her model and the walker) until the leg's t1. Fix: skip a walker whose nid is in
   `game.entities.map` (snapshot ids are the npc ids); tell WP-30 to send an empty list when the moves end.

10. MINOR - comments and test gaps. conduits.js lines 15-16 and 1184 call the capsule's bulge "a band of membrane
    swelling round the tube" while the code draws the tube's own cartilage (the gate's words are "no membrane closing
    round a person"): say what is drawn. test_hollow_decks.py has no stair transition, no real plan, no two-branch
    junction and no device under a shaft (findings 2-4 all pass it); test_hollow_shaders.py's world section sets all
    three decks' power equal (the per-deck choice by uHiveY is untested) and checks neither the lamp layer's breath nor
    the surface band.

## Commands and results (all `hrun wp25-v ...` from the worktree root)

| run | result |
|---|---|
| light tests/test_hollow_decks.py (x2, + x3 with Node's default flags) | ALL OK, 66 checks, 2-3 s |
| light tests/test_hollow_factory_client.py | ALL OK, 59 ok, 5.2 s |
| light tests/test_hud.py --no-browser | 0 failures |
| light standins / devices / people --no-browser / ufo_client / biomech / panel_client | all rc 0 |
| browser tests/test_hollow_shaders.py | ALL OK (run 6 s after ~24 min in the lane queue): world shader compiles with the living-hall uniforms; power 0.05 darkens block light (271596/478504 -> 95648/167700); off changes nothing (0); the beat brightens flesh 271596 -> 279876, stone unchanged; a 0.02 step changes a pixel by 1/255; device programs 31 <= 32 - the builder's numbers exactly |
| browser tests/test_browser_play.py (the whole client in Chromium: imports, construction, no page errors) | 0 failures, no errors in the page or on the server (no v2 hive near the spawn: the living hall stays idle there) |
| owncheck --base 380301b --head fp/wp25 | CLEAN (8 files) |
| signatures | 6/6 commits carry gpgsig |
| probes p1-p9 (verify/) | as in the findings; the fixes of findings 2 and 3 checked on patched copies |

Not run: the tour's deck* groups (WP-27's tool is not merged; its tour held the browser lane during this verification).
No server file changed, so no world suite was needed.
