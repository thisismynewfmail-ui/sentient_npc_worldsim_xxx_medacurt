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

## Acceptance

After the repair. factory-next (edca05be) was run beside it for registry, cantor2, holds, chores, safety, background, ground, logistics and growth.

| check | result |
|---|---|
| test_hollow_kind --kind orrery | RED, 1 line: 200 ok, 1 failed, 1 skipped. U-E: the runner leaves a tray of haem out; with its two gaps patched in a scratch copy the rate is 0.58 exact |
| test_hollow_kind --world | not run: the runner has no such option |
| test_hollow_registry, test_hollow_cantor2 | RED, 1 line each, green on factory-next: kindspec imports life.mind once a live row names a feeling (shared code, needs.md) |
| test_hollow_panel, panel_math, captive_mind --no-world, lines, words, check_mind, devices, shaders, people, standins, economy, saves, minds2, framework2 | green |
| test_hollow_panel_kind --kind orrery | RED, 3 lines 'never offered': the suite's tired woman, empty rack and early override; offered and answered in a scratch copy with a rested one and a full rack |
| test_hollow_factory_client --kind orrery | RED, 1 line: HOLD_KINDS (the harness does not import poses_all.js). Heap 224 B a frame of 256 |
| test_hollow_holds | green on the rerun and on factory-next; one line red in the first run ('prised off', the crown: not this kind) |
| test_hollow_chores | RED, 2 lines about named service points; green on factory-next (no named point there) |
| test_hollow_controls_fuzz --kinds orrery, seed 90210 | RED, 1 line: S4, economy._fail does not exist (not this kind) |
| test_hollow_safety --unit | RED, 5 lines: 2 on factory-next too, 3 the suite's pins against a live v2 kind |
| test_hollow_background | RED, 7 lines, the same 7 on factory-next; its B6 timing line, red once under load, is green on the timed rerun |
| test_hollow_ground --days | RED, 4 lines: 2 bank lines on factory-next too; looms at 12 (harvest) and 10 (archive) of 37 looks, 15 wanted, caused by this kind being live |
| test_hollow_growth, test_hollow_logistics | RED, no line that factory-next does not show |
| device gallery --sheets device | all gates pass, alone: 9 draws of 9, 13784 triangles of 14000, far 4 draws, glow step 0.112 |
| device gallery --sheets all | all gates pass: 7 draws in a shared batch |
| check_fit, 7 modes, 3 heights | green: body, skirt cloth and soles (was red on 8 skirt rows); loose hair up to 5.9 cm into the back pad, inside the tool's allowance |
| work points through the real chores.js from the stand cell | rebalance, unjam, restart: lever; collect, flask: lift (all were watch) |
| owncheck, signatures, worktree | clean, 7 files; every commit signed; nothing uncommitted |

## Deviations

tilt is the couch's lean and fl counts 0 to 3 flasks. Two extra verbs: warm (care) and unseat (sabotage). The exit for blood loss is 0.14, not the stop's 0.12, so the machine stops itself first. The haem rack is the kind's own tray and a flask is taken off it by the kind, because the shared loot takes haem from the bank. live=True is my judgement although shared suites are red. I once ran the device gallery outside hrun by mistake (into /tmp/hollow_devices_gallery). In the repair: tile.st gained `ln` (the two lines). The Wright's gallery cell is pictured beside the point, not at the stand cell; the stand cell was proved by numbers. The gallery was once more started outside hrun by mistake and stopped at once.
The server, mind and heavy suites ran on c33b3c14; the last commit 494de81b touches only kind_orrery.js, after which factory_client, devices, shaders, holds, check_fit, both galleries and the timed background run were repeated.

## Blocked

Nothing stops a check. For the coordinator to decide: with this kind live the looms are staffed on 11.6 of 37 looks instead of 16.7 (harvest) and 9.1 instead of 13.3 (archive), mean of ten seeds. The allocator owns that balance; if it must not ship so, set live=False until it is tuned.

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
