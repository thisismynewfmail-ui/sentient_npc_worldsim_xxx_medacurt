# WP-D1.1 inmost: client verdict: FAIL

Pictures are under /tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-inmost-v/ (gal, people, probe, ptabs, crop); picture paths in the findings are relative to it unless called the builder's. The idea and the silhouette are strong and the chamber is good, but it is not yet at the owner's bar: it floats, its arteries are broken, its back is weak, and she does not rest on the couch she is said to rest on. Limits: the panel's Machine and Hive tabs were rendered without live values for their widgets, so I judged their layout only; the beat's sound was read in code, not heard; the column was judged from the plan's cells and a stand-in cylinder, not in a stamped hive. Not findings against this package: a seated woman's shins show through a long skirt in the people gallery too (person.js), and the flesh's gloss belongs to the part library. The server side was left to the other verifier.

## Findings

1. **bug** The Heart hangs in mid-air in every hive. The stays that 'hold the whole weight of it to the shaft' end in free bone knots, and the great vessels end as open, hollow, inside-lit pipes. Nothing solid is near any of these ends.
   - Evidence: kind_inmost.js: stays end at r 2.5, y -3.7/-4.0; the two arches end at about r 2.5, y 4.6; the two upright vessels end at y 6. I built the plan with hive_gen2 (seed 1234, choir; small, medium, large) and measured the free radius round the hub (30,-27,30). At world y -31..-27 and -23..-16 it is 5.7-6.0 (small) and 7.1-8.0 (medium, large). Only the slab edges come near: r about 3 / 4-5 at y -26 and -15. So every end stops 2 to 5 m short of anything. Pictures: crop/a.png (from above, below), crop/b.png (the back). The shaft wall in crop/a.png is my own r 4.75 stand-in, which is kinder than the real landing.
   - Fix: Root every end in something the hive has. Take the stays out and up to the edge of the deck-2 slab (hub y about +1, r 4.75 medium/large, 3.1 small). Run the uprights and arches to the deck-1 slab edge (hub y about +12) or close them into a bone and tendon crown. Finish each in a rootFlare or boneKnot sunk into the block. The tile carries no radius for inmost (geometry() gives R to the lung only): ask in needs.md for g.R, and build one variant per radius. Add a picture inside a real or modelled column.

2. **bug** The green arteries do not lie on the muscle. They read as broken dashes and loose shards that start and stop in the flesh, worst on the back and over the window.
   - Evidence: In the browser I ray-tested the artery rings below y 3 against the muscle mesh: of 342, 33 lie wholly under it and 177 wholly clear of it (the window-lip loop, at most about 41 rings, is included). Causes in the code: on() uses skin() without the relief muscle() adds (+0.05 fibre, -0.1 sulcus, -0.055 at the bands); the muscle is a 60 x 30 grid; BREATHE moves the muscle by up to 0.07 m with the beat while the artery mesh stays still. Pictures: crop/big.png (night, another side), crop/a.png (two loose slabs above the window), ptabs/panel_inmost_tamper.png.
   - Fix: Put the relief into one function used by muscle() and on(), seat the arteries about 0.4 r into the displaced surface, and carry the same squeeze on them (or set aW to 0 along their beds). End each branch by tapering it into the flesh. Keep a client check: no artery ring wholly under or wholly clear of the muscle.

3. **bug** The machine goes through her head, and a tall woman's head meets the window's light-vein.
   - Evidence: check_fit.py inmost (3 heights, 4 outfits), two runs, both FAIL: chitin 9.2-9.4 cm and bone 9.1-9.4 cm into the head (couch back; 1.50 and 1.67 m, afraid or struggling), vein 9.9-10.9 cm into the head (1.92 m, sag/despair), sinew 4.1 cm into the head, chitin 4.3 cm and bone 4.2 cm into the torso. Pictures: people/hollow_holds.png rows 88-90 (back view), crop/d.png (1.92 m: the green lip crosses the top of her head).
   - Fix: Shorten or lower the couch back below the head, or give it a hollowed head rest behind z 0.35. Raise the window's top and move the lip vein outside the head's room (06_look.md 2.5: head+hair at 1.92 m reaches y 1.41, z -0.24..0.69 from the seat). Re-run check_fit.py until this line is ok.

