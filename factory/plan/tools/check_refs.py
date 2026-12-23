#!/usr/bin/env python3
"""check_refs.py [--all] - which files do the restart notes name (runs/..., out/..., tmp/..., design/..., plan/...) that exist on this machine but are not on GitHub (wip/coord)?  A successor on a fresh container could not open them.
Reads the notes of the packages that go on here, of the direct agents, RESUME_NOW.md, plan/RESUME.md; --all: every package's notes.  Prints: size, how often named, path, by whom."""
import collections, glob, json, os, re, subprocess, sys
S = os.environ.get("S", "/tmp/claude-0/s/700943689241/scratchpad"); F = S + "/factory"; R = os.environ.get("REPO", "/home/user/sentient_npc_worldsim_xxx_medacurt")
have = {l[len("factory/"):] for l in subprocess.run(["git", "-C", R, "ls-tree", "-r", "--name-only", "refs/remotes/wip/coord"], capture_output=True, text=True).stdout.splitlines() if l.startswith("factory/")}
dirs = {os.path.dirname(p) for p in have}
ids = ["kits", "kitc", "ways0", "wp10b", "wp10b-r2", "wp13", "wp18", "wp18-r2", "wp19", "wp19-r2", "halls"]
names = [f"{F}/runs/RESUME_NOW.md", f"{F}/plan/RESUME.md"] + glob.glob(f"{F}/runs/agents/*/*.md")
for i in ids if "--all" not in sys.argv else [os.path.basename(p) for p in glob.glob(f"{F}/runs/*") if os.path.isdir(p)]:
    names += [p for p in glob.glob(f"{F}/runs/{i}/*") if re.search(r"\.(md|json|txt)$", p)]
TOK = re.compile(r"(?:" + re.escape(F) + r"/|(?<![\w/.-])F/|(?<![\w/.-]))((?:runs|out|tmp|design|plan)/[A-Za-z0-9_][A-Za-z0-9_./+-]*[A-Za-z0-9_])")
miss = collections.defaultdict(set)
for p in dict.fromkeys(names):
    try: t = open(p, errors="replace").read()
    except OSError: continue
    for m in set(TOK.findall(t)):
        q = f"{F}/{m}"
        if os.path.isfile(q) and m not in have: miss[m].add(os.path.relpath(p, F))
        elif os.path.isdir(q) and not any(d == m or d.startswith(m + "/") for d in dirs) and os.listdir(q): miss[m + "/"].add(os.path.relpath(p, F))
rows = sorted(((os.path.getsize(f"{F}/{m}") if not m.endswith("/") else sum(os.path.getsize(os.path.join(a, x)) for a, _, fs in os.walk(f"{F}/{m}") for x in fs if os.path.exists(os.path.join(a, x)))), m, by) for m, by in miss.items())
last = [r for r in rows if all(b.endswith(("last_steps.md", "steps.md")) for b in r[2])]
rest = [r for r in rows if r not in last]
print(f"named and missing on GitHub: {len(rest)} (and {len(last)} that only the last-steps records name)")
for z, m, by in sorted(rest, key=lambda r: r[1]): print(f"{z:>10} {m}  <- {', '.join(sorted(by))[:110]}")
