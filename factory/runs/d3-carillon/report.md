# WP-D3.4 carillon: report after repair 2

All five findings of the second verdict were real and are fixed on fp/d3-carillon. The panel, the peal and the hand-over to the Keepers now share one rule for why a call brings nobody, and one for what keeps a woman, so the panel promises only whom a peal would bring. The mound is dull by day and hides its block from afar. The safety, controls-fuzz and words suites are red, for reasons outside this package's files.

## Commits of repair 2

* c9f2e8d28f5da6ed0091bccb2ed08229b2341c85
* 9cd1e7cc63009f97ceddc1a530bf9419948881ca
* 20b026e64361b514fa3f85ec197e22ad1c83e3d6
* c7f42509e1e84e04481daed4d0569fc24ee5a2b0
* fe46b6db039bf7467da5e4e40fbee3af93e09bec

## Acceptance

* **test_hollow_kind --kind carillon, seeds 1 11 4242 990017 31337**: PASS on the final commit: 0 failed on each (with the new checks for low sap, reach, the block, the signs and the clue)
* **mutations of the guards**: 18 server mutations and 13 browser mutations red; also red: the far hull put back, a two-mark sign allowed, the clue not cut. The lamp mutation was green at first; a check was added. They ran before the merge with factory-next
* **real session (verify/wrun.py; the kind runner has no --world)**: PASS on the final commit. It was red once in this round, through my own change (see notes), and is repaired
* **panel_kind, panel, registry, lines, words, devices, captive_mind and minds2 --no-world, factory_client (timed), devkit mind and client gates**: PASS on the final commit, except words
* **test_hollow_words**: 1 RED, the same on clean factory-next ecde7dd: four words in devices.py and kindspec.py, none in this package. PASS before that merge
* **shaders, people, biomech**: PASS on the final commit
* **test_hollow_castes2 --kind carillon --unit, merged with fp/wp23 in a scratch copy**: PASS on the final commit. There may_call and this kind's rule picked the same women in a case of eight
* **test_hollow_safety**: 4 RED. Three are red on clean factory-next too. The fourth is only here: traced to st.clue alone, no act reached the kind; the suite compares st with the clue in it (needs.md)
* **test_hollow_controls_fuzz --kinds carillon**: 3 RED, the same three on factory-next with --kinds tally: a fixture has no care verb to judge (two lines), and S4 calls economy._fail, which does not exist
* **devices gallery (device, panel, fx) and own pictures of the mound**: device and panel sheets rendered on the final commit, rc 0; read: device sheet, machine and tamper panels. The fx sheet and my own cells are from the same model before the merge; of the last own cells I read two enlarged, after reading all of them one small shading change earlier. Not read: lock and empty panel pictures
* **floor2**: NOT RUN: not in factory-next
* **owncheck, signatures, worktree**: CLEAN (6 files); 5 signed commits, the last a merge of factory-next ecde7dd; nothing uncommitted, nothing pushed

## Findings

* 1 low sap: CONFIRMED (p1.py), fixed. bar() is read by play, vals and work: under 0.25 the panel says 'none: no sap', the lamp 'Calls nobody: low sap', nobody is listed as walking, and waiting orders go to Keepers at once. Rounds still ring and teach.
* 2 women who cannot come: CONFIRMED, fixed. kept() is read by the peal, the list and the counts. The list now says out cold, too far, not here, loose, carried, led or on her way; the count is called 'Would get up for it now'.
* 3 far block corner: CONFIRMED, fixed with a wider far hull; a check measures that the block lies inside the mound, near (2 cm at the closest) and far (8 cm).
* 4 white patches: CONFIRMED, fixed; the chore cell was looked at again and is dark. Small glints remain on the root tips.
* 5 the helper's name: CONFIRMED, now `condyle`.
* Found by me: a sign on the spine looked like a face with two eyes (faces are ruled out); the stroke pair that made it is no longer used, with a check. The catch-all service row was the one LESSONS 104 warns of; it is `tend` now.
* My own slip: I took out the clue call in work() because LESSONS 106 says it is no longer needed. For this row it is: devices.state cuts a clue only where the record has None, and the row starts it at 0. The real session showed bare pins; the call is back, with a check. Other kinds whose row starts clue at 0 may have the same gap (needs.md).
* Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/r2/ (shots/rv2.png, gal/).

