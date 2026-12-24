# WP-D2.1 Twin Yoke: report after repair round 2

Both findings of the re-verdict were real and are fixed. Her knees stay inside a long skirt at all three heights, and the wear forecast under an eased bias now has a check that catches its loss. A narrow robe can still show up to 1 cm of knee, and tall boots show through long skirts: that comes from the shared skirt code in person.js, and a tested one-line fix is routed in needs.md 26. Two suites are still red (ground and cantor2); both are explained below.

## Acceptance (final head ddc66c88)
- **test_hollow_kind --kind yoke**: PASS (U-E water and heat are green with the newest runner)
- **test_hollow_kind --kind yoke --world**: PASS: 17 ok, a real session (first time this could be run)
- **test_hollow_kind --live**: PASS
- **panel_kind, panel, controls_fuzz, minds2 (--kind yoke), captive_mind --no-world**: PASS
- **lines, words, devices, shaders, standins, registry, chores, economy, safety, nopreg, kept, seams, background, hive_gen, hive_gen2**: PASS
- **test_hollow_people --kind yoke (browser), test_hollow_factory_client (all kinds)**: PASS. factory_client with --kind crashes on factory-next too (needs.md 27)
- **Client check (run.py), check_mind, check_fit at both places, check_pose**: PASS. check_pose ran before the second merge; pose_yoke.js has not changed since
- **test_hollow_cantor2 --kind yoke**: RED: 2. defy_with is wave order (no gentler rest kind is live yet). The A12 timing is 3.04 ms against 3.0 in the timed lane; factory-next gives 3.29
- **test_hollow_ground**: RED: 5 lines; factory-next has 6, but not the same ones. With the Yoke live the medium harvest hive's lowest bank is 0.44 (it passes without the Yoke) and the archive hive's 0.26 (0.50 without). Cause not traced (needs.md 28)
- **Mutations**: Bias taken out of the wear time: 'one step and 400: her strain' turns red. Awake test taken out of the drink's offer: 'the offer itself asks' turns red. Unmutated: green
- **Pictures**: Read: the verifier's c8 sheet again (long skirt, 3 heights, 4 states), the device sheet on the final model, the holds sheet, panel sheets main, failing and seq. Not read: fx, together, the empty panel, stand-ins
- **Ownership, signatures, worktree**: CLEAN (7 files); all commits carry a signature; worktree clean
- **test_hollow_floor2, test_hollow_castes2, balance**: NOT RUN this round: not in factory-next

## Deviations
1. The verifier proposed a limit of 0.107; the deepest stroke is 0.080 of her leg (ordinary 0.068, let off 0.048) and the beam swings 0.006 rad, because at 0.107 robes and stockings still showed. The stroke is therefore smaller again, about 7 cm at each end; it can grow back once needs.md 26 is in. 2. No `in`/`out` points for the loading arm: the Yoke has no tray, its cisterns are lidded and caged, and its water leaves by the main through the floor. 3. As before: the beam moves in a dark hall (needs_power False), for the coordinator to confirm.

## Blocked
Nothing stops the branch. For others: needs.md 26 (shared skirt), 27 (suite crash), 28 (deck banks), and the coordinator's word on the beam in the dark.

