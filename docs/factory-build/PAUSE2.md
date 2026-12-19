# PAUSE 2 - Dec 19, 2026, ~04:35 UTC: the owner paused the build for testing

"Pause and put everything that is 'done' into a branch that can be merged with main for testing, then stop/pause so that
it can be tested."

## Done (in the trunk `factory` and on the mainline `claude/bold-tesla-5qkxg2`, pushed)
Every package verified, repaired and merged: WP-01..12 (+10b), WP-13+20 (merged at the pause after its repair),
WP-14 (+ the travel hand-off 4ac9485), WP-15, WP-17 (+17b), WP-18 (+ 5af4673), WP-19; integration commit 5ae8ec6 on the
trunk (the stand-ins seat check and R-11 after WP-13+20). The mainline also merged origin/main (the shock-toggle commits:
the F6 inventory panel d978d2d, the display stand's Shock interval c2dfe2c).
NOTE: main has been taking PRs straight from the backup branches (wip/wp02, wip/wp06, wip/wp10, wip/wp11, wip/wp12,
wip/wp17, wip/factory - PRs #17-#37). Every non-merge commit those brought is in the mainline; merging the mainline into
main brings main to the verified final versions.

## Stopped (TaskStop) - how each resumes (plan/fp_packages.js v2 unless noted; base 'factory')
| job | run | state at the pause | resume with |
|---|---|---|---|
| wzugdmey4 (WP-13, WP-14 repairs) | wf_74aa1c33-68c | both finished; both MERGED | nothing (their second checks: the post-merge re-verify below) |
| wjs7do5a9 (WP-ECONZ build) | wf_17a3e4c9-2d9 | building: 30be72f (economy.scope) + WIP 7500940 (signed, saved at the pause) | runs/PAUSE2/resume_econz.json (resume note set; merge factory into fp/econz first) |
| wewdsypef (WP-16, WP-25, WP-26 builds) | wf_351969b6-2b9 | WP-16, WP-25 building (no commits), WP-26 queued | runs/PAUSE2/resume_16_25_26.json - recreate fp/wp16, fp/wp25, fp/wp26 from the factory tip first (they hold no commits) and set base_sha |
| wfley5thb (post-merge re-verify) | wf_66dea553-cab | WP-14's re-verifier reading (nothing written) | plan/post_reverify.js with runs/PAUSE2/resume_post_reverify.json (wp14, wp15, wp13, wp18, wp19, wp10b) |
| wx9glpuiz (v1img: the cocoon redraw) | wf_f265e4cc-5ed | builder reading (only allow.txt written) | runs/PAUSE2/resume_v1img.json - recreate fp/v1img from the factory tip first |

Unblocked by WP-13's merge and waiting: WP-21a (the spine), WP-22, WP-24 (launch notes in runs/launch/next_notes.py:
wp21a, wp22, wp24; wp21b after wp21a; docz after I-C), WP-27 (notes: wp27). Merge mainline (or origin/main) into the
trunk first at resume so new packages start from main's newer commits too.

## The flaky check (tests/test_hollow_plan_msg.py sec_place, WP-14's) - diagnosis at the pause
A diagnostic copy printed every condition over 7 runs: passing runs choose a cell whose stamp block is 480 and the write
reports now=1; failing runs choose a cell whose stamp block is 476 and the write reports now=0, queued=0, stamp=0 - the
target cell already held bone when place_blocks ran (place_blocks writes only where the world does not hold the block).
So the test's choice of cell (fin[] read last-wins from the published stamp's cells) does not match what the stamp put
there in those runs (its cell order differs run to run). Next: confirm whether the Stamper applies a chunk's cells in the
same last-wins order as the published stamp (a real inconsistency if not) or the test must pick the cell from the world
after the stamp. Routed to the WP-14 item of the post-merge re-verify.

## Machine state at the pause
No workflow, agent or test process running; the backup loop stopped after the final pass; WIP branches pushed;
the coordinator snapshot pushed to claude/bold-tesla-5qkxg2-wip/coord.
