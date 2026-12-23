# WP-D5.2 consoler: report after the repair

17 of the verdict's 18 findings were real and are fixed at the root; the 18th (panel values over 0.3 ms) did not reproduce when timed in the timed lane. The fixes hold: for the server faults and the arm's clearance a check turns red without the fix; the look was judged by measuring tools and pictures. The per-kind runner has 0 failures. Seven shared suites are still not green: on faults in files of other packages, on time limits, and on a panel scene without a voice-reed. The care-twin part of the fuzz judged no verb of this kind.

## Commits of the repair
* d2c794d5 Merge factory-next into fp/d5-consoler: what kits, kitc and the shared suites gained
* 2be84a12 Merge factory-next into fp/d5-consoler: the per-kind runner
* f4c8fb0a WP-D5.2 consoler: her calm out of the world, a failing body, a care that is no sabotage, one reed for one voice
* 81a0dc67 WP-D5.2 consoler: a broken record heals, and an empty bench hums low at once
* cab4233f Merge factory-next into fp/d5-consoler: one lock a place, lock_is_open
* 7883f6bf WP-D5.2 consoler: one grown animal round her, its hand over hers and never through her
* 95b29f23 WP-D5.2 consoler: the clearance of its arm held by a check, the hand down on the plates with nobody there
* bc456b40 WP-D5.2 consoler: its page says what was built
* 18542f1a Merge factory-next into fp/d5-consoler: the shared suites count live kinds, a broken machine goes dark, her time out of the world
* a8400606 WP-D5.2 consoler: her right hand lies where its arm can reach
* 6a891fe5 WP-D5.2 consoler: one frame's light step holds for what is seen

## Acceptance (logs in logs/)
* **test_hollow_kind --kind consoler (the runner in factory-next at edca05be, its last change b7de72e5)**: 0 failures, at HEAD; and on FUZZ_SEED 3, 7, 11, 19, 42 one commit earlier (before the light-step fix in kind_consoler.js). G4 is green too.
* **own checks, tests/kinds/consoler.py (inside that runner)**: ok; new ones: out-of-world comfort, failing body, one reed one voice, healed records, song leaves nothing to find, arm clearance in Node
* **device kit look/check_fit.py (3 heights, 4 outfits, 6 modes)**: 0 failures at HEAD (at the verdict: 3 of 4 gates failed)
* **device kit look/check_pose.py**: 0 failures, after a fix: her right hand missed its point by 78.6 mm, now 12.4
* **device kit client/run.py**: 0 failures at HEAD: 5 draws near, 2 far, 0 bytes a frame, largest glow step 0.200
* **device kit mind/check_mind.py**: 0 failures
* **test_hollow_devices**: ok at HEAD, after a fix: this kind's reeds stepped 0.272 in a frame against 0.25 in the merged suite
* **test_hollow_shaders --kinds; lines; words; standins --kind; captive_mind --no-world; people --kind --no-browser; minds2 --no-world; creative; saves; devices_ground; panel_ground**: ok
* **test_hollow_registry**: 1 FAILED, not this package's file: kindspec._event imports life.mind, so the first live row with mind.events breaks the clean-import check (needs.md A2)
* **test_hollow_panel --kind, test_hollow_panel_kind --kind, device kit panel/gate.py**: FAILED on one thing: 'loot reed never offered', because the suite's scene has no voice in the tray (needs.md A3); the act is judged by the own checks. 1 failure in each
* **panel values pass, probe3 in the timed lane**: CPU medians: held 0.135 ms, machine 0.134, hive 0.084, tamper 0.186, looks 0.066 (limit 0.3)
* **test_hollow_factory_client --kind**: 1 FAILED: the suite imports poses.js without poses_all.js (needs.md C). In an earlier run on a loaded machine the kind memory also missed a time limit (0.065 against 0.05 ms); not again
* **test_hollow_controls_fuzz --kinds consoler**: 3 FAILED: S4 dies on economy._fail, which does not exist, so I-CARE judged 0 verbs: the fuzz has NOT judged this kind's care twins
* **test_hollow_cantor2**: 4 FAILED: the same clean import (A2), two decision times (3.57 and 3.31 ms against 3.0) and the suite's own time (3.64 s against 3). The time limits failed at factory-next too when the builder compared; I did not compare again
* **test_hollow_economy**: 1 FAILED: its own time limit (3.65 s against 3 s); everything else ok
* **test_hollow_castes2**: NOT RUN: not in factory-next
* **test_hollow_kind --world**: NOT RUN: the runner's page names the option, the program refuses it
* **captive_mind and minds2 with the world**: NOT RUN in the repair (run with --no-world only)
* **devices gallery, all sheets**: at HEAD: no failed automatic gate; consoler.png, the rows and the five panel pictures read; review.md ticked with notes, the other kinds' effects left unticked
* **people gallery, holds**: 6 Consoler rows read; drawn before her right hand was moved 7 cm. Its stand-in pair there was not read (the stand-in cell of the devices gallery was)
* **owncheck, signatures, worktree**: CLEAN (7 files); every commit signed; clean

