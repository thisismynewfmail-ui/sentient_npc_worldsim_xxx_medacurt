"""Repair probe (WP-V1IMG): the envelope of her head, hair, arms and shoulders behind and beside her with her GAZE turned, as the
snapshot's `look` turns it (person.js: yaw to +-1.22 rad, pitch -0.5..0.6): for each cell of a 2 cm grid in the device's (x, y)
the largest z any sample of her surface reaches, and the case that reached it. One figure for each hairstyle, height and
feeling, taken through a grid of gazes (each held 1 s and sampled twice). Writes JSON; prints a map.
Usage: python3 -B envelope_look.py <worktree> <out.json> [heights, comma list]"""
import atexit, importlib.util, json, os, shutil, sys, tempfile

wt, outp = sys.argv[1], sys.argv[2]
heights = [float(v) for v in (sys.argv[3] if len(sys.argv) > 3 else "1.5,1.67,1.8,1.92").split(",")]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
node = shutil.which("node")
TMP = tempfile.mkdtemp(prefix="env_look_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
atexit.register(shutil.rmtree, TMP, True)
tp.copy_modules(TMP)
HEAD = tp.COCOON_JS.split("  // A: every height and look, four facings")[0]
assert "const place = " in HEAD
BODY = r"""
  const CASES = /*CASES*/[];
  const GZ = /*GZ*/[];
  let n = 0;
  for (const c of CASES) {
    const x = 4 + 6 * (n % 12), z = 8 + 8 * Math.floor(n / 12), f = n % 4;
    const app = Object.assign({}, woman, c.app || {});
    if (c.app && c.app.face) app.face = Object.assign({}, woman.face, c.app.face);
    c.x = x; c.z = z; c.f = f;
    c.e = place(x, z, f, app, c.md || 'endure', 0, 0, 'cv' + n);
    n++;
  }
  const D = new DeviceVisuals(game, null);
  for (const ch of chunks.values()) D.onChunk(ch);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(36, Y + 6, 46); cam.lookAt(36, Y + 1, 30); cam.updateMatrixWorld();
  for (let i = 0; i < 40; i++) {
    for (const c of CASES) c.e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: c.e.last.hold }, { worldPos: c.e.obj.position, dist: 6 });
    D.update(1 / 30, cam);
  }
  game.scene.updateMatrixWorld(true);
  const step = (k, g) => {
    for (let i = 0; i < k; i++) for (const c of CASES) {
      const o = c.e.obj, a = o.rotation.y + g[0], H = c.e.model.dims.H;
      // the eyes 0.9 H up; a target 2 m off at that turn, raised or lowered for the pitch
      const look = [o.position.x - Math.sin(a) * 2, o.position.y + H * 0.9 - Math.tan(g[1]) * 2, o.position.z - Math.cos(a) * 2];
      c.e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: c.em || undefined, yaw: o.rotation.y, look, hold: c.e.last.hold }, { worldPos: o.position, dist: 6 });
    }
    for (const c of CASES) c.e.obj.updateMatrixWorld(true);
  };
  const V = new THREE.Vector3(), W2 = new THREE.Vector3();
  const NX = 81, NY = 116, X0 = -0.8, G = 0.02;
  const CATS = ['head', 'hair', 'arms', 'torso'], EC = {}, LC = {};
  for (const k of CATS) { EC[k] = new Float32Array(NX * NY).fill(-9); LC[k] = new Array(NX * NY).fill(''); }
  const partOf = (m, o) => {
    if (m.skirts && m.skirts.some((s) => s.mesh === o)) return 'skirt';
    let p = o.parent;
    while (p && !p.name) p = p.parent;
    return p ? p.name : '?';
  };
  const catOf = (part) => part === 'skirt' || /^(hip[LR]|knee|ankle|foot|hips)/.test(part) ? null : part.startsWith('hinge_') ? 'hair' : part === 'head' || part === 'neck' ? 'head'
    : /^(shoulder|elbow|grip|wrist|hand)/.test(part) ? 'arms' : 'torso';
  for (const c of CASES) {
    c.ms = [];
    c.e.model.group.traverse((o) => { if (o.isMesh && o.geometry && o.geometry.attributes.position) { const p = partOf(c.e.model, o), k = catOf(p); if (k) c.ms.push([o, k, p]); } });
  }
  let samples = 0;
  const sample = (g) => {
    for (const c of CASES) {
      const dev = D.devAt(c.x, Y, c.z);
      for (const [o, cat, part] of c.ms) {
        let vis = true; for (let q = o; q; q = q.parent) if (q.visible === false) { vis = false; break; }
        if (!vis) continue;
        const pa = o.geometry.attributes.position, ix = o.geometry.index, nt = ix ? ix.count / 3 : pa.count / 3, L = new Float32Array(pa.count * 3);
        const E = EC[cat], LB = LC[cat], label = c.label + '|' + g[0] + ',' + g[1] + '|' + part;
        for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, V, W2); L[i * 3] = W2.x; L[i * 3 + 1] = W2.y; L[i * 3 + 2] = W2.z; }
        for (let t = 0; t < nt; t++) {
          const a = 3 * (ix ? ix.getX(t * 3) : t * 3), b = 3 * (ix ? ix.getX(t * 3 + 1) : t * 3 + 1), d = 3 * (ix ? ix.getX(t * 3 + 2) : t * 3 + 2);
          const e1 = Math.hypot(L[b] - L[a], L[b + 1] - L[a + 1], L[b + 2] - L[a + 2]), e2 = Math.hypot(L[d] - L[a], L[d + 1] - L[a + 1], L[d + 2] - L[a + 2]), e3 = Math.hypot(L[d] - L[b], L[d + 1] - L[b + 1], L[d + 2] - L[b + 2]);
          const N = Math.max(1, Math.min(60, Math.ceil(Math.max(e1, e2, e3) / 0.014)));
          for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) {
            const u = i / N, w = j / N, px = L[a] + (L[b] - L[a]) * u + (L[d] - L[a]) * w, py = L[a + 1] + (L[b + 1] - L[a + 1]) * u + (L[d + 1] - L[a + 1]) * w, pz = L[a + 2] + (L[b + 2] - L[a + 2]) * u + (L[d + 2] - L[a + 2]) * w;
            samples++;
            const gx = Math.round((px - X0) / G), gy = Math.round(py / G);
            if (gx < 0 || gx >= NX || gy < 0 || gy >= NY) continue;
            const k = gy * NX + gx;
            if (pz > E[k]) { E[k] = pz; LB[k] = label; }
          }
        }
      }
    }
  };
  for (const g of GZ) { step(14, g); sample(g); step(26, g); sample(g); }
  out.EC = {}; out.LC = LC;
  for (const k of CATS) out.EC[k] = Array.from(EC[k], (v) => +v.toFixed(3));
  out.grid = { NX, NY, X0, G }; out.samples = samples; out.errors = [...D._errs.keys()];
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
HAIRS = ["long_straight", "long_waves", "hime", "shoulder", "layered", "ponytail", "high_ponytail", "side_ponytail", "braid",
         "twin_braids", "twin_tails", "bun_sticks", "long_loose", "long_tied", "warrior_braid"]
LOOKS = {"slim": {}, "broad": {"fat": 0.6, "form": "classic", "face": {"hips": 1.8, "bust": 1.5, "waist": 0}}}
GZ = [[y, p] for p in (0.6, 0.2, -0.2, -0.5) for y in (-1.22, -1.0, -0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8, 1.0, 1.22)]
res = {"EC": {}, "LC": {}, "grid": None, "samples": 0, "errors": []}
for h in heights:
    for em in (None, ["pride", 1.0], ["sadness", 1.0]):
        cases = [{"label": "%s %s %.2f %s" % (hs, "broad" if i % 3 == 2 else "slim", h, em and em[0]), "em": em,
                  "app": dict(LOOKS["broad" if i % 3 == 2 else "slim"], h=h, hairstyle={"style": hs})} for i, hs in enumerate(HAIRS)]
        js = HEAD.replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())) + BODY.replace("/*CASES*/[]", json.dumps(cases)).replace("/*GZ*/[]", json.dumps(GZ))
        r = tp.node_run(node, TMP, "env_look.mjs", js)
        if not r or r.get("error"):
            print(h, em, "error", r and r.get("error", "")[:1500], flush=True)
            continue
        res["grid"] = r["grid"]; res["samples"] += r["samples"]; res["errors"] += r["errors"]
        for cat, arr in r["EC"].items():
            if cat not in res["EC"]:
                res["EC"][cat], res["LC"][cat] = arr, r["LC"][cat]
            else:
                E, L = res["EC"][cat], res["LC"][cat]
                for i, v in enumerate(arr):
                    if v > E[i]:
                        E[i] = v; L[i] = r["LC"][cat][i]
        print("height %.2f, %s: %d figures, %d gazes, %d samples" % (h, em and em[0], len(cases), len(GZ), r["samples"]), flush=True)
        json.dump(res, open(outp, "w"))
print("done; errors", res["errors"][:3])
