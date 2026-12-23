# WP-D3.2 tally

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
