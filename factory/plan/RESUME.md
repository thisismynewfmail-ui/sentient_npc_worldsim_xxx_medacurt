# The factory build: how it is run, and how to resume it after a pause

> **Latest pause: Dec 20 ~03:00 UTC, the account's weekly usage limit (resets Dec 24, 23:00 UTC).** Where every package
> stopped and the four exact relaunches: `runs/PAUSE3/README.md` (in the repo: `docs/factory-build/PAUSE3.md`). Steps 1-3
> below are unchanged; the earlier pauses' records are runs/PAUSE2 and runs/PAUSE.

The Hollow's underground factory (33 new device kinds, the three-deck generator v2 and its framework) is built
package by package from the committed design set in `docs/factory-design/` (binding: `design/decisions.md`; the work
plan: `design/plan.md`). This folder is the build's resume kit: everything a coordinator needs to pick the work up in
a fresh container after days of inactivity, when nothing local survives (the cloud container is reclaimed; only what
is pushed to `claude/bold-tesla-5qkxg2` remains).

| path | what |
|---|---|
| `STATUS.md` | the coordinator's board as of the last push: every package's state, what is merged and pushed, what comes next, residues routed to later packages |
| `kit/fp_packages.js` | the Workflow script: one builder per package in its own worktree, then an adversarial verifier (never the builder), then a repair round if the verdict is FAIL |
| `kit/bin/hrun`, `kit/bin/owncheck.py` | the run wrapper (lanes, locks, logs; plan Appendix C) and the file-ownership check |
| `kit/recover.sh` | after a container restart: saves every package worktree's uncommitted work as a signed WIP commit, lists heads and reports |
| `kit/sync_kit.sh` | refreshes this folder from the coordinator's scratchpad before each push |
| `kit/backup_wip.sh`, `kit/backup_loop.sh` | the backup of the work in flight to the `claude/bold-tesla-5qkxg2-wip/*` branches (below) |
| `kit/coord_snapshot.sh` | the coordinator's scratchpad state (reports, verdicts, finished stages, scripts) for `claude/bold-tesla-5qkxg2-wip/coord` |
| `kit/plan/`, `kit/design_tools/` | the planners' data and prototypes the design set refers to (`proto_amended/`, `check_selection.py`, ...) |
| `runs/<package>/` | each merged package's builder report, verdict, repair notes and `doc_delta.md` (the docs text the phase closers and WP-Z5 fold into the shipped docs) |

## Branches

* `claude/bold-tesla-5qkxg2` - the only branch pushed. At every push it is a `--no-ff` merge of the trunk, so its tree
  equals the trunk's: the last "Merge factory: ..." commit's second parent is the trunk commit that was pushed.
* `factory` - the trunk (local). Packages merge into it as they pass verification. Package branches `fp/<id>` (worktrees
  `.claude/worktrees/fp-<id>`) start from it; verifiers use detached worktrees `v-<id>`.

## Resume in a fresh container

1. Check out the pushed branch: `git fetch origin claude/bold-tesla-5qkxg2 && git checkout claude/bold-tesla-5qkxg2`.
2. Recreate the trunk from the last pushed merge and its worktree:
   `M=$(git log -1 --first-parent --merges --grep='^Merge factory' --format=%H); git branch -f factory "$M^2";`
   `git worktree add .claude/worktrees/factory-trunk factory`.
3. Recreate the coordinator's scratchpad at the path the design set names (`/tmp/claude-0/s/700943689241/scratchpad`;
   if the session's scratchpad is elsewhere, symlink that path to it), then fill it from the repository:
   ```
   F=/tmp/claude-0/s/700943689241/scratchpad/factory; K=docs/factory-build
   mkdir -p $F/design/tools $F/plan/bin $F/runs $F/out $F/tmp
   cp -r docs/factory-design/design/. $F/design/ && cp $K/kit/design_tools/*.py $F/design/tools/
   cp docs/factory-design/architecture_brief.md $F/ && cp docs/factory-design/maps/map_*.md $F/
   cp $K/kit/*.js $K/kit/*.sh $K/README.md $F/plan/ && mv $F/plan/README.md $F/plan/RESUME.md
   cp $K/kit/bin/hrun $K/kit/bin/owncheck.py $F/plan/bin/ && chmod +x $F/plan/bin/hrun $F/plan/*.sh
   cp -r $K/kit/plan/. $F/plan/ && cp -r $K/runs/. $F/runs/ && cp $K/STATUS.md $F/runs/STATUS.md
   ```
