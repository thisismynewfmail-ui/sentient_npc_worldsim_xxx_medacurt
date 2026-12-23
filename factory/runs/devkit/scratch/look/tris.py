import sys, os, json, tempfile, shutil
L = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look"
sys.path.insert(0, L)
import _mods
kind = sys.argv[1] if len(sys.argv) > 1 else L + "/kind_look.js"
tmp = tempfile.mkdtemp()
three = _mods.copy(_mods.REPO, tmp, [L + "/pose_demo.js", kind])
open(os.path.join(tmp, "t.mjs"), "w").write("""
const K = (await import('./hollow/%s.mjs')).default;
const T = (g) => Math.round((g.index ? g.index.count : g.attributes.position.count) / 3);
for (const q of [1, 0.45]) { const P = K.parts(q); let sum = 0; for (const p in P) for (const m in P[p]) { const L = P[p][m].map(T); sum += L.reduce((a, b) => a + b, 0); console.log(q, p + '.' + m, L.reduce((a, b) => a + b, 0), L.join(' ')); } console.log(q, 'sum', sum); }
""" % os.path.basename(kind)[:-3])
os.system("node %s/t.mjs" % tmp)
shutil.rmtree(tmp, ignore_errors=True)
