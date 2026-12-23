# d4-bellows: second verdict: FAIL (fp/d4-bellows at 1c5349d9)

## Findings

1. **boundary** On a woman in a long skirt or a dress the two leg sleeves are not over her clothes but under them. They are laid on her bare calves inside the skirt, two hose pleats run through the cloth to reach them, and hoops stick out through the front of the skirt. From the foot of the bed one looks into the open skirt at the machine. The row, the page and every text say 'over her clothes', and the handbook (06_look.md 2.5) says clothes stay out of the machine. The first verdict listed skirts as not seen in pictures; the kind's model check has none either.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-rv2/dress/bellows.png (cells 3, 5, 9, 10) and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-rv2/skirt/bellows.png (cells 1, 5, 9). Measured with /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/verify2/skirt.mjs at 1.50, 1.67 and 1.92 m, long skirt and dress: 14 of 14 leg hoops lie inside the skirt, 2 of 6 leg-hose pleats inside it. kind_bellows.js sleeves(): the radius comes from B.shinW/shinD and the place from kneeL/kneeR only; the model's skirts are never read. tests/kinds/bellows.py MODEL_JS gives every woman outfit: {}.
   - Fix: Keep the leg sleeves outside the cloth. When her model wears a skirt that reaches past the knee, leave them slack on the hide on both sides of her and clear of the cloth, or lay the hoops round the outside of the skirt, wide enough for it, with the hoses ending outside. Do not move or tuck the skirt. Add long skirt and dress, at three heights, to the model check: no hoop, pleat or hose point inside a skirt or through its cloth. Look at it from the foot.

2. **bug** First finding 'a holed tank does not show' is not fixed. The holed flask does not run dry: its belly empties and a block of ichor stays hanging in its upper half, with a gap under it, for as long as the tank is holed. The kind's check calls it dry.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-rv2/c1.png (enlarged from /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-rv2/crack/bellows.png, cells 9 and 10). /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/verify2/lev.mjs samples the shader's own test over flask 0: 100 % of the fluid drawn at crack 0.30, 49.8 % at 0.80, 22.1 % at 1.00 and unchanged 20 s later, all of it in the upper part. Cause: the flask has 48 vertices with aT 0 to exactly 1.0; build() ends the holed flask's range at the first aT >= CRACKED + 1, so it takes 32 and leaves the 16 top ones at 1.0, below the crown's level. The test counts vertices by Math.floor(base[i]), so those 16 are counted as flask 1.
   - Fix: Take the range by vertex count (flask i is vertices i*48 to (i+1)*48, as mergeX laid them), not by the value of aT. In the test count vertices by the same index and require that no point of the holed flask is drawn at crack 1. Look at it half drained and drained.

3. **minor** First finding 'at 30 m by night the bed cannot be named' is improved, not fixed, as the repairer says. The flasks are brighter, but the bed is still a dim tangle; crest and rail form no unbroken pale contour.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-rv2/far.png: the 30 m cell now (left) beside the first verdict's (right), enlarged the same. The box is open in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows/g10/dev/review.md.
   - Fix: Give the far view what 06_look.md 6.3 asks: a thicker, paler rail and crest in body(true), few and unbroken, and thinner or fewer ribs, which break the outline into dots. If the framework's shared light forbids more, let the coordinator accept it by name.

4. **minor** 'Open the drip a little' gives water to an unconscious woman and reports 'She turns her head to it.' LESSON 120 (binding for this round) names this fault: no water for an unconscious woman.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/verify2/s1.py: consciousness set to 0, act('drip', 0) is accepted, with that text (the separate body.unconscious flag was not set; the code reads neither). The verb's when tests only c.v['thirst'] > 0.05; do_drip tests only that she is near.
   - Fix: Refuse it while she is unconscious, in when and in do_drip, with a plain reason, and check it in tests/kinds/bellows.py.

