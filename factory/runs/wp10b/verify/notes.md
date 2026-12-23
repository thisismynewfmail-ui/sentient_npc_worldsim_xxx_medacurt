# WP-10b verifier notes (started 2026-12-18 05:44 UTC)
## progress
- [ ] read report, doc_delta, design docs
- [ ] worktree v-wp10b
- [ ] commits: signed, attribution, model names, pyc, owncheck
- [ ] API probe old vs new
- [ ] fp/wp18 merge-tree + suites
- [ ] budgets: programs, vertex counts, alloc, light rule
- [ ] tests
- [ ] pictures (mine + factory 8214747)
- [ ] content gate
- [ ] verdict.md / verdict.json
## findings
## pre-registered suspicions (written before probing)
1. U built without makeUniforms (hub, tests, wp18) -> uSheen/uTone undefined -> GL default 0 -> cheap level silently / grade off.
2. GL_COMMON gains tone(), uniforms uTone/uSheen; GL_LAMPS lampLightT(): name collision in any other shader that includes these chunks (devices.js, wp18 kinds_common, ufo, standins/crowd).
3. Default changes (vertebra, ribCage, seatGeo throne/trough, ribArch, vertebralArch) ripple into 14 kinds / wp18 pinned budgets -> merged suites red.
4. Far quality (q .45) of new parts > 40% of near -> kinds cannot meet L1 <= 40% triangles; far heavier than WP-10's.
5. Light rule: uTone/uSheen/uFloorY/uEtch unwatched, a caller easing uTone per frame changes large lit surfaces > pulse rule; any uTime in new lit code (veins, film) -> time variation; crisp highlight sparkle.
6. Crowd/standin shader or garments getting sheen (invariant 1: no garment with sheen); Lavage dry.
7. Membrane back-light + veins make Hush Cradle chrysalis read more like a womb (A3 aggravated).
8. Flask lobes / drooping tubes / piston rod / iris -> phallic, breast, yonic reads; claws -> skeletal hand.
9. textures.js change touches terrain painters P.hollow_* (walls) not only bioLayers.
10. bioLayers count 21: consumers hard-coding 20.
11. APPLY per-frame: undefined uFloorY -> NaN, allocations.
12. shaders: #extension / textureLod / fwidth on SwiftShader; programs > 32 with new variants not in the test.
13. Report numbers (vertex counts, perf) not reproducible.

# ATTEMPT 2 (2026-12-19, after the owner's pause) - the first attempt above died before probing; its api_probe.out.json
# is from 2026-12-18 05:48. Redo everything from my own worktree; reuse stage.sh / api_probe.mjs approach.
## progress (attempt 2)
- worktree v-wp10b created at 13c5d8d
- commits: 6, all gpgsig=1, both attribution lines, no model names beyond the mandated trailer, no .pyc; owncheck CLEAN (5 files)
- factory now 5cd005b (WP-17 merged); fp/wp18 a58e6ee; base 8214747
- light suites on v-wp10b: biomech 36 ok, devices ALL OK, people --no-browser 0 fail, words 0 fail (logs runs/wp10b-v/logs/0238*)
- API probe api2.mjs -> api2.out.json: no export removed/renamed/sig changed. OLD GEOMETRY NOT REACHABLE for ribCage
  ({style:'tube'} = 6436 vs WP-10 5526: spine vertebrae new, no passthrough), ribArch default (keystone 3355->3745, no option),
  seatGeo throne/seatN/trough frames (9140->11690, 5280->6480, 7187->9000; no option). vertebralArch reachable via vert:{style:'v1'}.
  -> FINDING (bug/compat): report+doc_delta claim "ribCage({style:'tube'}) = WP-10's" is false; seats/ribArch silently changed.
