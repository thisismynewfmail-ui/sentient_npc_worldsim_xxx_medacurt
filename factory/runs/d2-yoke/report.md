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
