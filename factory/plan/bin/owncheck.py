"""owncheck - a package's diff touches only the files its plan section lists (plan.md 4.1 step 2, Appendix C).

    PYTHONDONTWRITEBYTECODE=1 python3 -B owncheck.py --repo <worktree> --base <base-ref> --head <branch> --allow <file>

<file>: one fnmatch pattern a line (repository-relative; '#' comments). Exit 0 clean, 1 a violation, 2 usage. Read only:
it runs `git diff --name-only <base>...<head>` and `git status --porcelain` and writes nothing.
"""
import argparse, fnmatch, subprocess, sys

def git(repo, *a):
    return subprocess.run(["git", "-C", repo] + list(a), capture_output=True, text=True, check=True).stdout

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True); ap.add_argument("--base", required=True)
    ap.add_argument("--head", required=True); ap.add_argument("--allow", required=True)
    a = ap.parse_args()
    pats = [l.strip() for l in open(a.allow, encoding="utf-8") if l.strip() and not l.lstrip().startswith("#")]
    changed = [p for p in git(a.repo, "diff", "--name-only", "%s...%s" % (a.base, a.head)).splitlines() if p]
    bad = [p for p in changed if not any(fnmatch.fnmatchcase(p, q) for q in pats)]
    pyc = [p for p in changed if p.endswith(".pyc")]
    status = [l for l in git(a.repo, "status", "--porcelain").splitlines() if l.endswith(".pyc")]
    for p in changed:
        print(("ok   " if p not in bad else "OUT  ") + p)
    ok = not bad and not pyc and not status
    if bad: print("FAIL files outside the package's list: %s" % bad)
    if pyc: print("FAIL .pyc in the diff: %s" % pyc)
    if status: print("FAIL .pyc modified or untracked in the worktree: %s" % status[:5])
    print("CLEAN" if ok else "VIOLATION", "(%d files)" % len(changed))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
