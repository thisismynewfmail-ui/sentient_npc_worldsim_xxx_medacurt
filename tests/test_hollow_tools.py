"""The Hollow's picture tools write nothing into the repository (CLIENT 10.1; plan 5.4, WP-27): each of
tools/hollow_devices_gallery.mjs, hollow_people_gallery.mjs, hollow_ui_shots.mjs and hollow_tour.mjs, run with --dry-run
(it resolves its paths, prints them and stops - no browser, no server, nothing written):

  * refuses an output path inside the repository - absolute, relative to the working directory, the repository's root
    itself, one reached through a symlink, a default that would land inside (TMPDIR pointing into the repository) and, run
    from a worktree, its main checkout - with exit 2 and a one-line reason, creating nothing;
  * with no out dir prints its default, outside the repository: os.tmpdir()/hollow_<tool> for the galleries and the
    interface shots; the tour requires --data (the world is written there) and defaults --out to <data>/shots;
  * accepts a path outside it (resolved: '..' and symlinks followed) and prints exactly that;
  * reaches the path check before loading Playwright (a dry run works with no Playwright to be found);
  * spawns its Python as PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I), read from the sources.

Node only, < 10 s of the processor; skipped with a printed line without Node.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_tools.py
"""
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import hollowstand as HS                      # noqa: E402

FAILS = []
TOOLS = ("hollow_devices_gallery", "hollow_people_gallery", "hollow_ui_shots", "hollow_tour")
GALLERIES = ("hollow_devices_gallery", "hollow_people_gallery", "hollow_ui_shots")


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def real(p):
    return os.path.realpath(p)


def inside(p, root):
    r, R = real(p), real(root)
    return r == R or r.startswith(R + os.sep)


def main_checkout():
    """The main checkout above this one when ROOT is a worktree (a folder above holding .git), else None."""
    d = os.path.dirname(real(ROOT))
    while d and d != os.path.dirname(d):
        if os.path.exists(os.path.join(d, ".git")):
            return d
        d = os.path.dirname(d)
    return None


