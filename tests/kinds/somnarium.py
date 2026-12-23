"""Somnarium (WP-D2.2): what is the Somnarium's alone - sleep as a closed form, what a night gives back, a bad dream going down
the row, the shift clock, its bell and its cutting (docs/hollow-kinds/somnarium.md)."""
import json
import math
import os
import random
import re
import shutil
import subprocess
import tempfile

GH = 50.0


def _asleep(bed, her, sl):
    r = bed.k.rec(bed.dev, her.slot, her.nid)
    r.update(sl=sl, aw=0.0, wk=None)
    return r


def _calm(bed, her, t):
    her.set(fear=0.0, anxiety=0.0)


def _deep_dream(fear):
    def go(bed, her, t):
        her.set(fear=fear, anxiety=0.0)
        if t == 0:
            _asleep(bed, her, 63.0)                      # (a second or two before the first dream)
    return go


def _worried(bed, her, t):
    her.set(fear=0.8, anxiety=1.0)
    bed.k.rec(bed.dev, her.slot, her.nid).update(sl=0.0, aw=12.0, wk=None)


def _woken(bed, her, t):
    her.set(fear=0.0, anxiety=0.0)
    if t == 0:
        _asleep(bed, her, 40.0)["wk"] = round(bed.now, 2)


def _stirred(bed, her, t):
    her.ah["stir"] = True


def _roster(nid, n):
    """The roster that puts her to bed in shift n: alloc.rosters beds group (n - 1) % 3, who worked the shift before."""
    return {"galley": [[nid] if i == (n - 1) % 3 else [] for i in range(3)]}


def _bell(bed, her, t):
    from sentient.hollow import alloc as A
    n = A.shift_n(bed.now)                               # (the bell of shift n just now: she slept through shift n - 1)
    bed.eco["shift"].update(cut=False, roster=_roster(her.nid, n - 1))
    if t == 0:
        her.ah["sn"] = n - 1


def _phrase(bed, her, t):
    her.ah["phrase_ev"] = "name"


REACH = {"phrase": _phrase, "woken": _woken, "shift": _bell, "dreaming": _deep_dream(0.0), "nightmare": _deep_dream(0.9), "stirred": _stirred,
         "lie_awake": _worried, "dream": _deep_dream(0.0), "sleep": _calm, "drift": _calm, "wake": _woken}



def _snap(ctx, now, people, devices, **kw):
    """The Cantor's view (alloc.py's snapshot): the 47 kinds' model, with this kind's own row in it."""
    from sentient.hollow import kindspec as K
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(root, "data", "registry47_model.json"), encoding="utf-8") as f:
        kinds = json.load(f)["kinds"]
    kinds["somnarium"] = dict(kinds["somnarium"], **{k: K.field("somnarium", k, 2) for k in kinds["somnarium"]
                                                     if k in K.spec("somnarium")})
    s = {"now": now, "doctrine": "labor", "size": "medium", "kinds": kinds, "cands": people, "devices": devices,
         "movers": {"world": 20, "calls": 6, "bg": 6}, "levels": {"line": {"sap": 0.0}, "alarm": 0.0}}
    s.update(kw)
    return s


def _woman(nid, now, **kw):
    c = {"nid": nid, "sex": "f", "age": 30.0, "alive": True, "med": {"strain": 0.1, "tone": 0.8, "bone": 1.0},
         "body": {"energy": 0.9, "hunger": 0.2, "thirst": 0.2, "temp": 37.0, "spo2": 98.0, "consciousness": 1.0, "hr": 72.0,
                  "nausea": 0.0, "hygiene": 0.9, "blood_loss": 0.0, "sys_bp": 118.0, "sedation": 0.0, "head_pain": 0.0},
         "mind": {"fear": 0.2}, "ah": None, "ledger": None, "notes": {}, "skills": {}, "town": "t1", "deck": 3, "hall": "rowing",
         "world": True, "call": False, "st": "hold", "kind": "shelfward", "dev": "shelf", "moved_t": now - 500.0, "held_h": 100.0}
    c.update(kw)
    return c


def _night(now, abed, roster, effort):
    """Eight hours over one row, a quarter of an hour at a time: out by the row's own compiled exit, or called up by the
    kind's own `due` (a Keeper a quarter of an hour behind it) - and no other way.  -> who is still in a bed at the bell."""
    from sentient.hollow import alloc as A
    from sentient.hollow import dev_somnarium as S
    from sentient.hollow import kindspec as K
    rule, to, _ = K.field("somnarium", "exit", 2)[0]
    out_by = K.compile_rule(rule)
    k = 0.5 + 0.5 * effort
    hive, occ = {"eco": {"shift": {"cut": False, "roster": roster}}}, [c["nid"] for c in abed]
    dev = {"id": "som", "kind": "somnarium", "occ": occ, "proc": {}, "st": {}}
    of = {c["nid"]: c for c in abed}
    kind, called, ways = S.Somnarium(), {}, {"rule": 0, "called": 0}
    bell = A.shift_start(A.shift_n(now) + 1)
    for q in range(1, 32):
        t = now + q * GH / 4.0
        if t >= bell:
            break
        for i, nid in enumerate(list(occ)):
            if not nid:
                continue
            c = of[nid]
            c["med"]["strain"] = max(0.0, c["med"]["strain"] - 0.06 * k / 4.0)
            c["body"]["energy"] = min(1.0, c["body"]["energy"] + 0.3 * k / 4.0)
            if out_by({"med": c["med"], "body": c["body"], "ah": {"t": now}, "held_h": 500.0, "now": t}):
                occ[i] = None
                ways["rule"] += 1
            elif nid in called:
                occ[i] = None
                ways["called"] += 1
        for i in kind.due(hive, dev, t):
            called[occ[i]] = t
    for nid in of:
        of[nid].update(kind="shelfward", dev="shelf", st="hold") if nid not in occ else None
    return [nid for nid in occ if nid], ways, to


