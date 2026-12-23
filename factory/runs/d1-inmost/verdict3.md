# Verdict 3: d1-inmost at f1fe9909 - FAIL

## minor
Repair 2 (6ce03ba0) drew the conduit's light cell in a socket on the console and the page says it 'is lifted off when it is taken', but the player's 'Tap the conduit' never takes that cell. It is paid from the hive's battery, so the cell stays in its socket after a successful tap. When the battery is at its care reserve the panel says 'No cell to spare in the conduit.' while a lit cell stands in the socket. Before the repair nothing was drawn, so the contradiction is new. The repairer named half of it as a weak point ('can stay after a tap'); in fact it always stays, and the refusal beside a visible cell was not reported.

Evidence: runs/d1-inmost/verify3/p6.py: tray {'lumen': 1.0}, battery 35, st.cell 1; tap -> 'A green cell drops out of the conduit into your hand, warm.'; after: tray still 1.0, battery 34, st.cell 1. With the battery at 0: st.cell 1, vals cell False, tap refused. Cause: economy.LOOT['lumen_cell'] = ('cells', 'lumen', 1.0); take_loot looks at the tray only for sources that contain 'tray'. Only a Drone's collect empties this tray. The kind's new check empties the tray by hand and never taps. The design's tray column reads 'lumen cell 1 (the tap)' (economy_minds.md:857).

Fix: In the kind's own files: make a successful tap remove the cell in the socket. For example do_tap moves one whole cell from the tray to the battery, so that the net loss is the drawn cell and the care reserve still guards the act (check whether do_tap runs before or after the effect and what happens if the act fails). Word the refusal for what is seen, e.g. 'The hive's care runs on its last cells: this one is not to spare.' Correct the page if the behaviour differs. Add a check: tray 1, battery over the reserve, tap -> st.cell 0, tray 0, battery unchanged; battery at the reserve -> refused with words that are true beside a visible cell.

## Checked, right
- Finding 1, floor taken for a handover: fixed at the root. pf2.py gives ['stop'], a stumble and flow target 0.1 at blood loss 0.40, 0.42 and 0.44, with and without the order; the same at 20x. A stamp 1.5 s old, another kind's stamp and five junk stamps still leave a real handover a handover. With the guard removed the new check fails (['handover'], 0.25).
- Finding 1, out of the world: by reading, background.py has no hard-mark let-out of its own there; a failing woman moves only by the Cantor's order, which is an arranged departure
- Finding 2, production rule: 0.125 x flow in work(), eco_units(), page and check, as integration.md:745 and economy_minds.md:213 and 857 say. Putting the 0.8 knee back is caught in 8 checks. runner_rate.patch turns the runner green for inmost; frame and loom pass U-E with it
- Finding 3, picture gate: the missing pictures now exist and every box is answered in words, which 06_look.md line 434 accepts. I rendered the standard sheet and a sheet with the console again and read them, and read the repairer's hall and tab pictures: I agree with his answers. The boxes themselves are still unticked
- Content in the sheets and panel tabs I read: clothed adult, neutral seat, whole body in front of the wall, leaves folded back, wrist cuffs only, dry clothes, no gore; units work at the console, away from her
- Froth at the console's cock and the cell in its socket are drawn; froth thins at bleed 2; the cell goes when st.cell goes to 0
- st.bpm 0 while stopped is safe for its readers: kind_inmost.js falls back to 40 and the shared beat in fx.js is silent on stop
- Palm rests: check_fit 0 failures in 5 runs (3 default, 1.50-1.60 m struggling, 1.75-1.92 m)
- factory-next moved to ecde7dd3 during this check and hides the anchor block under a model: drawn without the block the console is a closed dark ribbed trunk, and the red faces are gone
- All commits over factory-next signed, attribution lines right; owncheck CLEAN, 7 files; the three repair commits weaken no test

## Tests
- test_hollow_kind --kind inmost, seeds 11, 90210, 777: FAIL 1 of 158 each: U-E lumen 0.099 against 0.125, the runner's expectation (needs.md 1); PASS with runner_rate.patch (seed 11)
- test_hollow_registry, test_hollow_cantor2 (--kind inmost): FAIL on the branch (purity, kindspec imports life.mind); PASS with the branch merged into factory-next ecde7dd3 in scratch
- test_hollow_controls_fuzz --kind inmost: FAIL 1: S4 calls ECO._fail; the same on factory-next ecde7dd3, so S4 did not run
- test_hollow_safety: FAIL 3, the same 3 on factory-next
- test_hollow_panel, panel_kind (--kind inmost); minds2 and captive_mind --no-world; lines, words, chores, economy, saves, creative (one run): PASS
- test_hollow_factory_client, people, devices, standins, shaders --kinds inmost: PASS on the branch
- test_hollow_factory_client in the scratch merge with ecde7dd3: PASS as a whole; with --kind inmost FAIL 1 in 3 of 3 runs (the renderer's own bytes counted over one device). --kind echo and --kind frame fail the same way on factory-next alone: the suite's
- test_hollow_castes2 --kind inmost --unit (scratch merge with fp/wp23), seeds 5 and 1234: PASS
- devkit run.py, check_mind.py, check_pose.py: PASS; 0 bytes a frame (check_pose was run in the scratch merge)
- devkit check_fit.py, 5 runs: PASS
- device gallery, all sheets; patched gallery with console, 3 renders: ran clean; the inmost sheets and two panel pictures read
- test_hollow_kind --world, test_hollow_floor2: NOT RUN

## Notes
All three findings of the newest verdict are repaired; the one finding is new, small and in the package's own files. For the coordinator: (1) apply runner_rate.patch or decide the rate, or the live-kind runner is red after the merge. (2) Merge factory-next ecde7dd3 into the branch: registry and cantor2 turn green. (3) review.md needs your tick if words are not enough; I did not tick it. (4) test_hollow_factory_client --kind <any> is red on ecde7dd3 (renderer bytes a device). Nits, no finding: at restart the Wright leans in between the console's horns with its hands near the wheel, while the page says 'braced against' the horns; the arteries still kink at their joints seen close. Limits: the order flag was set by hand in the probes, the beat was not heard, and the hall sheet, the chore pictures and the live tabs were read from the repairer's renders. Probes: runs/d1-inmost/verify3/; pictures: out/d1-inmost-rv3/. Nothing committed; both scratch worktrees removed.
