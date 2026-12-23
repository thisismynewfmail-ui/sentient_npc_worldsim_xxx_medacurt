"""One kind's client gate, in half a minute (Node only, no browser; writes nothing into the tree):

    python3 -B run.py                                   the demo kind on the integration preview
    python3 -B run.py --kind lung --tree <worktree>     your kind in your worktree (its module listed in its aggregator)
    python3 -B run.py --suite                           the whole tests/test_hollow_factory_client.py with the demo in it (your kind: the suite's own --kind)

What tests/test_hollow_factory_client.py --kind <key> judges of a kind (its draws, triangles, vertices, far share, bytes, frame() against its declared
budget and class), and what no suite does: demo.st2, its busiest state; a tile without `on`; no power, switched off; currents that race; the sound's names;
and which bytes a frame are YOURS, by function and line (V8's heap profiler over the suite's own scene, summed over kind_<key>.js).
"""
import argparse, glob, json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
CLASS = {"hero": (14, 4, 30000, 32000), "standard": (9, 4, 14000, 20000), "row": (7, 4, 8000, 20000), "fixture": (10, 4, 14000, 20000)}
FX = ["arc", "peal", "haze", "startle", "capsule", "bobbin", "flask", "heart", "strike", "scream", "seen", "missing", "vent", "jam", "grow",
      "overload", "hold_noise"]
DEMO_SPEC = {"slots": 1, "pose": "loom", "st": ["level", "flow", "jam", "tray", "clue"], "live": False}      # (what its KindSpec row would say)
NODE = shutil.which("node") or "/opt/node22/bin/node"
fails = []


def say(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)
    return ok


def copy_web(tree, dst, kind):
    """A copy of web/js to run on; for the demo its module and its line in an aggregator are laid in (as a real kind's stub has them)."""
    os.makedirs(dst)
    shutil.copytree(os.path.join(tree, "web", "js"), os.path.join(dst, "js"))
    os.symlink(os.path.join(tree, "web", "lib"), os.path.join(dst, "lib"))
    if kind == "demo":
        hol = os.path.join(dst, "js", "hollow")
        shutil.copy(os.path.join(HERE, "kind_demo.js"), hol)
        path = os.path.join(hol, "kinds_fold.js")
        src = open(path, encoding="utf-8").read()
        i = src.rindex("collect({")
        open(path, "w", encoding="utf-8").write("import * as demo from './kind_demo.js';\n" + src[:i] + "collect({ demo, " + src[i + len("collect({"):])


def spec_of(tree, kind):
    """The server's row (slots, pose, st keys): read in a child, so that this process stays clean."""
    code = ("import sys, json; sys.path.insert(0, %r)\nfrom sentient.hollow import kindspec as KS\nr = KS.spec(%r)\n"
            "print(json.dumps({'slots': r['slots'], 'pose': r['pose'] if r.get('holds') else None, 'st': list(r.get('st') or {}), 'live': bool(r['live']), 'power': r.get('needs_power') is not False}))" % (tree, kind))
    p = subprocess.run([sys.executable, "-B", "-c", code], capture_output=True, text=True)
    try:
        row = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return None
    path = os.path.join(tree, "sentient", "hollow", "dev_%s.py" % kind)
    st0 = re.search(r"\n    def st0\(.*?(?=\n    def |\n    @|\n\S|\Z)", open(path, encoding="utf-8").read(), re.S) if os.path.exists(path) else None
    row["on0"] = bool(st0 and re.search(r'"on": *(True|1)\b|\bon=(True|1)\b', st0.group(0)))                     # (does its first tile carry `on` already?)
    return row


