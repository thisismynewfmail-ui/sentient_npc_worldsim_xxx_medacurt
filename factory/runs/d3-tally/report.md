# WP-D3.2 tally

(The first build's report is below, under "First build"; the repair comes first.)

## Repair
All 18 findings of the first verdict were real; none was rejected. 14 are fixed on fp/d3-tally. Four need other packages' files: the runner that cannot open a find page, the drum never counting as a sight, the missing violet and dark dot tones, and a broken device's lights (worked around here). The hive no longer cries out what a hidden player did, a carried decoy band is found, a dead woman's vial stays blank and junk saves heal. The body is rebuilt: rooted foot over the anchor cube, clawed collar, bone thread with thorns, readable lectern, spare bands on the comb. The runner still reports 2 failures for dim and silence until its patch is taken. Four other suites still fail, on the same checks as factory-next.

Commits: 08d650e9, d4a1a18b, 9ec71770, 4dee479f (merge of factory-next d6a9bea), 73a508e5

- **test_hollow_kind --kind tally, private tree with fp/wp31r + fp/wp23 and my runner patch**: pass on seeds 1, 2, 3: 118 ok, 0 failed, 11 skipped. U-C 'service' fails without fp/wp23's chores.py
- **the same, runner unpatched**: FAIL: 2 (U6 dim, U6 silence): the runner never sends hdev_find. Patch in runs/d3-tally/runner_find.patch.py
- **test_hollow_castes2 --kind tally --unit (fp/wp23, private tree)**: pass
- **verifier's probe.py cases P1-P8**: pass, no errors
- **words, registry**: pass on the final commit. Registry first failed after the merge on two faults of mine, both fixed
- **lines, factory_client**: pass with the final code, just before it was committed. factory_client failed once under load on frame time (memory 0.32 ms), passed in the timed lane
- **panel --unit, devices, chores, minds2, captive_mind --no-world, standins, people, panel_client, shaders --kinds tally, creative, saves**: pass on 4dee479f, not rerun after the last commit (three empty word tables, one empty file removed)
- **world_scene.py seed 5**: pass on 4dee479f, no errors
- **client gate (devkit run.py)**: pass: 9 draws, 13558 triangles near; 4 draws, 2650 far (20 %); largest light step 0.200
- **gallery**: rc 0, no browser errors (out/d3-tally/fix_final). Read in earlier runs of the same body: day, night, crown, foot, lectern, tangled with 12 bands, broken, populated finder. Ember and frost palettes not looked at again
- **test_hollow_economy**: FAIL: only its own 3 s limit (3.09 s, later 5.64 s, timed lane); factory-next d6a9bea 8.04 s on the same machine
- **test_hollow_cantor2 (timed)**: FAIL: 3, timing only (A12 3.52 and 3.27 ms against 3.0; pure sections 6.65 s). The same 3 on factory-next (3.69, 3.33 ms; 7.30 s)
- **test_hollow_safety --unit**: FAIL: 2, the same two checks as on factory-next
- **test_hollow_controls_fuzz --kinds tally**: FAIL: 3 (F-8, I-PREFIX, S4 calls a missing ECO._fail), the same 3 on factory-next with berth. So S4 did not run for tally
- **owncheck, signatures, worktree**: CLEAN (6 files); every commit signed; worktree clean

Deviations: pose_tally.js, one of the package's seven files, is deleted: factory-next's registry suite now refuses a pose module for a fixture. factory-next was merged in to test against its newer suites; it has moved on since (c838d9c), not merged. New tile key st.bd (spare bands). 231 of 240 sockets hold a vial, nine are broken by design. The script no longer climbs a tangled drum, which keeps that state inside the draw budget. Still 9 draws and 13.6k triangles against the spec's 6 and 9k.

Blocked: Nothing for this package. Waiting on others, in runs/d3-tally/needs.md 8-14: the runner's find page (fp/wp31r), a fixture as a sight (ambient.py), violet and dark dot tones (widgets.js), dark lights on broken devices (devices.js), +0.2 alarm when a hidden player frees somebody (manager.py escaped), and a reader for the amber rounds.

Findings, all confirmed first:
1. Creative free raised the missing alarm later: fixed; the vial goes dark and nobody is told, then or later.
2. Creative dropped band called Keepers: fixed, also after a reload.
3. Carried band never found: fixed; Keepers are sent and one who reaches the carrier ends the trick, the band stays in the pack.
4. Dead woman's vial lit by a lone band: fixed.
5. Runner failures: hollow_missing fixed with REACH; dim and silence need the runner patch.
6. sight.tally lines can never be spoken: not fixable here (ambient.py lists only machines with occupants); needs.md 10.
7. Junk saves raised every beat: fixed.
8. Smooth crown on a bare shaft: now a toothed collar gripped by both ribs and two talons.
9. Finder text cut off: hall and deck on one line, colour, reason and time on the next; checked in a populated panel picture.
10. Same dot for violet and green, dark and amber: the state is now in words; the tones are widgets.js's, needs.md 9.
11. Drum turned without power: stands below 0.05, as the server counts.
12. Broken drum stayed lit: its lights sink, by a marked workaround until devices.js does it.
13. Anchor cube visible: swallowed by a folded chitin root.
14. Low-poly cups: replaced by thorns on one thread of bone, every vial different.
15. Spine beside its foot: the foot leans with it and rises over its first joints.
16. Lectern unreadable: five coloured columns, a notch a tenth.
17. Spare bands invisible: one bracelet on the comb for each (st.bd).
18. Panel bars and 'Banded': bars are percent, the label is 'Heard, of those held'.
Proof: the new server checks fail on the old code; removing the hush, dead-record, carried-band or Keeper-distance guard turns them red. Client checks run the kind's build and frame in Node; five mutants (power gate, broken lights, dead sockets, bands, columns) each turn one red. They also caught a fault of my own: broken sockets glowed. The look itself (8, 13-15) was judged by eye from pictures.
The creative +0.2 alarm still seen on a free is manager.escaped, not the tally. needs.md items 3 and 5 are settled by the merge.

# First build

The Tally Spindle is built and live: seven files, six signed commits on fp/d3-tally, on factory-next 4bf2378. The drum counts only what bands report, raises the missing alarm, calls the Keepers' rounds, can be tangled, silenced or fooled once by a dropped band, and never reads a hidden player. In a real founded hive it read its captives, a dropped band answered for a lost one until the Keepers found it, and a band taken off went dark after a game day, with no error logged. Several suites fail: most of it is on factory-next too, except a registry check that hard-codes 14 live kinds (setting this one live breaks it) and two timing checks (see acceptance).

## Commits
- 230e27b Tally Spindle: the census that knows only what bands tell it (dev_tally.py, its row, its words)
- e798425 Tally Spindle: its own checks - dimming, the missing alarm, rounds, the decoy, the tangle, creative silence
- 4bafe22 Tally Spindle: the lyre of bone and the spindle of 240 vials (kind_tally.js)
- a5ca5ed docs: the Tally Spindle's page
- 89a5366 Tally Spindle: the row names its verbs and effects, and is live
- 5bec631 Tally Spindle: a stale round is closed by its reading; a drum that stands calls nobody

## Acceptance
- **test_hollow_kind --kind tally (runner of fp/wp31r, private tree)**: pass: 51 ok, 0 failed at first run; rerun rc 0 after the last code change; 6 skipped (it holds nobody). The runner is not merged and has no --world yet
- **real session, my own scene (runs/d3-tally/world_scene.py, seed 5)**: pass, no error logged. The work beat was driven directly, and the lost vial's record was put in by hand. Not seen in a real session: tangle, dim, silence, the panel. Two other seeds (7, 20261) founded no hive
- **test_hollow_castes2 (fp/wp23, private tree)**: pass, after it found a real bug: a stale round never closed
- **words, lines, panel, economy, devices, chores**: pass on the final commit
- **captive_mind --no-world, minds2, shaders, decks, route**: pass; the first three were run before the last commit (dev_tally.py work/read_rounds)
- **client gate (devkit run.py)**: pass: 9 draws, 13832 triangles near; 4 draws, 2188 far; largest light step 0.200
- **gallery, device and panel sheets (out/d3-tally/final)**: rc 0; pictures read; the tangled state was pictured separately (out/d3-tally/tangled). The panel picture shows an empty hive
- **test_hollow_registry**: FAIL: 11. Ten are on factory-next without my work; one is new with it: 'live_kinds(): the 14' hard-codes 14 live kinds, and tally is the 15th (any live kind breaks it)
- **test_hollow_controls_fuzz --kinds tally**: FAIL: 3 (F-8 and I-PREFIX need other kinds in the run; S4 calls a missing ECO._fail); the same 3 on factory-next with berth. The tally's own 60 walks pass
- **test_hollow_factory_client, test_hollow_framework2**: FAIL: 1 each, the same on factory-next
- **test_hollow_people --no-browser**: FAIL: 2 (Node module resolution), the same on factory-next
- **test_hollow_cantor2, timed lane**: FAIL: timing only. Mine: A12 3.87 and 3.55 ms against 3.0, and pure sections 3.61 s against 3. factory-next: one A12 failure at 3.15 ms, the other two passed there. The machine was under load; that the tally adds nothing is not shown
- **owncheck**: CLEAN (7 files); every commit signed; worktree clean

## Deviations
Drum axle at z 0.42, not 1.1: the count-room's wall would cut it. Drum raised above the anchor cube, spindle-shaped. Vial glass is one merged mesh, not instanced (allowed shader programs). 13832 triangles and 9 draws, inside the fixture class's limits but above the spec's 9k and 6. Extra log keys stray and free. A pinched-out vial relights after 90 s. Reasons in runs/d3-tally/design.md.

## Notes
Rerun test_hollow_kind (with --world) and castes2 once fp/wp31r and fp/wp23 are in factory-next, and A12 on a quiet machine. Other packages' failures and lessons are in runs/d3-tally/needs.md, shared doc text in doc_delta.md.
