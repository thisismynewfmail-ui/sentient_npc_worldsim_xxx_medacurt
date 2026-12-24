#!/usr/bin/env python3
"""stage.py [--write] [<id>...] - the exact place at which every package of THIS machine stands, read from the workflows' own journals (each finished stage with its verdict, the stage that is running).
--write: F/runs/<id>/stage.json for each: {"have": {...}} is what fp_packages.js (v4) takes to go on right there, "run" the workflow run (resumeFromRunId while this session's container lives), "head" and "uncommitted" the branch.
Written on every backup pass (backup_wip.sh, push_pkg.sh, carrier.sh), so that GitHub always knows it.  Works on every machine of the farm."""
import glob, json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cloud")); sys.dont_write_bytecode = True
from who import mine
S = os.environ.get("S", "/tmp/claude-0/s/700943689241/scratchpad"); F = S + "/factory"; R = os.environ.get("REPO", "/home/user/sentient_npc_worldsim_xxx_medacurt")
LAB = re.compile(r"^(build|verify|repair|re-verify|fix|check fix)(\d*) (\S+)(?: (\S+))?$")
NO_RESULT = set()      # agents without a result in their journal: their last steps are always kept
def git(*a):
    r = subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, timeout=60); return r.stdout.strip() if r.returncode == 0 else ""
def fp_run(d, ev):
    """a run that has only the phase "Re-verify" may be a package's build resumed at its re-check (machine 4's find): the re-checker's own prompt says which script it was"""
    for e in ev:
        if e.get("type") != "started": continue
        try:
            if "of one work package of the Hollow factory: it was built, verified and repaired" in open(f"{d}/agent-{e['agentId']}.jsonl", errors="replace").readline(): return True
        except OSError: pass
    return False
def first_time(d, ev):
    for e in ev:
        if e.get("type") == "started":
            try: return json.loads(open(f"{d}/agent-{e['agentId']}.jsonl", errors="replace").readline()).get("timestamp") or ""
            except Exception: pass
    return ""
def report_file(stage, n, lens, post):
    if post: return {"re-verify": "postverdict.json", "fix": "postfix_report.json", "check fix": "postcheck.json"}.get(stage)
    if stage == "build": return "builder_report.json"
    if stage == "verify": return f"verdict_{lens}.json" if lens else "verdict.json"
    if stage == "repair": return "repair_report.json" if n < 2 else f"repair{n}_report.json"
    return "reverdict.json" if n < 3 else f"verdict{n}.json"
def written(d, agent, pid, stage, n, lens, post):
    """(finished, verdict) of an agent that was stopped after it had written its report (its last act before it returns): the report on disk, newer than the agent"""
    f = report_file(stage, n, lens, post)
    try:
        q = f"{F}/runs/{pid}/{f}"; t0 = json.loads(open(f"{d}/agent-{agent}.jsonl", errors="replace").readline()).get("timestamp") or ""
        if time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(os.path.getmtime(q))) <= t0[:19]: return False, None
        r = json.load(open(q))
        if ("verif" in stage or stage == "check fix") and r.get("verdict") == "FAIL" and r.get("findings"): return True, "FAIL"      # (nothing it might still have found makes a FAIL a PASS: the repair can begin; its last steps are kept as well)
        # (its LAST act: a builder that reports and goes on working - more commits, edits in the tree, minutes of steps - had not finished)
        m = os.path.getmtime(q); end = [json.loads(l).get("timestamp") for l in open(f"{d}/agent-{agent}.jsonl", errors="replace").read().splitlines()[-5:] if '"timestamp"' in l][-1]
        if end[:19] > time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(m + 150)): return False, None
        if stage in ("build", "repair", "fix"):
            b = f"fp/{pid}-r2" if post and git("rev-parse", "-q", "--verify", f"fp/{pid}-r2") else f"fp/{pid}"; w = f"{R}/.claude/worktrees/{b.replace('/', '-')}"
            if int(git("log", "-1", "--format=%ct", b) or 0) > m + 5 or [l for l in git("-C", w, "status", "--porcelain").splitlines() if ".pyc" not in l]: return False, None
        v = r.get("verdict")
        return (v in ("PASS", "FAIL"), v) if "verif" in stage or stage == "check fix" else (bool(r.get("commits") or r.get("summary")), None)
    except Exception: return False, None
