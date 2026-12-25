"""How everything in a reclamation works moves (web/js/android/plant, mimes.js, moves.js): nobody jumps from one place to another, what a claw holds is in
the claw, and no two models of android behave alike.

    python3 tests/test_plant_motion.py               all of it, its parts at the same time (about a minute and a half)
    python3 tests/test_plant_motion.py grand         only the great works of a metropolis: the machines nobody else has (about 45 s)
    python3 tests/test_plant_motion.py meter [kinds] what jumps, by machine and by run (for whoever is working on one)
    python3 tests/test_plant_motion.py folk          only the androids

It records a plant at work on the server (tools/plant_clips.py), plays every run at sixty pictures a second in Node, and measures.  SENTIENT_TEST_WORLD names
a world to stand the plant in, else one is made (about 40 s more).
"""
import collections
import json
import os
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_androids_client as C  # noqa: E402  (a page without a browser)

FAILS, N = [], [0]


def check(ok, what):
    N[0] += 1
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


# ================================================================================================ the machines
METER_JS = C.HEAD_JS + r"""
import { readFileSync, writeFileSync } from 'node:fs';
const { PlantView } = await import(R + 'js/android/plant/view.js'), clips = Object.values(JSON.parse(readFileSync(process.argv[3], 'utf8'))), O = JSON.parse(process.argv[4]);
let errs = new Set(); console.error = (...a) => errs.add(a.map((x) => (x && x.stack) || String(x)).join(' ').slice(0, 420)); console.warn = () => {};
const kinds = O.k ? O.k.split(',') : null, res = [], dt = 1 / 60, W = new THREE.Vector3(), V = new THREE.Vector3(); let ci = 0; const seen_ = {}; THREE.Frustum.prototype.intersectsSphere = () => true;
for (const c of clips) {
  if (kinds && !kinds.includes(c.k)) continue; if (O.most && (seen_[c.k] = (seen_[c.k] || 0) + 1) > O.most) continue; if (ci++ % O.share[1] !== O.share[0]) continue;
  errs = new Set(); const st = c.full.lay.st.find((q) => q.id === c.id), scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 200); cam.position.set(st.p[0] + 3, st.p[1] + 3, st.p[2] - 6); cam.lookAt(...st.p); cam.updateMatrixWorld();
  const game = { scene, camera: cam, renderer: { domElement: { height: 760 } }, reg: { blocks: [], androids: {} }, entities: null, audio: null, arsenal: { sparks() {}, smoke() {} }, player: null, world: { lightAt: () => [12, 9], get: () => 0, materials: null }, env: null, admin: null };
  const v = new PlantView(game, JSON.parse(JSON.stringify(c.full))); for (let q = 0; q < 300; q++) { v.update(0.0005); if (v.queue && !v.queue.length) break; }
  let t = 0, ei = 0, mi = 0, ms = 0, fr = 0, worst = 0, held = 0, why = ''; const P = new Map(), J = [], own = v.sta.get(c.id), was = new Map(), went = new Set(), sum = (q) => [q.position.x, q.position.y, q.position.z, q.rotation.x * 6, q.rotation.y * 6, q.rotation.z * 6, q.scale.x * 9, q.scale.y * 9, q.scale.z * 9];
  // the machine's own parts: how many of them go anywhere at all while it is at work
  const parts = () => { if (!own || !own.R) return; const L = own.R.arms.map((A, i) => ['arm ' + i, { position: A.p, rotation: { x: 0, y: 0, z: 0 }, scale: { x: 1, y: 1, z: 1 } }]); own.R.in.traverse((q) => { if (q !== own.R.in) L.push([q.uuid, q]); }); for (const [k, q] of L) { const a = sum(q), b = was.get(k); if (!b) was.set(k, a); else if (!went.has(k) && a.some((x, i) => Math.abs(x - b[i]) > 0.5)) went.add(k); } };
  while (t < c.dur + 0.4) {
    t += dt; while (ei < c.ev.length && c.ev[ei][0] <= t) v.onEv(JSON.parse(JSON.stringify(c.ev[ei++][1]))); while (mi < c.mv.length && c.mv[mi][0] <= t) v.onMv(c.mv[mi++][1]); const a0 = performance.now(); v.update(dt); ms += performance.now() - a0; fr++; if (fr % 4 === 0) parts();
    for (const T of v.tok.values()) {
      const C = T.obj, k = T.d.id; if (!C || !C.g.visible) { const q = P.get(k); if (q && q.vis) { q.vis = false; q.gone = t; } continue; } if (T.at[0] === 'e' && !(c.full.lay.ed.find((e) => e.id === T.at[1]) || {}).id) continue;
      let q = P.get(k); if (!q) { q = { L: {}, j: C.jumps, vis: true, o: C }; P.set(k, q); } const at = T.at[0] + ':' + T.at[1] + (T.at[0] === 'e' ? '@' + (+T.x).toFixed(1) : ':' + (T.at[2] ?? '')), what = T.d.k + (C.big ? '+' : '') + (C.limb ? '-' : '');
      if (q.o !== C) { q.o = C; q.j = C.jumps; q.L = {}; } if (C.jumps > q.j && t > 0.05) J.push({ t: +t.toFixed(2), n: 'body', d: +C.last.toFixed(2), a: +(C.lastA || 0).toFixed(2), k: what, at, was: q.at }); q.j = C.jumps;
      if (!q.vis && q.gone !== undefined && t - q.gone > 0.02 && t > 0.3) J.push({ t: +t.toFixed(2), n: 'back', d: 1, a: 0, k: what, at, was: q.at }); q.vis = true; q.at = at;
      // hands, feet and heads (somebody far away is moved ten times a second only: h, how many frames went into this one)
      if (!C.acc) { q.h = Math.max(1, Math.round((t - (q.up ?? t)) / dt)); q.up = t; } else q.h = 1;
      if (C.m && C.big && C.m.j) { C.g.updateWorldMatrix(true, true); for (const n of ['head', 'handL', 'handR', 'ankleL', 'ankleR']) { if (n[0] === 'h' && n !== 'head' && !C.m.arm[n[4]] || n[0] === 'a' && !C.m.legs[n[5]]) { delete q.L[n]; continue; } C.m.j[n].getWorldPosition(W); const u = q.L[n]; if (!u) { q.L[n] = { p: W.clone(), s: 0 }; continue; } const d = W.distanceTo(u.p), h = q.h || 1; if (t > 0.1 && d > Math.max(0.16, u.s * dt * 3 + 0.09)) J.push({ t: +t.toFixed(2), n, d: +d.toFixed(2), a: 0, k: what, at, was: q.at, h }); u.s = d / dt; u.p.copy(W); } }
      // a limb that has just been taken off, or is being put on, is in somebody's claw
      if ((c.k === 'unmaker' || c.k === 'resurrector') && T.at[0] === 's' && T.at[1] === c.id && C.limb) { const S = v.sta.get(c.id); C.g.updateWorldMatrix(true, false); C.limb.grip(0.5, V).applyMatrix4(C.g.matrixWorld); let m = 9; for (const A of S.R.arms) m = Math.min(m, V.distanceTo(S.world([A.p.x, A.p.y, A.p.z]))); held++; if (T.at[2] === 'held' && m > 0.3) { q.loose = (q.loose || 0) + dt; if (q.loose > worst) { worst = q.loose; why = C.limb.slot + ' ' + t.toFixed(1); } } }
    }
  }
  res.push({ k: c.k, name: c.name, dur: c.dur, J, went: went.size, parts: was.size, errs: [...errs], ms: ms / fr, held, worst: +worst.toFixed(2), why }); v.dispose();
}
writeFileSync(process.argv[5], JSON.stringify(res)); process.exit(0);
"""