def start(tree, tmp, kind):
    """check.mjs on a copy whose three.js counts what is made (the suite's own counting module)."""
    copy_web(tree, os.path.join(tmp, "w"), kind)
    lib = "file://" + os.path.join(tree, "web", "lib", "three.module.min.js")
    src = open(os.path.join(tree, "tests", "test_hollow_factory_client.py"), encoding="utf-8").read()
    open(os.path.join(tmp, "three_counted.mjs"), "w").write(re.search(r'COUNTED_THREE = r"""(.*?)"""', src, re.S).group(1) % (lib, lib))
    for f in glob.glob(os.path.join(tmp, "w", "js", "*.js")) + glob.glob(os.path.join(tmp, "w", "js", "hollow", "*.js")):
        to = os.path.join(tmp, "js", os.path.relpath(f, os.path.join(tmp, "w", "js")))
        os.makedirs(os.path.dirname(to), exist_ok=True)
        open(to, "w", encoding="utf-8").write(open(f, encoding="utf-8").read().replace("from 'three'", "from 'file://%s/three_counted.mjs'" % tmp))
    json.dump({"spec": DEMO_SPEC if kind == "demo" else spec_of(tree, kind), "fx": ["hollow_" + k for k in FX]}, open(os.path.join(tmp, "data.json"), "w"))
    open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
    shutil.copy(os.path.join(HERE, "check.mjs"), tmp)
    return subprocess.Popen([NODE, os.path.join(tmp, "check.mjs"), "file://" + tmp, kind], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)


# laid into the suite's heap run before its windows: 600 frames under the sampling profiler, bytes a frame by the file that made them
PROF = """
  const ses = new INSP.Session(); ses.connect(); let prof = null;
  ses.post('HeapProfiler.startSampling', { samplingInterval: 16, includeObjectsCollectedByMinorGC: true, includeObjectsCollectedByMajorGC: true }, () => {});
  for (let i = 0; i < 600; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }
  ses.post('HeapProfiler.stopSampling', (e, r) => { prof = r.profile; }); ses.disconnect();
  const own = {}; let ownSum = 0;
  const walk = (nd, inside) => {
    const c = nd.callFrame, here = inside || c.url.endsWith('/kind_KEY.js');
    if (here && nd.selfSize) { const w = c.functionName + ' (' + c.url.split('/').pop() + ':' + (c.lineNumber + 1) + ')'; own[w] = (own[w] || 0) + nd.selfSize / 600; ownSum += nd.selfSize / 600; }
    for (const k of nd.children) walk(k, here);
  };
  walk(prof.head, false);
  globalThis.__own = { sum: +ownSum.toFixed(1), by: Object.entries(own).filter((x) => x[1] >= 0.5).sort((a, b) => b[1] - a[1]).slice(0, 6).map((x) => x[0] + ' ' + x[1].toFixed(1)) };
  while (fr < 600) measure(true, wins);"""


def swap(s, old, new):
    """s with old, which must be in it once, replaced: when the suite has changed this runner stops, it never leaves a check out"""
    if s.count(old) != 1:
        raise SystemExit("run.py: tests/test_hollow_factory_client.py of this tree has %r %d times, not once: the runner must follow it" % (old.strip()[:60], s.count(old)))
    return s.replace(old, new)