4. **bug** Her feet and hands rest on nothing, though the row, the pose header and the page say they do.
   - Evidence: check_fit.py, calm: soles 0.44 m above bone at 1.50 m; 0.18 and 0.42 m at 1.67 m; 0.07 and 0.09 m at 1.92 m. Hands 0.030-0.094 m above the arm rests (up to 0.112 m in 'endure'). The rest is one bar (r 0.036) at y 0.715, z 1.8; the shorter women's shoes end in front of it. Pictures: crop/b.png ('feet and rest': the bar lies well below and in front of her shoes), crop/c.png.
   - Fix: Replace the bar with a sloped, ribbed foot plate that covers where the soles are at 1.50-1.92 m (about z 1.6-1.85), or set the knee angle so all three reach it. Lower the forearms onto the arms, or raise the arms with seatGeo's arm option. Add both distances to the pose's checks(T).

5. **bug** The couch's pan, back and arms stand through a long skirt.
   - Evidence: check_fit.py: chitin | back about 249 cm2, bone | back about 244 cm2, bone | side about 140 cm2 at a time (1.50 m, long skirt).
   - Fix: Use the measured cures in 06_look.md 2.5: the library seat moved back 0.085 with arm: [h, .5] clears the skirt's sides and the calves; start the back above y 0.38. State what is left over (the handbook expects about 175 cm2 at the pan's rear edge).

6. **bug** What the player sees and hears are two different hearts, and the 'Beat volume (what you hear)' slider changes no sound.
   - Evidence: By reading: fx.js _landmarks keeps its own phase lm.ph and calls hollowBeat(g, 0.7 + 0.6 fl); it never reads cfg.beat. Its comment says the Heart's kind may draw its contraction from lm.ph. kind_inmost.js runs a separate clock s.ph with its own jitter, so the two start out of phase and drift apart when she is afraid. cfg.beat is used only for the depth of the visible squeeze, and the kind has no sound entry. The page says 'how strongly it beats', the panel says volume. I did not listen to it.
   - Fix: Give KIND a sound with landmark: true that strikes on the kind's own beat (after the jitter) with a gain scaled by cfg.beat, or draw the contraction from lm.ph and have the gain read cfg.beat. Make label, page and effect agree.

7. **bug** frame() makes garbage every frame.
   - Evidence: devkit run.py --kind inmost: 33.3, 34.2 and 33.3 bytes a frame in three runs, 'frame (kind_inmost.js:355)', rule 0. The whole scene stands at 239.8 of the 256 the shared suite allows, so the next live kind may turn it red. The builder's report does not mention it.
   - Fix: Proven in a scratch copy: replace biomech's c01 in frame() with a local one-line k01 = (x) => (x > 0 ? (x < 1 ? x : 1) : 0). Then run.py is ALL OK: 0.0 bytes for the kind, 207.8 for the scene. (05_client.md trap 1 names this.)

8. **bug** The temper never shows on the machine: st.tp is listed in `reads` but the code never uses it, and the header comment says it is what is shown.
   - Evidence: grep for .tp in web/js/hollow finds only the header comment (line 8); frame() takes 'fear' from bpm alone. In crop/f.png 'calm her, temper 1' looks the same as 'running'. An alarmed hive round a calm woman, the scene this device is about, cannot be seen on the Heart.
   - Fix: Show tp on a part of its own: bands tightening and clasps lifting, the arteries' hue or the lamp cooling, a tremor of the stays. Ease it, and correct the comment. Put a high-tp, low-bpm state in demo.st2 or a client check.

9. **bug** The panel cuts the warning about lifting her out in mid-sentence, at the words that matter.
   - Evidence: ptabs/panel_inmost_heldlow2.png: 'Nobody else is laid here before she'. The text (vals 'cost') is 193 characters; widgets.js:192 shows 160.
   - Fix: Shorten it to 150 characters or fewer, or make two notes, and add a check that every string of vals() shown in a note is within 160.

10. **minor** The keel does not read as a spine. It is a black strip with small loose claw-like bits on it, the weakest part of the model, and it fills the standard night view and every panel picture.
   - Evidence: crop/big.png (night, another side), crop/b.png (the back), all panel pictures. vertebralArch is built at q 0.4 with pitch 0.36 and scale 2.5 down to 1.5.
   - Fix: Fewer, larger, closed vertebrae (pitch about 0.7, solid bodies touching each other) with ribs flowing into the six bands, or longBone segments with boneKnots. The model is at 29,920 of 30,000 triangles: take them from the 13 rim thorns, the clasps and the ribs hidden behind the couch.

