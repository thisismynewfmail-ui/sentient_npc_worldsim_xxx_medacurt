# The device builders' handbook - rules for its writers

33 builders start soon, one per new device kind of the Hollow factory (plan.md section 2, the device waves). Each works alone, in its own context, in its own
worktree, and fills seven stub files for one kind: `sentient/hollow/kspec/<key>.py`, `dev_<key>.py`, `klines/<key>.py`, `tests/kinds/<key>.py`,
`web/js/hollow/kind_<key>.js`, `pose_<key>.js`, `docs/hollow-kinds/<key>.md`. Your section must save every one of them the hours of finding out how things
REALLY work today: exact names, signatures, units, call order, numbers, limits, traps. The design documents say what was planned; the code says what is
true, and where they differ you write down what is true and that they differ.

* Read the code on the integration preview: worktree `/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next` (branch `factory-next`).
  READ ONLY: never write in it, never run a git command that changes it. If you must run changed files, make your own detached worktree
  (`git -C /home/user/sentient_npc_worldsim_xxx_medacurt worktree add --detach /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/devkit-<section> factory-next`)
  and remove it when you are done (`worktree remove --force`). Never commit, never push, never touch another worktree.
* Background: `F=/tmp/claude-0/s/700943689241/scratchpad/factory`: `$F/design/plan.md` (2.0 the package template and definition of done; sections 0, 4),
  `decisions.md` (binding content boundaries), `integration.md`, `economy_minds.md`, `controls.md` + `controls.json`, `client_arch.md`, `layout.md`,
  `selection.md`; every finished package's `$F/runs/<id>/report.md`, `doc_delta.md`, `verdict.md`, `repair_report.json` (what verifiers found wrong is the
  best source of traps: read those of the packages your section covers).
* Every statement is either read in the code (cite `file:line`) or proven by running it. Mark anything you could not verify "(unverified)". No guesses.
* Python always `PYTHONDONTWRITEBYTECODE=1 python3 -B`; anything longer than a few seconds through
  `$F/plan/bin/hrun devkit <light|heavy|browser> <timeout_s> <script|cmd> ...` (4 cores are shared by about thirty agents: no long suites, no repeated renders).
  Scratch files in `$F/runs/devkit/scratch/<section>/`. Foreground `sleep` is blocked.
* Do NOT use TaskCreate/TaskUpdate/TaskList. No model names anywhere. Never write the owner's name or email.
* Form: markdown, dense, at most about 450 lines, written for someone who has ten minutes to read it and then writes the file. In this order:
  1. **The skeleton**: a complete, commented, WORKING example of the file(s) your section covers, for a small made-up kind called `demo` (neutral, inside the
     content boundaries). Prove it runs against the real modules; put the runnable files in `$F/runs/devkit/demo/<section>/` with a one-line command that runs them.
  2. **Reference tables**: every function, hook, key, option, value a builder may use, with signature, meaning, units, when it is called, who reads it.
  3. **What the tests enforce**: each rule with its number and the suite + check that enforces it, and the exact command to run only that check for one kind.
  4. **Traps**: each with the symptom and the right way (from the verdicts and from your own reading).
  5. **A checklist** of 15-30 lines the builder ticks before the final gate.
* Some packages are still being built beside you and will add to what you describe (WP-21b: the 14 v1 kinds' new control tables, branch `fp/wp21b`; WP-23: castes and
  chores, `fp/wp23`; WP-28: recovery and the floor ladder, `wip/wp28-b2` (never `wp28`); WP-31: the stubs, `fp/wp31s`, and the per-kind runner, `fp/wp31r`). Where your section depends
  on one of them, look at its branch (`git show fp/<id>:<path>`) and its `runs/<id>/interface.md` / `notes.md`, describe what is settled, and end the section with
  "What is still moving" naming the file to re-check.
* **`demo/client/run.py`, runs between 10:51 and 11:50 UTC on Dec 23**: its lines "without power (pw 0) ..." and "switched off ..." were wrong for kinds that keep `uI` constant and drive the colours of their
  instances ("shines on: dv.uI 1.00 of 1.00"): do not act on them, run it again. Its other lines, and these two since 11:50, stand.
