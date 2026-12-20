# PAUSE 3 - Dec 20, ~03:00 UTC: the account's weekly usage limit (resets Dec 24, 23:00 UTC)

The owner: "Stop/pause now to stop for the limit so the system can resume, ensuring you'll be able to resume EXACTLY as
you were before from a few days of idle."

Every agent stopped at the limit (Dec 19, ~12:40-12:55 UTC). Nothing runs now: no workflow, agent, test or backup loop.

## What is safe where

* **The trunk `factory` = 3756b6c** (local, and on GitHub as `claude/bold-tesla-5qkxg2-wip/factory`). Since the
  mainline push e96b79d it holds: the mainline merged back (acbfebd), PAUSED.md removed (380301b), **the economy closer
  fp/econz** (e5e65e2), the Dec 19 decisions (84707c1), the words allow-list for them (1a6ce4f), **WP-15's post-merge fix
  fp/wp15-r2** (3756b6c). Trunk suites green after each merge (runs/trunk/merge_econz.out, merge_wp15r2.out).
* **The mainline `claude/bold-tesla-5qkxg2` = e96b79d** (unchanged since the owner's test branch; origin/main 333b259 is
  its ancestor). The next mainline push merges the trunk (it then drops the old PAUSED.md).
* **Every package branch** is committed, signed and backed up as `claude/bold-tesla-5qkxg2-wip/<id>`; the two repairs
  that had uncommitted edits were saved as signed WIP commits (fp/wp24 03b2374, fp/v1img c2aa647).
* **The coordinator's scratchpad** is on `claude/bold-tesla-5qkxg2-wip/coord` (restore: docs/factory-build/README.md
  step 3b, or plan/RESUME.md).

## Where each package stopped, and how it resumes (exact launch files in this folder)

| package | done | stopped in | resumes with |
|---|---|---|---|
| WP-21a (panels into the game, session clock, RX rule, fuzz) | build, verify (FAIL 10, 2 boundary) | repair: all 10 fixed in commits 9d394fb..45707e2 (incl. the quiet crown-off under the holds.py amendment); acceptance, report, repair_report.json not done | resume3_A: repair (resume note) -> re-verify -> repair 2 |
| WP-22 (Cantor v2) | build, verify (FAIL 15), repair (all 15) | re-verify never ran | resume3_A: re-verify -> repair 2 |
| WP-24 (captive minds v2) | build, verify (FAIL 9, 1 boundary) | repair: findings 1-9 committed + WIP 03b2374 (HollowEscape plan start), unproved | resume3_A: repair (resume note) |
| WP-16 (growth and decline) | build, verify (FAIL 7, 2 boundary), repair | re-verify never ran | resume3_B: re-verify |
| WP-25 (decks, conduits, map) | build, verify (FAIL 10, 1 boundary), repair | re-verify never ran | resume3_B: re-verify |
| WP-26 (chores, fx, sound) | build, verify (FAIL 7, 1 boundary), repair | re-verify never ran | resume3_B: re-verify |
| V1IMG (the cocoon redrawn open) | build, verify (FAIL 4: clipping) | repair: f6e359e + WIP c2aa647; findings 2-4 unfinished | resume3_B: repair (resume note) |
| WP-27 (picture tools v2) | build, verify (FAIL 11, 3 boundary) | repair never started | resume3_B: repair |
| WP-14 fix 2 (fp/wp14r3: flakes + births clear of hives) | build | verify never ran | resume3_C (base fp/wp14-r2): verify |
| post-merge re-checks | WP-14 (-> wp14r3), WP-15 (merged 3756b6c) | WP-13 re-verify stopped before its verdict; WP-18, WP-19, WP-10b never started | resume3_D: post_reverify.js |

Launch (one Workflow per file; four run together, at most 7 agents):

```
Workflow({scriptPath: '<scratchpad>/factory/plan/fp_packages.js', args: <runs/PAUSE3/resume3_A_21a_22_24.json>})
Workflow({scriptPath: '<scratchpad>/factory/plan/fp_packages.js', args: <runs/PAUSE3/resume3_B_16_25_26_v1img_27.json>})
Workflow({scriptPath: '<scratchpad>/factory/plan/fp_packages.js', args: <runs/PAUSE3/resume3_C_wp14r3.json>})
Workflow({scriptPath: '<scratchpad>/factory/plan/post_reverify.js', args: <runs/PAUSE3/resume3_D_post_reverify.json>})
```

fp_packages.js now takes `prerepair` and `prereverdict` (besides `prebuilt`, `preverdict`, `resume`): a finished stage is
reused, never redone (fp_packages.v2.js is the copy before this change). Pass the JSON object itself as `args`.

## Before launching (at the resume)

1. Restore (fresh container): docs/factory-build/README.md steps 1-3b; `git fetch origin
   '+refs/heads/claude/bold-tesla-5qkxg2-wip/*:refs/remotes/origin/wip/*'`, then recreate `factory` from
   origin/wip/factory and each `fp/<id>` from origin/wip/<id> with its worktree `.claude/worktrees/fp-<id>`
   (plan/recover.sh lists heads). If the container survived, everything is in place.
2. Check main: if origin/main moved, merge it into the trunk first (as at the second resume), then merge factory into the
   package branches whose repair resumes (fp/wp21a already holds factory up to 1a6ce4f; its allow.txt notes
   `owncheck --base factory`).
3. Restart the backup loop (`plan/backup_loop.sh 900 4`, background, 2-hour cap; restart while branches move) and the
   results watcher (`plan/tools/watch_runs.py <ids>` under Monitor).

## After these, in order (briefs in runs/launch/next_notes.py)

* Merge as each passes (signatures, owncheck, merge-tree, trunk_suites.sh): econz-dependent order holds - WP-22 after the
  economy closer (done) with the seam fixed in WP-22's repair; WP-14r2 + WP-14r3 together.
* Then launch: **nopreg** (after WP-21a merges, before WP-23), **WP-21b** (after WP-21a), **WP-23** (after WP-22),
  **v1txt** (after V1IMG and WP-24), **pads**, **clip**, **wp15r3**, **docz** (the I-A..I-C docs closer).
* Then phase I-E: WP-28, WP-29, WP-30, WP-31, WP-32 (the gate); then the device waves D1-D6 (33 kinds), pushing the
  mainline after each wave; then Z1-Z7; at "Final tour, cleanup, push, summary" push and STOP for the owner.

## Coordinator decisions made this round (binding; in decisions.md, trunk 84707c1)

The Throatway car one full size and the trachea r 1.0 where clear (swelling round the car, never a sac); growth buds a
matte ridged knot, never an egg or dome, nothing hatches; where a unit's hand goes (named service points only, never her
chest, abdomen, hips or any intimate part; else arm's length or watching); no pregnancy and no birth anywhere in the
Hollow (wp14r3 did births; nopreg does the rest); WP-21a's narrow ownership amendment for holds.py.
