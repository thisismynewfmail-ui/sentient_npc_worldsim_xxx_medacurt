"""Repair probe (WP-V1IMG): how her section in each band's slab moves, second by second, and what in her joints tells of it.
Every tick a fresh fit (coFit, exported for the probe) gives her extents in each slab; the drift since the fit, against the drift of a
few points of her joints: steady (each mode x feeling, cold, in pain), and through a change of state.  And what a fit costs.
First, with the module's own rule alone: how many fits it makes while she stands five seconds, and in the two seconds after a change.
Usage: python3 -B follow.py <worktree> <out.json> [devices.js ...]   (each file in turn; default the worktree's)"""
import importlib.util, json, os, re, shutil, sys, tempfile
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
  const nf = () => CASES.map((c) => { const d = D.devAt(c.x, Y, c.z); return d.vis.bands.nf || 0; });
  for (let t = 1; t <= 100; t++) step1(t);
  const n0 = nf(); for (let t = 0; t < 150; t++) step1(120);
  const n1 = nf(); for (let t = 0; t < 60; t++) step1(140);
  const n2 = nf(); for (let t = 0; t < 150; t++) step1(140);
  const n3 = nf(); for (let t = 0; t < 60; t++) step1(120);
  const n4 = nf();
  CASES.forEach((c, i) => { c.fits = [n0[i], n1[i] - n0[i], n2[i] - n1[i], n3[i] - n2[i], n4[i] - n3[i]]; });
  for (let t = 0; t < 60; t++) step1(120);
  const meas = (c) => {
    const dev = D.devAt(c.x, Y, c.z), Bd = dev.vis.bands, m = c.e.model, j = m.j;
    c.e.obj.updateMatrixWorld(true);
    _coFit(D, dev, dev.vis, m, null);
    return { ext: Array.from(Bd.ext), sy: [Bd.sy0[0], Bd.sy0[1], Bd.sy0[2]], hips: L(dev, j.hips), shL: L(dev, j.shoulderL), shR: L(dev, j.shoulderR), elL: L(dev, j.elbowL), elR: L(dev, j.elbowR) };
  };
  for (const c of CASES) c.T = [meas(c)];
  for (let t = 101; t <= 190; t++) { step1(t); for (const c of CASES) c.T.push(meas(c)); }
  out.cases = CASES.map((c) => ({ what: c.what, h: c.h, look: c.look, md: c.md, T: c.T, fits: c.fits }));
  // what a fit costs
  const c0 = CASES[0], dev0 = D.devAt(c0.x, Y, c0.z), tm = [], tw = [];
  for (const c of CASES) { const dev = D.devAt(c.x, Y, c.z); for (let i = 0; i < 12; i++) { const a = performance.now(); _coFit(D, dev, dev.vis, c.e.model, null); const b = performance.now(); _coWrite(dev.vis.bands, 1); tm.push(b - a); tw.push(performance.now() - b); } }
  tm.sort((a, b) => a - b); tw.sort((a, b) => a - b);
  let nv = 0, nt = 0, nm = 0; c0.e.model.group.traverse((o) => { if (o.isMesh && o.geometry) { nm++; nv += o.geometry.attributes.position.count; nt += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3; } });
  out.cost = { fit: [tm[tm.length >> 2], tm[tm.length >> 1], tm[Math.floor(tm.length * 0.9)]], write: [tw[tw.length >> 2], tw[tw.length >> 1], tw[Math.floor(tw.length * 0.9)]], meshes: nm, verts: nv, tris: nt };
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
def run(path):
    TMP = tempfile.mkdtemp(prefix="follow_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
    try:
        tp.copy_modules(TMP)
        src = open(path, encoding="utf-8").read()
        src = re.sub(r"from '\./hollow/([a-z_]+)\.js'", r"from './hollow/\1.mjs'", src)
        src = re.sub(r"from '(\.\.?)/([a-z_]+)\.js'", r"from '\1/\2.mjs'", src).replace("from 'three'", "from 'file://%s'" % tp.THREE)
        head = re.search(r"function coFit\(D, dev, v, m, lk(, wider)?\) \{\n  const Bd = v\.bands;\n", src)
        src = src[:head.end()] + "  Bd.nf = (Bd.nf || 0) + 1;\n" + src[head.end():]
        open(os.path.join(TMP, "hollow", "devices.mjs"), "w", encoding="utf-8").write(src + "\nexport { coFit as _coFit, coWrite as _coWrite };\n")
        return tp.node_run(shutil.which("node"), TMP, "follow.mjs", (JS + BODY).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())), limit=1200)
    finally:
        shutil.rmtree(TMP, ignore_errors=True)
files = sys.argv[3:] or [os.path.join(wt, "web/js/hollow/devices.js")]
RES = []
for path in files:
    r = run(path)
    RES.append(r)
    if not r or r.get("error"): print(path, "ERROR", str(r and r.get("error"))[:1500]); continue
    print("== %s\ncost (ms, quartile / median / p90): fit %s, write %s; her model %d meshes, %d vertices, %d triangles" % (path,
        [round(v, 3) for v in r["cost"]["fit"]], [round(v, 3) for v in r["cost"]["write"]], r["cost"]["meshes"], r["cost"]["verts"], r["cost"]["tris"]))
json.dump(RES, open(outp, "w"))
if len(RES) == 2 and all(RES) and not any(q.get("error") for q in RES):
    d = max(abs(a - b) for x, y in zip(RES[0]["cases"], RES[1]["cases"]) for t, u in zip(x["T"], y["T"]) for a, b in zip(t["ext"], u["ext"]))
    print("the two files' measured extents differ by at most %.6f mm over %d fits" % (1000 * d, sum(len(x["T"]) for x in RES[0]["cases"])))
r = RES[-1]
if not r or r.get("error"): sys.exit(1)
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
    print("%-32s %.2f %-6s %-8s fits: settling %d, 5 s %d, 2 s after a change %d, 5 s %d, 2 s after the change back %d" % ((c["what"], c["h"], c["look"], c["md"]) + tuple(c["fits"])))
    print("%-32s %.2f %-6s %-8s steady 1 s: ext range mm %s | joints mm %s" % (c["what"], c["h"], c["look"], c["md"],
          " ".join("%s%s" % (k, mm(v)) for k, v in steady.items()), " ".join("%s%s" % (k, mm(v)) for k, v in jd.items())))
    if "->" in c["what"]:
        for t in (29, 31, 33, 36, 40, 50, 89):
            q = T[t]
            print("      %+5.2f s: hip z0 %s  armL x0 %s z0 %s y %s  armR x1 %s z0 %s | shL %s elL %s" % ((t - 30) / 30, mm(q["ext"][2] - st["ext"][2]), mm(q["ext"][8] - st["ext"][8]), mm(q["ext"][10] - st["ext"][10]),
                  mm(q["sy"][2] - st["sy"][2]), mm(q["ext"][13] - st["ext"][13]), mm(q["ext"][14] - st["ext"][14]), [round(1000 * (a - b)) for a, b in zip(q["shL"], st["shL"])], [round(1000 * (a - b)) for a, b in zip(q["elL"], st["elL"])]))