def _tide(ctx, shifts=6, movers=20, effort=1.0, strain=0.4):
    """Shift changes in a row over one galley, its three groups and their beds, each change's orders carried out: what the
    Cantor asks for is what stands at the next bell.  Eight hours at the oars, a night in a bed (_night)."""
    from sentient.hollow import alloc as A
    n0 = A.shift_n(400000.0)
    beds = [{"id": "som", "kind": "somnarium", "deck": 3, "hall": "rest", "slots": 4, "on": True}]
    devs = beds + [{"id": "gal", "kind": "galley", "deck": 3, "hall": "rowing", "slots": 8, "on": True},
                   {"id": "shelf", "kind": "shelfward", "deck": 3, "hall": "rest", "slots": 40, "on": True}]
    people = {"w%02d" % i: _woman("w%02d" % i, 400000.0) for i in range(30)}
    roster, rows = {}, []
    for step in range(shifts):
        now = A.shift_start(n0 + step) + 1.0
        n = A.shift_n(now)
        old = roster.get("galley") or [[], [], []]
        for nid, c in people.items():
            c.pop("roster", None), c.pop("group", None)
            for i, g in enumerate(old):
                if nid in g:
                    c.update(roster="galley", group="work" if i == n % 3 else "sleep" if i == (n - 1) % 3 else "off")
            c["moved_t"] = now - 400.0
        full = {d["id"]: sum(c["dev"] == d["id"] for c in people.values()) for d in devs}
        ds = [dict(d, free=d["slots"] - full[d["id"]]) for d in devs]
        s = _snap(ctx, now, list(people.values()), ds, shift={"n": n, "roster": roster},
                  movers={"world": movers, "calls": 0, "bg": 0})
        before = [nid for nid, c in people.items() if c["kind"] == "galley"]
        out = A.rosters(s, random.Random(step))
        for m in out["moves"]:
            c, dest = people[m.nid], m.dest
            hit = next(d for d in devs if d["id"] == dest or d["kind"] == m.kind)
            c.update(kind=hit["kind"], dev=dest if any(d["id"] == dest for d in devs) else hit["id"],
                     st="sess" if hit["kind"] == "galley" else "hold")
        roster = out["roster"]
        after = {nid: c["kind"] for nid, c in people.items()}
        abed = [c for c in people.values() if c["kind"] == "somnarium"]
        for c in people.values():                              # (eight hours on; those in the beds: _night)
            e, st = {"galley": (-0.6, strain), "somnarium": (0.0, 0.0)}.get(c["kind"], (0.2, -0.1))
            c["body"] = dict(c["body"], energy=min(1.0, max(0.0, c["body"]["energy"] + e)))
            c["med"] = dict(c["med"], strain=min(1.0, max(0.0, c["med"]["strain"] + st)))
        rows.append((out, before, after, _night(now, abed, roster, effort)))
    return rows


