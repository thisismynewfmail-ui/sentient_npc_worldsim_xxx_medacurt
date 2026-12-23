# WP-D6.5 mirrorhands: report

Mirror Hands is built in its seven files, live, and merged up to factory-next 46b0af4b. Glass sleeves copy a woman's trade into the hive's library; a reel fills in two true hours, a Wright cranks the spool into the looms, and a pattern she spoiled on purpose can jam a loom hours later. The per-kind runner passes: 127 ok, 0 failed, 3 skipped. Three suites still fail one check each that is not a fault in this kind: registry and minds2 do not allow for a live kind, and controls_fuzz calls a function that does not exist. The economy and cantor2 suites also fail, and one kit check fails on a glow the framework owns.

## Commits

- 926444bb9454ebb6b8091b862279319b84bfc45d Merge factory-next into fp/d6-mirrorhands: one lock a place, the player's pick reaches the effect
- 6080a87757ab6d14de9549eac8f5eda125eed652 Mirror Hands: switched off, it lets her hands be and its lights go down
- 28293525e559feb1193d72985b2421293a7ec1af Merge factory-next into fp/d6-mirrorhands: the per-kind runner
- 84c0c4104ff51c6577f121f82c753f6989d03c89 Merge factory-next into fp/d6-mirrorhands: a machine at rest is a place, the Cantor's gates out of the world
- 3cb08b7962b444231778b77d6764ddbf317b1d68 Merge factory-next into fp/d6-mirrorhands: the word scan by word beginnings, the items' drawings
- d5bbe7009740b80e14afd686fc328ac886c10901 Merge factory-next into fp/d6-mirrorhands: the people suite follows imports for effect
- 9d69835acc3284415df2fd4e6b2ad456e770f8da Mirror Hands: goes live, with its page; the panel claims only what the hive really gains
- d9fc1d6a07f99f1ad6df8a731715a702aa70eab7 Mirror Hands: nothing boxed in a frame, and warmed glass stays warm for the next woman
- 72140865c4809f6ef1afa0ddfb9c249aebdaf743 Mirror Hands: its own checks, every link of the chain and every act of the player
- 197730fd17572bcfe0447d45adb773ccd66d9738 Mirror Hands: the machine and her pose
- e01d9e63703caf4d6d93fac5cdf54896e67bcd5f Mirror Hands: the row, the machine's rules and the words (WP-D6.5, not live yet)

## Acceptance

- **test_hollow_kind --kind mirrorhands**: pass: 127 ok, 0 failed, 3 skipped (U5 no effect of its own; U-C and G4 wait for code not in the game). --world is described in the runner's help but not built yet, so the real session was not run
- **lines, words, devices, captive_mind --no-world**: pass on the final merge
- **people --no-browser, shaders (browser)**: pass at 6080a877, before the last merge, which changed only server and test files
- **factory_client**: pass in the timed lane on the final merge. Earlier loaded runs missed the 0.05 ms frame limit, for older kinds only
- **panel**: pass in the timed lane on the final merge; under load the first run missed the 0.3 ms values limit on another kind (orrery, 0.383 ms)
- **registry**: 1 FAIL, caused by a kind being live: the dump comparison. panel.py adds framework verbs to a live kind's row and the dump tool loads no kinds. Passes on factory-next (checked at d6a9bea)
- **minds2**: 1 FAIL, caused by a kind being live: the suite expects that none is
- **controls_fuzz**: 1 FAIL, same on factory-next: it calls economy._fail, which does not exist
- **economy**: 1 FAIL: its 3 s runtime limit (4.85 s; not re-run after the last two merges). factory-next also missed it (3.69 s)
- **cantor2**: 5 FAIL at the merge of c838d9c7, the same five on factory-next at 1418ad42: two rule checks, two decision times, the runtime. Not re-run after 46b0af4b changed that suite
- **devkit panel gate, 20 walks, timed**: pass on the final merge. Whether it reaches the spool varies: two earlier runs said never offered
- **devkit client check**: 1 FAIL: switched off, the shared body glow stays lit. The framework writes it, and the kit's own demo, the loom, cradle and dynamo fail the same check. This kind's own parts rest and dim. Otherwise 7 draws, 13,466 triangles, 0 bytes a frame
- **devices gallery**: no gate failure at 6080a877; device sheet read. Panels and row read in the renders just before it
- **people gallery, holds**: console clean; the four mirrorhands rows read: seated, neutral, dressed. Rendered before the later merges
- **owncheck**: CLEAN, 7 files; worktree clean; every commit signed

Command form, from the worktree root: `F/plan/bin/hrun d6-mirrorhands <lane> <timeout> tests/test_hollow_<suite>.py`. Failing suites were also run on a bare export of factory-next.

## Pictures read

- out/d6-mirrorhands/final2/mirrorhands.png (the last look)
- out/d6-mirrorhands/final/mirrorhands.png, panel_mirrorhands.png, _failing, _empty, _seq
- out/d6-mirrorhands/v7/rows_mirrorhands.png; an earlier custom view from the front and her left
- out/d6-mirrorhands/tabs: Held, Machine and Tamper at full length (before the Palate row was removed)
- out/d6-mirrorhands/people_final/hollow_holds.png, the four mirrorhands rows

## Faults the pictures and suites found, fixed

- `Color.lerp`, `_raise`, `glowStep` and `c01` boxed numbers in frame(): 82 to 0 bytes a frame
- a woman just set in read as resting, so the sleeves stood off her arms: she now reads as followed
- 24 filaments and long trade names overlapped on the panel: 12 and one-word names
- the panel claimed a gain for the gut's recipe that nothing gives: removed
- warmth was lost on seating, so an unrelated act raised her projected strain: kept
- a stopped machine went on following her with every thread lit: it rests and dims now

## Deviations

Seat at (0, 0.64, -0.08) instead of (0, 0.48, 0.1), because the anchor block is solid to 0.625. Exertion 0.08 instead of 0.12, which reached deadly heat in one huge step. Budget 9 draws and 14k triangles near instead of 6 and 6k. Glass is drawn only near. Warmth stays with the sleeves when the woman is changed. The panel shows no gain for the Palate, because nothing reads the cooking knowledge yet. The fine plate at 0.1 x crafting has no rule in the economy.

## Notes

needs.md lists the faults in others' files. Two will hit every kind: the registry dump check once a kind is live, and the body glow that ignores the off switch. Not checked: the spool's icon (a magenta stand-in in the gallery panel; its drawing has since landed) and the Hive and Looks tabs as pictures.
