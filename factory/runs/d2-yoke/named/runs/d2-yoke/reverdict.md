# WP-D2.1 Twin Yoke: second verification (ffb0c291)

**FAIL**

## Findings
- **minor**: Her knees still come through the front of a long skirt when she carries for both or hangs on the bar: a thin strip of skin in the cloth, at all three heights. The repair set the limit LOW to prevent exactly this and says so in the code, but set it slightly too deep. It is far better than before the repair, when both bare knees showed.
  - Evidence: out/d2-yoke-rv2/c8_tree/yoke.png against c8_pre/yoke.png: long skirt, broad build, beam end down, at 1.92, 1.67 and 1.50 m. Skin pixels in the skirt, carrying / hanging: 50/47, 15/17, 1/1 now; 5114/156, 4207/88, 3392/79 before the repair. In ordinary work: 0. With LOW at 0.107 in a scratch copy: 0 in every cell. web/js/hollow/pose_yoke.js: LOW = 0.119, DROP.carry = 0.119. check_fit does not see it: it measures the machine against the cloth, not her legs.
  - Fix: web/js/hollow/pose_yoke.js: LOW = 0.107 and DROP.carry = 0.107. Take DROP.own down (about 0.095) so that the carrier still bends visibly deeper, as the page says, and scale THETA in kind_yoke.js with it so the cords keep their length. Rerun check_pose and check_fit, and render v/c8.json again.
- **minor**: The repaired bias in the wear time has no check that would catch its loss. The new check runs the eased dial out of the world only in 10 s steps, where a wrong wear time corrects itself. The fault it guards against appears in one long step.
  - Evidence: Mutation: `ENERGY_H * self._bias(dev) * e` back to `ENERGY_H * e` in _wear_t. test_hollow_kind --kind yoke gives the same result as unmutated (142 ok, only the two known U-E reds). Yet out of the world, bias 0.4, energy 0.72, 7.5 game hours: the mutant gives strain +0.1065 in 1 step and +0.1350 in 400; the real code gives +0.1350 in both (v/q4.py). The code itself is right.
  - Fix: tests/kinds/yoke.py, _edges, 'the dial eased': also run bed.far(7.5 * GH, steps=1) against steps=400 with the bias at 0.4 and energy 0.72, and compare strain and water within 1 %.

## Checked and right
- Server findings of the first verdict, each re-run with its probe on ffb0c291: a fainted woman stops the beam (no strain; the panel says 'out cold' and 'one of them has fainted') and it resumes when she wakes; the drink is not offered to an unconscious woman and is refused again in do_drink; sessions ending apart give +0.0900 to both in 1, 4 and 400 steps; the far energy reads 30 % against a true 0.302; 'eased' has its own words; a broken forearm reads broken; every junk proc or st gives 0 errors.
- The water curve against the truth: with 0, 20 and 60 captives it forecast 1.00, 0.94 and 0.82 six hours on; the store then stood at 1.000, 0.940 and 0.820.
- Attacks of my own: bias turned down half way out of the world in 1, 7 and 300 steps (identical, panel energy equals the real one); unequal energies; one woman in the world and the far one ending first; a save and reload while one is out cold; junk in the index mirror's taken and end_t. No fault.
- Mutations caught by the kind's own checks: the unconscious guard, the guard in do_drink, the far session end, the frozen far energy.
- Boundary lines: the child thought is gone from yoke.joined and no other line, thought or text puts a child under the bar; the kin line fits anybody. All words, the row and the page read: nothing sexual or reproductive, nobody undressed or wet, no lasting harm.
- Client findings, seen in new pictures: cords come out of a knot on the claw and keep their length (taut up, a slight bow down); all the water takes the chosen colour and 'Deep' is plainly another blue; four strands run from the teeth into the trough and none is left hanging in a broken machine; the footplate no longer enters her shins (check_fit 0 failures).
- The floor spine has overlapping scutes, tendons and ribs; the cisterns are ribs and staves with sunk lids and visible depth; the trough is a true half pipe. The black horn still throws hard white highlights by day; that is the shared material.
- The player's acts show: the left socket goes dark (thin crescent, but a clear difference), salt lies on the lip, the latch shows its sign, the counter wheel is there. Refusing, working and hanging on the bar are three different bodies.
- Night: the seams of light read along the whole beam at 20 and 30 m, so the first verdict's complaint is met inside the well hall (about 21 m wide).
- Nothing is allocated in a frame (0.0 bytes); 14 of 14 draws, 29,998 of 30,000 triangles, far 4 draws, largest light step 0.200.
- A woman alone at the east end wears the east bar; the west bar hangs empty.
- Repair commits 83135272, d5c0cfb8, 4f0d69ed and ffb0c291: read (the merge only by its signature), all carry a gpgsig header and the attribution lines; cryptographic validity not checked. owncheck CLEAN, exactly the seven files.

