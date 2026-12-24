# WP-D4.1 `orrery`: report

The Haem Orrery (block 497) is finished in its seven files and set live=True. Every red that is left was traced: most are lines in shared suites that a first live kind or a rack of haem breaks. One is a real effect for the coordinator to decide: with the Orrery live the looms are staffed about 30 % less.

## Commits

- deee6c45 Haem Orrery: its row, its procedure and its panel (WP-D4.1)
- e5a44470 Haem Orrery: what she says and thinks in it, and the panel's answers (WP-D4.1)
- 12a5c36e Haem Orrery: its own checks, and how its rare moments are brought on (WP-D4.1)
- f7c1a44c Haem Orrery: the model, its voice and her pose (WP-D4.1)
- 0179bf93 Haem Orrery: a faint woman faints, an empty couch shows nobody's blood (WP-D4.1)
- 9b11b607 Haem Orrery: its page (WP-D4.1)
- d5040b0c Haem Orrery: the hive's hands work only at its named points (WP-D4.1)
- 3bc9249a Haem Orrery: a flask let go is seen to fall into the petals (WP-D4.1)
- 952ffbd4 Merge factory-next: the shared suites over 47 kinds, stub or live
- d94e114a Haem Orrery: the row names what reads her will and the overload's first step (WP-D4.1)
- 34996c47 Haem Orrery: the machine stops itself before the Cantor has to take her out (WP-D4.1)
- 7c1becb2 Haem Orrery: own check that no haem comes of her while a stop holds (WP-D4.1)
- 6dbd3c3e Haem Orrery: the own check of the measure's stop writes the record itself, not a copy (WP-D4.1)
- 9922945b Haem Orrery: the page says which comes first, the stop or the way out (WP-D4.1)
- b988b024 Merge factory-next: the people suite's repair
- 596bde9f Merge factory-next: the per-kind runner
- 18322ded Haem Orrery: stands dark without power, clears the broadest woman, and a hidden player leaves no name (WP-D4.1)
- 00412f42 Haem Orrery: the cells in the glass lie still when the rings stand, and never jump when they change speed (WP-D4.1)
- a212da00 Merge factory-next: a lock of its own for every place
- ca518b56 Merge factory-next: the runner's world mode, sigils and the kits' repairs
- c6470773 Haem Orrery: a clamped draw keeps her stops, no beat passes them, and the tile tells what her lines do (WP-D4.1)
- c33b3c14 Haem Orrery: a couch that skirts fall round, lines that show st.ln, a counterweight that falls, work points a unit reaches (WP-D4.1)
- 494de81b Haem Orrery: the moving bone's frame allocates nothing (WP-D4.1)

- 8f14b727 Merge factory-next: a live row loads nothing of the game, the blocks under the models are not drawn
- f67ed9f5 Haem Orrery: a racing heart counts after a clamp too, her fight is seen in the rings, an upright couch clears her skirts (WP-D4.1)
- edf2c2ae Haem Orrery: its page tells what the rings, the gauge and the ports show (WP-D4.1)
- 61c43ec0 Haem Orrery: the rate is worked out once a beat (WP-D4.1)
- d230e902 Merge factory-next: the suites' and panels' repairs (WP-D4.1)
- 5c577557 Merge factory-next: the suites' seams (WP-D4.1)
- 20f80052 Haem Orrery: whoever is not drawn costs and makes nothing, and a lost record does not start her measure over (WP-D4.1)
- 6f07eae7 Merge factory-next: the crowd's elbow room (WP-D4.1)

## Acceptance

After repair round 2, on 6f07eae7.

