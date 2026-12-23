"""Repair probe (WP-V1IMG): WHERE her hair hangs at the bands' heights over her whole gaze (hair_where): for each figure, in the arm
clamps' slab the farthest out (|x|) any hair reaches in front of her arm, beside it and behind it, against the arm's fitted extents;
round the hip band the lowest any hair reaches in front of her. Derived from bands_look: her hair (and everything else of hers) against the four bands with her gaze turned as far as a head
turns, the bands fitted as the game fits them (looking ahead, or already turned): how near each band anything of hers comes, over
hairstyles x heights x builds x feelings x a grid of gazes. Usage: python3 -B bands_look.py <worktree> <out.json> [heights]"""
import atexit, importlib.util, json, os, shutil, sys, tempfile
wt, outp = sys.argv[1], sys.argv[2]
heights = [float(v) for v in (sys.argv[3] if len(sys.argv) > 3 else "1.5,1.67,1.8,1.92").split(",")]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
node = shutil.which("node")
TMP = tempfile.mkdtemp(prefix="bands_look_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
atexit.register(shutil.rmtree, TMP, True)
tp.copy_modules(TMP)
SRC = tp.COCOON_JS
HEAD = SRC.split("  // A: every height and look, four facings")[0]
MIDDLE = "  const V = new THREE.Vector3(), W2 = new THREE.Vector3();\n" + SRC.split("  // a band's solid: the convex prism")[1].split("  // ---- the bands against her (G9)")[0].replace(" between each two of its rings", "", 1)
MIDDLE = MIDDLE.split("\n", 1)[0] + "\n  // a band's solid" + MIDDLE.split("\n", 1)[1]
BODY = r"""
  const CASES = /*CASES*/[], GZ = /*GZ*/[];
  let n = 0;
  for (const c of CASES) {
    const x = 4 + 6 * (n % 12), z = 8 + 8 * Math.floor(n / 12), f = n % 4, app = Object.assign({}, woman, c.app || {});
    if (c.app && c.app.face) app.face = Object.assign({}, woman.face, c.app.face);
    c.x = x; c.z = z; c.f = f; c.e = place(x, z, f, app, c.md || 'endure', 0, 0, 'cb' + n); n++;
  }
  const D = new DeviceVisuals(game, null);
  for (const ch of chunks.values()) D.onChunk(ch);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(36, Y + 6, 40); cam.lookAt(36, Y + 1, 26); cam.updateMatrixWorld();
  const step = (k, g, dev) => {
    for (let i = 0; i < k; i++) {
      for (const c of CASES) {
        const o = c.e.obj, H = c.e.model.dims.H, g2 = g || c.g0 || null, a = o.rotation.y + (g2 ? g2[0] : 0);
        const look = g2 ? [o.position.x - Math.sin(a) * 2, o.position.y + H * 0.9 - Math.tan(g2[1]) * 2, o.position.z - Math.cos(a) * 2] : undefined;
        c.e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: c.em || undefined, yaw: o.rotation.y, look, hold: c.e.last.hold }, { worldPos: o.position, dist: 6 });
      }
      if (dev) D.update(1 / 30, cam);
    }
    for (const c of CASES) c.e.obj.updateMatrixWorld(true);
  };
  step(100, null, true);
  game.scene.updateMatrixWorld(true);
""" + MIDDLE + r"""
  const res = [];
  for (const c of CASES) {
    const dev = D.devAt(c.x, Y, c.z), cb = cocoonBands(dev);
    let start = 0;
    c.dev = dev; c.cb = cb;
    c.solids = cb.rings.map((R) => { const sg = bandSolid(cb.pos, start, R, cb.np); start += R * (cb.np + 1) * 3; return sg; });
    c.best = [0, 1, 2, 3].map(() => ({ d: -9 })); c.hair = [0, 1, 2, 3].map(() => ({ d: -9 }));
    // (only her head and her hair move with her gaze: their meshes)
    c.ms = [];
    c.e.model.group.traverse((o) => { if (!o.isMesh || !o.geometry) return; for (let q = o; q; q = q.parent) if (q.visible === false) return;
      let q = o.parent; while (q && !q.name) q = q.parent; const part = q ? q.name : '?'; if (part === 'head' || part.startsWith('hinge_')) c.ms.push([o, part]); });
    c.ylo = Math.min(...cb.bands.map((q) => q.slab[0])) - 0.012; c.yhi = Math.max(...cb.bands.map((q) => q.slab[1])) + 0.012;
  }
  const hairSamples = (c, fn) => {
    for (const [o, part] of c.ms) {
      const pa = o.geometry.attributes.position, ix = o.geometry.index, nt = ix ? ix.count / 3 : pa.count / 3, L = [];
      let lo = 1e9;
      for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); D._toLocal(c.dev, V, W2); L.push([W2.x, W2.y, W2.z]); lo = Math.min(lo, W2.y); }
      if (lo > c.yhi) continue;
      for (let t = 0; t < nt; t++) {
        const T = [L[ix ? ix.getX(t * 3) : t * 3], L[ix ? ix.getX(t * 3 + 1) : t * 3 + 1], L[ix ? ix.getX(t * 3 + 2) : t * 3 + 2]];
        const a = Math.min(T[0][1], T[1][1], T[2][1]), b2 = Math.max(T[0][1], T[1][1], T[2][1]);
        for (let b = 0; b < 4; b++) {
          const [y0, y1] = c.cb.bands[b].slab;
          if (b2 < y0 - 0.012 || a > y1 + 0.012) continue;
          const poly = clipY(T, y0 - 0.012, y1 + 0.012);
          for (let k = 1; k + 1 < poly.length; k++) triSamples(poly[0], poly[k], poly[k + 1], 0.007, (x, y, z) => fn(b, [x, y, z], part));
        }
      }
    }
  };
  for (const g of GZ) {
    step(16, g, false);
    for (const c of CASES) {
      const w = c.w || (c.w = { front: [0, 0], side: [9, -9, 0], low: [9, 0, 0, 0] });
      hairSamples(c, (b, p, part) => {
        if (b < 2) return;
        const E = c.cb.bands[b].ext, ax = Math.abs(p[0]), sg = b === 2 ? -1 : 1;
        if (p[0] * sg <= 0) return;
        const x0 = Math.min(Math.abs(E[0]), Math.abs(E[1])), x1 = Math.max(Math.abs(E[0]), Math.abs(E[1]));
        const u = (ax - x0) / (x1 - x0);
        if (p[2] < (E[2] + E[3]) / 2) { if (!w.fr || u > w.fr[0]) w.fr = [+u.toFixed(3), +ax.toFixed(3), +p[1].toFixed(3), +p[2].toFixed(3), g, part, x0, x1, E[2]]; }
        if (ax > x1 && (!w.out || ax > w.out[0])) w.out = [+ax.toFixed(3), +p[1].toFixed(3), +p[2].toFixed(3), g, part, x1];
      });
      // the lowest any hair reaches in front of her middle depth, and beside her hips (all its vertices)
      for (const [o, part] of c.ms) { const pa = o.geometry.attributes.position; for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); D._toLocal(c.dev, V, W2);
        if (W2.z < 0 && W2.y < (c.low || [9])[0]) c.low = [+W2.y.toFixed(3), +W2.x.toFixed(3), +W2.z.toFixed(3), g, part]; } }
    }
  }
  out.rows = CASES.map((c) => ({ label: c.label, w: c.w, low: c.low, s: c.e.model.s, hips: c.cb.bands[0].y, ext: c.cb.bands.map((q) => q.ext.map((v) => +v.toFixed(3))), slab: c.cb.bands.map((q) => q.slab.map((v) => +v.toFixed(3))) }));
  out.errors = [...D._errs.keys()];
} catch (e) { out.error = String(e && e.stack || e); }
console.log(JSON.stringify(out));
"""
HAIR = ["braid", "twin_braids", "twin_tails", "long_straight", "side_ponytail", "warrior_braid", "ponytail", "high_ponytail", "long_loose", "hime", "long_waves", "low_ponytail", "bob"]
known = open(os.path.join(wt, "web", "js", "person.js"), encoding="utf-8").read() + open(os.path.join(wt, "web", "js", "skin.js"), encoding="utf-8").read()
HAIR = [h for h in HAIR if h in known]
import subprocess
def node_run(js):
    f = os.path.join(TMP, "bands_look.mjs")
    open(f, "w", encoding="utf-8").write(js.replace("import('three')", "import('file://%s')" % tp.THREE))
    r = subprocess.run([node, f], capture_output=True, text=True, timeout=1500, cwd=TMP)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError): return {"error": r.stderr[-1500:] or r.stdout[-1500:]}
