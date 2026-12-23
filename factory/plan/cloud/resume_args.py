#!/usr/bin/env python3
"""resume_args.py [--all | <id>...] - how the packages of this machine go on after a stop, however long ago: for each unfinished one F/runs/<id>/resume_note.md (what the stopped agent left, for the one that goes on)
and F/runs/<id>/resume_args.json, and one line to launch: Workflow({scriptPath: <a copy of the script named>, args: <the JSON object in resume_args.json>}).  No finished stage is done again.
Reads runs/<id>/stage.json (plan/tools/stage.py --write, on every save), the launch files, the worktree.  The same command on a machine that is still there and on a fresh one (recover.sh runs it)."""
import glob, json, os, subprocess, sys
S = os.environ.get("S", "/tmp/claude-0/s/700943689241/scratchpad"); F = S + "/factory"; R = os.environ.get("REPO", "/home/user/sentient_npc_worldsim_xxx_medacurt")
sys.path.insert(0, f"{F}/plan/cloud"); sys.dont_write_bytecode = True
from who import mine
def load(p):
    try: return json.load(open(p))
    except Exception: return None
def git(*a, w=R):
    r = subprocess.run(["git", "-C", w, *a], capture_output=True, text=True, timeout=60); return r.stdout.strip() if r.returncode == 0 else ""
def session():
    try: s = open(f"{F}/farm_session.txt").read().strip()
    except OSError: return None
    return s if s.startswith("https://claude.ai/code/session_") else None
def base_args(i, st):
    """(script, base, item) as the package was launched"""
    l = (st or {}).get("launch")
    if l and l.get("item"): return l["script"], l.get("base") or "factory", dict(l["item"])
    for p in (f"{F}/runs/launch/pkg_{i}.json", f"{F}/runs/launch/dev_{i.split('-', 1)[-1]}.json"):
        a = load(p)
        for q in (a or {}).get("packages") or []:
            if q.get("id") == i: return "fp_packages.js", "factory-next" if "dev_" in p else a.get("base") or "factory-next", {k: v for k, v in q.items() if k not in ("have", "resume")}
    return None, None, None
def passed(h):
    """its last verdict is PASS, whatever the stage's name says"""
    r = h.get("rounds") or []
    return (r[-1].get("verdict") if r else h.get("verdict") or h.get("rv")) == "PASS"
def groundwork(i):
    """what a wave 7 machine (the Works) still waits for: its stub, made by ways0 on the main machine"""
    p = f"sentient/hollow/dev_{i[3:]}.py"
    return p if i.startswith("d7-") and not any(git("ls-tree", "--name-only", r, p) for r in ("refs/remotes/wip/factory-next", f"fp/{i}")) else None