def _rosters(ctx):
    from sentient.hollow import alloc as A
    for kw, word in (({}, "six shift changes"), ({"movers": 0}, "six under load, no Keeper free"),
                     ({"effort": 0.0, "strain": 0.6}, "six under a dark canopy, spent")):
        rows = _tide(ctx, **kw)
        lost, twice, stray, slept = [], [], [], 0
        late, ways = [nid for r in rows for nid in r[3][0]], {k: sum(r[3][1][k] for r in rows) for k in ("rule", "called")}
        ctx.check(not late, "%s: every bed is empty when the bell rings (%d out by the row's exit, %d called up; late: %s)"
                  % (word, ways["rule"], ways["called"], late))
        ctx.check(ways["called"] > 0 or not kw.get("strain"), "%s: those not rested yet are called up (%d)" % (word, ways["called"]))
        for i, (out, before, after, _) in enumerate(rows):
            abed = [nid for nid in before if after[nid] == "somnarium"]
            slept += len(abed)
            lost += [nid for nid in before if after[nid] != "somnarium"]
            twice += [nid for nid in before if after[nid] == "galley"]
            stray += [nid for nid, k in after.items() if k == "somnarium" and nid not in before]
        ctx.check(slept > 0 and not lost, "%s: a bed for each of the %d who come off the oars (without one: %s)" % (word, slept, lost))
        ctx.check(not twice and not stray, "%s: nobody rows two shifts running, nobody else lies in the beds (%s, %s)" % (word, twice, stray))
        ctx.check("".join(r[0]["group"] for r in rows) in "ABCABCABC", "%s: the groups go round, %s" % (word, "".join(r[0]["group"] for r in rows)))
        work = [set(nid for nid, k in r[2].items() if k == "galley") for r in rows]
        if not kw.get("strain"):                                  # (the spent do not pass the oars' own gate again so soon)
            ctx.check(all(work) and work[0] & work[3] and not work[0] & work[1], "%s: the same people come back three shifts on (%d of %d)"
                      % (word, len(work[0] & work[3]), len(work[0])))
    # the clock cut: no rosters, the oars are filled by orders
    now = A.shift_start(A.shift_n(400000.0)) + 1.0
    gal = {"id": "gal", "kind": "galley", "deck": 3, "hall": "rowing", "slots": 8, "free": 8, "on": True}
    som = {"id": "som", "kind": "somnarium", "deck": 3, "hall": "rest", "slots": 4, "free": 4, "on": True}
    folk = [_woman("p%d" % i, now) for i in range(12)]
    need = {"sap": 1.0}
    kept = _snap(ctx, now, folk, [gal, som], shift={"n": A.shift_n(now), "cut": False}, needs=need)
    cut = dict(kept, shift={"n": A.shift_n(now), "cut": True})
    ctx.check(A.rosters(kept, random.Random(1))["moves"] and A.rosters(cut, random.Random(1))["cut"]
              and not A.rosters(cut, random.Random(1))["moves"], "with the clock cut nobody is called to a shift")
    ctx.check(any(m.kind == "galley" for m in A.allocate(cut, now, random.Random(1)))
              and not any(m.kind == "galley" for m in A.allocate(kept, now, random.Random(1))), "the oars are filled by single orders instead")
    # a woman who is rested and rows for nobody is not kept in a bed
    idle = _woman("idle", now, kind="somnarium", dev="som", st="hold", med={"strain": 0.05, "tone": 0.8, "bone": 1.0})
    tired = _woman("tired", now, kind="somnarium", dev="som", st="hold", med={"strain": 0.6, "tone": 0.8, "bone": 1.0})
    tired["body"] = dict(tired["body"], energy=0.3)
    shelf = {"id": "shelf", "kind": "shelfward", "deck": 3, "hall": "rest", "slots": 40, "free": 40, "on": True}
    mv = A.allocate(_snap(ctx, now, [idle, tired], [dict(som, free=2), shelf], needs={}), now, random.Random(1))
    ctx.check([m.nid for m in mv if m.kind != "somnarium"] == ["idle"], "a rested woman on no roster is moved out of the beds, a tired one is left (%s)"
              % [(m.nid, m.kind, m.why) for m in mv])
    # ... nor by the kinds a hive really has today: she goes to a holding place, never round the beds, never to work
    plan = A.plan_of(None)
    to = [t for _, t, _ in plan.kinds["somnarium"].exit_rules]
    ctx.check(all(t[0] in plan.holding or t[0] == "shelfward" for t in to) and not any(plan.kinds[k].work for t in to for k in t if k in plan.kinds),
              "her way out names holding kinds alone (%s)" % to)
    both = [dict(som, free=2), dict(som, id="som2", free=4), {"id": "b", "kind": "berth", "deck": 1, "hall": "pens", "slots": 1, "free": 1, "on": True}]
    for world in (True, False):
        s = _snap(ctx, now, [dict(idle, world=world, body=idle["body"] if world else None, ah={"t": now - 60.0} if world else None)], both, needs={})
        del s["kinds"]
        ctx.check([m.kind for m in A.allocate(s, now, random.Random(1))] == ["berth"], "with the kinds live today a rested woman %s the world goes to a berth" % ("in" if world else "out of"))


def world(ctx, w):
    from sentient.hollow import dev_somnarium as S
    st = w.dev["st"]
    ctx.check(len(st["stage"]) == 4 and 0.0 <= st["sh"] <= 1.0, "in the real hive the beds and the clock are read (%s, %.2f)" % (st["stage"], st["sh"]))
    ctx.check(set(st["stage"]) <= set("0123") and S.CYCLE_S > 0, "every bed says how deep she sleeps")


