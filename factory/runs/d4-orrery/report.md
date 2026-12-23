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

## Acceptance

| check | result |
|---|---|
| test_hollow_kind --kind orrery | RED, 1 line: 168 ok, 1 failed, 2 skipped. U-E does not count haem in a tray. In a scratch copy with the runner's two gaps patched the rate is exactly 0.58 a game hour |
| test_hollow_registry | green |
| test_hollow_panel | green (it tests a stand-in under this kind's key; the real kind was walked with a renamed copy before the last merges) |
| test_hollow_captive_mind --no-world, test_hollow_lines, test_hollow_words, check_mind | green |
| test_hollow_devices, test_hollow_shaders, test_hollow_people --kind, test_hollow_standins, test_hollow_economy, test_hollow_saves, test_hollow_cantor2 | green |
| test_hollow_factory_client --kind orrery | RED, 1 line: HOLD_KINDS (the harness does not import poses_all.js). Heap 224 B a frame, the base's own |
| test_hollow_ground | RED: looms at 12 of 37 looks (harvest) and 10 (archive), 15 wanted, caused by this kind being live; the bank lines are red on the base too |
| test_hollow_minds2 | RED, 1 line: 'no factory kind is live yet' |
| test_hollow_chores | RED, 2 lines about named service points; the nearest hand is 0.330 m from her, 0.3 allowed |
| test_hollow_safety | RED, 6 lines: 3 on the base too, 3 of the suite's own with a live v2 kind (clamp as a release word, st.clue, the 500-key cap); no undeclared or unoffered verb reached the kind |
| test_hollow_controls_fuzz --kinds orrery | RED, 2 lines: S4 on the base too, F-8 wants stand-ins the filter leaves out |
| test_hollow_growth, test_hollow_background, test_hollow_framework2 | RED, same lines as the base; run before the last merges |
| hive_gen, hive_gen2, decks, holds, panel_client, work_devices, body_devices, biomech, econz, route | green, run before the last merges and model changes |
| device gallery | all automatic gates pass (8 draws, 13712 triangles); pictures read; 3 review boxes left open with reasons |
| check_fit | no solid part deeper than 2 cm in her body; RED: a long skirt's cloth lies through the seat, long hair 5.9 cm into the couch back |
| test_hollow_floor2, test_hollow_castes2, the runner's --world | not run: not landed |
| owncheck, signatures, worktree | clean, 7 files; every commit signed; nothing uncommitted |

## Deviations

tilt is the couch's lean and fl counts 0 to 3 flasks. Two extra verbs: warm (care) and unseat (sabotage). The exit for blood loss is 0.14, not the stop's 0.12, so the machine stops itself first. The haem rack is the kind's own tray and a flask is taken off it by the kind, because the shared loot takes haem from the bank. live=True is my judgement although shared suites are red. I once ran the device gallery outside hrun by mistake (into /tmp/hollow_devices_gallery).

## Blocked

Nothing stops a check. For the coordinator to decide: with this kind live the looms are staffed on 11.6 of 37 looks instead of 16.7 (harvest) and 9.1 instead of 13.3 (archive), mean of ten seeds. The allocator owns that balance; if it must not ship so, set live=False until it is tuned.

## Notes

needs.md holds each red with its cause and a proposed fix. The fp/wp28 branch carries content the boundaries rule out; nothing of it was used. Pictures: F/out/d4-orrery/last (final model), states (no power, stopped, jammed, broken), people.
