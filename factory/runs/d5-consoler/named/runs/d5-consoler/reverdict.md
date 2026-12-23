# WP-D5.2 consoler: second verdict - FAIL

## 1. (boundary) The effigy's hand still goes through her when she pulls away, now into her chest, right arm and right shoulder. The first verdict's finding 7 asked for clearance in the transition too. The new clearance check misses it because it always lifts the hand in 'endure' before she turns.

Evidence: Transition: hold.m 'resist' while tile.st.hand goes 1 -> 0. This is what Consoler.tick does when turn > 0.4 (event 'lifted'). The pose swings her left arm from her thigh to her waist at once (hd < 0.5 and turn), and arm()/hers() keep the fingers tied to that moving forearm while s.h decays. runs/d5-consoler/verify/rv2/clear4.py is the package's own CLEAR script with the order [endure, hand 1] -> [resist, hand 0], four cycles: contact in 41 of 48 pull-aways, at every height and in both of its own builds. Depths: chest up to 7.2 cm (1.50 m classic, finger bone 18) and 5.7 cm (1.67 m classic); right arm up to 7.8 cm and right shoulder 4.5 cm (1.92 m slim). It lasts about 0.15 to 0.4 s after the change (clear3.py) and also happens at 60 frames a second and at sg 0.25 (clear2.py). With the package's own order [endure 1, endure 0, resist 0, calm 1, despair 1] the same script finds nothing.

Fix: Take the hand straight up and back toward the effigy before it may follow her arm: once st.hand is 0, freeze AX, NO and A at their last values and leave along that normal and away from her (toward x -0.6), or hold her pose's arm swing until the hand is clear (ease hd in the kind's hx from v.s.h instead of the raw st.hand). Never sweep across her front. Add to CLEAR: endure 1 -> resist 0, resist 1 -> resist 0 and struggle, sampled every frame for the first 2 s, repeated cycles, 5 heights; it must be red before the fix.

## 2. (bug) The comfort of her hours out of the world is still lost whenever she is let out or moved on out there, which is how an unwatched session normally ends. Only the woman still sitting there when the player returns gets it. The hush and the ward call are kept, so finding 1 is fixed for one path only.

Evidence: runs/d5-consoler/verify/rv2/a1.py: 95 of 100 clock seconds out of the world, cf due 1.71. Still seated on return: fear 0.89 -> 0.627, stress 0.793 -> 0.618. Released by record, bound, transfer, dark or freed: fear 0.89, stress 0.793 (unchanged), hush 0.0008 -> 0.0335. on_free pops proc.s together with s.cf, and nothing keeps it. A session is at most 2 game hours. The page says 'the comfort of those hours is hers when she is back ... exactly as if somebody had been watching'. LESSONS 95 asks for this credit. The own checks test only the seated path.

Fix: In on_free with n None and how != 'death', keep s.cf under her name in dev['proc'] (bounded, and validated by heal), and pay it through _soothe from work() as soon as she is active, wherever she is, less what time has undone. dev_galvanic.py on fp/d1-galvanic already does this (_owe / _due / _settle). Add checks for record, bound and transfer.

## 3. (minor) A broken sitting record does not heal: heal() checks which keys are there, not what they hold, so the procedure raises on every beat.

Evidence: a1.py: proc.s with all the keys but 'song': 'q' -> TypeError '>' not supported between float and str in Consoler.tick (dev_consoler.py line 362), once a second ('if this happens again it is counted'); every further line of that tick (log, tile) is skipped. s.cf = 1e9 is paid in full: fear to 0.2 and stress to 0 at once. The page and repair report say a broken record heals; LESSONS 74 asks for it.

Fix: In heal(): coerce the sitting's numbers with f_ (lean, turn, song, cf), clamp cf to 0..CAP_H and the flags to bool, or drop the sitting when a type is wrong. Add these two cases to the 'a broken save heals' check.

## 4. (minor) The owner's demand of today (from_coordinator.md 11:45, points 2 and 3; LESSONS 137, 138) is neither met nor mentioned: nothing in the machine shows where its calm goes or its kept voice comes from.

Evidence: kind_consoler.js has no line, main or cable that carries anything into the wall, floor or deck; the spine's root is static bone, and what moves is the resin's breath, the reeds, the head and the arm. The panel's flow ('Echo Cistern -> Kept reed -> Throat -> Her -> The deck, calmer') has no counterpart in the model. Neither report.md, repair_report.json nor doc_delta.md mentions LESSONS 137 or 138, or says why KIND.out / in would not apply although the tray holds a solid voice-reed. The note was addressed to this repair round and tells the verifier to judge by it.

