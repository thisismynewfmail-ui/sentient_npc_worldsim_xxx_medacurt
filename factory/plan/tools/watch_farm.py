#!/usr/bin/env python3
"""watch_farm.py - mirrors what the eight helper machines push (their notes branches into F/farm/<id>/) and prints one line per event worth knowing:
a package's first commits, a build report, a verdict, a repair report, a new or changed needs.md. State in F/farm/.state.json: a re-armed watch goes on where the last one ended."""
import hashlib, io, json, os, re, subprocess, sys, tarfile, time
F = "/tmp/claude-0/s/700943689241/scratchpad/factory"; R = "/home/user/sentient_npc_worldsim_xxx_medacurt"; W = "claude/bold-tesla-5qkxg2-wip/"
OUT, STATE = F + "/farm", F + "/farm/.state.json"
STAGE = re.compile(r"^(builder_report|verdict\w*|repair\w*|reverdict\w*)\.json$")
def git(*a, raw=False):
    r = subprocess.run(["git", "-C", R, *a], capture_output=True, timeout=170)
    if r.returncode: raise RuntimeError(r.stderr.decode(errors="replace")[:200])
    return r.stdout if raw else r.stdout.decode().strip()
def say(i, f):
    p = f"{OUT}/{i}/{f}"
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
        for l in git("ls-remote", "origin", f"refs/heads/{W}d[1-7]-*", f"refs/heads/{W}ways*", f"refs/heads/{W}kitp*", f"refs/heads/{W}kitd*", f"refs/heads/{W}kitm*", f"refs/heads/{W}kitw*").splitlines():
            h, r = l.split(); heads[r.split(W, 1)[1]] = h
        new = [n for n, h in heads.items() if st["heads"].get(n) != h]
        if new: git("fetch", "-q", "origin", *[f"+refs/heads/{W}{n}:refs/remotes/wip/{n}" for n in new])
        for n in sorted(new):
            if n.endswith("-notes"):
                i = n[:-6]
                with tarfile.open(fileobj=io.BytesIO(git("archive", f"refs/remotes/wip/{n}", raw=True))) as t:
                    for m in t.getmembers():
                        parts = m.name.split("/")
                        if not m.isfile() or parts[:2] != ["factory", "runs"] or ".." in parts: continue
                        rel = "/".join(parts[3:]); q = f"{OUT}/{parts[2]}/{rel}"; b = t.extractfile(m).read()
                        os.makedirs(os.path.dirname(q), exist_ok=True)
                        with open(q, "wb") as fh: fh.write(b)
                        if rel in ("needs.md", "READY.md") or STAGE.match(rel):
                            k, d = f"{parts[2]}|{rel}", hashlib.sha1(b).hexdigest()
                            if st["files"].get(k) != d: st["files"][k] = d; print(say(parts[2], rel), flush=True)
            elif not st["began"].get(n):
                c = git("rev-list", "--count", f"refs/remotes/wip/{n}", "--not", "factory-next")
                if c != "0": st["began"][n] = heads[n]; print(f"{n}: first commits on its branch ({c})", flush=True)
            st["heads"][n] = heads[n]
        json.dump(st, open(STATE, "w")); fails = 0
    except Exception as e:
        fails += 1
        if fails in (3, 10): print(f"watch_farm: {fails} failed passes in a row: {str(e)[:160]}", flush=True)
    time.sleep(170)