BROWSER = r"""
import * as THREE from 'three';
import { DEF, whisperTo } from './hollow/pose_somnarium.mjs';
import KIND from './hollow/kind_somnarium.mjs';
const out = {}, joints = {};
const J = (m, x = {}, em = null, hold = {}) => {
  const sum = { lids: 0, headY: 0, neckX: 0, elL: 0, elR: 0 }, s = em ? { em } : null, n = 200;                 // (the mean of 200 s)
  for (let t = 0; t < n; t++) {
  const p = {}, o = { lids: 1 };
  DEF.pose(p, o, Object.assign({ m: { a: 'model' }, s, hold: Object.assign({ m }, hold), md: { talk: m === 'talk' ? 1 : 0 }, t, ph: 0.7, sg: 0.03, sa: 0.2, slot: 0, side: -1 }, x));
  sum.lids += o.lids / n; for (const k of ['headY', 'neckX', 'elL', 'elR']) sum[k] += p[k] / n;
  }
  return sum;
};
out.pose = { doze: J('doze'), dream: J('dream'), watch: J('watch'), afraid: J('watch', {}, ['fear', 0.8]), sad: J('watch', {}, ['sadness', 0.8]), calm: J('calm'), talk: J('talk') };
out.talk = [0, 1, 2, 3].map((s) => J('talk', { slot: s, side: s % 2 ? 1 : -1 }).headY);
out.told = J('talk', {}, null, { nb: -1 }).headY;
// a device of its own, with a stand-in manager: what the clock's hand, the bands and the far light do
const mesh = (g) => new THREE.Mesh(g, new THREE.MeshBasicMaterial());
const inst = (g, m, dv, n) => { const q = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial(), n); q.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); return q; };
const D = { S: { g: {}, m: {} }, _nearGroup: () => new THREE.Group(), _inst: inst, _farGeo() {}, _mesh: mesh, _model: (e) => e.model };
const dev = { st: { stage: '2222', dim: 0, warm: 0.5, sh: 0.25, wake: 0, cut: 0 }, cfg: {}, pw: 1, pwK: 1, glowK: 1, ph: 0, seed: 3, look: null, u: { uTime: 0 }, occ: ['a', 'b', 'c', 'd'], slots: ['a', 'b', 'c', 'd'].map((id, i) => ({ id, model: { s: 0.0522, skirts: i === 1 ? [{}] : [] } })) };
const v = { grp: new THREE.Group(), att: new THREE.Group() };
KIND.build(D, dev, v); dev.vis = v;
const run = (s) => { for (let i = 0; i < s * 30; i++) KIND.frame(D, dev, v, { dt: 1 / 30, t: i / 30, full: true }); };
run(12);
const z0 = v.hand.rotation.z; out.hand = z0; out.arch = [v.bmat[5], v.bmat[21]];
run(80); out.quiet = v.hand.rotation.z - z0;                               // (the server silent for over a minute: the hand stays)
dev.st = { ...dev.st, cut: 1 }; run(2); out.cut = Math.cos(v.hand.rotation.z); out.moved = Math.abs(v.hand.rotation.z - z0);
const far = KIND.beacons[0][5];
const shine = (st, x) => far(Object.assign({}, dev, { st }, x));
out.far = { deep: shine({ stage: '2222' }), awake: shine({ stage: '0000' }), dim: shine({ stage: '2222', dim: 1 }), empty: shine({ stage: '----' }, { occ: [null, null, null, null] }), junk: shine({ stage: 7, dim: 'x' }, { occ: null }), none: shine(undefined, { occ: undefined }) };
// the four lights over a bed, and where the crown's threads end (tip: the lowest over the brow; light: r, g, b of its threads' mean)
const crown = (i) => { const q = [0, 0, 0]; let tip = 9, n = v.threads.count / 4; for (let k = 0; k < n; k++) { const j = i * n + k; tip = Math.min(tip, v.mat[j * 16 + 13]); for (let c = 0; c < 3; c++) q[c] += v.col[j * 3 + c] / n; } return { tip, r: q[0], g: q[1], b: q[2] }; };
const lay = (stage, wake, occ) => { dev.st = { stage, dim: 0, warm: 0.5, sh: 0.25, wake, cut: 0 }; dev.occ = occ; dev.slots = occ.map((id, i) => id && { id, model: { s: 0.0522, skirts: [] } }); };
const seen = (i, s) => { const m = { tip: 9, r: 0, g: 0, b: 0, lo: 9, hi: 0 }; for (let k = 0; k < s * 10; k++) { run(0.1); const c = crown(i); m.tip = Math.min(m.tip, c.tip); for (const x of 'rgb') m[x] += c[x] / (s * 10); m.lo = Math.min(m.lo, c.b); m.hi = Math.max(m.hi, c.b); } return m; };
lay('2010', 4, ['a', 'b', 'c', null]); run(25);
out.lights = [0, 1, 2, 3].map((i) => seen(i, 20)); out.blanket = [v.kmat[14], v.kmat[62]];
dev.slots = [null, null, null, null]; run(25); out.afar = crown(0).tip;    // (only figures lie there: the crowns stay down)
// a dream climbs from bed 1's sleeper, runs along the spine past the empty bed 2 and 3 to bed 4's, whose crown takes it up; the
// last one's runs into the floor
lay('3002', 0, ['a', null, null, 'd']); run(25);
const along = [], got = [];
for (let k = 0; k < 400; k++) { run(0.1); let best = 0, x = -1; for (let l = 0; l < v.run.length; l++) if ((l + 0.5) / v.run.length < v.way[3] - 0.02 && v.run[l] > best) { best = v.run[l]; x = l; } if (best > 0.3) along.push([k, x]); got.push(v.got[3]); }
let fwd = 0, back = 0; for (let k = 1; k < along.length; k++) if (along[k][0] === along[k - 1][0] + 1) { if (along[k][1] > along[k - 1][1]) fwd++; else if (along[k][1] < along[k - 1][1]) back++; }
out.pass = { fwd, back, got: Math.max(...got), low: Math.min(...got), skipped: Math.max(v.got[1], v.got[2]) };
let foot = 0; for (let k = 0; k < 400; k++) { run(0.1); foot = Math.max(foot, v.run[v.run.length - 1]); } out.foot = foot;
// the Looks' two: the threads' colour, their sway (metres a tip moves in 20 s)
const width = (sway) => { dev.cfg = { sway, canopy: '#ff8040' }; run(8); let lo = 9, hi = -9; for (let k = 0; k < 200; k++) { run(0.1); dev.ph += 0.05; const x = v.mat[12]; lo = Math.min(lo, x); hi = Math.max(hi, x); } return hi - lo; };
out.sway = [width(0), width(1)]; out.hue = v.fr.uColor.getHexString(); dev.cfg = {}; run(8); out.hue0 = v.fr.uColor.getHexString();
lay('0000', 0, [null, null, null, null]); run(40); out.still = Math.max(...v.run);
dev.st = { stage: '2222', dim: 0, warm: 0.5, sh: 0.25, wake: 0, cut: 0 }; lay('2222', 0, ['a', 'b', 'c', 'd']);
const hx = {}; dev.st = { stage: '0220' }; KIND.hx(D, dev, v, 3, hx); out.nb3 = hx.nb; dev.st = { stage: '0020' }; KIND.hx(D, dev, v, 0, hx); out.nb0 = hx.nb;
// the room of a sleeper's head, the tallest woman's: 0.86 m wide, from 0.27 m under the bed's surface to most of a metre over it: open sky
const parts = KIND.parts(1).base; let inside = 0, tris = 0;
for (const m in parts) for (const g of parts[m]) { const a = g.attributes.position; tris += (g.index ? g.index.count : a.count) / 3; for (let i = 0; i < a.count; i++) for (let b = 0; b < 4; b++) if (Math.abs(a.getX(i) + 2 * b) < 0.4 && a.getZ(i) > -0.12 && a.getZ(i) < 0.42 && a.getY(i) > 0.35 && a.getY(i) < 1.6) { inside++; if (inside % 6 === 1) out.pt = [m, a.getX(i), a.getY(i), a.getZ(i)]; } }
out.inside = inside; out.tris = tris;
console.log(JSON.stringify(out));
"""


