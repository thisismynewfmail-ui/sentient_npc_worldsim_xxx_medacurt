> FROM YOUR COORDINATOR, 12:15: your KindSpec row lacks verbs/effects: end of runs/d1-stepmill/coordinator_notes.md.

> FROM YOUR COORDINATOR, 12:05: another binding section at the end of runs/d1-stepmill/coordinator_notes.md (merge ecde7dd; blocks are no longer drawn).

> FROM YOUR COORDINATOR, 11:45: new binding section at the end of runs/d1-stepmill/coordinator_notes.md: read it before you go on.

# WP-D1.4 stepmill: report

The Endless Stair is built and live on fp/d1-stepmill (head e693668a, factory-next edca05be merged). Its own runner, panel, mind and word gates pass. Decide one thing before merging it live: in hives with a drum the looms are left nearly unstaffed (0 to 6 of 37 looks, 10 to 20 without it), because the shared shift planner staffs the drum first. The fit is not clean either: legs touch the steps by 4 to 6 cm and the lifted shoe shows through long skirts.

## Acceptance
- 1 registry: 3 FAIL, none on plain factory-next: two suppositions of the suite about live crowned kinds, and the clean-interpreter line, which any live row with mind events now trips (needs.md 3, 9)
- 2 test_hollow_kind --kind stepmill: PASS: 145 ok, 0 failed, 2 skipped, on four seeds. --world: NOT RUN, it does not exist
- 3 panel, controls_fuzz: panel PASS, panel_kind PASS; controls_fuzz 1 FAIL (S4 economy._fail, the suite's own)
- 4 floor2: NOT RUN: on no branch
- 5 minds2, lines, captive_mind --no-world: all PASS, minds2 --kind stepmill and the devkit's mind gate too
- 6 cantor2, castes2 --unit: castes2 --unit PASS on a scratch merge with fp/wp23; cantor2 3 FAIL: A12's 3 ms limit (3.10 ms; plain factory-next also fails it, 3.04), the 3 s total (3.29 s; 3.51 s on the plain tree before this merge), and purity, the same import as in 1
- 7 factory_client, people, devices, shaders: factory_client, people, devices, standins PASS; shaders 1 FAIL, every run, not on plain factory-next: the suite sets its devices 4 m apart in a line, and the live drum, about 8 m long, stands in front of its neighbour the galley (122 px seen, 1161 without it; same draws and triangles) (needs.md 10)
- 8 words: PASS
- 9 pictures: rendered at da838690, read, noted in review.md; the 11 automatic gates PASS. Two boxes are left open: occupant clear of the machine, and shoes through long skirts
- 10 owncheck: CLEAN, 7 files; every commit signed; worktree clean
- look tools: check_pose 0 failures. check_fit FAILS all three of its lines (slot 3; 1.50, 1.67, 1.92 m): legs 4.3 / 5.1 / 6.4 cm deep in the steps' edges; at 1.92 m broad, forearm 6.9 cm in the rail and upper arm 6.4 cm in the stall wall; steps through a long skirt, up to 138 / 194 / 242 cm2; second sole 18 / 18 / 8 cm off its step, by design the lifted foot. Client checker: 11 draws, 29754 triangles; 1 FAIL, the shared glow of a switched-off device (needs.md 6)
- ground (world suite): 4 FAIL, 2 on plain factory-next: with the kind live the looms are nearly unstaffed (needs.md 1)
- other world suites: NOT rerun after the last merges. Earlier, kind live: work_devices PASS; framework2, logistics, growth, plan_msg failed as on plain factory-next; hive_gen2 1 build-time FAIL and background's B6 cost lines, both also on plain

## Deviations
The drum has 68 steps of 0.161 m and is climbed at 0.25 m/s, slower and finer than designed, so that her feet can stand on the real steps. Seats and origin follow the layout (hive2/deck3.py), not CLIENT 6.24. The load gauge is weighed by strain. One rail lock for all six places. Extra verbs stopstall, jam, unjam, restart. A woman seated out of the world starts at energy 1.0 (the Cantor's assumption), because her record may not be read there. The row documents body.pain (cap 0.34).

## Open
Nothing blocks the merge of the seven files technically. Open for others: the shift planner (needs.md 1, 2), kindspec's import (3), the suites' lines (9, 10); floor2 and kind --world to be run when they exist.

## Notes
New in this last stretch: a check that all nine sabotage, release, care and loot deeds of a hidden player raise nothing, then or later, with a seen player as the control. The archive hive's lowest power bank also drops with the kind live (0.17 to 0.27 against 0.33 to 0.38 on three seeds). The jam-spark picture and the off, jammed and no-power pictures come from scratch copies of the tools; the jam-spark one predates the last drum. An earlier people review said no shoe shows through a hem; that no longer holds and is corrected. Early on I put six files into the lavage builder's scratch tree by mistake and moved their own.py; I removed mine and restored theirs unchanged (needs.md 12). No push made. Reports: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d1-stepmill/{report,needs,design,notes,doc_delta}.md

## Commits
- a36e3aba Endless Stair: the words of the climb
- bcf9ec52 Endless Stair: the climb, both hands in the rail's loops
- d47e1dad Endless Stair: the drum, its stalls, wheels and shaft
- e195264e Endless Stair: one rule for the climb, its panel, and the kind goes live
- e65fbb2b Endless Stair: its own checks
- db62abc8 Endless Stair: how it works, in its page
- f3b82405 Endless Stair: the row says that her feet ache, and how far
- ed03c508 Endless Stair: its six places without the layout's cells
- e8536d9b Endless Stair: a restart that finds nobody left on a stopped stall is done, not failed
- 5fa003de Endless Stair: the load gauge tells a worn climber from a fresh one
- 41bfea1a Endless Stair: a rested climber's load reads light
- 69ebd8b0 Endless Stair: nothing of the machine ends in the open
- 152dd9f5 Merge factory-next into the Endless Stair's branch: the shared suites over the 47 kinds, stub or live
- 1be6e0d1 Endless Stair: the wedge's sparks fly where it bites, and short names under the bars
- 0b5b77a5 Endless Stair: the climb's three bars named in one short word each
- 25520b9f Merge factory-next into the Endless Stair's branch: the word scan by word beginnings
- 25d7e83d Endless Stair: her feet stand on the drum's own steps, and a dark hall stops it
- 0e9acf9f Merge factory-next into the Endless Stair's branch: the per-kind runner, service points by layout, one lock a place
- 7e1d44d1 Endless Stair: the second drum's Wright has a place to work, and the page says how her feet are set
- b116c8cd Endless Stair: more and lower steps, so a lifted knee opens her legs less and presses less into a long hem
- 1603cb15 Endless Stair: drop a constant that no longer does anything
- 6800911e Endless Stair's test: a hidden player's deeds raise nothing, and a seen player's do
- c8d63707 Merge factory-next: the shared kits' repairs and the per-kind panel suite
- da838690 Endless Stair: a woman seated out of the world starts rested, as the Cantor takes her, so she is not spent an hour too early
- e693668a Endless Stair: a unit without a job of its own tends the machine, it does not prod it with a wand
