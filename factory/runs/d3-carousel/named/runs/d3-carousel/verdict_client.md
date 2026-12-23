# WP-D3.1 carousel: client and pictures verdict: FAIL

The mechanics of the client are sound (budget, no allocation, carried frames, light rule); keep them. The blockers are the arms' path through her body, the pose one station behind, the dead looks, the buried bulb, the gap at her back, the cuffs that never open, words without a model, and the close-up look. The kind is live=True; it should not count as done in this state. Limits of this check: the fold test used mode endure only; panel tabs other than Held were photographed without live values, so their dashes are the gallery's, and the release steps were not photographed one by one; no real world session exists yet. The gallery variant was a copy of the tool inside my own detached worktree, never committed. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v; probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carousel/verify.

## Findings

1. **bug** The arms sweep their instruments through her body whenever they fold or unfold, which is every swing. The blood cup goes through her arm, torso and head, the horn through her head, the pane's frame through her shoulder, the bander through her arm, head and torso. The builder's check_fit covered place 0 only (the weigher), so it never saw this.
   - Evidence: check_fit.py per place on a copy whose demo.st2 is {k:0, act:0}, so the arms fold while she stands still (logs /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carousel/verify/fit2/s0..s5; mode endure). Slot 1: hand 10.9 cm, upper arm 10.1, head 7.2, torso 4.9. Slot 2: head 16.3, hand 12.8, forearm 11.6. Slot 4: upper arm 10.7, head 2.3. Slot 5: forearm 12.2, head 10.3, torso 9.2. Slots 0 and 3 are clean. Cause: limbs() moves the tip on a straight line in x/z from REST (above and inside the ring) to WORK, with y on e*e.
   - Fix: Give each arm a path in three legs: up and outward from REST beyond the head of a 1.92 m woman, down on the outside, then in to WORK; retract in reverse. Keep every point of the instrument at least 5 cm from her at 1.50/1.67/1.92 m, broad and long-haired. Lengthen s.wait if the fold takes longer than 0.55 s. Prove it with check_fit on all six slots with an act 63 to 0 change.

2. **bug** In the game her pose attends to the wrong station: one behind, always. The server's snapshot sends hold.st as 0..5, the client's hx and pose use 0 = nothing and station + 1, and raw snapshot fields win over hx extras. At the horn she looks down at the lancet threads, at the bell she breathes the long horn breath, at the pane her eyes follow the bell, at the bander she turns to the pane. She also does so when no arm is out. Only the crowd stand-ins get the right value.
   - Evidence: dev_carousel.py:327,335 ah['st']=(slot+int(ph))%6 and snap() line 648; kind_carousel.js hx: out.st = i + 1; pose_carousel.js st === 1..6; entities.js _composeHold copies hx only where raw lacks the key. Run: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carousel/verify/snap.py prints snapshot st 0..5 for slots 0..5 against hx 1..6. This is LESSON 92.
   - Fix: Give the client's extra a name the server does not send (e.g. at_st) in hx, pose, gallery and checks, or drop snap(). Test the pose with a hold composed as entities.js does it, not with hx alone.