def record(path, secs=1500, seed=7, grand=False):
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "plant_clips.py"), path, str(secs), str(seed)] + ["grand"] * grand, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=400)
    return os.path.exists(path), r.stdout[-1500:]


def measure(clips, kinds=None, lanes=3, most=0):
    d = tempfile.mkdtemp(prefix="motion")
    js = os.path.join(d, "meter.mjs")
    with open(js, "w", encoding="utf-8") as f:
        f.write(METER_JS)
    ps, out = [], []
    for q in range(lanes):
        o = os.path.join(d, "o%d.json" % q)
        ps.append((o, subprocess.Popen(["node", "--max-old-space-size=2500", js, WEB, clips, json.dumps({"k": kinds, "share": [q, lanes], "most": most}), o], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)))
    for o, pr in ps:
        said = pr.communicate(timeout=400)[0]
        if os.path.exists(o):
            with open(o, encoding="utf-8") as f:
                out += json.load(f)
        else:
            check(False, "the browser's half of it runs: %s" % said[-900:])
    return out


def listing(R):
    for c in sorted(R, key=lambda c: (c["k"], c["name"])):
        for e in c["errs"][:1]:
            print("ERR %s/%s: %s" % (c["k"], c["name"], e))
        if not c["J"]:
            continue
        G = collections.OrderedDict()
        for j in c["J"]:
            G.setdefault((j["n"], j["k"], (j["at"] or "").split("@")[0], (j["was"] or "").split("@")[0]), []).append(j)
        print("%s/%s %.1f s, %.1f ms a frame: %d" % (c["k"], c["name"], c["dur"], c["ms"], len(c["J"])))
        for (n, k, _, _), L in G.items():
            b = max(L, key=lambda x: x["d"] + x["a"] * 0.3)
            print("     %-6s %-6s x%-3d t=%-6s at most %.2f m, %.1f rad   %s <- %s" % (n, k, len(L), b["t"], b["d"], b["a"], b["at"], b["was"]))
    print("%d runs, %d jumps; without one: %d | %.2f ms a frame" % (len(R), sum(len(c["J"]) for c in R), sum(1 for c in R if not c["J"]), sum(c["ms"] for c in R) / max(1, len(R))))


