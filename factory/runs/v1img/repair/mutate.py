"""Mutation proofs for the repair (WP-V1IMG): the people suite's own cocoon harness (COCOON_JS) and its own assertions
(cocoon_checks) on mutated copies of web/js/hollow/devices.js - the worktree's file is never touched. M0 is the file as it
is and must be green; each mutation must turn at least one check red.
Usage: python3 -B mutate.py <tests-worktree> <out.json> [M0,M7,... | files:<devices.js>,...]   (files: whole older versions)"""
import contextlib, importlib.util, io, json, os, re, shutil, sys, tempfile, time
wt, outp = sys.argv[1], sys.argv[2]
want = sys.argv[3] if len(sys.argv) > 3 else ""
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
SRC = open(os.path.join(wt, "web/js/hollow/devices.js"), encoding="utf-8").read()

def wall(s, fx=lambda x, y: x, fy=lambda x, y: y):
    """The notch's walls and the towers' tops with their points moved."""
    a = s.index("const CO_WALL = ["); b = s.index("];", a) + 2
    P = [[0 if v == "0" else float(v) if v != "CO_NOTCH" else 0.72 for v in q.split(", ")] for q in re.findall(r"\[([^\[\]]+)\]", s[a:b].replace("CO_TIP", "[0.688, 1.58]"))]
    return s[:a] + "const CO_WALL = " + json.dumps([[round(fx(x, y), 4), round(fy(x, y), 4)] for x, y in P]) + ";" + s[b:]

def one(a, b):
    def f(s):
        assert s.count(a) == 1, (s.count(a), a)
        return s.replace(a, b)
    return f

MUT = {
    "M0": ("the file as it is", lambda s: s),
    "M1": ("the towers' inner faces 10 cm forward", one("d = a - 0.39; return 0.5 * (a + 0.39 +", "d = a - 0.29; return 0.5 * (a + 0.29 +")),
    "M2": ("the spine not arched back (the first builder's path above the notch)", lambda s: re.sub(r"(?s)const CO_SPINE = \[.*?\]\];", "const CO_SPINE = [[0, 0.24, 0.6], [0, 0.55, 0.555], [0, 0.8, 0.5], [0, 1.0, 0.45], [0, 1.15, 0.47], [0, 1.4, 0.505], [0, 1.65, 0.52], [0, 1.86, 0.53], [0, 2.0, 0.535]];", s, count=1, flags=re.S)),
    "M3": ("the notch's walls 6 cm nearer the middle", lambda s: wall(s, fx=lambda x, y: x - 0.06 * max(0.0, min(1.0, (x - 0.2) / 0.1, (0.65 - x) / 0.1)))),
    "M13": ("the spires as broad as the towers they were (their walls 10 cm nearer the middle)", lambda s: wall(s, fx=lambda x, y: x - 0.1 * max(0.0, min(1.0, (x - 0.33) / 0.15, (0.65 - x) / 0.12)))),
    "M18": ("the spine 9 cm nearer her above her shoulders", lambda s: re.sub(r"const CO_SPINE = \[.*?\]\];", lambda m: re.sub(r"\[0, (1\.\d+|2\.0), ([\d.]+)\]", lambda q: "[0, %s, %.3f]" % (q.group(1), float(q.group(2)) - 0.09), m.group(0)), s, flags=re.S)),
    "M4": ("the shell 7 cm forward low behind her legs (a hem's flare)", one("const coZin = (x, y) => { const b = coBack(y) + coDish(x, y);", "const coZin = (x, y) => { const b = coBack(y) + coDish(x, y) - 0.07 * (1 - coSS(0.5, 0.8, y));")),
    "M5": ("the whole inner face 8.5 cm forward (the verifier's mutation, on this shape)", one("const coZin = (x, y) => { const b = coBack(y) + coDish(x, y);", "const coZin = (x, y) => { const b = coBack(y) + coDish(x, y) - 0.085;")),
    "M6": ("the lips turning forward 9 cm further in (a hem, the arms)", one("const coClearW = (y) => 0.56 - 0.15", "const coClearW = (y) => 0.47 - 0.15")),
    "M7": ("the towers' faces not dished away toward the notch (hair swinging as she turns)", one("const coDish = (x, y) => 0.09 *", "const coDish = (x, y) => 0.0 *")),
    "M8": ("the towers 16 cm taller, their lips upright (a wide brim)", lambda s: one("const coLip = (y) => CO_ZE + 0.2 *", "const coLip = (y) => CO_ZE + 0.0 *")(wall(s, fy=lambda x, y: y + 0.16 * (y > 1.45)))),
    "M9": ("the arm clamps' tips at her chest's side (front locks and tails)", one("const CO_CLASP = 0.64;", "const CO_CLASP = 0;")),
    "M10": ("the hip band at its old height (a braid swung in front of her)", one("const CO_SLAB = [[1.0, 2.3],", "const CO_SLAB = [[1.4, 2.7],")),
    "M11": ("the horns straight up from the tracks (a wide brim)", lambda s: re.sub(r"const coHorn = \(s\) => \[.*?\]\];", "const coHorn = (s) => [[s * 0.63, 1.5, coLip(1.5) + 0.024], [s * 0.63, 1.62, 0.33], [s * 0.63, 1.76, 0.35], [s * 0.63, 1.9, 0.37], [s * 0.63, 2.01, 0.4], [s * 0.62, 2.07, 0.43]];", s, count=1, flags=re.S)),
    "M14": ("the bands left where they were fitted (never following her)", one("const CO_STIR = 0.004,", "const CO_STIR = 9,")),
    "M15": ("a fit for every movement, none covering a sway", one("const CO_STIR = 0.004, CO_SWAY = 0.022;", "const CO_STIR = 0, CO_SWAY = 0;")),
    "M16": ("the bands let out round every carriage she has had (never fitted afresh)", one("  if (far) { Bd.settle = 0; Bd.n = 0; }\n  coFit(D, dev, v, m, null, Bd.n > 0);", "  coFit(D, dev, v, m, null, true);")),
    "M17": ("the bands followed only as her hips move, not her arms", one("  for (let k = 0; k < 9; k++) {\n    const p = CO_PT[k], lo", "  for (let k = 0; k < 3; k++) {\n    const p = CO_PT[k], lo")),
    "M3b": ("the notch's walls 14 cm nearer the middle", lambda s: wall(s, fx=lambda x, y: x - 0.14 * max(0.0, min(1.0, (x - 0.2) / 0.16, (0.67 - x) / 0.04)))),
    "M8b": ("the towers 40 cm taller, their lips upright (a wide brim)", lambda s: one("const coLip = (y) => CO_ZE + 0.2 *", "const coLip = (y) => CO_ZE + 0.0 *")(wall(s, fy=lambda x, y: y + 0.4 * (y > 1.45)))),
    "M10b": ("the hip band 1.2 px higher (a braid swung in front of her, her elbows)", one("const CO_SLAB = [[1.0, 2.3],", "const CO_SLAB = [[2.2, 3.5],")),
    "M13b": ("the towers' tips 12 cm nearer the middle too", lambda s: wall(s, fx=lambda x, y: x - 0.12 * max(0.0, min(1.0, (x - 0.33) / 0.15))).replace("const CO_TIP = [0.688, 1.58]", "const CO_TIP = [0.568, 1.58]")),
    "M12": ("a front to the shell (the pod's: resin round her)", one("    resin.push(cocoonShellGeo(q));\n", "    resin.push(cocoonShellGeo(q)); resin.push(box(0.5, 0.6, 0.02, [0, 0.4, -0.42]));\n")),
}

