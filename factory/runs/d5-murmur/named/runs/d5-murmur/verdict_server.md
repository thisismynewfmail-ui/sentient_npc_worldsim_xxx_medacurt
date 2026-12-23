# WP-D5.3 murmur: server verdict - FAIL

## 1. bug
Out of the world the settling hour is never given. Murmur.bg passes sm['taken']['t'] as the time she sat down, but that is when she was captured (devices._taken_mirror keeps the old 't'). The restless clock starts at once, so a woman who reads the script faithfully can be noted 'restless_h' (Murmur fit x0.7, asked 'replaced') only because the halls had not heard her yet. Near and far therefore live different lives (plan 2.0: bg is the same closed form).

Evidence: dev_murmur.py bg(): self.speak(..., (sm.get('taken') or {}).get('t')). verify/probe_settle.py: seated at 5000.0 with taken.t 2600.0; with every vein cut the note comes after 100 s in the world and after 50 s out of it. verify/probe_settle2.py, nothing cut, calm starting at 0 (as after an empty seat), 1 s steps, 120 s: far 1.06 gh restless, note restless_h 1.0, ask 'replaced'; near 0.08 gh and no note. At 20 s steps the far run reaches 0.80 gh and is not noted. verify/probe_settle3.py: with the true seat time the far run gives 0.06 gh and no note.

Fix: Keep the seat time in the kind's own place record (set on the first tick or bg of a new occupant, cleared by reset) and use it in both tick and bg; never taken.t. Add a check to tests/kinds/murmur.py: far and near, calm line from 0, the script read, no note.

## 2. bug
test_hollow_registry.py is red because of the package's own row, so definition of done 1 is not met with live=True. kspec/murmur.py omits the overload verbs (ov_open, ov_push) and has effects={}; dev_murmur.py's last lines and the panel compiler write them in only when the module is imported, so the row read alone (tools/dump_kindspec.py, used for the docs and browser tables) differs from the row in the game. The builder's report puts the extra registry reds down to the kind being live.

Evidence: With factory-next 66dabc8's reconciled suite: factory-next rc=0, this branch rc=1 with one failure, 'dump_kindspec.py --out ...: valid JSON equal to dump()'. The difference is exactly verbs.ov_open, verbs.ov_push, effects.cut, effects.ov_open and effects.ov_push. Declaring them in the row in my scratch tree gave registry rc=0; the panel suite stayed green and the runner's reds did not change.

Fix: In kspec/murmur.py add 'ov_open': 'sabotage', 'ov_push': 'sabotage' to verbs, and effects={'cut': 'line_zero:calm@deck:0', 'ov_open': '(step)', 'ov_push': 'break'}. Merge factory-next and rerun the registry suite.