def machines():
    from sentient.androids.plant import stations as S
    path = os.path.join(tempfile.mkdtemp(prefix="clips"), "clips.json")
    ok, said = record(path)
    if not check(ok, "a plant at work is recorded %s" % ("" if ok else said)):
        return
    R = measure(path)
    kinds = {c["k"] for c in R}
    quiet = {"desk", "shop", "mains", "burner", "caster", "elevator", "magnet", "hoist"}                                  # (these take nobody in, or nothing that has a face)
    check(len(R) >= 70 and not set(S.KIND) - kinds - quiet, "%d runs of %d machines; every one that does anything to anybody has some %s" % (len(R), len(kinds), sorted(set(S.KIND) - kinds - quiet)))
    bad = [(c["k"], c["name"], c["errs"][0]) for c in R if c["errs"]]
    check(not bad, "none of them says anything is wrong %s" % bad[:3])
    # nobody is in one place and in the next picture in another.  (Loose stuff may tumble; a drop is a drop)
    far = [(c["k"], c["name"], j) for c in R for j in c["J"] if j["n"] == "body" and (j["d"] > 0.3 or j["a"] > 1.0) and j["k"] not in ("shred", "metal", "ingot", "goods", "rags")]
    check(not far, "nobody jumps: from one frame to the next no body, head or limb is further than a hand's breadth from where it was %s" % far[:4])
    wild = [(c["k"], c["name"], j) for c in R for j in c["J"] if j["n"] not in ("body", "back") and j["d"] > 0.5]
    check(not wild, "no hand, foot or head is thrown about faster than a joint goes %s" % wild[:4])
    back = [(c["k"], c["name"], j) for c in R for j in c["J"] if j["n"] == "back" and j["k"] not in ("shred", "metal", "ingot")]
    check(not back, "nobody is gone for a while and then there again %s" % back[:4])
    H = [c for c in R if c["held"]]
    check(len(H) >= 4 and all(c["worst"] < 0.4 for c in H), "what is taken off somebody is in a claw all the way to the belt (%d runs; at most %.2f s out of one) %s" % (len(H), max([c["worst"] for c in H] or [9]), sorted(((c["worst"], c["name"], c["why"]) for c in H), reverse=True)[:7]))
    check(sum(c["ms"] for c in R) / max(1, len(R)) < 6, "a frame of all that takes %.2f ms" % (sum(c["ms"] for c in R) / max(1, len(R))))


# what comes out of these was carried there by the machine, as a part of it, and only then becomes a thing of its own
BY_HAND = {"maypole", "crank", "packer"}


def grand():
    """The great works: what only a metropolis has."""
    from sentient.androids.plant import layout as LY
    path = os.path.join(tempfile.mkdtemp(prefix="clips"), "clips.json")
    ok, said = record(path, 1100, 12, True)
    if not check(ok, "a great works is recorded %s" % ("" if ok else said)):
        return
    R = measure(path, None, 3, 2)
    kinds, all_ = {c["k"] for c in R}, {s["k"] for s in LY.get("grand").st.values()}
    quiet = {"desk", "shop", "mains", "tank", "bay", "scale", "well", "dynamo", "lungs", "console", "caster"}
    check(len(R) >= 85 and not all_ - kinds - quiet, "%d runs of %d machines; every one of the great works that does anything has some %s" % (len(R), len(kinds), sorted(all_ - kinds - quiet)))
    bad = [(c["k"], c["name"], c["errs"][0]) for c in R if c["errs"]]
    check(not bad, "none of them says anything is wrong %s" % bad[:3])
    loose = ("shred", "metal", "ingot", "goods", "rags")
    far = [(c["k"], c["name"], j) for c in R for j in c["J"] if j["n"] == "body" and (j["d"] > 0.36 or j["a"] > 1.0) and j["k"] not in loose]
    check(not far, "nobody, no limb, no face and nothing made of them jumps from one place to another %s" % far[:4])
    wild = [(c["k"], c["name"], j) for c in R for j in c["J"] if j["n"] not in ("body", "back") and j["d"] > 0.5 * max(1, j.get("h", 1) / 2)]
    check(not wild, "no hand, foot or head goes faster than a joint can %s" % wild[:4])
    back = [(c["k"], c["name"], j) for c in R for j in c["J"] if j["n"] == "back" and j["k"] not in loose and c["k"] not in BY_HAND]
    check(not back, "nobody is gone for a while and then there again %s" % back[:4])
    still = sorted((c["went"], c["parts"], c["k"], c["name"]) for c in R if c["name"] != "idle" and c["went"] < 3 and c["parts"] > 3)
    check(not still, "every machine is really at work: at least three parts of its own go somewhere in every run (%.0f of them on the whole) %s" % (sum(c["went"] for c in R) / max(1, len(R)), still[:6]))
    check(sum(c["ms"] for c in R) / max(1, len(R)) < 6, "a frame of all that takes %.2f ms" % (sum(c["ms"] for c in R) / max(1, len(R))))


