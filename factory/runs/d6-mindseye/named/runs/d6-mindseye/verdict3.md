# WP-D6.4 mindseye: re-verification, round 3

Verdict: **FAIL** (branch head 85ed8927)

## Findings

1. **bug**: The finished Design Slate is never drawn in the tray. The page and the panel say a slate drops into the tray and can be taken, but the model shows an empty tray at all times and no st key tells the browser of it. LESSONS 138 and the coordinator's message of 11:45 (binding) ask for the true number of whole pieces there, and say a sheet that does not show the piece leaving is a finding. The repairer lists it as open and did not start it.
   - Evidence: kind_mindseye.js: the only tray geometry is the static chitin dish in parts(); `reads` is on, des, rest, smear, tools, kind; the kspec row's `st` has the same keys. The device sheet, rendered again on the head and on a merge with factory-next (out/d6-mindseye-rv3b/all and /merged), shows no slate in any cell, demo.st2 (des 1) included. The server never sends dev['tray'] to the browser (devkit/05_client.md line 265).
   - Fix: Add an st key (for example `tray`: 0 or 1) to the row, st0() and work(), and refresh it at once in do_slate. Draw one slate, set down and lifted off by an eased move. The kind is at 9 of 9 draws and 13,966 of 14,000 triangles, so put it into an existing dynamic mesh (such as the tools' rack) and save triangles elsewhere. Show it in demo.st2 and add a check.

2. **bug**: New in repair 2 (85ed8927): KIND.in, the point where the rail's arm lays a tool, does not have the 0.5 m free above it that LESSONS 138 requires. It is the middle of the shelf, where the tools already stand. The devkit client gate is red on it.
   - Evidence: devkit/demo/client/run.py --kind mindseye --tree <worktree>: 'FAIL `in`, where supplies go in: 0.5 m free above it for the rail's arm, 1.12 m beside her (in the way: metal 0.13 m above it)' (runs/d6-mindseye-rv3/logs/125055_3520_run.log). `out` passes. The repairer's pass came from a run without this failure.
   - Fix: Move `in` to a spot on or beside the shelf that no tool ever fills, or lay the tools flat or leave one bay free for the arrival. Run run.py again.

3. **minor**: The row still gives hourly rates (makes designs 0.15, eats tools 0.15), although since repair 2 the kind books both itself. LESSONS 142 (binding, names this kind) asks for 0.0 there. So the per-kind runner stays red on U-E. In addition, a woman put in out of the world before the machine's first work() is charged twice for that beat, because `pend` is not set yet.
   - Evidence: test_hollow_kind.py on the merge with factory-next: 189 ok, 2 failed, both U-E (0.1282 and 0.1291 against 0.15). With 0.0 in both and RATE a constant in dev_mindseye.py (scratch copy): no failure, U-E answers 'comes by the event', and the first beat is charged once. verify4/s1.py, first beat of 120 s from 2.0 tools: 0.36 drawn, 0.72 spent today; 0.36 spent with 0.0.
   - Fix: kspec/mindseye.py: makes={'designs': 0.0, '_how': '_finish'}, eats={'tools': 0.0} (`_how` is refused in eats). dev_mindseye.py: RATE = 0.15 as its own constant. The kind's own checks already measure rate and price.

## Checked and right
- Finding 1 of the last verdict (smear or slate refused) is fixed: q3.py 0 of 40 and 0 of 40; my walks at fractional times (542 and 355 accepted acts, with changing hive pace and restarts) gave no monitor count and no head worse than the untouched twin's
- Finding 2 (tools worn past the session's end) is fixed: gr.py draws and wears nothing past the end and panel, lamp and slab say so; ue.py 2.01 designs for 2.01 tools; the price also holds out of the world at 7.3, 20 and 120 s beats, with a scarce hoard and after a JSON round trip; 40 seeds of acts around the end: nothing worse, end not moved
- Finding 3 (the ignition figure) is fixed: drawn from planOf, it is a cut hexagonal stone in a split stem under jointed claws, with no round end; I read all 47 figures and object to none
- The coordinator's three boundary points: ignition cured; no act of the player's starts the drawing or the headache again; no wet words found by a search of the kind's files
- A new woman after a spent one is drawn from at once, near and far
- Mutations of the repair's guards: 6 of 7 turn the kind's own checks red; removing the scarce-hoard cap goes unnoticed
- 17 commits signed with both attribution lines; owncheck CLEAN (7 files); no test was weakened in the repair
- Pictures read: device sheet (head and merge), the panel's hold picture, the effects sheet, the plan figures. Clothed, neutral, nothing touching her but whiskers and forearm clasps

## Tests
- **test_hollow_kind.py --kind mindseye**: RED: 2, both U-E, on the head (175 ok) and on the merge with factory-next (189 ok); see finding 3
- **test_hollow_kind.py --kind mindseye --world (merge)**: pass, 507 s; it says itself that the hive's beat was still v1's, so chores and lines stood still. I edited two files of that scratch tree about 45 s after it started; I believe they were already loaded
- **devkit client/run.py**: RED: 1, see finding 2
- **check_fit.py, check_pose.py (head), check_mind.py**: pass
- **test_hollow_panel_kind.py, test_hollow_registry.py**: pass on the head and on the merge
- **test_hollow_words, _lines, _safety, _creative, _growth, _economy (merge)**: pass; economy was repeated on the clean merge after my scratch edit
- **test_hollow_controls_fuzz.py --kind mindseye (merge)**: RED: 2: S4 finds no verbs to judge, because its stand-in hive holds no Lathe (listed the devices); --kind tally passes
- **test_hollow_factory_client.py --kind mindseye (merge)**: stops at the end with NameError: ONLY in the suite's own judge(), a shared fault; every check before it passes
- **devices gallery, people gallery (holds)**: rendered; the devices gallery's automatic gates pass; I did not read the people sheet
- **base runs on factory-next**: safety and creative pass; growth and economy stopped by me, since they pass on the merge
- **test_hollow_floor2.py, test_hollow_castes2.py**: NOT RUN

## Notes
All three findings of the last verdict are fixed at the root; the FAIL rests on binding rules that repair 2 left open or broke. The merge was a scratch merge of factory-next at about d219a82a, never committed. For the coordinator: ONLY is undefined in Python in test_hollow_factory_client.py judge(); the fuzz suite's twin world lacks this kind. Nits that need no change: a junk negative proc.ref in a save costs the hoard that many tools once; a care debt on tools would let her draw for nothing, but I found no code that books one. The gallery still shows the grey anchor block; the game's mesher code leaves it out, which I read but did not see in a running game. At 30 m by night the slab is faint. My probes are in runs/d6-mindseye/verify4.
