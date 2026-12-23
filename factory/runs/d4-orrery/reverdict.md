# WP-D4.1 orrery: re-verification, round 2 (494de81b)

**FAIL**

## Findings

1. **boundary.** Server finding 1 is not cured for the heart stop. The machine counts a racing heart with a hysteresis (starts over 130, holds down to 122), but the latch it uses is s.wait, which is only set while the draw flows. After the player's clamp the latch is gone, so a heart that peaked over 130 and then stays between 122 and 130 never reaches the 60 s stop and the bowl stays out. The untouched woman gets it back. The page's sentence 'A clamped draw keeps every one of these stops' is untrue here.
   - Evidence: runs/d4-orrery-rv2/probes/a3.py, twins with the bowl at 250 ml, driven through the machine's own tick: 135 bpm for 5 s, then 126 for 90 s. Untouched: stop 'hr', bowl 0, loss 0.000. Clamped: stop None, hr_s 0, bowl 250, loss 0.055. dev_orrery.py lines 285-287. The own check uses a constant 140 bpm, so it cannot see this. Her session's end does still bring the bowl home.
   - Fix: Latch on the count itself, not on the draw: hot = b.hr > (HR_BACK if s['wait'] or s['hr_s'] > 0 else HR_STOP); keep wait = hot and flow. Add the 135-then-126 twin to the own checks.

2. **bug.** Client finding 5 (skirts cut by the couch) is fixed only for a leaned couch. With the couch upright (st.tilt 0) its hinge bone and back go through the back of a long skirt, and a struggling tall woman's hand sinks into the lap rib. Upright is where the couch stands for the whole release, after every stop and after the counterweight is shifted. check_fit only looks at the two demo states (tilt 1 and 0.4), so its green does not cover it.
   - Evidence: check_fit.py on scratch copies of kind_orrery.js that change only the demo states. Both states upright: 'bone | back' about 74 cm2 at (-0.04,0.45,0.45) and 'back.chitin | back' about 38 cm2, 1.50 m, long skirt, endure; 'bone (moving) | hand' 10.2 to 10.3 cm (0.10 allowed), 1.92 m, dress, struggle; in one run back.chitin | torso 2.1 cm (0.02 allowed). First demo state upright, second as committed: 20 and 13 cm2. Unmodified file: 0 failures. runs/d4-orrery-rv2/probes/a4.py: clamped and returned 40 s in, she lies 235 s more, 216 of them upright.
   - Fix: Set the hinge knot and the neck bone back and lower, clear of the skirt at rc 0.17, or let the couch rest at a lean that clears it. Raise or widen the lap ribs' arch at the hands. Run check_fit at tilt 0, 0.4 and 1, with cw 0 and 1.

3. **bug.** Her struggle slows the draw, but nothing shows it. Her lines ('There, I bent my arm and it slowed. Did you see that?'), PERSONA ('If you clench your arms the rings slow, and you can hear it') and the page ('Fighting costs the rings up to a third of their rate') promise it. The rings, their sound and the panel's Draw gauge all stay at full rate. This was there before the repair and the first verdict missed it (LESSONS 125: a text may only name movements the machine makes).
   - Evidence: runs/d4-orrery-rv2/probes/a3.py, 50 clock s each: tense 0 parts 58.0 ml, st.sp 1.0, panel draw 58.0; tense 1 parts 40.6 ml, st.sp 1.0, panel draw 58.0. show() and vals() call self.rate(hive, dev) without her tense.
   - Fix: Give show() and vals()'s ml_h the rate with her present tense (tick has ah; keep the last value in proc for show). Leave exposure at the unhindered rate as the upper bound. Own check: tense 1 lowers st.sp and the gauge by the same share as the ml.

4. **minor.** The coordinator's binding demand of 11:43 (from_coordinator.md, LESSONS 137 and 138) is not met. KIND has no out and no in point for the loading arms, the salt the machine eats has no visible port, and a flask that is taken or collected vanishes in one frame instead of being lifted off.
   - Evidence: kind_orrery.js: no out: or in: in KIND, and no salt or brine part in parts() or build(). Section 5 of frame(): scale = i < have ? 1 : 0.0001. st.fl itself is the true number of whole flasks.
   - Fix: Add out at the calyx's middle and in at a brine port drawn on the spine's foot or the stalk, both clear of her by 0.5 m. Ease a leaving flask up and out over about 0.5 s.

## Checked and right

