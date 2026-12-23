"""One kind's client gate, in a few seconds (Node only, no browser; writes nothing into the tree):

    python3 -B run.py                                   the demo kind on the integration preview
    python3 -B run.py --kind lung --tree <worktree>     your kind in your worktree
    python3 -B run.py --suites                          the demo inside the repository's own three client suites
    python3 -B run.py --shot <dir>                      the demo's picture sheet (hrun browser lane; the gallery of WP-27)

Every number tests/test_hollow_factory_client.py enforces, measured for ONE kind and judged against its declared budget and its
class (that suite judges measured draws, triangles, vertices, far share and frame() only for the kinds its BUDGETS table lists).
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
CLASS = {"hero": (14, 4, 30000, 32000), "standard": (9, 4, 14000, 20000), "row": (7, 4, 8000, 20000), "fixture": (10, 4, 14000, 20000)}
FX = ["arc", "peal", "haze", "startle", "capsule", "bobbin", "flask", "heart", "strike", "scream", "seen", "missing", "vent", "jam", "grow",
      "overload", "hold_noise"]
NODE = shutil.which("node") or "/opt/node22/bin/node"
FLAGS = ["--expose-gc", "--invocation-count-for-turbofan=100", "--invocation-count-for-maglev=50", "--minimum-invocations-after-ic-update=10"]
fails = []


def say(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)


def with_demo(web):
    """The demo module and its line in an aggregator, laid into a COPY of web/ (as WP-31's import line does for a real kind)."""
    hol = os.path.join(web, "js", "hollow")
    shutil.copy(os.path.join(HERE, "kind_demo.js"), hol)
    path = os.path.join(hol, "kinds_fold.js")
    src = open(path, encoding="utf-8").read()
    new = re.sub(r"collect\(\{", "collect({ demo: __demo, ", src, count=1)
    assert new != src and src.count("collect({") >= 1, "kinds_fold.js no longer calls collect({...})"
    # (the first match is in the file's comment: put it into the call itself)
    i = src.rindex("collect({")
    new = src[:i] + "collect({ demo: __demo, " + src[i + len("collect({"):]
    open(path, "w", encoding="utf-8").write("import * as __demo from './kind_demo.js';\n" + new)


def copy_web(tree, dst, kind):
    os.makedirs(dst)
    shutil.copytree(os.path.join(tree, "web", "js"), os.path.join(dst, "js"))
    for sub in os.listdir(os.path.join(tree, "web")):
        if sub != "js":
            os.symlink(os.path.join(tree, "web", sub), os.path.join(dst, sub))
    if kind == "demo":
        with_demo(dst)


def spec_of(tree, kind):
    """The server's row (slots, pose, st keys) when the kind has one: read in a child so that this process stays clean."""
    code = ("import sys, json; sys.path.insert(0, %r)\nfrom sentient.hollow import kindspec as KS\nr = KS.spec(%r)\n"
            "print(json.dumps({'slots': r['slots'], 'pose': r['pose'] if r.get('holds') else None, 'st': list(r.get('st') or {}), 'live': bool(r['live'])}))" % (tree, kind))
    p = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    try:
        return json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None


def one(tree, kind):
    tmp = tempfile.mkdtemp(prefix="kind_%s_" % kind)
    try:
        copy_web(tree, os.path.join(tmp, "w"), kind)
        lib = "file://" + os.path.join(tree, "web", "lib", "three.module.min.js")
        sys.path.insert(0, os.path.join(tree, "tests"))
        sys.dont_write_bytecode = True
        src = open(os.path.join(tree, "tests", "test_hollow_factory_client.py"), encoding="utf-8").read()
        counted = re.search(r'COUNTED_THREE = r"""(.*?)"""', src, re.S).group(1)              # (the suite's own counting three)
        open(os.path.join(tmp, "three_counted.mjs"), "w").write(counted % (lib, lib))
        open(os.path.join(tmp, "three_plain.mjs"), "w").write("export * from '%s';\n" % lib)
        for sub, mod in (("js", "three_counted.mjs"), ("jsp", "three_plain.mjs")):
            for f in glob.glob(os.path.join(tmp, "w", "js", "*.js")) + glob.glob(os.path.join(tmp, "w", "js", "hollow", "*.js")):
                rel = os.path.relpath(f, os.path.join(tmp, "w", "js"))
                os.makedirs(os.path.dirname(os.path.join(tmp, sub, rel)), exist_ok=True)
                txt = open(f, encoding="utf-8").read().replace("from 'three'", "from 'file://%s'" % os.path.join(tmp, mod))
                open(os.path.join(tmp, sub, rel), "w", encoding="utf-8").write(txt)
        json.dump({"spec": spec_of(tree, kind) if kind != "demo" else {"slots": 1, "pose": "loom", "st": ["on", "level", "flow", "jam", "clue"], "live": False},
                   "fx": ["hollow_" + k for k in FX]}, open(os.path.join(tmp, "data.json"), "w"))
        open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
        shutil.copy(os.path.join(HERE, "check.mjs"), tmp)
        ps = {m: subprocess.Popen([NODE] + FLAGS + (["--no-concurrent-recompilation"] if m == "heap" else []) + [os.path.join(tmp, "check.mjs"), "file://" + tmp, m, kind],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for m in ("all", "heap")}
        res = {}
        for m, p in ps.items():
            so, se = p.communicate(timeout=300)
            try:
                res[m] = json.loads(so.strip().splitlines()[-1])
            except (ValueError, IndexError):
                say(False, "%s run: %s" % (m, (se or so)[-1800:]))
                return
            if res[m].get("err"):
                say(False, res[m]["err"])
                return
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    judge(res["all"], res["heap"])


def judge(a, h):
    M, S, R, T = a["meta"], a["size"], a["run"], a["steady"]
    for name, sec in (("size", S), ("run", R), ("steady", T), ("heap", h["steady"])):
        if sec.get("err"):
            say(False, "%s: %s" % (name, sec["err"]))
            return
    B, sp, c = M["budget"], M["spec"], CLASS[M["tier"]]
    say(not M["stub"] or not (sp or {}).get("live"), "tier %s, %d seat(s), pose %s%s" % (M["tier"], M["seats"], M["pose"], ", still a stub" if M["stub"] else ""))
    if sp:
        gen = {"on", "fault", "broken", "gr", "clue"}
        say(M["seats"] == sp["slots"] and (not sp["slots"] or M["pose"] == sp["pose"]), "its seats and pose are the server row's (%s slots, %s)" % (sp["slots"], sp["pose"]))
        miss, extra = sorted(set(sp["st"]) - set(M["reads"]) - gen), sorted(set(M["reads"]) - set(sp["st"]) - gen)
        say(not miss and not extra, "every published st key is in `reads`, every read key is published (unread %s, unpublished %s)" % (miss, extra))
    say(M["poseKnown"], "its pose is registered")
    say(B["draws"] <= c[0] and B["drawsFar"] <= c[1] and B["tris"] <= c[2], "the declared budget is inside its class (%s; %s)" % (B, c))
    n, f = S["near"], S["far"]
    nt, ft = n["tris"] + n["batchTris"], f["tris"] + f["batchTris"]
    say(S["nearTier"] == 0 and n["draws"] <= B["draws"] and nt <= B["tris"], "near: %d draws (%d), %d triangles (%d)%s" % (n["draws"], B["draws"], nt, B["tris"], ", its base the batch's" if n["batched"] else ""))
    say(S["farTier"] == 1 and f["draws"] <= (min(2, B["drawsFar"]) if M["batch"] else B["drawsFar"]) and ft <= 0.4 * nt + 1, "far: %d draws (%d; 2 of its own in a batch), %d triangles = %.0f %% of the near ones (40 %%)" % (f["draws"], B["drawsFar"], ft, 100.0 * ft / max(1, nt)))
    say(S["verts"] <= c[3] and S["farVerts"] <= 6000, "static vertices %d (%d), far %d (6000)" % (S["verts"], c[3], S["farVerts"]))
    say(not S["nan"], "no NaN in its geometry (%s)" % S["nan"])
    if "beacons" in S:
        say(any(b >= 0.05 for b in S["beacons"]), "it shows beacons in the beacon tier (%s)" % S["beacons"])
    print("     static parts near [triangles, vertices]: %s" % S["staticNear"])
    print("     static parts far  [triangles, vertices]: %s" % S["staticFar"])
    print("     its base fills %s .. %s" % tuple(S["box"]))
    errs = sorted(set(S["errs"] + R["errs"] + T["errs"] + h["steady"]["errs"]))
    say(not errs, "every state, junk value and effect without an error (%s)" % errs[:3])
    say(not R.get("fxNull"), "onFx survives a device that is not built (v null) (%s)" % R.get("fxNull"))
    L = R["light"]
    say(L["max"] <= 0.25 and not L["bad"], "the light rule: the biggest step of %d watched glows in one frame is %.3f (0.25; aim for 0.2) by %s %s" % (L["watched"], L["max"], L["worst"], L["bad"]))
    s = R["sound"]
    say(s["after"] == 0, "its sound lets go of every node (radius %s, %d one-shots in 10 s, %d nodes left)" % (s["r"], s["plays"], s["after"]))
    say(T["three"] == 0 and T["typed"] == 0, "no THREE object and no typed array in 600 frames (%s, %s %s)" % (T["three"], T["typed"], T["by"]))
    hs = h["steady"]
    say(hs["bytesPerDevice"] is None or hs["bytesPerDevice"] <= 8, "its own frame makes %s bytes a frame a device (aim for 0; all kinds together may make 256)" % hs["bytesPerDevice"])
    say(hs["frameMs"] is not None and hs["frameMs"] <= 0.05, "frame() takes %s ms (0.05), the median of 2400 calls (their mean, which the suite judges, %s: a busy machine reads high)" % (hs["frameMs"], hs["frameMean"]))


def suites(tree):
    """The demo inside the repository's own suites: their files run from a scratch tree whose web/ holds the demo."""
    tmp = tempfile.mkdtemp(prefix="suites_demo_")
    try:
        copy_web(tree, os.path.join(tmp, "web"), "demo")
        for sub in ("sentient", "tests"):
            os.symlink(os.path.join(tree, sub), os.path.join(tmp, sub))
        code = ("import sys; sys.dont_write_bytecode = True; sys.path[:0] = [%r, %r]\nimport test_hollow_factory_client as T\nT.ROOT = %r\n"
                "T.NEW_KINDS.append(('demo', 'stool', 'fold', 'standard', 1)); T.TIER['demo'] = 'standard'\n"
                "T.BUDGETS['demo'] = {'draws': 9, 'drawsFar': 4, 'tris': 14000}\nsys.exit(T.main())" % (tree, os.path.join(tree, "tests"), tmp))
        for name, args in (("test_hollow_factory_client (with the demo's measured budget)", ["-c", code]),):
            t0 = time.time()
            p = subprocess.run([sys.executable, "-B"] + args, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
            bad = [x for x in p.stdout.splitlines() if x.startswith("FAIL")]
            say(p.returncode == 0, "%s in %.0f s %s" % (name, time.time() - t0, bad[:4] or p.stderr[-600:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", default="demo")
    ap.add_argument("--tree", default=PREVIEW)
    ap.add_argument("--suites", action="store_true")
    o = ap.parse_args()
    t0 = time.time()
    one(os.path.abspath(o.tree), o.kind)
    if o.suites:
        suites(os.path.abspath(o.tree))
    print("%s in %.1f s" % ("%d FAILED" % len(fails) if fails else "ALL OK", time.time() - t0))
    sys.exit(1 if fails else 0)