def suite(tree, tmp, kind, only_heap):
    """tests/test_hollow_factory_client.py of `tree`, run from this process on the copy with the kind in it (its stand-ins for the other kinds and all)."""
    sys.dont_write_bytecode = True
    sys.path[:0] = [tree, os.path.join(tree, "tests")]
    import test_hollow_factory_client as T
    if not os.path.exists(os.path.join(tmp, "web")):
        copy_web(tree, os.path.join(tmp, "web"), kind)
    T.ROOT = tmp
    sys.argv = sys.argv[:1]                                                                            # (the suite reads --kind there itself, and knows no "demo")
    if kind == "demo":
        T.NEW_KINDS.append(("demo", "stool", "fold", "standard", 1))
        getattr(T, "NEW", set()).add("demo")
    if not only_heap:
        return T
    getattr(T, "KEYS", []).append(kind)                                                                # (this kind alone in the scene; a suite older than 06dd860: every kind)
    js = swap(T.RUN_JS, "\n  while (fr < 600) measure(true, wins);", PROF.replace("KEY", kind))
    js = swap(js, "gc: !!globalThis.gc, builtAll", "own: globalThis.__own, gc: !!globalThis.gc, builtAll")
    js = swap(js, "const stA = devs.map((d) => d.st)",                                                 # (its busiest state, from the warm-up on)
              "const stA = devs.map((d) => (d.kind === '%s' && d.K.demo.st2 ? Object.assign({}, d.st, d.K.demo.st2) : d.st))" % kind)
    js = js.replace("for (let i = 0; i < 90; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }\n    const w1 = [];",
                    "for (let i = 0; i < 900; i++) { n++; if (i % 90 === 89) flip(false); move(n); advance(1 / 60); D.update(1 / 60, cam); }\n    const w1 = [];")      # (one kind alone: after 90
    # frames V8 has not compiled the still scene yet, its base comes out at 719 bytes instead of 15, and hides whatever the kind makes)
    T.RUN_JS = "import * as INSP from 'node:inspector';\n" + js
    how = ("the middle of 600 frames" if "yardMs" in js else "the fastest of six rounds of 100 frames" if "for (let r = 0; r < 6; r++)" in js else
           "the mean over 600 frames") + ("" if "yardMs" in js else "; merge factory-next: its suite measures this better")
    real, got = subprocess.Popen, {}
    T.subprocess.Popen = lambda cmd, **kw: real(cmd if cmd[-1] == "heap" else ["echo", "{}"], **(kw if cmd[-1] == "heap" else {k: v for k, v in kw.items() if k != "cwd"}))
    T.judge = lambda res: got.update(res.get("heap") or {}, how=how, bound=getattr(T, "HEAP_KIND", None))
    keep = sys.stdout
    sys.stdout = open(os.devnull, "w")
    try:
        T.main()
    finally:
        sys.stdout = keep
        T.subprocess.Popen = real
    return got


