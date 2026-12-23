# WP-D6.5 mirrorhands: report

Mirror Hands is complete in its seven files and live. Glass sleeves copy a woman's trade into the hive's library; a reel fills in two true hours, a Wright cranks the spool into the looms, and a pattern she spoiled on purpose makes a loom jam hours later. It draws 7 calls and 13,466 triangles near, 2 calls far, and allocates nothing per frame. Its own runner passes 67 checks with one skipped. Four suites still fail because they expect no live factory kind or call a missing function, and two fail on running time.

## Commits

- d5bbe7009740b80e14afd686fc328ac886c10901 Merge factory-next into fp/d6-mirrorhands: the people suite follows imports for effect
- 9d69835acc3284415df2fd4e6b2ad456e770f8da Mirror Hands: goes live, with its page; the panel claims only what the hive really gains
- d9fc1d6a07f99f1ad6df8a731715a702aa70eab7 Mirror Hands: nothing boxed in a frame, and warmed glass stays warm for the next woman
- 72140865c4809f6ef1afa0ddfb9c249aebdaf743 Mirror Hands: its own checks, every link of the chain and every act of the player
- 197730fd17572bcfe0447d45adb773ccd66d9738 Mirror Hands: the machine and her pose
- e01d9e63703caf4d6d93fac5cdf54896e67bcd5f Mirror Hands: the row, the machine's rules and the words (WP-D6.5, not live yet)

## Acceptance

- **test_hollow_kind --kind mirrorhands**: pass: 67 ok, 0 failed, 1 skipped (G4 takeable). Run in a scratch copy with the runner from fp/wp31r, which is not on factory-next; only the runner's first half exists, so its world and client units were not run
- **lines, words, people --no-browser, devices**: pass, on the final merge
- **panel, captive_mind --no-world, shaders (browser)**: pass at 9d69835; not re-run after the last merge, which changed only tests
- **registry**: 1 FAIL, not on factory-next: the dump comparison. panel.py adds the framework's overload and hive verbs to a live kind's row, and the dump tool loads no kinds
- **factory_client**: 1 FAIL on the final merge, not on factory-next: N-5b expects 40 cases and gets 44 with a live kind; nothing moved, no error. In the run at 9d69835 the heap was 224 B a frame of 256, my file 0. That run and its timed rerun also missed the 0.05 ms frame limit, for older kinds; the final run passed it
- **minds2**: 1 FAIL at 9d69835, not on factory-next: expects that no factory kind is live yet
- **controls_fuzz**: 1 FAIL, same on factory-next: the suite calls economy._fail, which does not exist. All mirrorhands walks passed in an earlier run
- **economy**: 1 FAIL: its 3 s runtime limit (4.45 s; 6.76 s in the timed rerun). factory-next also fails it (3.69 s)
- **cantor2**: 3 FAIL, same three on factory-next: two decision times over 3 ms and the 3 s runtime. Fastest rounds equal (3.47 and 3.50 ms), medians higher on mine (6.7 against 4.2 ms) under load
- **devkit client check**: pass: 7 draws, 13,466 triangles, 0 bytes a frame
- **devkit panel gate**: the last 20-walk run failed only the 0.3 ms values limit (0.336 ms); two timed runs gave 0.19 and 0.20 ms. One of those 5-walk runs reported the spool never offered, which 20 walks do offer. The Palate row was removed after these runs
- **devices gallery**: no gate failure, no browser error; the device sheet, panels and row read
- **people gallery, holds**: console clean; the four mirrorhands rows read: seated, neutral, dressed
- **owncheck**: CLEAN, 7 files (before the last merge)

Command form, from the worktree root: `F/plan/bin/hrun d6-mirrorhands <lane> <timeout> tests/test_hollow_<suite>.py`. Failing suites were also run on a bare export of factory-next.

## Pictures read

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

## Deviations

Seat at (0, 0.64, -0.08) instead of (0, 0.48, 0.1): the anchor block is solid to 0.625. Exertion 0.08 instead of 0.12, which reached deadly heat in one huge step. Budget 9 draws and 14k triangles near instead of 6 and 6k. Glass is drawn only near. Warmth stays with the sleeves when a woman is changed. The Palate gain is not shown on the panel, because nothing reads the cooking knowledge. The fine plate at 0.1 x crafting has no rule in the economy.

## Notes

needs.md lists the faults in others' files; the first is the registry dump check, which will fail for any live panel v2 kind. The kind runner should be run again once it lands on factory-next, with its world and client units. The spool's icon drew as a magenta stand-in in the gallery panel and was not checked in the game. The Hive and Looks tabs were checked by the panel gate but not read as pictures.
