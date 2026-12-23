# WP-D2.4 orchard: second verdict: FAIL

23 of the 25 findings are fixed; two are half fixed (the burls, 'warm'). The other three findings are new or minor. Not re-run: tools, devices, work_devices, panel, economy. Not done: the tree or a chore in a real hall or a live session; the panel sheets and the people gallery were not rendered again. I did not mutate the guards of the new own checks myself. The repairer's remark that the shipped cradle has the same skirt fault is weak: check_fit gives about 36 cm2 there against 302 here, though a hanging pose is not a fair comparison. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-rv2

## Findings

1. **bug** Client finding 'burls read as polished black pedestals' is only half fixed. The square blocks are gone, but each couch now stands on a wide, smooth, black flared cone with one broad mirror highlight and a straight-cut lower edge. The furrows do not show and nothing is matte. The coordinator's look note (from_main/coordinator_look.md, point 2) calls these smooth black pedestals the worst part.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-rv2/m.png left (from behind the first couch: the foot in the middle and the one at the right edge are near-white mirror sheets); /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-rv2/b.png top (the same foot from below: a plain black cone, open flat rim, two thin shards for toes); also visible in the unmodified sheet /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-rv2/a/orchard.png, cells 1 and 12. In kind_orchard.js the stem is a sweep with radial 15, nseg 5, RIBBED(5, 0.3), radius 0.155 to 0.355, in the shared glossy chitin batch.
   - Fix: Split the lower end into 3 to 5 separate tapering roots that dive into the floor instead of one flared cone, with deeper and finer furrows and knuckled bone where it carries weight. Use a matte surface (bone or sinew, or a rougher chitin) except on the crests. The model has 8 triangles spare: pay with the cone's own triangles and the toes'. Judge it from behind a couch, by day.

2. **bug** Server finding 3 ('warm' has no true cause) is only half fixed. The word is now raised when a cold woman reaches the dial, but she reaches it in her first tick: the framework clamps her core to the row's temp_band, low mark 36.6, which is also the dial's lowest setting. So every woman put in cold says 'Warm right through' one second after lying down. The couch's 0.6 C an hour, the 'cold' body text and the cold part of lack_of never act for a woman with a live body. The repair's own check counts the word but not when it comes.
   - Evidence: Own trace (seed 3): put in at 32.0 C and at 34.5 C, both 36.608 C after 0.5 s; events drip and warm both at 1.0 s; body_text then 'You feel well. You have not felt this well in days'. probe4.py: 'warm': [0.0] for the cold woman on all six seeds. Clamp: devices.py 2813-2814 with kspec/orchard.py temp_band (36.6, 37.7), a binding override of the plan (F-9), so the root is shared with the framework.
   - Fix: Either keep her felt warmth in the place's record: note her core in on_enter, let it rise at WARM_H to the dial, and raise 'warm' and choose the cold words from that. Or put the band to the coordinator (a lower low mark, or a clamp that moves at a rate). Extend the own check: a woman put in at 34.5 C says nothing of warmth in the first minutes and says it at the time the rate gives.

3. **minor** The panel's held tab sits on its CPU limit and fails the package's own gate about as often as it passes. The repair report calls it a pass at 0.211 ms.
   - Evidence: test_hollow_panel_kind.py --kind orchard, limit 0.3 ms. Timed lane, branch: 2 passes (first two runs), then 0.265, 0.205, 0.368 (FAIL). Timed lane, branch merged with today's factory-next: 0.322 (FAIL), 0.310 (FAIL), 0.243, 0.359 (FAIL), 0.293, 0.311 (FAIL), 0.294, 0.388 (FAIL). In the same minutes the cradle took 0.035 to 0.058 and the memory loom 0.046 to 0.079. The machine was loaded (about 6). The repair did not make vals() slower: 0.104 to 0.113 ms at best now, 0.081 to 0.104 at ac90f338.
   - Fix: Compute in vals() only what the open tab shows, or keep the machine and hive figures (fruits, ring, sap, stocks) for a second; aim for 0.2 ms at most.

4. **minor** The coordinator's second message (from_coordinator.md, 11:45 UTC, binding for the next repair round) is not served yet. It came after the last repair commit (11:38), so this is new work, not a fault of the repair. The client KIND has no `in` / `out` points for the loading arms (LESSON 138). The feed root starts at the trunk and ends in a cup filled by hand, so nothing drawn brings the hive's gel, salt, water and haem in (LESSON 137).
   - Evidence: grep for `in: [` and `out: [` in web/js/hollow/kind_orchard.js: none. /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-rv2/low.png and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-rv2/a/orchard.png: cup, root, vessel, fruit, glass and line are all there, but no main or pipe reaches the tree.
   - Fix: Add `in` (over the cup) and `out` (the flask rack) in the model's frame, 0.5 m clear of the women, and show the hive's supply entering the root (a ribbed main out of the floor that moves with st.up). factory-next has moved a good deal; merge it first.

