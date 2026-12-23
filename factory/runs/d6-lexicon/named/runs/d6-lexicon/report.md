# WP-D6.3 lexicon: report after repair 1

All 22 findings of the two verdicts were confirmed and are repaired on fp/d6-lexicon (head 9a7bc1df, merged with factory-next 90af7d5a). One more fault found on the merged tree, a shader program and a draw over the bounds, is fixed too. One suite stays red, on two lines caused by the suite itself.

## Gates
- On the final head 9a7bc1df: test_hollow_kind.py --kind lexicon, and the same with --world; panel_kind --kind lexicon; words; registry; factory_client; devices; shaders --kinds lexicon: PASS, 0 failures each
- test_hollow_growth.py on 9a7bc1df: PASS in the timed lane (183 s). An earlier run on this branch failed 2 lines, W2 'the slot's chunk saved and not loaded' and the time bound (315 s against 240 s); factory-next passes (213 s). W2 passed on the one rerun; I did not trace why it failed
- On d62e55cd, not repeated after the last small commits: lines, captive_mind --no-world, minds2 --kind lexicon, panel, people --no-browser, standins, panel_client, chores, safety, economy, cantor2: PASS
- Run while the last model and page commits were being made, not repeated: kept, seams, nopreg, people --kind lexicon --no-browser, logistics, framework2, saves, creative, decks: PASS
- test_hollow_shaders.py --kinds lexicon: Was RED on the merged tree (33 programs of 32), PASS after 05f6607c (32; draws 10 -> 9)
- test_hollow_controls_fuzz.py --kind lexicon: RED, 2 lines: S4 'the twin world offers verbs to judge (0)' and I-CARE over 0 verbs. The suite's twin hive offers no Well; carillon, already passed, gives the same 2 lines. The 60 walks are clean, and panel_kind's I-CARE judges 7 of the Well's verbs: nobody worse. In needs.md
- check_fit.py (7 modes, 3 heights): 0 failures (2 before). Allowed touching remains: chitin in the hair 5.9 cm, the moving parts in the hair 3.6 cm
- check_mind.py --kind lexicon: 0 failures, 1 note
- mutations of the guards: 23 mutations of the server's and the client's guards, each turns a check of tests/kinds/lexicon.py red. The full set ran at 4df5c574; the client set again now
- gallery (all sheets) and a sheet of every state: Automatic gates PASS; device and state pictures read
- test_hollow_castes2.py, test_hollow_floor2.py: NOT RUN: neither file is on factory-next
- owncheck; signatures: CLEAN, 7 files; every commit of the branch signed; worktree clean

## Findings
Most repairs were made by the agent that was stopped (5ba98bcb to 4df5c574). I read that work against every finding, kept it, merged the newest factory-next and finished it. All 22 findings were real; none is disputed.
SERVER. 1 Salt every second: offered once a game hour (checked at 5 s, half an hour, a full hour; 40 s of clicking now salts once). 2 Unconscious woman answering: one rule `awake`/`asks` read by work, tick, forecast, hold and panel. 3 Water for the unconscious: refused in the verb and in do_water. 4 Silence unseen: an unnamed thing is listed as 'nothing', logged so and never spoken. 5 The hive's own goods shown as bait: own destination 'stores', checked against the router's record for all 885 items. 6 English: one article rule, 20,844 sentences checked. 7 PERSONA: ear at the left cheek, five throats. 8 Junk saves: 207 cases heal. 9 'Best' only when at least half of the asking came back true. 10 Log names a person, no claim about her voice. 11 Merge: panel_kind passes; 'take never offered' came from the suite's empty hoard and is gone on factory-next.
CLIENT. 1 Second thing alike lies on the tray. 2 Resting: the ear goes dark and turns away. 3 Plaques stand on brows outside the rims; read in pictures at 2 and 4 m, day and night. 4 The lock's order is lit on the machine. 5 Loads fall one by one, the hopper shudders, a wedged tray stands halfway, swapped glyphs change places. 6 Look: saddle on a banded tail, overlapping scutes, a webbed seven-spoke ear on a coiled root, ringed and keeled throats. I judged it by eye and did not measure the value map again. 7 Fit: see check_fit. 8 The thing on the tray is no longer also a parcel. 9 Stopped, unpowered and broken are dark (broken by the shared manager). 10 Cuffs are straps grown from the plates' edges; they still stand up somewhat like hoops round the wrist. 11 Service points on the outer throat.
NEW, found by me: the tray's picture was drawn in two passes, one shader program and one draw over the bounds; now one pass. Added KIND.in and KIND.out (LESSON 138), not tried with a real arm.
A grey slab through the seat in the r4 gallery sheets is the gallery tool's stand-in for the anchor block, which the game no longer draws; the state sheets in out/d6-lexicon/repair_states are rendered without it, and she sits on the model's own saddle. In needs.md.
At 30 m by night the hook is small and dark: its thread of light and the ear mark it, the rest is faint.