def runs():
    """(first time, run id, [(stage, n, id, lens, agent, done, verdict)]) of every workflow run on this machine, oldest first"""
    out = []
    for j in glob.glob("/root/.claude/projects/*/*/subagents/workflows/wf_*/journal.jsonl"):
        d = os.path.dirname(j); ev = []
        for l in open(j, errors="replace"):
            try: ev.append(json.loads(l))
            except Exception: pass
        done = {e["agentId"]: e for e in ev if e.get("type") == "result" and e.get("agentId")}
        st = []
        for e in ev:
            m = LAB.match(e.get("label") or "") if e.get("type") == "started" else None
            if not m: continue
            r = done.get(e["agentId"], {}).get("result"); v = r.get("verdict") if isinstance(r, dict) else None
            st.append([m[1], int(m[2] or 0), m[3], m[4], e["agentId"], isinstance(r, dict), v])
        ph = {e.get("phase") for e in ev if e.get("type") == "started"}; post = bool(ph & {"Fix", "Check fix"}) or (ph == {"Re-verify"} and not fp_run(d, ev))
        NO_RESULT.update(x[4] for x in st if not x[5])
        for x in st:
            if not x[5]: x[5], x[6] = written(d, x[4], x[2], x[0], x[1], x[3], post)
        if st: out.append((first_time(d, ev), os.path.basename(d), [tuple(x) for x in st], post, d))
    return sorted(out, key=lambda r: r[:2])
def begun_with(i, t):
    """the stages that were finished before this run: the earlier run's on this machine, else what the run was launched with (resume_args.json)"""
    if i in t: return t[i]["have"]
    try: return next(q for q in (lambda a: a.get("packages") or a.get("items") or [])(json.load(open(f"{F}/runs/{i}/resume_args.json"))) if q["id"] == i).get("have") or {}
    except Exception: return {}
def post_have(evs):
    """the same for post_reverify.js: re-verify (rv) -> fix (fx) -> check fix"""
    h = {}
    if any(e[0] in ("fix", "check fix") for e in evs): h["rv"] = "FAIL"          # (a fix runs only after a verdict with findings; a run may begin there)
    if any(e[0] == "check fix" for e in evs): h["fx"] = True
    for s, _, _, _, _, d, v in evs:
        if s == "re-verify" and d: h["rv"] = v
        if s == "fix" and d: h["fx"] = True
        if s == "check fix" and d: return h, "finished"
    return h, ("finished" if h.get("rv") == "PASS" else "check of the fix" if h.get("fx") else "fix" if h.get("rv") else "re-verification of what is merged")