def one(tree, kind):
    tmp = tempfile.mkdtemp(prefix="kind_%s_" % kind)
    try:
        p = start(tree, tmp, kind)
        heap = suite(tree, tmp, kind, True)
        so, se = p.communicate(timeout=300)
        try:
            a = json.loads(so.strip().splitlines()[-1])
        except (ValueError, IndexError):
            return say(False, (se or so)[-1800:])
        if a.get("err"):
            return say(False, a["err"])
        read = lambda *q: open(os.path.join(tmp, "w", "js", *q), encoding="utf-8").read()
        a["noHelper"] = sorted(set(re.findall(r"\bau\.(hollow\w+)", read("hollow", "kind_%s.js" % kind))) - set(re.findall(r"^  (hollow\w+)\(", read("audio.js"), re.M))) if os.path.exists(
            os.path.join(tmp, "w", "js", "hollow", "kind_%s.js" % kind)) else None
        judge(a, heap, kind)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def judge(a, heap, kind):
    M, S, R, T = a["meta"], a["size"], a["run"], a["steady"]
    for name, sec in (("size", S), ("run", R), ("steady", T), ("heap", heap)):
        if sec.get("err"):
            return say(False, "%s: %s" % (name, sec["err"]))
    B, sp, c = M["budget"], M["spec"], CLASS[M["tier"]]
    say(not M["stub"] or not (sp or {}).get("live"), "tier %s, %d seat(s), pose %s%s" % (M["tier"], M["seats"], M["pose"], ", still a stub" if M["stub"] else ""))
    if sp:
        gen = {"on", "fault", "broken", "gr", "clue"}
        say(M["seats"] == sp["slots"] and (not sp["slots"] or M["pose"] == sp["pose"]), "its seats and pose are the server row's (%s slots, %s)" % (sp["slots"], sp["pose"]))
        miss, extra = sorted(set(sp["st"]) - set(M["reads"]) - gen), sorted(set(M["reads"]) - set(sp["st"]) - gen)
        say(not miss and not extra, "every published st key is in `reads`, every read key is published (unread %s, unpublished %s)" % (miss, extra))
        odd = sorted(set(M["demo"]) - set(sp["st"]) - gen)
        say(not odd, "demo.st and demo.st2 hold only keys the server sends (%s)" % odd)
    say(M["poseKnown"], "its pose is registered")
    say(B["draws"] <= c[0] and B["drawsFar"] <= c[1] and B["tris"] <= c[2], "the declared budget is inside its class (%s; %s)" % (B, c))
    n, f = S["near"], S["far"]
    nt, ft, z = n["tris"] + n["batchTris"], f["tris"] + f["batchTris"], S["busy"]
    say(S["nearTier"] == 0 and max(n["draws"], z["draws"]) <= B["draws"] and max(nt, z["tris"] + z["batchTris"]) <= B["tris"], "near: %d draws (%d), %d triangles (%d)%s; in demo.st2, its busiest state, %d and %d" % (
        n["draws"], B["draws"], nt, B["tris"], ", its base the batch's" if n["batched"] else "", z["draws"], z["tris"] + z["batchTris"]))
    say(S["farTier"] == 1 and f["draws"] <= (min(2, B["drawsFar"]) if M["batch"] else B["drawsFar"]) and ft <= 0.4 * nt + 1,
        "far: %d draws (%d; 2 of its own in a batch), %d triangles = %.0f %% of the near ones (40 %%)" % (f["draws"], B["drawsFar"], ft, 100.0 * ft / max(1, nt)))
    say(S["verts"] <= c[3] and S["farVerts"] <= 6000, "static vertices %d (%d), far %d (6000)" % (S["verts"], c[3], S["farVerts"]))
    print("     static parts near [triangles, vertices]: %s\n     static parts far  [triangles, vertices]: %s" % (S["staticNear"], S["staticFar"]))
    print("     its base fills %s .. %s" % tuple(S["box"]))
    say(not S["nan"], "no NaN in its geometry (%s)" % S["nan"])
    if "beacons" in S:
        say(any(b >= 0.05 for b in S["beacons"]), "it shows beacons in the beacon tier (%s)" % S["beacons"])
    errs = sorted(set(S["errs"] + R["errs"] + T["errs"]))
    say(not errs, "every state, junk value and effect without an error (%s)" % errs[:3])
    say(not R.get("fxNull"), "onFx survives a device that is not built (v null) (%s)" % R.get("fxNull"))
    w = a["flow"]
    say(not w.get("err") and not w["bad"], "its currents run on evenly whatever changes: %s uFlow / uSpeed followed (%s)" % (w.get("n"), w.get("err") or (
        "%s: the shader draws at uTime * speed, so never ease the speed: `s.tide += speed * dt; dv.uFlow = s.tide / Math.max(.01, f.t %% 3600)`" % w["bad"] if w["bad"] else "even")))
    if w.get("pops"):
        print("note a solid piece stands there, or is gone, from one frame to the next: %s. What the machine makes must be set down and lifted off (`tray` in kind_demo.js); what a hand puts there (a wedge), or what begins inside a solid part, may" % w["pops"])
    arm = a["arm"]
    for q, what in (("out", "where the finished piece lies"), ("in", "where supplies go in")):
        x = arm.get(q)
        if arm.get("err") or (x or {}).get("junk"):
            say(False, "`%s` must be [x, y, z]: %s" % (q, arm.get("err") or x))
        elif x:
            say(not x["hit"] and (x["her"] is None or x["her"] >= 0.4), "`%s`, %s: 0.5 m free above it for the rail's arm, %s m beside her%s" % (q, what, x["her"], " (in the way: %s)" % x["hit"] if x["hit"] else ""))
        else:
            print("     no `%s` (%s): a machine that makes or eats something solid gives it (LESSONS.md 138)" % (q, what))
    o = a["on"]
    if o.get("err"):
        say(False, "on: %s" % o["err"])
    elif "on" in (sp or {}).get("st", []) or (sp or {}).get("on0"):
        print("     its server sends `on` from the start (its row, or st0): a tile without it is not judged%s" % (
            "; but without it the model differs (%s), and the galleries' demo.st has none: `st.on !== false` is right in both" % o["absent"] if o["same"] and o["absent"] and not o["inDemo"] else ""))
    else:
        say(not o["same"] or not o["absent"], "a tile without `st.on` (every machine never stopped yet) runs like `on: true` (%s)" % (
            ("differs in %s: write `st.on !== false`" % o["absent"] if o["absent"] else "%d numbers alike" % o["watched"]) if o["same"] else "not judged: two equal runs differ"))
        if o["inDemo"]:
            print("     take `on` out of demo.st: a gallery state with it hides that fault")
    for q, what, why in ((o.get("dark"), "without power (pw 0)", "pwK and glowK have a floor of .25: motors x `live * pwK`, lights x `(.25 + .75 * live) * glowK`"), (o.get("off"), "switched off", "the same `live`")):
        if what.startswith("without") and (sp or {}).get("power") is False:
            print("     its row says needs_power False: it runs without the deck's power (moves: %s; shines: %s)" % ((q or {}).get("moves"), (q or {}).get("lit")))
        elif q:
            say(not q["moves"] and not q["lit"], "%s it is at rest and its lights are down%s" % (what, " (moves: %s; shines on: %s; %s)" % (q["moves"], q["lit"], why) if q["moves"] or q["lit"] else ""))
    L = R["light"]
    say(L["max"] <= 0.25 and not L["bad"], "the light rule: the biggest step of %d watched glows in one frame is %.3f (0.25; aim for 0.2) by %s %s" % (L["watched"], L["max"], L["worst"], L["bad"]))
    s = R["sound"]
    say(s["after"] == 0, "its sound lets go of every node (radius %s, %d one-shots in 10 s, %d nodes left)" % (s["r"], s["plays"], s["after"]))
    if a.get("noHelper") is not None:
        say(not a["noHelper"], "every au.hollow* it calls is in audio.js (a wrong name behind its guard is silent for ever) (%s)" % a["noHelper"])
    say(T["three"] == 0 and T["typed"] == 0, "no THREE object and no typed array in 600 frames (%s, %s %s)" % (T["three"], T["typed"], T["by"]))
    h, own = heap["alloc"], heap["alloc"].get("own") or {}
    if say("sum" in own, "its own bytes were sampled"):
        say(own["sum"] < 8, "kind_%s.js makes %.1f bytes a frame in the suite's scene, in demo.st2 (0) %s" % (kind, own["sum"], own["by"]))
    if heap["bound"]:
        per = (heap.get("heapKind") or {}).get(kind)
        say(per is not None and per <= heap["bound"], "the suite's own measure: %s bytes a frame for a device of this kind (%d)" % (per, heap["bound"]))
    else:
        say(h["heapPerFrame"] is not None and h["heapPerFrame"] <= 256, "that scene, every kind in it: %s bytes a frame (256)" % h["heapPerFrame"])
    ms, yard = heap["frameMs"].get(kind), max(0.05, heap.get("yardMs") or 0)
    say(ms is not None and ms <= yard, "frame() %s ms a device, %s (0.05%s)" % (ms, heap["how"], "" if yard == 0.05 else "; a fixed piece of work of 0.05 ms takes %.3f on this machine now" % yard))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", default="demo")
    ap.add_argument("--tree", default=PREVIEW)
    ap.add_argument("--suite", action="store_true")
    o = ap.parse_args()
    t0, tree = time.time(), os.path.abspath(o.tree)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    if o.suite:
        tmp = tempfile.mkdtemp(prefix="suite_%s_" % o.kind)
        try:
            T = suite(tree, tmp, o.kind, False)
            src = open(os.path.join(tmp, "web", "js", "hollow", "kind_%s.js" % o.kind), encoding="utf-8").read() if o.kind not in T.BUDGETS else ""
            if src and not hasattr(T, "NEW"):                          # (a suite older than 06dd860 knows the budgets of the old kinds alone)
                tier = re.search(r"\btier: '(\w+)'", src).group(1)
                b = re.search(r"\bbudget: \{ draws: (\d+), drawsFar: (\d+), tris: (\d+)", src)
                T.TIER[o.kind] = tier
                T.BUDGETS[o.kind] = dict(zip(("draws", "drawsFar", "tris"), map(int, b.groups()) if b else (CLASS[tier][0], CLASS[tier][1], CLASS[tier][2])))
            sys.exit(T.main())
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    one(tree, o.kind)
    print("%s in %.1f s" % ("%d FAILED" % len(fails) if fails else "ALL OK", time.time() - t0))
    sys.exit(1 if fails else 0)
