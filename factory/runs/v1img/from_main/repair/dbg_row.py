import importlib.util, json, os, shutil, sys, tempfile
wt = sys.argv[1]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
node = shutil.which("node")
JS = tp.COCOON_JS.split("const out = {};")[0] + r"""
const out = {};
try {
  const { kindDef } = await import('./hollow/devices.mjs');
  const g = kindDef('cocoon').parts(1).base.resin[0];
  const pa = g.attributes.position, ix = g.index;
  out.rows = [];
  for (const [py, pz] of [[1.2725, 0.3375], [1.2725, 0.3425], [1.2675, 0.3375], [1.2725, 0.3325], [1.2725, 0.3475]]) {
    const xs = [];
    for (let t = 0; t < ix.count / 3; t++) {
      const v = [0, 1, 2].map((k) => { const i = ix.getX(t * 3 + k); return [pa.getX(i), pa.getY(i), pa.getZ(i)]; });
      const [a, b, c] = v, y = py + 1.3e-7, z = pz + 2.1e-7;
      const d = (b[1] - a[1]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[1] - a[1]);
      if (Math.abs(d) < 1e-14) continue;
      const u = ((y - a[1]) * (c[2] - a[2]) - (z - a[2]) * (c[1] - a[1])) / d, w = ((b[1] - a[1]) * (z - a[2]) - (b[2] - a[2]) * (y - a[1])) / d;
      if (u < 0 || w < 0 || u + w > 1) continue;
      xs.push([+(a[0] + (b[0] - a[0]) * u + (c[0] - a[0]) * w).toFixed(4), t, v.map((q) => q.map((x) => +x.toFixed(3)))]);
    }
    xs.sort((p, q) => p[0] - q[0]);
    out.rows.push({ py, pz, xs });
  }
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
tmp = tempfile.mkdtemp(prefix="v1img_dbg_")
tp.copy_modules(tmp)
res = tp.node_run(node, tmp, "dbg.mjs", JS.replace("/*CLOTHES*/{}", "{}"))
shutil.rmtree(tmp, ignore_errors=True)
if res.get("error"): print(res["error"])
for r in res.get("rows", []):
    print(r["py"], r["pz"], len(r["xs"]))
    for x in r["xs"]: print("    ", x)
