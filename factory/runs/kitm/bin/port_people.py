import re
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/"
T = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kitm/tests/test_hollow_people.py"
s = open(T).read()
assert "POSES_JS" not in s
dev = open(D + "_device.mjs").read(); fit = open(D + "check_fit.mjs").read()

POSES = r'''# ---------------------------------------------------------------------------------------------- every registered pose
# (a kind's own: web/js/hollow/pose_<key>.js through poses_all.js) judged as the built-in ones are: G9 over the 35 modes x
# struggle and sag 0 or 1 x the kicks x moments, with every set of extras its gallery rows show (what the device's hx gives
# her pose) and at three heights; the jolt a flinch, never a sag; its own `checks` (asserted here: a pose that brings none is
# named too); the crowd's figure within 2 cm of the live woman. The whole sweep with --kind, a thinned one over all of them.
POSES_JS = PAGE_STUB + r"""
const CFG = /*CFG*/{};
const THREE = await import('three');
const P = await import('./person.mjs');
const PO = await import('./hollow/poses_all.mjs');
const SI = await import('./hollow/standins.mjs');
(await import('./reg.mjs')).setReg({ clothes: CFG.clothes });
/*OUTSIDE*/
const HEIGHTS = [1.5, 1.67, 1.92];
const AGES = CFG.full ? KICK_AGES : [0.05, 0.3, 1.6], WHEN = CFG.full ? TIMES : [0, 2.9, 15.1];
const at = (h) => Object.assign({}, woman, { h });
const J12 = ['head', 'chest', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'wristL', 'wristR', 'kneeL', 'kneeR', 'ankleL', 'ankleR'], v = new THREE.Vector3(), w = new THREE.Vector3();
const T = { pose: (hold, secs = 2) => { const mm = new P.HumanModel(woman); for (let i = 0; i < secs * 30; i++) { mm.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, {}); mm.holdPlace(hold, 1 / 30); }
  return { gx: mm.group.rotation.x, gz: mm.group.rotation.z, lie: mm.cur.lie || 0 }; } };
const out = { registered: PO.registeredPoses(), poses: {} };
for (const k of out.registered) {
  if (CFG.only && !CFG.only.includes(k)) continue;
  const r = out.poses[k] = { n: 0, bad: [], sag: [], sets: 0, checks: null, agree: [0, ''], errs: [] }, def = PO.poseDef(k), g = {};
  try {
    const sets = [{}];
    for (const row of Array.isArray(def.gallery) ? def.gallery : []) { const c = Object.assign({}, row.hold || {}); for (const x of ['m', 'sg', 'sa', 'ey', 'k']) delete c[x];
      if (!sets.some((x) => JSON.stringify(x) === JSON.stringify(c))) sets.push(c); }
    r.sets = sets.length;
    for (const h of HEIGHTS) {
      const m = new P.HumanModel(at(h));
      for (const cb of sets) for (const s of [0, 1]) for (const mode of modes) for (const sg of [0, 1]) for (const sa of [0, 1]) for (const t of WHEN) for (const kick of [null].concat(PO.KICKS)) for (const ka of kick ? AGES : [-1]) {
        if (s && !CFG.full && kick) continue;
        m.t = t;
        const hold = Object.assign({}, cb, { k, m: mode, sg, sa, s, kick, ka }), p = base(), o = PO.holdPose(m, p, null, hold, 1 / 30), hips = o.hipsY;
        PO.holdGroupMath(m, hold, g);
        r.n++;
        const lying = PO.holdLying(hold), why = outside(p, o, g, lying, !!def.curl || lying);
        if (m.poseBroken) why.push('it threw or wrote NaN');
        if (why.length && r.bad.length < 6) r.bad.push([h, mode, 'sg ' + sg, 'sa ' + sa, 't ' + t, kick ? kick + ' ' + ka : '', JSON.stringify(cb), why.join(' + ')].join(' | '));
        if (kick === 'jolt') {
          const q = base(), o2 = PO.holdPose(m, q, null, Object.assign({}, hold, { kick: null, ka: -1 }), 1 / 30);
          if ((Math.max(q.knL - p.knL, q.knR - p.knR) > 0.01 || (p.headX || 0) - (q.headX || 0) > 0.01 || o2.hipsY - hips > 0.01) && r.sag.length < 4) r.sag.push([h, mode, 't ' + t, 'age ' + ka].join(' | '));
        }
      }
    }
    if (typeof def.checks === 'function') { try { r.checks = def.checks(T); } catch (e) { r.checks = [[false, 'checks(T) threw: ' + (e && e.message)]]; } }
    for (const mode of CFG.full ? ['endure', 'watch', 'doze', 'despair', 'listen'] : ['endure', 'despair']) for (const h of [1.52, 1.86]) for (const cb of sets) {
      const app = Object.assign(at(h), { seed: 4242 }), hold = Object.assign({ k, m: mode, sg: 0, sa: 0, ey: NaN, at: [0, 60, 0], f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, cb);
      const m = new P.HumanModel(app), obj = new THREE.Group(); obj.add(m.group); obj.position.set(3.5, 60, -2.5); obj.rotation.y = 0.7;
      const F = new SI.Figure(); F.reset(SI.lookOfApp(app, null), 0); obj.updateMatrixWorld(true); F.world.copy(obj.matrixWorld);
      m.t = 0; F.M.t = 0;
      for (let i = 0; i < 100; i++) {
        m.holdPlace(hold, 1 / 40); m.update(1 / 40, { anim: 'idle', pose: 'hold', hold }, {}); F.pose(hold, 1 / 40);
        if (i < 90) continue;
        obj.updateMatrixWorld(true);
        for (const j of J12) { m.j[j].getWorldPosition(v); F.point(j, 0, 0, 0, w); const d = v.distanceTo(w); if (d > r.agree[0]) r.agree = [d, [mode, h, j, JSON.stringify(cb)].join(' ')]; }
      }
    }
  } catch (e) { r.errs.push(String(e.stack || e).slice(0, 600)); }
}
out.errors = PO.POSE_ERRORS.slice();
console.log(JSON.stringify(out));
"""

'''
def cut(t, a, b): i = t.index(a); return t[i:t.index(b, i)]

