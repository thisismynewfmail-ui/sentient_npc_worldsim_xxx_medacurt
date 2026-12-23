"""Write the KindSpec registry (sentient/hollow/kindspec.py: every kind's row, normalised to JSON - kindspec.dump()) to a
file outside the repository, for the browser's registry tests and the docs (integration.md G-13; economy_minds.md R-12).

    PYTHONDONTWRITEBYTECODE=1 python3 -B tools/dump_kindspec.py --out <path>      (a directory: <path>/kindspec.json)

A path inside the repository is refused (exit 2): tool output never goes into it (the factory plan, 5.4) - nor into any
other git working tree above the path (the main checkout a worktree lives in, another clone).
"""
import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True


def inside(path, root):
    """Is `path` (or would it be, once written) inside `root`?  Both resolved through symlinks."""
    p = os.path.realpath(os.path.abspath(path))
    r = os.path.realpath(os.path.abspath(root))
    try:
        return os.path.commonpath([p, r]) == r
    except ValueError:                      # (different drives)
        return False


def repository_of(path):
    """The git working tree `path` is (or would be, once written) inside: this repository, or the nearest directory
    above the path that holds a .git (a checkout, a worktree, a clone) - else None."""
    if inside(path, ROOT):
        return os.path.realpath(ROOT)
    d = os.path.realpath(os.path.abspath(path))
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


def main(argv=None):
    ap = argparse.ArgumentParser(description="Dump the KindSpec registry to JSON, outside the repository.")
    ap.add_argument("--out", required=True, help="the file to write (or a directory: kindspec.json in it)")
    a = ap.parse_args(argv)
    out = a.out
    if os.path.isdir(out) or out.endswith(("/", os.sep)):
        out = os.path.join(out, "kindspec.json")
    repo = repository_of(out)
    if repo is not None:
        print("dump_kindspec: refused - %s is inside a repository (%s); give a path outside it" % (out, repo))
        return 2
    from sentient.hollow import kindspec as KS
    data = KS.dump()
    d = os.path.dirname(os.path.abspath(out))
    os.makedirs(d, exist_ok=True)
    tmp = out + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, out)
    print("dump_kindspec: %d kinds (%d live) -> %s" % (len(data), len(KS.live_kinds()), out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
