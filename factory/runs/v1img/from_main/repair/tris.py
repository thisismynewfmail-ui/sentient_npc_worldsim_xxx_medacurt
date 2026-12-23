"""Triangle counts of the cocoon's parts (near q=1 and far), per material and per part; the shell's columns' tops."""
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
  const K = kindDef('cocoon');
  for (const q of [1, 0.45]) {
    const P = K.parts(q).base, r = {};
    for (const m in P) r[m] = P[m].map((g) => (g.index ? g.index.count : g.attributes.position.count) / 3);
    out['q' + q] = r;
  }
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
tmp = tempfile.mkdtemp(prefix="v1img_tris_")
tp.copy_modules(tmp)
res = tp.node_run(node, tmp, "tris.mjs", JS.replace("/*CLOTHES*/{}", "{}"))
shutil.rmtree(tmp, ignore_errors=True)
if res.get("error"): print(res["error"]); sys.exit(1)
for q in ("q1", "q0.45"):
    tot = sum(sum(v) for v in res[q].values())
    print(q, "total", int(tot))
    for m, v in res[q].items(): print("   %-7s %6d  %s" % (m, sum(v), [int(x) for x in v]))