def _browser(ctx):
    """The model and the pose, run in Node: every state of sleep has a body, the clock's hand drops when the server says it
    is cut (and only then), the far light follows the sleepers, no part of a bed stands where a head lies."""
    node = shutil.which("node")
    if not node:
        return
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "web")
    tmp = tempfile.mkdtemp(prefix="hollow_somnarium_")
    try:
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, sub), exist_ok=True)
            for fn in os.listdir(os.path.join(root, "js", sub)):
                if fn.endswith(".js"):
                    with open(os.path.join(root, "js", sub, fn), encoding="utf-8") as f:
                        text = f.read()
                    if fn == "pose_somnarium.js":
                        text = text.replace("registerPose('somnarium', {", "export const DEF = ({")
                    text = re.sub(r"(from|import)\s+'((?:\.\.?/)+(?:hollow/)?[a-z_0-9]+)\.js'", r"\1 '\2.mjs'", text)
                    with open(os.path.join(tmp, sub, fn[:-3] + ".mjs"), "w", encoding="utf-8") as f:
                        f.write(text.replace("from 'three'", "from './three.mjs'" if not sub else "from '../three.mjs'"))
        shutil.copy(os.path.join(root, "lib", "three.module.min.js"), os.path.join(tmp, "three.mjs"))
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(BROWSER.replace("from 'three'", "from './three.mjs'"))
        r = subprocess.run([node, os.path.join(tmp, "run.mjs")], capture_output=True, text=True, timeout=120)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not ctx.check(r.returncode == 0, "the model and the pose run in Node (%s)" % r.stderr.strip()[-300:]) and r.returncode:
        return
    o = json.loads(r.stdout.strip().splitlines()[-1])
    p = o["pose"]
    far = [(a, b) for a in p for b in p if a < b and sum(abs(p[a][j] - p[b][j]) for j in p[a]) < 0.2]
    ctx.check(not far, "asleep, dreaming, awake, afraid, sad, waking and whispering are seven different bodies (alike: %s)" % far)
    ctx.check(max(p["doze"]["lids"], p["dream"]["lids"]) < 0.01 and p["watch"]["lids"] > 0.99, "her eyes are shut asleep and open awake")
    ctx.check(p["calm"]["neckX"] < 0 < p["doze"]["neckX"], "waking, her head comes up (lying, less than nought lifts it: %.2f)" % p["calm"]["neckX"])
    t = o["talk"]
    ctx.check(t[0] > 0.3 and t[1] < -0.3 and t[2] > 0.3 and t[3] < -0.3 and o["told"] < -0.3,
              "the beds 1 and 2, 3 and 4 whisper to each other, and to whom she is told (%s, %.2f)" % (["%.2f" % x for x in t], o["told"]))
    ctx.check(o["nb0"] == 1 and o["nb3"] == 0, "the model tells her which neighbour is awake (%s, %s)" % (o["nb0"], o["nb3"]))
    ctx.check(abs(o["quiet"]) < 0.02, "the hand waits while the server is silent (%.3f)" % o["quiet"])
    ctx.check(o["cut"] < -0.95 and o["moved"] > 0.5, "cut, it hangs dead within two seconds (%.2f)" % o["cut"])
    ctx.check(o["arch"][1] > o["arch"][0] + 0.1, "the band stands higher over a skirt (%.2f, %.2f)" % tuple(o["arch"]))
    f = o["far"]
    ctx.check(f["deep"] > 0.9 and f["deep"] > 2 * f["awake"] > 2 * f["empty"] > 0 and f["dim"] < 0.4 * f["deep"] and 0 <= f["junk"] < 0.2 and 0 <= f["none"] < 0.2,
              "from afar the row shines as its sleepers sleep (%s)" % {k: round(x, 2) for k, x in f.items()})
    L, brow = o["lights"], 0.95                              # (the highest a brow comes, asleep or raised)
    ctx.check(min(x["tip"] for x in L[:3]) > brow + 0.24 and L[0]["tip"] < brow + 0.32,
              "a crown ends a quarter of a metre over her brow and never nearer (%s)" % ["%.2f" % x["tip"] for x in L])
    ctx.check(L[0]["b"] > 1.6 * L[1]["b"] > 0 and L[1]["b"] > 2 * L[3]["b"] and L[2]["r"] > 1.8 * L[2]["b"] and L[0]["r"] < 1.1 * L[0]["b"],
              "asleep, awake, being woken and empty are four lights (%s)" % [[round(x[c], 2) for c in "rgb"] for x in L])
    ctx.check(min(L[2]["tip"], L[3]["tip"]) > L[1]["tip"] + 0.3, "her crown is drawn up when she is woken, and over an empty bed")
    ctx.check(o["blanket"][0] < -1.9 and o["blanket"][1] > -1.6, "an empty bed has its blanket folded on the pad, a sleeper's is past her feet (%s)" % o["blanket"])
    ctx.check(o["afar"] < brow + 0.32, "the crown stays down over one who is seen from afar only (%.2f)" % o["afar"])
    q = o["pass"]
    ctx.check(q["fwd"] > 10 and q["back"] == 0 and q["got"] > 0.2 and q["low"] < 0.1 and q["skipped"] < 0.05,
              "a dream runs along the spine one way, past the empty beds, and the next sleeper's crown takes it up (%s)" % q)
    ctx.check(o["hue"] == "ff8040" and o["hue0"] == "a8c8ff" and o["sway"][0] < 1e-6 and o["sway"][1] > 0.05,
              "Looks: the threads take their colour, and sway as far as they are set to (%s, %s)" % (o["hue"], o["sway"]))
    ctx.check(o["foot"] > 0.2 and o["still"] < 1e-3, "the last sleeper's runs into the floor; with nobody there nothing runs (%.2f, %.4f)" % (o["foot"], o["still"]))
    ctx.check(o["inside"] == 0, "no part of a bed stands where the tallest woman's head lies, nor over it (%d points, e.g. %s; %d triangles)" % (o["inside"], o.get("pt"), o["tris"]))