| check | result |
|---|---|
| test_hollow_kind --kind orrery | RED, 7 lines: 228 ok, 1 skipped. U-E is green now (haem 0.58, salt 0.01). Red: U5 (rounding residue of the bank against 0 made) and six U-S lines at three stops. With the stop held where the machine reads her, every U-S line is green (probes/us2.py) |
| test_hollow_kind --kind orrery --world | green: 17 ok, a real session (first time it could run) |
| own checks, mutations | green; each repair undone turns its own check red (latch, rings, gauge, out point, eco_units, lost record) |
| check_fit, tilt 0 / 0.4 / 1 x cw 0 / 1, five modes, 3 heights | green: body, skirts, soles, and every ring 12 cm and more from her. Run with a scratch copy of the tool that takes the states and measures the rings; before the last server commits, no client file changed since |
| registry, cantor2, panel, panel_kind, factory_client, controls_fuzz, safety, chores, economy, words, lines, check_mind, devices, shaders, people, standins, minds2, framework2, kept, nopreg, logistics, captive_mind --no-world | green |
| test_hollow_panel_math, test_hollow_background, test_hollow_holds, test_hollow_saves | green on the rerun; one line red each in the full run under load (two of them the suites' own run time) |
| test_hollow_growth | RED, 1 line in the last run: its own run time, 312 s of 240 allowed, under load; green in the run before (12:43, 241 s in all); not rerun |
| test_hollow_ground --days | RED, 7 lines; factory-next beside it 6. Same kinds of lines, but the lowest bank is lower with this kind live: archive 0.05 against 0.50, harvest 0.45 against 0.6 or more, labor 0.35 against 0.57 (one seed). Looms 4 and 0 of 37 against 5 and 0 |
| device gallery, --sheets device and all | both exit 0, no bad cell: 9 draws of 9, 13994 triangles of 14000, far 4 draws; device sheet, state sheet and first panel picture read |
| owncheck, signatures, worktree | clean, 7 files; every commit signed; nothing uncommitted |

## Deviations

tilt is the couch's lean and fl counts 0 to 3 flasks. Two extra verbs: warm (care) and unseat (sabotage). The exit for blood loss is 0.14, not the stop's 0.12, so the machine stops itself first. The haem rack is the kind's own tray and a flask is taken off it by the kind, because the shared loot takes haem from the bank. live=True is my judgement although shared suites are red. I once ran the device gallery outside hrun by mistake (into /tmp/hollow_devices_gallery). In the repair: tile.st gained `ln` (the two lines). The Wright's gallery cell is pictured beside the point, not at the stand cell; the stand cell was proved by numbers. The gallery was once more started outside hrun by mistake and stopped at once.
The server, mind and heavy suites ran on c33b3c14; the last commit 494de81b touches only kind_orrery.js, after which factory_client, devices, shaders, holds, check_fit, both galleries and the timed background run were repeated.

## Blocked

Nothing stops a check. For the coordinator: the power banks in ground --days run lower with this kind live, most in the archive hive (0.05 against 0.50, one seed); cause not traced.

## Repair round 2

- (1) Boundary, a racing heart after a clamp: real. The count itself holds the latch down to 122, no longer the waiting. The verifier's twin
- (135 for 5 s, then 126) now ends alike, clamped or not: stop 'hr', bowl 0. Own check; red with the old latch.
- (2) An upright couch cut skirts and a tall woman's hand: real. Hinge and neck moved clear, the lap ribs rise to her lap. check_fit green at tilt 0, 0.4 and 1 with the counterweight on and off its mark. The tool prints 5 to 11 cm between her back and the pad; in the side picture her hair lies there.
- (3) Her fight was not shown: real. Ring speed, hum and Draw gauge follow the draw of the moment: x 0.70 for all three at full tense. What is still to come stays at the unhindered rate. Own check; red without.
- (4) In and out points, salt port, vanishing flask: real. out over the calyx, in at a cup of bone with salt behind it, a taken flask is lifted up and out over 0.6 s.
- (5) The main coordinator's look: every ring now keeps 12 cm from the tallest head and hair, measured; her blood is drawn from the right arm over her head into the bowl, back into the left, and on to the chute.
- (6) Found by the newer runner after merging, in no verdict: the ledger went on counting a clamped, stopped or waiting woman
- (salt, heat, haem). Kind.eco_units answers now. And a machine record lost from a save started her 290 ml over; her own hold is read back. Both have own checks.
- (7) The verifier's open question, proc saved as None: it heals, own check. The six U-S lines left: the runner sets loss 0.12, consciousness 0.59 or pulse 131 once, her body's own step mends that within the second
- (0.1196, 0.64, 107), so the machine never reads a stop. Not bent, and no GOES_ON claimed, because it does not go on. Proposed fix in needs.md.

An earlier agent made the commits up to 61c43ec0; I reviewed them, merged factory-next three times (the last at 90af7d5a) and added 20f80052. live stays True with shared suites red. The runner's U-S lines were proved with a scratch probe, not in the runner itself. The flask rack stays the kind's own.

## Repair of the first verdict

- Server 1, a clamped draw kept no stop: real. halt() records the reason for a clamped draw too, so the bowl runs home. The verifier's p9 twins are now equal; own checks go red with the old halt().
- Server 2, loss past the stop at 200x: real. One function take() bounds the draw and the bowl by the room left under 0.12. Peak 0.1200 for 44, 50 and 57 kg (was 0.1565, 0.1377, 0.1208); red again without the bound.
- Server 3, rings still in the first beat: real. show() gets the step. U8 green.
- Server 4, no real-time floor on events: real. bowl, flask, home and brake have one; at 60x the modes dizzy, cold and endure show again.
- Server 5, junk in the record: real. sound() and place() heal rows and clamp numbers; the verifier's p4 cases run on.
- Server 6, warm promised too much: real. The gratitude now shows, and the page says what it does: she shivers less.
- Server 7, a taken flask missing from the loot count: real. do_flask counts it.
- Server 8, looms emptier: confirmed again, 12 and 10 of 37 looks. Left for the coordinator; the row was not bent.
- Client 1, hands out of reach: real. The counterweight's lever comes round to her left front, the calyx to her right front; all points within an arm of the stand cell, held by an own check.
- Client 2, lines never left her elbows: real. st.ln carries 0 out, 1 still, 2 drawing, 3 running home, and the two lines are drawn from it.
- Client 3, the flask's effect in the wrong place and a second fall: real. The effect is sent from the rack; onFx is gone.
- Client 4, 10 draws alone: real. Footrest, lap ribs, counterweight and lever are one skinned mesh: 9 draws.
- Client 5, skirts cut: real. A seat on one root in a rib cradle, arm rests outside her; check_fit green.
- Client 6, a cheap couch, bands that hold nothing: real. Ribs with clawed ends throughout; the lap ribs mesh over her lap at her own height.
- Client 7, states alike: real for stopped against jammed. The weight slides down the spine, the lever falls, the rings sag by three different angles and stand pale. A broken machine still looks like an unpowered one by day: the manager freezes it and calls no frame, so this file cannot show more.
- Client 8, bands the text named and nobody drew: real. PERSONA corrected.

## Notes

needs.md holds each red with its cause and a proposed fix. The fp/wp28 branch carries content the boundaries rule out; nothing of it was used. Pictures of the repaired model: F/out/d4-orrery/r1 (device, all, states).