## Findings
FINDING 1 (knees through the skirt): real. Skin pixels in the skirt, carrying / hanging: 30/31 before at 1.92 m, 1/3 now; 8/11 before at 1.67 m, 1/1 now; the 8 left at 1.50 m hanging lie in one row at the waistband, and the sheet shows no knee. Measured over 60 garments, the leg still stands before the cloth in some, by up to 1 cm of skin and 3 cm of boot in robes: Skirt.update leaves out the knee's lower front corner. With the one-line fix in a scratch copy none of the 60 shows anything, even at 0.107.
FINDING 2 (no check for the eased bias in one long step): real. tests/kinds/yoke.py now compares one step with 400 for strain and water, within 1 %; the mutant fails on strain.
THE VERIFIER'S SIDE NOTES: the drink's offer now has its own check; the false comment 'one tooth a stroke' is gone. Dim seams of light at 45-60 m: left, the far model's 4 draws are used up.
ALSO: the page now names the clearer sign of who carries (the other hangs her head), since the knees differ less. LESSON 139 (a shader's speed summed up): already done in this kind.
The work was begun by a stopped agent (the first two commits after the merge); I reviewed it, kept it, and re-ran its proofs. factory-next gained one commit (90af7d5a, society.py) after my last merge; it is not in the branch.

## Commits of this round
- 07bfefd2150962aeb3b2d419f8e708e71a0e9c72
- 16447e7ced1cb387c59efcf215893be0f81b901c
- a11726415e9f28c59317289dfa73fb9303cde856
- 76b76316b10b424c5fca4c6fdf2c636ba3345197
- f28b1425e0455b74f17b1439c676fb476e22818a
- ddc66c88c286aa7b47de16cc485c06599659f63c

# After repair round 1 (kept for the record; superseded above)
# WP-D2.1 Twin Yoke: report after the repair round

Every finding of the two verdicts was checked: all but one are fixed, and night legibility between about 45 and 60 m is only partly cured. The repair also found four faults no verdict had named; the worst laid the west bar on a woman standing alone at the east end. Not all suites are green: 7 suites and the client check still exit 1, for causes outside this package or, in the client check, by design.

## Acceptance (final head ffb0c291)
- **test_hollow_kind --kind yoke**: RED: 142 ok, 2 failed, 2 skipped. U-E water and heat: the runner's fault (needs.md 21). It measures exactly 8.000 and 0.08 in the first hour; with the proposed two-line fix U-E is green. My own section (OWN) is all green; the pre-repair code failed 13 of its checks.
- **test_hollow_panel_kind --kind yoke**: PASS
- **test_hollow_lines, words, minds2 --kind yoke, captive_mind --no-world, factory_client, people (browser included), standins, devices, shaders, economy**: PASS, each on the final head
- **test_hollow_floor2 --kind yoke**: PASS, in a scratch merge with wip/wp28-b2 and fp/wp23
- **test_hollow_castes2 --kind yoke --unit**: PASS, in a scratch merge with fp/wp28-b2 and fp/wp23
- **test_hollow_controls_fuzz --kind yoke**: RED: 1. S4 needs economy._fail, which does not exist on factory-next either. The yoke's own 60 walks are green.
- **test_hollow_registry**: RED: 1, shared: kindspec._event imports life.mind for any live row with events.
- **test_hollow_cantor2 --kind yoke**: RED: 2. defy_with is wave order (proved by the verifier); the purity check is the same shared import as in registry.
- **test_hollow_chores**: RED: 1, trips on any live kind with service points (needs.md 11).
- **test_hollow_ground**: RED: 2, the failures already on record for factory-next 46b0af4; the base was not re-run this round.
- **test_hollow_safety**: RED: 5, not in the package's list, run this round. 3 are also red on factory-next. The other 2 come from the test (needs.md 23, 24). It also showed two real faults of this kind, both fixed.
- **Client check (run.py --kind yoke)**: RED: 1, 'at rest without power': by design (the row draws no power). Everything else ok: 14 of 14 draws, 29,998 of 30,000 triangles, far 4 draws, light step 0.200, and the allocation check passes (it failed at 17.1 bytes a frame before).
- **check_pose, check_fit**: PASS: 0 failures; check_fit in both places (it was red: 5.4 cm in one place, 14.8 cm in the other). check_mind: 0 failures, 2 notes.
- **Pictures**: Read: the device sheet, my own state, height, spurt, cistern and Look cells, broken, robbed socket, latch sign, 45 m and 60 m. Not read this round: the panel sheets.
- **Ownership, signatures, worktree**: CLEAN (7 files); every commit signed; worktree clean

## Deviations
1. The verifier asked for a swing of 0.014 rad and knees at 0.6 rad. At that depth her knees came through the front of a long skirt, so the beam swings 0.0085 rad and she bends to about 0.5 rad at most. The two travels now match closely and the rest is slack in the cords, but the stroke is smaller than asked. 2. New state key `cell` (the robbed socket) in the row, the model, the tests and the page. 3. The beam still moves without hive power (row: needs_power False); coordinator to confirm. 4. Triangles stand at 29,998 of 30,000: nothing more can be added without taking something away.

## Blocked
Nothing stops the branch. For others: the runner and suite faults in needs.md 21-25, and the coordinator's word on the beam in the dark.

## Findings
SERVER VERDICT (fixed in d5c0cfb8, proved by the new checks in tests/kinds/yoke.py and by re-running the verifier's probes):
- Fainted woman, water for a woman who cannot swallow, sessions ending apart, eased bias near and far, far energy shown wrong, 'eased' misread as 'worn', broken forearms, the drinking curve, junk in a save: all real, all fixed.
- U-E water and heat: not the kind's fault. The runner looks for v*units (16) where its own whole-machine rule means 8.
CLIENT VERDICT:
1 thought naming a child: replaced (d5c0cfb8).
2 cords 2 cm under the claw: fixed; they come out of a knot at its tip.
3 cords stretching 23 cm: fixed; beam and shoulders travel alike, slack hangs in a bow (see deviations).
4 Cistern glow: fixed; all water takes the colour, 'Deep' is plainly another blue; pictures at red, Deep and default.
5 water in the air: fixed; four strands from teeth to trough that thin out whole; a broken machine pours nothing, picture before and after.
6 shin in the footplate: fixed (5.4 cm to under the 2 cm limit); a groove between two sills.
7 floor spine, 8 cisterns, 9 trough: rebuilt (scutes, tendons, one lost and one sunk; ribs, staves and sunk lids; a true half pipe).
10 player's acts unseen: fixed; robbed socket dark, salt on the lip, latch with its sign, counter wheel and pawl. The salt does not shrink when it is chipped, and the wheel does not turn.
11 refusal looks like work: fixed; the pose reads hold.m, standing when she refuses, hanging when she rests.
12 night: partly. Larger seams of light along the beam read at 30 m, and beacons at 70 m. The far model (seen at 45 and 60 m) has no seams: its 4 draws are all used.
13 allocation: fixed, the check passes.
FOUND BESIDES: f.occ was read by index, so a woman alone at the east end got the west bar; a short list of places broke the panel's readings; the panel read body parts round the one door; my own first version of the socket key published the beam's state inside a player's act (in 4f0d69ed, caught by the panel's monitor, fixed in ffb0c291).
LESSON 137: water in, pumping, trough, throats, cisterns and a new main through the floor are visible. LESSON 138: no `in`/`out` points given, since nothing solid is made or eaten.
SCRATCH: several scratch trees remain under /tmp/claude-0/s/584272172897/scratchpad (base, dbg_*, mrg_*) and F/out/d2-yoke; one clean-up command was refused by the safety check and I left them. Running the verifier's c5.py rewrote its c5.json under F/out/d2-yoke-v-client.

## Commits of this round
- 8313527240915e00c46a94683d8b17c3a2f751a3
- d5c0cfb82ec2fb54aa4a0fa54bf95bc850a709fc
- 4f0d69edbec898945ce56a474567fd18f94aa850
- ffb0c2916bef06f32a03c95178b7dd839929ce74

# Before the repair (kept for the record; superseded above)
# WP-D2.1 Twin Yoke: report

The Twin Yoke is built in its seven files and live=True on fp/d2-yoke, merged with factory-next 46b0af4. Not everything is green on the final head: 7 suites, the client check and check_fit exit 1. Two of those are my own misses: a 5.4 cm shin overlap in one mode at 1.92 m, and 16 bytes allocated a frame where the aim is 0. One red (cantor2 defy_with) is unproved, and the beam moving without power is a design choice for the coordinator to confirm. The rest are traced to the suites or are the same on factory-next.

## Acceptance
- **test_hollow_kind --kind yoke**: RED: 119 ok, 3 failed, 3 skipped. U-E water and heat (the runner counts per place at full rate; the design says per beam times bond and tone; the difference is fully accounted for) and U6 miscount (the stand-in hive has no ledger entry to age; my own check proves the effect with one). Skipped: U5 fx, U-C, G4 (takeable not in the game yet).
- **test_hollow_floor2 --kind yoke**: PASS, 8 of 8, in a scratch merge with fp/wp28 (not in factory-next yet)
- **test_hollow_castes2 --kind yoke --unit**: PASS, in the same scratch merge (fp/wp23)
- **registry, panel, lines, words, standins, factory_client, devices, people --no-browser, shaders**: PASS. The browser part of people was not run.
- **devkit panel gate; check_mind**: PASS; 0 failures, 2 notes
- **test_hollow_controls_fuzz --kinds yoke**: RED: 2. S4 economy._fail is also red on factory-next; F-8 looks for dials of kinds that a one-kind run leaves out
- **test_hollow_minds2**: RED: 1, 'no factory kind is live yet'. Green on factory-next; any live factory kind trips it
- **test_hollow_captive_mind --no-world**: RED: 1. Green on factory-next; its lone woman cannot reach the pair modes carry, rest, defy, answer (the runner reaches them)
- **test_hollow_cantor2 --kind yoke**: RED: 1, 'defy_with: no rest kind is gentler than yoke'. Green on factory-next. Probably wave order; NOT proved
- **test_hollow_chores**: RED: 1. Green on factory-next; any live kind with a service row trips it (green when the row is taken out)
- **test_hollow_ground**: RED: 2, the same failures and numbers on factory-next 46b0af4
- **test_hive_gen, test_hive_gen2**: PASS on the final head
- **Client check: budgets and light**: 14 of 14 draws, 29,586 of 30,000 triangles near, 19 % far; largest light step 0.200
- **Client check: without power it is at rest**: RED by design: lights and the water's stirring stop, but the beam keeps moving, because the design's row draws no power and the server goes on counting strokes. Coordinator to confirm
- **Client check: zero allocation**: MISSED: 16 bytes a frame (shared bound 256). The tool prints about 4,030 because it samples while the engine re-optimises; the handbook's demo prints 2,640 there
- **check_pose**: PASS, 0 failures
- **check_fit**: RED: 1. chitin | shin+foot 5.4 cm at (-5.91, 0.05, 0.09), 1.92 m, broad and long-haired, despair: a corner of the bent shin in the foot plate. No other part was reported over the limit
- **Hidden (creative) player**: foul, latch, miscount, lamp, scale, free, both: no alarm and no record in 12 game hours (own scripts; the governor's verbs were not tried hidden)
- **Pictures**: On the final head the device sheet and the failing panel sheet were read; switched off and fouled valve were read on the previous client build, which draws the same. The other panel sheets were read on an earlier model. A broken and a jammed machine were checked on the server only, not in pictures
- **Runner --world and the balance suite**: NOT RUN: not available
- **Ownership, signatures, worktree**: CLEAN (7 files); 0 unsigned commits; worktree clean

## Deviations
Plan mode `talk` is named `answer`, because the framework owns `talk`; the `phrase` event is left to the framework. The beam moves without hive power (row: needs_power False), against the handbook's general rule. No catch-all service row: only restart, repair and unjam have a point. No st keys added.

## Blocked
Nothing stops the branch. For others: confirm the beam in the dark (needs.md 12); re-run cantor2 when a gentler rest kind is live (16); G4, --world and the balance suite when they land.

## Notes
Fixed in this last stretch: the sockets' light setting did nothing; lights stayed up when switched off; the catch-all service row sent guiding hands to the trough with a wand; the counter's words promised something its effect does not do. In my own stand-in runs a held woman's energy could reach 0.00 (v1 loom does the same in the same runs); the official floor gate passes. Suites ran on an archive of the final head. Scratch trees under out/d2-yoke can be deleted.

## check_fit output
```
ok   the kind builds and runs, the pose is registered (no errors)
     50281 points of the machine within her reach, 576 moments; seat at (-6.00, 0.06, 0.00)
FAIL no solid part of the machine deeper than 20 mm inside her body
       chitin | shin+foot                   5.4 cm at (-5.91, 0.05, 0.09)   1.92 m, broad and long-haired, despair; 21049 points
     touching her (allowed): bone (instanced) | hand (holds on) 8.8 cm; bone (instanced) | hair 6.1 cm; chitin | shin+foot (stood on) 5.0 cm; bone (instanced) | head 1.6 cm; sinew (moving) | hair 1.4 cm; bone (instanced) | torso 1
ok   nothing stands through her skirt's cloth

what she rests on (calm; m from the hand, the back, the soles to the nearest solid thing; aim for < 0.02, soles too):
  1.50 m, state 1   hand L 0.002 bone (instanced)   hand R 0.002 bone (instanced)   back 0.073 bone (instanced)   soles 0.01 / 0.01 over chitin
  1.50 m, state 2   hand L 0.002 bone (instanced)   hand R 0.002 bone (instanced)   back 0.075 bone (instanced)   soles 0.01 / 0.01 over chitin
  1.67 m, state 1   hand L 0.003 bone (instanced)   hand R 0.003 bone (instanced)   back 0.082 bone (instanced)   soles 0.01 / 0.01 over chitin
  1.67 m, state 2   hand L 0.000 bone (instanced)   hand R 0.000 bone (instanced)   back 0.085 bone (instanced)   soles 0.01 / 0.01 over chitin
  1.92 m, state 1   hand L 0.003 bone (instanced)   hand R 0.003 bone (instanced)   back 0.092 bone (instanced)   soles 0.01 / 0.01 over chitin
  1.92 m, state 2   hand L 0.003 bone (instanced)   hand R 0.003 bone (instanced)   back 0.096 bone (instanced)   soles 0.01 / 0.01 over chitin
ok   both soles within 4.5 cm of what carries them at every height

1 failure(s)
```

## Commits
- 3d933820 Hollow factory: the Twin Yoke's words (WP-D2.1)
- ae158f56 Hollow factory: the Twin Yoke's row, procedure, mind and panel (WP-D2.1)
- 9fcfc4e3 Hollow factory: the Twin Yoke's own checks (WP-D2.1)
- 1c72078b Hollow factory: the Twin Yoke's model and pose (WP-D2.1)
- d35f7750 Hollow factory: the Twin Yoke's page (WP-D2.1)
- 422933ca Hollow factory: the Twin Yoke stands in its real hall (WP-D2.1)
- a200fcf2 Hollow factory: the Twin Yoke's fouled valve and its chore agree (WP-D2.1)
- 64b11877 Hollow factory: the Twin Yoke's skull is a beast's (WP-D2.1)
- 1ca38fe0 Hollow factory: the Twin Yoke is live (WP-D2.1)
- f5906c60 Hollow factory: the Twin Yoke's place cards read her energy as it is (WP-D2.1)
- ad342e69 Hollow factory: the Twin Yoke's look, after the coordinator's review (WP-D2.1)
- 069be38a Merge factory-next (d6a9bea) into fp/d2-yoke, before the acceptance run
- 2932c0b4 Hollow factory: the Twin Yoke's bar fits her, its row is whole (WP-D2.1)
- d8c291ab Hollow factory: the Twin Yoke's row says what both of them do together (WP-D2.1)
- acd491a9 Merge factory-next (c838d9c) into fp/d2-yoke, before the acceptance run
- 28f47c75 Hollow factory: the Twin Yoke's Looks do what they say (WP-D2.1)
- b2f37f87 Merge factory-next at 1418ad4 into fp/d2-yoke (the per-kind runner)
- 945178dd Hollow factory: the Twin Yoke goes dark when it is switched off (WP-D2.1)
- 8beff04a Merge factory-next at 46b0af4b into fp/d2-yoke, before the acceptance run
- 6bbcdfd9 Hollow factory: what the Twin Yoke's counter does is what it says (WP-D2.1)