- Server 1, all other causes: con, loss, ease, end, constant 140 bpm, and loss out of the world bring a clamped bowl home; the p9 twins are equal; at 60x and 200x the clamped twin ends no worse for con, loss and ease. Putting the old halt() back turns 6 own checks red
- Server 2: peak loss 0.1200 for 40, 44, 48, 50 and 57 kg at 200x, also from a starting loss of 0.05 to 0.118, in and out of the world
- Server 3: rings at speed 1.000 after 245 s in 1, 2, 5 or 245 steps; U8 green
- Server 4: bowl and flask have clock and real floors; no word repeats within 245 clock s at 20x, 60x or 200x; at 60x endure and dizzy show again
- Server 5: 14 forms of junk in proc heal in and out of the world; a saved bowl of 1e9 ml is bounded and her release finishes
- Server 6: gratitude 0.301 with warm; cold samples 315 without, 100 with; the page says she shivers less
- Server 7: do_flask counts the loot (own check green)
- Client 1: through the real HumanModel and chores.js, from the stand cell every named job is worked (lever, lift); still watched from some places 0.3 m off to the side
- Client 2: st.ln 2, 1, 3, 1, 0 through the release; the state sheet shows the lines hanging dark when out; the words match
- Client 3: onFx gone; the flask's effect is sent from the chute over the rack in all four facings; the fall starts once, when fl rises
- Client 4: alone 9 draws of 9, 13784 of 14000 triangles; in a batch 7 draws; largest glow step 0.112
- Client 6: ribs with clawed ends, a seat on one root, lap ribs that mesh over her lap
- Client 7: jammed is plainly different (pale rings at three angles, weight and lever down); a broken machine looks like an unpowered one, which this file cannot change
- Client 8: PERSONA names two lap ribs and free arms, as drawn
- Exactly the seven files, owncheck clean, all package commits signed with the right attribution
- Content: clothed adult, reclined, neutral; lines at the inner elbows only; no gore, nothing sexual, nothing enclosing her, no skull or face

## Tests

| test | result |
|---|---|
| test_hollow_kind --kind orrery | RED 1: U-E, the runner does not count a tray of haem; 200 ok, 1 skipped |
| test_hollow_registry, test_hollow_cantor2 | RED 1 each (kindspec imports life.mind for a live row's feelings, shared code); green on factory-next |
| test_hollow_chores | RED 2, about named service points; green on factory-next |
| test_hollow_panel_kind --kind orrery | RED 3 in both runs: ret, flask, clamp 'never offered'. All three were offered and done in probes on a rested woman; the repairer's patched suite was not re-run |
| test_hollow_panel --unit | RED 1: a timing line on the suite's stand-in tk_ward under load; not rerun timed |
| test_hollow_factory_client --kind orrery | RED 1: HOLD_KINDS; heap 224 B a frame of 256 |
| test_hollow_controls_fuzz --kinds orrery | RED 1: economy._fail does not exist |
| test_hollow_safety --unit | RED 5, as the repairer reported; not run on factory-next by me |
| test_hollow_ground --days | RED 4: bank 0.06 and 0.14; looms 12 and 10 of 37 looks |
| test_hollow_background | RED 9: 7 lines, plus B6 and the suite's own run time, both timing lines under load; not rerun timed, not run on factory-next by me |
| words, lines, check_mind, minds2, panel_math, standins, people, devices, shaders, holds, saves, economy, captive_mind --no-world | green |
| device gallery, --sheets device and --sheets all | all gates pass; both exit 0 |
| check_fit, committed demo states, 7 modes, 3 heights | green |
| check_fit, couch upright | RED: finding 2 |

## Notes

Of the 16 first findings, 13 are fixed, two are fixed only in part (server 1, client 5), and the looms are unchanged and still the coordinator's decision: with this kind live they are staffed at 12 and 10 of 37 looks against 15 wanted. check_fit does not measure the glass rings; measured apart, they touch a 1.92 m woman's head by at most 6 mm (couch upright). proc saved as None still raises in place(); I did not check whether the framework heals that first. The gallery's hollow_flask cell reads 'nothing drawn', as most of its cells do: the fall now follows st.fl, which that cell does not raise. I read the device sheet, the repairer's state sheet, three of the five panel pictures and the fx sheet; the people sheets, the 'all' device sheet and the failing and lock panels were rendered but not read. The state sheet is the repairer's own render. test_hollow_logistics and test_hollow_growth were not re-run; floor2, castes2 and --world are not landed. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d4-orrery-rv2/probes/; pictures: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d4-orrery-rv2.