# ---- the fit: the devkit's two scripts, one process a kind, its seats in turn
dev = dev[dev.index("export const CFG"):]
dev = dev.replace("export const slot = CFG.slot | 0, demo", "const slot = 0, demo")
dev = dev.replace("const occ = M.seats.map((_, s) => (CFG.all ? s < (CFG.occ || 99) : s === slot) ? 'w' + s : null);\n", "const occ = M.seats.map(() => null);\n")
dev = dev.replace("no kind ' + KEY + ' in devices.js: is it in its aggregator (kinds_*.js)?'", "no kind ' + KEY + ' in devices.js'")
dev = dev.replace("process.exit(0); }", "process.exit(0); }\nif (M.stub) { console.log(JSON.stringify({ stub: true })); process.exit(0); }", 1)
dev = re.sub(r"^export (const|function|async)", r"\1", dev, flags=re.M)
dev = dev[:dev.index("const shown = ")]
fit = fit[fit.index("// ---- the machine's surface"):]
# the seats' part becomes a loop
head = "const yaw0 = D.seatOf(dev, slot, seatW), seat0 = D._toLocal(dev, seatW, new THREE.Vector3());\n"
assert head in fit
fit = fit.replace(head, "const seat0 = new THREE.Vector3();\n")
i = fit.index("// ---- three heights, four builds")
tail = fit[i:]; fit = fit[:i]
j = tail.index("const flat = (map)")
body = tail[tail.index("\n") + 1:j]
body = body.replace("const MODES = CFG.modes.map((m) => (Array.isArray(m) ? m : [m, 0, 0])), hits = new Map(), cloth = new Map(), rest = [];\n", "const MODES = CFG.modes, hits = new Map(), cloth = new Map(), rest = [];\n")
k0 = body.index("const T = {}, tick"); k1 = body.index("\n", k0) + 1
body = body[:k0] + body[k1:]
body = body.replace("let t0 = performance.now();\n", "").replace(" tick('lay', t0); t0 = performance.now();", "").replace("      tick('test', t0);\n", "")
body = re.sub(r"      let t0[^\n]*\n", "", body)
body = body.replace("for (const look in LOOKS) {", "for (const look of CFG.looks) {").replace("if (i < 20 || i % 4) return;", "if (i < 20 || i % CFG.every) return;")
body = body.replace("run(mode, sg, sa, 44,", "run(mode, sg, sa, 41,").replace("look === 'slim') {", "look === CFG.looks[0]) {")
a = body.index("      // what she rests on, calm"); b = body.index("        rest.push(r);\n      }\n", a) + len("        rest.push(r);\n      }\n")
body = body[:a] + body[b:]
body = body.replace(", rest = [];", ";")
assert not re.findall(r"\b(?:tick|t0|rest)\b", body), re.findall(r".*\b(?:tick|t0|rest)\b.*", body)
body = "\n".join("  " + l if l else l for l in body.split("\n"))
fitjs = dev + fit + """// ---- each seat in turn: the heights, the builds and outfits, her modes, both shown states
const flat = (map) => [...map].map(([k, v]) => [k, v]).sort((a, b) => b[1].v - a[1].v || b[1].n - a[1].n);
out.seats = [];
for (let slot = 0; slot < M.seats.length; slot++) {
  for (const e of game.entities.map.values()) { game.scene.remove(e.obj); if (e.model && e.model.dispose) e.model.dispose(); }
  game.entities.map.clear();
  dev.occ = M.seats.map((_, s) => (s === slot ? 'w' + s : null));
  D.seatOf(dev, slot, seatW); D._toLocal(dev, seatW, seat0);
""" + body.rstrip() + """
  out.seats.push({ hits: flat(hits), cloth: flat(cloth).sort((a, b) => b[1].n - a[1].n), moments, points: G0 ? G0.who.length : 0, seat: [seat0.x, seat0.y, seat0.z] });
}
out.errors.push(...D._errs.keys());
console.log(JSON.stringify(out));
"""
FIT = r'''# ---------------------------------------------------------------------------------------------- the machine and her body
# No solid part of a machine inside her body or through her skirt, over every kind and every seat of it: the real device
# (devices.js) round real women (person.js, two or three heights, long hair and a broad build, a long skirt, a dress), calm
# and struggling, in both of the kind's demo states, with a jolt: every solid surface (static parts, moving ones, instances,
# SKIN pieces) as points 8-12 mm apart against every box of her body and the walls of her skirts.
# An attachment (vis.att) touches her on purpose and is not judged; a movement made only in a shader is not seen.
FIT_JS = r"""
''' + fitjs + '''"""

'''
CH = r'''
def pose_names(keys):
    """The hold kinds a kind's own pose module registers (pose_<key>.js; two in one module: the arbour's healer)."""
    out = []
    for k in keys:
        path = os.path.join(ROOT, "web", "js", "hollow", "pose_%s.js" % k)
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                out += re.findall(r"registerPose\('([a-z_]+)'", f.read())
    return out


def poses_run(node, tmp, keys):
    """POSES_JS over the registered poses (those of `keys` alone, the whole sweep): three processes side by side."""
    hol = os.path.join(ROOT, "web", "js", "hollow")
    names = pose_names(keys or sorted(n[5:-3] for n in os.listdir(hol) if n.startswith("pose_") and n.endswith(".js")))
    outside = REGISTRY_JS[REGISTRY_JS.index("const woman = "):REGISTRY_JS.index("// a pose's sweep:")]
    cfg = {"full": bool(keys), "clothes": clothes_templates()}
    js = POSES_JS.replace("/*OUTSIDE*/", outside)
    parts = [names[i::3] for i in range(3) if names[i::3]] or [[]]
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(lambda ip: node_run(node, tmp, "poses_run%d.mjs" % ip[0], js.replace("/*CFG*/{}", json.dumps(dict(cfg, only=ip[1])))), enumerate(parts)))
    if not all(res):
        return None
    out = res[0]
    for r in res[1:]:
        out["poses"].update(r["poses"])
        out["errors"] += [e for e in r["errors"] if e not in out["errors"]]
    out["wanted"] = names
    return out


def poses_checks(res):
    if not res:
        return                                   # (node_run said why)
    P = res["poses"]
    lost = [n for n in res["wanted"] if n not in P]
    check(not lost and not res["errors"] and not any(r["errs"] for r in P.values()), "every kind's pose module registers what it means to and none breaks (%d "
          "poses; %s)" % (len(P), lost or res["errors"][:3] or [r["errs"][0] for r in P.values() if r["errs"]][:2] or "none refused"))
    if not P:
        print("     (no kind's pose module registers a pose on this tree yet: nothing more to judge)")
        return
    for k, r in sorted(P.items()):
        check(r["n"] > 5000 and not r["bad"], "G9: %s stays inside the neutral envelope (%d targets, %d sets of extras, 1.50, 1.67 and 1.92 m)%s"
              % (k, r["n"], r["sets"], "".join("\n       " + b for b in r["bad"])))
        if r["sag"]:
            check(False, "%s: the jolt is a flinch, never a sag (%s)" % (k, r["sag"]))
        check(bool(r["checks"]), "%s brings its own checks (%d)" % (k, len(r["checks"] or [])))
        for ok, what in r["checks"] or []:
            check(ok, "%s, its own: %s" % (k, what))
        check(r["agree"][0] <= 0.02, "%s: the crowd's figure within 2 cm of the live woman (worst %.1f mm %s)" % (k, r["agree"][0] * 1000, r["agree"][1]))


# how deep a part may go, by what it meets (m): a pad gives 2 cm; her thighs sink about 4 cm into a pad whose top is the
# seat's height (poses.js seat()) and one foot rail serves soles of every length (5.5 cm); hair gives way to a rest; a hand
# (a box 0.16-0.2 m thick) closes round a bar
FIT_PAD, FIT_REST, FIT_LIMIT = 0.02, 0.055, {"hand (holds on)": 0.1, "hair": 0.1}


# v1 machines drawn before this rule was a check: {kind: why it is judged apart} (their findings are printed)
FIT_KNOWN = {}


def fit_limit(k):
    return FIT_LIMIT.get(k.split(" | ")[-1], FIT_REST if k.endswith(" on)") else FIT_PAD)


def fit_faults(seat):
    """What a seat's run found against the rule: [text, ...]."""
    bad = ["%s %.1f cm at (%.2f, %.2f, %.2f) (%.2f m, %s, %s)" % ((k, v["v"] * 100) + tuple(v["at"]) + tuple(v["where"]))
           for k, v in seat["hits"] if not k.startswith("att:") and v["v"] > fit_limit(k)]
    # (cloth: more than a stray point - about 4 cm2 of one part standing in one wall of a skirt at a time)
    bad += ["through her skirt: %s, e.g. at (%.2f, %.2f, %.2f) (%.2f m, %s, %s)" % ((k,) + tuple(v["at"]) + tuple(v["where"]))
            for k, v in seat["cloth"] if v["n"] > 6 * seat["moments"] / 12]
    return bad


def fit_modules(tmp):
    """The modules again, with her boxes and her skirts' rings kept on her geometry (person.js itself does not need them)."""
    copy_modules(tmp)
    path = os.path.join(tmp, "person.mjs")
    with open(path, encoding="utf-8") as f:
        src = f.read()
    for a, b in (("  box(c, s, F, opts = {}) {", "  box(c, s, F, opts = {}) {\n    (this.boxes || (this.boxes = [])).push({ c: c.slice(), s: s.slice(), rot: opts.rot ? opts.rot.slice() : null });"),
                 ("    g.computeBoundingSphere();\n    return g;", "    g.computeBoundingSphere(); g.userData.boxes = this.boxes;\n    return g;"),
                 ("    const P = this.pos, N = this.nor;\n", "    const P = this.pos, N = this.nor; this.rings = rings;\n")):
        if a not in src:
            check(False, "person.js still builds her of boxes and rings as the fit reads them (%r not found)" % a.strip()[:60])
        src = src.replace(a, b, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(src)


def fit_run(node, keys):
    """{kind: FIT_JS's result} for `keys` (the whole sweep) or for every kind that holds someone (a thinned one)."""
    tmp = tempfile.mkdtemp(prefix="hollow_people_fit_")
    try:
        fit_modules(tmp)
        full = bool(keys)
        if not keys:
            keys = node_run(node, tmp, "fit_kinds.mjs", PAGE_STUB + "const D = await import('./hollow/devices.mjs');\n"
                            "console.log(JSON.stringify(D.DEVICE_KINDS.filter((k) => D.kindMeta(k).seats.length)));") or []
        cfg = {"clothes": clothes_templates(), "every": 4 if full else 20, "heights": [1.5, 1.67, 1.92] if full else [1.5, 1.92],
               "looks": ["slim", "broad and long-haired", "long skirt", "dress"] if full else ["broad and long-haired", "long skirt"],
               "modes": [["endure", 0, 0], ["struggle", 1, 0]] + ([["panic", 1, 0], ["despair", 0, 1]] if full else [])}
        with ThreadPoolExecutor(3) as ex:
            return dict(zip(keys, ex.map(lambda k: node_run(node, tmp, "fit_%s.mjs" % k, FIT_JS.replace("/*CFG*/{}", json.dumps(dict(cfg, key=k)))), keys)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def fit_checks(res):
    stubs = sorted(k for k, r in res.items() if r and r.get("stub"))
    for k, r in res.items():
        if not r or r.get("stub"):
            continue
        if r.get("err"):
            check(False, "the fit of %s ran (%s)" % (k, r["err"]))
            continue
        bad = [(s, fit_faults(seat)) for s, seat in enumerate(r["seats"])]
        n = sum(seat["points"] for seat in r["seats"])
        known = FIT_KNOWN.get(k)
        if known:
            print("     %s: known (%s): %s" % (k, known, "; ".join("seat %d: %s" % (s, len(b)) for s, b in bad if b) or "nothing found any more: take it off FIT_KNOWN"))
            continue
        check(not r["errors"] and n > 0 and not any(b for _, b in bad), "nothing of %s inside her body or through her skirt, at every seat (%d; %d points of it within "
              "her reach)%s%s" % (k, len(bad), n, "".join("\n       seat %d: %s" % (s, x) for s, b in bad for x in b[:5]), " " + str(r["errors"][:2]) if r["errors"] else ""))
    if stubs:
        print("     (still a client stub, nothing to fit: %s)" % ", ".join(stubs))


def one_kind(node, keys):
    """--kind: the poses and the fit of these kinds alone, the whole sweep of both (no browser)."""
    tmp = tempfile.mkdtemp(prefix="hollow_people_")
    try:
        copy_modules(tmp)
        poses_checks(poses_run(node, tmp, keys))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    fit_checks(fit_run(node, keys))

'''
s = s.replace("\ndef main():\n", POSES.replace("\\\\", "\\") + FIT + CH + "\ndef main():\n", 1)
s = s.replace("import time\nfrom http.server", "import time\nfrom concurrent.futures import ThreadPoolExecutor\nfrom http.server", 1)
s = s.replace('''        print("skipped: Node.js is not installed")
        return 0
    tmp = tempfile.mkdtemp(prefix="hollow_people_")
''', '''        print("skipped: Node.js is not installed")
        return 0
    keys = kinds_asked()
    if keys:
        one_kind(node, keys)
        print("\\n%d failure(s)  (%.0f s; --kind: the poses and the fit alone)" % (len(FAILS), time.time() - t0))
        return 1 if FAILS else 0
    tmp = tempfile.mkdtemp(prefix="hollow_people_")
''', 1)
s = s.replace('''        coc = node_run(node, tmp, "cocoon_run.mjs"''', '''        poses = poses_run(node, tmp, None)
        coc = node_run(node, tmp, "cocoon_run.mjs"''', 1)
s = s.replace("    agree_checks(agree)\n    cocoon", "    agree_checks(agree)\n    poses_checks(poses)\n    fit_checks(fit_run(node, None))\n    cocoon", 1)
open(T, "w").write(s)
