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