5. **minor** The way the product leaves is not shown, and the repair report does not mention the coordinator's points of 11:45 (LESSONS 137, 138), by which this package is to be judged. Ichor climbs in beads to the flasks, but the vein that carries it from the crest into the floor is a plain dark pipe with nothing moving in it. The flasks a Drone lifts have no out point either, and no word on why.
   - Evidence: kind_bellows.js body(): the vein from [0.03, 0.6, 0.72] to [0.14, -0.02, 0.55] is part of the static dark hide mesh; frame() moves nothing on it. KIND has no `out` or `in`. /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/from_coordinator.md second part; needs.md and report.md have no answer to it.
   - Fix: Let beads run down that vein at the pump's true rate (one more thread in v.thread, or the vein material), still when the pump stands. Add `out` at the crown on the side away from her, or write in the report why a fluid kind needs neither.

## Checked and sound
* First verdict, server: all 7 findings fixed. Dry mouth comes by itself (thirst starting at 0.15, first 'dry' at 100 to 190 s with cisterns at 0 to 0.5, never at 0.8 or 1.0); word floors hold at 20x and 60x, an angry woman struggles; vials 1 for 1 flask; back-flush booked as spoiled, also with the bank below the crown and with an empty crown; wounds check has three real units; thimble wording
* First verdict, client: line stays on her left side; crest ends in tapering claws, no knob; head and hair free of the hide; ribs clear; sleeves have hoses, slack when empty; last hoop drawn; splinted rib exists; burst crown leaves stumps; elbow bend closed; threads keep one pace; review.md now leaves open what was not seen
* Fit, my own probe beyond the repairer's cases (1.50 to 1.98 m, eight looks, six modes, a jolt): no static bone or glass more than 3 mm inside her body; hide at most 71 mm at hair, 43 mm at the back; a hose end up to 28 mm into a broad woman's forearm, hidden in the sleeve
* At her stops no verb and no restart draws again
* Ownership CLEAN, 7 files; all 17 commits signed with the attribution lines; factory-next edca05be merged
* The tests removed in the repair were replaced by stronger ones
* Look: one grown organism, dry matte hide, no phallic or other body form, no skull or face, she is clothed in every picture
* Budgets: near 6 draws, 7,892 triangles; far 1 draw, 1,528; light step 0.118

## Runs
* test_hollow_kind.py --kind bellows, hash seeds 1, 7, 99 and FUZZ_SEED 3, 41, 1234: PASS, 0 failed, 5 explained skips; it does not see the first two findings
* test_hollow_panel_kind.py --kind bellows: RED: vials never offered (hash seed 1); vials, withdraw and free never offered (seed 3). Consistent with needs.md 7 and 12, the gate's faults
* controls_fuzz with fuzz_shim.py: PASS
* lines, words, devices, shaders, standins, panel_math, captive_mind --no-world, minds2: PASS
* test_hollow_factory_client.py: RED, 1: HOLD_KINDS; the suite imports poses.js only. Read in the suite, not run on the base
* test_hollow_registry.py: RED, 1: kindspec.py _event imports life.mind. Read in the code, not run on the base
* test_hollow_chores.py: RED, 2: named service points (needs.md 9); not run on the base
* devkit client run.py --tree: PASS; 2.8 bytes a frame of its own in this run
* hollow_devices_gallery, all sheets, and my variants skirt, dress, crack, hose: exit 0, every automatic gate passes; pictures read, findings above
* First verifier's p1, p2, p5: rerun; faults gone
* economy, cantor2, people, castes2, floor2, framework2, panel_client, check_pose, check_fit, world suites: NOT RUN by me

## Notes
Two findings block: the sleeves under a skirt, and the holed flask that never runs dry. The rest of the repair is sound. Not covered: sound by ear, motion in a moving picture, a real browser session, the timing suites against the base. Nits, no change needed: no drop is drawn at the drip reed, though the drip's text tells of one; the proc record overwritten by hand with junk still raises errors (no player message can write it). For the coordinator: LESSON 136 says never to merge fp/wp28 from GitHub; the repairer reports a scratch merge with 'fp/wp28' for floor2, and I did not check which branch that was. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-bellows/verify2. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-bellows-rv2/. My worktree is removed.
