"""Repair probe (WP-V1IMG): everything she can wear, in the cocoon's pose, with her gaze turned: for each garment (every hat, jacket,
top and bottom of the catalogue) the deepest z (toward the shell) her surface reaches in each cell of a 2 cm grid of the device's
(x, y), kept a garment apart, so any shape of the shell can be held against all of them offline (fit.py). Also a list of extra
figures (hair x gaze is envelope_look.py's).
Usage: python3 -B wardrobe.py <worktree> <out.json> <height> [slot ...]"""
import atexit, importlib.util, json, os, shutil, sys, tempfile

wt, outp, H = sys.argv[1], sys.argv[2], float(sys.argv[3])
slots = [a for a in sys.argv[4:] if not a.startswith("--")] or ["jacket", "hat", "outer_top", "outer_bottom"]
BUILDS = "--builds" in sys.argv                  # every build, one gaze (hems, tails and cloaks), instead of one build and nine gazes
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
node = shutil.which("node")
TMP = tempfile.mkdtemp(prefix="wardrobe_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/tmp")
atexit.register(shutil.rmtree, TMP, True)
tp.copy_modules(TMP)
T = tp.clothes_templates()
src = open("/tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1img/repair/envelope_look.py").read()
BODY = src.split('BODY = r"""')[1].split('"""')[0]
HEAD = tp.COCOON_JS.split("  // A: every height and look, four facings")[0]
# every part of her counts here, each figure keeps its own map
BODY = BODY.replace("part === 'skirt' || /^(hip[LR]|knee|ankle|foot|hips)/.test(part) ? null : part.startsWith('hinge_') ? 'hair'", "part.startsWith('hinge_') ? 'hair'")
old = "if (pz > E[k]) { E[k] = pz; LB[k] = label; }"
assert BODY.count(old) == 1
BODY = BODY.replace(old, "if (pz > c.env[k]) c.env[k] = pz;")
old = "    c.ms = [];"
assert BODY.count(old) == 1
BODY = BODY.replace(old, "    c.ms = []; c.env = new Float32Array(NX * NY).fill(-9);")
old = "  out.EC = {}; out.LC = LC;\n  for (const k of CATS) out.EC[k] = Array.from(EC[k], (v) => +v.toFixed(3));"
assert BODY.count(old) == 1
BODY = BODY.replace(old, "  out.figs = CASES.map((c) => { const r = []; for (let k = 0; k < c.env.length; k++) if (c.env[k] > -0.1) r.push(k, Math.round(c.env[k] * 1000)); return { label: c.label, r }; });")
old = "app, c.md || 'endure', 0, 0, 'cv' + n"
assert BODY.count(old) == 1
BODY = BODY.replace(old, "app, c.md || 'endure', c.sg || 0, c.sa || 0, 'cv' + n")
BROAD = {"fat": 0.6, "form": "classic", "face": {"hips": 1.8, "bust": 1.5, "waist": 0}}
old = "em: c.em || undefined, yaw: o.rotation.y, look,"
assert BODY.count(old) == 1
BODY = BODY.replace(old, "em: c.em || undefined, cold: c.cold || undefined, pain: c.pain || undefined, yaw: o.rotation.y, look,")
# --states=sunk,sad,hurt: how she carries herself (the default: nothing felt, and pride)
STATES = {"none": (None, 0, 0), "pride": (["pride", 1.0], 0, 0), "sunk": (["grief", 1.0], 1.0, 1.0), "sad": (["sadness", 1.0], 0, 0), "hurt": (None, 1.0, 1.0),
          "proudhurt": (["pride", 1.0], 1.0, 1.0), "surprised": (["surprise", 1.0], 1.0, 1.0)}
SW = [a[9:].split(",") for a in sys.argv if a.startswith("--states=")]
SW = SW[0] if SW else ["none", "pride"]
HAIR = ([a[7:].split(",") for a in sys.argv if a.startswith("--hair=")] or [None])[0]     # these hairstyles, no garment
GZ = [[0, 0.6], [1.22, 0.6], [0.7, 0.3], [-0.7, 0.3], [-1.22, 0.0], [-0.6, -0.5], [0, -0.5], [0.6, -0.5], [1.22, -0.5]]
figs, grid = [], None
BROADEST = {"fat": 0.6, "form": "classic", "face": {"hips": 1.8, "bust": 1.5, "waist": -1.2, "thighs": 1.5, "leg_ratio": -1.5}}
ONLY = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]       # --only=a,b: these garments alone
if "--fine" in sys.argv:                         # a dense sweep of her gaze (a square brim's corners)
    GZ = [[round(-1.22 + 0.174285 * i, 4), p] for i in range(15) for p in (0.6, 0.3, 0.0, -0.25, -0.5)]
if "--hairgaze" in sys.argv:                     # envelope_look.py's gazes
    GZ = [[y, p] for p in (0.6, 0.2, -0.2, -0.5) for y in (-1.22, -0.8, -0.4, 0.0, 0.4, 0.8, 1.22)]
names = [(s, k) for s in slots for k, v in T.items() if v.get("slot") == s and (not ONLY or k in ONLY[0])]
cases = []
for i, (s, k) in enumerate(names):
    o = {s: {"k": "clothes:" + k, "col": "#5a4a3a"}}
    if BUILDS:
        for bn, b in (("slim", {}), ("broad", BROAD), ("broadest", BROADEST)):
            cases.append({"label": "%s:%s %s %.2f" % (s, k, bn, H), "em": ["pride", 1.0], "app": dict(b, h=H, hairstyle={"style": "bob"}, outfit=o)})
        continue
    for st in SW:
        em, cold, pain = STATES[st]
        cases.append({"label": "%s:%s %.2f %s" % (s, k, H, st), "em": em, "cold": cold, "pain": pain, "app": dict(BROAD if i % 2 else {}, h=H, hairstyle={"style": "bob"}, outfit=o)})
if BUILDS:
    GZ = [[0, 0.0]]
if HAIR:
    cases = [{"label": "hair:%s %.2f %s %s" % (hs, H, st, "broad" if i % 3 == 2 else "slim"), "em": STATES[st][0], "cold": STATES[st][1], "pain": STATES[st][2],
              "app": dict(BROAD if i % 3 == 2 else {}, h=H, hairstyle={"style": hs})} for i, hs in enumerate(HAIR) for st in SW]
if "--modes" in sys.argv:                        # every mode her snapshot carries, with its struggle and sag
    cases = [dict(c, md=m, sg=sg, sa=sa, label=c["label"] + " " + m + (" %g/%g" % (sg, sa))) for c in cases for m, sg, sa in tp.cocoon_modes(tp.captive_mind())]
if "--up" in sys.argv:                           # looking level or up only
    GZ = [g for g in GZ if g[1] <= 0]
for i in range(0, len(cases), 16):
    js = HEAD.replace("/*CLOTHES*/{}", json.dumps(T)) + BODY.replace("/*CASES*/[]", json.dumps(cases[i:i + 16])).replace("/*GZ*/[]", json.dumps(GZ))
    r = tp.node_run(node, TMP, "wardrobe.mjs", js)
    if not r or r.get("error"):
        print(i, "error", r and r.get("error", "")[:1500], flush=True)
        continue
    figs += r["figs"]; grid = r["grid"]
    print("%d of %d figures" % (len(figs), len(cases)), flush=True)
    json.dump({"grid": grid, "figs": figs}, open(outp, "w"))
print("done")
