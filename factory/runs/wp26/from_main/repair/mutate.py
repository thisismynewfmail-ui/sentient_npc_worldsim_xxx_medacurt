"""Mutation check for WP-26's repair: copy the worktree (no .git) into scratch, replace one exact text in one file, run a
test there and report its FAIL lines (a mutation must turn its check red).
usage: python3 -B mutate.py <worktree> <name> <rel_file> <old_text_file> <new_text_file> <test.py> [args...]"""
import os, shutil, subprocess, sys
wt, name, rel, oldf, newf, test = sys.argv[1:7]
args = sys.argv[7:]
dst = os.path.join(os.environ.get("TMPDIR", "/tmp"), "wp26mut_" + name)
shutil.rmtree(dst, ignore_errors=True)
shutil.copytree(wt, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
p = os.path.join(dst, rel)
s = open(p, encoding="utf-8").read()
old = open(oldf, encoding="utf-8").read()
new = open(newf, encoding="utf-8").read()
n = s.count(old)
if n != 1:
    print("MUTATION NOT APPLIED: %d matches" % n); sys.exit(3)
open(p, "w", encoding="utf-8").write(s.replace(old, new))
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
r = subprocess.run(["python3", "-B", os.path.join(dst, test)] + args, cwd=dst, capture_output=True, text=True, timeout=900, env=env)
fails = [ln for ln in r.stdout.splitlines() if ln.startswith("FAIL")]
print("mutation %s: rc=%d, %d FAIL" % (name, r.returncode, len(fails)))
for ln in fails:
    print("   " + ln[:400])
shutil.rmtree(dst, ignore_errors=True)