BROAD = {"fat": 0.6, "form": "classic", "face": {"hips": 1.8, "bust": 1.5, "waist": 0}}
GZ = [[round(-1.22 + 2.44 * i / 8, 3), p] for i in range(9) for p in (0.6, 0.2, -0.2, -0.5)]
rows = []
for h in heights:
    cases = []
    for hair in HAIR:
        for bn, b in (("slim", {}), ("broad", BROAD)):
            for em, g0 in ((None, None), (["sadness", 1.0], [1.22, 0.6]), (["pride", 1.0], [-1.22, 0.6])):
                cases.append({"label": "%.2f %s %s %s%s" % (h, hair, bn, em and em[0], " turned when fitted" if g0 else ""), "em": em, "g0": g0, "app": dict(b, h=h, hairstyle={"style": hair})})
    for i in range(0, len(cases), 40):
        js = HEAD.replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())) + BODY.replace("/*CASES*/[]", json.dumps(cases[i:i + 40])).replace("/*GZ*/[]", json.dumps(GZ))
        r = node_run(js)
        if not r or r.get("error"):
            print("error", (r or {}).get("error", "")[:1500], flush=True); continue
        rows += r["rows"]
        if r["errors"]: print("errors", r["errors"][:3])
    json.dump(rows, open(outp, "w"))
    print("%.2f m done, %d rows" % (h, len(rows)), flush=True)
L = sorted((q for q in rows if q["w"].get("fr")), key=lambda q: -q["w"]["fr"][0])
print("hair in FRONT of the arm in the clamps' height, farthest out first (u: 0 the arm's inner side .. 1 its outer):", len(L))
for q in L[:24]: print("  ", q["label"], q["w"]["fr"])
L = sorted((q for q in rows if q["w"].get("out")), key=lambda q: -(q["w"]["out"][0] - q["w"]["out"][5]))
print("hair OUTSIDE the arm:", len(L))
for q in L[:12]: print("  ", q["label"], q["w"]["out"])
L = sorted(rows, key=lambda q: (q["low"] or [9])[0] - q["slab"][0][1])
print("lowest hair in front against the hip band's top edge:")
for q in L[:16]: print("  ", q["label"], "over the band's top by %.3f m" % ((q["low"] or [9])[0] - q["slab"][0][1]), "%.2f px" % (((q["low"] or [9])[0] - q["slab"][0][1]) / q["s"]), q["low"], q["slab"][0])
