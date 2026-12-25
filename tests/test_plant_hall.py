"""What it is like to stand in the hall of a reclamation works: what lights it (web/js/android/plant/hall.js), and what in there answers to a hand (web/js/player.js).

    python3 tests/test_plant_hall.py            (about 10 s; needs Node.js)

  * the building as it is built, in four directions: every lamp hangs from something and in nothing, over the machine it is there for, and lights it; a deck throws its shadow;
    between the lamps it is dark; what is not the works (the public hall) is left as it is;
  * the red button: the lamps go out one after the other, from the mains on, whoever is under one starts, every third comes back red - and all of them when it goes on;
  * somebody carried out from under a lamp goes dark; the metal that was on its way down comes down;
  * the great works of a metropolis: lamps on each of its floors, and what is behind a floor is not drawn;
  * every block the server has an answer for - the button, a machine, a belt, a machine with a head in it, whatever its shape - is one the browser says it was touched.
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_androids_client as C  # noqa: E402  (a page without a browser)

FAILS = []


def check(ok, what):
    print(("  ok   " if ok else "  FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


HALL_JS = C.HEAD_JS + r"""
import { readFileSync } from 'node:fs';
const { PlantView } = await import(R + 'js/android/plant/view.js'), { HOT } = await import(R + 'js/android/mat.js'), IN = JSON.parse(readFileSync(process.argv[3], 'utf8')); const errs = new Set(); console.error = (...a) => errs.add(a.map((x) => (x && x.stack) || String(x)).join(' ').slice(0, 420)); console.warn = () => {};
THREE.Frustum.prototype.intersectsSphere = () => true; const all = [];
for (const w of IN.works) {
  const V = new Map(); for (const [x, y, z, id] of w.cells) V.set(x + ',' + y + ',' + z, id); const late = { on: true }, u = (v) => ({ value: v });
  const shared = { uFire: u([0, 1, 2].map(() => new THREE.Vector4())), uFireN: u(0), uFireLo: u(new THREE.Vector3()), uFireHi: u(new THREE.Vector3()), uMist: u(0), uHallMap: u(null), uHallBox: u(new THREE.Vector4()), uHallK: u(new THREE.Vector4()), uHallC: u(new THREE.Color()), uSunDir: u(new THREE.Vector3(0.4, 0.8, 0.2)), uSunColor: u(new THREE.Color(1, 0.9, 0.7)), uDaylight: u(1) };
  const world = { materials: { shared }, lightAt: () => [3, 8], get: (x, y, z) => (late.on && x > w.mid[0] + 8 ? -1 : V.get(x + ',' + y + ',' + z) || 0) }, cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 200), scene = new THREE.Scene(); cam.position.set(...w.eye); cam.lookAt(...w.mid);
  const game = { scene, camera: cam, renderer: { domElement: { height: 760 } }, reg: { blocks: IN.blocks, androids: {} }, entities: null, audio: null, arsenal: { sparks() {}, smoke() {} }, player: null, world, env: { daylight: 1 }, admin: null };
  const v = new PlantView(game, w.full), h = v.hall, run = (s, dt = 0.05) => { for (let t = 0; t < s; t += dt) v.update(dt); }, o = { rot: w.rot }; run(3); o.early = h.ready; o.dark0 = shared.uHallK.value.x; late.on = false; run(6); o.ready = h.ready; o.n = h.lamps.length; o.fade = shared.uHallK.value.x;
  const solid = (x, y, z) => { const id = world.get(Math.floor(x), Math.floor(y), Math.floor(z)); return id > 0 && v.solid(id); };
  o.lamps = h.lamps.map((l) => ({ k: l.s.k, hi: l.hi, st: l.st, head: !!l.skull, hung: solid(l.x, l.c + 0.1, l.z), free: !solid(l.x, l.y - 0.3, l.z), near: Math.hypot(l.x - l.s.p[0], l.z - l.s.p[2]), lit: l.k, under: h.at(l.x, l.f + 0.1, l.z), top: h.at(l.x, 1e3, l.z), side: h.at(l.x + l.r * 1.6, 1e3, l.z) }));
  // the floor of the works: how much of it is in the light, how much in the dark; and under what is over it
  let lit = 0, dark = 0, n = 0, shade = 0, open = 0, pub = 0, pubn = 0; for (let j = 0; j < h.d; j++) for (let i = 0; i < h.w; i++) { const x = h.x0 + i + 0.5, z = h.z0 + j + 0.5; if (!h.in[j * h.w + i]) { pubn++; if (h.data[(j * 2 * h.w * 2 + i * 2) * 4 + 2] > 0) pub++; continue; } const q = h.at(x, 1e3, z); n++; if (q > 0.45) lit++; if (q < 0.12) dark++; const t = h.top[j * h.w + i] + h.y0; if (t > v.y0 + 6 && t < v.y0 + 9) { open += q; shade += h.at(x, v.y0 + 0.5, z); } }
  Object.assign(o, { lit: lit / n, dark: dark / n, open, shade, pub, pubn, sun: !!h.sun && h.sun.visible, has: [h.has(w.mid[0], w.mid[2]), h.has(...w.out)] });
  // whoever is carried out from under a lamp
  const L = h.lamps.filter((l) => l.hi && l.st === 1)[0]; o.inn = v.lit(3, 8, L.x, L.z, h.at(L.x, 1e3, L.z))[0]; o.beside = v.lit(3, 8, L.x, L.z, h.at(L.x + L.r * 1.5, 1e3, L.z))[0]; o.world = v.lit(3, 8)[0];
  // stopped
  const seq = [], warm = shared.uHallC.value.clone(), heard = v.loud.bind(v); v.loud = (p, k, by) => { seq.push(p[0]); heard(p, k, by); }; v.onEv([['pw', 0]]); const out = new Map(); for (let t = 0; t < 7; t += 0.05) { v.update(0.05); for (const l of h.lamps) if (l.st === 1 && l.k < 0.3 && !out.has(l.i)) out.set(l.i, t); if (Math.abs(t - 1.5) < 0.026) o.half = h.lamps.filter((l) => l.st === 1 && l.k > 0.5).length; if (t > 3.95 && t < 4.0) o.gone = h.lamps.filter((l) => l.k > 0.3 && l.turn % 3).length; }
  o.order = [...h.lamps].filter((l) => out.has(l.i)).sort((a, b) => a.far - b.far).map((l) => +out.get(l.i).toFixed(2)); o.red = [shared.uHallC.value.r, shared.uHallC.value.g]; o.back = h.lamps.filter((l) => l.k > 0.3).length; o.thirds = h.lamps.filter((l) => l.k > 0.3 && l.turn % 3 === 0).length; o.tint = HOT.uLampC.value.g;
  // and on again
  v.onEv([['pw', 1]]); run(7); o.again = h.lamps.filter((l) => l.st === 1 && l.k > 0.8).length; o.alive = h.lamps.filter((l) => l.st === 1).length; o.warm = [shared.uHallC.value.r, shared.uHallC.value.g]; void warm; o.starts = seq.length; o.tint1 = HOT.uLampC.value.g;
  // somebody puts a floor in: it is dark below it
  const l0 = h.lamps.find((l) => l.hi && l.st === 1), y = Math.floor(l0.f) + 6; for (let i = -7; i <= 7; i++) for (let j = -7; j <= 7; j++) V.set((Math.floor(l0.x) + i) + ',' + y + ',' + (Math.floor(l0.z) + j), IN.stone); const was = h.at(l0.x, l0.f + 0.2, l0.z), up0 = h.at(l0.x, 1e3, l0.z); run(14); o.built = [was, h.at(l0.x, l0.f + 0.2, l0.z), up0, h.at(l0.x, 1e3, l0.z)];
  o.mist = shared.uMist.value; v.dispose(); o.left = [shared.uHallK.value.x, shared.uFireN.value, shared.uMist.value, HOT.uMist.value]; all.push(o);
}
console.log('@@' + JSON.stringify({ all, errs: [...errs] })); process.exit(0);
"""

# the great works of a metropolis (docs/great-works.md): four floors of it, one over the other, round a hole
GRAND_JS = C.HEAD_JS + r"""
import { readFileSync } from 'node:fs';
const { PlantView } = await import(R + 'js/android/plant/view.js'), IN = JSON.parse(readFileSync(process.argv[3], 'utf8')), w = IN.works; const errs = new Set(); console.error = (...a) => errs.add(a.map((x) => (x && x.stack) || String(x)).join(' ').slice(0, 300)); console.warn = () => {};
const V = new Map(); for (const [x, y, z, id] of w.cells) V.set(x + ',' + y + ',' + z, id); const u = (v) => ({ value: v }), vs = (n, F) => Array.from({ length: n }, () => new F());
const shared = { uFire: u(vs(8, THREE.Vector4)), uFireN: u(0), uFireV: u(0), uFireLo: u(new THREE.Vector3()), uFireHi: u(new THREE.Vector3()), uMist: u(0), uHallMap: u(null), uHallBox: u(new THREE.Vector4()), uHallK: u(new THREE.Vector4()), uHallC: u(new THREE.Color()), uHallN: u(new THREE.Vector4()), uAbove: u(0) };
const have = new Proxy(shared, { get: (t, k) => (k in t ? t[k] : (t[k] = u(new THREE.Vector4()))) });
const world = { materials: { shared: have }, lightAt: () => [3, 8], get: (x, y, z) => V.get(x + ',' + y + ',' + z) || 0 }, cam = new THREE.PerspectiveCamera(80, 1.5, 0.05, 300), scene = new THREE.Scene(); cam.position.set(...w.eyes[0]); cam.lookAt(...w.mid); cam.updateMatrixWorld(true);
const game = { scene, camera: cam, renderer: { domElement: { height: 760 } }, reg: { blocks: IN.blocks, androids: {} }, entities: null, audio: null, arsenal: { sparks() {}, smoke() {} }, player: null, world, env: { daylight: 1 }, admin: null };
const v = new PlantView(game, w.full), h = v.hall, o = {}; for (let i = 0; i < 1500 && (!h.ready || !h.thru || !v.queue || v.queue.length || i < 60); i++) v.update(0.05); o.ready = !!h.ready; o.n = h.n; o.thru = !!h.thru; o.built = [...v.sta.values()].filter((s) => s.ready).length; o.all = v.sta.size;
const solid = (x, y, z) => { const id = world.get(Math.floor(x), Math.floor(y), Math.floor(z)); return id > 0 && v.solid(id); };
o.lamps = h.lamps.map((l) => ({ k: l.s ? l.s.k : '-', y: Math.round(l.f - w.o[1]), st: l.st, hung: solid(l.x, l.c + 0.1, l.z), free: !solid(l.x, l.y - 0.3, l.z), under: Math.max(h.at(l.x, l.f + 0.1, l.z), h.at(l.x, l.y - 0.4, l.z)) }));
o.shaft = h.clear(...w.over, ...w.under); o.floor = h.clear(...w.side[0], ...w.side[1]);
o.eyes = w.eyes.map((p) => { cam.position.set(...p); cam.lookAt(...w.mid); cam.updateMatrixWorld(true); THREE.Frustum.prototype.intersectsSphere = () => true; for (let i = 0; i < 40; i++) v.update(0.05); const by = {}; let vis = 0; for (const s of v.sta.values()) if (s.group && s.group.visible) { vis++; const f = Math.round((s.p[1] - w.o[1]) / 12); by[f] = (by[f] || 0) + 1; } return { vis, by }; });
v.onEv([['pw', 0]]); for (let i = 0; i < 200; i++) v.update(0.1); o.red = [have.uHallC.value.r, have.uHallC.value.g]; v.onEv([['pw', 1]]); for (let i = 0; i < 200; i++) v.update(0.1); o.warm = [have.uHallC.value.r, have.uHallC.value.g];
v.dispose(); let kids = 0; scene.traverse(() => kids++); o.kids = kids; console.log('@@' + JSON.stringify({ o, errs: [...errs] })); process.exit(0);
"""

HANDS_JS = C.HEAD_JS + r"""
import { readFileSync } from 'node:fs';
const { Player } = await import(R + 'js/player.js'), IN = JSON.parse(readFileSync(process.argv[3], 'utf8')), me = { game: { reg: { blocks: IN.blocks } } };
console.log('@@' + JSON.stringify(IN.ids.filter((id) => !Player.prototype._interactive.call(me, { id, meta: 0 })))); process.exit(0);
"""


def node(js, data, *args):
    d = tempfile.mkdtemp(prefix="hall")
    p, q = os.path.join(d, "run.mjs"), os.path.join(d, "in.json")
    with open(p, "w", encoding="utf-8") as f:
        f.write(js)
    with open(q, "w", encoding="utf-8") as f:
        json.dump(data, f)
    r = subprocess.run(["node", "--max-old-space-size=2500", p, os.path.join(ROOT, "web"), q, *args], capture_output=True, text=True, timeout=110)
    out = [ln for ln in r.stdout.splitlines() if ln.startswith("@@")]
    return (json.loads(out[-1][2:]) if out else None), (r.stderr or r.stdout)[-900:]


def works(rot, culture):
    from plantground import blueprint
    from sentient.androids.plant import layout as LY
    from sentient.build.blueprint import rotate_xz
    bp, L = blueprint(culture), LY.big()
    oy, w, d = 60, bp.w, bp.d
    cells = []
    for (a, b, c), v in bp.blocks.items():
        bid = v[0] if isinstance(v, tuple) else v
        if bid:
            i, j = rotate_xz(a, c, w, d, rot)
            cells.append([i, oy + b, j, bid])
    pl = L.placed(0, oy, 0, rot)
    mid, eye, out = pl.p(w / 2, 2, 32), pl.p(w / 2 - 6, 6, 30), pl.p(w / 2, 1, 6)
    return {"rot": rot, "cells": cells, "mid": mid, "eye": eye, "out": [out[0], out[2]],
            "full": {"t": "plant", "a": "full", "key": "t:%d" % rot, "name": "Works", "lay": pl.to_client(), "run": 1, "toks": [], "st": {}, "runs": [], "cut": {}}}


def hall():
    from sentient.world import blocks as B
    W = [works(0, "meridian"), works(1, "iron"), works(3, "neo")]
    r, said = node(HALL_JS, {"blocks": B.client_registry(), "stone": B.bid("stone"), "works": W})
    if not check(bool(r), "the hall is lit without a word of complaint %s" % ("" if r else said)):
        return
    check(not r["errs"], "nothing goes wrong in it %s" % r["errs"][:2])
    for o in r["all"]:
        L, t = o["lamps"], "turned %d: " % o["rot"]
        check(not o["early"] and o["dark0"] == 0 and o["ready"] and o["fade"] == 1, t + "as long as some of it has not come over the line it is as the world says; then the lamps come up")
        check(len(L) >= 18 and sum(q["hi"] for q in L) >= 9 and sum(1 - q["hi"] for q in L) >= 6 and any(q["head"] for q in L), t + "%d lamps, %d of them under the roof, %d heads" % (len(L), sum(q["hi"] for q in L), sum(q["head"] for q in L)))
        check(all(q["hung"] and q["free"] and q["near"] < 4 for q in L), t + "each hangs from something, in nothing, over its machine %s" % [q["k"] for q in L if not (q["hung"] and q["free"] and q["near"] < 4)])
        bad = [(q["k"], round(q["under"], 2)) for q in L if q["st"] == 1 and max(q["under"], q["top"]) < 0.4]
        check(not bad, t + "and it is light there %s" % bad)
        check(all(q["side"] < 0.75 * max(q["top"], q["under"]) for q in L if q["hi"] and q["st"] == 1 and q["k"] in ("rigger", "arbiter", "vault", "shredder")), t + "and less so a few steps on")
        check(0.1 < o["lit"] < 0.55 and o["dark"] > 0.3, t + "%d%% of the hall is in the light, %d%% in the dark" % (o["lit"] * 100, o["dark"] * 100))
        check(o["has"] == [True, False] and o["pub"] == 0 and o["pubn"] > 300, t + "the public hall is not part of it")
        check(o["inn"] > o["beside"] + 0.25 and o["beside"] < o["world"], t + "whoever is carried out from under a lamp goes dark: %.2f, %.2f" % (o["inn"], o["beside"]))
        order = o["order"]
        check(len(order) >= 10 and sum(1 for a, b in zip(order, order[1:]) if b >= a - 0.01) >= len(order) - 2 and order[-1] - order[0] > 1.0 and 0 < o["half"] < o["alive"], t + "stopped, they go out one after the other: %s" % order)
        check(1.5 * len(order) <= o["starts"] <= 3.5 * len(order), t + "and whoever is under one starts, as it goes and as it comes (%d times)" % o["starts"])
        check(o["gone"] == 0 and o["red"][1] < 0.3 * o["red"][0] and 0 < o["back"] == o["thirds"] and o["tint"] < 0.5, t + "and %d come back, red" % o["back"])
        check(o["again"] >= o["alive"] - 1 and o["warm"][1] > 0.6 * o["warm"][0] and o["tint1"] > 0.9, t + "started again, all that still burn do, as before")
        a, b, c, e = o["built"]
        check(a > 0.4 and b < 0.1 and e > 0.4, t + "a floor somebody puts in is lit, and it is dark below it: %.2f to %.2f" % (a, b))
        check(o["left"] == [0, 0, 0, 0], t + "gone, it leaves no light behind")


def grand():
    from plantground import blueprint
    from sentient.androids.plant import layout as LY
    from sentient.world import blocks as B
    bp, L = blueprint("meridian", "grand"), LY.get("grand")
    oy = 60
    cells = [[a, oy + b, c, v[0] if isinstance(v, tuple) else v] for (a, b, c), v in bp.blocks.items() if (v[0] if isinstance(v, tuple) else v)]
    pl = L.placed(0, oy, 0, 0)
    q = lambda *a: list(pl.p(*a))                                                                                                                   # noqa: E731
    W = {"cells": cells, "o": q(0, 0, 0), "mid": q(50.5, 6, 43.5), "eyes": [q(50.5, 13.7, 57), q(12, 1.7, 40), q(12, 25.7, 40), q(50.5, -10.3, 30)], "over": q(40, 26, 43), "under": q(40, -9, 43), "side": [q(12, 26, 40), q(12, 2, 40)],
         "full": {"t": "plant", "a": "full", "key": "t:9", "name": "The Descent", "lay": pl.to_client(), "run": 1, "toks": [], "st": {}, "runs": [], "cut": {}}}
    r, said = node(GRAND_JS, {"blocks": B.client_registry(), "works": W})
    if not check(bool(r), "the hall of four floors is lit without a word of complaint %s" % ("" if r else said)):
        return
    o = r["o"]
    check(not r["errs"], "nothing goes wrong in it %s" % r["errs"][:2])
    check(o["ready"] and o["n"] >= 4 and o["thru"] and o["built"] == o["all"] >= 120, "all %d machines of it stand, on %d floors" % (o["built"], o["n"]))
    F = {}
    for x in o["lamps"]:
        F.setdefault(12 * round(x["y"] / 12), []).append(x)
    check(len(F) >= 4 and all(len(v) >= 6 for v in F.values()), "there are lamps on every floor of it %s" % {k: len(v) for k, v in sorted(F.items())})
    bad = [(x["k"], x["y"]) for x in o["lamps"] if not (x["hung"] and x["free"])]
    check(len(bad) <= len(o["lamps"]) * 0.03, "each hangs from something, in nothing (%d) %s" % (len(o["lamps"]), bad[:6]))
    dim = [(x["k"], x["y"], round(x["under"], 2)) for x in o["lamps"] if x["st"] == 1 and x["under"] < 0.3]
    check(len(dim) <= len(o["lamps"]) * 0.06, "and it is light under those that burn %s" % dim[:6])
    check(o["shaft"] and not o["floor"], "one sees down the shaft from the roof to the fire, and not through a floor")
    E = o["eyes"]
    check(E[0]["vis"] > max(e["vis"] for e in E[1:]) and all(e["vis"] < 0.85 * o["all"] for e in E[1:]), "what is behind a floor is not drawn: of %d, %s from the bridge, the street, the roof and the pit" % (o["all"], [e["vis"] for e in E]))
    check(o["red"][1] < 0.3 * o["red"][0] and o["warm"][1] > 0.6 * o["warm"][0], "stopped, it is red; started, it is not")
    check(o["kids"] < 6, "gone, it leaves nothing behind (%d)" % o["kids"])


def hands():
    from sentient.world import blocks as B
    want = [b for b in B.BLOCKS if b and ({"android", "plant"} & set(b.get("tags") or ())) and b.get("solid")]
    r, said = node(HANDS_JS, {"blocks": B.client_registry(), "ids": [b["id"] for b in want]})
    if not check(r is not None, "the browser's side of it runs %s" % ("" if r is not None else said)):
        return
    names = [B.BLOCKS[i]["name"] for i in r]
    check(len(want) > 60 and not names, "all %d machines, belts and buttons answer to a hand %s" % (len(want), names[:20]))


LOADS_JS = C.HEAD_JS + r"""
const { Cargo } = await import(R + 'js/android/plant/cargo.js'), G = '777777700000', body = ['t', 'la', 'ra', 'll', 'rl'].map((k) => 'f.1.' + k + '.4.' + G).join('+'), head = 'f.1.h.4.' + G;
const box = { id: 'k1', k: 'cube', of: [body, head], sz: 0.5 }, size = (c) => { let n = 0, v = 0; c.g.traverse((o) => { if (o.isMesh) { n++; v += o.geometry.attributes.position.count; } }); return [n, v]; };
const sum = (c) => { let a = 0; c.g.traverse((o) => { if (o.isMesh) for (const k in o.geometry.attributes) { const q = o.geometry.attributes[k].array; for (let i = 0; i < q.length; i++) a = (a * 31 + q[i]) % 1000003; } }); return a; };
new Cargo(box); Math.random = () => 0.37;                // (what chance has a hand in, the same for both)
const once = new Cargo(box), bits = new Cargo(box, true), before = size(bits); let k = 0; while (!bits.more()) k++;
const other = new Cargo({ id: 'k2', k: 'metal' }, true), there = other.more(); other.set({ id: 'k2', k: 'cube', of: [body], sz: 0.5 });
const left = new Cargo(box, true); left.more(); left.more(); left.free();
console.log('@@' + JSON.stringify({ once: [...size(once), sum(once)], bits: [...size(bits), sum(bits)], before, k, there, after: size(other), rest: !!left.rest || size(left)[0] > 0 }));
"""


def loads():
    """What lies on the belts, made a piece at a time as one comes nearer (view.js _cargo, cargo.js more)."""
    o, said = node(LOADS_JS, {})
    if not check(o is not None, "the loads are made %s" % ("" if o is not None else said)):
        return
    check(o["before"][0] == 0 and o["k"] > 4 and o["once"][0] == 1 and o["once"] == o["bits"], "a box pressed in %d pieces is the box pressed at once, number for number (%s, %s)" % (o["k"] + 1, o["bits"], o["once"]))
    check(o["there"] and o["after"][0] == 1 and o["after"][1] > 500, "whatever is pressed into one later, before one's eyes, is there at once (%s)" % o["after"])
    check(not o["rest"], "and one given up half-way leaves nothing behind")


if __name__ == "__main__":
    loads()
    hands()
    hall()
    grand()
    print("ALL PASSED" if not FAILS else "%d FAILED:\n  %s" % (len(FAILS), "\n  ".join(FAILS)))
    sys.exit(1 if FAILS else 0)
