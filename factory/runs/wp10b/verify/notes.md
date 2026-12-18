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
