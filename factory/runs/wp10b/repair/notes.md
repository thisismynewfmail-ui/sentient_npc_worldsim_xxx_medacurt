# WP-10b repair notes (started 2026-12-19 03:00 UTC)
Worktree: /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-wp10b (fp/wp10b, head 13c5d8d at start)
Verdict: runs/wp10b/verdict.json (FAIL, 8 findings)
## progress
- [ ] read reports
- [ ] F1 old geometry reachable (ribCage tube spine v1, ribArch/seatGeo style v1)
- [ ] F2 budgets (ribBand cost by arc/q; kinds' L0/L1 estimates)
- [ ] F3 env lod fractional
- [ ] F4 uSheen/uTone continuous + stepSheen/stepTone + watch
- [ ] F5 bone less chrome
- [ ] F6 aliasing
- [ ] F7 forms (knuckle jitter, flask neck, hose wall, doc mapping)
- [ ] F8 fail-soft degenerate inputs
- [ ] suites via hrun
- [ ] report.md update, doc_delta
- [ ] repair_report.json
## 03:20 confirmed (probes re-run from repair/stage_base + stage_new; api2_before.json, budget_before.out)
- F1 CONFIRMED (api2: ribCage tube 5526 vs 6436; ribArch 3355 vs 3745; throne/seatN/trough frames differ; vertebralArch {style:'v1'} not passed)
- F2 CONFIRMED (lung cage 27900/9668 tris vs base 18780/4848; far verts 6416 > CLIENT 0.4 far part 6k)
- F3 CONFIRMED (cmp/zoom_floor.png, lod_ab_floor_zoom.png)
- F5 CONFIRMED (zoom_throne_ribcage: chrome furniture) ; F6 CONFIRMED (zoom_mats_aliasing) ; F7 CONFIRMED (flasks grenades, pegs)
## PLAN
- F1: vertebralArch o.style passthrough; ribCage style 'tube'/'v1' -> spine vert v1 (+ o.vert passthrough); ribArch {style:'v1'};
  seatGeo(type,{style:'v1'}) -> spine v1, trough ribCage tube. Test: fingerprints (count + weighted sums pos/nor/uv/idx) pinned from 8214747.
- F2: vertebraX: far body 7 rows; ring nseg 9; articular processes only with o.artic (spineColumn passes artic). ribBand: rings shape-driven
  (dense head near only, uniform capped 24*q), minRadial 4 at far; ribCage band segs 10. Target: every default <= WP-10 at q 1 and .45.
- F8: guard degenerate paths (conduit, webbing, tubeGrid...), plateX sizes; fuzz all new gens; suite odd-inputs.
- F3: envAt fractional lod. F4: uSheen scales gated terms (ks), stepSheen/stepTone (0.05/frame) exported in bmat; tests.
- F6: aw uncapped + core fade by fwidth; curvature fade on hf (fwidth(Ng)); sinew strand gloss fade by stripe fwidth.
- F5: bone: rougher, env * (1-stain), less desat, half grade; gloss matte in pores.
- F7: knuckles seeded jitter + sunk/fused; flask neck tapering into bone socket (no cross-bar, fewer tubes); conduit jitter; doc mapping.
## 03:15 COMMIT 5cdd520 (signed): F1 + F2 done (fp.mjs: 48 v1 cases exact; budget.mjs: every default <= WP-10 both q;
   lung cage 11160/2820 tris vs WP-10 18780/4848). Suite: WP10_FP (15 fingerprints) + WP10_COST checks; counts re-pinned.
   Tools: repair/tools (copy of director tools; render.sh -> repair/tools, port 8893). Renders take ~2 s a sheet.
NEXT: F8 fail-soft (biomech), then F7 forms, then shaders F3/F4/F6/F5.
## 03:21 COMMIT c8d52b3 F8 fail-soft (fuzz.mjs 101/101 finite; suite 77 odd cases)
## 03:31 COMMIT 19a2f83 F7 forms (knuckles tubercles, flask ferrule/sleeve, conduit jitter, old-gen pointers). bmat.js (F3-F6) uncommitted, tool: hose wall reworked
## 03:33 COMMIT de6bc51 F3-F6 shaders (fractional env lod, stepSheen/stepTone, AA, bone). lightstep_after.out: step 1.2% mean, 0% >22%
## 03:34 COMMIT 2535af4 flesh bundles (textures.js). NEXT: other suites, merges, final sheets, kinds budget table, report/doc_delta/repair_report
## 03:42 COMMIT 0e1b6a8 env one level per material (perf back to verified: perf2.txt). kinds table: budget_kinds.out
## 03:47 report.md + doc_delta.md updated; final reruns green (m18 at fp/wp18 0d3d5ca). NEXT: repair_report.json
## 03:48 DONE: repair_report.json written; all tasks complete