# ================================================================================================ the androids
FOLK_JS = C.HEAD_JS + r"""
const MI = await import(R + 'js/android/mimes.js'), { Act } = await import(R + 'js/android/plant/act.js'), { Moves } = await import(R + 'js/android/moves.js'), { AndroidModel } = await import(R + 'js/android/model.js'), DM = await import(R + 'js/android/plant/doom.js');
const KEYS = JSON.parse(process.argv[3]), rnd = (s) => () => { s = (s * 16807) % 2147483647; return (s - 1) / 2147483646; }; let seed = rnd(5); Math.random = () => seed();
out.models = {}; const st = () => ({ on: true, fear: 0.5, near: 0, expr: ['scared', 0.6], yaw: 0, next: null, prev: null, cam: null, camd: 30, still: false, pos: [0, 0, 0], pitch: 0, roll: 0, ax: 0, az: 0 });
for (const c in KEYS) for (const k of KEYS[c]) {
  const m = new AndroidModel({ android: 1, head: D.lookOf(c, k, 'head', 4), body: D.bodyOf(c, k, 4), outfit: {}, seed: 7, dirt: 0, sex: 'f' }), o = MI.own(c, k), q = { own: !!(MI.OWN[c] || {})[k], m: o.m.length + (o.act ? 1 : 0), bad: o.m.filter((x) => !MI.ACTS[x]), W: {}, reach: 0, nan: 0, afoot: 0, step: null };
  // what it does with itself on a hook, with nobody near: how much of its time goes to what
  const A = new Act(m, rnd(31)); let all = 0; for (let i = 0; i < 260; i++) { A.choose('hang', st()); const w = A.a.len; q.W[A.a.k] = (q.W[A.a.k] || 0) + w; all += w; } for (const n in q.W) q.W[n] /= all;
  // ... and that it moves, and never past what a joint can do
  const A2 = new Act(m, rnd(17)), lo = {}, hi = {}; for (let i = 0; i < 900; i++) { A2.step(1 / 30, 'hang', st()); for (const n of ['shoulderL', 'shoulderR', 'head', 'hipL', 'chest']) { const r = m.j[n] && m.j[n].rotation; if (!r) continue; if (!fin(r.x) || !fin(r.y) || !fin(r.z)) q.nan++; for (const x of ['x', 'y', 'z']) { lo[n + x] = Math.min(lo[n + x] ?? 9, r[x]); hi[n + x] = Math.max(hi[n + x] ?? -9, r[x]); } } } for (const n in lo) q.reach = Math.max(q.reach, hi[n] - lo[n]);
  // on its own feet: something of its own, now and then
  if (c !== 'tracked' && c !== 'errand') { const M = m.andr; let n = 0; for (let i = 0; i < 1800; i++) { m.update(1 / 10, { anim: 'idle', emotion: 'neutral', ei: 0, em: null, speed: 0, mv: [0, 0], light: 1, grounded: true, ad: { c: 1, g: 0 } }, {}); if (M.job) n++; } q.afoot = n / 1800; q.step = M.g ? [M.g.roll, M.g.turn, M.g.arm, M.g.out, M.g.el, M.g.lean, M.g.up, ...(M.g.h || [0, 0]), M.g.bob].map((x) => +x.toFixed(3)) : null; }
  // how it goes: every stage has something, for whoever it is
  const C0 = { act: new Act(m, rnd(3)), bare: false }; for (const s of DM.STAGES) for (const z of [1, 2, 3]) { C0.dm = null; const f = DM.last_(C0, s, z); if (!f) { q.nan++; continue; } const P = MI.fresh(); f(P); for (const a of [P.L, P.R, P.l, P.r, P.n, P.c, P.h, P.s]) for (const x of a) if (!fin(x) || Math.abs(x) > 4.5) q.nan++; }
  out.models[c + ':' + k] = q; m.dispose();
}
done();
"""