## Deviations

New in this round, beyond the findings: (1) amb.sight is now True with five sight lines, as LESSONS 131 asks for a machine without places (the row had False). (2) No in/out on the client KIND (LESSONS 138): nothing it takes or makes can be carried; the page says so. (3) The drum's barrel keeps a polished highlight; the mound, roots, spine foot and trough were dulled. Those of repair 1 stand.

## Waiting on

Nothing in this package. Waiting on others: the safety suite's comparison without st.clue, fx.js stopping queued strokes at a wedge, hush fading after release, the walk of a called woman (WP-23).

---

The report of repair 1, superseded where it differs:

## WP-D3.4 carillon: report after repair

All 19 findings were confirmed; 18 are repaired on fp/d3-carillon, and S5 is a fault of the safety suite, handed on in needs.md. The model is rebuilt within its budget and draws every state a hand or the hive brings about; the server counts and promises only women who can come. The kind's own runner, the client gate and a real session pass. The safety and controls-fuzz suites are still red, for reasons outside this package's files.

## Commits of the repair

* c612599b2b53862bcb85c5718bb687ff1e7913bf
* c73caa54c4aaaa546596e5b4fd47acd90aac687c
* 33bc531b82f91e1b046694238a6ce3e0f5811751
* 4618e77eb6e5b6a72e9e61e52dcf65dbf146dfed
* 2fd6d0f308bd090ea9e033e1be0dd629e126ae4f
* 9623f0db22000eb16b1c128d36fb356168deb36c
* 3bbad8ed2f9fbd7431b36da4b32b80d21041cece

## Acceptance

