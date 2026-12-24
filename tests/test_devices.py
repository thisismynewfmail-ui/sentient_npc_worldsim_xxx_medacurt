"""The machines that are somebody, in the browser's own code (web/js/android/dev/), run in Node.js with a stand-in for the page:

  * there is a machine for every kind the server has, and it does something of its own for every button of it;
  * every button, in every way it has of doing it, from beginning to end: every joint, every light and the head itself stay somewhere, it ends, and nothing
    is left lying about;
  * while it does it something is to be seen: joints move, there is a noise, the face of whoever is in it changes, and no two ways of it are the same;
  * it stands in its own block - it may be taller, and reach out in front, but not through the wall behind it or far into its neighbours;
  * one more of a kind makes no shape anew; from far off it is drawn with fewer faces.

    python3 tests/test_devices.py            (Node.js 20 or later; about 30 s)

What it looks like: tools/device_gallery.mjs.  When what comes of a button comes: tests/test_android_ops.py.
"""
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_androids_client as C                                           # noqa: E402

JS = C.HEAD_JS + r"""
const { Device, DEV, FX, HEAT } = await import(R + 'js/android/dev/index.js'), { NAMES } = await import(R + 'js/android/plant/sound.js'), TAB = JSON.parse(process.argv[3]), share = +process.argv[4], of = +process.argv[5], known = new Set(NAMES);
out.k = {}; const LOOK = ['n.3.h.5.777777700000', 'f.1.h.4.777777700000', 'b.6.h.5.777777700000', 'l.2.h.5.777777700000'], say = (s) => { if (bad.length < 40) bad.push(s); }; let last = ''; console.error = (...a) => { last = a.map((x) => (x && x.stack) || String(x)).join(' ').split('\n').slice(0, 3).join(' ').slice(0, 300); }; console.warn = () => {};
const env = (o) => ({ light: 0.8, torch: 0.2, on: 1, level: 0.5, wind: 0.3, d: 3, ...o });
for (const [i, k] of Object.keys(TAB).entries()) {
  if (i % of !== share) continue; if (!DEV[k]) { say(`${k}: there is no such machine`); continue; } const scene = new THREE.Scene(), S = { ops: 0, still: [], quiet: [], blank: [], same: [], none: [], box: null, tris: 0, far: 0, again: 0 }; out.k[k] = S;
  const make = (o = {}) => new Device(k, { game: { scene, audio: null, arsenal: { sparks(p, d) { if (![...p, ...d].every(fin)) say(`${k}: sparks nowhere`); }, smoke() {} } }, seed: 4, neck: TAB[k].at, occ: true, cls: 'n', pos: [4, 70, -9], yaw: 0.7, ...o });
  // how it stands
  { const D = make({ pos: [0, 0, 0], yaw: 0, raw: true }); for (let q = 0; q < 8; q++) D.step(0.1, env()); D.group.updateMatrixWorld(true); const b = new THREE.Box3(), c = new THREE.Box3(); D.R.root.traverse((m) => { if (!m.isMesh || !m.geometry.attributes.position || m.matrixWorld.elements[13] < -0.3) return; if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); c.copy(m.geometry.boundingBox).applyMatrix4(m.matrixWorld); b.union(c); }); S.box = [...b.min.toArray(), ...b.max.toArray()].map((v) => +v.toFixed(2)); D.dispose(); }
  { const A = make(), t0 = performance.now(), B = make({ seed: 7 }); S.again = B.R.like ? 1 : 0; S.tris = A.R.baked.meshes.reduce((n, m) => n + m.geometry.index.count / 3, 0); const L = A.R.baked.meshes.map((m) => m.geometry.userData.lod); S.far = L.every((q) => !q || q[0] <= q[1] && q[1] <= q[2] && q[2] <= q[3]) ? L.reduce((n, q, j) => n + (q ? q[1] : A.R.baked.meshes[j].geometry.index.count) / 3, 0) : -1; A.dispose(); B.dispose(); void t0; }
  for (const [fn, dur, at, ways] of [['mount', 4.6, 3.4, 3], ...TAB[k].fn]) {
    if (fn !== 'mount' && !DEV[k].ops[fn]) S.none.push(fn); const sig = [];
    for (let v = 0; v < ways; v++) {
      const who = `${k}/${fn}/${v}`; last = ''; S.ops++; let D = null, noises = 0; const faces = new Set(), moved = new Set(), track = [];
      try {
        D = make({ cls: LOOK[v % 4][0] }); D.sound = (n) => { noises++; if (!known.has(n)) say(`${who}: no such sound: ${n}`); }; for (let q = 0; q < 8; q++) D.step(0.06, env()); let was = D.R.baked.meshes.map((m) => Float32Array.from(m.material.userData.uN.value));
        D.run({ t: 'andop', k, p: [4, 70, -9], fn, v, dur, at, seed: 11 + v * 97 + S.ops * 13, arg: fn === 'rinse' ? ['day', 'owner', 'all'][v] : fn === 'dial' ? String(v) : null, by: 'player', bp: [4.4, 71.5, -11], id: 'x', x: { look: LOOK[(v + 1) % 4], of: LOOK[0], made: 'n', over: v === 1, alive: v !== 1, body: v === 2 ? 'n.3.t.5.777777700000+n.3.la.4.777777700000' : null, to: 5, fx: { win: v % 2, h: 0.7, bell: v % 2 } } });
        for (let t = 0, n = 0; t < dur + 0.6; t += 0.08, n++) {
          FX.TIME.value += 0.08; HEAT.length = 0; D.step(0.08, env()); if (last) throw new Error(last); const h = D.headAt(); if (![...h.p, ...h.r].every(fin)) throw new Error('its head is nowhere, at ' + t.toFixed(1)); if (Math.hypot(D.hd.x, D.hd.y, D.hd.z) > 24) throw new Error('its head has gone too far, at ' + t.toFixed(1)); if (D.op && D.hx) faces.add(D.hx.expr[0]); if (HEAT.some((e) => !e.every(fin))) throw new Error('a fire is nowhere, at ' + t.toFixed(1));
          D.R.baked.meshes.forEach((m, j) => { const U = m.material.userData.uN.value, w = was[j], N = Math.min(120, D.R.parts.length - j * 120); for (let q = 0; q < N * 16; q++) if (!fin(U[q])) throw new Error(`a joint is nowhere (${(D.R.parts[j * 120 + Math.floor(q / 16)].o.parent || {}).name || '?'}), at ${t.toFixed(1)}`); for (let q = 0; q < N; q++) { let d = 0; for (let z = 0; z < 13; z++) d += Math.abs(U[q * 16 + z] - w[q * 16 + z]); if (d > 0.02) moved.add(j * 120 + q); } });
          if (n % 6 === 0) { let s = D.hr[0] * 3 + D.hr[1] * 5 + D.hr[2] * 7 + D.hd.y; for (const m of D.R.baked.meshes) { const U = m.material.userData.uN.value; for (let q = 3; q < 120 * 16; q += 16) s += U[q] * (1 + (q % 7)) + U[q + 4] * (2 + (q % 5)) + U[q - 3] * 0.3; } track.push(s); }
        }
        if (D.op) say(`${who}: it does not end`); if ([...D.things].some((T) => !T.stay)) say(`${who}: something is left lying about`); if (moved.size < 3) S.still.push(`${fn}/${v} (${moved.size})`); if (!noises) S.quiet.push(`${fn}/${v}`); if (faces.size < 2) S.blank.push(`${fn}/${v}`);
        for (const o of sig) { let d = 0; for (let q = 0; q < Math.min(o.length, track.length); q++) d += Math.abs(o[q] - track[q]); if (d < 0.5) S.same.push(`${fn}/${v}`); } sig.push(track);
      } catch (e) { say(`${who}: ${e.message || e}`); } if (D) D.dispose();
    }
  }
}
done();
"""


