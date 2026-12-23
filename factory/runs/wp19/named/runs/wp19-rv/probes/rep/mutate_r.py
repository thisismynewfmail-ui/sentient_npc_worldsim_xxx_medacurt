"""Fail-before proofs for the WP-19 repair: each mutation puts back the code as it was before one fix (or breaks the
thing a new check guards) in a scratch copy of the worktree, runs the suite named, and says whether it went red
(CAUGHT) or stayed green (MISSED). The worktree itself is never touched.
usage: python3 -B mutate_r.py <worktree> <muts.py> [name-substring ...]"""
import os, shutil, subprocess, sys, tempfile, runpy
root, mfile = sys.argv[1], sys.argv[2]
only = sys.argv[3:]
MUTS = runpy.run_path(mfile)["MUTS"]
tmp = tempfile.mkdtemp(prefix="wp19mut_", dir=os.environ.get("TMPDIR"))
dst = os.path.join(tmp, "w")
shutil.copytree(root, dst, ignore=shutil.ignore_patterns(".git", "userdata", "__pycache__"))
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
res = []
try:
    for name, edits, suite in MUTS:
        if only and not any(o in name for o in only):
            continue
        saved, ok = {}, True
        for path, old, new in edits:
            p = os.path.join(dst, path)
            if p not in saved:
                saved[p] = open(p, encoding="utf-8").read()
            src = open(p, encoding="utf-8").read()
            if old not in src:
                print("SKIP %s: anchor not found in %s: %r" % (name, path, old[:80])); ok = False; break
            open(p, "w", encoding="utf-8").write(src.replace(old, new, 1))
        try:
            if ok:
                r = subprocess.run(["timeout", "600", "python3", "-B"] + suite.split(), cwd=dst, capture_output=True, text=True, env=env)
                fails = [l for l in r.stdout.splitlines() if l.startswith("FAIL")]
                line = ("CAUGHT " if r.returncode else "MISSED ") + name + " rc=%d fails=%d" % (r.returncode, len(fails))
                line += "".join("\n        " + l[:240] for l in r.stdout.splitlines() if "heap grows" in l or "hook (half" in l)
                for f in fails[:3]:
                    line += "\n        " + f[:260]
                print(line, flush=True)
                res.append((name, r.returncode != 0))
        finally:
            for p, s in saved.items():
                open(p, "w", encoding="utf-8").write(s)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("%d caught, %d missed" % (sum(1 for _, c in res if c), sum(1 for _, c in res if not c)))
