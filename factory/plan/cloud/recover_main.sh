#!/bin/bash
# recover_main.sh - "continue..." for the MAIN machine (the coordinator's session, sessions.json "main"), after a stop of any length, whether its container is still there or a new one.
# On a fresh container: git fetch origin claude/bold-tesla-5qkxg2-wip/coord && git show FETCH_HEAD:factory/plan/cloud/recover_main.sh > /tmp/recover_main.sh; bash /tmp/recover_main.sh
# It rebuilds from GitHub what is missing (briefs, tools, reports, branches, worktrees) and prints, in both cases, everything there is to start again. It starts nothing itself and touches no branch, worktree or report that exists.
set -u
REPO=${REPO:-/home/user/sentient_npc_worldsim_xxx_medacurt}; export S=${S:-/tmp/claude-0/s/700943689241/scratchpad}; export REPO; F=$S/factory; W=claude/bold-tesla-5qkxg2-wip; H=claude/bold-tesla-5qkxg2; cd "$REPO" || exit 2
[ "$(git rev-parse --is-shallow-repository)" = false ] || git fetch -q --unshallow origin
git fetch -q origin "+refs/heads/$W/*:refs/remotes/wip/*" "+refs/heads/$H:refs/remotes/origin/$H" "+refs/heads/main:refs/remotes/origin/main" || { echo "GitHub does not answer: try again"; exit 1; }
fresh=0; [ -f "$F/.main_container" ] || fresh=1
if [ $fresh = 1 ]; then
  echo "a fresh container: rebuilding from GitHub"
  mkdir -p "$F"; T=$(mktemp -d); git archive refs/remotes/wip/coord factory | tar -x -C "$T" && cp -r "$T/factory/." "$F/"; rm -rf "$T"
  chmod +x "$F"/plan/bin/* "$F"/plan/*.sh "$F"/plan/cloud/*.sh "$F"/plan/tools/*.sh 2>/dev/null; mkdir -p "$F/out" "$F/tmp"
  grep -qxF '.claude/' .git/info/exclude 2>/dev/null || echo '.claude/' >> .git/info/exclude
  have() { git rev-parse -q --verify "refs/heads/$1" >/dev/null; }
  have factory || git update-ref refs/heads/factory refs/remotes/wip/factory; have factory-next || git update-ref refs/heads/factory-next refs/remotes/wip/factory-next
  for r in $(git for-each-ref --format='%(refname:strip=3)' refs/remotes/wip/); do      # every package's newest state as fp/<id> (an amended branch is backed up as <id>-b2, -b3 ...: they sort after <id>)
    case "$r" in coord|factory|factory-next|farm-*|*-notes|wp28) continue;; esac         # (wip/wp28 is the owner's own unrelated work: the package is wp28-b2)
    b=${r%-b[2-9]}; case "$r" in *-b[2-9]) git update-ref "refs/heads/fp/$b" "refs/remotes/wip/$r";; *) have "fp/$b" || git update-ref "refs/heads/fp/$b" "refs/remotes/wip/$r";; esac
  done
  for r in $(git for-each-ref --format='%(refname:strip=3)' 'refs/remotes/wip/farm-*'); do      # packages without a branch of their own travel in the machines' carriers
    git show "refs/remotes/wip/$r:factory/refs.txt" 2>/dev/null | while read -r i h; do have "fp/$i" || git update-ref "refs/heads/fp/$i" "$h" 2>/dev/null || true; done
  done
  git worktree prune
  for p in factory-trunk:factory factory-next:factory-next fp-halls:fp/halls; do [ -d ".claude/worktrees/${p%%:*}" ] || git worktree add -q ".claude/worktrees/${p%%:*}" "${p#*:}"; done
fi
# the worktrees of the packages that stay on this machine
python3 -B - "$F" <<'PY' | while read -r b; do w=.claude/worktrees/${b//\//-}; [ -d "$w" ] || { git rev-parse -q --verify "refs/heads/$b" >/dev/null && git worktree add -q "$w" "$b" && echo "$b: worktree at $(git rev-parse --short "$b")"; }; done
import glob, json, sys
F = sys.argv[1]; sys.path.insert(0, F + "/plan/cloud"); sys.dont_write_bytecode = True
from who import mine
closed = json.load(open(F + "/plan/cloud/closed.json"))
for p in sorted(glob.glob(F + "/runs/*/stage.json")):
    d = json.load(open(p))
    if mine(d["id"]) and d["id"] not in closed and d["now"] not in ("finished", "in the trunk"): print(d["branch"])
