"""Repair probe (WP-V1IMG): the envelope of her surface behind her in the cocoon - for each cell of a 2 cm grid in the
device's (x, y), the largest z (toward the back-shell) any sample of her surface (every mesh: body, clothes, hair, skirt)
reaches, over many women (heights, builds, outfits, hairstyles), the modes a cocoon captive's snapshot carries, the
body language (em, cold, pain) the snapshot carries, and time (12 moments over 2 s after settling). Also her head box.
Writes JSON to the path given; prints a summary.
Usage: python3 -B envelope.py <worktree> <out.json> [group ...]
"""
import importlib.util
import json
import os
import shutil
import sys
import tempfile

wt = sys.argv[1]
outp = sys.argv[2]
groups = sys.argv[3:] or ["A", "H", "B", "E", "X"]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tp)
node = shutil.which("node")
cm = tp.captive_mind()
MODES = tp.cocoon_modes(cm)

HEAD = tp.COCOON_JS.split("  // A: every height and look, four facings")[0]
assert "const place = " in HEAD
BODY = r"""
  const CASES = /*CASES*/[];
  const MOM = /*MOM*/24;
  let n = 0;
  for (const c of CASES) {
    const x = 4 + 6 * (n % 12), z = 8 + 8 * Math.floor(n / 12), f = n % 4;
    const app = Object.assign({}, woman, c.app || {});
    if (c.app && c.app.face) app.face = Object.assign({}, woman.face, c.app.face);
    if (c.app && c.app.hairstyle) app.hairstyle = c.app.hairstyle;
    c.x = x; c.z = z; c.f = f;
    c.e = place(x, z, f, app, c.md || 'endure', c.sg || 0, c.sa || 0, 'cv' + n);
    n++;
  }
  const D = new DeviceVisuals(game, null);
  for (const ch of chunks.values()) D.onChunk(ch);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(36, Y + 6, 46); cam.lookAt(36, Y + 1, 30); cam.updateMatrixWorld();
  const step = (k) => {
    for (let i = 0; i < k; i++) {
      for (const c of CASES) c.e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], em: c.em || undefined, cold: c.cold || 0,
        pain: c.pain || 0, hold: c.e.last.hold }, { worldPos: c.e.obj.position, dist: 6 });
      D.update(1 / 30, cam);
    }
    game.scene.updateMatrixWorld(true);
  };
  step(100);
  const V = new THREE.Vector3(), W2 = new THREE.Vector3();
  const NX = 71, NY = 116, X0 = -0.7, G = 0.02;
  const env = new Float32Array(NX * NY).fill(-9), lab = new Array(NX * NY).fill('');
  const envB = new Float32Array(NX * NY).fill(-9), labB = new Array(NX * NY).fill('');   // body only (no hinged piece, no skirt)
  const CATS = ['head', 'hair', 'skirt', 'arms', 'torso', 'legs', 'standin'], EC = {}, LC = {};
  for (const k of CATS) { EC[k] = new Float32Array(NX * NY).fill(-9); LC[k] = new Array(NX * NY).fill(''); }
  const catOf = (part) => part === 'skirt' ? 'skirt' : part.startsWith('hinge_') ? 'hair' : part === 'head' || part === 'neck' ? 'head'
    : /^(shoulder|elbow|grip|wrist|hand)/.test(part) ? 'arms' : /^(hip[LR]|knee|ankle|foot)/.test(part) ? 'legs' : 'torso';
  const put = (px, py, pz, cat, label) => {
    const gx = Math.round((px - X0) / G), gy = Math.round(py / G);
    if (gx < 0 || gx >= NX || gy < 0 || gy >= NY) return;
    const k = gy * NX + gx;
    if (pz > EC[cat][k]) { EC[cat][k] = pz; LC[cat][k] = label; }
  };
  const partOf = (m, o) => {
    if (m.skirts && m.skirts.some((s) => s.mesh === o)) return 'skirt';
    let p = o.parent;
    while (p && !p.name) p = p.parent;
    return p ? p.name : '?';
  };
  for (const c of CASES) { c.maxz = -9; c.maxAt = null; c.head = []; }
  for (let r = 0; r < MOM; r++) {
    if (r) step(5);
    for (const c of CASES) {
      const dev = D.devAt(c.x, Y, c.z), m = c.e.model;
      m.group.traverse((o) => {
        if (!o.isMesh || !o.geometry || !o.visible) return;
        let vis = true; for (let q = o; q; q = q.parent) if (q.visible === false) { vis = false; break; }
        if (!vis) return;
        const part = partOf(m, o), hinge = part.startsWith('hinge_') || part === 'skirt';
        const pa = o.geometry.attributes.position, ix = o.geometry.index, nt = ix ? ix.count / 3 : pa.count / 3, L = [];
        for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, V, W2); L.push([W2.x, W2.y, W2.z]); }
        for (let t = 0; t < nt; t++) {
          const a = L[ix ? ix.getX(t * 3) : t * 3], b = L[ix ? ix.getX(t * 3 + 1) : t * 3 + 1], cc = L[ix ? ix.getX(t * 3 + 2) : t * 3 + 2];
          const N = Math.max(1, Math.min(80, Math.ceil(Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(cc[0] - a[0], cc[1] - a[1], cc[2] - a[2]), Math.hypot(cc[0] - b[0], cc[1] - b[1], cc[2] - b[2])) / 0.01)));
          for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) {
            const px = a[0] + (b[0] - a[0]) * i / N + (cc[0] - a[0]) * j / N, py = a[1] + (b[1] - a[1]) * i / N + (cc[1] - a[1]) * j / N, pz = a[2] + (b[2] - a[2]) * i / N + (cc[2] - a[2]) * j / N;
            const gx = Math.round((px - X0) / G), gy = Math.round(py / G);
            if (gx < 0 || gx >= NX || gy < 0 || gy >= NY) continue;
            const k = gy * NX + gx;
            if (pz > env[k]) { env[k] = pz; lab[k] = c.label + '|' + part; }
            if (!hinge && pz > envB[k]) { envB[k] = pz; labB[k] = c.label + '|' + part; }
            put(px, py, pz, catOf(part), c.label + '|' + part);
            if (pz > c.maxz) { c.maxz = pz; c.maxAt = [+px.toFixed(3), +py.toFixed(3), +pz.toFixed(3), part]; }
          }
        }
      });
      // her head box's corners (4 px half-width, 0..8 px up, 4 px half-depth) in the device's frame
      const hj = m.j.head, cs = [];
      for (const sx of [-4, 4]) for (const sy of [0, 8]) for (const sz of [-4, 4]) { V.set(sx, sy, sz); hj.localToWorld(V); D._toLocal(dev, V, W2); cs.push([+W2.x.toFixed(3), +W2.y.toFixed(3), +W2.z.toFixed(3)]); }
      c.head.push(cs);
    }
  }
  const SIN = /*SIN*/[];
  const FACES = [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [3, 2, 6, 7], [0, 3, 7, 4], [1, 5, 6, 2]], C8 = [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]];
  const Q = new THREE.Vector3();
  for (const sc of SIN) {
    const F = new Figure();
    F.reset(parseLook(lookString({ skin: 0xc9a27e, hair: 0x3a2a1a, hl: sc.hl, top: 0x6b6458, sl: 2, bot: 0x4a4038, bk: sc.bk, shoe: 0x2a2420, h: sc.h, b: sc.b, seed: sc.seed }), 'x'), 0);
    F.world.makeTranslation(0, 0.0625, 0);
    const hold = { k: 'cocoon', m: sc.m, sg: sc.sg, sa: sc.sa, ey: 1, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 };
    for (let r = 0; r < MOM; r++) {
      F.pose(hold, r ? 1 / 30 * 5 : 0);
      const T = F.boxes;
      for (let k = 0; k < T.length / 7; k++) {
        const P8 = C8.map((s8) => { Q.set(T[k * 7 + 1] + s8[0] * T[k * 7 + 4] / 2, T[k * 7 + 2] + s8[1] * T[k * 7 + 5] / 2, T[k * 7 + 3] + s8[2] * T[k * 7 + 6] / 2).applyMatrix4(F.J[T[k * 7]]); return [Q.x, Q.y, Q.z]; });
        for (const fc of FACES) for (const tri of [[P8[fc[0]], P8[fc[1]], P8[fc[2]]], [P8[fc[0]], P8[fc[2]], P8[fc[3]]]]) {
          const [a, b, cc] = tri, N = Math.max(1, Math.min(60, Math.ceil(Math.max(Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), Math.hypot(cc[0] - a[0], cc[1] - a[1], cc[2] - a[2])) / 0.02)));
          for (let i = 0; i <= N; i++) for (let j = 0; i + j <= N; j++) put(a[0] + (b[0] - a[0]) * i / N + (cc[0] - a[0]) * j / N, a[1] + (b[1] - a[1]) * i / N + (cc[1] - a[1]) * j / N, a[2] + (b[2] - a[2]) * i / N + (cc[2] - a[2]) * j / N, 'standin', sc.label + '|box' + k + ' j' + T[k * 7]);
        }
      }
    }
  }
  out.EC = {}; out.LC = LC;
  for (const k of CATS) out.EC[k] = Array.from(EC[k], (v) => +v.toFixed(3));
  out.env = Array.from(env, (v) => +v.toFixed(3)); out.lab = lab; out.envB = Array.from(envB, (v) => +v.toFixed(3)); out.labB = labB;
  out.grid = { NX, NY, X0, G };
  out.cases = CASES.map((c) => ({ label: c.label, maxz: +c.maxz.toFixed(3), maxAt: c.maxAt, head: c.head, s: c.e.model.s, H: c.e.model.dims.H }));
  out.errors = [...D._errs.keys()];
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""

LOOKS = {
    "slim": {},
    "broad": {"fat": 0.6, "form": "classic", "face": {"hips": 1.8, "bust": 1.5, "waist": 0}, "hairstyle": {"style": "long_straight"}},
    "broadest": {"fat": 0.6, "form": "classic", "face": {"hips": 1.8, "bust": 1.5, "waist": -1.2, "thighs": 1.5, "leg_ratio": -1.5}},
    "skirt": {"outfit": {"outer_bottom": {"k": "clothes:long_skirt", "col": "#5a3a48"}, "inner_top": {"k": "clothes:blouse", "col": "#d8d0c0"}}},
    "dress": {"outfit": {"outer_top": {"k": "clothes:work_dress", "col": "#4a5a3a"}}},
}
LOOKS["broad_skirt"] = dict(LOOKS["broadest"], outfit=LOOKS["skirt"]["outfit"])
LOOKS["broad_dress"] = dict(LOOKS["broadest"], outfit=LOOKS["dress"]["outfit"])
HAIRS = ["long_straight", "long_waves", "hime", "shoulder", "layered", "bob", "ponytail", "high_ponytail", "side_ponytail", "braid",
         "twin_braids", "twin_tails", "bun", "updo", "space_buns", "bun_sticks", "messy_bun", "long_loose", "long_tied", "warrior_braid"]
EMS = [["fear", 1.0], ["anxiety", 1.0], ["sadness", 1.0], ["grief", 1.0], ["shame", 1.0], ["boredom", 1.0], ["joy", 1.0], ["pride", 1.0],
       ["anger", 1.0], ["surprise", 1.0], ["disgust", 1.0], ["curiosity", 1.0]]


SIN = []
for h in (150, 167, 192):
    for b in (-3, 3):
        for m, sg, sa in (("endure", 0.08, 0.2), ("doze", 0, 0.5), ("claustro", 0.9, 0), ("despair", 0.1, 0.6)):
            for hl in (0, 3):
                SIN.append({"label": "standin %d b%d %s hl%d" % (h, b, m, hl), "h": h, "b": b, "m": m, "sg": sg, "sa": sa, "hl": hl, "bk": 2, "seed": 7 + h + b})


def cases_for(g):
    C = []
    if g == "A":
        for h in (1.5, 1.55, 1.6, 1.67, 1.74, 1.8, 1.86, 1.92):
            for lk in LOOKS:
                C.append({"label": "%s %.2f" % (lk, h), "app": dict(LOOKS[lk], h=h)})
    elif g == "H":
        for h in (1.5, 1.67, 1.92):
            for hs in HAIRS:
                for lk in ("slim", "broadest"):
                    C.append({"label": "%s %s %.2f" % (hs, lk, h), "app": dict(LOOKS[lk], h=h, hairstyle={"style": hs})})
    elif g == "B":
        for h in (1.5, 1.67, 1.92):
            for md, sg, sa in MODES:
                for lk in ("slim", "broad"):
                    C.append({"label": "%s %s sg%g sa%g %.2f" % (lk, md, sg, sa, h), "app": dict(LOOKS[lk], h=h), "md": md, "sg": sg, "sa": sa})
    elif g == "E":
        for h in (1.5, 1.67, 1.92):
            for em in EMS:
                for lk in ("slim", "broad", "skirt", "broadest"):
                    for md in ("endure", "call" if "call" in [m[0] for m in MODES] else MODES[0][0]):
                        C.append({"label": "%s %s %s %.2f" % (lk, em[0], md, h), "app": dict(LOOKS[lk], h=h), "em": em, "md": md})
            for cold, pain in ((1.0, 0), (0, 1.0), (1.0, 1.0)):
                for lk in ("slim", "broad", "broadest"):
                    C.append({"label": "%s cold%g pain%g %.2f" % (lk, cold, pain, h), "app": dict(LOOKS[lk], h=h), "cold": cold, "pain": pain})
    elif g == "S":
        return []
    elif g == "T":
        # tails and braids at the head's sides, swinging back with a bowed head
        for h in (1.5, 1.92):
            for hs in ("twin_tails", "side_ponytail", "twin_braids", "high_ponytail"):
                for em in (None, ["sadness", 1.0], ["shame", 1.0], ["boredom", 1.0]):
                    for md in ("endure", "despair", "limp"):
                        sg, sa = next(((m[1], m[2]) for m in MODES if m[0] == md), (0, 0))
                        C.append({"label": "%s %s %s %.2f" % (hs, em and em[0], md, h), "app": dict(LOOKS["dress"], h=h, hairstyle={"style": hs}),
                                  "md": md, "sg": sg, "sa": sa, "em": em})
    elif g == "X":
        # the worst together: em fear/sadness in every mode, broadest + long hair / braid / skirt
        for h in (1.5, 1.67, 1.92):
            for md, sg, sa in MODES:
                for em in (["fear", 1.0], ["sadness", 1.0], ["anxiety", 1.0]):
                    for lk, hs in (("broadest", "long_straight"), ("slim", "braid"), ("broad_skirt", "high_ponytail")):
                        C.append({"label": "%s %s %s %s %.2f" % (lk, hs, em[0], md, h), "app": dict(LOOKS[lk], h=h, hairstyle={"style": hs}),
                                  "md": md, "sg": sg, "sa": sa, "em": em})
    return C


allres = {"cases": [], "env": None, "lab": None, "envB": None, "labB": None, "grid": None, "errors": [], "EC": {}, "LC": {}}
for g in groups:
    C = cases_for(g)
    for k in range(0, len(C), 24):
        chunk = C[k:k + 24]
        tmp = tempfile.mkdtemp(prefix="v1img_env_")
        tp.copy_modules(tmp)
        sin = SIN if (g == groups[0] and k == 0 and g != 'T') else []
        js = HEAD.replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())) + BODY.replace("/*CASES*/[]", json.dumps(chunk)).replace("/*SIN*/[]", json.dumps(sin))
        res = tp.node_run(node, tmp, "env.mjs", js)
        shutil.rmtree(tmp, ignore_errors=True)
        if not res or res.get("error"):
            print(g, k, "error", res and res.get("error", "")[:1500])
            continue
        allres["grid"] = res["grid"]
        if allres["env"] is None:
            for key in ("env", "lab", "envB", "labB"):
                allres[key] = res[key]
        else:
            for key, lk in (("env", "lab"), ("envB", "labB")):
                for i, v in enumerate(res[key]):
                    if v > allres[key][i]:
                        allres[key][i] = v
                        allres[lk][i] = res[lk][i]
        for cat, arr in res["EC"].items():
            if cat not in allres["EC"]:
                allres["EC"][cat] = arr; allres["LC"][cat] = res["LC"][cat]
            else:
                for i, v in enumerate(arr):
                    if v > allres["EC"][cat][i]:
                        allres["EC"][cat][i] = v; allres["LC"][cat][i] = res["LC"][cat][i]
        allres["cases"] += res["cases"]
        allres["errors"] += res["errors"]
        print(g, k, len(chunk), "ok", flush=True)
with open(outp, "w") as f:
    json.dump(allres, f)
print("cases", len(allres["cases"]), "errors", allres["errors"][:3])