3. **bug** Both of the machine's own looks do nothing: 'Lantern-pane colour' and 'Arm glow', and so all three presets (Hive, Cold glass, Ember).
   - Evidence: dev_carousel.py cos=[Cos('pane',...), Cos('arms',...)]; kind_carousel.js never reads cfg (grep cfg: no match) and nothing else in web/js/hollow reads these keys. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/zz/p2.png, last two cells: pane #7fe0d0 with arms 0 and pane #ff2020 with arms 1; the pane stays teal in both. Controls visible in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/zz/panels.png. LESSONS 93 and 124.
   - Fix: Ease dev.cfg.pane (declared default #7fe0d0) into v.chartDv.uColor and the glass tint, and let dev.cfg.arms (default 0.6) scale the arm beads, dish and v.armDv.uGlowI through glowStep. Prove with one picture per control at each end.

4. **bug** The grip bulb is buried inside her hand and forearm, so the grip test cannot be seen: a cord ends in her sleeve.
   - Evidence: check_fit slot 2, arms standing at work: chitin (moving) in hand 13.3 cm, forearm 11.8 cm, upper arm 5.5 cm (/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carousel/verify/fit/g2 and its log). Picture: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/zz/p0.png 'station 2 front' and 'side'.
   - Fix: Hang the bulb below her palm at the hand's own position (from _cuffPoints when her model is there, else by height), large enough to show under the fingers, with the cord outside the sleeve; swell it with her breath as CLIENT 6.1 asks.

5. **bug** She does not stand against the plate. There is 23 to more than 30 cm of air between her back and the shell at every height, although the page, persona and pose all say her back is against it. She reads as standing in front of a prop.
   - Evidence: check_fit, every slot: back 'nothing within 0.3' at 1.50 m, 0.279 at 1.67 m, 0.239 at 1.92 m. Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/zz/p0.png and p1.png, all 'side' cells.
   - Fix: Give the plate a padded ribbed spine or shoulder cushion that reaches her back (z about 0.24) below the hair, hollowed behind the head for long hair, or bring the plate in and carve the head's room. Re-check with long hair at 1.92 m.

6. **bug** Opening her cuffs shows nothing. After 'Open her cuffs' the board says both cuffs fall open and she rubs her wrists, but the bracelets stay shut round her sleeves until she is gone.
   - Evidence: bracelets(): closed = f.occ[i] || dev.occ[i]; no st key or hold field carries the open cuff (row st: k tq act mute pane jam lock). DONE[('carousel','cuffs')] in klines/carousel.py. LESSON 122. Read in the code; I did not photograph the step.
   - Fix: Publish the open cuffs (a 6-bit st key 'cuf', allowed by the coordinator's state-key decision) and open that place's two bracelets on their brackets; let her draw her hands in.

7. **bug** Texts name things the machine does not have or do. (1) A rail between the women: lines, persona and page speak of holding it and reaching over it, and none is modelled. (2) The plate dips and settles as it weighs her: nothing moves. (3) 'The plate sinks to the floor and she steps off it' on release: nothing sinks. (4) The bracelet's little light or vial: the bracelets are plain dark bands.
   - Evidence: klines/carousel.py lines 15, 49, 133, 138; docs/hollow-kinds/carousel.md line 41 and its station table; dev_carousel.py lines 46 and 639; DONE 'free'. kind_carousel.js has no rail, no moving plate and no light on v.cuffs. LESSONS 72 and 125.
   - Fix: Model them: a low curved rail of long bone from plate to plate (it also ties the six plates into one organism), a treadle under the soles that sinks 2-3 cm at the weigher (carry slotFrame's y with it), a bead on the bracelet once she is banded. Otherwise change the words.

8. **bug** The look is below the bar. The silhouette (mast, six folded arms, crest) is good, but close up it reads as clean parts: the bed and the hub are smooth glossy black bolsters with broad highlights, the disc's lapped scales read as rows of short dashes on a flat plate, the mast is a string of cotton-reel spools on a rod, the crown is a smooth pale knob, and the arms are even pipes with black sleeves pushed over them. By night only the rim seam and the pane carry light; mast, arms and plates sink into the dark.
   - Evidence: Pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/zz/p0.png (crown, disc from above), p1.png (night), /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/gal/carousel.png. LESSON 126 names bolsters and cotton reels as the usual cheap parts.
   - Fix: Bed and hub: pairs of pointed scutes with seams at two scales over a thin core, matte. Disc: raise the scale tips 3-5 cm with visible undercuts and vary their size. Mast: intervertebral discs, ligaments and processes that overlap the next vertebra. Crown: grow the arm roots out of it with tendonWrap and webbing. Arms: taper, tendon bundles, joints. Add a few dim warm lights inside the mast and at the elbows for the night silhouette. Triangles are 6 under the limit: take them from the 36 teeth, spurs and rib segments.

9. **bug** The panel's values pass is over its budget on the Held tab, and the builder's report does not mention it.
   - Evidence: tests/test_hollow_panel_kind.py --kind carousel: 0.395 ms in the light lane and 0.377 ms in the timed lane, against 0.3 ms. That is its only failure.
   - Fix: Work out the ledger entry, bound() and the kin search once a pass, when read (LESSON 32), and share them between card, conf, verdict, ledger and read.

10. **minor** The lancet cup stands through the side of a long skirt while it works, and hangs clear below a taller woman's fingertips, since its height is fixed.
   - Evidence: check_fit slot 1: about 11 cm2 through the skirt's side at 1.67 m; right hand to nearest part 0.03-0.04 m at 1.50 m but 0.09-0.10 m at 1.67 m. Picture: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/zz/p0.png 'station 1 front'.
   - Fix: Set the cup's height and x from her hand's real position, 3 cm outside the widest skirt.

11. **minor** Jammed, locked, switched off and without power look almost alike. The only mark of a jam or a lock is two 1.4 cm beads at the hub, which cannot be made out from the normal view, though the page calls them the clues.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/zz/p1.png and p2.png: cells night pw 0, on false, jam, lock, and the two pawl close-ups.
   - Fix: Make the clue a ring of light round the ratchet (CLIENT 6.1: an amber ring round the column when locked, an ember at the tooth when jammed), let the wedged pawl stand visibly out, and leave a jammed machine's arms half unfolded instead of neatly folded.

12. **minor** The hand lever is broken at its joint: the bone's root is an open splayed skirt with a hole in it, set on a bent black pipe, and its hook is a hair-thin wire.
   - Evidence: The builder's own /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel/f4/lever.png and /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/zz/p1.png 'station 5 side'.
   - Fix: Close the root with a boneKnot or tendonWrap over the joint, and give the hook a real thickness.

13. **minor** The bell keeps swinging for ever without power or when switched off, and the current client gate fails on both states.
   - Evidence: ease(): s.ring eases to 0.03, never 0, and s.bell always advances. demo/client/run.py (newer than the builder's run): 2 FAILED, 'without power' and 'switched off': moves Mesh.instanceMatrix, dv.uI 1.00. Read against the code, those two flags come from the unlit heart bead that goes on beating and from the bead material's constant uI (the bead colours do go down), so they are harmless in the picture; the bell's sway is real.
   - Fix: Multiply the ring target and the bell's and heart's phase steps by v.run, and drive beadDv.uI by v.lit so the gate is green.

14. **minor** The panel is hard to read in two places: the places read 'weighed ward', 'blood ward', 'nerve ward' (station and gate run together without labels), and every healthy woman is shown CRITICAL with load 1.00 AT THE LIMIT in red.
   - Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-carousel-v/gal/panel_carousel.png. The load follows the shared formula (needs.md 2), so that half is not the builder's alone.
   - Fix: Separate station and gate ('at the plate, for the ward gate'). For the load, get the coordinator's decision on the formula before the wave closes; do not patch it locally.

15. **minor** The page still gives makes as towndust 0.2, reflex 0.04, anatomy 0.06 an hour; the row now says 0.0 for all three.
   - Evidence: docs/hollow-kinds/carousel.md, table 'The row', against kspec/carousel.py makes.
   - Fix: Regenerate the table and state the amounts as once per newcomer or new subject.

## Checked and in order
- owncheck CLEAN, exactly the seven files; all 15 commits signed, attribution lines right
- content in the pictures I read: everyone clothed, adult, dry, neutral, unhurt; no sac, egg, human skull or face; the pane shows bones, lungs, vessels and heart, no outline; blood only inside the threads
- check_pose.py: 0 failures at 1.50/1.67/1.92 m
- static fit is clean at places 0 and 3 (places 4 and 5 were not finished with the arms standing at work)
- budgets: 13 draws, 29,994 triangles near, 4 draws and 10,428 far, 0 bytes a frame, frame() 0.048 ms, light step 0.229 (limit 0.25)
- the wheel carries live women and stand-ins by slotFrame; 6 of 6 stand-in figures; the 30 m silhouette holds
- without power the arms hang and the lights sink; sound frees its nodes; junk states and effects survive
- lines are varied, in character and inside the boundaries (the rail, dip and light apart)

## Runs
- demo/client/run.py --kind carousel (timed): 2 failed: at rest without power / switched off (tool newer than the builder's run)
- demo/look/check_fit.py as shipped, slot 0: 1 failed, false: the tool leaves her standing while the wheel turns
- check_fit.py, wheel still, arms at work, slots 0-3: 0 and 3 pass; 1 fails on the skirt; 2 fails on the bulb; 4 and 5 not finished
- check_fit.py, wheel still, arms folding, slots 0-5, endure only: 0 and 3 pass; 1, 2, 4, 5 fail
- demo/look/check_pose.py: pass
- tests/test_hollow_factory_client.py --kind carousel: 1 failed: pose not in HOLD_KINDS; the builder's needs.md 5 blames the suite; I did not run it on factory-next
- tests/test_hollow_kind.py --kind carousel: pass
- tests/test_hollow_panel_kind.py --kind carousel: 1 failed: values pass 0.377 ms timed, limit 0.3
- tests/test_hollow_devices.py: pass
- tests/test_hollow_people.py --kind carousel --no-browser: pass (browser half not run)
- tests/test_hollow_shaders.py: not run
- tools/hollow_devices_gallery.mjs --sheets all, tools/hollow_people_gallery.mjs: rc 0, no automatic gate failed; device, fx and panel sheets read; of the people sheets I read the builder's people_carousel.png, not my own render
- own gallery variant: six stations front and side, states, looks, all panel tabs: rendered and read
