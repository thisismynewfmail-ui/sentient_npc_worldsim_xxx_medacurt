# The factory build: how it runs, how it stops, how it goes on

The Hollow's underground factory (33 device kinds, the transport system, halls, minds, a living loop) is built package by
package from the design in `docs/factory-design/` (binding: `design/decisions.md`; the plan: `design/plan.md`; the transport:
`design/transport.md`). One main session coordinates and merges, sixteen helper sessions build and check packages, each on a
machine of its own. This file says what lies where and how the whole thing goes on after a stop of any length.

## To go on after a stop

**The owner writes `continue...` in the main session. Nothing else is needed.** The main session then does this:

1. `bash /tmp/claude-0/s/700943689241/scratchpad/factory/plan/cloud/recover_main.sh`. When its container is a new one, that file is not
   there yet:
   ```
   git fetch origin claude/bold-tesla-5qkxg2-wip/coord && git show FETCH_HEAD:factory/plan/cloud/recover_main.sh > /tmp/recover_main.sh
   bash /tmp/recover_main.sh
   ```
   It rebuilds from GitHub what is missing (briefs, tools, reports, branches, worktrees), touches nothing that exists, starts nothing,
   and prints everything there is to start again:
   packages of the main machine (the Workflow script and the JSON file with its arguments), direct agents (whom to write, or the
   prompt for a successor), the helper sessions, the background jobs, and where the coordinator itself had stopped
   (`runs/RESUME_NOW.md`).
2. The text of `plan/cloud/continue_message.txt` goes to each helper session (`plan/cloud/sessions.json`). Each runs
   `plan/cloud/recover.sh <its number>`, which does the same for its machine, and launches what it prints.
3. The coordinator goes on with `runs/RESUME_NOW.md`.

A helper session that no longer exists is replaced by a new one with `plan/cloud/prompts/farm_<N>.md` as its first message. A main
session that no longer exists: a new session on this repository does step 1 and is the main session from then on (write its id
into `plan/cloud/sessions.json`).

What goes on *exactly* where it stood, and what does not:

* A finished stage (build, check, repair) is never done again: its report is on file, and the arguments say so.
* A stage that was cut off goes on from its commits, its unfinished edits (saved as a patch beside its reports), its notes and its
  last sixty steps (`runs/<id>/resume_note.md` names them all).
* A check that was cut off starts afresh: a half-finished judgement is worth nothing, the probes it wrote are kept.
* Test runs, pictures and logs of the old machine are gone. Whoever needs one makes it again.

## To stop

A stop comes only from the owner. At a limit or a restart nobody has to do anything: every machine puts its commits, unfinished
edits, stages, notes and last steps on GitHub every 12 to 15 minutes, so at most that much of unsaved typing is lost.

On the owner's word the main session sends `PAUSE` to the helpers; each stops its workflows, runs `plan/cloud/pause.sh <N>` until
it prints `SAVED`, and ends its turn. The main session stops its own workflows and agents and runs `plan/cloud/pause_main.sh`, which
puts the exact state on GitHub, compares it file by file, and prints `SAVED` or what is not.

## What lies where

| on GitHub | what it is |
|---|---|
| `claude/bold-tesla-5qkxg2` | **the hive branch**: finished, tested work, ready to be merged into `main` at any time. Only ever moved forward |
| `claude/bold-tesla-5qkxg2-wip/factory` | the trunk: packages that have passed their independent checks |
| `claude/bold-tesla-5qkxg2-wip/factory-next` | the preview: the trunk and the newest tested state of everything else; new branches start here, and the hive branch takes a tested commit of it |
| `claude/bold-tesla-5qkxg2-wip/<id>` (`-b2`, `-b3` ...) | one package's branch; the highest number is its newest state (nothing is ever pushed by force) |
| `claude/bold-tesla-5qkxg2-wip/<id>-notes` | that package's reports, stage, last steps and unfinished edits |
| `claude/bold-tesla-5qkxg2-wip/farm-<N>` | what helper machine N carries for packages without a branch of their own; `factory/refs.txt` names their commits |
| `claude/bold-tesla-5qkxg2-wip/coord` | the coordinator's folder: briefs, handbook, tools, every report, the state of the main machine |
| `claude/bold-tesla-5qkxg2-wip/wp28` | **not the factory's**: the owner's own work under a name that looks alike. The package WP-28 is `wp28-b2` |

In the coordinator's folder (`F` = `/tmp/claude-0/s/700943689241/scratchpad/factory`; `factory/` on `wip/coord`):

| path | what |
|---|---|
| `runs/STATUS.md` | the board: what is merged, what is open, every decision with its time |
| `runs/RESUME_NOW.md`, `runs/TASKS.md`, `runs/gate_state.md` | what the coordinator is doing, the task list, the suites of the newest candidate |
| `runs/<id>/` | a package: brief, notes, reports, verdicts, `stage.json`, `resume_args.json`, `resume_note.md` |
| `runs/agents/<name>/` | a direct agent: its task word for word, messages to it, its last steps |
| `plan/cloud/` | the machines (`machines.json`, `sessions.json`, `REMOTE.md` for the helpers) and the scripts to pause, recover, push and keep in step |
| `plan/fp_packages.js`, `plan/post_reverify.js`, `plan/wave_close.js`, `plan/halls_direct.js` | the workflows: build, check and repair a package; check what is merged; close a wave; give the halls their looks |
| `plan/bin/hrun`, `plan/tools/` | the runner for suites (lanes, priorities, logs) and the small tools; `docs/factory-build/kit/` holds a copy of the scripts as of the last push |

## How the work is done

One builder per package, on a branch and worktree of its own; then checkers who did not build it and try to break it (server and
mind; browser and pictures); then repair and another check, until it passes. Passed packages merge into the trunk in the order of
what they build on, the trunk into the preview, and a tested commit of the preview into the hive branch.

Rules for everybody: Python always as `PYTHONDONTWRITEBYTECODE=1 python3 -B` (148 compiled files are tracked in this repository
and never committed again); suites through `hrun`; explicit paths in `git add`; every commit signed, with the attribution lines of the
session that makes it; never a forced push; never a push to `main`; no pull request unless the owner asks for one.

The content boundaries in `design/decisions.md` come before every other wish: nothing sexual or reproductive anywhere; clothed adults
only; no gore, no death, no lasting harm by any device; intimate parts never touched; neutral poses; no human skulls, faces or
bodies in the machinery or on a transport rack; the player's controls only inspect, care, sabotage, release, loot or change looks.

## The way to the end

Packages pass and merge; waves 1 to 6 of the devices and wave 7 (the Works: the transport's machines) close one after the other, each
with a push to the hive branch; the halls get their looks; the closing checks run over the whole (balance, performance, a visual tour,
documentation). Then one last push, and everything stops for the owner to look at it by hand. The backup branches stay until the
owner says what is to be deleted.

## What is saved, and what is not
Saved on every pass, on every machine: the commits; the unsaved edits of each package's worktree (runs/<id>/uncommitted.patch) and of trial trees (runs/<id>/other_trees/); the stage, the reports, the last steps of an agent that was cut off; the small text files that the notes name outside the report folders
(plan/tools/named.py: runs/<id>/named/, put back at the same paths by the recover scripts). Not saved, since they are made again: pictures, logs, worlds, staged copies of the game, runs that were cut off (they are no results). `python3 -B plan/tools/check_refs.py` lists what the notes name and GitHub lacks.
