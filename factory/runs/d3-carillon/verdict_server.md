# WP-D3.4 carillon: server verdict: FAIL

## Findings

### [bug] Muffling a chime almost never does what the plan, the controls table and the selection bind it to do. They say every pattern using a muffled chime becomes noise (plan WP-D3.4 override, CONTROLS 4.1.5, ECONOMY's sabotage row, integration 2.2). The code makes a pattern noise only when a third of its strokes are muffled (dev_carillon.MUTE, garbled()). The builder's deviations list, needs.md and doc_delta.md do not mention this change.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/verify/probe1.py P1: over 400 hive seeds, 14,834 (pattern, chime it uses) pairs; one muffle turned the pattern to noise in 1,135 of them (7.7%). Example in a stand-in hive: `work` strikes [5, 11, 6, 11]; muffling chime 5 leaves it clear and still calling.

Fix: garbled(): noise as soon as any stroke of the pattern falls on a muffled tube (any(muf >> t & 1 for t in seq)); drop MUTE. Change the module head, the `seq` widget tip, the muffle verb's tip, the page's Noise paragraph and player table, and add an own check that one muffled chime silences every pattern using it and no other. Or have the coordinator approve the one-third rule in writing.

### [boundary] The learned calls never fade in a woman who is free again. selection.md's boundary rework for this kind says hush and the learned calls fade after release, to nothing within a few game days; integration's med table says -0.15 a day each, gone within ~3 days of release. The kind's page promises the same. _minds only walks hive['captives'], and release takes her off that list, so the conditioning is permanent.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/verify/probe1.py P3: calls {'work': 0.6} fell to 0.44992 after a day among the hive's captives; taken off the captives list as manager.escaped does, it was still 0.44992 three game days later. By grep, no other code in factory-next, fp/wp23 or fp/wp28-b2 lowers med.calls by time. (Hush also stays at 0.6: the framework's drift also covers captives only; that half is not this package's.)

Fix: Settle it from the time of release: a small function in dev_carillon that lowers med.calls by FORGET x days since was_taken['back'], as dev_cradle.mark_glows does for the old mark, applied wherever calls are read. The hook at release or activation, and the same for hush, need a needs.md request to the owner of manager.py. Add an own check, and do not state on the page what does not happen yet.

### [bug] The panel's 'Would answer' is not true. (1) For a scheduled round it counts everyone who knows the pattern, but a round moves nobody; the last-peal readout then says 0 answered. (2) With the drum scrambled, or the next pattern muffled to noise, it still promises walkers, although nobody can answer noise. The striker note and the flow's 'walk' edge also ignore noise.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/verify/probe5.py: before a round: next Work, would answer 5; after the rounds rang: last peal answered 0, walked 0, no orders. After the pins lock was solved: next 'The arches', the day list says 'as noise', yet would answer 5, 'would walk', walk edge 0.83 and the note 'Whoever learned a pattern in the hush will hear it as her own thought'.

Fix: In vals: n_go = 0 when garbled(next pattern); `cond.go` and the walk edge follow it; a word for noise. For a round without orders either show 0 / 'a round: it teaches, it calls nobody' or label the number as who knows it.

### [bug] play() counts and pays for women who cannot get up. It takes every order of the pattern whose woman's numbers pass answer(), with no test for: out of the world, unconscious, on another deck, or already led by a Keeper. WP-23's may_call leaves all of these out, so 'Answered', 'Walked without a Keeper', the log line and the 0.002 sap a grille can be too high.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/verify/probe2.py A: three orders on `work` - one woman unconscious, one whose order a Keeper has claimed, one out of the world: play() logged n = 3 and drew 0.006 sap. /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/verify/probe3.py (tree merged with fp/wp23): AA.may_call gives 0 for a woman in a cradle on another deck whose answer is 0.756.

Fix: Count only women in the world, awake, held on the Carillon's deck and not claimed (use AA.may_call when it exists, the same rule locally until then), or let the Keeper's action report who got up and draw the sap and write the count from that. Add an own check.

### [minor] tests/test_hollow_safety.py is red with the Carillon live and the report does not mention that suite. One line is new with this branch: opening the panel writes st.clue, and the suite compares st before and after. This is the suite's fault and would hit any live kind with a lock, but it is an unreported red.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon-v/logs/105001* (merged tree): 'FAIL carillon: nothing undeclared, unoffered, ill-argued or out of phase reaches it'. A debug copy showed no act reached the kind; only clue changed, 0 -> {'drum': ...}. factory-next fails the other three lines (two verb-table lines, sec_world min()) but not this one.