5. **minor** The three flasks on the new rack look like light bulbs: clear pear shapes with a black screw-cap neck. LESSON 126 names light-bulb flasks among the cheap parts to avoid.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-rv2/low.png middle and right; /tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-orchard-rv2/b.png top.
   - Fix: Give them a ribbed or sinew-bound body with a level of amber broth inside and a bone stopper, held by the crook.

## Checked and right
- Server 1: a release raises the alarm by 0.35, as at the cradle and the frame; a hidden player raises none
- Server 2: bone after 18 h is 0.7375 in the world and 0.737485 out of it; tone agrees; 1, 7, 50 and 1200 steps of a day agree within 0.0005
- Server 4: exhausted woman reads 'in 8.1 h', 'worn out', no 'mended' at 1.1 h. Hours said against hours taken: pulling 31.96 / 32.0, calm 9.56 / 9.60, full drip 9.69 / 9.70
- Server 5: at 60x one 'drip' a woman in 20 real seconds, sealed at most once. The first woman's 21 lines are the framework's mode lines: the cradle gives 21 too
- Server 6: all 17 junk cases of probe1 leave no error and the women keep mending. If the panel is opened on a junk st.dr before the next beat, one error is caught by the panel and the state is whole at the next beat
- Server 7: with fp/wp23 and wip/wp28-b2 merged, the kind suite passes on seeds 5 and 101, tone check included
- Server 8: a flask taken from the tree and poured back gives 0.20, no gain; the answer names the food
- Server 9 and 10: owed gel is explained on the panel; a shut valve is set again with a Drone and stays shut without one; a unit cut short by drawing the line resumes where it stopped
- Client 1: the stand is at (0, 4.0) in small, medium and large plans; cup and valve are within 0.95 m by the own check
- Client 2: both Looks change drawn values; light rule 0.200
- Client 3 and 4: a drawn line hangs on the rest's claw; the red runs down the line
- Client 5, 6, 12: glasses hang on sinews from the fruit; the bolster is gone; the fruit are furrowed pods, dark above and lit below, no longer pumpkins
- Client 8: nothing solid deeper than 2 cm in her body, six modes, three heights
- Client 9: 36 of 36 drops stop at or under phase 0.69, none in mid-air. Client 10: frame() follows st.up and st.po (read in the code)
- Client 11, 14, 15: rack and salt are drawn; the sheet shows a transfusion in the detail frame; the false gauge is gone
- Client 13: the skirt is reduced as the finding asked (about 302, 206 and 170 cm2 at the back against 339, 237 and 187); the rest is needs.md 8
- All 7 repair commits signed, with the attribution lines; owncheck CLEAN, 7 files
- Boundaries: strings, page and pictures show clothed adults in neutral reclined poses, no hand on her, blood only in glass, fruit and line; no verb adds harm
- The cantor2 timing left open by the repairer: no cost of this kind. The merge-base edca05be fails the same lines, setting live to False changes nothing, and the branch merged with today's factory-next passes 3 of 3

## Tests
- test_hollow_kind.py --kind orchard, seeds 1, 77, 9001: PASS, 171 ok, 0 failed, 3 skipped each
- the same with fp/wp23 and wip/wp28-b2 merged, seeds 5, 101; castes2 --unit; floor2: PASS (175 ok, 0 failed, 2 skipped)
- branch merged with today's factory-next: kind, registry, chores, factory_client, cantor2, client gate: PASS: needs.md 1, 2, 3 and 10 are settled there
- registry, chores, factory_client on the branch alone: FAIL 2, 1, 1 lines, as reported; gone after the merge
- test_hollow_safety.py: FAIL 4 on the branch, 3 on factory-next and on the merged tree
- test_hollow_controls_fuzz.py --kinds orchard: FAIL 1: the suite's own ECO._fail
- test_hollow_panel_kind.py --kind orchard: Everything but the time line passes; the time line fails intermittently (finding 3)
- test_hollow_background.py (timed): FAIL 11 lines, as many as on factory-next
- lines, words, holds, saves, standins, biomech, panel_client, framework2, econz, body_devices, minds2 --kind, captive_mind --no-world, people --no-browser: PASS
- client gate, check_mind, check_pose (8 modes): PASS: 11 draws, 29,992 of 30,000 triangles, 0 bytes a frame
- check_fit, 6 modes, 3 heights: FAIL 1 line, the skirt
- device gallery, own renders: No browser errors. The device sheet and crops of six extra cameras were read; the camera edits were made in my own worktrees and reverted
- verifier's probe1 to probe6, probe.py, reach.py: Re-run. Two sections of probe2 no longer fit the code (left_h's new argument, an inventory call); I covered left_h with my own probe