def last_steps(d, agents, n=40):
    """what the agents that never finished did last (their own words and tool calls): whoever goes on sees what was tried and what may still stand half-changed in the worktree"""
    out = []
    for a in agents:
        p = f"{d}/agent-{a}.jsonl"
        if not os.path.exists(p): continue
        steps = []
        for l in open(p, errors="replace").read().splitlines()[-400:]:
            try: e = json.loads(l)
            except Exception: continue
            c = (e.get("message") or {}).get("content")
            if not isinstance(c, list): continue
            for x in c:
                if e.get("type") == "assistant" and x.get("type") == "text" and x["text"].strip(): steps.append("SAID  " + x["text"].strip()[:900])
                elif e.get("type") == "assistant" and x.get("type") == "tool_use":
                    i = x.get("input") or {}; steps.append(f"DID   {x.get('name')}: " + str(i.get("description") or "")[:160] + " | " + str(i.get("file_path") or i.get("command") or i.get("pattern") or json.dumps(i))[:700])
                elif e.get("type") == "user" and x.get("type") == "tool_result":
                    r = x.get("content"); r = r if isinstance(r, str) else " ".join(str(y.get("text", "")) for y in r if isinstance(y, dict)) if isinstance(r, list) else ""
                    steps.append("GOT   " + r.strip()[:260].replace("\n", " / "))
        out.append(f"## agent {a}\n\n" + "\n".join("- " + re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z.]+", "<address>", q) for q in steps[-n:]))
    return "\n\n".join(out)
def full(n): return [{"repair": True, "verdict": "FAIL"} for _ in range(n)]
def have_of(evs, before):
    """what is finished before the stage that runs (or after the last finished one), and the running stage's name"""
    stage, n, _, lens, _, done, v = evs[-1]
    if stage == "build": return ({"build": True}, "verify") if done else ({}, "build")
    if stage == "verify":
        ls = {}
        for s, _, _, l, _, d, w in evs:
            if s == "verify": ls[l or ""] = w if d else None
        if not any(s[0] == "build" for s in evs):                                       # (begun after a stop: the other checker's verdict is from before)
            for l, w in (before.get("lens") or {}).items(): ls.setdefault(l, w)
        if all(ls.values()): return ({"build": True, "verdict": "FAIL"}, "repair 1") if "FAIL" in ls.values() else ({"build": True, "verdict": "PASS"}, "finished")
        h = {"build": True}
        if any(ls.values()): h["lens"] = {k: w for k, w in ls.items() if w and k}
        return h, "verify"
    if stage == "repair":
        k = max(1, n); h = {"build": True, "verdict": "FAIL", "rounds": full(k - 1)}
        if done: h["rounds"].append({"repair": True}); return h, "finished"                  # (Dec 24: one check, one repair, done: dark.md 4)
        return h, f"repair {k}"
    k = max(2, n) - 1                                                                   # re-verify = after repair 1, re-verify3 = after repair 2
    h = {"build": True, "verdict": "FAIL", "rounds": full(k - 1) + [{"repair": True}]}
    if done: h["rounds"][-1]["verdict"] = v; return h, ("finished" if v == "PASS" else f"repair {k + 1}")
    return h, "finished"                                                                    # (a second check that was cut off is not made up for)
def table():
    t = {}
    for when, run, st, post, d in runs():
        a = {}
        try: a = json.load(open(f"{os.path.dirname(os.path.dirname(os.path.dirname(d)))}/workflows/{run}.json")).get("args") or {}      # (there once the run has ended or was stopped)
        except Exception: pass
        a = a if isinstance(a, dict) else {}
        for i in {s[2] for s in st}:
            evs = [s for s in st if s[2] == i]
            h, now = post_have(evs) if post else have_of(evs, begun_with(i, t))
            launch = next(({"script": "post_reverify.js" if post else "fp_packages.js", "base": a.get("base"), "item": {k: v for k, v in q.items() if k not in ("have", "resume")}} for q in (a.get("packages") or a.get("items") or []) if q.get("id") == i), None)
            if launch is None and i in t: launch = t[i].get("launch")
            t[i] = {"dir": d, "launch": launch, "id": i, "run": run, "started": when, "now": now, "have": h, "agents": [[s[0] + (str(s[1]) if s[1] else ""), s[3], s[4], "done" if s[5] else "open", s[6]] for s in evs], "post": post}
    return t
def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; t = table()
    for i, d in sorted(t.items()):
        if (a and i not in a) or (not a and not mine(i)): continue
        where = d.pop("dir"); b = f"fp/{i}-r2" if d["post"] and git("rev-parse", "-q", "--verify", f"fp/{i}-r2") else f"fp/{i}"; w = f"{R}/.claude/worktrees/{b.replace('/', '-')}"
        d["branch"] = b; d["head"] = git("rev-parse", "-q", "--verify", b)
        if not d["post"] and git("log", "-1", "--merges", "--format=%H", f"--grep=^Merge fp/{i} into factory", "factory"): d["now"] = "in the trunk"
        d["uncommitted"] = len([l for l in subprocess.run(["git", "-C", w, "status", "--porcelain"], capture_output=True, text=True, timeout=60).stdout.splitlines() if ".pyc" not in l]) if os.path.isdir(w) else 0
        d["as_of"] = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
        if "--write" in sys.argv and os.path.isdir(f"{F}/runs/{i}") and d["head"]:
            p = f"{F}/runs/{i}/stage.json"
            try: old = json.load(open(p))
            except Exception: old = {}
            if d["launch"] is None: d["launch"] = old.get("launch")
            steps = last_steps(where, [x[2] for x in d["agents"] if x[3] == "open" or x[2] in NO_RESULT])
            q = f"{F}/runs/{i}/last_steps.md"
            try: was = open(q).read().split("\n", 2)[2].strip()
            except (OSError, IndexError): was = None
            if steps and was != steps.strip():          # (a new stamp alone is no change: what is on GitHub stays equal to what is here)
                with open(q, "w") as fh: fh.write(f"# {i}: the last steps of the agent that had not finished (stage: {d['now']}; run {d['run']}; written {d['as_of']})\n\n{steps}\n")
            elif not steps and os.path.exists(q): os.remove(q)
            if {k: v for k, v in old.items() if k != "as_of"} != {k: v for k, v in d.items() if k != "as_of"}: json.dump(d, open(p, "w"), indent=1)
        elif "--write" not in sys.argv: print(f"{i:16} {d['now']:14} have {json.dumps(d['have'])[:150]}  {d['run']} head {d['head'][:8]} uncommitted {d['uncommitted']}")
main()