def _woke(bed):
    """What the device's log says of the bell."""
    return [e["text"] for e in getattr(bed.D, "logs", {}).get(bed.dev["id"]) or () if "Shift" in e["text"]]


def _shift_change(ctx):
    """The change of shifts as the roster really turns: she who came off the last shift sleeps through this one, and the
    next bell is hers (alloc.rosters' groups, not a scene's)."""
    from sentient.hollow import alloc as A
    from sentient.hollow import dev_somnarium as S

    def night(**kw):
        bed = ctx.bed(others=("berth",), **kw)
        her = bed.put("rested")
        n = A.shift_n(bed.now)
        bed.eco["shift"].update(cut=False, n=n, roster=_roster(her.nid, n))
        _calm(bed, her, 0)
        bed.run(2)
        _asleep(bed, her, 40.0)
        return bed, her, A.shift_start(n + 1)

    bed, her, bell = night()
    bed.now < bell - S.DUE_S - 20 and bed.run(5)
    if bell - bed.now > S.DUE_S + 10:
        ctx.check(bed.dev["proc"]["due"] == 0, "nobody calls a woman up in the middle of her night")
    bed.run(max(1.0, bell - bed.now - S.DUE_S + 15.0))
    _asleep(bed, her, 40.0)
    bed.run(1)
    ctx.check(bed.dev["proc"]["due"] == 1 << her.slot, "near the bell her bed is due (%s)" % bed.dev["proc"]["due"])
    ok = bed.do("wake")
    od = [o for o in bed.hive.get("orders") or () if o.get("id") == her.nid]
    ctx.check(ok and bed.k.look(bed.dev, her.slot)["wk"] is not None and bed.dev["proc"]["due"] == 0, "a Keeper wakes her, and it is done")
    ctx.check(len(od) == 1 and od[0]["prio"] == 2 and "berth" in od[0]["to"], "and she is to be led off to a holding place (%s)" % od)
    bed.run(25)
    ctx.check("woken" in her.events, "she is woken gently (%s)" % sorted(set(her.events)))

    bed, her, bell = night()                                # (no Keeper comes: the bell itself)
    bed.run(max(1.0, bell - bed.now - 8.0))
    _asleep(bed, her, 40.0)
    bed.run(12)
    log, letter = _woke(bed), "ABC"[S.group_of(bed.hive, her.nid)]
    ctx.check("shift" in her.events and log == ["Shift %s woke" % letter], "uncalled, the bell wakes her, and the log says whom (%s)" % log)

    bed = ctx.bed()                                         # (a woman on no roster sleeps through it)
    her = bed.put("rested")
    bell = A.shift_start(A.shift_n(bed.now) + 1)
    _calm(bed, her, 0)
    bed.run(max(1.0, bell - bed.now - 8.0))
    _asleep(bed, her, 40.0)
    bed.run(12)
    ctx.check("shift" not in her.events and not _woke(bed)
              and bed.k.look(bed.dev, her.slot)["wk"] is None, "the bell is not for her, and the log does not say that anybody woke")


def _led_out(ctx):
    """Nobody on no roster is kept: rested, she is led to a holding place - when there is one, and not before; a tired one
    sleeps on.  Then five days of a hive of the kinds alive today under the real Cantor, whoever it sends into the beds."""
    import random as R
    import hollowstand as HS
    from sentient.hollow import dev_somnarium as S
    for room in (True, False):
        bed = ctx.bed(others=("berth",) if room else ())
        her, *tired = [bed.put("rested", slot=i, energy=e, strain=st) for i, (e, st) in enumerate(((0.95, 0.05), (0.3, 0.05), (0.95, 0.5)))]
        bed.eco["shift"].update(cut=False, roster={})
        for h in (her, *tired):
            _calm(bed, h, 0)
            _asleep(bed, h, 40.0)
        bed.run(2)
        ctx.check(bed.dev["proc"]["due"] == (1 if room else 0), "a rested woman on no roster is %s, the tired and the aching beside her left asleep (%s)"
                  % ("to be led out" if room else "not woken for nothing while every other place is taken", bed.dev["proc"]["due"]))
        if room:
            ok = bed.do("wake")
            od = [(o["id"], o["why"]) for o in bed.hive.get("orders") or ()]
            ctx.check(ok and od == [(her.nid, "rested")], "a Keeper wakes her and is to lead her off, her alone (%s)" % od)
            bed.run(3)
            ctx.check(bed.dev["proc"]["due"] == 0, "and is told so once")
    dice, keep = R.getstate(), S.has_caste
    S.has_caste = lambda H, hive, caste: True                    # (Keepers stand in this hive)
    try:
        R.seed(1)
        H = HS.stand_h()
        hive = HS.v2_hive(H, HS.load_plan())
        HS.fill(H, hive, 40, seed=1)
        rows = [d for d in hive["devices"].values() if d["kind"] == "somnarium"]
        since, stays, full = {}, [], {}
        for _ in range(600):
            HS.run(H, hive, 10.0, dt=10.0)
            now = H.now()
            room = any(S.Somnarium().homes(hive, d) for d in rows)
            here = {x for d in rows for x in d["occ"] if x}
            for x in here:
                since.setdefault(x, now)
                if not room:
                    full[x] = full.get(x, 0.0) + 10.0            # (nowhere to lead her: not the ward's to answer for)
            for x in [x for x in since if x not in here]:
                stays.append((round((now - since.pop(x) - full.pop(x, 0.0)) / GH, 1), S.group_of(hive, x)))
        stays += [(round((now - t - full.get(x, 0.0)) / GH, 1), S.group_of(hive, x)) for x, t in since.items()]
    finally:
        S.has_caste = keep
        R.setstate(dice)
    idle = [t for t, g in stays if g is None]
    ctx.check(len(idle) >= 3 and max(idle) <= 10.0, "five days under the real Cantor: of %d women on no roster none lay there much past a night (%s h at most)"
              % (len(idle), max(idle or [0])))


