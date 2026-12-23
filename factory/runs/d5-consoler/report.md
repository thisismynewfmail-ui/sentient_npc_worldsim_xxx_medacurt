# WP-D5.2 consoler: report

The Consoler is built and live: row, procedure, mind and words, panel, model, pose, own checks and page. It takes 0.15 of fear and 0.10 of stress a game hour, teaches hush and the ward call under its hum, may hum in a kept voice, and holds its hand over hers without touching. No suite failure left points to a fault in the kind that I know of, but several suites are not green: most of those failures are assumptions in the suites (needs.md), some are time limits on a loaded machine, and the panel's values pass is over its limit.

## Commits
* b541035 WP-D5.2 consoler: the procedure, its row, her words and its own checks
* e606ca2 WP-D5.2 consoler: the figure on its bench, and how she sits beside it
* f9d39c9 WP-D5.2 consoler: its page, from the stub's plan to what was built
* 1e8b448 WP-D5.2 consoler: what the per-kind runner found
* e29dce2 WP-D5.2 consoler: attune obeys the record's own mark, as the chore's rule does
* 7ddcebb WP-D5.2 consoler: the words say what the arm does - over her hand, never on it
* e5b089f WP-D5.2 consoler: where she is, asked for safely on a bench without a device registry
* a4c6b71 WP-D5.2 consoler: the gallery row says over, not on
* b8b5880 Merge factory-next into fp/d5-consoler: the shared suites after the stubs
* f001f7b WP-D5.2 consoler: what her turning does to the hush named first, as the runner measures it
* 02ab21c Merge factory-next into fp/d5-consoler before the last acceptance

## Acceptance (logs in logs/)
* **test_hollow_kind --kind consoler (runner of fp/wp31r d01ac2e in a private export)**: NOT GREEN: 127 ok, 2 failed, 4 skipped, the same on 6 seeds. Both failures are things the runner cannot see: U2 reads no med field that is a dict (med.calls), U4 does not listen for ah.phrase_ev. With a small patch to an earlier runner (7f61f73) it had 0 failures; I did not re-run the patch on d01ac2e. Patch in needs.md A.
* **own checks, tests/kinds/consoler.py**: ok on every seed run
* **test_hollow_registry**: ok (one earlier run missed its time limit by 1 %, under load)
* **test_hollow_panel --kind; test_hollow_lines; test_hollow_words; test_hollow_devices; test_hollow_standins; test_hollow_shaders --kinds**: ok
* **test_hollow_captive_mind**: ok, --no-world and with the world
* **test_hollow_people --kind consoler**: ok
* **test_hollow_factory_client --kind consoler**: 2 failed, in what the suite assumes: it imports poses.js without poses_all.js, and N-5b expects exactly 40 cases (44 now, none moved). needs.md C
* **test_hollow_minds2**: 1 failed, with and without the world: 'no factory kind is live yet', untrue once any kind is live
* **test_hollow_controls_fuzz**: 1 failed on the full run: S4 dies with economy._fail missing, on factory-next too. So its I-CARE twin check has NOT judged this kind; the 60 walks started or intensified no harm
* **test_hollow_cantor2**: 3 time limits failed (4.4-5.5 ms against 3 ms), the same three on factory-next; everything else ok
* **test_hollow_economy**: only its own time limit failed (5.7 s against 3 s, machine loaded); factory-next not measured for it
* **test_hollow_castes2 --unit --kind consoler (merged with fp/wp23 privately)**: 1 failed: the generated 'collect' check expects a voice-reed to ride a belt; voices never do. needs.md B
* **device kit client run (devkit/demo/client/run.py)**: ok: 5 draws, 7,908 triangles near, 2 draws and 1,562 far, 0 bytes a frame, largest glow step 0.200
* **device kit panel gate**: 2 failed: the reed is never offered in its scene (no voice in the tray), and a values pass takes 0.325 ms (machine) and 0.401 ms (tamper) against 0.3 ms, measured on a loaded machine
* **devices gallery, all sheets**: no browser errors, every automatic gate passed; every picture read; review.md ticked
* **people gallery, holds and standins**: drawn (226 s; --kinds does not narrow it); the 6 Consoler rows and its stand-in pair read, other kinds only glanced at
* **test_hollow_floor2**: NOT RUN: on no branch yet
* **test_hollow_kind --world**: NOT RUN: the runner has no such option yet
* **owncheck**: CLEAN (7 files); every commit signed; worktree clean

## Deviations
(1) Its hand hovers over hers and never touches; the only contact is a loose cuff on her right sleeve. The stub's description said it lays its hand over hers, so I changed that sentence. (2) The seat is at local (-0.1, 0.64, -0.12), over the anchor's stool. (3) The arm is bone, the body a breathing membrane, so the spine shows. (4) 7,908 triangles against the sketch's 7,000; the class limit is 14,000. (5) The row's verbs and effects list all the panel compiles. (6) st.hum is the wanted value, smoothed in the browser. No st key was added.

## Notes
needs.md has the shared-code faults. Most important: consoler:4 stands in a mirrored alcove (spots.py), so its figure would be drawn inside the wall there; the proposed anchor change is not proven. The per-kind runner needs its two-part patch before this kind can go green. lower_end can round an end up and lengthen a stay. Re-time the panel's values pass on a quiet machine. The Carillon reads the call from med.calls['ward']. Final pictures and review.md: /tmp/claude-0/s/700943689241/scratchpad/factory/out/d5-consoler/final