Fix: Grow one nerve trunk from the effigy's back along the long spine into the floor root, with a pulse whose phase is summed up from the true rate (0 when nobody sits, eased, jammed or dark; see LESSONS 139), and show the kept reed's difference in the throat (st.vc). Give KIND.out / in for the reed or say in doc_delta.md why not. Only about 540 triangles are left of the class's 14,000: save some in the ribs.

## Checked and fine
* All 11 repair commits signed, attribution right; owncheck CLEAN, 7 files; the builder's worktree clean
* Finding 1, still seated: comfort credited once, the same in 1, 7 or 200 steps and after a JSON round trip; mutation red
* Findings 2 and 13: eased or over: hand back, hum 0, rates and exposure 0, the panel says so (numbers and picture)
* Finding 3: found level 0.0, no alarm, wrong tries leave nothing; mutation red
* Finding 4: four women in turn, each her own reed, bank + tray constant; an empty bank or an old save's reed stays mute
* Finding 5: timed lane, median CPU ms: held 0.134, machine 0.128, hive 0.082, tamper 0.165, looks 0.066 (limit 0.3); declining a code change was right
* Finding 6: four phrases, five draws and the lean as they are
* Finding 7 at rest and in the package's own order: clear at 1.50, 1.67 and 1.92 m (at 1.98 m a knuckle grazes her forearm by 1 mm)
* Findings 8-12: check_fit.py 0 failures with its default modes and with 8 modes at 1.50/1.58/1.75/1.92 m; hood clear of tall heads, soles on the step, skirts clear, no stool block in the empty sheet
* Findings 14, 15: one grown body with a spine as its hood; reeds violet in the close cell
* Finding 16: st.jam; stopped and jammed pictures differ (the repairer's states.png read)
* Finding 17: check_fit and check_pose in the report and reproduced
* 60 random runs of player verbs: no end later; 17.9-year-old refused in and out of the world; nine ways out leave the device clean
* Text read in full: nothing sexual, reproductive or wet; no player verb starts or raises harm
* With today's factory-next (ecde7dd3) merged in a scratch tree: no conflict; registry, panel_kind and the per-kind runner green

## Tests
* **test_hollow_kind --kind consoler (3 seeds; once more merged with factory-next)**: ok, 3 skipped
* **own clearance probes clear.py to clear4.py**: FAIL: the arm inside her while she pulls away
* **own probe a1.py**: FAIL: comfort lost on 5 of 6 ways; a junk sitting raises
* **first verdict's probes 1-4 on the head**: their findings no longer reproduce
* **device kit check_fit, check_pose, client/run.py**: 0 failures; 5 draws, 13,460 triangles, 0 bytes a frame, light step 0.200
* **test_hollow_registry**: 1 failed on the branch (kindspec import); ok merged with factory-next
* **test_hollow_panel_kind --kind consoler**: 1 failed on the branch (reed never offered); ok merged with factory-next
* **test_hollow_factory_client --kind consoler (merged only)**: 1 failed, 4 of 4 runs: the renderer's own bytes over 2 devices; factory-next fails the same line for tally and loom
* **test_hollow_controls_fuzz --kinds consoler (merged only)**: 3 failed: S4 dies on economy._fail, so no care twin was judged
* **test_hollow_cantor2 (timed)**: 4 failed: the kindspec import and three time limits (5.4 and 5.0 ms against 3; 4.77 s against 3); not run on factory-next by me
* **test_hollow_economy (timed)**: 1 failed: its own time limit (4.21 s against 3); not run on factory-next by me
* **lines, words, devices, standins --kind, minds2 --no-world, saves, shaders, people --no-browser, captive_mind --no-world, creative**: ok
* **devices gallery (device, row, panel)**: rendered; consoler, row, and the failing, empty and lock panels read
* **people gallery, castes2, floor2, suites with the world**: NOT RUN

## Notes
Of the first verdict's 18 findings 15 are fixed, two are fixed only in part (1, comfort out of the world; 7, the hand through her) and one (5) was rightly declined. Nits: pose_consoler.js line 4 still gives the seat as 0.64; kind_consoler.js build() still speaks of 'the seam of light under the bench'. Not this package's: needs.md E (economy._fail) and G (consoler:4's mirrored alcove; not re-measured). needs.md A2 and A3 are gone with today's factory-next, so merge it. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-consoler/verify/rv2/ (they point at my removed worktree: set E to a new one). Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d5-consoler/rv2/.