def run(src):
    TMP = tempfile.mkdtemp(prefix="mutate_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
    try:
        tp.copy_modules(TMP)
        src = re.sub(r"from '\./hollow/([a-z_]+)\.js'", r"from './hollow/\1.mjs'", src)
        src = re.sub(r"from '(\.\.?)/([a-z_]+)\.js'", r"from '\1/\2.mjs'", src)
        src = src.replace("from 'three'", "from 'file://%s'" % tp.THREE)
        open(os.path.join(TMP, "hollow", "devices.mjs"), "w", encoding="utf-8").write(src)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            del tp.FAILS[:]
            r = tp.node_run(shutil.which("node"), TMP, "cocoon_run.mjs", tp.COCOON_JS.replace("/*COCOON_MODES*/[]", json.dumps(tp.cocoon_modes(tp.captive_mind())))
                            .replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())), limit=2400)
            try: tp.cocoon_checks(r)
            except Exception as e: print("FAIL the assertions ran (%r)" % e)
        return out.getvalue().splitlines()
    finally:
        shutil.rmtree(TMP, ignore_errors=True)

rows = []
if want.startswith("files:"):
    jobs = [(p, p, open(p, encoding="utf-8").read()) for p in want[6:].split(",")]
else:
    jobs = [(k, MUT[k][0], MUT[k][1](SRC)) for k in (want.split(",") if want else MUT)]
bad = 0
for k, what, src in jobs:
    assert k == "M0" or src != SRC, k
    t = time.time(); L = run(src)
    fails = [l for l in L if l.startswith("FAIL")]; oks = [l for l in L if l.startswith("ok")]
    good = (not fails) if k == "M0" else bool(fails)
    bad += not good
    rows.append({"mutation": k, "what": what, "fails": fails, "ok": len(oks), "seconds": round(time.time() - t)})
    print("%s %s: %d checks green, %d RED%s  (%d s)" % (k, what, len(oks), len(fails), "" if good else "   <-- UNEXPECTED", time.time() - t), flush=True)
    for f in fails: print("     " + f[:420], flush=True)
    if k == "M0" or os.environ.get("SHOW"):
        for o in oks: print("     " + o[:600], flush=True)
    json.dump(rows, open(outp, "w"), indent=1)
sys.exit(1 if bad else 0)