def _nights(ctx):
    """However fast the clock runs, her nights do not wear her down, and her dreams do not crowd out what she remembers."""
    from sentient.hollow import dev_somnarium as S
    for scale, days in ((20, 2), (60, 4)):
        bed = ctx.bed()
        two = [bed.put("fresh", slot=i) for i in range(2)]
        fear = []
        for _ in range(days):
            bed.run(1200, scale=float(scale))
            fear.append(max(h.feel("fear") for h in two))
        real = 1200.0 * days / scale
        worst = max(sum(e == "nightmare" for e in h.events) for h in two)
        ctx.check(fear == sorted(fear, reverse=True) and fear[-1] < S.FEAR_DREAM and worst <= 1 + real / S.RT["nightmare"],
                  "%d days at %dx: a frightened woman grows calmer every day (fear %s), %d nightmares at most" % (days, scale, ["%.2f" % f for f in fear], worst))
        ctx.check(all(sum(e == "dreaming" for e in h.events) <= 1 + real / S.RT["dreaming"] for h in two), "and she does not speak of a dream more often than a listener could hear")
    # at the clock's own pace, where the listener's floor would let a hundred through: one bad dream a night, however frightened
    bed = ctx.bed()
    her = bed.put("rested")
    at = []
    for _ in range(300):                                         # (a day; her fear held up)
        her.set(fear=0.9, anxiety=0.0)
        was = len([e for e in her.events if e == "nightmare"])
        bed.run(4)
        if len([e for e in her.events if e == "nightmare"]) > was:
            at.append(bed.now)
    ctx.check(1 <= len(at) <= 3 and all(b - a >= S.NIGHT_S - 5 for a, b in zip(at, at[1:])),
              "a day of fear at 1x: one bad dream a night and no more (%d, at %s)" % (len(at), [round(t / GH, 1) for t in at]))
    bed = ctx.bed()
    her = bed.put("rested")
    for i in range(200):
        her.n.mind.remember(bed.now - 5000.0 + i, "talk", "a real thing %d" % i, None, None, 0.0, 0.25)
    for i, what in enumerate(("the old mill", "my sister's wedding", "the blue boat", "snow on the pass", "the dog coming home")):
        her.n.mind.remember(bed.now - 4000.0 + i, "event", what, None, None, 0.5, 0.5)
    old = {m["text"] for m in her.n.mind.memories if m["kind"] != "dream"}
    nights = [0]
    for k in range(6):                                           # (a shift, a night, at a time)
        bed.run(400 if k else 400 - bed.now % 400 - 1, scale=20.0)
        nights.append(len([m for m in her.n.mind.memories if m["kind"] == "dream"]))
    ctx.check(all(b - a <= 1 for a, b in zip(nights, nights[1:])), "a night leaves her one dream at most (%s)" % nights)
    dreams = [m["text"] for m in her.n.mind.memories if m["kind"] == "dream"]
    left = {m["text"] for m in her.n.mind.memories}
    ctx.check(1 < len(dreams) <= S.DREAMS and len(set(dreams)) == len(dreams), "two days of sleep leave her a few dreams, each of something else (%s)" % dreams)
    ctx.check(old <= left, "and not one of her own memories is gone (%d of %d)" % (len(old & left), len(old)))


