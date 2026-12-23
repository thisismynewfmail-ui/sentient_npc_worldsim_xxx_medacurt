"""Repair probe (WP-V1IMG): how her section in each band's slab moves, second by second, and what in her joints tells of it.
Every tick a fresh fit (coFit, exported for the probe) gives her extents in each slab; the drift since the fit, against the drift of a
few points of her joints: steady (each mode x feeling, cold, in pain), and through a change of state.  And what a fit costs.
Usage: python3 -B follow.py <worktree> <out.json>"""
import importlib.util, json, os, shutil, sys, tempfile
wt, outp = sys.argv[1], sys.argv[2]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
JS = tp.COCOON_JS.split("  // A: every height and look, four facings")[0]
JS = JS.replace("const { DeviceVisuals, cocoonBands, kindDef }", "const { DeviceVisuals, cocoonBands, kindDef, _coFit, _coWrite }")
BODY = r"""
  const CASES = [], MD = [['endure', 0.08, 0.2], ['claustro', 0.9, 0], ['despair', 0.1, 0.6], ['call', 0.6, 0]];
  const CALM = {}, GR = { em: ['grief', 1], cold: 1, pain: 1 }, FEAR = { em: ['fear', 1] }, COLD = { cold: 1 }, PR = { em: ['pride', 1] }, JOY = { em: ['hope', 1] }, BORED = { em: ['boredom', 1] };
  let n = 0;
  const add = (what, h, look, md, a, b) => {
    const [m, sg, sa] = MD.find((q) => q[0] === md), x = 4 + 4 * (n % 10), z = 8 + 5 * Math.floor(n / 10);
    const e = place(x, z, n % 4, Object.assign({}, woman, { h }, LOOKS[look]), m, sg, sa, 'f' + n);
    CASES.push({ what, h, look, md, a, b, e, x, z }); n++;
  };
  for (const h of [1.5, 1.92]) {
    for (const md of ['endure', 'claustro', 'despair', 'call']) add('steady calm', h, 'slim', md, CALM, CALM);
    for (const [k, q] of [['grief+cold+pain', GR], ['fear', FEAR], ['cold', COLD], ['pride', PR], ['hope', JOY], ['boredom', BORED]]) add('steady ' + k, h, 'slim', 'endure', q, q);
    add('steady cold broad', h, 'broad', 'claustro', COLD, COLD);
    add('calm -> grief+cold+pain', h, 'slim', 'endure', CALM, GR);
    add('grief+cold+pain -> pride', h, 'slim', 'endure', GR, PR);
    add('grief+cold+pain -> pride broad', h, 'broad', 'endure', GR, PR);
  }
  const D = new DeviceVisuals(game, null);
  for (const c of chunks.values()) D.onChunk(c);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(22, Y + 6, 20); cam.lookAt(22, Y + 1, 12); cam.updateMatrixWorld();
  const V = new THREE.Vector3(), L = (dev, o) => { o.getWorldPosition(V); D._toLocal(dev, V, V); return [V.x, V.y, V.z]; };
  const step1 = (tk) => {
    for (const c of CASES) { const q = tk <= 130 ? c.a : c.b;
      c.e.model.update(1 / 30, Object.assign({ anim: 'idle', pose: 'hold', expr: ['scared', 0.5], yaw: c.e.obj.rotation.y, hold: c.e.last.hold }, q), { worldPos: c.e.obj.position, dist: 6 }); }
    D.update(1 / 30, cam);
  };
  for (let t = 1; t <= 100; t++) step1(t);
  const meas = (c) => {
    const dev = D.devAt(c.x, Y, c.z), Bd = dev.vis.bands, m = c.e.model, j = m.j;
    c.e.obj.updateMatrixWorld(true);
    _coFit(D, dev, dev.vis, m, null);
    return { ext: Array.from(Bd.ext), sy: [Bd.sy0[0], Bd.sy0[1], Bd.sy0[2]], hips: L(dev, j.hips), shL: L(dev, j.shoulderL), shR: L(dev, j.shoulderR), elL: L(dev, j.elbowL), elR: L(dev, j.elbowR) };
  };
  for (const c of CASES) c.T = [meas(c)];
  for (let t = 101; t <= 190; t++) { step1(t); for (const c of CASES) c.T.push(meas(c)); }
  out.cases = CASES.map((c) => ({ what: c.what, h: c.h, look: c.look, md: c.md, T: c.T }));
  // what a fit costs
  const c0 = CASES[0], dev0 = D.devAt(c0.x, Y, c0.z), tm = [], tw = [];
  for (const c of CASES) { const dev = D.devAt(c.x, Y, c.z); for (let i = 0; i < 12; i++) { const a = performance.now(); _coFit(D, dev, dev.vis, c.e.model, null); const b = performance.now(); _coWrite(dev.vis.bands, 1); tm.push(b - a); tw.push(performance.now() - b); } }
  tm.sort((a, b) => a - b); tw.sort((a, b) => a - b);
  let nv = 0, nt = 0, nm = 0; c0.e.model.group.traverse((o) => { if (o.isMesh && o.geometry) { nm++; nv += o.geometry.attributes.position.count; nt += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; } });
  out.cost = { fit: [tm[tm.length >> 2], tm[tm.length >> 1], tm[Math.floor(tm.length * 0.9)]], write: [tw[tw.length >> 2], tw[tw.length >> 1], tw[Math.floor(tw.length * 0.9)]], meshes: nm, verts: nv, tris: nt };
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
import re
TMP = tempfile.mkdtemp(prefix="follow_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
try:
    tp.copy_modules(TMP)
    p = os.path.join(TMP, "hollow", "devices.mjs"); s = open(p, encoding="utf-8").read()
    open(p, "w", encoding="utf-8").write(s + "\nexport { coFit as _coFit, coWrite as _coWrite };\n")
    r = tp.node_run(shutil.which("node"), TMP, "follow.mjs", (JS + BODY).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())), limit=1200)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
json.dump(r, open(outp, "w"))
if not r or r.get("error"): print("ERROR", str(r and r.get("error"))[:1500]); sys.exit(1)
print("cost (ms, quartile / median / p90): fit %s, write %s; her model %d meshes, %d vertices, %d triangles" % (
    [round(v, 3) for v in r["cost"]["fit"]], [round(v, 3) for v in r["cost"]["write"]], r["cost"]["meshes"], r["cost"]["verts"], r["cost"]["tris"]))
mm = lambda v: "%6.1f" % (1000 * v)
for c in r["cases"]:
    T = c["T"]; st = T[0]
    # the extents that matter: the hip and shin bands' x0, x1, z0; the clamps' outside x and front z0 (bands 2 and 3)
    use = {"hip": (0, 1, 2), "shin": (4, 5, 6), "armL": (8, 10), "armR": (13, 14)}
    seg = T[:30] if "->" not in c["what"] else T[:30]
    def rng(TT, i): return max(t["ext"][i] for t in TT) - min(t["ext"][i] for t in TT)
    steady = {k: max(rng(seg, i) for i in v) for k, v in use.items()}
    dj = lambda a, b, k: sum((x - y) ** 2 for x, y in zip(a[k], b[k])) ** 0.5
    jd = {k: max(dj(t, st, k) for t in seg) for k in ("hips", "shL", "shR", "elL", "elR")}
    print("%-32s %.2f %-6s %-8s steady 1 s: ext range mm %s | joints mm %s" % (c["what"], c["h"], c["look"], c["md"],
          " ".join("%s%s" % (k, mm(v)) for k, v in steady.items()), " ".join("%s%s" % (k, mm(v)) for k, v in jd.items())))
    if "->" in c["what"]:
        for t in (29, 31, 33, 36, 40, 50, 89):
            q = T[t]
            print("      %+5.2f s: hip z0 %s  armL x0 %s z0 %s y %s  armR x1 %s z0 %s | shL %s elL %s" % ((t - 30) / 30, mm(q["ext"][2] - st["ext"][2]), mm(q["ext"][8] - st["ext"][8]), mm(q["ext"][10] - st["ext"][10]),
                  mm(q["sy"][2] - st["sy"][2]), mm(q["ext"][13] - st["ext"][13]), mm(q["ext"][14] - st["ext"][14]), [round(1000 * (a - b)) for a, b in zip(q["shL"], st["shL"])], [round(1000 * (a - b)) for a, b in zip(q["elL"], st["elL"])]))