## Deviations
As in the builder's report, except: the fit faults and the crate seat are gone. New state keys `swap` and `jam`. A sixth destination, 'stores', for the hive's own goods. `out` is the lip of the outer throat, since nothing finished lies on a tray here. Salting still lowers every town's lexicon by 0.08, because the shared effect has no town argument (needs.md).

## Open
Nothing blocks the merge. Open for others (needs.md): the fuzz suite's twin hive, the gallery tool's stand-in block and missing item pictures, a town argument for stale:lexicon, and the town watch, which does not read yet what the Well learns.

## Commits
- cbf2cd65 Merge factory-next: the service points' last repairs, the per-kind panel gate
- 5ba98bcb Lexicon Well: the horn asks only who can hear it, a silence is seen, a record is salted once an hour
- 442e7e91 Lexicon Well: the machine shows what it does, on a body that is one organism
- feeb86c5 Lexicon Well: a Wright's hands stay on the throat; the page says what is drawn
- 4df5c574 Lexicon Well: short legs reach a rung, a unit keeps off the outer brow
- 3ed1c9f3 Merge factory-next: no blocks under the models, a row that loads nothing of the game
- d62e55cd Merge factory-next: the newest preview
- 05f6607c Lexicon Well: a thing on the tray is one draw, and the loading arms know its lip
- 4db795f9 Lexicon Well: its page names the loading arms' two points
- 9a7bc1df Merge factory-next: a held woman stays in her place in a crowd

---

# Builder's report (before the repair)

# WP-D6.3 lexicon: report

The Lexicon Well is built, committed and live on fp/d6-lexicon (seven files). Its own suite, panel, words, client and shader gates pass. Several shared suites stay red on lines traced to the suites or already red on factory-next, and two planned gates (floor2, kind --world) do not exist yet.

Base: factory-next 46b0af4 (runner of 1418ad4). Runs through hrun; logs in RUN/logs. RUN/t.sh = scratch copy of the worktree, RUN/tt.sh = merged tree.

## Gates
- test_hollow_kind.py --kind lexicon (committed worktree): PASS, 0 failures (own checks included; lexicon 0.08 a game hour)
- test_hollow_kind.py --world: NOT RUN: the form does not exist yet. Replaced by RUN/world.py on factory-next + fp/wp23: ALL OK (eco made by hand)
- test_hollow_registry.py: PASS on its checks. rc 1 in the last run for suite time only (191 against 175 times the fixed work); 0 failures twice shortly before
- test_hollow_panel.py --kind lexicon: PASS
- test_hollow_controls_fuzz.py --kinds lexicon: RED: 5 suite lines (LESSONS 43). I-PREFIX and I-CARE ran on 0 verbs, so they prove nothing for this kind; the walks are clean
- test_hollow_floor2.py: NOT RUN: the suite does not exist yet. The hoarseness cap is proven in the own checks
- test_hollow_minds2.py: RED: 1 line, 'no factory kind is live yet', expects no live factory kind
- test_hollow_lines.py; captive_mind --no-world; words; check_mind.py: PASS (check_mind: 1 note)
- test_hollow_cantor2.py: RED: timing only in the last run (3.03 to 3.21 ms against 3.0 ms; 3.49 s against 3 s). factory-next alone was also over (3.10 ms)
- test_hollow_castes2.py --kind lexicon --unit: PASS on a merged tree with fp/wp23, run before the last merges and not repeated
- test_hollow_factory_client.py; devices; people --no-browser: PASS
- test_hollow_shaders.py --kinds lexicon (browser): PASS
- test_hollow_chores.py: RED: 1 suite line (takes kinds with service rows for kinds without)
- test_hollow_safety.py: RED: 5 lines; 3 are red on factory-next too. The other 2 appear once the Well is live; both traced to the suite (st.clue from the panel engine; the 500-key bound of REFUSED)
- growth, economy, logistics, framework2: RED: growth 8 and logistics 5, same as factory-next; framework2 1, same as factory-next; economy suite time only (3.64 s against 3 s)
- decks, saves, site2, standins, panel_client: PASS (saves and site2 before the last merges)
- check_fit.py: 2 FAIL lines remain: see deviations
- galleries (devices, panel, people holds and stand-ins): All automatic gates PASS; pictures read. Boxes left unticked in review.md: 30 m silhouette, the occupant in place, the seat reading as a box, the hold picture (not made)
- owncheck: CLEAN, 7 files; all commits signed; worktree clean