- merge-tree fp/wp18 x fp/wp10b clean (08dcd71); factory x fp/wp10b clean (26f11ab)
- browser shaders suite launched (bg)
- fp/wp18 x wp10b merged tree (verify/m18 = 08dcd71): factory_client 44 ok, devices, biomech, words, ufo_client, panel_client, people --no-browser, shaders (browser, 31 programs) ALL GREEN
- sheets rendered with WP-10 tools: verify/sheets_new10, sheets_base10; montages cmp/*_base_vs_new.png
- LOOK: WP-10-shaped bone parts (seat frames, spars, ribArch, iris ring) read as polished chrome/pewter furniture, not bone (grade 0.4 + desat);
  metal floor shows hard-edged dark blotches + jagged stair-step reflection bands (cmp/zoom_floor.png) - cause: envAt floor(lod+0.5) whole-mip with noise-varied rough
- fp/wp19 also in flight (standins.js imports CROWD_FRAG/shaderMaterial/makeUniforms); merge-tree x wp10b clean (85ecb7e)
- BUDGET (budget.mjs/budget2.mjs -> budget.out): Choir Lung cage per CLIENT 6.12 (ribCage h7.8 w4.8 d4 n9 r0 .11 r1 .05):
  near 27900 tris (base 18780, +49%; hero budget 30k for the whole kind), far q.45 9668 (base 4848, +99%) -> cheap level not cheap.
  six thrones (Lattice) 86772 near (base 75348; hero 30k). ribBellows 13156/4656 tris; spinePiston 8454/3038; flask 6522/1560;
  spineColumn 2.4m 8954/3392; conduit 3.3m 6548/1200.
- fp/wp19 x wp10b (verify/m19): standins 1 FAIL (dynamo seats) = same FAIL on fp/wp19 alone (verify/w19) -> pre-existing WP-19 bug
- my director-tool renders (sheets_newD) pixel-identical to builder's sheets for bones/soft/glass/light/seats/hall/hall2/cheap/mono/forms1-4
  (machines/mats/hall_v1 differ ~1% px: lamp state carried between sheets in the tool - render-order artefact, not code)
- LOD A/B (patched_lod: envAt lod unquantised) removes the camouflage blotches on the metal floor (cmp/lod_ab_floor_zoom.png) -> CONFIRMED cause
- light rule: uSheen 1->0 changes 43% (hall of forms) / 55% (hall_v1) of lit pixels by >22% lum in one step; uTone .4->0: 0.8% >22%.
  gates are binary (if uSheen > 0.0) so easing cannot smooth them; neither uniform watched/rate-limited (report tells hub to drive them)
- no new uTime terms in any changed shader (grep of the diff); VEIN/GLYPH bodies untouched
- alloc (alloc.mjs): APPLY+stepLamp 0 typed arrays; APPLY new-space 2554 -> 3642 B/frame for 57 materials (doubles boxed by the new per keys) - not THREE/typed, pre-existing pattern -> note only
- bioLayers Node: median 10.5 -> 12.1 ms
- aliasing stills: cmp/zoom_mats_aliasing.png (2x2 blocky highlight on bone sac, sparkle on sinew, stair steps on carapace)
- content: no sexual/reproductive/gore forms in any sheet I read (bones, soft, glass, light, seats, hall, hall2, machines, mats, forms1-4); names/comments clean (strip/wound/mouth/lick hits are mechanical words in comments)
- factory 5cd005b x wp10b (verify/mf = 26f11ab): biomech, devices, words, ufo_client, panel_client, people --no-browser, hud --no-browser ALL GREEN
- fuzz (fuzz.mjs/fz2.mjs): conduit zero-length path THROWS, webbing 1pt THROWS, plateX(w,0) NaN positions (bounding sphere NaN); rest ok
- perf2.sh running (base vs new vs new@cheap; hall_v1, mats, seats)
- NEXT: write verdict.md/json, remove worktree
- verdict.md written 02:57; perf still waiting on lanes
- worktree v-wp10b removed 02:58; verdict.json written (FAIL, 8 findings)