* **test_hollow_kind --kind carillon, seeds 1 2 3 990017 4242**: PASS: 0 failed on each (includes the kind's own checks, server and browser half)
* **mutations of the guards**: all red: 12 of the server (SP/mut.py), 13 of the browser's file (two needed a sharper check first; the check was sharpened)
* **test_hollow_kind --world**: NOT RUN: the runner has no such option (rc 2). In its place verify/wrun.py, a real session: PASS, 6 of 6
* **client gate (devkit)**: PASS: 0 failed; 0 bytes a frame, light step 0.20
* **panel gate, mind gate (devkit)**: PASS
* **test_hollow_registry, panel --kind carillon, lines, words, shaders, biomech, people, factory_client**: PASS. All but registry and panel ran one commit before the last (which changes one line of the browser file's dimming); so did captive_mind, minds2, controls_fuzz and safety
* **test_hollow_devices**: PASS, 3 runs. It was red once (signs dimming 0.264 a frame as power fails); my fault, fixed in the last commit
* **test_hollow_captive_mind, minds2 (--no-world)**: PASS
* **test_hollow_castes2 --kind carillon --unit, merged with fp/wp23 in a scratch copy**: PASS
* **test_hollow_controls_fuzz --kinds carillon**: 3 RED, not repaired: two lines find no care verb to judge (a fixture has none), S4 calls economy._fail, which does not exist. Judged from the lines; no fixture run on factory-next for comparison
* **test_hollow_safety**: 4 RED. Three are red on clean factory-next too. One is only here: opening the panel writes st.clue and the suite compares st before and after (needs.md)
* **devices gallery (device, panel, fx)**: rendered at 9623f0db, one commit before the last; automatic gates PASS (12,714 triangles, 9 draws, far 3,226, 3 beacons); pictures read, review.md ticked only where I could judge
* **owncheck, signatures, worktree**: CLEAN (6 files), all commits signed, nothing uncommitted, nothing pushed

## Findings

* S1 one muffled chime: CONFIRMED, fixed; any stroke on a bound tube makes the pattern noise. While proving it on the new factory-next, chimes 13-16 were refused (a pick offers 12): the verb takes a number now.
* S2 calls never fade after release: CONFIRMED for the learned calls, fixed (0.35 a day from release). The fading of hush itself is not this kind's record: needs.md.
* S3 'Would answer' untrue: CONFIRMED, fixed for rounds, noise and a silent drum.
* S4 play() counts women who cannot get up: CONFIRMED, fixed (held here, awake, unclaimed).
* S5 safety suite red unreported: CONFIRMED as the suite's fault; reported, not fixed here.
* S6 vals too slow: CONFIRMED, fixed; the hive is asked once a second.
* C1 pull light: CONFIRMED, fixed; one bead per second stroke, at the collar as the hammer falls, never restarted while lit.
* C2 triangles: CONFIRMED, fixed; at most 13,986 with all bound and all rows pinned.
* C3 wedge: CONFIRMED, fixed; it stands at the drum, shuts the arm and ends a running peal. The sound of strokes fx.js already queued goes on (needs.md).
* C4 caught spindle and stillness: CONFIRMED, fixed with st.still.
* C5 mound, C6 loose parts, C7 tubes and striker: CONFIRMED, remodelled. The judgement of looks is mine, from pictures.
* C8 far version: CONFIRMED, fixed; drum, hangers and arm are there.
* C9 scrambled drum: CONFIRMED, fixed; pins askew and in the trough, the hand's rows on the drum (st.scr carries them).
* C10 night: CONFIRMED, improved; resting signs dim, struck tube lit up its shaft, 3 beacons at 70 m. At 30 and 70 m it is still a dark shape with small lights.
* C11 panel readings: CONFIRMED, fixed (chime numbers, order of strokes, 'Ready', no false needle).
* C12 peal volume: CONFIRMED; fx.js on factory-next reads it now, so the label is 'Peal volume' and true. The unused node is gone.
* C13 working-state cell: CONFIRMED, fixed; drum, arm and bound tubes in view, no `on` in demo.st. The wedge is mostly hidden in that cell, but plain from the stand.

## Deviations

(1) No pose_carillon.js: a fixture has no pose. (2) The ring is an oval of 1.64 x 1.25 m (the galleries' rails). (3) A stroke every 0.45 s, as fx.js sounds it; the pull's light runs for every second stroke only, to keep the light rule. (4) st.scr is now 1 plus twice the 18 places of the three rows; st.still is new. (5) The wedge goes in at the drum, not under the hammer, so that a player can see it. (6) Learned calls fade 0.35 a day after release (the table says 0.15 a day and gone in about 3 days, which do not agree).

## Waiting on

Nothing in this package. Waiting on others: the safety suite's comparison without st.clue, fx.js stopping queued strokes at a wedge, hush fading after release, the walk of a called woman (WP-23).

Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/gal3/ (gallery) and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/rep/ (states, night, far, place).

---

The builder's report before the repair, superseded where it differs:

## WP-D3.4 carillon: report

The Calling Carillon is built and live on fp/d3-carillon: model, panel, procedure, words, own checks and page, in 10 signed commits with a clean worktree. In a real session a hive builds it, it rings when asked and the peal reaches the browser. Not every gate is green: one line of the kind runner and several shared suites are red, each traced to the suite or matched on clean factory-next except two fuzz lines that need care verbs, which this fixture has none of. Hushed women do not yet walk to its call by themselves: that half is WP-23's.

## Commits

* a08c0483dac1e414217a237fb6f3fa86d412c64c
* 378eb5741e703e9abce7370e50b9fee4313e27b7
* 5f6297373fe86a7bf2668ac0b1127042d8ecd33c
* 9a8219cd6f23922dd9efc7f1b377c3d47f3f16b8
* f71617ffd6cb8e89a9261d73254ed5881ab599e3
* 611c43a1c42f1987572a507c925288c34e381bf8
* 2ce21877ab0ca598b871c1ed796177abb24b0d4c
* b28351eb9157ad916ce8e9032bafedacbb2327f9
* b088a14eb02a33b0e607df50c6c5889f4f19d9d8
* 593e81e27615476ff5c1c8537131a4df3901858d

## Acceptance

* **test_hollow_registry**: PASS on the final code (it failed after the merge with factory-next 66dabc8: missing from_spec and four verbs in the row; both fixed)
* **test_hollow_kind --kind carillon (runner of fp/wp31r d01ac2e, in a scratch copy)**: 1 RED: 78 ok, 1 failed, 12 skipped. U6: the runner answers a pins lock with its original rows, which the lock refuses by its rules; the kind's own check solves it. Reported in needs.md
* **test_hollow_kind --world**: NOT RUN: the option does not exist yet (rc 2). In its place my own real-session script: a v2 hive founded, Carillon present, 600 ticks, it rings when the hive asks, the peal reaches the browser, no error reported: PASS, run just before the last small edit (own service override removed)
* **test_hollow_floor2, panel --world**: NOT RUN: floor2 is not in factory-next; panel --world was not run
* **test_hollow_castes2 --kind carillon --unit (with fp/wp23 a2c2763, scratch copy)**: PASS: 40 checks, 0 failed
* **panel --kind carillon, lines, words, devices, minds2 --no-world; panel gate**: PASS on the final code (the panel suite finished in 1 s, so its --kind may cover little; the panel gate is the real check)
* **captive_mind --no-world, factory_client**: PASS at b088a14 (before the last edit to dev_carillon.py). factory_client's frame-time line for other kinds went red in some loaded runs, a timed one included, and passed in the last two
* **client gate, devices gallery (device, panel, fx), shaders**: PASS: client gate and gallery on the final model, all of the Carillon's automatic gates and no browser error; shaders ran before the comb's beam was reshaped
* **biomech, body_devices**: PASS, run before the merge and not repeated
* **test_hollow_controls_fuzz --kinds carillon**: 5 RED: F-8, I-PREFIX and S4 (economy._fail missing) are known suite faults (LESSONS 43) and fail for another kind too; two lines find 0 care verbs to judge, as a fixture has none
* **cantor2 --pure, growth --unit, economy, framework2**: RED, the same failures as clean factory-next 66dabc8 (cantor2 and economy only on timing)
* **people --no-browser**: RED, the same as clean 66dabc8 (its harness lacks pose_carousel.js). factory-next d6a9bea, not merged here, changes that suite; not rerun
* **owncheck, signatures, worktree**: CLEAN (6 files); 10 signed commits; nothing uncommitted; nothing pushed

## Deviations

(1) No pose_carillon.js, although allow.txt lists it: a fixture has no pose and nothing imports one. (2) The ring is an oval of 1.64 x 1.25 m, not a circle of 1.7 m: the galleries' rails stand in the way. (3) Tubes 1.35-3.9 m; a stroke every 0.45 s to match fx.js, not 0.6 s. (4) Near model 13,956 triangles; muffled chimes add instances on top, which goes over the 14,000 budget. (5) The 'In hearing' list is on the hive tab, as the engine has no hearing tab. (6) The peal volume setting changes only the tubes' ring-on until fx.js reads it.

## Waiting on

Nothing blocks the merge of this package. Waiting on others: the walk of a called woman (AA.call_answer / HollowCalled, WP-23); the pins answer and --world in the kind runner (WP-31); floor2.

## Notes

Importing any dev_* module that takes dev_basic first, before devices, keeps 44 other kinds from loading; clean factory-next has this too. The game's own import order is safe and mine is fixed, but the other kinds' modules are not (needs.md). factory-next moved to d6a9bea (people suite) after my merge of 66dabc8; I did not merge it. At 09:47-09:52 UTC I extracted into a shared scratch tree that the d5-ignition builder also uses; I removed my files, but may have overwritten older copies of theirs, so that builder should lay its draft again if a file looks old. In review.md the light-rule and power-failing boxes are left unticked: I judged stills, not consecutive frames. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carillon/final/. Open requests: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/needs.md.