def main():
    t0 = time.time()
    if not shutil.which("node"):
        print("Node.js is not here: skipped")
        return
    check = C.check
    from sentient.androids import machines as M
    from sentient.androids import ops as O
    tab = {}
    for k, d in M.KINDS.items():
        fn = {}
        for a, _ in M.FUNCTIONS.get(k, ()):
            b = a.partition(":")[0]
            if b not in O.AT_ONCE:
                fn[b] = O.times(k, b)
        tab[k] = {"at": d["at"], "fn": [[b, *v] for b, v in fn.items()]}
    for k, f in (("recycler_press", "crush"), ("assembly_cradle", "repair")):
        tab[k] = {"at": [0, 0.6, 0], "fn": [[f, *O.times(k, f)]]}
    for k in ("android_desk", "charge_dock", "android_pod"):
        tab[k] = {"at": [0, 0.6, 0], "fn": []}
    n = 3
    ps = [C.node(JS, json.dumps(tab), i, n) for i in range(n)]
    K = {}
    for i, p in enumerate(ps):
        r = C.result(p, "machines, share %d" % (i + 1))
        K.update((r or {}).get("k") or {})
    nobody = {"recycler_press", "assembly_cradle", "android_desk", "charge_dock", "android_pod"}
    ops = sum(v["ops"] for v in K.values())
    check(len(K) == len(tab) and ops > 520, "%d kinds, %d operations from beginning to end" % (len(K), ops))
    miss = {k: v["none"] for k, v in K.items() if v["none"]}
    check(not miss, "each does something of its own for every button%s" % (": not %s" % miss if miss else ""))
    pick = lambda q: ["%s/%s" % (k, x) for k, v in K.items() if k not in nobody for x in v[q]]      # noqa: E731
    still, quiet, blank, same = pick("still"), pick("quiet"), pick("blank"), pick("same")
    check(not still, "something moves whenever one of them is told to do something %s" % still[:9])
    check(not quiet, "and it is to be heard %s" % quiet[:9])
    check(len(blank) <= ops * 0.02, "and is seen in the face of whoever is in it (%d of %d the same throughout) %s" % (len(blank), ops, blank[:9]))
    check(len(same) <= ops * 0.02, "no two ways of doing it are the same (%d are) %s" % (len(same), same[:9]))
    # (in metres from the middle of its block: right and left, down and up, front and back)
    out = {k: v["box"] for k, v in K.items() if v["box"][0] < -1.04 or v["box"][3] > 1.04 or v["box"][1] < -0.35 or v["box"][4] > 2.98 or v["box"][2] < -1.05 or v["box"][5] > (0.9 if k == "head_vane" else 0.72)}
    check(not out, "they stand in their own block, no higher than a room%s" % (": %s" % out if out else ""))
    check(all(v["again"] for v in K.values()), "another of the same kind makes none of its shapes anew")
    top = max(K.items(), key=lambda q: q[1]["tris"])
    check(top[1]["tris"] < 40000, "the heaviest (%s) is %d triangles, the average %d" % (top[0], top[1]["tris"], sum(v["tris"] for v in K.values()) / max(1, len(K))))
    near, far = sum(v["tris"] for v in K.values()), sum(v["far"] for v in K.values())
    check(all(v["far"] >= 0 for v in K.values()) and far < near * 0.75, "from across the street %d%% of them are drawn" % (100 * far / max(1, near)))
    F = C.FAILS
    if "-v" in sys.argv:
        print("still", still, "\nquiet", quiet, "\nblank", blank, "\nsame", same)
    print("%s (%.0f s)" % ("ALL PASSED" if not F else "%d FAILED: %s" % (len(F), "; ".join(x[:160] for x in F)), time.time() - t0))
    sys.exit(1 if F else 0)


if __name__ == "__main__":
    main()