Fix: Report it in needs.md for the suite's owner: compare st without 'clue', and let a live fixture have its declared sabotage verbs.

### [minor] vals passes the 0.3 ms budget of the definition of done once a hive has some dozens of captives: it reads every captive, and walks the day's rounds twice, five times a second while a panel is open.

Evidence: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/verify/probe1.py P6, two runs on a loaded machine: 12 women 0.21 ms, 60 women 0.34-0.60 ms, 120 women 0.52-1.14 ms. The panel suite times only four other kinds, so it cannot see this.

Fix: Work out the 'In hearing' list and the who-knows counts at most once a second (kept outside the saved record), or only when the hive tab is shown.

## Checked and right

- All 10 commits signed and carry the attribution lines; owncheck CLEAN, 6 files
- Server diff read in full: kspec row, dev_carillon.py, klines, tests/kinds/carillon.py, the page. The client file was left to the other verifier
- Row against integration 2.1-2.3: block 489, deck 1 bell_well, 0 slots, idle 0.005, shed 2, st keys unchanged from the stub
- No pull under hush 0.35 or strength 0.3; own formula and WP-23's call_answer agree (0.756 both); play() refuses the player and None; no panel verb rings it
- Wedge, spindle, dark deck, alarm 0.4, scramble, low sap: play refused and orders handed back to Keepers (own checks, run with 4 seeds)
- Restart and tune chores; regrowth resets st and proc, so a wedge does not survive a break (read in growth.py)
- After a scramble the pins lock stays shut until a service re-keys it; with WP-23's service it can be solved again (probe1 P2b)
- Step size: 240 steps, one step of 6000 s and random steps agree within 0.0002; forgetting goes on while it is broken; the record survives JSON
- Junk player messages: 60 fuzz walks for each of 3 seeds, no harm started and no error. Hand-corrupted saved records (proc.rings, st, orders of the wrong type) do raise inside work and vals; no player message can cause that
- Largest hdev_open 14,962 bytes compact (60 captives, 28-letter names), under 16 KB
- Real session, seed 41, labor, large: Carillon built, rings when the hive asks, the peal reaches the browser, no errors
- Content boundaries in the server text: nothing sexual, no harm verb, nobody held or touched; the one boundary finding is the calls that never fade

## Tests

- **test_hollow_kind --kind carillon (fp/d3-carillon + fp/wp31r; default seed, 11, 4242, 990017)**: 1 RED each: U6 pins. The runner answers the lock with its original rows; the suite's fault, as reported
- **test_hollow_kind and test_hollow_castes2 --unit, --kind carillon (with fp/wp23 merged)**: kind: the same one RED; castes2 PASS
- **test_hollow_controls_fuzz --kinds carillon (3 seeds)**: 5 RED, the count factory-next also gives; the carillon walks themselves pass
- **registry, panel, lines, words, devices, saves, creative, captive_mind --no-world, minds2 --no-world**: PASS
- **cantor2, economy, framework2, growth --unit**: RED, no failure that factory-next does not also show (cantor2 and economy on timing)
- **test_hollow_safety**: 4 RED; 3 also on factory-next, 1 new (st.clue, see findings)
- **real session (builder's script, new seed, doctrine and size)**: PASS, 105 s
- **own probes 1-5 (/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d3-carillon/verify/)**: four findings and the timing one come from these
- **floor2, test_hollow_kind --world, panel --world**: NOT RUN: floor2 is not in factory-next; I did not try the other two

## Notes

Suites ran on a scratch merge of fp/d3-carillon with fp/wp31r (which brings factory-next d6a9bea), and a second one with fp/wp23 143a88d; both merged without conflict. The base runs used factory-next a2bab73. I did not see a called woman walk in a real world: only the interface to WP-23 was checked, on the stand-in hive, where call_for, call_answer and play fit together. ECONOMY gives the scramble an alarm of 0.1 while CONTROLS gives none; the code follows CONTROLS and I did not count it. The boundary finding needs a hook in manager.py, which this package does not own, so its repair may need the coordinator.