PY
python3 -B "$F/plan/tools/named.py" restore      # (trial patches and probes that the notes name, back at their paths)
[ $fresh = 1 ] || { python3 -B "$F/plan/tools/stage.py" --write; bash "$F/plan/tools/save_edits.sh"; python3 -B "$F/plan/tools/agents_state.py"; bash "$F/plan/tools/gate_state.sh"; }
bash "$F/plan/tools/clean_trees.sh" $(python3 -B "$F/plan/cloud/who.py" $(ls "$F/runs"))
touch "$F/.main_container"
[ "$(git config --get commit.gpgsign)" = true ] || echo "WARNING: commit signing is not on here"
echo; echo "=== 1. packages of this machine: one Workflow call per line that 'goes on with' (scriptPath F/plan/<script>, args = the JSON object of the file named), all at once; no finished stage is done again"
python3 -B "$F/plan/cloud/resume_args.py" --all | grep -v "in the trunk already\|nothing to resume\|closed by the coordinator"
echo; echo "=== 2. direct agents"
python3 -B - "$F" $fresh <<'PY'
import glob, json, os, sys
F, fresh = sys.argv[1], sys.argv[2] == "1"; sess = json.load(open(F + "/plan/cloud/sessions.json"))
for n, a in json.load(open(F + "/plan/cloud/agents.json")).items():
    try: st = json.load(open(f"{F}/runs/agents/{n}/state.json"))
    except Exception: st = {}
    if a.get("closed"): print(f"{n}: closed: {a['closed']}"); continue
    if glob.glob(os.environ.get("TRANSCRIPTS", "/root/.claude/projects") + f"/*/*/subagents/agent-{a['id']}.jsonl"): print(f"{n}: SendMessage to {a['id']}: go on exactly where you were (say what changed meanwhile)")
    else:
        q = f"{F}/runs/agents/{n}/restart.md"
        open(q, "w").write(f"""# {n}: you take over from an agent that was stopped from outside (a long pause: its machine is gone), not for a fault

1. {F}/runs/agents/{n}/prompt.md : its task, word for word. It is yours now.
2. {F}/runs/agents/{n}/messages.md : what the coordinator told it later (oldest first).
3. {F}/runs/agents/{n}/last_steps.md : its last sixty steps; they end in the middle of something.
4. Its notes and results in the folders its task names, and its branch and worktree: {a['tree'] or '(it has none)'} (on a new machine: git worktree add .claude/worktrees/<name> <branch>); edits it had not committed: {F}/runs/halls/uncommitted.patch or {F}/runs/*/other_trees/ where they exist.
Pictures, logs and queued runs are gone with the old machine: make again only what you need. Keep what is right, finish what is missing, do nothing twice.
""")
        print(f"{n}: a new Agent (general-purpose, in the background) with the prompt: Read {q} and do what it says.")
print("\n=== 3. the helper machines: mcp__claude-code-remote__send_message to each, text = plan/cloud/continue_message.txt")
print("\n".join(f"  {k}: {v}" for k, v in sess.items() if k != "main"))
PY
echo; echo "=== 4. in the background: plan/backup_loop.sh 900 7 (Bash, timeout 7200000 ms) and the watch (Monitor: plan/tools/watch_all.sh, 1800000 ms)"
echo "=== 5. what the coordinator itself was doing: runs/RESUME_NOW.md; the gate: runs/gate_state.md; the board: runs/STATUS.md; the tasks: runs/TASKS.md"
echo "factory $(git rev-parse --short factory)  factory-next $(git rev-parse --short factory-next)  hive branch on GitHub $(git rev-parse --short "origin/$H")  main $(git rev-parse --short origin/main)"