## Tests
- **test_hollow_kind --kind yoke**: RED: 142 ok, 2 failed (U-E water and heat), 2 skipped. The runner's 38 h mean includes the time a worn woman waits for her relief; one steady hour at full bond measured by me gives exactly 8.0000 water.
- **test_hollow_panel_kind, panel, lines, words, devices, shaders, economy, standins, minds2 --kind yoke, captive_mind --no-world, factory_client --kind yoke**: PASS
- **test_hollow_people --kind yoke**: PASS, with and without the browser
- **test_hollow_registry**: RED: 1 (clean interpreter loads life.mind, through kindspec._event). Green on factory-next, where no row of this sort is live. Shared code.
- **test_hollow_chores**: RED: 1 (hub's fallback). Green on factory-next. I did not re-prove the cause given in needs.md 11.
- **test_hollow_ground**: RED: 2, the same two failures and numbers on factory-next edca05be
- **test_hollow_safety**: RED: 5. Three are the same on factory-next. 'Nothing undeclared reaches it' turns green when st.clue, which panel.py itself writes, is left out of the comparison (tried in a scratch copy). 'Each refusal is counted' (needs.md 24) I did not re-prove.
- **test_hollow_cantor2 --kind yoke**: RED: 2: defy_with (wave order, proved by the first verifier) and the same clean-interpreter check as registry
- **test_hollow_controls_fuzz --kind yoke**: Every run RED on S4 (economy._fail does not exist). The walks: green in the default run and with FUZZ_SEED 1, 2, 3, 4, 5, 6 and 1554; RED with FUZZ_SEED 777 every time, and also on 83135272, before the repair. See the notes: an artefact of the suite.
- **Client check (devkit run.py)**: RED: 1, the beam moves without hive power; by the row's design
- **check_pose, check_fit, check_mind**: PASS: 0 failures each (check_mind 2 notes)
- **Pictures**: Read: the device sheet, my sheets c1, c2, c3, c5, c6, c7, c8, and two panel sheets (held, lock). c4 rendered but not read; the people sheets (holds, standins) rendered without error but not read; the other panel sheets, 'together' and 'fx' not read.
- **Probes p1, p2, p4, p5, p7-p11 and my q1-q4**: see checked_ok and findings
- **test_hollow_floor2, test_hollow_castes2, background, hive_gen, --world, balance**: NOT RUN by me

## Notes
FAIL on two minor points, both small. No finding of the first verdict is left open except as said here; both boundary faults are cured at the root. (1) Night at 45-60 m: the far model has no seams of light, as the repairer admits, so the beam is dim there and shows points again at 70 m. I do not count it, because no line inside the well hall is that long; if the draws allow, the seams could go into the far water's mesh. (2) For the suite's owner: FUZZ_SEED=777 reports that a refused 'both' raised strain. What rose is the forecast, not her strain: the beam's lock had 0.8 s left, the test advances the clock 3 s for the hold, and the lock ran out. The act was refused and changed nothing. test_hollow_controls_fuzz.py should compare readings taken at the same clock time around a held act. (3) The coordinator still has to confirm two choices: the beam moves in a dark hall, and the stroke is small (0.0085 rad, about 10 cm at each end), chosen so that her knees stay inside a long skirt. (4) The counter wheel does not turn and the salt crust does not shrink when chipped; the page claims neither, but a comment in kind_yoke.js says 'one tooth a stroke'. (5) If `offer` alone lost its unconscious test, no check would notice, because do_drink still refuses; harmless. My worktree is removed, nothing was committed, fp/d2-yoke stands at ffb0c291. Pictures and scripts: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-yoke-rv2/.
