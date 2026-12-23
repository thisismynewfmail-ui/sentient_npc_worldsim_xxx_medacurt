"""Repair tool (WP-V1IMG): the shell's own front, from devices.js as it is. For each cell of the probes' 2 cm grid (x, y) of the
device's frame, the smallest z (the nearest to her) any sample of the cocoon's static body reaches - every part of the near model,
the veins, and the crystals at FULL growth (grow 1, nine clusters) over 48 seeds - with the part's material.
Usage: python3 -B static_front.py <worktree> <out.json>"""
import atexit, importlib.util, json, os, shutil, sys, tempfile
wt, outp = sys.argv[1], sys.argv[2]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
TMP = tempfile.mkdtemp(prefix="static_front_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
atexit.register(shutil.rmtree, TMP, True)
tp.copy_modules(TMP)
HEAD = tp.COCOON_JS.split("  // A: every height and look, four facings")[0]
HEAD = HEAD.replace("st: { grow: 0.7, cr: 7 }", "st: { grow: 1, cr: 9 }")
BODY = r"""
  const N0 = 48;
  for (let n = 0; n < N0; n++) place(4 + 4 * (n % 12), 8 + 6 * Math.floor(n / 12), 0, null, '', 0, 0, 'seed' + n, null, null, { grow: 1, cr: 9 });
  // (the device's seed is its key's: each place its own)
  const D = new DeviceVisuals(game, null);
  for (const ch of chunks.values()) D.onChunk(ch);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(26, Y + 6, 40); cam.lookAt(26, Y + 1, 18); cam.updateMatrixWorld();
  for (let i = 0; i < 260; i++) D.update(1 / 30, cam);
  game.scene.updateMatrixWorld(true);
  const NX = 81, NY = 130, X0 = -0.8, G = 0.02;
  const F = new Float32Array(NX * NY).fill(9), W = new Array(NX * NY).fill(''), tris = {};
  const put = (x, y, z, w) => { const gx = Math.round((x - X0) / G), gy = Math.round(y / G); if (gx < 0 || gx >= NX || gy < 0 || gy >= NY) return; const k = gy * NX + gx; if (z < F[k]) { F[k] = z; W[k] = w; } };
  const tri = (a, b, c, w) => {
    const n = Math.max(1, Math.min(200, Math.ceil(Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2]), Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2])) / 0.007)));
    for (let i = 0; i <= n; i++) for (let j = 0; i + j <= n; j++) put(a[0] + (b[0] - a[0]) * i / n + (c[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * i / n + (c[1] - a[1]) * j / n, a[2] + (b[2] - a[2]) * i / n + (c[2] - a[2]) * j / n, w);
  };
  const V = new THREE.Vector3();
  const mesh = (g, w, M) => {
    const pa = g.attributes.position, ix = g.index, nt = ix ? ix.count / 3 : pa.count / 3, L = [];
    for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i); if (M) V.applyMatrix4(M); L.push([V.x, V.y, V.z]); }
    for (let t = 0; t < nt; t++) tri(L[ix ? ix.getX(t * 3) : t * 3], L[ix ? ix.getX(t * 3 + 1) : t * 3 + 1], L[ix ? ix.getX(t * 3 + 2) : t * 3 + 2], w);
    tris[w] = (tris[w] || 0) + nt * (M ? 1 : 1);
  };
  const kg = D._kg('cocoon').base;
  for (const m in kg) mesh(kg[m], m, null);
  mesh(D.S.g.cocoonVeins, 'veins', null);
  const Mi = new THREE.Matrix4();
  let cr = 0, hi = 0;
  for (let n = 0; n < N0; n++) {
    const dev = D.devAt(4 + 4 * (n % 12), Y, 8 + 6 * Math.floor(n / 12));
    if (!dev || !dev.vis) { out.missing = (out.missing || 0) + 1; continue; }
    const c = dev.vis.crystals;
    hi = Math.max(hi, dev.sm.grow);
    for (let i = 0; i < c.count; i++) { c.getMatrixAt(i, Mi); mesh(c.geometry, 'crystal', Mi); cr++; }
  }
  out.F = Array.from(F, (v) => Math.round(v * 1000)); out.W = W; out.grid = { NX, NY, X0, G }; out.tris = tris; out.crystals = cr; out.grow = hi;
  const draw = kindDef('cocoon');
  out.budget = draw && draw.budget;
  out.errors = [...D._errs.keys()];
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
r = tp.node_run(shutil.which("node"), TMP, "static_front.mjs", HEAD.replace("/*CLOTHES*/{}", "{}") + BODY)
if not r or r.get("error"):
    raise SystemExit("error " + str(r and r.get("error"))[:2000])
json.dump(r, open(outp, "w"))
print("triangles", {k: v for k, v in r["tris"].items() if k != "crystal"}, "sum", sum(v for k, v in r["tris"].items() if k != "crystal"), "crystals", r["crystals"], "grow %.2f" % r["grow"], "missing", r.get("missing"), "errors", r["errors"][:3])
