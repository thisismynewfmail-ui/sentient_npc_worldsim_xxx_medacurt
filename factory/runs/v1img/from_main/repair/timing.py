"""Where the cocoon harness's time goes: the suite's COCOON_JS with clock marks.  Usage: timing.py <worktree>"""
import importlib.util, json, os, shutil, sys, tempfile
wt = sys.argv[1]; sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
s = tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(tp.captive_mind()))).replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates()))
def one(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
one("const out = {};\n", "const out = {}; const T0 = performance.now(), MK = []; const mark = (k) => MK.push([k, Math.round(performance.now() - T0)]);\n")
one("  step(100);\n", "  mark('placed'); step(100); mark('100 ticks');\n")
one("  out.A = A.map((c) => bandsAgainst(c));\n", "  out.A = A.map((c) => bandsAgainst(c)); mark('bands A');\n")
one("  const triBox = (tri, m)", "  mark('bands E, voxels'); const triBox = (tri, m)")
one("  const HI = new THREE.Matrix4();\n", "  mark('body A'); const HI = new THREE.Matrix4();\n")
one("  const fitsOf = (c) =>", "  mark('rounds'); const fitsOf = (c) =>")
one("  const summ = (c) =>", "  mark('changes C'); const summ = (c) =>")
one("  const FACES = [[0, 1, 2, 3]", "  mark('bands E again'); const FACES = [[0, 1, 2, 3]")
one("  out.errors = [...D._errs.keys()];\n", "  mark('stand-ins'); out.MK = MK; out.errors = [...D._errs.keys()];\n")
TMP = tempfile.mkdtemp(prefix="timing_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
try:
    tp.copy_modules(TMP)
    r = tp.node_run(shutil.which("node"), TMP, "timing.mjs", s, limit=2400)
finally:
    shutil.rmtree(TMP, ignore_errors=True)
print(str(r.get("error"))[:800] if r.get("error") else "")
t = 0
for k, v in r.get("MK") or []: print("%-18s %6.1f s" % (k, (v - t) / 1000)); t = v
del tp.FAILS[:]
tp.cocoon_checks(r)
