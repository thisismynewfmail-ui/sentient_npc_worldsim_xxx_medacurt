#!/usr/bin/env python3
"""watch_farm.py - mirrors what the sixteen helper machines push (their notes branches into F/farm/<id>/) and prints one line per event worth knowing:
a package's first commits, a build report, a verdict, a repair report, a new or changed needs.md. State in F/farm/.state.json: a re-armed watch goes on where the last one ended."""
import hashlib, io, json, os, re, subprocess, sys, tarfile, time
F = "/tmp/claude-0/s/700943689241/scratchpad/factory"; R = "/home/user/sentient_npc_worldsim_xxx_medacurt"; W = "claude/bold-tesla-5qkxg2-wip/"
OUT, STATE = F + "/farm", F + "/farm/.state.json"
GIVEN = {i for l in json.load(open(F + "/plan/cloud/machines.json")).values() for i in l}
STAGE = re.compile(r"^(builder_report|verdict\w*|repair\w*|reverdict\w*)\.json$")
def git(*a, raw=False):
    r = subprocess.run(["git", "-C", R, *a], capture_output=True, timeout=170)
    if r.returncode: raise RuntimeError(r.stderr.decode(errors="replace")[:200])
    return r.stdout if raw else r.stdout.decode().strip()
MIRROR = re.compile(r"^(interface\.md|READY\.md|needs\.md|doc_delta\.md|FIXTURE_READY|fixture_\w+\.json|report\.md|builder_report\.json)$")
SHARED = {"farm-1": "kitw", "farm-2": "kitd", "farm-3": "ways3", "farm-4": "kitp", "farm-6": "kitm"}        # a farm branch that is simply the package's own head
def take(t, only=None):
    """the report files of a notes or carrier tree into F/farm/<id>/ (and what others read into F/runs/<id>/); one line for each stage report, needs.md or READY.md that is new"""
    for m in t.getmembers():
        parts = m.name.split("/")
        if not m.isfile() or parts[:2] != ["factory", "runs"] or ".." in parts or len(parts) < 4: continue
        i, rel = parts[2], "/".join(parts[3:])
        if only and i not in only: continue
        b = t.extractfile(m).read(); to = [f"{OUT}/{i}/{rel}"]
        if MIRROR.match(rel) and (i in GIVEN or re.match(r"^(ways[1-9]|kit[dpmw]|d[1-7]-)", i)): to.append(f"{F}/runs/{i}/{rel}")
        for q in to:
            os.makedirs(os.path.dirname(q), exist_ok=True)
            with open(q, "wb") as fh: fh.write(b)
        if rel in ("needs.md", "READY.md", "FIXTURE_READY") or STAGE.match(rel):
            k, d = f"{i}|{rel}", hashlib.sha1(b).hexdigest()
            if st["files"].get(k) != d: st["files"][k] = d; print(say(i, rel), flush=True)
def package(i, sha):
    """a package's head came on a farm branch: keep it as refs/remotes/wip/<id>, say when it first has commits"""
    git("update-ref", f"refs/remotes/wip/{i}", sha)
    if not os.path.isdir(f"{R}/.claude/worktrees/fp-{i}"): git("update-ref", f"refs/heads/fp/{i}", sha)      # (to read here: git show fp/<id>:<path>)
    if not st["began"].get(i):
        c = git("rev-list", "--count", sha, "--not", "factory-next")
        if c != "0": st["began"][i] = sha; print(f"{i}: first commits ({c}), by its machine's farm branch", flush=True)
def say(i, f):
    p = f"{OUT}/{i}/{f}"
    if f == "FIXTURE_READY": return f"{i} FIXTURE_READY: " + open(p, errors="replace").read()[:300].replace("\n", " ")
    if f == "READY.md": return f"{i} READY.md: " + open(p, errors="replace").read()[-420:].replace("\n", " ")
    if f == "needs.md": return f"{i} needs.md: " + " / ".join(l.strip() for l in open(p, errors="replace") if l.strip())[:420]
    try: j = json.load(open(p))
    except Exception as e: return f"{i} {f} unreadable ({e.__class__.__name__})"
    v, fs = j.get("verdict"), j.get("findings") or []
    if v: return f"{i} {f} {v} findings={len(fs)} " + " | ".join(f"{x.get('kind')}: {str(x.get('problem', ''))[:80]}" for x in fs[:3])
    return f"{i} {f} commits={len(j.get('commits') or [])} blocked={str(j.get('blocked') or j.get('blockers') or '')[:160]}"
try: st = json.load(open(STATE))
except Exception: st = {"heads": {}, "files": {}, "began": {}}
fails = 0
while True:
    try:
        heads = {}
        given = {i for l in json.load(open(F + "/plan/cloud/machines.json")).values() for i in l}
        for l in git("ls-remote", "origin", f"refs/heads/{W}farm-*", f"refs/heads/{W}ways*", *[f"refs/heads/{W}{i}{x}" for i in sorted(given) for x in ("", "-b[2-9]", "-notes") if i + x != "wp28"]).splitlines():
            h, r = l.split(); heads[r.split(W, 1)[1]] = h
        new = [n for n, h in heads.items() if st["heads"].get(n) != h]
        if new: git("fetch", "-q", "origin", *[f"+refs/heads/{W}{n}:refs/remotes/wip/{n}" for n in new])
        for n in sorted(new):
            if n.endswith("-notes"):
                with tarfile.open(fileobj=io.BytesIO(git("archive", f"refs/remotes/wip/{n}", raw=True))) as t: take(t)
            elif n.startswith("farm-"):
                h = f"refs/remotes/wip/{n}"; subj = git("log", "-1", "--format=%s", h); old = re.match(r"Carrier: package (\S+) \(second parent", subj)
                names = git("ls-tree", "-r", "--name-only", h, "factory").splitlines()
                if "factory/refs.txt" in names:
                    refs = dict(l.split() for l in git("show", f"{h}:factory/refs.txt").splitlines() if l.strip())
                elif old: refs = {old[1]: git("rev-parse", f"{h}^2")}
                else: refs = {SHARED[n]: heads[n]} if n in SHARED else {}
                for i, sha in refs.items(): package(i, sha)
                if names:
                    with tarfile.open(fileobj=io.BytesIO(git("archive", h, "factory", raw=True))) as t: take(t)
            elif not re.match(r"^(d[1-7]-|ways|kit)", n):                       # (a package handed over half-way: its commits are nothing new; its reports are) - fp/<id> here follows its branch on GitHub
                i = re.sub(r"-b[2-9]$", "", n)
                if not os.path.isdir(f"{R}/.claude/worktrees/fp-{i}") and n == max(x for x in heads if re.sub(r"-b[2-9]$", "", x) == i): git("update-ref", f"refs/heads/fp/{i}", heads[n])
            elif not st["began"].get(n):
                c = git("rev-list", "--count", f"refs/remotes/wip/{n}", "--not", "factory-next")
                if c != "0": st["began"][n] = heads[n]; print(f"{n}: first commits on its branch ({c})", flush=True)
            st["heads"][n] = heads[n]
        json.dump(st, open(STATE, "w")); fails = 0
    except Exception as e:
        fails += 1
        if fails in (3, 10): print(f"watch_farm: {fails} failed passes in a row: {str(e)[:160]}", flush=True)
    time.sleep(170)
