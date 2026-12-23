import importlib.util, json, os, re, shutil, sys, tempfile
wt = sys.argv[1]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
node = shutil.which("node")
src = tp.COCOON_JS
# the grid code: from 'const VS = 0.005' to the line before '// a device's crystals'
g0 = src.index("  const VS = 0.005")
g1 = src.index("  // a device's crystals as grown")
grid = src[g0:g1]
pre = src.split("const out = {};")[0]
JS = pre + r"""
const out = {};
try {
  const D = { S: { g: {} } };
  const triSamples = (a, b, c, h, fn) => {
    const N = Math.max(1, Math.min(120, Math.ceil(Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(c[0] - a[0], c[1] - a[1], c[2] - a[2]), Math.hypot(c[0] - b[0], c[1] - b[1], c[2] - b[2])) / h)));
    for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) fn(a[0] + (b[0] - a[0]) * i / N + (c[0] - a[0]) * j / N, a[1] + (b[1] - a[1]) * i / N + (c[1] - a[1]) * j / N, a[2] + (b[2] - a[2]) * i / N + (c[2] - a[2]) * j / N);
  };
""" + grid + r"""
  const Q = /*Q*/[];
  out.q = Q.map((p) => { const g = vox(p); const ix = Math.floor((p[0] - GX0) / VS), iy = Math.floor((p[1] - GY0) / VS), iz = Math.floor((p[2] - GZ0) / VS);
    const nb = [];
    for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) { const v = occ[gid(ix + a, iy + b, iz + c)]; if (v) nb.push([a, b, c, PRT[v - 1].name]); }
    return { p, occ: occ[g], near: nearG[g], nb }; });
  // the whole marked set's columns at y 1.27 x in [-0.1, 0.1]
  const iy = Math.floor(1.27 / VS), cols = [];
  for (let ix = Math.floor((-0.1 - GX0) / VS); ix <= Math.floor((0.1 - GX0) / VS); ix++) for (let iz = 0; iz < NZg; iz++) { const v = occ[gid(ix, iy, iz)]; if (v) cols.push([+(GX0 + (ix + 0.5) * VS).toFixed(4), +(GZ0 + (iz + 0.5) * VS).toFixed(4), PRT[v - 1].name]); }
  out.cols = cols.slice(0, 40); out.ncols = cols.length;
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
Q = [[-0.051, 1.27, 0.337], [0.003, 1.272, 0.343], [-0.211, 1.27, 0.391]]
tmp = tempfile.mkdtemp(prefix="v1img_dbg_")
tp.copy_modules(tmp)
res = tp.node_run(node, tmp, "dbg.mjs", JS.replace("/*CLOTHES*/{}", "{}").replace("/*Q*/[]", json.dumps(Q)).replace("const { DeviceVisuals, cocoonBands, kindDef } = await import('./hollow/devices.mjs');", "const { DeviceVisuals, cocoonBands, kindDef } = await import('./hollow/devices.mjs');"))
shutil.rmtree(tmp, ignore_errors=True)
print(json.dumps(res)[:3000])
