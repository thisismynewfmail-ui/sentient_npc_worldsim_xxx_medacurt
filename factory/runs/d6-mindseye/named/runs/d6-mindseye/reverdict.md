# WP-D6.4 mindseye: re-verification, round 2

Verdict: **FAIL** (branch head 14cb1b2a, base factory-next edca05be)

## Findings

1. **bug**: New in the repair: when the plan is whole and the tray is full, `smear` or `slate` is sometimes undone and refused with 'Nothing happens.', and panel.MONOTONE counts a breach (the framework: any count is a kind's bug). free_t is rounded to the nearest millisecond, so about half the time it lies up to 0.5 ms after the clock; _spare copies it to till, spent() is still false, and _works turns True inside the act.
   - Evidence: runs/d6-mindseye/verify2/q3.py: act on the same clock value as the last work(), 40 fractional times: smear refused 19 of 40, slate 19 of 40; 0 of 40 with free_t held to now. It also arose unprompted in 3 of 60 random walks (q1.py, q2.py: free_t 5025.701 at clock 5025.70). An act a moment after the last work() passes, so in play it is intermittent. The monitor undoes the act, so she is not harmed. The package's checks use whole seconds and cannot see it.
   - Fix: sentient/hollow/dev_mindseye.py work(): do not round free_t upward (keep it unrounded, or floor it). Unrounded in scratch: 0 of 40 refused and the kind's own checks stay green. Add a check at fractional times that also asserts MONOTONE stays empty.

2. **bug**: After her session's end, until she is let up (about half a game hour), nothing is drawn, but the ledger goes on wearing tools and the panel says she is being drawn from. So a design costs more than the page's 'one stolen tool a design'. work() stops at end_t; eco_units(), _works() and vals() do not. Partly old: the first build also stopped only the drawing at the end.
   - Evidence: verify2/gr.py: from end_t to end_t + 24.5 s each 2.5 s drew 0.0000 of a design but used 0.0078 of a tool, with proc.works True, pace 0.156 and 'Her mind closes the gaps; the whiskers draw...' while her headache fell 0.346 -> 0.301. verify2/ue.py, 15 game hours: 2.01 designs drawn, 2.306 tools used.
   - Fix: Treat 'past end_t' as spent in one place (spent(), or a flag that work() sets) and let eco_units, _works, vals, lamp and st.rest read it. Add a check: no tool used and pace 0 after end_t.

3. **boundary**: The new plan figure for `ignition`, cut large into the slab, is a tapering ribbed column with a smooth round ball on its free end. That is the 'shaft with a free round end' which LESSONS 38a (binding) forbids, and it risks a phallic reading; the first verdict failed the machine's crown for the same rule. 06_look 6.6 asks for 'a twisted spire with a globe on top and four horns', but the boundary comes before that entry.
   - Evidence: verify2/plans.png (all 47 figures, drawn from planOf), cell ignition; kind_mindseye.js FIGURE.ignition: d.arc(0, 1.24, 0.11, 0.11, 0, TAU, ...) above two converging curves with seven rungs. A reading risk in a line drawing; the other 46 figures raised no objection.
   - Fix: Break the outline: carry the four horns up and over so that they close round the globe as an open claw or cage, or replace the globe by a forked or faceted head.

## Checked and right
- Every finding of the first verdict was re-probed. All are fixed in the package, except those listed above and the anchor block, which waits on shared code (see notes)
- No act leaves her head worse than an untouched twin's: 60 random walks of up to 14 mixed acts, 0 worse; also p1, p4, p6, a JSON round trip of proc, and her leaving the world after the act
- Strength stop holds in the world, and out of it when the index carries her energy; craft is read when she is seen; both reach her mind's scores
- A looted false slate takes only its own flaw; a player's bent line is not laid to her; a flaw already carried off by the hive stays
- Junk records heal; wet words and the water draw are gone; own collect row dropped; the drawing's subject follows a newly planned upgrade
- Fit: 0 failures at 3 heights in 6 mode sets, skirts included; pose, mind and client gates pass
- Pictures read: clawed crown, one spine, pale slab, own hide seat, seams out when dead or unpowered, three distinct finds with the panel's glyphs, neutral clothed poses
- Mutations: removing the slate guard, the strength stop, the false-slate removal or the attribution each turns the kind's own checks red
- 14 commits signed, each with two attribution lines; owncheck CLEAN (7 files)

## Tests
- **test_hollow_kind.py --kind mindseye**: RED: 2, both U-E; the runner never empties the one-slate tray. With it emptied (ue.py): 0.1546 a working hour, but tools as in finding 2
- **test_hollow_panel.py and _panel_kind.py --kind mindseye**: RED: 6 each; the stand-in hive has no drawing, slate, tool or headache. The five verbs work in my probes
- **test_hollow_controls_fuzz.py --kinds mindseye**: RED: 3, all S4 (ECO._fail does not exist); base run with --kinds loom: the same crash. Care against a twin is not judged there
- **test_hollow_registry.py**: RED: 1, base 0: kindspec loads life.mind once a factory mind is live
- **test_hollow_safety.py**: RED: 5, base 3. The two extra are the ones the repairer explains (st.clue, the full refusal table); I did not re-prove those causes
- **test_hollow_creative.py**: 3 runs: I-ALARM red each time, base never (free needs the whiskers lifted first). A 'tick None' line was red in 1 of 3 here; a similar one in 1 of 3 on the base
- **test_hollow_growth.py**: RED: 9, base 8. Extra: 'a non-live kind is never grown' and the suite's time limit (250 s against 240 s); the base has a W6 failure instead
- **test_hollow_economy.py; test_hollow_cantor2.py**: RED on both trees: time limits; cantor2 also the life.mind import on this branch
- **lines, words, devices, factory_client, minds2 and captive_mind --no-world, framework2, people, shaders**: pass
- **check_fit.py, check_pose.py, check_mind.py, client/run.py**: pass
- **devices gallery (all sheets), people gallery (holds, standins)**: rendered; gates pass; I read the device sheet, two of the panel pictures and the kind's six hold rows, not the stand-ins sheet
- **--world, test_hollow_floor2.py, test_hollow_castes2.py**: NOT RUN: the suites are not in the tree; --world not tried

## Notes
Not covered: the kind in a whole running world, the floor and castes suites. The grey anchor block still shows in the gallery under her seat; LESSONS 70 gives hiding it to kitc, and that is not in factory-next at edca05be. The repairer's sheet without the block shows the kind's own seat, so I do not count it here, but it must be looked at again once kitc lands. A player's bent line still writes a note against the player's id in hive.notes (growth.py, needs.md item 7). At 30 m by night the slab is faint. The two server fixes are small; the third is one figure.
