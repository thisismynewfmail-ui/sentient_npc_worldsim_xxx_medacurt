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
  const pa = g.attributes.position, ix = g.index, hits = [];
  // triangles whose bounding box contains a point near (-0.05, 1.27, 0.337)
  const P = [-0.05, 1.27, 0.337];
  for (let t = 0; t < ix.count / 3; t++) {
    const v = [0, 1, 2].map((k) => { const i = ix.getX(t * 3 + k); return [pa.getX(i), pa.getY(i), pa.getZ(i)]; });
    const lo = [0, 1, 2].map((d) => Math.min(v[0][d], v[1][d], v[2][d])), hi = [0, 1, 2].map((d) => Math.max(v[0][d], v[1][d], v[2][d]));
    if (P.every((p, d) => p >= lo[d] - 0.02 && p <= hi[d] + 0.02)) hits.push({ t, v: v.map((q) => q.map((x) => +x.toFixed(3))) });
  }
  out.hits = hits.slice(0, 12); out.n = hits.length; out.tris = ix.count / 3;
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
tmp = tempfile.mkdtemp(prefix="v1img_dbg_")
tp.copy_modules(tmp)
res = tp.node_run(node, tmp, "dbg.mjs", JS.replace("/*CLOTHES*/{}", "{}"))
shutil.rmtree(tmp, ignore_errors=True)
print(json.dumps(res, indent=0)[:4000])