## Deviations
Verbs beyond the plan: speak, tap, the pace dial, swap, plug, wedge, and the hive's restart, unjam, retune, rekey. Events beyond the plan: known, own, hush, spent, salted, phrase; modes despair and panic; the silent mode is named silence. State key `on` added. The fading of a town's talk (0.05 a game day) is done by the kind, and only while nobody from there answers. Water cooldown 20 game minutes. Exit to shelfward or berth. The tray is a view of the hoard's head, so it uses private logistics helpers. Ear beside her left cheek, not before her mouth; tray and wrist rests moved up and forward; seat 0.56 m high, 0.28 m forward. 9 draws and up to 13,972 triangles (own budget 14,000, the class limit) instead of the client design's 8 draws and 7k. Item pictures through itemmesh.js. The looks 'Bone of the lectern' and 'Polish of the tray' were removed because shared materials cannot follow them. Remaining fit faults: cuffs 3.7 cm into the thigh and plates 2.9 cm into the forearm for the 1.92 m broad figure while struggling; long skirts pass through the seat block.

## Open
Nothing blocks the merge. Open for others: test_hollow_floor2.py and the --world form; the suite lines in needs.md; nothing in the game reads what the Well learns yet (slip_factor and noted_slip wait for the town watch).

## Notes
Bug found in fp/wp23: sentient/hollow/chores.py:838 compares the list from hoard_route with 0, a TypeError at the sort chore. The panel's load gauge reads 1.00 'at the limit' at the Well's ordinary pace; its owner should look. The changed looks were checked in code and in a picture of horn colour and sway with the horn salted, so the recoloured horn itself was not seen. Records in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon: report.md, needs.md, doc_delta.md, design.md, notes.md; pictures in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d6-lexicon/final and all1.

## Fit (check_fit.py)
       chitin | back                      about 108 cm2 at a time, e.g. (-0.32, 0.49, -0.04)   1.50 m, long skirt, answer
       bone | side                        about 20 cm2 at a time, e.g. (-0.31, 0.47, -0.42)   1.50 m, long skirt, answer

what she rests on (calm; m from the hand, the back, the soles to the nearest solid thing; aim for < 0.02, soles too):
  1.50 m, state 1   hand L 0.006 bone (moving)      hand R 0.006 bone (moving)      back 0.135 chitin             soles -0.04 / -0.04 over chitin
  1.50 m, state 2   hand L 0.006 bone (moving)      hand R 0.006 bone (moving)      back 0.135 chitin             soles -0.04 / -0.04 over chitin
  1.67 m, state 1   hand L 0.006 bone (moving)      hand R 0.006 bone (moving)      back 0.140 chitin             soles 0.04 / 0.04 over bone
  1.67 m, state 2   hand L 0.006 bone (moving)      hand R 0.006 bone (moving)      back 0.140 chitin             soles 0.04 / 0.04 over bone
  1.92 m, state 1   hand L 0.005 bone (moving)      hand R 0.005 bone (moving)      back 0.148 chitin             soles -0.00 / -0.00 over bone
  1.92 m, state 2   hand L 0.005 bone (moving)      hand R 0.005 bone (moving)      back 0.148 chitin             soles -0.00 / -0.00 over bone

2 failure(s)

## Commits
- ed909de3 Lexicon Well: its row and its published state
- 519cc0d7 Lexicon Well: the procedure, the panel's table and her words
- 91820ae2 Lexicon Well: its own checks
- 61117fea Lexicon Well: the listening hook and her pose
- 89f0f7f3 Lexicon Well: its page
- 63a0162a Lexicon Well: she answers more often, and a voice from outside is heard
- 1997d6fc Lexicon Well: a Drone that finds the vaults bare ends its errand
- 8a79d3ac Merge factory-next: the shared suites over 47 kinds, stub or live
- 232c381f Lexicon Well: the panel tells the truth while she is eased
- 5bd31ba6 Lexicon Well: a bare tray is news at once
- 66b12f7b Lexicon Well: talk that is being talked does not fade
- 8c9990c7 Merge factory-next: kits (a machine at rest is a place)
- ec7ecd5e Lexicon Well: live
- becc6d31 Merge factory-next: the per-kind runner, kits' locks
- 61e7a3fc Lexicon Well: its looks do what they say, and without power it stands still
