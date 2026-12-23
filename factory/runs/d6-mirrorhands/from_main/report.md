# WP-D6.5 mirrorhands: report

Mirror Hands is built in its seven files, live, and merged up to factory-next edca05be. Glass sleeves copy a woman's trade into the hive's library; a reel fills in two true hours, a Wright cranks the spool into the looms, and a pattern she spoiled on purpose can jam a loom hours later. The per-kind runner passes with 134 ok, 0 failed, 2 skipped, and the fit, pose, mind, client and one-panel gates pass. Four shared suites still fail: registry and cantor2 because the framework loads extra modules for any live kind with mind events, controls_fuzz on a missing function, and economy and cantor2 on time limits.

## Commits

- 0746d37e281b689eefa7182abddfea4479a2a9c9 Merge factory-next into fp/d6-mirrorhands: the runner's second half, one kind's panel on its own, the suites over live kinds
- da9a2fb93e57fc9abf5bba9fa1954b207d3d018b Mirror Hands: the machine keeps out of her body at every size, and a spared woman carries no load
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

- **test_hollow_kind --kind mirrorhands (runner 7adb5dd0)**: pass: 134 ok, 0 failed, 2 skipped (U5: no effect of its own; U-C: chores.py is not in the game yet). --world does not exist yet
- **test_hollow_panel_kind --kind mirrorhands**: pass, every control pressed in the browser code
- **minds2, panel, devices, lines, words, captive_mind --no-world, people --no-browser, shaders**: pass
- **factory_client (timed lane)**: pass
- **registry**: 1 FAIL, not on factory-next: kindspec._event imports life.mind for any live row with events
- **cantor2**: 4 FAIL: the same import in its purity check, and three time limits that factory-next also misses
- **controls_fuzz**: 1 FAIL, same on factory-next: section S4 calls economy._fail, which does not exist
- **economy**: 1 FAIL, same on factory-next: its 3 s runtime limit (3.62 s in the timed lane; factory-next 4.22 s under load)
- **devkit check_fit, 8 modes, 3 heights**: pass: nothing deeper than 2 cm in her body, nothing through a skirt, soles within 4.5 cm. It failed all three before I rebuilt the stool, footrest and sleeves
- **devkit check_pose, check_mind**: pass
- **devkit client check**: pass: 7 draws, 13,546 triangles, 0 bytes a frame, at rest and dark when switched off or without power
- **devices gallery**: no gate failure; final sheet read. The grey anchor block shows at the seat
- **people gallery, holds**: ran clean; the four mirrorhands rows read: seated, neutral, dressed
- **owncheck**: CLEAN, 7 files; worktree clean; every commit signed

Command form, from the worktree root: `F/plan/bin/hrun d6-mirrorhands <lane> <timeout> tests/test_hollow_<suite>.py`. registry, cantor2, controls_fuzz and economy were also run on a bare export of factory-next edca05be.

## check_fit

`check_fit.py mirrorhands --modes work,defiant:0.08:0.05,slump:0:0.55,watch,despair:0:1,panic:0.6,struggle:1,endure`

```
ok   the kind builds and runs, the pose is registered (no errors)
     141795 points of the machine within her reach, 1152 moments; seat at (0.00, 0.64, -0.08)
ok   no solid part of the machine deeper than 20 mm inside her body
     touching her (allowed): bone | shin+foot (stood on) 4.6 cm; bone (instanced) | hair 3.5 cm; glassF (moving) | hair 2.9 cm; filament (instanced) | hand (holds on) 2.4 cm; glassF (moving) | hand (holds on) 2.3 cm; filament (instanced) | hair 2.2 cm; bone (instanced) | thigh 2.0 cm; att:sinew (moving) | forearm 1.8 cm; bone (instanced) | hand (holds on) 1.5 cm; bone (instanced) | head 1.4 cm
ok   nothing stands through her skirt's cloth

what she rests on (calm; m from the hand, the back, the soles to the nearest solid thing; aim for < 0.02, soles too):
  1.50 m, state 1   hand L 0.000 filament (instanced) hand R 0.000 filament (instanced) back 0.117 chitin             soles 0.04 / 0.04 over bone
  1.50 m, state 2   hand L 0.199 bone (instanced)   hand R 0.199 bone (instanced)   back 0.117 chitin             soles 0.04 / 0.04 over bone
  1.67 m, state 1   hand L 0.000 filament (instanced) hand R 0.000 filament (instanced) back 0.122 chitin             soles 0.02 / 0.01 over bone
  1.67 m, state 2   hand L 0.182 bone (instanced)   hand R 0.183 bone (instanced)   back 0.122 chitin             soles 0.02 / 0.01 over bone
  1.92 m, state 1   hand L 0.000 glassF (moving)    hand R 0.000 glassF (moving)    back 0.130 chitin             soles -0.02 / -0.03 over bone
  1.92 m, state 2   hand L 0.157 bone (instanced)   hand R 0.158 bone (instanced)   back 0.130 chitin             soles -0.02 / -0.03 over bone
ok   both soles within 4.5 cm of what carries them at every height

0 failure(s)
```

## Pictures read

- out/d6-mirrorhands/final3/mirrorhands.png, the last look
- out/d6-mirrorhands/b4 and b5: from behind, from the front and close from her side, without the anchor block
- out/d6-mirrorhands/people_final2/hollow_holds.png, the four mirrorhands rows
- out/d6-mirrorhands/final/panel_*.png and out/d6-mirrorhands/tabs (Held, Machine, Tamper at full length), before the last changes to the panel's values
- out/d6-mirrorhands/v7/rows_mirrorhands.png, before the stool was rebuilt

## Faults found and fixed after the machine first looked finished

- the seat stood in short women's shins, ribs through long skirts, round sleeves through square forearms, her feet in the footrest
- a fright dragged her arms, and the sleeves with them, into her chest
- the sleeves were drawn mirrored
- switched off, it went on following her with every thread lit
- while the floor eased her the panel said her load was at the limit
- the panel claimed a gain for the gut's recipe that nothing gives
- `collect` stored its goods itself, which the castes' code reads as not done
- the row did not name the panel engine's own verbs, which failed the registry's dump check
- every other chore prodded with a wand: it tends now
- numbers boxed in frame(): 82 to 0 bytes a frame

## Deviations

Seat at (0, 0.64, -0.08) instead of (0, 0.48, 0.1), above the anchor block, which is solid to 0.625. Exertion 0.08 instead of 0.12, which reached deadly heat in one huge step. Budget 9 draws and 14k triangles near instead of 6 and 6k. Glass is drawn only near. The sleeves cover her hands and the lower part of her forearms, not the whole forearm, because longer ones cut into her upper arms. Warmth stays with the sleeves when the woman is changed. The panel shows no gain for the Palate, because nothing reads the cooking knowledge yet. The fine plate at 0.1 x crafting has no rule in the economy.

## Notes

Until the framework stops drawing the anchor block, a grey slab shows at the seat; I viewed the stool without it in a scratch copy. By mistake I once ran the Mending Arbour builder's commit script, which had replaced mine in the shared scratch folder; git refused it and their branch is unchanged. Not checked: a real session, the spool's icon in the game, the sleeve-glow dial and the Hive and Looks tabs as pictures. The panel pictures I read predate the last changes to its values. needs.md has the details.