3b. Restore the coordinator's own state - every package's reports and verdicts, the finished stages of any workflow that
   was stopped, the scripts - from its backup branch (pushed at every pause):
   ```
   git fetch origin claude/bold-tesla-5qkxg2-wip/coord && git archive FETCH_HEAD factory | tar -x -C /tmp/claude-0/s/700943689241/scratchpad/
   chmod +x $F/plan/bin/hrun $F/plan/*.sh
   ```
   It holds runs/PAUSE/ when the build was paused: README.md there names the exact Workflow launches that resume every
   package where it stopped (resume_fp_packages_N.json, resume_art_pass.json), and runs/STATUS.md the paused state.
4. Check commit signing (`git config commit.gpgsign` is `true`; every commit must carry a `gpgsig` header) and the
   attribution lines the session requires.
5. Read `STATUS.md` ("Next rounds") and the plan's section for each next package; create its worktree
   (`git worktree add -b fp/<id> .claude/worktrees/fp-<id> factory`) and launch the Workflow script with
   `{base: 'factory', packages: [{id, title, base_sha, verify: 'full', extra}]}` (`extra`: the coordinator's notes -
   what is merged that the package builds on, what it reads read-only from unmerged branches, the quality bar).
6. As packages pass: check signatures, merge into `factory` (`--no-ff -S`), run the quick suites through `hrun`, and at
   every phase or wave boundary merge `factory` into `claude/bold-tesla-5qkxg2`, run the quick suites there, refresh this
   kit (`kit/sync_kit.sh`, committed on the trunk first so both trees stay equal) and push.

## Work in flight: the backup branches

With the owner's approval (Dec 18) the work in flight is backed up to GitHub every 15 minutes by `kit/backup_loop.sh`
(one pass: `kit/backup_wip.sh`; committed state only, never forced, a branch with an unsigned commit skipped):

| local branch | backup on GitHub |
|---|---|
| `factory` (the trunk, which runs ahead of the last push between waves) | `claude/bold-tesla-5qkxg2-wip/factory` |
| `factory-gen` (WP-02, until it merges) | `claude/bold-tesla-5qkxg2-wip/wp02` |
| `fp/<id>` (every package not yet merged into the trunk) | `claude/bold-tesla-5qkxg2-wip/<id>` |
| the coordinator's scratchpad (at every pause) | `claude/bold-tesla-5qkxg2-wip/coord` |

To resume after a pause that fell mid-wave, restore them before step 5:
```
git fetch origin '+refs/heads/claude/bold-tesla-5qkxg2-wip/*:refs/remotes/origin/wip/*'
git branch -f factory origin/wip/factory            # if it is ahead of the trunk recreated in step 2 (it normally is)
for r in $(git for-each-ref --format='%(refname:short)' refs/remotes/origin/wip/ | grep -v '/factory$'); do
  id=${r##*/}; b=fp/$id; [ "$id" = wp02 ] && b=factory-gen
  git branch -f "$b" "$r" && git worktree add ".claude/worktrees/fp-$id" "$b"     # (WP-02's worktree: factory-gen)
done
```
then relaunch each such package with a `resume` note (the builder reads its own commits and `runs/<id>/` first and
finishes the work; a package whose builder had finished gets `prebuilt` and goes straight to verification). Uncommitted
work from the last minutes before the pause is the only thing a pause can lose; in a container that survived (a
restart, not a wipe) run `kit/recover.sh` first, which commits it as signed WIP. After a package is merged, its backup
branch is left as it is (it is contained in the trunk's); the owner decides when to delete the backup branches.

## Ground rules every agent gets (plan section 5)

Python always `PYTHONDONTWRITEBYTECODE=1 python3 -B` (never `-I`); the 148 tracked `.pyc` files are never committed;
suites through `hrun` (heavy suites serialized on two core lanes, one browser at a time); tool output outside the
repository; explicit `git add` paths only; signed commits with the attribution lines; edit only the files a package
lists. The content boundaries of `decisions.md` override everything: nothing sexual or reproductive; clothing never
taken and the Lavage dry; adults only; no device kills, maims or leaves a lasting mark; intimate parts never touched;
neutral poses; no player verb starts or intensifies harm.
