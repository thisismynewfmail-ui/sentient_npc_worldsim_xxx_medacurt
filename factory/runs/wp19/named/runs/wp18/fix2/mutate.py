"""Mutations of the guards on scratch copies (never the worktree itself): which checks of the package's suite go red?
usage: mut.py <worktree> <out dir> [names...]      (HEAD as committed when it starts; one.py's 'all' run unless a mutation asks for others)
A mutation: (name, modes, [(file, old, new)], [a piece of every check that must be red]); file 'suite@<rev>' replaces the suite
by the one of that commit."""
import os, shutil, subprocess, sys, time
W, OUT, only = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]), sys.argv[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
DEV, TST = "web/js/hollow/devices.js", "tests/test_hollow_factory_client.py"
ns = {"DEV": DEV, "TST": TST}
exec(open(os.path.join(HERE, "mutations.py"), encoding="utf-8").read(), ns)
MUT = ns["MUT"]
os.makedirs(OUT, exist_ok=True)
GIT, BASE = W, os.path.join(OUT, "base")
shutil.rmtree(BASE, ignore_errors=True)
os.makedirs(BASE)
ar = subprocess.run(["git", "-C", GIT, "archive", "HEAD", "web/js", "web/lib", "tests", "sentient", "tools"], capture_output=True, check=True).stdout
subprocess.run(["tar", "x", "-C", BASE], input=ar, check=True)
if "--work" in sys.argv:                                        # (with the worktree's uncommitted edits)
    only = [o for o in only if o != "--work"]
    for f in subprocess.run(["git", "-C", GIT, "diff", "--name-only", "HEAD"], capture_output=True, text=True, check=True).stdout.split():
        shutil.copy(os.path.join(GIT, f), os.path.join(BASE, f))
        print("with the worktree's", f, flush=True)
W = BASE
print("base", subprocess.run(["git", "-C", GIT, "log", "--oneline", "-1"], capture_output=True, text=True).stdout.strip(), flush=True)
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
bad = 0
for name, modes, edits, want in MUT:
    if only and not any(o in name for o in only):
        continue
    M = os.path.join(OUT, "tree")
    shutil.rmtree(M, ignore_errors=True)
    os.makedirs(os.path.join(M, "web"))
    shutil.copytree(os.path.join(W, "web", "js"), os.path.join(M, "web", "js"))
    shutil.copytree(os.path.join(W, "tests"), os.path.join(M, "tests"), ignore=shutil.ignore_patterns("__pycache__"))
    for d in ("sentient", "tools"):
        os.symlink(os.path.join(W, d), os.path.join(M, d))
    os.symlink(os.path.join(W, "web", "lib"), os.path.join(M, "web", "lib"))
    err = None
    for e in edits:
        if e[0].startswith("suite@"):
            src = subprocess.run(["git", "-C", GIT, "show", e[0][6:] + ":" + TST], capture_output=True, text=True, check=True).stdout
            open(os.path.join(M, TST), "w", encoding="utf-8").write(src)
            continue
        if e[0].startswith("at@"):                                  # (a file as it was at a commit: ("at@<rev>", path))
            src = subprocess.run(["git", "-C", GIT, "show", e[0][3:] + ":" + e[1]], capture_output=True, text=True, check=True).stdout
            open(os.path.join(M, e[1]), "w", encoding="utf-8").write(src)
            continue
        p = os.path.join(M, e[0])
        s = open(p, encoding="utf-8").read()
        if s.count(e[1]) != 1:
            err = "%s: found %d times: %s" % (e[0], s.count(e[1]), e[1][:80])
            break
        open(p, "w", encoding="utf-8").write(s.replace(e[1], e[2]))
    if err:
        print("??   %s: %s" % (name, err), flush=True); bad += 1
        continue
    t0 = time.time()
    p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "one.py"), M, modes], cwd=M, env=env, capture_output=True, text=True, timeout=900)
    F = [l for l in p.stdout.splitlines() if l.startswith("FAIL") and "left out" not in l and ("heap" in modes or "frame() at most" not in l)]
    hit = [w for w in want if any(w in l for l in F)]
    ok = len(hit) == len(want) if want else not F
    bad += not ok
    print("%s %-70s %d red of its own, %.0f s" % ("RED  " if want and ok else "GREEN" if ok else "MISSED", name, len(F), time.time() - t0), flush=True)
    for l in F[:4]:
        print("         " + l[:420], flush=True)
    if not F and p.returncode not in (0, 1):
        print("         " + (p.stdout[-300:] + p.stderr[-900:]).replace("\n", " | "), flush=True)
    if "Traceback" in p.stderr:
        print("         " + p.stderr[-900:].replace("\n", " | "), flush=True); bad += 1
shutil.rmtree(os.path.join(OUT, "tree"), ignore_errors=True)
shutil.rmtree(BASE, ignore_errors=True)
print("\n%s" % ("ALL AS EXPECTED" if not bad else "%d NOT AS EXPECTED" % bad))
sys.exit(1 if bad else 0)