def run(tool, args, tmp, env_extra=None, cwd=ROOT):
    env = dict(os.environ)
    env["TMPDIR"] = tmp
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if env_extra:
        env.update(env_extra)
    p = subprocess.run(["node", os.path.join(ROOT, "tools", tool + ".mjs")] + list(args) + ["--dry-run"], cwd=cwd, env=env,
                       capture_output=True, text=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def printed(out, key):
    """The path a dry run printed for key ('out' or 'data'), or None."""
    for line in out.splitlines():
        if line.startswith(key + ": "):
            return line[len(key) + 2:].strip()
    return None


def refused(tool, args, tmp, why, **kw):
    """The tool refuses: exit 2, one line on stderr naming the repository, nothing printed as a path, nothing made."""
    made = [a for a in args if isinstance(a, str) and os.path.isabs(a)]
    before = {p: os.path.exists(p) for p in made}
    rc, out, err = run(tool, args, tmp, **kw)
    lines = [ln for ln in err.splitlines() if ln.strip()]
    ok = rc == 2 and len(lines) == 1 and "inside the repository" in lines[0] and printed(out, "out") is None
    ok = ok and all(os.path.exists(p) == before[p] for p in made)
    check(ok, "%s refuses %s (rc %s, %r)" % (tool, why, rc, (lines[0][:150] if lines else err[:150])))
    return ok


def kids():
    """The finished children's (node's) processor seconds."""
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def main():
    clock = HS.SuiteClock()
    if shutil.which("node") is None:
        print("skipped: no node on this machine")
        return 0
    scratch = tempfile.mkdtemp(prefix="hollow_tools_")
    tmp = os.path.join(scratch, "tmp")
    os.makedirs(tmp)
    before = set(os.listdir(ROOT))
    try:
        repo_in = os.path.join(ROOT, ".hollow_tools_probe")
        link = os.path.join(scratch, "into_repo")
        os.symlink(os.path.join(ROOT, "tests"), link)
        main_co = main_checkout()
        for tool in GALLERIES:
            # the default: printed, outside the repository, under os.tmpdir()
            rc, out, err = run(tool, [], tmp)
            dflt = printed(out, "out")
            check(rc == 0 and dflt == os.path.join(real(tmp), tool) and not inside(dflt, ROOT) and not os.path.exists(dflt),
                  "%s with no out dir prints its default outside the repository (rc %s, %s)" % (tool, rc, dflt))
            # refused: inside, absolute; relative to the cwd; the root itself; through a symlink; a default inside
            refused(tool, ["--out", repo_in], tmp, "an absolute out dir inside the repository")
            refused(tool, ["--out", "shots_probe"], tmp, "an out dir relative to the repository (cwd: its root)")
            refused(tool, ["--out", ROOT], tmp, "the repository's root as the out dir")
            refused(tool, ["--out", os.path.join(link, "x")], tmp, "an out dir reached through a symlink into the repository")
            refused(tool, ["--out", os.path.join(ROOT, "tools", "..", "web", "x")], tmp, "an out dir inside it spelled with '..'")
            refused(tool, [], os.path.join(ROOT, ".tmp_probe"), "its default when TMPDIR points into the repository")
            if main_co and real(main_co) != real(ROOT):
                refused(tool, ["--out", os.path.join(main_co, "shots_probe")], tmp, "an out dir in the worktree's main checkout")
            if tool != "hollow_devices_gallery":
                refused(tool, [repo_in], tmp, "a positional out dir inside the repository")
            # accepted outside: resolved and printed
            ok_dir = os.path.join(scratch, "a", "..", "pics")
            rc, out, err = run(tool, ["--out", ok_dir], tmp)
            check(rc == 0 and printed(out, "out") == os.path.normpath(ok_dir) and not os.path.exists(os.path.normpath(ok_dir)),
                  "%s takes an out dir outside the repository, resolved, and a dry run makes nothing (rc %s, %s)"
                  % (tool, rc, printed(out, "out")))
            # the path check comes before Playwright is loaded
            rc, out, err = run(tool, ["--out", os.path.join(scratch, "np")], tmp, env_extra={"NODE_PATH": os.path.join(scratch, "none")})
            check(rc == 0 and printed(out, "out") is not None, "%s: a dry run needs no Playwright (rc %s %s)" % (tool, rc, err[:120]))

        tool = "hollow_tour"
        rc, out, err = run(tool, [], tmp)
        lines = [ln for ln in err.splitlines() if ln.strip()]
        check(rc == 2 and len(lines) == 1 and "--data" in lines[0] and printed(out, "data") is None,
              "hollow_tour refuses to run without --data (rc %s, %r)" % (rc, lines[:1]))
        world = os.path.join(scratch, "world")
        rc, out, err = run(tool, ["--data", world], tmp)
        check(rc == 0 and printed(out, "data") == world and printed(out, "out") == os.path.join(world, "shots")
              and not os.path.exists(world), "hollow_tour --data <outside> prints it and <data>/shots as the out dir (rc %s, %s, %s)"
              % (rc, printed(out, "data"), printed(out, "out")))
        refused(tool, ["--data", os.path.join(ROOT, ".tour_probe")], tmp, "a data dir inside the repository")
        refused(tool, ["--data", "tour_probe"], tmp, "a data dir relative to the repository")
        refused(tool, ["--data", world, "--out", repo_in], tmp, "an out dir inside the repository (data outside)")
        refused(tool, ["--data", os.path.join(link, "w")], tmp, "a data dir reached through a symlink into the repository")
        if main_co and real(main_co) != real(ROOT):
            refused(tool, ["--data", os.path.join(main_co, "tour_probe")], tmp, "a data dir in the worktree's main checkout")
        rc, out, err = run(tool, ["--data", world, "--out", os.path.join(scratch, "shots")], tmp,
                           env_extra={"NODE_PATH": os.path.join(scratch, "none")})
        check(rc == 0 and printed(out, "out") == os.path.join(scratch, "shots"),
              "hollow_tour: a dry run needs no Playwright, --out outside taken (rc %s)" % rc)

        # the Python they spawn: PYTHONDONTWRITEBYTECODE=1 python3 -B, never -I
        for t in TOOLS:
            src = open(os.path.join(ROOT, "tools", t + ".mjs"), encoding="utf-8").read()
            # (each call's argument list, and its options object - read over the next lines, up to 400 characters)
            calls = [(m.group(1), src[m.end():m.end() + 400])
                     for m in re.finditer(r"spawn(?:Sync)?\(\s*'python3'\s*,\s*\[([^\]]*)\]", src)]
            ok = bool(calls) and all(a.strip().startswith("'-B'") and "PYTHONDONTWRITEBYTECODE: '1'" in o and "'-I'" not in a
                                     for a, o in calls)
            check(ok, "%s spawns Python as PYTHONDONTWRITEBYTECODE=1 python3 -B, never -I (%d call(s))" % (t, len(calls)))
            check(not re.search(r"path\.join\(\s*ROOT\s*,\s*'\.", src),
                  "%s has no output default under the repository (no path.join(ROOT, '.<dir>'))" % t)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    after = set(os.listdir(ROOT))
    check(after == before, "nothing new at the repository's root after the runs (%s)" % sorted(after - before))
    clock.judge(check, 10.0, "the suite, node included,", extra=-kids())
    print("%d checks failed" % len(FAILS) if FAILS else "all checks passed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