11. **minor** The rim's evenly spread thorns and faceted studs make a cartoon sunburst, and the bands stop at the window as cut-off stubs instead of running into it.
   - Evidence: crop/big.png (close look, working state): 13 straight spikes at equal angles, box-like studs, and the black band ends seen as sawn sections beside the clasps.
   - Fix: Make them unequal buttresses that lie along the muscle and sink into it, four or five heavy and the rest slight. Carry bands 2 and 3 into the rim with rootFlare or tendonWrap. Smooth the studs.

12. **minor** The froth of a bled main is a few blown-out white blobs near one or two joints; it does not read as sap frothing.
   - Evidence: crop/froth.png (st.bleed 1 after 300 steps): clipped white spots at the right-hand vessels, almost nothing at the other joints.
   - Fix: Smaller points (uSize about 0.1) in amber sap colour, lower intensity, denser at the collars, clinging and running down the vessels before they rise. Add a sign at the console's wheel, where the player opens the cock.

13. **minor** The console is a bare red cube with a wheel and two thin horns on top.
   - Evidence: crop/f.png (the console), the builder's inplace/inmost.png. The plain cube is the gallery's stand-in for the anchor block, but the model covers none of it.
   - Fix: Clad it: a ribbed bone collar round the top edge and roots down its corners with rootFlare, so branch, wheel and block are one growth.

14. **minor** Two labels run into each other in 'Of her and round her'.
   - Evidence: ptabs/panel_inmost_heldlow.png: 'THE DECK'S CALM' overlaps 'WITHOUT FEAR'.
   - Fix: Short labels: 'Calm', 'No fear', 'Rested'.

15. **minor** The picture gate of the definition of done is open: review.md is unticked while the kind is live.
   - Evidence: The builder's final/review.md has every box empty. My reading does not support ticking 'one organism', 'the occupant in place - no limb through a rib' or 'the back as grown as its front'.
   - Fix: After the repairs render again and tick or answer each box; set live back to False until then.

## Checked and right
- owncheck CLEAN, 7 files; all 17 commits signed
- budgets (run.py, console included): 29,920 of 30,000 triangles near, 7 draws; far 4 draws, 19 %; static vertices 12,310 / far 2,504; frame 0.004 ms
- no THREE object or typed array made in 600 frames; junk st, fx and onFx(null) without an error; a tile without st.on runs the same
- light rule: largest glow step 0.200 of 0.25; by reading, the arteries' front goes out above 108 beats a minute
- seat, pose, reads and service keys equal the row (as key lists)
- check_pose.py: neutral envelope, jolt, stand-in within 2 cm, all green at 1.50/1.67/1.92 m
- content, in the pictures and panel tabs I read: clothed adult, neutral reclined pose, open window, nothing closing round her, rigid couch, only wrist bands, dry clothes, no gore; service points on the console, away from her
- the silhouette is an anatomical heart, readable at 30 m; the stopped state is clearly darker; empty shows no trace of a person; the chamber's ribs, chordae and pillars are good
- the chore: the Wright works at the wheel of the console (the builder's in-place sheet)

## Runs
- hollow_factory_client: FAIL 2: HOLD_KINDS / 'inmost', and N-5b (44 cases, nothing moved). By reading the first, the suite does not see registered poses: not this package's. Not re-run on factory-next
- hollow_people: PASS
- hollow_devices: PASS
- hollow_words: PASS
- hollow_panel --kind inmost: PASS
- hollow_shaders --kinds inmost: PASS
- devkit run.py --kind inmost (3 runs): FAIL 1 each: 33.3-34.2 bytes a frame; ALL OK with the k01 change in scratch
- devkit check_pose.py: PASS
- devkit check_fit.py (2 runs, different modes): FAIL 3 each: body, skirt, soles. For scale, calm only at two heights: echo fails the same 3 far more mildly (3.2 cm, 22 cm2, 0.06 m), memory fails soles only
- device gallery, all sheets, 800x600: automatic gates PASS; pictures read
- people gallery, holds and standins: ran without error; the inmost rows read
- own probes (patched gallery copy: 3 heights, 7 states, column, console, panel tabs; plan radii): see findings; patch.py and geo.py are in runs/d1-inmost/verify