## Findings
* 1 comfort lost out of the world: confirmed, fixed (the sitting record and catch_up); without it 3 own checks are red.
* 2 and 13 panel untrue while her body fails: confirmed, fixed: hand back, silent, rates 0, and the panel says so; mutation 3 red.
* 3 reeds lock left a sabotage trace: confirmed, fixed (found=0.0); mutation red.
* 4 one reed served every voice: confirmed, fixed (proc.reed_of, changed at the bank); mutation 2 red.
* 5 panel values over 0.3 ms: not reproduced; re-timed twice in the timed lane, every tab under the limit (highest: tamper, 0.268 then 0.186 ms). No change of code was made for it.
* 6 page mistakes: confirmed, page rewritten (four phrases, five draws, seat, stopped and jammed looks).
* 7 hand through her arm: confirmed, fixed: laid out over her forearm, at least 2.09 cm clear; a Node check holds it, two mutations red.
* 8 to 12 hood, cuff, feet, skirt, brown stool block: confirmed, fixed; check_fit went from 3 failed gates to 0. The verdict proposed a narrowed stump; I raised the seat to 0.90 m instead, because block, calves and skirt do not all fit at 0.64.
* 14 look: rebuilt as one animal with one long spine as its hood.
* 15 violet read white: confirmed, fixed.
* 16 jammed, stopped and without power looked alike: confirmed, fixed; a new st.jam key.
* 17 check_fit omitted from the report: confirmed; run, in report.md, review.md redone.
* Found besides: a broken save record raised every second (now heals); her right hand out of reach by 8 cm; the reeds' light step 0.27.
* Open: needs.md A2 (kindspec import), A3 (panel suite's tray), C (poses_all.js), E (economy._fail), G (consoler:4 stands in a mirrored alcove, so its figure would be drawn inside the wall there; the proposed anchor is not proven). 'Load on her' reads 1.00 AT THE LIMIT at normal work: panel_math's scale (A4). Bone is 17 % of its pixels against the guide's 10-15; the back is plainer than the front.

## Deviations
The seat is at 0.90 m on a saddle over a plinth, not at 0.64 m with a narrowed stump as the verdict proposed. One st key beyond the stub: jam. 13,460 triangles near (declared 13,500; class limit 14,000; sketch 7,000). factory-next was merged four times, never rebased.

## check_fit.py at HEAD
```
# hrun d5-consoler light 300 :: python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/check_fit.py consoler --repo /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d5-consoler --modes endure,resist:1,calm,despair:0:
# cwd /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d5-consoler  root /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d5-consoler  queued 2026-12-23T11:59:48+00:00
# start 2026-12-23T11:59:48+00:00 on light5
ok   the kind builds and runs, the pose is registered (no errors)
     223524 points of the machine within her reach, 864 moments; seat at (-0.10, 0.90, -0.12)
ok   no solid part of the machine deeper than 20 mm inside her body
     touching her (allowed): sinew | thigh (sat on) 4.6 cm; bone | shin+foot (stood on) 4.5 cm; bone (moving) | hand (holds on) 1.9 cm; bone | thigh (sat on) 1.3 cm
ok   nothing stands through her skirt's cloth

what she rests on (calm; m from the hand, the back, the soles to the nearest solid thing; aim for < 0.02, soles too):
  1.50 m, state 1   hand L 0.068 bone (moving)      hand R 0.005 bone (moving)      back 0.077 sinew              soles 0.04 / 0.04 over bone
  1.50 m, state 2   hand L 0.167 sinew              hand R 0.005 bone (moving)      back 0.077 sinew              soles 0.04 / 0.04 over bone
  1.67 m, state 1   hand L 0.066 bone (moving)      hand R 0.004 bone (moving)      back 0.082 sinew              soles 0.01 / 0.01 over bone
  1.67 m, state 2   hand L 0.188 bone (moving)      hand R 0.004 bone (moving)      back 0.082 sinew              soles 0.01 / 0.01 over bone
  1.92 m, state 1   hand L 0.067 bone (moving)      hand R 0.003 bone (moving)      back 0.090 sinew              soles -0.03 / -0.02 over bone
  1.92 m, state 2   hand L 0.084 bone (moving)      hand R 0.003 bone (moving)      back 0.090 sinew              soles -0.03 / -0.02 over bone
ok   both soles within 4.5 cm of what carries them at every height

0 failure(s)
# rc=0  43s (after 0s in the queue)
```

# First build (superseded where it differs from the above)
 (superseded where it differs from the above)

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