def checks(ctx):
    from sentient.hollow import alloc as A
    from sentient.hollow import dev_somnarium as S

    # sleep is a function of the seconds slept: any split of the time gives the same night
    a, b = dict(S.FRESH), dict(S.FRESH)
    for i in range(1200):
        S.advance(a, 1.0, 5001.0 + i, 0.3)
    S.advance(b, 1200.0, 6200.0, 0.3)
    ctx.near("a day of one-second steps against one long step: seconds slept", a["sl"], b["sl"], rel=0.0, tol=1e-6)
    d0, d5 = S.parts_of(0), S.parts_of(5)
    ctx.check(d0[1] > d5[1] and d0[2] < d5[2] and all(abs(sum(S.parts_of(c)) - 1.0) < 1e-9 for c in range(12)),
              "deep sleep shrinks (%.2f to %.2f) and dreams lengthen (%.2f to %.2f) through the night" % (d0[1], d5[1], d0[2], d5[2]))

    # what an hour gives back
    bed = ctx.bed(mind=False)
    her = bed.put("rested", energy=0.2, strain=0.5)
    e0, s0, st0 = her.body.energy, her.med["strain"], 0.5
    her.n.mind.stress = st0
    bed.run(GH)
    ctx.near("energy net in an hour", her.body.energy - e0, 0.3, rel=0.05)
    ctx.near("strain in an hour", her.med["strain"] - s0, -0.06, rel=0.05)
    ctx.check(her.n.mind.stress <= st0 - 0.036, "stress falls by %.3f in an hour (0.04 and her own)" % (st0 - her.n.mind.stress))

    # lying awake: six tenths of it
    bed = ctx.bed(mind=False)
    her = bed.put("rested", energy=0.2)
    e0 = her.body.energy
    for _ in range(50):
        her.ah["m"] = "lie_awake"
        bed.run(1.0)
    ctx.near("energy in an hour lying awake", her.body.energy - e0 + S.LIVING, 0.345 * 0.6, rel=0.08)
    ctx.check(bed.dev["st"]["stage"][her.slot] == "0", "and her bed says awake (%s)" % bed.dev["st"]["stage"])

    # a bad dream goes down the row: the light sleeper stirs, the deep sleeper does not
    bed = ctx.bed()
    three = [bed.put("rested", slot=i) for i in range(3)]
    for h in three:
        h.set(fear=0.0, anxiety=0.0)
    _asleep(bed, three[0], 10.0)
    _asleep(bed, three[1], 63.0)
    _asleep(bed, three[2], 40.0)
    three[1].set(fear=0.95)
    for i in range(6):
        three[1].set(fear=0.95)
        bed.run(1.0)
    said = [set(h.events) for h in three]
    ctx.check("nightmare" in said[1], "a frightened woman's dream turns on her (%s)" % sorted(said[1]))
    ctx.check("stirred" in said[0] and "stirred" not in said[2], "the light sleeper beside her stirs, the deep one sleeps on (%s, %s)"
              % (sorted(said[0]), sorted(said[2])))

    # a hand on the rail keeps the next dream, and only the next, from turning
    bed = ctx.bed()
    her = bed.put("rested")
    _asleep(bed, her, 60.0)
    ctx.check(bed.act("hush", her.slot).ok, "a hand can be laid on the rail")
    for i in range(6):
        her.set(fear=0.95)
        bed.run(1.0)
    ctx.check("dreaming" in her.events and "nightmare" not in her.events, "a hand on the rail: she dreams well for all her fear (%s)" % sorted(set(her.events)))
    ctx.check(not bed.k.look(bed.dev, her.slot)["kept"], "and it is spent")

    # a voice reaches a woman lying awake: the row's own "phrase"
    bed = ctx.bed()
    her = bed.put("rested")
    her.set(trust=0.0)
    said = bed.act("speak", her.slot, "name")
    bed.run(2)
    ctx.check(said.ok and her.n.mind.emotions.get("trust", 0.0) > 0.02, "a kind voice in the dark is trusted a little (%.3f)" % her.n.mind.emotions.get("trust", 0.0))

    # waking her takes its twenty seconds, and the bands wait for it
    bed = ctx.bed()
    her = bed.put("rested")
    _asleep(bed, her, 40.0)
    ctx.check(not bed.act("free", her.slot).ok, "nobody lifts the bands off a sleeping woman")
    ok = bed.act("wake", her.slot).ok
    t0 = bed.now
    bed.run(60, step=None, until=lambda b: S.bed_stage(b.k.look(b.dev, her.slot), b.now) == 0)
    ctx.check(ok and 18.0 <= bed.now - t0 <= 24.0, "she wakes in %.0f clock seconds" % (bed.now - t0))
    ctx.check(bed.act("free", her.slot).ok, "and then she is let out")

    # the clock: it keeps the hive's shifts; cut, it stops and calls nobody; a Wright sets it going again
    bed = ctx.bed()
    her = bed.put("rested")
    bed.run(5)
    ctx.near("the clock shows the shift's phase", bed.dev["st"]["sh"], S.phase(bed.now), rel=0.0, tol=0.02)
    bed.eco["shift"]["roster"] = _roster(her.nid, A.shift_n(bed.now))
    cut = bed.act("cutclock")
    at = bed.dev["st"]["sh"]
    ctx.check(cut.ok and bed.eco["shift"]["cut"], "the shift clock can be cut (%s)" % cut.text)
    _asleep(bed, her, 40.0)
    bed.far(S.A.SHIFT_H * GH, steps=40)
    ctx.check(bed.dev["st"]["sh"] == at and "shift" not in her.events, "cut, it stands at %.2f a shift later and rings for nobody" % at)
    ctx.check(bed.dev["proc"]["due"] == 0 and bed.dev["st"]["cut"] == 1, "nobody is due to be called up, and the tile says it is cut")
    ctx.check(not bed.k.restart(bed.H, bed.hive, bed.dev, bed.H.s.player.id), "the player's hand does not restart it")
    ctx.check(bed.do("restart") and not bed.eco["shift"]["cut"], "a Wright's does")
    bed.run(2)
    ctx.near("it shows the hour again", bed.dev["st"]["sh"], S.phase(bed.now), rel=0.0, tol=0.02)

    ctx.check(bed.dev["st"]["cut"] == 0, "and the tile says so")

    _shift_change(ctx)
    _led_out(ctx)
    _nights(ctx)
    _rosters(ctx)
    _browser(ctx)

    # the beds: a woman lies on her own, two metres from the next, at any facing
    for f in range(4):
        p = [bed.k.body_at({"a": [10, 5, 10], "f": f, "kind": "somnarium"}, i) for i in range(4)]
        gap = [math.dist(p[i][0], p[i + 1][0]) for i in range(3)]
        ctx.check(all(abs(g - 2.0) < 1e-6 for g in gap), "facing %d: the beds are 2 m apart (%s)" % (f, [round(g, 3) for g in gap]))
    return ctx.results