## 3. bug
The ambient record of her voice (eco.amb[d]['murmur'], ECONOMY 7.5: 'what the Murmur's voice carries into this deck now') goes stale. It is written only when a phrase is carried and cleared only on deck 2 and only when the seat is empty. After she falls silent, the cowl is lifted or she leaves, decks 1 and 3 go on reading calm 1.0. With two Conduits (large and choir hives) the empty one zeroes deck 2 while the other speaks.

Evidence: verify/probe1.py section A, records of decks 1/2/3: silent for 60 s: calm 1.0/1.0/1.0. Cowl up for 60 s and seat empty for 60 s: 1.0/0.0/1.0. One of two Conduits empty while the other speaks: 1.0/1.0/1.0 becomes 1.0/0.0/1.0 after ambient.update. No code on factory-next reads this key yet, so nothing is visible in play today.

Fix: Work out all three decks' values from the present state in amb() (or work()), over every Conduit of the hive (the strongest voice a deck), and zero them when nobody speaks. Add a check for silence, cowl, empty seat and two Conduits.

## 4. minor
She is blamed for silence that is not hers. When the hive sheds the horn's power, or the player rests her voice, the restless clock still runs and she gets 'restless_h' and the log 'Voice unsuitable. Replace.'. ECONOMY 5.11 counts the hours her halls were restless 'while she murmured'. The module's docstring also says a cut vein counts, but cut decks are left out unless all three are cut.

Evidence: verify/probe1.py H: script read, deck 2 shed: restless 1.08, note restless_h 1.0. G: three uses of the care verb 'rest' and she is noted and gone from the seat before end_t. speak() adds to restless whatever draws(), rest_t and cowl say.

Fix: Count restless time only while the horn could have taken her voice (running, not resting, cowl down; her chosen silence still counts), or state the wider rule in the docs page. Correct the docstring about the cut vein.

## 5. minor
Some sentences describe what the machine does not do (LESSONS, binding: words follow the machine). The horn is static geometry, but the texts move it, and the persona puts it far nearer her mouth than it is drawn.

Evidence: DONE cowl 'The ribs fold back one after another. The horn swings away from her.'; DONE rest and the tip 'The horn's lip draws in' / 'The horn draws in'; sentence() 'The horn has drawn in.' and 'The horn leans a little closer.'; PERSONA 'a hand's breadth from your mouth'. In kind_murmur.js the horn is in the merged static base, frame() moves only the hood, as one piece (lift 0.2 m, turn 0.2 rad), and design.md puts the horn about 0.4 m from her mouth.

Fix: Reword to what is seen (the rings go dark, the hood lifts, the horn waits at arm's length), or animate the horn.

## 6. minor
Water can be given to an unconscious woman, and the panel answers 'She drinks. The next word comes out whole.'

Evidence: verify/probe1.py J: consciousness 0.2, act('water') returns ok with that text. The kind already knows this state (proc.s[0].mute below 0.45).

Fix: Refuse in the verb's when: 'She cannot swallow now.' while mute.

## Checked and right
- Seven files only: owncheck CLEAN. All 4 commits carry a gpgsig and the attribution lines (signature presence checked, not the key).
- Calm by the numbers: 0.4 a deck, -0.25 at full hope, nothing in silence. The runner's two U-W reds are its own 50 s run of a 60 s smoothing line from 0.3: the formula gives exactly its 0.3565 / 0.2152 / 0.1304.
- Hoarseness, water, rest and phrases are step-independent out of the world (1 to 140 s steps); hoarse stops at 0.6.
- cut: argument checked live, junk refused, each deck once; a Wright's service mends it; the alarm record is right in survival and absent in creative mode.
- No verb or junk message lets the player speak through it; release in every way resets the place and never worsens hoarseness.
- Two fuzz walks with new seeds: no harm started or intensified in the sections that ran.
- Boundaries, server text: nothing sexual or reproductive, no clothing, no lasting harm, no hand on her; words and lines suites green.

## Tests
- test_hollow_kind.py --kind murmur (fp/wp31r d01ac2e), 10 seeds: rc=1, same 5 reds each: 3 U5 (field names hollow_cm / hollow_where taken for fx) and 2 U-W (line not settled); all the runner's own. With wp23 overlaid also G4 (pregnant woman refused by put), red for the frame too: framework
- test_hollow_registry.py (66dabc8): branch rc=1 (1), factory-next rc=0: finding 2
- panel --kind, lines, words, economy, econz, saves, devices, site2, body_devices, holds: rc=0 on the branch (holds had one failure on factory-next in its one run)
- controls_fuzz --kind murmur, default + FUZZ_SEED 90210, 555001: rc=1: S4's FAILED-deck part crashes on the missing economy._fail, on factory-next too; every other section passes. The I-CARE list shown did not name a murmur verb
- castes2 --kind murmur --unit (wp23 overlaid): rc=0
- cantor2 F2, captive_mind (hoarse), minds2 (no kind live), growth U6, chores K, creative I-ALARM: red on the branch, not on factory-next: read as test expectations about live kinds, as in needs.md 6. For I-ALARM my creative probe (cut, cowl, free) raised no alarm and left no record
- background, safety, logistics, framework2, growth's other 8: same failures as factory-next
- creative on factory-next: rc=1: 'back in survival the Hollow go for the player again' failed there too, so that red is not this branch's
- --world, floor2, balance: NOT RUN: no --world option in the runner; I did not find floor2 or balance on factory-next

## Notes
live=True should wait for findings 1 and 2. Not counted as findings: (a) junk written into the saved proc or st (rest_t, wet_t, st.cut, the place record as a string) makes the device report a TypeError every beat and never heal; I found no contract asking a kind to survive that and test_hollow_saves is green. (b) The 16-line device log holds only phrases about two minutes after a cut. (c) In creative mode a cut vein leaves no record, so it is mended only by the 48 gh routine service. (d) The page's G4 and I-CARE gaps stay open until the shared suites are fixed. The client and pictures are the other verifier's. My test tree was the branch with factory-next's five changed test files and the newest runner laid over it, uncommitted. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d5-murmur/verify/