def folk():
    from sentient.androids import catalog as K
    keys = {c: [m["key"] for m in K.MODELS[c]] for c in K.MODELS}
    d = tempfile.mkdtemp(prefix="folk")
    js = os.path.join(d, "folk.mjs")
    with open(js, "w", encoding="utf-8") as f:
        f.write(FOLK_JS)
    ps = [subprocess.Popen(["node", js, WEB, json.dumps({c: keys[c] for c in cs})], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) for cs in (("basic", "tracked", "errand"), ("fembot", "nandroid", "labor"))]
    M = {}
    for p in ps:
        o, e = p.communicate(timeout=300)
        i = o.rfind("@@")
        if not check(i >= 0, "the androids' half of it runs %s" % ("" if i >= 0 else e[-700:])):
            return
        M.update(json.loads(o[i + 2:])["models"])
    check(len(M) == sum(len(v) for v in keys.values()) and all(q["own"] and q["m"] and not q["bad"] for q in M.values()), "every one of the %d models has movements of its own %s" % (len(M), [k for k, q in M.items() if not q["own"] or not q["m"] or q["bad"]][:6]))
    check(not [k for k, q in M.items() if q["nan"]], "and none of them bends a joint to nowhere %s" % [k for k, q in M.items() if q["nan"]][:6])
    check(all(q["reach"] > 0.35 for q in M.values()), "every one of them moves, hanging there %s" % sorted((q["reach"], k) for k, q in M.items())[:3])

    def apart(a, b):
        return sum(abs(a.get(k, 0) - b.get(k, 0)) for k in set(a) | set(b))
    close, mean = [], {}
    for c, L in keys.items():
        W = [(k, M[c + ":" + k]["W"]) for k in L]
        mean[c] = collections.Counter()
        for _, w in W:
            for k, v in w.items():
                mean[c][k] += v / len(W)
        for i, (a, x) in enumerate(W):
            for b, y in W[i + 1:]:
                if apart(x, y) < 0.35:
                    close.append((round(apart(x, y), 2), c, a, b))
    check(not close, "no two models of a class spend their time on a hook alike %s" % sorted(close)[:4])
    cl = [(a, b, round(apart(mean[a], mean[b]), 2)) for i, a in enumerate(mean) for b in list(mean)[i + 1:] if apart(mean[a], mean[b]) < 0.5]
    check(not cl, "nor do two classes %s" % cl)
    foot = {k: q for k, q in M.items() if q["step"] is not None}
    check(len(foot) == 80 and all(q["afoot"] > 0.06 for q in foot.values()), "standing about in the world, each does what it was made for now and then (%d of them; %.0f %% of the time) %s" % (len(foot), 100 * sum(q["afoot"] for q in foot.values()) / max(1, len(foot)), sorted((round(q["afoot"], 2), k) for k, q in foot.items())[:3]))
    same = collections.Counter((k.split(":")[0], tuple(q["step"])) for k, q in foot.items())
    check(not [s for s, n in same.items() if n > 1], "and no two of a class walk quite the same way %s" % [s for s, n in same.items() if n > 1][:3])


def main():
    a = sys.argv[1:]
    if a and a[0] == "meter":
        path = os.path.join(tempfile.mkdtemp(prefix="clips"), "clips.json") if not (len(a) > 2 and os.path.exists(a[2])) else a[2]
        if not os.path.exists(path):
            record(path)
        listing(measure(path, a[1] if len(a) > 1 else None))
        return
    if a:
        {"machines": machines, "folk": folk, "grand": grand}[a[0]]()
    else:
        t = time.time()
        ps = [(q, subprocess.Popen([sys.executable, os.path.abspath(__file__), q], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)) for q in ("machines", "grand", "folk")]
        rc = 0
        for q, p in ps:
            print("== " + q + "\n" + p.communicate(timeout=600)[0].rstrip(), flush=True)
            rc |= p.returncode
        print("== %s, %.0f s" % ("ALL PASSED" if not rc else "FAILED", time.time() - t))
        sys.exit(1 if rc else 0)
    print("%d checks, %d failed%s" % (N[0], len(FAILS), "" if not FAILS else ":\n  " + "\n  ".join(FAILS)))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
