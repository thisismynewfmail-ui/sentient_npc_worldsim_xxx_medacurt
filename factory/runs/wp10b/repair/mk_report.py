import json
R = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp10b"
out = {
 "commits": [
  "5cdd520 WP-10's frames reachable exactly; the new vertebra and band ribs no heavier than WP-10's (findings 1, 2)",
  "c8d52b3 The art pass's forms fail soft: odd paths and sizes make finite geometry, never a throw (finding 8)",
  "19a2f83 Forms that read grown, not made: tubercled knuckles, the flask's neck in a bone ferrule, uneven conduits (finding 7)",
  "de6bc51 Surfaces without blotches, flashes or sparkle, and bone that is bone (findings 3, 4, 5, 6)",
  "2535af4 Flesh in long fibred bundles, not a pavement of round lobes (finding 7)",
  "0e1b6a8 The mirrored hall read at one level a material: no blotches, and no cost over the verified tree (finding 3)"
 ],
 "summary": ("All 8 findings of the WP-10b verdict were confirmed with the verifier's probes and fixed on fp/wp10b (head 0e1b6a8), in six "
  "signed commits on top of the director's six. Every commit has gpgsig and both attribution lines; owncheck (base 8214747) is CLEAN on "
  "the same 5 files, with no .pyc.\n\n"
  "Bugs:\n"
  "- Finding 1: WP-10's cage, arch, spined seats and trough are reachable exactly again, through ribCage {style: 'tube'} and style 'v1' "
  "on ribArch, seatGeo/seatRow and vertebralArch. Checked on 48 cases against WP-10's own code; the suite pins 15 of them.\n"
  "- Finding 2: every default the art pass changed now costs no more than WP-10's at near and far quality. The Choir Lung's cage drops "
  "from 27,900 / 9,668 triangles to 11,160 / 2,820 (WP-10: 18,780 / 4,848). The report gives L0/L1 figures for ten kinds.\n\n"
  "Shaders:\n"
  "- Finding 3: no reflection blotches. The hall is read at one mip level per material, at the verified tree's SwiftShader cost.\n"
  "- Finding 4: uSheen and uTone ease instead of switching. New stepSheen/stepTone move them at most 0.05 a frame. One step changes the "
  "hall's lit pixels by 1.2 % on average and none by more than 22 %; the old one-frame switch moved 42-52 % of them past 22 %.\n"
  "- Finding 5: bone is matte, porous stained ivory, not chrome.\n"
  "- Finding 6: the bone checker, the sinew crosshatch sparkle and the floor's dashed scanlines are gone.\n\n"
  "Forms:\n"
  "- Finding 7: knuckles are now seeded, grown tubercles. The flask has a bone ferrule and a chitin sleeve, with no cross-bar and one "
  "feed tube. Conduits and the gallery's hose wall are uneven. Flesh is fibred bundles, not cobbles. The plain WP-10 generators point to "
  "the art pass's replacements.\n"
  "- Finding 8: the new generators no longer throw or make NaN on odd input (101 of 101 fuzz cases finite).\n\n"
  "All suites are green on the branch, on the fp/wp18 merged tree and on the fp/wp19 merged tree; every merge-tree is clean. "
  "report.md and doc_delta.md are updated."),
 "acceptance": [
  {"name": "tests/test_hollow_biomech.py (hrun wp10b light)", "result": "41 ok, ALL OK. New checks: WP-10's shapes stay reachable exactly (15 fingerprints made by 8214747's code); the art pass's defaults cost no more than WP-10's at either quality (11 parts); the forms fail soft (77 odd inputs); stepSheen/stepTone keep the light rule; the shader scales uSheen's terms and reads the hall at one level per material."},
  {"name": "tests/test_hollow_shaders.py (hrun wp10b browser)", "result": "14 ok, ALL OK. 31 of 32 programs, no shader error, glError 0. The 14 kinds and every part cover pixels. New check: one stepper frame moves a lit bone sac by at most 2 of 255 against 32 for the whole switch; a mutation restoring the binary gate fails it."},
  {"name": "test_hollow_devices / people --no-browser / words / hud --no-browser / ufo_client (light)", "result": "57 ok / 101 ok / 19 ok / 29 ok / 46 ok"},
  {"name": "fp/wp18 x fp/wp10b merged tree (git archive of merge-tree, hrun)", "result": "Against fp/wp18 0d3d5ca: factory_client 56 ok, shaders 14 ok, biomech 41 ok. Against fp/wp18 90c3e0c: factory_client 46, shaders 14, biomech 41, devices 57. All green."},
  {"name": "fp/wp19 (a452386) x fp/wp10b merged tree", "result": "standins 69 ok, people --no-browser 120 ok"},
  {"name": "git merge-tree against factory 683a3f2, fp/wp18 0d3d5ca, fp/wp19 a452386", "result": "clean"},
  {"name": "owncheck --base 8214747 --head fp/wp10b --allow runs/wp10b/allow.txt; signatures", "result": "CLEAN (5 files). All 6 repair commits have gpgsig=1 and both attribution lines. No .pyc; the worktree is clean."},
  {"name": "API (verify/api2.mjs rerun against 8214747 and against 13c5d8d)", "result": "Nothing removed or renamed, no signature changed. bmat.js gains SURF_STEP, stepSheen and stepTone; everything else new is an option. Every style variant matches WP-10; only the art pass's own defaults differ."},
  {"name": "Finding 1 proof (repair/fp.mjs)", "result": "48 of 48 WP-10 cases equal to the last float in every attribute and the index: vertebra, vertebralArch, ribCage tube/v1 including axis z, far and lung, ribArch, and every seat type's frame, pad and back."},
  {"name": "Finding 2 proof (verify/budget.mjs, repair/budget_kinds.mjs)", "result": "Every changed default is at or under WP-10's triangles and vertices at q 1 and 0.45. Lung cage 11,160 / 2,820 (WP-10: 18,780 / 4,848; verified: 27,900 / 9,668). Throne and seatN equal WP-10's. Table of 10 kinds in report.md."},
  {"name": "Finding 4 proof (repair/tools/lightstep2.py -> lightstep_after.out)", "result": "One stepSheen frame: 1.2 % mean, 0.00 % of lit pixels over 22 %. The step 0.05 -> 0: 1.1 %, 0.00 %. One stepTone frame: 1.2 %, 0.00 %. The old one-frame switch: 20.6 % mean and 42.3 % of pixels over 22 % (51.0 % on WP-10's hall)."},
  {"name": "Finding 8 proof (repair/fuzz.mjs)", "result": "101 of 101 odd cases finite with no throw; 59 of them failed before the fix."},
  {"name": "Performance (repair/perf2.txt, SwiftShader 1200x600, better of 2 runs)", "result": "hall_v1 235 ms, seats 164, mats 145, hall of the forms 644; the verified tree: 235, 165, 142, 646. Cheap level 203 on both. An interim trilinear fix cost 13-23 %, so it was replaced."},
  {"name": "Pictures (repair/sheets, repair/cmp), read", "result": "Before and after crops for every look finding: throne_floor_3way, hall_floor, mats_bone_sac, mats_sinew_sac, carapace, flasks, knuckles_arch, flesh_wall. Final sheets: bones, soft, glass, light, seats and hall at t 0.6 and 3.1, plus hall2, hall_v1, @cheap, @mono, machines, mats, forms1-4. The content gate holds on all of them."}
 ],
 "deviations": ("1. Finding 3: the fix differs from the verifier's suggestion. I tried the fractional level first; it removed the blotches but cost 13-23 % "
  "on SwiftShader, because each fetch reads two mip levels. The final fix reads one whole level per material, set from the material's base "
  "roughness. No level boundary crosses a surface, so there are no blotches, and the pixel's roughness still scales the reflection smoothly. "
  "The level is also one above the 32-pixel picture's blockiness, which removes the stair-stepped streaks.\n"
  "2. Finding 4: SURF_STEP is 0.05 a frame, not the suggested 0.2. A 0.2 step would change the hall by about 4-10 % a frame, close to the "
  "pulse rule's slope; 0.05 keeps a step at about 1.2 %. The watch list itself is in test_hollow_devices.py, outside this package's files. "
  "So the checks went into test_hollow_biomech and test_hollow_shaders, and the rule is written where the hub will read it: write uSheen and "
  "uTone only through stepSheen/stepTone.\n"
  "3. Some defaults of generators this package introduced changed, as the findings asked. knuckles is now seeded tubercles. flask has a "
  "ferrule and sleeve, and tubes defaults to 1 (was 2); o.drop still gives the old falling tubes. conduit has jitter 0.35 (0 is regular). "
  "ribBand rings are capped at 24. The new vertebra's articular processes appear only with o.artic, which spineColumn passes. None of these "
  "is used outside this package; their vertex counts are re-pinned in the suite. Return keys are unchanged.\n"
  "4. Bone gets half the grade and less greying (desaturation 0.42 -> 0.3), and SURF bone is now 0.02 / 0.72; the 14 kinds' bone surfaces "
  "change with it.\n"
  "5. bio_flesh is repainted as fibred bundles. Its mean brightness and relief still meet the suite's checks.\n"
  "6. The gallery hose wall (in my copy of the director's tool, never in the repo) was recomposed to show the uneven conduits, webbing and knots."),
 "blocked": "none",
 "notes": ("Finding by finding:\n"
  "F1 (bug, CONFIRMED): ribCage {style:'tube'} gave 6436 vertices against WP-10's 5526, and ribArch and the throne/seatN/trough had no option. "
  "FIXED in 5cdd520. ribCage tube/v1 now uses WP-10's vertebrae for its spine (o.vert passes options through). ribArch, seatGeo/seatRow and "
  "vertebralArch accept style 'v1'. Proved exact on 48 cases (repair/fp.mjs); the suite pins 15 fingerprints.\n"
  "F2 (bug, CONFIRMED): the lung cage was 27,900 / 9,668 triangles. FIXED in 5cdd520. The new vertebra is no heavier than v1 at any quality "
  "(rims near only, articular processes only for spineColumn, a lighter neural ring, a 4-sided body far). ribBand rings follow its shape "
  "(at most 24, packed toward the head near, radial 4 far). Every default is now <= WP-10's at both qualities; the suite checks 11 parts. "
  "report.md has the kinds' L0/L1 table. Beyond this package: at full quality most kinds' named parts were already over their L0 budget with "
  "WP-10's library (six thrones are 75k against the Lattice's 16k), so the kinds must build at a lower q.\n"
  "F3 (look, CONFIRMED): FIXED in de6bc51, then 0e1b6a8. The hall is read at one level per material, so there are no blotches and the "
  "SwiftShader cost is back to the verified tree's. Proof: repair/cmp/throne_floor_3way.png and hall_floor.png.\n"
  "F4 (minor, CONFIRMED): FIXED in de6bc51. uSheen scales its terms instead of gating them. stepSheen/stepTone are exported (0.05 a frame, "
  "fail-soft). Measured in lightstep_after.out; checked in both suites, and the browser check catches a mutation.\n"
  "F5 (look, CONFIRMED): FIXED in de6bc51. Bone is matte and porous, its reflection cut by stain and pits, polished only on worn ridges, "
  "with no glassy core on rough surfaces, less grey and half graded. Proof: throne_floor_3way, mats_bone_sac and "
  "final/hall_wp10_verified_repaired (WP-10 camouflage | verified chrome | repaired ivory).\n"
  "F6 (look, CONFIRMED): FIXED in de6bc51. The crisp core uses uncapped fwidth and fades with the pixel's footprint and with roughness. "
  "Curvature fades on fast-turning normals. The bump fades where texels are under 2 pixels: that, not the strands alone, caused the sinew "
  "crosshatch. Sinew strands fade to their mean. Proof: mats_bone_sac, mats_sinew_sac, hall_floor. The carapace's remaining banding is its "
  "overlapping plates and painted ribs, not aliasing.\n"
  "F7 (look, CONFIRMED): FIXED in 19a2f83 and 2535af4. Knuckles are tubercles that vary in size and spacing, lean and fuse. The flask has a "
  "ferrule, a scaled sleeve, no cross-bar and one feed tube down its side. Conduits are uneven, and the gallery's hose wall recomposed. "
  "Flesh is fibred bundles. spar, vessel, piston and bellowsGeo point to longBone, flask, spinePiston and ribBellows in code and doc_delta. "
  "Proof: flasks.png, knuckles_arch.png, flesh_wall.png and sheets/hall_t3_1.png. "
  "Honest read: clearly better (bone reads as bone, no camouflage, no sparkle, grown hoses and knuckles), but the demo scenes are still "
  "assemblies more than one organism; that density is for the kinds' compositions.\n"
  "F8 (minor, CONFIRMED): FIXED in c8d52b3. solidPath (finite points; a 1 mm stub when degenerate) and size/count clamps cover every new "
  "generator, and ribCage/seatGeo junk. Valid numbers are unchanged and WP-10's shapes still exact. fuzz 101/101; the suite has 77 cases; "
  "a mutation is caught.\n\n"
  "Files: " + R + "/report.md (repair section first), " + R + "/doc_delta.md, " + R + "/repair/ (notes.md, fp.mjs, fuzz.mjs, "
  "budget_kinds.mjs + .out, lightstep_after.out, perf.txt, perf2.txt, cmp/, sheets/, tools/). "
  "Pre-existing and not this package's: the v1 Hush Cradle's membrane pod is WP-18's residue.")
}
json.dump(out, open(R + "/repair_report.json", "w"), indent=1)
print("written", len(json.dumps(out)))