def one(i):
    d = f"{F}/runs/{i}"; st = load(f"{d}/stage.json"); script, base, item = base_args(i, st)
    closed = load(f"{F}/plan/cloud/closed.json") or {}
    if i in closed: return f"{i}: closed by the coordinator: {closed[i]}"
    if item is None: return f"{i}: NO launch file and no stage.json: nothing to go on with"
    if st and st["now"] == "in the trunk": return f"{i}: in the trunk already"
    if st and (st["now"] == "finished" or passed(st.get("have") or {})): return f"{i}: finished ({(st['have'].get('rounds') or [{}])[-1].get('verdict') or st['have'].get('verdict') or st['have'].get('rv')}), nothing to resume"
    if st is None:                                     # given to this machine, never started: a first run, no note
        a = {"base": base, "packages": [item]}
        if session(): a["session"] = session()
        os.makedirs(d, exist_ok=True); json.dump(a, open(f"{d}/resume_args.json", "w"), indent=1)
        if groundwork(i): return f"{i}: WAITS, start nothing for it yet: {groundwork(i)} is not on factory-next (ways0 on the main machine makes it; the coordinator sends word). Then: git fetch, merge factory-next into fp/{i}, run this again; args are ready in {d}/resume_args.json"
        return f"{i}: goes on with [build, its first run]  script {script}  args {d}/resume_args.json"
    b = (st or {}).get("branch") or f"fp/{i}"; w = f"{R}/.claude/worktrees/{b.replace('/', '-')}"; have = (st or {}).get("have") or {}
    dirty = [l[3:] for l in subprocess.run(["git", "-C", w, "status", "--porcelain"], capture_output=True, text=True, timeout=60).stdout.splitlines() if l.strip() and ".pyc" not in l] if os.path.isdir(w) else []
    e = f"{F}/runs/{b[3:]}" if os.path.exists(f"{F}/runs/{b[3:]}/uncommitted.patch") else d
    patch = os.path.exists(f"{e}/uncommitted.patch"); base_sha = (open(f"{e}/uncommitted_base.txt").read().strip() if os.path.exists(f"{e}/uncommitted_base.txt") else "")
    note = [f"# {i}: you go on where another agent was stopped", "",
            f"It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **{(st or {}).get('now', 'build')}** (state of {(st or {}).get('as_of', '?')}).",
            f"- Branch {b}: {git('log', '-1', '--format=%h %s', b)[:140]}. Everything committed there is its work: keep it, do nothing twice.",
            f"- Its last steps: {d}/last_steps.md (read them first: they end in the middle of something)." if os.path.exists(f"{d}/last_steps.md") else "- No record of its last steps.",
            f"- Finished stages have their reports in {d}/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist."]
    if dirty: note.append(f"- UNFINISHED EDITS are still in its worktree {w} ({len(dirty)} files: {', '.join(dirty[:8])}): `git -C {w} diff`. Read every hunk before you commit: one of them may be a trial change it made to prove a test.")
    elif patch: note.append(f"- UNFINISHED EDITS were saved as {e}/uncommitted.patch (made on {base_sha[:9]}): read it, then `git -C {w} apply --3way {e}/uncommitted.patch` and keep what is right. One hunk may be a trial change it made to prove a test.")
    else: note.append("- It left no uncommitted edits.")
    other = sorted(p for p in glob.glob(f"{F}/runs/*/other_trees/*.patch") if mine(p.split("/runs/")[1].split("/")[0]))
    if other: note.append("- Edits in trees that are no package's own (trial trees, scratch copies) were saved too; whose they are is not always known. Yours only if the tree's name or your notes say so: " + ", ".join(other[:12]))
    note += [f"- Notes for this package from others and from the coordinator: {d}/needs_routed.md, from_*.md, coordinator_look.md, and on a helper machine the newer copies in {d}/from_main/. Read them now and again before your report.", "- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.", "- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/<id>/verify*/ and may be used, its judgement may not.".replace("<id>", i), ""]
    old = f"{d}/resume_note.md"
    if os.path.exists(old) and not open(old).read().startswith(f"# {i}: you go on where"): os.replace(old, f"{d}/resume_note_before.md"); note.append(f"An older resume note: {d}/resume_note_before.md.")
    open(old, "w").write("\n".join(note) + "\n")
    item["have"], item["resume"] = have, True
    a = {"base": base, ("items" if script == "post_reverify.js" else "packages"): [item]}
    if session(): a["session"] = session()
    json.dump(a, open(f"{d}/resume_args.json", "w"), indent=1)
    return f"{i}: goes on with [{(st or {}).get('now', 'build')}]  script {script}  args {d}/resume_args.json" + (f"  ({len(dirty)} unfinished files in the worktree)" if dirty else "  (unfinished edits as a patch)" if patch else "")
ids = [a for a in sys.argv[1:] if not a.startswith("--")]
if "--all" in sys.argv or not ids:
    ids = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(f"{F}/runs/*/stage.json")) if not os.path.exists(f"{F}/farm_packages.txt") else open(f"{F}/farm_packages.txt").read().split() + (open(f"{F}/farm_extra.txt").read().split()[1:] if os.path.exists(f"{F}/farm_extra.txt") else [])
for i in dict.fromkeys(ids):
    if mine(i) or i in sys.argv[1:]: print(one(i))
