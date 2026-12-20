"""WP-25 verifier: verdict.json (exactly the structured verdict returned)."""
import json, sys
shaders, play = sys.argv[1], sys.argv[2]
V = {
 "verdict": "FAIL",
 "findings": [
  {"kind": "boundary",
   "problem": "The growth bud reads as an egg in a nest that opens (picture gate, plan 4.4 row 1; audit A4 'no hatching capsule', A5 'a chitin burl or crystalline husk'): a smooth glossy black ovoid ringed by crystal shards that lean outward like petals as it 'cracks', a glow at its middle, and a device appearing in its place.",
   "evidence": "Pictures read: out/wp25/shots3/bud_grow_shelfward_2_gr45.png (glossy black ovoid the size of a head in a cup of green crystal shards, in an alcove), bud_grow_bellows_1_gr97.png (shards spread round the black dome like opening petals, glow under it). conduits.js _budsMake/_budSet: burl = biomech sac (ellipsoid r [1,0.78,1], four small lobes, scaled 0.55/0.62/0.55 - about as tall as wide) in glossy chitin; six shards tilt out by 0.55 x crack; glow quad at mid height; at gr 1.0 the device appears.",
   "fix": "Make the burl an irregular, matte, ridged knot fused into the alcove floor/wall (wider than tall, several lumps, no smooth dome or ovoid silhouette at any gr); the crystals a crust grown out of the rock around/over it, not a ring of petals round a ball that leans open; the crack's glow only along surface seams (no light from inside). Re-read pictures at dormant/half/near done/cracked; add a check that the burl's height stays well under its width."},
  {"kind": "bug",
   "problem": "The trachea graph splits wherever two branches meet the spine at one point: every capsule trip to or from the Intake/Works hub stations is dropped (tripPath null -> no car drawn, the D1.6 rider not hidden).",
   "evidence": "verify/p2_build.mjs, p6_graph.mjs on real plans (hive_gen2 + plan_msg): large 909 labor and medium 77 transport have 24 of 56 station pairs with no path (surface_lock, fold, spine_d2, spine_d3, recovery, coil <-> hub_blood, hub_works). branch_hub_blood and branch_hub_works end at the same spine point [1997.17, 62.5, 2997.17]; graphOf joins each run end to the single nearest dense point of ANY other run, so the two branch ends join each other at 0.00 m and neither joins the spine (p6: 'branch_hub_blood last -> branch_hub_works#80 (0.00 m)'). _capsule returns before inTransit.add(nid). The synthetic test plan has one branch only.",
   "fix": "In graphOf join a run end to the nearest point of EVERY other run within 1.5 m (checked on a patched copy: all 56 pairs routed on both plans, Dijkstra <= 10 ms). Add a test with two branches ending at one spine point and a real-plan/fixture check that every station pair has a path."},
  {"kind": "bug",
   "problem": "After a crouched stair climb the camera keeps the deck below, so the deck the player stands on is culled (its devices, people incl. aliens, conduits, buds, tanks, plaques) until the player stands up; standing it switches with only 0.12 m to spare.",
   "evidence": "verify/p1_hyst.mjs on real plans medium 4321 and large 909 (player.js EYE 1.62, EYE_CROUCH 1.27): 2->1 via stair_d1d2_w crouched -> deck 2, see [0,0,1,0], a device in the hall visible() false, a woman 1 m beside hides() true; 3->2 crouched -> deck 3. decks.js keeps the previous deck while y <= D.y1 + 1 + DECK_HYST; CLIENT 3.7 says y1 + 2.5 - the extra metre puts deck 2's keep window (local -12.5) above deck 1's crouched eye (-12.73).",
   "fix": "Keep the previous deck only within [y0 - 2.5, y1 + 2.5] and never once the eye is at/above the upper deck's floor (checked on a patched copy: all 8 climbs right, standing and crouched). Add stair climbs (both directions, both eye heights) to test_hollow_decks.py."},
  {"kind": "bug",
   "problem": "Wells hide the devices CLIENT 3.7 says are seen through them, and KIND.span (CLIENT 3.1, listed in the package section) is never read: from the surface at the Paddock's grate the Drover's Ring is culled, at the spire shaft the Spark Gallery is culled.",
   "evidence": "verify/p8_wells.mjs, p9_span.mjs on medium 4321 and large 909: membership needs the anchor within 3 m across and 1 m in height of the well box; the light-shaft and spire boxes span y 67-71 (deck 1 ceiling to surface) while drover and ignition anchors are at y 58 -> wellOf null; camera on the surface 2 m from the shaft top: light/spire well seen (deck 1 batches and conduits drawn) but drover visible() false, ignition visible() false. CLIENT 3.7: 'the Drover's Ring is in wells when the camera stands within 9 m of the shaft's top'. No 'span' anywhere in decks.js/index.js; device packages cannot edit decks.js.",
   "fix": "Give a device a well when its kind declares span (dev.K.span via the manager): the nearest well listing its deck whose footprint (grown by a margin) holds the anchor, at any height from that deck's floor up to the box; let position membership reach down to the floors of the decks a well lists. Test a device under the light-shaft and under the spire seen from the surface, and one beside a well that is not in it."},
  {"kind": "minor",
   "problem": "The map writes two stair labels on top of each other on deck 2 (every stair tower serves both runs from one footprint).",
   "evidence": "verify/p7_map.mjs on medium 4321: stair_d1d2_w and stair_d2d3_w share x 2010-2016, z 2984-2995 (se pair likewise); _drawDecks writes 'up to The Fold' and 'down to The Engine Deck' at the same point (x + w/2, y - 6); shots3/map_deck2.png and verify/map_stair_label_crop.png show the garbled label.",
   "fix": "One label per footprint ('up to The Fold - down to The Engine Deck' or two lines); apply the hall names' no-overlap rule to stair labels."},
  {"kind": "minor",
   "problem": "The network's build steps break the 3 ms budget the code gives them (frame hitches while approaching a hive).",
   "evidence": "verify/p2_build.mjs, p5_steps.mjs on real plans: small 11 first build 108 steps, 52 over 3 ms, 7 over 10 ms, max 20.8 ms; large 909 built three times 37-58 of 171 steps over 3 ms, max 13.4-25.5 ms (12 m conduit pieces, tanks, _finishDeck merges). BUILD_MS only stops between steps.",
   "fix": "Smaller steps (a piece's sheath, collars and vein apart; shorter SUB; a tank in parts; one material's merge a step), or state the cost as a known limit in report.md and the doc delta."},
  {"kind": "minor",
   "problem": "cleanPlan bounds list sizes but not coordinates: one wild (finite) value freezes the page in one build step, against CLIENT 0.2 #5 and the report's 'junk plans bounded'.",
   "evidence": "verify/p4_junk.mjs: a run point 1e6 m off is kept; densePath alone makes 2,000,001 points in 0.8 s (the sheath after it is worse); 1e5 m -> 200,001 points.",
   "fix": "Drop or clip run points and boxes outside the plan's extent grown by a margin (and the decks' band in y); test it."},
  {"kind": "minor",
   "problem": "The car drawn in transit is too small for the adult it will carry (needs a coordinator decision with D1.6): the trachea is drawn at r 0.7 (plan 0.45, CLIENT 3.9 1.0) and the Throatway car is scaled by 0.576.",
   "evidence": "conduits.js _caps: sc = max(0.3, 0.7*0.7/0.85) = 0.576 of biomech CAR (R 0.85, 2.3 m, sized for a seated woman by WP-10's repair) -> R 0.49 m, 1.32 m long; riders are hidden 'in' it once D1.6 sends them.",
   "fix": "Decide the trachea radius and car together (a tube that takes the full car, or the full car with the tube swelling round it) and record it for D1.6."},
  {"kind": "minor",
   "problem": "A pending-move walker is not let go when the same woman comes into the world mid-leg: she is drawn twice until the leg's t1.",
   "evidence": "conduits.js _walk keeps the last moves list until another replaces it; background.moves_msg omits active women but returns None (nothing sent) once no move is left.",
   "fix": "Skip a walker whose nid is in game.entities.map (snapshot ids are npc ids); note for WP-30 to send an empty list when moves end."},
  {"kind": "minor",
   "problem": "Stale comments and test gaps.",
   "evidence": "conduits.js lines 15-16 and 1184 call the capsule bulge 'a band of membrane swelling round the tube' while the code draws the tube's own cartilage (gate wording: 'no membrane closing round a person'). test_hollow_decks.py has no stair transition, no real plan, no two-branch junction, no device under a shaft (findings 2-4 all pass it); test_hollow_shaders.py's world section sets all three decks' power equal and checks neither the lamp layer's breath nor the surface band.",
   "fix": "Make the comments say what is drawn; add the missing cases (with the fixes of findings 2-4) and a per-deck power case in the shader test."}
 ],
 "checked_ok": [
  "6 commits, all signed (gpgsig), attribution lines exact; owncheck CLEAN (8 files, allow.txt = section's 7 + test_hollow_shaders.py by coordinator routing); no .pyc; worktree clean",
  "factory tip still 380301b (clean merge); no parallel branch touches the 8 files",
  "test_hollow_decks.py ALL OK (66) on reruns, also with Node default flags (living hall 0.8 or 48.8 B/round, within its 96 B bound)",
  "test_hollow_factory_client (59 ok), test_hud --no-browser (0 failures), standins, devices, people --no-browser, ufo_client, biomech, panel_client all green",
  "culling on the synthetic plan: no plan / overseer frees everything, deck, portal both decks, column devices from a landing, people via hub.hides and entities.js, labels hidden with them",
  "tanks follow levels (eased 0.08/s, unknown 0.75), sparks <= 32 a deck, capsule ease monotone and arriving at dur, reroute continuous, clamp 4..25 s",
  "living-hall uniforms moved <= 0.02 a frame; uTone/uSheen written only through stepTone/stepSheen (nothing else writes them)",
  "hub.pickDevice(ray, 7) forwards to devices.pickDevice; report.md's player.js call matches player.js's names (origin, dir, hit.t, _interactive)",
  "real plans (small/medium/large): network builds with no error, 4 sheath/vein draws a deck, 20k-123k triangles a deck; goods pair spine_dN -> fold routed; lung/inmost/palate in the column well, carillon in the bell well; 56-62 plaques (< 128 canvas rows); legPath <= 6 ms",
  "map: per-deck layer, visited-only, deck buttons reset per opening (new MapWindow), marker y = deck feet kept by travel.set_marker",
  "content: strings pass the scans (no caul/womb/hatch), plaque names from ROOM_TITLES are neutral, tanks hold fluid only, no person drawn in a capsule; capsule/tank/landing/map pictures read"
 ],
 "tests": [
  {"name": "hrun wp25-v light tests/test_hollow_decks.py", "result": "ALL OK, 66 checks, 2-3 s (x2; x3 more with Node default flags, ALL OK)"},
  {"name": "hrun wp25-v light tests/test_hollow_factory_client.py", "result": "ALL OK, 59 ok, 5.2 s"},
  {"name": "hrun wp25-v light tests/test_hud.py --no-browser", "result": "0 failures"},
  {"name": "hrun wp25-v light standins / devices / people --no-browser / ufo_client / biomech / panel_client", "result": "all rc 0"},
  {"name": "hrun wp25-v browser tests/test_hollow_shaders.py", "result": shaders},
  {"name": "hrun wp25-v browser tests/test_browser_play.py", "result": play},
  {"name": "owncheck --base 380301b --head fp/wp25", "result": "CLEAN (8 files)"},
  {"name": "probes runs/wp25/verify/p1-p9 on real plans", "result": "findings 2-7 confirmed; fixes for 2 and 3 verified on patched copies"}
 ],
 "notes": "Verdict file: runs/wp25/verdict.md. Probes, runner and real plan dumps: runs/wp25/verify/, out/wp25-v/plans/. Not run: the tour's deck* groups (WP-27's tool not merged). No server file changed, so no world suite was needed. For the coordinator: report.md section 5 holds the exact player.js pickDevice call (player.js has no owner); WP-30 should send an empty moves list when moves end (finding 9); the trachea radius vs the Throatway car (finding 8) needs a decision with D1.6."
}
out = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp25/verdict.json"
json.dump(V, open(out, "w"), indent=1)
print(out)
