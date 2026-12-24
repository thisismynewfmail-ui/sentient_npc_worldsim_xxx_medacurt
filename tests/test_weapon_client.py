"""People and weapons in the browser (docs/arsenal.md), run in Node.js on the browser's own modules (web/js/weapons/,
person.js, gait.js) with a stand-in for the page's canvas: five bodies out of the server's own generator - a man, a woman, a
big man, somebody of seventy, a child of nine - and weapons of every kind out of the generator.  Measured, frame by frame:

  moves     every kind of harm x every part of the body x every side of it x how hard x how well they bear it has a move that is
            well formed; the same arm struck by a fist, a blade, a bullet light or heavy, a current, a lash, fire, cold is
            struck in as many different ways
  walk      a planted foot stays where it was put, whatever the pace and the direction
  falls     knocked down or dead, by every kind of blow on every part: the body keeps its shape, stays above the ground, comes
            to rest lying - and those who only were knocked down stand again
  poses     every answer to a weapon (hands up, on their knees, ears covered...) on every body: nobody in the floor or off it, no
            part of them anywhere at once; and they stand as they did when it is over
  holds     every kind of weapon carried, walked with, run with, aimed, held wrong: the right hand on it, the left on it where
            it belongs, and neither the weapon nor the hands through their owner
  worn      every kind of weapon on its owner's back or hip, standing, walking and running: neither in them nor in the ground
  strikes   every blow of every kind of weapon lands where it is aimed, at the moment it is due
  steady    ... from any distance, and nobody shakes as it lands
  acts      everything people do with a weapon they are not using; drawing one and putting it away; every reload by how it feeds,
            each click of it once, every round of it in
  hits      a blow moves whoever it lands on, on every part, and leaves them standing as they stood; what the server says is left
            of it (a limp, a bad arm) is to be seen for as long as it says so
  aid       hands on somebody who is hurt - looking, pressing, winding a bandage, rubbing, shaking awake, feeling for a pulse,
            helping up - standing, lying as they fell, out cold, dead, or you: on the place itself, on every part of every body
  lying     a weapon nobody has hold of: dropped on level ground, by a wall, in a corner, at a step, over an edge, in snow, it comes
            to rest flat on its side and nowhere in anything; struck out of a hand it is the same one that falls; whoever takes one up
            has their hand on it where it lies and it comes up with them; kicked, it goes when the boot is there, and spins
  barred    somebody who cannot get at the other one: something taken up off the ground, the hand right down to it, and thrown -
            it leaves the hand, and comes down on the place it is meant for; blows on a fence, a door, a wall get there and no
            further, with everything there is to strike with
  beasts    every kind of animal struck by every kind of harm, from every side: it moves, in a way of its own, keeps out of the
            floor, and stands as it stood; knocked over or killed it lies on its side, shot in flight it comes down; a lame leg is
            carried, marks sit on its hide, the part under the crosshair is the part that is struck
  wounds    what a wound goes on doing: every kind of mark on a face, fresh, going, dressed, a scar - it shows, it takes no eye with it that
            it did not hit, and it goes; an eye swollen shut, a jaw that hangs, blood from the nose; the place aimed at is the place the
            mark is painted; what was hit inside them - the eyes, the throat, a lung, the heart, an artery - is answered as that; a fit
            of coughing, an artery that spurts until it is bound, a wound that drips
  stains    blood on the ground: the same numbers give the same stain, as big as there is of it, in rectangles that cover its texels and
            nothing else; it lies on whatever is there - a step up or down, a carpet, a table, a wall with a hole in it - and in
            nothing; the page keeps it, washes it, lets go of it, and lays it anew when a block goes from under it
  current   the Shock Stick's current through somebody held in a Display Stand: nothing of it on a body nobody shocks; every muscle
            locked, the head thrown back, the legs straight and the toes pointed, then the jerks, and hanging from the cuffs; a fit
            that beats, a heart that stands still and nothing moves; every way they are between two of them moves in a way of its own;
            the thighs and the legs within the stand's envelope all the while; strands, bones and sparks while it runs and nothing of them
            left after, and how bright it is swells and fades; wet cloth and singed hair, on cloth and in hair and nowhere else
  events    every effect the server can send is one the browser knows, and draws and clears away again: shots of every weapon,
            blows, parries, misses, reloads, jams, a slam into a wall, somebody on fire put out, a purse handed over

    python tests/test_weapon_client.py [--only=moves,walk,...] [-v]        (needs Node.js)
"""
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_hollow_people as HP  # noqa: E402  (copy_modules: the browser's modules for Node; PAGE_STUB: its canvas)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def bodies():
    from sentient.life.npc import NPC, make_npc
    rng = random.Random(5)
    town = {"id": "t", "name": "T", "culture": "meridian", "tech": 0.9, "wealth": 0.5}
    out = []
    for i, (sex, age) in enumerate((("m", 30), ("f", 28), ("m", 44), ("f", 71), ("f", 9))):
        out.append(NPC(make_npc(rng, "n%d" % i, town, None, sex=sex, age=age, profession="clerk" if age > 17 else None)).appearance())
    return out


def weapons():
    """Four of every archetype, from as many of its makers as there are; and the player's Shock Stick."""
    from sentient.items import weapongen as WG
    rng = random.Random(11)
    out = []
    for a in WG.ARCH:
        makers = [f for f in WG.FACTIONS if a in WG.FACTIONS[f]["arch"]]
        for i in range(4):
            out.append(WG.generate(seed=rng.getrandbits(32), faction=makers[i % len(makers)], archetype=a, tech=0.95, rarity=i % 4)["w"])
    out.append(WG.make_shock_stick(seed=7)["w"])
    # (guns that break at the breech to load are few: two of them)
    n = 0
    for i in range(4000):
        w = WG.generate(seed=1000 + i, archetype="shotgun", faction=("oldworld", "scrap")[i % 2], tech=0.6)["w"]
        if WG.breaks_open(w):
            out.append(w)
            n += 1
            if n == 2:
                break
    return out


COMMON = HP.PAGE_STUB + r"""
import fs from 'node:fs';
for (const k of ['createRadialGradient', 'createLinearGradient', 'createPattern']) Ctx2D.prototype[k] = () => ({ addColorStop() {} });
for (const k of ['beginPath', 'closePath', 'moveTo', 'lineTo', 'arc', 'ellipse', 'rect', 'fill', 'stroke', 'clip', 'save', 'restore', 'translate', 'rotate', 'scale', 'setTransform', 'clearRect', 'strokeRect', 'fillText', 'quadraticCurveTo', 'bezierCurveTo']) Ctx2D.prototype[k] ??= () => {};
globalThis.Image = class { constructor() { this.width = this.height = 16; } set src(x) { this._s = x; } get src() { return this._s; } };
// (the skin and the face are painted, read back and painted over again: these canvases keep what is put in them)
Ctx2D.prototype._d = function () { const c = this.c, n = c.width * c.height * 4; if (!c._px || c._px.length !== n) c._px = new Uint8ClampedArray(n); return c._px; };
Ctx2D.prototype.getImageData = function (x, y, w, h) { const D = this._d(), W = this.c.width, H = this.c.height, o = new Uint8ClampedArray(w * h * 4); for (let r = 0; r < h; r++) for (let q = 0; q < w; q++) { const X = x + q, Y = y + r; if (X >= 0 && Y >= 0 && X < W && Y < H) for (let k = 0; k < 4; k++) o[(r * w + q) * 4 + k] = D[(Y * W + X) * 4 + k]; } return { data: o, width: w, height: h }; };
Ctx2D.prototype.putImageData = function (img, x = 0, y = 0) { const D = this._d(), W = this.c.width, H = this.c.height; if (!x && !y && img.width === W && img.height === H) { D.set(img.data); return; } for (let r = 0; r < img.height; r++) for (let q = 0; q < img.width; q++) { const X = x + q, Y = y + r; if (X >= 0 && Y >= 0 && X < W && Y < H) for (let k = 0; k < 4; k++) D[(Y * W + X) * 4 + k] = img.data[(r * img.width + q) * 4 + k]; } };
const THREE = await import('three');
const { footBlocks } = await import('./folk/body.mjs');
const P = await import('./person.mjs'), NW = await import('./weapons/npcweapon.mjs'), ST = await import('./weapons/strikes.mjs');
const HO = await import('./weapons/holds.mjs'), HA = await import('./weapons/handling.mjs'), RL = await import('./weapons/reload.mjs');
const PO = await import('./weapons/poses.mjs'), MV = await import('./weapons/moves.mjs'), RX = await import('./weapons/reactions.mjs'), WM = await import('./weapons/wmodel.mjs');
const IN = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')), SEC = process.argv[3], out = {};
const byId = {}; for (const w of IN.weapons) byId[w.id] = w;
NW.setArsenal({ get: (id) => byId[id] || null });
const O = new THREE.Vector3(), v = new THREE.Vector3(), u = new THREE.Vector3(), INV = new THREE.Matrix4(), TX = 1 / 5;
const body = (app, seed) => { const m = new P.HumanModel(seed === undefined ? app : { ...app, seed }); m.t = 3; m.fidgetT = 1e9; return m; };
const go = (m, s, secs, fps = 60, each = null, pos = O) => { const n = Math.round(secs * fps); for (let i = 0; i < n; i++) { m.update(1 / fps, s, { worldPos: pos, dist: 4 }); if (each) each(i / fps); } };
const BOX = new Map(), box = (mesh) => { let b = BOX.get(mesh.uuid); if (!b) { mesh.geometry.computeBoundingBox(); b = mesh.geometry.boundingBox; BOX.set(mesh.uuid, b); } return b; };
// the body as solids, [joint, what it hangs on, box]: a person's own boxes (folk/model.js _boxes), with the two blocks of each foot on their joints;
// the meshes of whoever is made of those
const B3 = (c, s) => new THREE.Box3(new THREE.Vector3(c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2), new THREE.Vector3(c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2));
const solids = (m) => { if (m._solid) return m._solid; if (!m._boxes) return (m._solid = Object.entries(m.meshes).map(([k, mesh]) => [k, mesh, box(mesh)]));
  const L = m._boxes().map((b) => [b.j, m.j[b.j], B3(b.c, b.s)]), q = footBlocks(m.B); for (const e of L) if (e[0].startsWith('knee')) e[2].min.y = -m.B.shinLen + q.heel[1][1];
  for (const s of ['L', 'R']) L.push(['ankle' + s, m.j['ankle' + s], B3(q.heel[0], q.heel[1])], ['toe' + s, m.j['toe' + s], B3(q.toe[0], q.toe[1])]); return (m._solid = L); };
// the lowest point of the body (its own boxes: no skirt, cape or hair)
const lowest = (m) => { let low = 9, who = ''; for (const [k, mesh, b] of solids(m)) { for (let i = 0; i < 8; i++) { v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z).applyMatrix4(mesh.matrixWorld); if (!(v.y >= low)) { low = v.y; who = k; } } } return [low, who]; };
const JO = ['head', 'gripL', 'gripR', 'elbowL', 'elbowR', 'kneeL', 'kneeR', 'ankleL', 'ankleR', 'hips'];
const places = (m) => { const a = []; for (const k of JO) { m.j[k].getWorldPosition(u); a.push(u.x, u.y, u.z); } return a; };
const apart = (a, b) => { let d = 0, w = 0; for (let i = 0; i < a.length; i += 3) { const q = Math.hypot(a[i] - b[i], a[i + 1] - b[i + 1], a[i + 2] - b[i + 2]); if (!(q <= d)) { d = q; w = i / 3; } } return [d, JO[w]]; };
const TOP = {}, LIST = !!process.env.TOP;
const worst = (R, k, val, at) => { if (!(val <= (R[k] ? R[k][0] : 0))) R[k] = [Number.isFinite(val) ? +val.toFixed(4) : 1e9, at]; if (LIST && val > 0) { const T = TOP[k] = TOP[k] || {}, q = at.replace(/ body\d.*| \d+\.\d+$/g, ''); if (!(T[q] >= val)) T[q] = +val.toFixed(3); } };
const DTS = ['blunt', 'fist', 'fall', 'cut', 'chop', 'pierce', 'firearm', 'bullet_lo', 'bullet_hi', 'pellet', 'kinetic', 'plasma', 'burn', 'shock', 'whip', 'cryo', 'toxin', 'neural', 'bite'];
const PARTS = ['head', 'neck', 'chest', 'back', 'abdomen', 'pelvis', 'buttocks', 'l_upper_arm', 'r_forearm', 'r_hand', 'l_thigh', 'r_shin', 'r_foot'];
"""

SECTIONS = {}

# ------------------------------------------------------------------------------------------------ the library of moves
SECTIONS["moves"] = r"""
const CH = new Set(RX.CH), rs = fs.readFileSync('./weapons/reactions.mjs', 'utf8'), fc = fs.readFileSync('./face.mjs', 'utf8');
const PL = new Set([...rs.slice(rs.indexOf('const PLACES = {'), rs.indexOf('// where the elbow goes')).matchAll(/^\s+(\w+): \(B, h/gm)].map((m) => m[1])); PL.add('wound');
const EX = new Set([...fc.slice(fc.indexOf('EXPR = {'), fc.indexOf('export class FaceRig')).matchAll(/^\s+(\w+): \[/gm)].map((m) => m[1]));
const ACT = new Set(['rub', 'press', 'beat', 'pat', 'wipe', 'claw', 'shake', 'flex', 'wave', 'x', null, undefined]);
let n = 0; const bad = [], say = (...a) => { if (bad.length < 12) bad.push(a.map(String).join(' ')); }, seen = new Set(), same = {};
const sieve = (dt, part, f, s, g, pick, ev) => {
  const Q = MV.moveFor({ cls: MV.classOf(dt), dt, part, f, u: 0.5, v: 0.5, side: 'R', n: 1, s, g, pr: 0, pf: -1, rapid: false, rnd: Math.random, k: 1, ev, pick }); n++;
  if (!Q) { say('no move', dt, part, f, ev); return null; }
  seen.add(String(Q.id));
  if (!ev.length && part === 'r_forearm' && f === 3 && s === 0.6 && !g && !pick) same[dt] = JSON.stringify([Q.T.toFixed(2), Object.keys(Q.c).sort(), (Q.n || []).map((e) => e[1]), (Q.f || []).map((e) => e[1])]);
  if (!(Q.T > 0.4 && Q.T < 6)) say('T', Q.id, Q.T);
  for (const c in Q.c) { if (!CH.has(c)) say('channel', Q.id, c); const a = Q.c[c]; if (a.length % 2) say('odd', Q.id, c);
    for (let i = 0; i < a.length; i += 2) { if (!Number.isFinite(a[i]) || !Number.isFinite(a[i + 1])) say('nan', Q.id, c); if (i && a[i] < a[i - 2] - 1e-9) say('order', Q.id, c); if (a[i] > Q.T + 1e-6) say('late', Q.id, c); } }
  for (const o of Q.osc || []) { if (!CH.has(o[0]) && o[0] !== 'hop' && o[0] !== 'jig') say('osc', Q.id, o[0]); if (o[2] <= o[1]) say('osc t', Q.id, o); }
  for (const [nm, tr] of [['n', Q.n], ['f', Q.f]]) { let t = -1; for (const e of tr || []) { if (e[0] < t) say('hand order', Q.id, nm); t = e[0]; if (typeof e[1] === 'string' && !PL.has(e[1])) say('place', Q.id, e[1]); if (Array.isArray(e[1]) && e[1].length !== 4) say('arm', Q.id); if (!ACT.has(e[2])) say('act', Q.id, e[2]); } }
  let t = -1; for (const e of Q.face || []) { if (e[0] < t) say('face order', Q.id); t = e[0]; if (!EX.has(e[1])) say('face', Q.id, e[1]); }
  return Q;
};
for (const dt of DTS) for (const part of PARTS) for (let f = 0; f < 4; f++) for (const s of [0.1, 0.35, 0.6, 1]) for (const g of [0, 0.8]) for (let pick = 0; pick < 3; pick++) sieve(dt, part, f, s, g, pick, []);
// what the blow has done inside them: answered as that, whatever did it (a current, fire, cold and a lash keep their own answer)
const signs = {}, plain = [];
for (const [ev, part] of IN.inside) for (const dt of ['fist', 'blunt', 'cut', 'chop', 'pierce', 'firearm', 'bullet_lo', 'bullet_hi', 'pellet', 'kinetic', 'bite', 'shock', 'whip', 'burn', 'cryo', 'neural']) for (let f = 0; f < 4; f++) for (const s of [0.2, 0.9]) for (const g of [0, 0.8]) for (let pick = 0; pick < 2; pick++) {
  const Q = sieve(dt, part, f, s, g, pick, ['cry', ev]); if (!Q) continue; const own = String(Q.id).startsWith('sign.'), elem = /shock|whip|burn|cryo|neural/.test(dt);
  if (own) (signs[ev] = signs[ev] || {})[Q.id] = 1; if (own === elem && !(ev === 'nosebleed' && f === 1)) { if (plain.length < 8) plain.push(`${ev} ${part} ${dt} ${f}: ${Q.id}`); }
}
Object.assign(out, { signs: Object.fromEntries(Object.entries(signs).map(([k, v]) => [k, Object.keys(v)])), plain, written: MV.allMoves().filter((m) => String(m[0]).startsWith('sign.')).length });
Object.assign(out, { n, bad, distinct: seen.size, all: MV.allMoves().length, arm: new Set(Object.values(same)).size, of: Object.keys(same).length, places: PL.size, faces: EX.size });
"""

# ------------------------------------------------------------------------------------------------ the walk
SECTIONS["walk"] = r"""
out.rows = [];
for (const [b, app] of IN.apps.entries()) for (const [f, side] of [[0.7, 0], [1.4, 0], [2.6, 0], [4, 0], [5.5, 0], [-1.2, 0], [0, 1.1], [0, -1.1], [1, 1]]) {
  if (b && Math.abs(f) > 1.5 && b !== 4) continue;
  const m = body(app), pos = new THREE.Vector3(), dt = 1 / 60, w = [];
  let slip = 0, n = 0, prev = null, top = 0, bot = 9;
  for (let i = 0; i < 60 * 4; i++) {
    pos.z -= f * dt; pos.x += side * dt; m.group.position.copy(pos);
    m.update(dt, { anim: Math.hypot(f, side) > 3 ? 'run' : 'walk', yaw: 0, speed: Math.hypot(f, side), mv: [f, side], look: null }, { worldPos: pos }); m.group.updateMatrixWorld(true);
    const F = ['ankleL', 'ankleR'].map((k) => { m.j[k].getWorldPosition(v); return [v.x, v.y, v.z]; }), lo = F[0][1] < F[1][1] ? 0 : 1;
    if (i > 100) { if (prev && prev.lo === lo) w.push(Math.hypot(F[lo][0] - prev.p[0], F[lo][2] - prev.p[2]) / dt); prev = { lo, p: F[lo] }; const [l] = lowest(m); bot = Math.min(bot, l); }
  }
  w.sort((a, c) => a - c);
  out.rows.push([b, f, side, +w[w.length >> 1].toFixed(3), +bot.toFixed(3)]); m.dispose();
}
"""

# ------------------------------------------------------------------------------------------------ going down
SECTIONS["falls"] = r"""
const D = [[0, 1], [0, -1], [1, 0], [-1, 0]], ms = IN.apps.map((a) => { const m = body(a); go(m, { anim: 'idle', yaw: 0, speed: 0, id: 'x' }, 0.6, 30); return m; }), R = { n: 0, styles: {} };
let k = 0;
for (const dt of ['bullet_lo', 'bullet_hi', 'pellet', 'shock', 'blunt', 'cut', 'fall', 'plasma']) for (const part of ['head', 'chest', 'abdomen', 'l_upper_arm', 'r_forearm', 'l_thigh', 'r_shin']) for (const kind of [1, 3]) {
  const m = ms[k % ms.length], f = (k * 7) % 4, F = m.fall, yaw = (k * 1.3) % 6.28, at = `${dt} ${part} ${kind === 3 ? 'dead' : 'down'} body${k % ms.length}`; k++;
  F.stop(); if (m.rx) m.rx.rest(); m.t += 5;
  const sn = { anim: 'idle', yaw, speed: 0, look: null, id: 'f' + k }; m.group.rotation.y = yaw;
  go(m, sn, 0.4, 30); m.group.updateMatrixWorld(true);
  const stood = m.j.head.getWorldPosition(u).y, c = Math.cos(yaw), s = Math.sin(yaw), d = D[f];
  m.react('p', part, [d[0] * c + d[1] * s, -d[0] * s + d[1] * c], 0.75, dt, [], { f, g: 0.3 });
  let el = 0, high = 9;
  for (; el < 2.6; el += 1 / 60) {
    sn.dn = [kind, el, kind === 1 ? 2.6 - el : -1, null]; if (kind === 3) sn.dead = true; else sn.anim = 'knockdown';
    m.update(1 / 60, sn, { worldPos: O });
    if (!F.on) { worst(R, 'off', 1, at); break; }
    for (const [i, j, L] of F.rigid) worst(R, 'shape', Math.abs(F._d(F.X, i, j) - L) / F.S, at);
    for (let i = 0; i < 18; i++) if (F.R[i]) worst(R, 'under', F.R[i] - F.X[i * 3 + 1], at + ' ' + el.toFixed(2));
    high = Math.min(high, F.X[22]);
  }
  R.styles[F.styleName] = (R.styles[F.styleName] || 0) + 1; R.n++;
  worst(R, 'high', high / stood, at); worst(R, 'far', Math.hypot(F.X[6], F.X[8]), at);
  if (kind === 1) { sn.dn = null; sn.anim = 'idle'; go(m, sn, 3, 60); m.group.updateMatrixWorld(true); worst(R, 'low', 1 - m.j.head.getWorldPosition(u).y / stood, at); if (F.on) worst(R, 'still', 1, at); }
}
Object.assign(out, R);
"""

# ------------------------------------------------------------------------------------------------ poses
SECTIONS["poses"] = r"""
const R = { n: PO.WEAPON_POSES.length }, ms = IN.apps.map((a) => body(a));
for (const name of PO.WEAPON_POSES) for (const [b, m] of ms.entries()) for (const q of [0, 1]) {
  m.app.seed = 11 + b * 97 + q * 31; m._warm = 0;
  const s = { anim: 'idle', yaw: 0, speed: 0, look: null, id: 'x', wp: null }, at = `${name} body${b}`; go(m, s, 1.2, 30); m.group.updateMatrixWorld(true);
  const was = places(m); let prev = null, most = 0;
  for (let t = 0; t < 4.4; t += 1 / 30) {
    s.wp = t < 2.4 ? [name, t, q ? 0.95 : 0.55, q ? -1 : 1] : null; m.update(1 / 30, s, { worldPos: O }); m.group.updateMatrixWorld(true);
    const [low, who] = lowest(m), cur = places(m); worst(R, 'under', -low, `${at} ${who} ${t.toFixed(1)}`); worst(R, 'over', low, `${at} ${t.toFixed(1)}`);
    if (prev) { const [d, w] = apart(cur, prev); worst(R, 'fast', d * 30, `${at} ${w} ${t.toFixed(1)}`); } prev = cur;
    if (t < 2.4) most = Math.max(most, apart(cur, was)[0]);
  }
  if (!(R.least && R.least[0] <= most)) R.least = [+most.toFixed(3), at]; const [d, w] = apart(prev, was); worst(R, 'after', d, `${at} ${w}`);
}
Object.assign(out, R);
"""

# ------------------------------------------------------------------------------------------------ one seeing to another
SECTIONS["aid"] = r"""
const { Aid } = await import('./weapons/aid.mjs');
const R = { n: 0, hands: 0, cloth: 0, poses: {} }, ARMS = ['l_upper_arm', 'r_forearm', 'r_hand'], LEGS = ['l_thigh', 'r_shin', 'l_foot'], BODY = ['head', 'neck', 'chest', 'back', 'abdomen', 'pelvis'];
const far = (p) => IN.near[p.replace(/^[lr]_/, '')] || 0.8;                              // (where the server has them stand: NEAR in ai/aftermath.py)
// ... and where it has them kneel, told how the body lies: _stand there, the same sum
const kneel = (at, part, how, side, held) => {
  const E = {}; IN.ends.forEach((k, i) => { E[k] = [at[i * 2], at[i * 2 + 1]]; });
  const [a, b, k] = IN.between[part], [hx, hz] = E.hips, [nx, nz] = E.neck, l = Math.hypot(nx - hx, nz - hz) || 1, ux = (nx - hx) / l, uz = (nz - hz) / l;
  const px = E[a][0] + (E[b][0] - E[a][0]) * k, pz = E[a][1] + (E[b][1] - E[a][1]) * k, al = (px - hx) * ux + (pz - hz) * uz, off = (px - hx) * -uz + (pz - hz) * ux;
  if (held && off * held < -0.36) return null;                                            // (they get up, and go round to the other side: that is another case)
  const s = held || (Math.abs(off) > 0.16 ? Math.sign(off) : side), w = Math.max(0.54, off * s + 0.4), x = hx + ux * al - uz * s * w, z = hz + uz * al + ux * s * w;
  return [x, z, Math.atan2(-(px - x), -(pz - z)), s];
};
const cases = [], short = [];
for (const p of [...ARMS, ...LEGS, ...BODY]) {
  for (const q of ['letsee', 'staunch', 'dress', 'steadying', ...(BODY.includes(p) ? [] : ['rub'])]) cases.push([q, p, 0], [q, p, -1]);
  for (const q of ['kneelby', 'press', 'bind', 'helpup', ...(BODY.includes(p) ? [] : ['chafe'])]) cases.push([q, p, 1]);
}
for (const p of ['head', 'chest', 'l_thigh']) { for (const q of ['rouse', 'holdhand', 'press', 'bind', 'kneelby']) cases.push([q, p, 2]); cases.push(['pulse', p, 3], ['holdhand', p, 3]); }
const mine = IN.apps.slice(0, 4).map((a) => body(a)), theirs = IN.apps.map((a) => body(a, 5));
const mid = (m, k, o) => m.j[k].getWorldPosition(o || new THREE.Vector3());
cases.forEach(([pose, part, how], k) => {
  const m = mine[k % 4], t = theirs[(k * 3 + 1) % 5], you = how < 0, low = how > 0, side = k % 3 ? 1 : -1, grp = new THREE.Group(), behind = part === 'back' || part === 'buttocks';
  const game = { entities: { map: new Map() }, player: { pos: [0, 0, 0], yaw: behind ? Math.PI : 0 }, arsenal: { group: grp } }, aid = new Aid(game), at = `${pose} ${part} ${['you', 'up', 'down', 'out', 'dead'][how + 1]} body${k % 4}+${(k * 3 + 1) % 5}`;
  for (const q of [m, t]) { q.fall.stop(); if (q.rx) q.rx.rest(); q.t += 7; q._warm = 0; }
  const P0 = new THREE.Vector3(low ? side * 0.82 : 0, 0, low ? -0.6 : -far(part)); let yaw = low ? side * Math.PI / 2 : Math.PI;
  const a = { anim: 'idle', yaw, speed: 0, look: null, id: 'h', wp: null };
  const face = you || behind || /head|neck|pelvis/.test(part) ? 0 : LEGS.includes(part) || ARMS.includes(part) ? k % 4 : [0, 0, 2, 3][k % 4];
  const b = { anim: 'idle', yaw: low ? 0 : IN.turn[part + face], speed: 0, look: null, id: 'v' };
  m.group.position.copy(P0); m.group.rotation.y = yaw; t.group.position.set(0, 0, 0); t.group.rotation.y = b.yaw;
  game.entities.map.set('h', { id: 'h', model: m, obj: m.group, dist: 4, last: a, pos: P0.toArray() }); if (!you) game.entities.map.set('v', { id: 'v', model: t, obj: t.group, dist: 4, last: b, pos: [0, 0, 0] });
  let fell = 0; const K = how, step = (dt) => { if (low) { fell += dt; const up = pose === 'helpup' && a.wp && a.wp[1] > 0.85; if (up) { delete b.dn; b.anim = 'idle'; } else { b.dn = [K, fell, K === 1 ? 9 : -1, 0]; if (K === 3) b.dead = true; else b.anim = 'knockdown'; } }
    if (!you) t.update(dt, b, { worldPos: O, dist: 4 }); m.update(dt, a, { worldPos: P0, dist: 4 }); m.group.updateMatrixWorld(true); t.group.updateMatrixWorld(true); aid.update(dt); m.group.updateMatrixWorld(true); };
  const of = how > 1 && !/press|bind/.test(pose) ? 'neck' : part; let sd = 0, lay = null;
  if (low) { t.react('p', 'chest', [0, -1], 0.75, 'blunt', [], { f: 0, g: 0.3 }); }
  for (let i = 0; i < (low ? 72 : 20); i++) step(1 / 30);
  if (low) {
    const at = t.fall.lies(); if (!at) { worst(R, 'nowhere', 1, `${part} ${how}`); return; }
    const [x, z, y, s] = kneel(at, of, how, side); sd = s; P0.set(x, 0, z); yaw = a.yaw = y; m.group.position.copy(P0); m.group.rotation.y = y; for (let i = 0; i < 20; i++) step(1 / 30);
  }
  const was = places(m); let prev = null, cloth = 0; R.n++; R.poses[pose] = (R.poses[pose] || 0) + 1;
  let over = pose === 'helpup' ? 1.7 : 2.8;
  for (let T = 0; T < 5.2; T += 1 / 30) {
    if (pose === 'helpup' && T > 0.85 && T < over) { const d = Math.hypot(P0.x, P0.z), q = Math.max(0, Math.min(1.3 / 30, Math.abs(d - 0.8))) * Math.sign(d - 0.8); P0.x -= P0.x / d * q; P0.z -= P0.z / d * q; const w = Math.atan2(P0.x, P0.z) - a.yaw; a.yaw += Math.atan2(Math.sin(w), Math.cos(w)) * 7 / 30; m.group.position.copy(P0); m.group.rotation.y = a.yaw; }
    // (they lie still once somebody kneels by them; the browser says so, and whoever it is shuffles after them)
    const to = low && b.dn && (lay = t.fall.lies()) ? kneel(lay, of, how, side, sd) : 0; if (to === null && T < over) { over = T; R.round = (R.round || 0) + 1; }
    if (to) { const [x, z] = to, d = Math.hypot(x - P0.x, z - P0.z); if (d > 0.12) { P0.x += (x - P0.x) / d * Math.min(1.3 / 30, d); P0.z += (z - P0.z) / d * Math.min(1.3 / 30, d); m.group.position.copy(P0); } }
    a.wp = T < over ? [pose, T, 0.15, k % 5 ? 1 : -1, you ? 'player' : 'v', part, face, 0.5, 0.5] : null;
    b.wp = T < over && !low ? [ARMS.includes(part) ? 'holdout' : 'beheld', T, 0.3, part[0] === 'l' ? -1 : 1, 'h', part, face, 0.5, 0.5] : null; step(1 / 30);
    const cur = places(m), [lo, who] = lowest(m); worst(R, 'under', -lo, `${at} ${who} ${T.toFixed(1)}`);
    if (prev) { const [d, w] = apart(cur, prev); worst(R, 'fast', d * 30, `${at} ${w} ${T.toFixed(1)}`); } prev = cur;
    if (T > 1.2 && T < over - 0.05) {
      const A = aid.on.get('h'); if (!A) { worst(R, 'nothing', 1, at); continue; }
      let any = 0; for (const nm of ['R', 'L']) { const H = A[nm]; if (H.k > 0.98) { any++; mid(m, 'grip' + nm, u); m.j.chest.worldToLocal(u); worst(R, any === 1 ? 'one' : 'both', u.distanceTo(H.p), `${at} ${nm} ${T.toFixed(1)}`); short.push(u.distanceTo(H.p)); } }
      if (any) R.hands++; else if (pose !== 'helpup' || T < 1.6) worst(R, 'nohand', 1, at);
      if (!you) worst(R, 'heads', 1 - mid(m, 'head').distanceTo(mid(t, 'head', u)), `${at} ${T.toFixed(1)}`);
      cloth = Math.max(cloth, grp.children.length); worst(R, 'moved', Math.hypot(A.x, A.z), at);
    }
  }
  if (cloth) R.cloth++; if ((pose === 'bind' || pose === 'dress') !== !!cloth && over > 1.6) worst(R, 'cloth?', 1, at);
  if (aid.err) worst(R, 'error', 1, at); if (aid.on.size || grp.children.length) worst(R, 'left', 1, at);
  if (!low) { const [d, w] = apart(prev, was); worst(R, 'after', d, `${at} ${w}`); }
  delete b.dn; b.dead = false;
});
short.sort((p, q) => p - q); R.half = short[short.length >> 1]; R.most = short[Math.floor(short.length * 0.95)];
Object.assign(out, R);
"""

# what is measured of somebody with a weapon in their hands: where the hands are on it, the weapon and the hands through them, the floor
LOOK = r"""
const TRUNK = new Set(['chest', 'spine', 'hips', 'head']);
function look(m, R, at, o = {}) {
  const A = m.arms, g = A.w && A.w.group, j = m.j; m.group.updateMatrixWorld(true);
  const ch = j.chest, L = (q) => ch.worldToLocal(q), sc = m.group.getWorldScale(new THREE.Vector3()).y;
  if (g) {
    const M = A.M, Q = (x, y = 0) => L(v.set(x / TX, y / TX, 0).applyMatrix4(g.matrixWorld)).clone(), dist = (p, a, b) => { const d = b.clone().sub(a), l = d.lengthSq() || 1; return a.clone().addScaledVector(d, Math.max(0, Math.min(1, p.clone().sub(a).dot(d) / l))).distanceTo(p); };
    const r = L(j.gripR.getWorldPosition(new THREE.Vector3())), l = L(j.gripL.getWorldPosition(new THREE.Vector3())), ay = A.now.ay || 0;
    if (!((A.now.air || 0) > 0.05) && !A.draw && !o.loose) worst(R, 'right', Math.min(dist(r, Q(Math.min(0, M.b)), Q(M.f)), dist(r, Q(Math.min(0, M.b), ay), Q(M.f, ay))), at);
    if (A.lon && A.lt >= 1 && !A.draw && A.Lkey !== 'feed' && !o.loose) { let d = dist(l, Q(M.b), Q(M.f)); const F = A.w.anchors.fore; if (F) d = Math.min(d, dist(l, Q(0), L(v.copy(F.position).applyMatrix4(g.matrixWorld)).clone())); worst(R, 'left', d, at); R.two = (R.two || 0) + 1; }
    const x1 = A.lash ? Math.min(M.f, 5.7) : M.f;
    for (const [k, mesh, b] of solids(m)) { if (!TRUNK.has(k)) continue; INV.copy(mesh.matrixWorld).invert();
      for (let x = A.now.at + 2; x <= x1; x += 0.5) { v.set(x / TX, 0, 0).applyMatrix4(g.matrixWorld).applyMatrix4(INV); worst(R, 'through', Math.min(v.x - b.min.x, b.max.x - v.x, v.y - b.min.y, b.max.y - v.y, v.z - b.min.z, b.max.z - v.z), `${k} ${at}`); } }
    if (!A.lash) for (const x of [M.f, M.b]) { v.set(x / TX, 0, 0).applyMatrix4(g.matrixWorld); worst(R, 'ground', -v.y, at); }
  }
  for (const s of ['L', 'R']) for (const [k, mesh, b] of solids(m)) { if (!TRUNK.has(k)) continue; INV.copy(mesh.matrixWorld).invert(); j['grip' + s].getWorldPosition(v).applyMatrix4(INV);
    worst(R, 'hand', Math.min(v.x - b.min.x, b.max.x - v.x, v.y - b.min.y, b.max.y - v.y, v.z - b.min.z, b.max.z - v.z), `${s} in ${k} ${at}`); }
  const [low, who] = lowest(m); worst(R, 'under', -low, `${who} ${at}`);
  const cur = places(m); if (m._pv) { const [d, w] = apart(cur, m._pv); worst(R, 'fast', d * (o.fps || 60), `${w} ${at}`); } m._pv = cur;
}
const base = (w) => ({ anim: 'idle', yaw: 0, speed: 0, look: null, id: 'x', hw: w ? w.id : null, held: w ? 'wpn_x' : null });
const MEL = (k) => HO.INFIST.has(k), grown = IN.apps.slice(0, 4);
"""

SECTIONS["holds"] = LOOK + r"""
const R = { kinds: {}, n: 0 };
for (const [i, w] of IN.weapons.entries()) for (const b of [i % 4, (i + 1) % 4]) {
  const m = body(grown[b]), s = base(w); go(m, s, 0.5, 30); const kind = m.arms.kind, melee = MEL(kind);
  if (!kind) { worst(R, 'none', 1, w.a); continue; }
  (R.kinds[kind] = R.kinds[kind] || new Set()).add(w.a);
  const L = [...(HO.CARRIES[kind] || []).map((c) => [c, null]), ['aim', 'aim']]; if (!melee) L.push(['awk', 'awk']);
  for (const [c, how] of L) for (const [an, sp] of how ? [[melee ? 'fight_stance' : 'aim', 0]] : [['idle', 0], ['walk', 1.35], ['run', 4.2]]) {
    Object.assign(s, { anim: an, speed: sp, wc: how ? 'low/' + c : c, wst: how === 'awk' ? ['awk', 0.7] : how ? ['aim'] : null, look: how ? [0.4, 1.45, -4] : null });
    const RR = how === 'awk' ? (R.wrong = R.wrong || {}) : R; m._pv = null; go(m, s, 0.7, 30); go(m, s, 0.5, 60, () => look(m, RR, `${kind} ${w.a} ${c} ${an} body${b}`)); R.n++;
  }
  m.dispose();
}
for (const k in R.kinds) R.kinds[k] = [...R.kinds[k]];
Object.assign(out, R);
"""

SECTIONS["strikes"] = LOOK + r"""
const R = { n: 0, names: new Set() }, FAR = { knife: 0.95, sword: 1.4, great: 1.45, chop: 1.2, axe: 1.2, club: 1.15, spear: 1.6, whip: 2.6, prod: 1.45, long: 1.25, pistol: 1.05, pistol2: 1.05, heavy: 1.2, none: 0.85 }, one = {};
for (const w of [null, ...IN.weapons]) {
  const a = w ? w.a : 'none'; one[a] = (one[a] || 0) + 1; if (one[a] > 2) continue;
  const m = body(grown[one[a] % 2 ? 0 : 1]), s = base(w); go(m, s, 0.5, 30); const kind = m.arms.kind || 'none';
  for (const nm of ST.strikesOf(kind, w && w.a)) for (const part of ['trunk', 'head', 'legs']) {
    if (!ST.strikeSuits(kind, w && w.a, nm, part)) continue;
    const Q = ST.STRIKES[nm], d = FAR[kind] || 0.95, T = new THREE.Vector3(0.03, { trunk: 1.12, head: 1.52, legs: 0.5 }[part], -(d - 0.13)), at = `${kind} ${a} ${nm} ${part}`; Object.assign(s, { anim: 'fight_stance', look: [0, 1.45, -3] });
    go(m, s, 0.7, 30); m._pv = null; m.arms.startSwing(w ? w.a : 'none', 0, { name: nm, wind: 0.3, auto: false, where: () => T }); go(m, s, 0.3, 60, () => look(m, R, at));
    m.arms.startSwing(w ? w.a : 'none', 0, { hit: true, where: () => T }); go(m, s, m.arms.swing.P.hit, 120, () => look(m, R, at, { fps: 120 })); m.group.updateMatrixWorld(true);
    let e = null; const A = m.arms, sw = A.swing;
    if (Q.whip || Q.go === 'reach') e = null;
    else if (A.w && !Q.foot) { const M = A.M, x = sw && sw.rev ? M.b + 0.7 : Q.go === 'butt' ? M.sx : M.tx * ((sw && sw.on) || Q.on || 1); v.set((kind === 'heavy' ? M.mx : x) / TX, Q.go === 'butt' ? M.sy / TX : kind === 'axe' ? M.ty / TX : kind === 'heavy' ? M.my / TX : 0, 0).applyMatrix4(A.w.group.matrixWorld); e = v.distanceTo(T); }
    else if (!A.w) { e = 9; for (const k of Q.foot ? ['ankleL', 'ankleR'] : ['gripL', 'gripR', 'elbowL', 'elbowR']) { m.j[k].getWorldPosition(v); e = Math.min(e, v.distanceTo(T)); } e = Math.max(0, e - (Q.foot ? 0.16 : 0.06)); }
    if (e !== null) worst(R, 'off', e, at); R.n++; R.names.add(nm);
    { const P = m.arms.swing.P; go(m, s, P.after + P.back + 0.1, 60, () => look(m, R, at)); } if (m.arms.swing) worst(R, 'stuck', 1, at);
  }
  m.dispose();
}
R.names = [...R.names]; Object.assign(out, R);
"""

# what they wear of it
SECTIONS["worn"] = LOOK + r"""
const R = { n: 0 }, one = {};
for (const w of IN.weapons) for (const b of [0, 1, 2, 3]) {
  const m = body(grown[b]), s = { anim: 'idle', yaw: 0, speed: 0, look: null, id: 'x', hw: null, hol: [w.id] }, pos = new THREE.Vector3(); one[w.a] = (one[w.a] || 0) + 1; if (one[w.a] > 8) { m.dispose(); continue; }
  for (const [an, sp] of [['idle', 0], ['walk', 1.4], ['run', 4.5]]) for (let i = 0; i < 40; i++) {
    Object.assign(s, { anim: an, speed: sp, mv: sp ? [sp, 0] : null }); pos.z -= sp / 40; m.update(1 / 40, s, { worldPos: pos, dist: 4 }); if (i < 14) continue; m.group.position.copy(pos); m.group.updateMatrixWorld(true);
    const h = m.arms && m.arms.hol.get(w.id); if (!h) { worst(R, 'nowhere', 1, w.a); break; }
    const M = HO.measures(h.w, 0.2), at = `${w.a} ${an} body${b}`, x1 = h.w.lash ? Math.min(M.f, 5.7) : M.f;
    for (const [k, mesh, q] of solids(m)) { if (!TRUNK.has(k) && !/^(hip|knee)/.test(k)) continue; INV.copy(mesh.matrixWorld).invert();
      for (let x = M.b; x <= x1; x += 0.5) { v.set(x / TX, 0, 0).applyMatrix4(h.w.group.matrixWorld).applyMatrix4(INV); worst(R, 'through', Math.min(v.x - q.min.x, q.max.x - v.x, v.y - q.min.y, q.max.y - v.y, v.z - q.min.z, q.max.z - v.z), `${k} ${at}`); } }
    for (const x of [M.b, x1]) { v.set(x / TX, 0, 0).applyMatrix4(h.w.group.matrixWorld); worst(R, 'ground', 0.05 - v.y, at); }
  }
  R.n++; m.dispose();
}
Object.assign(out, R);
"""

# a blow of each kind from ever further off: no hand, no head goes to and fro from one frame to the next
SECTIONS["steady"] = LOOK + r"""
const R = { n: 0, shaken: 0 }, a = new THREE.Vector3(), b = new THREE.Vector3(), seen = new Set();
for (const w of [null, ...IN.weapons]) {
  if (seen.has(w ? w.a : 'none')) continue; seen.add(w ? w.a : 'none');
  const m = body(grown[0]), s = base(w), H = []; go(m, s, 0.5, 30); const kind = m.arms.kind || 'none';
  for (const nm of ST.strikesOf(kind, w ? w.a : 'none')) for (const [part, y] of [['trunk', 1.12], ['head', 1.52], ['legs', 0.5]]) {
    if (!ST.strikeSuits(kind, w ? w.a : 'none', nm, part)) continue;
    for (const d of [0.65, 0.95, 1.3, 1.75, 2.2]) {
      const T = new THREE.Vector3(0.03, y, -(d - 0.13)); Object.assign(s, { anim: 'fight_stance', look: [0, 1.45, -3] }); m.arms.swing = null; go(m, s, 0.4, 30);
      m.arms.startSwing(w ? w.a : 'none', 0, { name: nm, wind: 0.3, auto: false, where: () => T }); go(m, s, 0.3, 60); m.arms.startSwing(w ? w.a : 'none', 0, { hit: true, where: () => T });
      const P = m.arms.swing.P, last = [0, 0, 0]; let top = 0; H.length = 0;
      go(m, s, P.hit + P.after, 60, () => { m.group.updateMatrixWorld(true); H.push([m.j.gripR, m.j.gripL, m.j.head].map((q) => q.getWorldPosition(new THREE.Vector3()))); });
      for (let i = 2; i < H.length; i++) for (let k = 0; k < 3; k++) { a.copy(H[i][k]).sub(H[i - 1][k]); b.copy(H[i - 1][k]).sub(H[i - 2][k]); const back = -a.dot(b) / Math.max(1e-4, Math.min(a.length(), b.length())); top = Math.max(top, Math.min(back, last[k])); last[k] = back; }
      R.n++; if (top > 0.02) R.shaken++; worst(R, 'shake', top, `${w ? w.a : 'none'} ${nm} ${part} at ${d}`);
    }
  }
  m.dispose();
}
Object.assign(out, R);
"""

SECTIONS["acts"] = LOOK + r"""
const R = { acts: 0 }, F = {}, one = {};
for (const w of IN.weapons) {
  one[w.a] = (one[w.a] || 0) + 1; const b = one[w.a] % 4, m = body(grown[b]), s = base(w); go(m, s, 0.5, 30); const kind = m.arms.kind, aim = { anim: MEL(kind) ? 'fight_stance' : 'aim', look: [0.4, 1.45, -4], wst: ['aim'] };
  if (one[w.a] === 1) for (const nm of HA.actsOf(kind)) {
    s.look = [0.4, 1.45, -4]; go(m, s, 0.4, 30); m._pv = null;
    for (let t = 0; t < 3.2; t += 1 / 40) { s.wa = t < 2.6 ? [nm, t, 2.6, R.acts] : null; m.update(1 / 40, s, { worldPos: O }); look(m, R, `${kind} ${w.a} ${nm} ${t.toFixed(1)}`, { fps: 40 }); }
    if (m.arms.act) worst(R, 'stuck', 1, `${kind} ${nm}`); R.acts++;
  }
  // drawn from where it is carried, and put away again
  if (one[w.a] === 1) { s.wa = null; Object.assign(s, { hw: null, hol: [w.id], anim: 'idle' }); go(m, s, 0.8, 30); if (!m.arms.hol.has(w.id)) worst(R, 'nowhere', 1, w.a); m._pv = null; Object.assign(s, { hw: w.id, hol: [], ...aim }); go(m, s, 0.9, 60, () => look(m, R, `${kind} ${w.a} draw`)); if (!m.arms.w || m.arms.draw) worst(R, 'stuck', 1, w.a + ' draw');
    Object.assign(s, { hw: null, hol: [w.id], anim: 'idle', wst: null }); go(m, s, 1.0, 60, () => look(m, R, `${kind} ${w.a} stow`)); if (m.arms.w || m.arms.stow) worst(R, 'stuck', 1, w.a + ' stow'); }
  // a reload, every one of them
  if (!w.st.ammo) { m.dispose(); continue; }
  Object.assign(s, { hw: w.id, hol: [], wa: null, anim: 'reload', look: [0, 1.45, -4], wst: null }); go(m, s, 0.8, 30); const heard = []; let L = 0;
  const parts = m.arms.w.parts, feed = RL.feedOf(w, parts), n = Math.min(6, w.st.mag || 1), dur = Math.max(1.2, w.st.rl || 2); m._pv = null;
  const was = Object.fromEntries(Object.entries(parts).map(([k, p]) => [k, p.position.clone()]));
  m.arms.startReload(dur, n, (k) => heard.push(k)); go(m, s, dur + 0.5, 60, () => { look(m, R, `${kind} ${w.a} reload ${feed}`); if (m.arms.prop) L++; });
  const G = F[feed] = F[feed] || { n: 0, of: new Set(), heard: new Set(), prop: 0 }; G.n++; G.of.add(w.a); heard.forEach((h) => G.heard.add(h)); G.prop += L > 0;
  if (m.arms.reload || m.arms.prop) worst(R, 'stuck', 1, w.a + ' reload');
  if (!heard.length) worst(R, 'silent', 1, w.a); const c = heard.filter((h) => h === 'shell_in').length, want = RL.trips(feed, RL.inHand(feed, n, dur)); if (want && c !== want) worst(R, 'rounds', Math.abs(c - want), `${w.a} ${feed} ${c} of ${want}`);
  for (const [k, p] of Object.entries(parts)) if (!k.startsWith('lash') && k !== 'drum') worst(R, 'home', p.position.distanceTo(was[k]), `${w.a} ${feed} ${k}`);
  m.dispose();
}
for (const G of Object.values(F)) { G.of = [...G.of]; G.heard = [...G.heard]; }
Object.assign(out, R, { feeds: F });
"""

# ------------------------------------------------------------------------------------------------ taking a blow
SECTIONS["hits"] = r"""
const R = { n: 0 }, rec = {}, D = [[0, 1], [0, -1], [1, 0], [-1, 0]];
for (const [d, dt] of DTS.entries()) for (const [q, part] of PARTS.entries()) {
  const m = body(IN.apps[0], 77), s = { anim: 'idle', yaw: 0, speed: 0, look: null, id: 'x' }, at = `${dt} ${part}`, f = part === 'back' || part === 'buttocks' ? 1 : [0, 0, 2, 3][(d + q) % 4]; go(m, s, 0.8, 30); m.group.updateMatrixWorld(true);
  const was = places(m), tr = []; let most = 0, prev = null;
  m.react('p', part, D[f], 0.6, dt, [], { f, g: 0.3, u: 0.5, v: 0.5 });
  for (let t = 0; t < 6; t += 1 / 30) { m.update(1 / 30, s, { worldPos: O }); m.group.updateMatrixWorld(true); const c = places(m); const [x, w] = apart(c, was); most = Math.max(most, x); if (t < 1.5) tr.push(c); const [low] = lowest(m); worst(R, 'under', -low, at); if (prev) { const [y, z] = apart(c, prev); worst(R, 'fast', y * 30, `${at} ${z} ${t.toFixed(2)}`); } prev = c; if (t > 5.9) worst(R, 'after', x, `${at} ${w}`); }
  if (!(R.least && R.least[0] <= most)) R.least = [+most.toFixed(3), at]; (rec[part] = rec[part] || {})[dt] = tr; R.n++; m.dispose();
}
// the same place, two kinds of harm: how far apart the two bodies are, at the most, in the first second and a half
const T = ['fist', 'blunt', 'cut', 'pierce', 'bullet_lo', 'bullet_hi', 'pellet', 'shock', 'whip', 'burn', 'cryo'], close = [];
for (const part of PARTS) for (let i = 0; i < T.length; i++) for (let k = i + 1; k < T.length; k++) { const a = rec[part][T[i]], b = rec[part][T[k]]; let d = 0; for (let t = 0; t < a.length; t++) d = Math.max(d, apart(a[t], b[t])[0]); close.push([+d.toFixed(3), `${part}: ${T[i]} / ${T[k]}`]); }
close.sort((a, b) => a[0] - b[0]); R.pairs = close.length; R.alike = close.filter((c) => c[0] < 0.06).length; R.closest = close.slice(0, 14); R.median = close[close.length >> 1][0];
// what is left of it: what the server says of them is to be seen, for as long as it says so
R.left = {};
for (const [name, [bd]] of Object.entries(IN.left)) {
  const pos = new THREE.Vector3(), mk = (b, walk) => { const m = body(IN.apps[0], 5), s = { anim: walk ? 'walk' : 'idle', yaw: 0, speed: walk ? 1.3 : 0, look: null, id: 'x', bd: b }, tr = []; pos.set(0, 0, 0); go(m, s, 1.5, 30, null, pos); for (let i = 0; i < 40; i++) { m.update(1 / 30, s, { worldPos: O }); m.group.updateMatrixWorld(true); tr.push(places(m)); } s.bd = null; go(m, s, 2.5, 30); m.group.updateMatrixWorld(true); const e = places(m); m.dispose(); return [tr, e]; };
  let far = 0, back = 0; for (const walk of [false, true]) { const [a, ea] = mk(bd, walk), [b, eb] = mk(null, walk); for (let i = 0; i < a.length; i++) far = Math.max(far, apart(a[i], b[i])[0]); if (!walk) back = apart(ea, eb)[0]; }
  R.left[name] = [+far.toFixed(3), +back.toFixed(3)];
}
Object.assign(out, R);
"""

# ------------------------------------------------------------------------------------------------ the server's events
# two people, the arsenal as the page has it, and what the server says to it
STAGE = r"""
const AR = await import('./weapons/index.mjs'), sent = [], scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(); cam.position.set(0, 1.6, 4); let sounds = 0, panes = 0, glazed = false;
// (a stand-in for the sound: every node of it takes everything)
const node = new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => 1 : k === 'then' ? undefined : k === 'getChannelData' ? () => new Float32Array(8) : k === 'currentTime' ? 0 : k === 'sampleRate' ? 44100 : node, apply: () => { sounds++; return node; }, set: () => true, construct: () => node });
const mk = (id, x, w, app) => { const model = body(app), last = { ...base(w), id }; model.group.position.set(x, 0, 0); scene.add(model.group); return { id, pos: [x, 0, 0], model, obj: model.group, last }; };
const base = (w) => ({ anim: w ? 'aim' : 'idle', yaw: 0, speed: 0, look: null, hw: w ? w.id : null, held: w ? 'wpn_x' : null });
const E = new Map([['a', mk('a', 0, IN.weapons[0], IN.apps[0])], ['b', mk('b', 1.4, null, IN.apps[1])]]), game = { scene, audio: node, link: { send: (m) => sent.push(m) }, player: { pos: [0, 0, 4], camera: cam }, settings: { gameplay: {} }, world: { get: (x, y) => y < 0 ? 1 : 0, getMeta: () => 0, raycast: (o, d, far, q) => { if (q && q.skip && !q.skip(2) && q.skip(1) && glazed) { panes++; return { point: [o.x + d.x * far / 2, o.y + d.y * far / 2, o.z + d.z * far / 2] }; } return null; } }, playerId: 'player',
  entities: { map: E, get: (id) => E.get(id), items: E, ents: E } };
(await import('./shapes.mjs')).setup([{ name: 'air', shape: 'air', tags: [] }, { name: 'stone', shape: 'cube', solid: 1, tags: [] }, { name: 'glass', shape: 'cube', solid: 1, tags: [] }]);
const ars = new AR.Arsenal(game); ars.init(scene); NW.setArsenal(ars); const errs = [], kinds = new Set(), t0 = {};
ars._entity = ars._entity.bind(ars); if (!ars._entity('a')) ars._entity = (id) => E.get(id) || null;
const step = (secs) => { for (let t = 0; t < secs; t += 1 / 30) { ars.update(1 / 30); for (const e of E.values()) { e.model.update(1 / 30, e.last, { worldPos: e.model.group.position, dist: 4 }); } } scene.updateMatrixWorld(true); };
const say = (m, how = 'onFx') => { kinds.add(m.kind || m.t); try { ars[how](m); } catch (e) { if (errs.length < 6) errs.push(`${m.kind || m.t} ${m.a || ''}: ${String(e.stack || e).slice(0, 260)}`); } };
"""

SECTIONS["events"] = STAGE + r"""
ars.get('nobody-knows-it'); step(0.1); let most = 0; glazed = true;
for (const w of IN.weapons) ars.learn(w);
for (const w of IN.weapons) {
  const gun = !!w.st.rng && !w.st.reach || !!w.st.rec; E.get('a').last = { ...base(w), id: 'a' }; step(0.25);
  const m = { t: 'fx', by: 'a', tid: 'b', w: w.id, a: w.a, dt: w.st.dt, pc: w.pc, pel: w.st.pel, beam: w.st.beam, smoke: w.st.smoke, el: w.el };
  if (HO.INFIST.has(E.get('a').model.arms.kind)) { say({ ...m, kind: 'npc_wind', s: 0.25, part: 'chest', df: 'parry' }); step(0.1); say({ ...m, kind: 'melee', hit: true, part: 'chest' }); say({ ...m, kind: 'npc_wind', s: 0.2 }); say({ ...m, kind: 'npc_wind', s: 0 }); say({ ...m, kind: 'melee', hit: false, parry: 'wood' }); say({ ...m, kind: 'melee', hit: false, why: 'dodged' }); }
  else { say({ ...m, kind: 'shot', from: [0, 1.4, 0], to: [1.4, 1.2, 0], hit: true }); say({ ...m, kind: 'shot', from: [0, 1.4, 0], to: [9, 1, 3], hit: false }); if (gun) say({ kind: 'jam', id: 'a', w: w.id }); }
  if (w.st.ammo) say({ kind: 'reload', id: 'a', w: w.id, time: 0.6, n: Math.min(6, w.st.mag || 1) });
  say({ t: 'hit', id: 'b', by: 'a', part: PARTS[most % PARTS.length], r: 'p', sev: 0.5, dt: w.st.dt, dir: [1, 0], ev: ['cry'], f: 0, u: 0.5, v: 0.5, n: 1, a: w.a }, 'onHit'); most++;
  step(0.35);
}
for (const dt of DTS) for (const part of ['head', 'chest', 'l_thigh']) { say({ t: 'hit', id: 'b', by: 'a', part, r: 'p', sev: 0.8, dt, dir: [1, 0], ev: ['cry'], f: 0, u: 0.5, v: 0.5, n: 2 }, 'onHit'); say({ t: 'hit', id: 'zzz', by: 'a', part, sev: 0.8, dt, dir: [1, 0], ev: [] }, 'onHit'); step(0.1); }
for (const mat of ['wood', 'stone', 'metal', 'glass', 'dirt', 'leaves', 'cloth', 'nothing']) { for (const [a, nm] of [['sword', null], ['shockstick', null], [null, 'pound'], [null, 'kick'], ['rifle', 'butt']]) say({ kind: 'bash', by: 'a', p: [0, 1.2, -1], s: 0.2, mat, w: null, a, nm, dt: a === 'shockstick' ? 'shock' : 'blunt', l: 1 }); step(0.3); }
for (const k of ['stone', 'clod', 'ice', 'brick', 'bottle', 'egg', 'fruit', 'whatever']) for (const hit of [true, false]) for (const tid of ['b', 'player']) { say({ kind: 'scoop', by: 'a', k, s: 0.1, l: hit ? 1 : 0 }); step(0.15); say({ kind: 'thrown', by: 'a', tid, k, s: 0.1, fl: 0.3, hit, part: 'chest', to: [2, 1, 0], l: hit ? 1 : 0 }); step(0.5); }
say({ kind: 'scoop', by: 'a', k: 'stone', s: 0.1, l: 0 }); step(0.2);
say({ kind: 'arc', from: [0, 1, 0], to: [1, 1, 0] }); say({ kind: 'slam', id: 'b', k: 0.8 }); say({ kind: 'purse', id: 'b', to: 'player', n: 5 }); say({ kind: 'purse', id: 'b', to: 'a', n: 5 }); say({ kind: 'vomit', id: 'b' }); say({ kind: 'cough', id: 'b', k: 0.8, b: 1 }); say({ kind: 'cough', id: 'player', k: 0.4 }); say({ kind: 'cough', id: 'zzz' }); say({ kind: 'scrub', id: 'a', p: [0.4, 0, 0.2], s: 1, c: 0, k: 0.6 }); say({ kind: 'scrub', id: 'zzz', p: [90, 0, 0], s: 3, c: 2 }); say({ kind: 'scrub' }); say({ kind: 'drop_held', id: 'a', k: 'wpn_club', why: 'hurt' }); say({ kind: 'kicked', by: 'a', id: 'i9', s: 0.34, p: [0.5, 0, 0] });
E.get('b').last.fi = 0.8; step(1.2); const burning = ars.group.children.length; say({ kind: 'doused', id: 'b' }); E.get('b').last.fi = undefined; for (const k of ['slam', 'doused', 'jam', 'reload', 'drop_held', 'kicked', 'purse', 'melee', 'npc_wind', 'vomit', 'shot', 'bash', 'scoop', 'thrown']) say({ kind: k, id: 'gone', by: 'gone', tid: 'gone', from: [0, 0, 0], to: [1, 0, 0] });
const busy = ars.fx.length; await new Promise((r) => setTimeout(r, 600)); step(8);
Object.assign(out, { errs, panes, kinds: [...kinds], sounds, busy, burning, left: ars.fx.length, children: ars.group.children.length, asked: sent.some((m) => m.t === 'wspec' && m.ids.includes('nobody-knows-it')) });
"""


# ------------------------------------------------------------------------------------------------ what is left on the ground
SECTIONS["stains"] = STAGE + r"""
const ST = await import('./weapons/stains.mjs'), SH = await import('./shapes.mjs'), B = Object.fromEntries(IN.blocks.map((b, i) => [b.name, i])), R = out, { DROPS, POOL, SPRAY, WALL, FOOT, SMEAR, N } = ST; SH.setup(IN.blocks);
const by = (sh) => IN.blocks.findIndex((b) => b.shape === sh), slab = by('slab'), stairs = by('stairs'), carpet = by('carpet'), layer = by('layer'), fence = by('fence'), table = by('table'), water = by('liquid'), stone = B.stone;
const row = (id, k, r, ml, a = 1.1, x = 0.4, z = 0.6) => ({ id, k, x, y: 0, z, u: k === WALL && a < 2 ? z : x, v: k === WALL ? 1.4 : z, r, a: k === WALL ? 3 : a, ml });
const some = [[POOL, 0.05, 8], [POOL, 0.12, 60], [POOL, 0.3, 450], [POOL, 0.8, 3200], [POOL, 1.2, 4500], [DROPS, 0.4, 1], [DROPS, 1.15, 6], [DROPS, 2.3, 30], [SPRAY, 0.5, 4], [SPRAY, 1.6, 20], [SPRAY, 2.4, 36], [WALL, 0.18, 8], [WALL, 0.55, 44], [FOOT, 1, 0.2], [FOOT, 0.3, 0.2], [SMEAR, 1.15, 14], [SMEAR, 0.4, 2]];
const flat = (x, y) => (y < 0 ? stone : 0), W = (get) => ({ get, getMeta: (x, y, z) => (get.meta ? get.meta(x, y, z) : 0), lightAt: () => [15, 0] });
R.n = 0; R.size = {};
for (let id = 1; id <= 40; id++) for (const [k, r, ml] of some) {
  const s = row(id, k, r, ml, id * 0.7), at = `${k} r ${r} #${id}`, c = ST.splat(s), again = JSON.stringify(ST.splat(s)) === JSON.stringify(c), other = JSON.stringify(ST.splat({ ...s, id: id + 1000 })) === JSON.stringify(c); R.n++;
  if (!again) worst(R, 'changes', 1, at); if (other && c.length > 12 && k !== FOOT) worst(R, 'twins', 1, at); if (!c.length) worst(R, 'nothing', 1, at);
  if (new Set(c.map((q) => q[0] + ',' + q[1])).size !== c.length) worst(R, 'twice', 1, at);
  if (k === POOL && r > 0.1) { const thick = c.filter((q) => Math.hypot((q[0] + 0.5) / N - s.u, (q[1] + 0.5) / N - s.v) < r * 1.6).length / N / N / (Math.PI * r * r); worst(R, 'more', thick, at); worst(R, 'less', 1 / thick, at); }
  for (const q of c) { if (!(q[2] > 0.3 && q[2] <= 1)) worst(R, 'tone', q[2], at); worst(R, 'late', q[3], at); worst(R, 'far', Math.hypot((q[0] + 0.5) / N - s.u, (q[1] + 0.5) / N - s.v) - (k === FOOT ? 0.2 : k === POOL ? r * 1.9 + 0.1 : k === WALL ? r * 3.4 + 0.2 : r + 0.55), at); }
  // rectangles: every texel once, and none that is not in it
  const L = ST.rects(c.map((q) => [...q, 0])), seen = new Map(); for (const q of L) for (let x = q[0]; x < q[2]; x++) for (let y = q[1]; y < q[3]; y++) { const h = x + ',' + y; if (seen.has(h)) worst(R, 'doubled', 1, at); seen.set(h, q[4]); }
  if (seen.size !== c.length || c.some((q) => seen.get(q[0] + ',' + q[1]) !== q[2])) worst(R, 'covers', Math.abs(seen.size - c.length) + 1, at); if (c.length > 60) worst(R, 'pieces', L.length / c.length, at);
}
// ---- on what is really there: under every texel of it is something, and over it nothing
const inside = (w, x, y, z) => { const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), id = w.get(i, j, k); return id > 0 && (SH.visualBoxes(id, w.getMeta(i, j, k), (a, b) => Math.max(0, w.get(i + a, j, k + b))) || []).some((b) => x - i > b[0] && x - i < b[3] && y - j > b[1] && y - j < b[4] && z - k > b[2] && z - k < b[5]); };
const G = { flat, slab: (x, y) => (y < 0 ? stone : y === 0 && x >= 1 ? slab : 0), stairs: (x, y) => (y < 0 ? stone : y === 0 && x >= 1 ? stairs : 0), carpet: (x, y) => (y < 0 ? stone : y === 0 && x >= 1 ? carpet : 0), snow: (x, y) => (y < 0 ? stone : y === 0 ? layer : 0),
  fence: (x, y) => (y < 0 ? stone : y === 0 && x === 1 ? fence : 0), table: (x, y, z) => (y < 0 ? stone : y === 0 && x === 1 && z === 0 ? table : 0), down: (x, y) => (y < (x >= 1 ? -1 : 0) ? stone : 0), pit: (x, y) => (y < (x >= 1 ? -4 : 0) ? stone : 0), pond: (x, y) => (y < 0 ? (x >= 1 ? water : stone) : 0), block: (x, y) => (y < (x >= 1 ? 1 : 0) ? stone : 0) };
R.on = {};
for (const [name, get] of Object.entries(G)) for (const [k, r, ml] of some) for (let id = 1; id <= 8; id++) {
  if (k === WALL) continue; const w = W(get); if (name === 'stairs') get.meta = () => id % 4; const s = row(id * 7, k, r, ml, -Math.PI / 2 + (id - 4) * 0.2, 0.55, 0.45), at = `${name} ${k} r ${r} #${id * 7}`, L = ST.lay(s, w), O = (R.on[name] = R.on[name] || {}); if (L.holes) worst(R, 'gaps', 1, at);
  if (name === 'snow') s.y = 1 / 16;
  for (const q of L.list) for (const [gx, gy] of [[q[0] + 0.5, q[1] + 0.5], [q[2] - 0.5, q[3] - 0.5], [((q[0] + q[2]) >> 1) + 0.5, ((q[1] + q[3]) >> 1) + 0.5]]) { const x = gx / N, z = gy / N; if (!inside(w, x, q[6] - 0.004, z)) worst(R, 'floats', 1, at + ' at ' + [x, q[6], z].map((c) => c.toFixed(2))); if (inside(w, x, q[6] + 0.004, z)) worst(R, 'under', 1, at + ' at ' + [x, q[6], z].map((c) => c.toFixed(2))); if (x > 1) { const h = q[6].toFixed(2); (O[k] = O[k] || {})[h] = (O[k][h] || 0) + 1; } }
}
// ---- a wall, with a gap in it and a block that stands before it; and one that is not there yet
{
  const get = (x, y, z) => (y < 0 ? stone : z === 3 && y < 3 && !(x === 1 && y === 1) ? stone : z === 2 && x === -1 && y === 0 ? stone : 0), s = { ...row(5, WALL, 0.56, 44), x: 0.5, y: 1.5, z: 3, u: 0.5, v: 1.5, a: 3 }, L = ST.lay(s, W(get)); let bad = 0, n = 0;
  for (const q of L.list) for (let x = q[0]; x < q[2]; x++) for (let y = q[1]; y < q[3]; y++) { const i = Math.floor((x + 0.5) / N), j = Math.floor((y + 0.5) / N); n++; if (i === 1 && j === 1 || i === -1 && j === 0 || j < 0 || j > 2) bad++; }
  R.wall = [L.side, n, bad, L.list[0][6]]; const M = ST.lay(row(9, SPRAY, 2.4, 36, -Math.PI / 2), W((x, y) => (x >= 1 ? -1 : flat(x, y)))); R.unloaded = [M.holes, M.list.length > 0];
}
// ---- the page's own: told of it, washing, letting go, a block from under it, no blood wanted
const shared = new Proxy({}, { get: (t, k) => (t[k] = t[k] || { value: /Color|Dir/.test(String(k)) ? new THREE.Vector3(0, 1, 0) : 0.5 }) }), listeners = []; let hole = false, far = 16, gotAt = 0;
const w = game.world = { get: (x, y, z) => (x >= far ? -1 : hole && x === 2 && z === 2 && y === -1 ? 0 : flat(x, y)), getMeta: () => 0, lightAt: () => [15, 3], raycast: () => null, listeners, materials: { shared } };
game.env = { clock: { t: 500, scale: 1 }, get clockAt() { return gotAt; } }; gotAt = performance.now(); const S = ars.stains, meshes = () => S.group.children.length, tex = () => { let n = 0; for (const c of S.cells.values()) if (c.mesh) n += c.mesh.geometry.instanceCount; return n; }, laid = () => { let n = 0; for (const s of S.items.values()) n += s.laid ? s.laid.list.length : 0; return n; }, tell = (m) => { try { S.on({ t: 'stains', now: 500, ...m }); } catch (e) { errs.push(String(e.stack || e).slice(0, 260)); } };
const q = (id, k, x, z, r, ml, wash = 0, a = 1) => [id, k, x, 0, z, r, k === WALL ? 3 : a, 499, 0, 'n1', wash, ml]; tell({ all: [] }); step(0.2); const none = meshes();
tell({ add: [q(1, POOL, 2.5, 2.5, 0.2, 200), q(2, SPRAY, 4, 4, 1.4, 14), q(3, DROPS, 9, 3, 1.1, 5), q(4, POOL, -3, 2, 0.1, 40), q(5, SPRAY, 15.4, 3, 2.2, 20, 0, -Math.PI / 2)] }); step(0.6);
R.page = { none, meshes: meshes(), cells: S.cells.size, same: tex() === laid() && tex() > 30, now: +S.mat.u.uNow.value.toFixed(1) }; const L1 = S.items.get(1).laid, T1 = tex();
tell({ add: [q(1, POOL, 2.5, 2.5, 0.2, 200, 0.4)] }); step(0.4); R.page.washed = S.items.get(1).laid === L1 && S.items.get(1).w === 0.4 && tex() === T1; tell({ add: [q(1, POOL, 2.5, 2.5, 0.3, 450, 0)] }); step(0.4); R.page.grows = S.items.get(1).laid.list.length !== L1.list.length || S.items.get(1).laid !== L1;
const H1 = S.items.get(5).holes; far = 99; step(4.5); R.page.loads = [H1, S.items.get(5).holes]; hole = true; for (const f of listeners) f(2, -1, 2, 0, 0, stone); step(0.4); const g1 = S.items.get(1).laid.list; R.page.dug = g1.every((c) => c[0] / N >= 3 || c[2] / N <= 2 || c[1] / N >= 3 || c[3] / N <= 2);
game.settings.gameplay.gore = false; step(0.2); R.page.off = S.group.visible; game.settings.gameplay.gore = true; step(0.2); R.page.back = S.group.visible; const s0 = sounds, f0 = ars.fx.length; say({ kind: 'scrub', id: 'a', p: [0.4, 0, 0.2], s: 1, c: 0, k: 1 }); R.page.scrub = [ars.fx.length - f0, sounds - s0]; step(1.5); R.page.settles = ars.fx.length;
tell({ del: [1, 2, 3, 99] }); step(0.4); R.page.left = [S.size, meshes()]; tell({ all: [q(7, POOL, 0, 0, 0.2, 100)] }); step(0.4); R.page.anew = [S.size, meshes(), S.items.get(7).on < -1e5]; tell({ del: [7] }); step(0.4); R.page.gone = [S.size, S.cells.size, meshes()]; S.dispose(); R.page.listens = listeners.length; R.errs = errs; R.life = ST.LIFE;
"""


# ------------------------------------------------------------------------------------------------ what a wound goes on doing
SECTIONS["wounds"] = STAGE + r"""
const KIN = ['bruise', 'welt', 'cut', 'stab', 'gsw', 'exit', 'pellet', 'burn', 'shock', 'flare', 'frost', 'chem', 'bite', 'scar_line', 'scar_dot', 'scar_round', 'scar_burn'], NUM = (k) => (k.startsWith('scar') ? 100 + ['scar_line', 'scar_dot', 'scar_round', 'scar_burn'].indexOf(k) : KIN.indexOf(k));
// the face as it is painted (folk/face.js: 64 x 64), with what a blow has left of it; what differs is counted in texels of the 16 x 16 a wound is painted on
const look = (m, st = {}) => { const F = m.face; F.st = { expr: [st.expr || 'neutral', st.expr ? 0.9 : 0], open: 1, talk: 0, blush: 0, hurt: st.hurt || {} }; F.t = 1; F.key = ''; F.show(4, null); return Array.from(F.img.data); };
const other = (a, b, ok = () => true, least = 18) => { let n = 0; for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) { const i = (y * 64 + x) * 4; if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > least && ok(x, y)) n++; } return n / 16; };
// ---- the face: every kind of mark, wherever it is, fresh or going: there to be seen, gone when it has healed, and no eye lost to a wound beside it
{
  const R = out.face = { n: 0, least: [99, ''] }, SPOT = { brow: [0.5, 0.37], eyeR: [0.28, 0.615], eyeL: [0.72, 0.615], nose: [0.5, 0.76], lip: [0.5, 0.88], cheek: [0.8, 0.82], chin: [0.42, 0.98] };
  IN.apps.forEach((app, b) => {
    const m = body(app), F = m.face, eyes = (x, y) => { const q = Math.abs(x - 31.5); return y >= F.T && y < F.bot && q >= F.gap && q < F.gap + F.W; }, clean = look(m), bare = !(app.hairstyle || {}).facial || app.hairstyle.facial === 'none';
    for (const [sp, uv] of Object.entries(SPOT)) for (const k of KIN) for (const [stage, bleeding, dressed] of [[0, 1, 0], [0, 0, 0], [0.5, 0, 0], [0.4, 0, 1]]) {
      m.setMarks([[0, NUM(k), 0.7, 0, uv[0], uv[1], 0.4, stage, bleeding, dressed]], R.n + 1); const p = look(m), d = other(p, clean), at = `${k} ${sp} body${b} ${stage}${bleeding ? ' bleeding' : ''}${dressed ? ' dressed' : ''}`; R.n++;
      if (!k.startsWith('scar') && d < R.least[0]) R.least = [d, at];
      if (k.startsWith('scar') && !sp.startsWith('eye') && bare && !other(p, clean, undefined, 5)) worst(R, 'scar', 1, at);
      if (!sp.startsWith('eye') && !bleeding && (dressed ? sp !== 'brow' : k === 'bruise' || k === 'stab' || k === 'gsw')) worst(R, 'eyes', other(p, clean, eyes), at);
    }
    m.setMarks([], 0); worst(R, 'left', other(look(m), clean), `body${b}`);
    // the eyes swollen shut, the jaw broken, blood out of the nose and the mouth
    for (const [e, ok] of [['l', (x) => x < 32], ['r', (x) => x > 31]]) { const p = look(m, { hurt: { e } }); worst(R, 'side', other(p, clean, ok), `${e} body${b}`); if (!(R.shut && R.shut[0] <= other(p, clean))) R.shut = [other(p, clean), `${e} body${b}`]; }
    for (const [nm, st, was] of [['hang', { hurt: { j: 1 } }, {}], ['gape', { expr: 'scream', hurt: { j: 1 } }, { expr: 'scream' }], ['nose', { hurt: { f: 'n' } }, {}], ['mouth', { hurt: { f: 'm' } }, {}]]) { const d = other(look(m, st), look(m, was)); if (!(R[nm] && R[nm][0] <= d)) R[nm] = [d, `body${b}`]; }
    // (and through the snapshot, as it comes)
    const s = { anim: 'idle', yaw: 0, speed: 0, look: null, id: 'x', bd: { e: 'lr', j: 1, f: 'nm' } }; go(m, s, 0.3); if (!/,lr,1,(nm|mn),/.test(F.key)) worst(R, 'told', 1, `body${b}: ${F.key}`);
    go(m, { ...s, dead: true, bd: null }, 0.3); if (!/,lr,/.test(F.key)) worst(R, 'dead', 1, F.key); m.dispose();
  });
}
// ---- a place on the skin is the same place to the eye that aims at it and to the mark that is left there
{
  const R = out.place = { n: 0, hid: 0 }, ray = new THREE.Vector3();
  for (const app of IN.apps) {
    const m = body(app); go(m, { anim: 'idle', yaw: 0, speed: 0, look: null, id: 'x' }, 0.5); m.group.updateMatrixWorld(true);
    for (const part of ['head', 'neck', 'chest', 'back', 'abdomen', 'pelvis', 'buttocks', 'l_upper_arm', 'r_forearm', 'l_thigh', 'r_shin']) for (const f of part === 'back' || part === 'buttocks' ? [1] : part === 'head' || part === 'neck' ? [0, 1, 2, 3] : /chest|abdomen|pelvis/.test(part) ? [0] : [0, 1]) for (const a of [0.2, 0.5, 0.8]) for (const c of [0.15, 0.5, 0.8]) {
      if (part === 'neck' && c < 0.6) continue; const p = m.skinPoint({ part, f, u: a, v: c }, new THREE.Vector3(), u).clone(); ray.copy(u).negate(); const q = m.partAt(p.addScaledVector(u, 0.6), ray); R.n++;
      if (!q || q.part !== part || q.face !== f) { R.hid++; if (part === 'back') worst(R, 'back', 1, `${JSON.stringify(q)} for back ${a} ${c}`); continue; }
      worst(R, 'off', Math.max(Math.abs(q.u - a), Math.abs(q.v - c)), `${part} ${f} ${a} ${c}: ${q.u} ${q.v}`);
    }
    m.dispose();
  }
}
// ---- every sign of a hit inside, on every body: it moves them, the hands are where it hurts, nobody in the ground, and they stand again as they stood
{
  const R = out.signs = { n: 0 }, WHERE = { eyes: ['head', 0, 0.5, 0.42], choke: ['neck', 0, 0.5, 0.5], jaw: ['head', 0, 0.5, 0.85], nosebleed: ['head', 0, 0.5, 0.7] };
  const ROW = [['organ:eyes', 'head', 0], ['choke', 'neck', 0], ['artery', 'neck', 3], ['artery', 'r_upper_arm', 0], ['artery', 'r_thigh', 0], ['organ:heart', 'chest', 0], ['fracture:jaw', 'head', 0], ['organ:lungs', 'chest', 0], ['nosebleed', 'head', 0], ['organ:liver', 'abdomen', 0]];
  IN.apps.forEach((app, b) => { for (const [ev, part, f] of ROW) for (let pick = 0; pick < 2; pick++) {
    const m = body(app, 40 + b), s = { anim: 'idle', yaw: 0, speed: 0, look: null, id: 'x' }, at = `${ev} ${part} ${pick} body${b}`; go(m, s, 0.8, 30); m.group.updateMatrixWorld(true); const was = places(m); let most = 0, near = 9, held = 0;
    m.react('p', part, [0, 1], 0.7, part === 'head' ? 'blunt' : 'pierce', ['cry', ev], { f, g: 0.2, u: 0.5, v: 0.5, pick }); const top = m.rx.progs[m.rx.progs.length - 1], id = top && top.P && top.P.id, key = String(id).split('.')[1]; if (!String(id).startsWith('sign.')) worst(R, 'not', 1, at + ' ' + id);
    const w = WHERE[key] || [part, f, 0.5, 0.5], T = (top && top.P.T) || 0;
    for (let t = 0; t < 7; t += 1 / 30) { m.update(1 / 30, s, { worldPos: O }); m.group.updateMatrixWorld(true); most = Math.max(most, apart(places(m), was)[0]); const [low] = lowest(m); worst(R, 'under', -low, at + ' ' + t.toFixed(2));
      const p = m.skinPoint({ part: w[0], f: w[1], u: w[2], v: w[3] }, v); let d = 9; for (const k of ['gripL', 'gripR']) d = Math.min(d, m.j[k].getWorldPosition(u).distanceTo(p)); near = Math.min(near, d); if (t > 0.3 && t < T - 0.5 && d < 0.24) held += 1 / 30; }
    worst(R, 'reach', near, at); if (!(R.least && R.least[0] <= most)) R.least = [+most.toFixed(3), at]; if (!(R.held && R.held[0] <= held / Math.max(0.1, T - 0.8))) R.held = [+(held / Math.max(0.1, T - 0.8)).toFixed(2), at]; worst(R, 'after', apart(places(m), was)[0], at); R.n++; m.dispose();
  } });
}
// ---- coughing, blood with it or none; an artery, from beat to beat, until it is bound; what still bleeds, dripping
{
  const R = out.bleed = {}, B = E.get('b'), M = B.model; ars._distTo = () => 3; for (const e of E.values()) e.dist = 3; step(0.6); M.group.updateMatrixWorld(true);
  const seen = (secs, each) => { let most = 0, sum = 0, was = 0; for (let t = 0; t < secs; t += 1 / 30) { if (each) each(t); step(1 / 30); const n = ars.fx.length; if (n > was) sum += n - was; was = n; most = Math.max(most, n); } return [most, sum]; };
  const stood = places(M), far = () => apart(places(M), stood)[0]; let most = 0, s0 = sounds;
  say({ kind: 'cough', id: 'b', k: 0.8, b: 1 }); R.cough = seen(3.4, () => { most = Math.max(most, far()); }); await new Promise((r) => setTimeout(r, 60)); R.bent = +most.toFixed(3); R.heard = sounds - s0; step(4); R.stands = +far().toFixed(3);
  say({ kind: 'cough', id: 'b', k: 0.4 }); R.dry = seen(3); step(3); say({ kind: 'cough', id: 'player', k: 1, b: 1 }); say({ kind: 'cough', id: 'nobody', k: 1, b: 1 }); say({ kind: 'cough' }); step(3);
  B.last.uncon = true; const lay = M.rx.n; say({ kind: 'cough', id: 'b', k: 0.8, b: 1 }); R.out = M.rx.n - lay; B.last.uncon = false; step(4);
  B.last.bd = { x: [['neck', 3, 0.5, 0.5, 0.9]] }; R.spurt = seen(3); B.last.bd = { x: [['neck', 3, 0.5, 0.5, 0.2]] }; R.weak = seen(3); game.settings.gameplay.gore = false; step(2); R.none = seen(2); game.settings.gameplay.gore = true;
  B.last.bd = undefined; step(3); R.bound = seen(2); const worn = (mk, v) => { B.last.mk = mk; B.last.mkv = v; }; worn([[2, 2, 0.8, 0, 0.5, 0.4, 0, 0, 1, 0]], 1); step(0.1); R.drip = seen(6); worn([[2, 2, 0.8, 0, 0.5, 0.4, 0, 0.2, 0, 1]], 2); step(3); R.dressed = seen(3); for (const e of E.values()) e.dist = 40; worn([[2, 2, 0.8, 0, 0.5, 0.4, 0, 0, 1, 0]], 3); step(2); R.off = seen(2);
  worn([], 4); step(3); R.left = [ars.fx.length, ars.group.children.length]; R.errs = errs;
}
"""

# ------------------------------------------------------------------------------------------------ out of reach
SECTIONS["barred"] = STAGE + r"""
const R = { n: 0, threw: 0, late: 0, blows: 0 }, FR = 1 / 60, hand = new THREE.Vector3(), goal = new THREE.Vector3(), was = new THREE.Vector3(), one = {};
for (const w of IN.weapons) ars.learn(w);
const tick = () => { for (const e of E.values()) e.model.update(FR, e.last, { worldPos: e.model.group.position, dist: 4 }); scene.updateMatrixWorld(true); ars.update(FR); scene.updateMatrixWorld(true); };
const old = new Set(), air = () => { const f = ars.fx.find((q) => q.obj && q.obj.userData.flung && q.obj.visible && !old.has(q.obj)); return f ? f.obj : null; };      // (old: what is still lying about from before)
const stand = (id, x, y, z, yaw, w, app) => { const o = E.get(id); if (o) { scene.remove(o.model.group); o.model.dispose(); } const e = mk(id, x, w, app); e.model.group.position.set(x, y, z); e.pos = [x, y, z]; e.last.yaw = 0; e.model.group.rotation.y = yaw; E.set(id, e); return e; };
const ends = (m) => { const M = HO.measures(m.arms.w, 0.2), g = m.arms.w.group.matrixWorld, x1 = m.arms.lash ? Math.min(M.f, 5.7) : M.f; return [M.b, x1].map((x) => new THREE.Vector3(x / TX, 0, 0).applyMatrix4(g)); };
const WHAT = ['stone', 'clod', 'ice', 'brick', 'bottle', 'egg', 'fruit'], PT = ['chest', 'head', 'l_thigh', 'r_forearm'];
// something off the ground, and thrown: at somebody on the level, or up on something
let q = 0;
for (const a of [null, 'knife', 'sword', 'machete', 'club', 'mace', 'baton', 'whip', 'shockstick', 'pistol', 'smg']) for (let b = 0; b < 4; b++) for (const up of b ? [0] : [0, 3]) {
  const w = a ? IN.weapons.filter((x) => x.a === a)[b % IN.weapons.filter((x) => x.a === a).length] : null, A = stand('a', 0, 0, 0, 0, w, IN.apps[b]), B = stand('b', 0.2, up, up ? -3 : -5, Math.PI, null, IN.apps[(b + 1) % 4]), m = A.model, l = w ? 1 : 0, side = l ? 'gripL' : 'gripR';
  const k = WHAT[q++ % 7], part = PT[q % 4], at = `${a || 'nothing'} body${b}${up ? ' up' : ''} ${k}`; A.last.anim = 'idle'; A.last.look = [0.2, up + 1.4, up ? -3 : -5]; for (let i = 0; i < 40; i++) tick();
  say({ kind: 'scoop', by: 'a', k, s: 0.43, l }); let low = 9, had = 9, shaken = null;
  for (let t = 0; t < 0.95; t += FR) {
    A.last.wp = ['scoop', t, 0, l ? -1 : 1]; tick(); m.j[side].getWorldPosition(hand); low = Math.min(low, hand.y); const h = ars.barred.held.get('a'); if (h) { had = Math.min(had, t); if (h.o.parent !== m.j[side]) worst(R, 'other', 1, at); }
    const [lo, who] = lowest(m); worst(R, 'under', -lo, `${who} ${at}`); if (m.arms.w) for (const e of ends(m)) worst(R, 'ground', -e.y, at);
    const c = places(m); if (shaken) { const [d, j] = apart(c, shaken); worst(R, 'fast', d * 60, `${j} ${at} ${t.toFixed(2)}`); } shaken = c;
  }
  worst(R, 'high', low, at); if (!(Math.abs(had - 0.43) < 0.05)) { R.late++; R.lateat = `had ${had.toFixed(2)} ${at}`; }
  A.last.wp = null; for (const f of ars.fx) if (f.obj) old.add(f.obj);
  const on = ars._whereOn('b', { part }), fl = 0.4; say({ kind: 'thrown', by: 'a', tid: 'b', k, s: 0.42, fl, hit: true, part, to: [0.2, up + 1.2, -5], l }); let seen = null, dl = 0;
  for (let t = 0; t < 0.42 + fl + 0.1; t += FR) {
    const o0 = air(); m.j[side].getWorldPosition(hand); tick(); const o = air(); if (!o || o0 && o !== o0) { if (o0) { goal.copy(on()); worst(R, 'wide', Math.max(0, seen.distanceTo(goal) - 13 * FR * 1.5), at); break; } continue; }
    if (!seen) { seen = o.position.clone(); worst(R, 'from', Math.min(seen.distanceTo(hand), seen.distanceTo(m.j[side].getWorldPosition(was))), at); R.threw++; } else { worst(R, 'jump', o.position.distanceTo(seen) * 60, at); seen.copy(o.position); }
    dl = t;
  }
  if (Math.abs(dl - 0.42 - fl) > 0.06) { R.late++; R.lateat = `there ${dl.toFixed(2)} ${at}`; } for (let i = 0; i < 40; i++) tick(); R.n++;
}
// a blow on a flat thing in the way, from as far off as they strike it from: it gets there, and nothing goes on through it
for (const w of [null, ...IN.weapons]) {
  const a = w ? w.a : 'none', kind = w ? IN.kind[a] : 'fists'; one[a] = (one[a] || 0) + 1; if (one[a] > 2) continue;
  for (const nm of !w ? ['pound', 'kick', 'shove'] : kind === 'knife' ? ['pound', 'kick'] : [IN.butt[kind] || null, 'kick']) for (let rep = 0; rep < (nm ? 1 : 3); rep++) {
    const [off, high] = IN.blow[nm || kind], A = stand('a', 0, 0, 0, 0, w, IN.apps[(one[a] + rep) % 4]), m = A.model, y = Math.min(high, 1.9), at = `${a} ${nm || 'blow'}`, p = new THREE.Vector3(0.04, y, -off); E.delete('b');
    A.last.anim = 'fight_stance'; A.last.look = [0, 1.4, -off]; for (let i = 0; i < 40; i++) tick();
    say({ kind: 'bash', by: 'a', p: p.toArray(), s: 0.42, mat: 'wood', w: nm ? null : w && w.id, a: nm === 'kick' || nm === 'pound' ? null : w && w.a, dt: 'blunt', nm, l: w ? 1 : 0 });
    let near = 9, when = 0, through = 0, at1 = at;
    for (let t = 0; t < 0.75; t += FR) {
      tick(); let d = 9, z = 0; const S = m.arms.swing;
      if (nm === 'kick') { for (const k of ['ankleL', 'ankleR']) { m.j[k].getWorldPosition(v); d = Math.min(d, v.distanceTo(p) - 0.14); z = Math.min(z, v.z); } } else if (!w || nm === 'pound') { for (const k of ['gripL', 'gripR']) { m.j[k].getWorldPosition(v); d = Math.min(d, v.distanceTo(p) - 0.1); z = Math.min(z, v.z); } } else {
        const [e0, e1] = ends(m), D = e1.clone().sub(e0), u0 = Math.max(0, Math.min(1, p.clone().sub(e0).dot(D) / D.lengthSq())); d = e0.clone().addScaledVector(D, u0).distanceTo(p); if (m.arms.lash) d = Math.min(d, 0.1); if (a === 'axe') d -= Math.abs(HO.measures(m.arms.w, 0.2).ty) * m.s; z = Math.min(e0.z, e1.z); }
      if (d < near - 1e-3) { near = d; when = t; } if (t > 0.36 && t < 0.5) { if (-off - z > through) { through = -off - z; at1 = `${at} ${t.toFixed(2)}`; } }
    }
    worst(R, 'short', Math.max(0, near), at); worst(R, 'into', through, at1); if (!m.arms.lash) worst(R, 'due', Math.abs(when - 0.42), at); R.blows++;
  }
}
for (let i = 0; i < 480; i++) tick();
Object.assign(out, R, { errs, left: ars.fx.length, held: ars.barred.held.size });
"""


def run(sections, verbose=False):
    from sentient.ai import aftermath as AF, melee as ML, outofreach as OOR
    data = {"apps": bodies(), "weapons": weapons(), "near": AF.NEAR, "turn": {p + str(f): AF.turned(p, f) for p in AF.SPOT for f in range(4)}, "ends": AF.ENDS, "between": AF.BETWEEN}
    data["left"] = left_over()
    data["inside"] = hits_inside()
    data["blow"], data["butt"] = OOR.BLOW, OOR.BUTT
    from sentient.ai import shocked as SHK
    data["volt"] = {k: [v[1], v[2]] for k, v in SHK.MODES.items()}
    from sentient.world import blocks as BK
    data["blocks"] = [{k: b.get(k) for k in ("name", "shape", "solid", "opaque", "pass", "tags", "furniture", "light")} for b in BK.BLOCKS]
    data["kind"] = {w["a"]: ML.kind_of({"k": "wpn_" + w["a"], "n": 1, "w": w}) for w in data["weapons"]}
    from sentient.sim import creatures as C
    data["beasts"] = [{"id": "c%d" % i, "type": "creature", "sp": k, "model": v[6], "w": v[0], "h": v[1], "coat": "#%02x%02x%02x" % tuple(v[7]), "size": 1.0, "sex": "m", "hp": 1.0,
                       "hostile": v[5] in ("hostile", "undead"), "spots": k in ("cow", "jaguar"), "anim": "idle", "yaw": 0} for i, (k, v) in enumerate(C.SPECIES.items())]
    tmp = tempfile.mkdtemp(prefix="weapon_client_")
    out, t0 = {}, time.time()
    try:
        HP.copy_modules(tmp)
        with open(os.path.join(tmp, "in.json"), "w", encoding="utf-8") as f:
            json.dump(data, f)
        todo, live = list(sections), {}
        while todo or live:
            while todo and len(live) < max(1, min(4, (os.cpu_count() or 2))):
                s = todo.pop(0)
                fn = os.path.join(tmp, "run_%s.mjs" % s)
                with open(fn, "w", encoding="utf-8") as f:
                    f.write((COMMON + "const T0 = performance.now();\ntry {" + SECTIONS[s] + "\n} catch (e) { out.error = String(e.stack || e).slice(0, 700); }\nout.ms = Math.round(performance.now() - T0);\nif (LIST) out.TOP = Object.fromEntries(Object.entries(TOP).map(([k, T]) => [k, Object.entries(T).sort((a, b) => b[1] - a[1]).slice(0, +process.env.TOP)]));\n"
                             "fs.writeFileSync(process.argv[4], JSON.stringify(out)); process.exit(0);\n").replace("import('three')", "import('file://%s')" % HP.THREE))
                live[s] = subprocess.Popen(["node", fn, "in.json", s, "out_%s.json" % s], cwd=tmp, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
            for s, p in list(live.items()):
                try:
                    txt, _ = p.communicate(timeout=0.5)
                except subprocess.TimeoutExpired:
                    if time.time() - t0 > 600:
                        p.kill()
                    continue
                del live[s]
                fn = os.path.join(tmp, "out_%s.json" % s)
                out[s] = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {"error": (txt or "")[-900:]}
                if verbose and txt.strip():
                    print("--", s, txt.strip()[:1500])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return out


BLOWS = {"a leg shot through": ("l_thigh", 34, "bullet_hi", "l"), "a burnt arm": ("r_forearm", 26, "shock", "a"), "a knife in the belly": ("abdomen", 24, "pierce", "w"),
         "winded": ("abdomen", 17, "fist", "b"), "struck on the head": ("head", 21, "blunt", "z"), "the current's tremor": ("chest", 20, "shock", "t"), "frozen": ("chest", 22, "cryo", "n")}


def hits_inside():
    """What the server says a blow has done inside somebody (life/anatomy.py), and where it was that it did it."""
    return [("organ:eyes", "head"), ("fracture:jaw", "head"), ("nosebleed", "head"), ("choke", "neck"), ("organ:trachea", "neck"), ("artery", "neck"), ("artery", "r_upper_arm"), ("artery", "r_forearm"),
            ("artery", "l_thigh"), ("artery", "r_shin"), ("artery", "pelvis"), ("organ:heart", "chest"), ("organ:vessels", "chest"), ("organ:lungs", "chest"), ("organ:lungs", "back"), ("organ:liver", "abdomen"), ("organ:spleen", "abdomen"),
            ("organ:stomach", "abdomen"), ("organ:intestines", "abdomen"), ("organ:kidneys", "back"), ("organ:bladder", "pelvis")]


def left_over():
    """What the server really says is left of a blow, a second after it (sentient/sim/struck.py lasting): people out of the
    generator, struck as people are struck.  -> {name: [the message, what must be in it]}"""
    from sentient.life.npc import NPC, make_npc
    from sentient.sim import struck as STRUCK
    town = {"id": "t", "name": "T", "culture": "meridian", "tech": 0.9, "wealth": 0.5}
    out = {}
    for name, (part, dmg, dt, key) in BLOWS.items():
        for seed in range(40):
            n = NPC(make_npc(random.Random(seed), "n", town, None, sex="m", age=30, profession="clerk"))
            n.body.hit(part, dmg, dt, None, random.Random(seed), now=100.0, face=0, u=0.5, v=0.5)
            bd = STRUCK.lasting(n, 101.0) or {}
            if key in bd and n.alive and not n.body.unconscious:
                break
        out[name] = [bd, key]
    return out


# ------------------------------------------------------------------------------------------------ the current in a Display Stand
SECTIONS["current"] = r"""
const DP = await import('./display_pose.mjs'), DD = await import('./display.mjs'), AR = await import('./weapons/index.mjs'), SK = await import('./skin.mjs'), std = IN.blocks.findIndex((b) => b.name === 'display_stand'), R = out;
(await import('./shapes.mjs')).setup(IN.blocks);
let clk = 1000; performance.now = () => clk * 1000; Math.random = (() => { let q = 11; return () => (q = (q * 16807) % 2147483647) / 2147483647; })();
// somebody held in a stand, with everything the page has round them
const held = (app, o = {}) => {
  const scene = new THREE.Scene(), m = body(app), obj = new THREE.Group(), cam = new THREE.PerspectiveCamera(); cam.position.set(0.5, 1.6, -4); obj.add(m.group); scene.add(obj);
  const cfg = DP.cleanCfg(o.cfg || {}).cfg, el = {}, disp = { at: [0, 0, 0], m: 'endure', st: 0.3, sg: 0, sa: 0.05, fl: 0, dz: 0, ey: 1, w: 0, v: 1, cur: [cfg.arm, cfg.leg, cfg.hip, cfg.tilt], fr: 0.4, sj: 0 };
  const s = { anim: 'idle', yaw: 0, speed: 0, look: null, id: 'x', disp, expr: ['neutral', 0] }, e = { id: 'x', model: m, pos: [0.5, DP.PLATE_H + cfg.height, 0.5], last: s, obj, snaps: [] };
  const game = { reg: { blocks: IN.blocks }, scene, entities: { map: new Map([['x', e]]), rt: 0, get: (id) => (id === 'x' ? e : null) }, camera: cam, env: { clock: { t: 1000, scale: 1 }, clockAt: 0 }, audio: null, player: { pos: [0.5, 0, -4], camera: cam }, settings: { gameplay: {} }, link: { send() {} },
    world: { get: (x, y, z) => (x === 0 && y === 0 && z === 0 ? std : y < 0 ? 1 : 0), getMeta: () => 0, getTile: () => null, lightAt: () => [15, 0], listeners: [], chunks: new Map(), chunk: () => null } };
  const ars = new AR.Arsenal(game); ars.init(scene); game.arsenal = ars; const D = game.displays = new DD.DisplayFields(game);
  D.onState({ pos: [0, 0, 0], v: 1, occ: 'x', name: 'x', since: 990, cfg, cool: 0, lim: null });
  const H = { m, s, el, disp, cfg, D, ars, scene, e, t: 0, step(secs, each) { for (let k = Math.round(secs * 60); k > 0; k--) { clk += 1 / 60; H.t += 1 / 60; if (Object.keys(el).length) disp.el = el; else delete disp.el;
    const st = { s, pos: [0.5, DP.PLATE_H + cfg.height, 0.5], yaw: 0 }; D.place(e, st, 1 / 60); e.pos = st.pos; obj.position.set(...st.pos); obj.rotation.y = st.yaw; m.update(1 / 60, s, { worldPos: obj.position, dist: 4 }); D.update(1 / 60); ars.update(1 / 60); if (each) each(H); } },
    fx: (q) => D.onFx({ t: 'fx', id: 'x', at: [0, 0, 0], ...q }), vis: () => D.stands.get('0,0,0').vis, look() { m.group.updateMatrixWorld(true); return places(m); } };
  H.step(1); return H;
};
const jolt = (H, o = {}) => { const q = { kind: 'display_jolt', q: (H.el.q || 0) + 1, a: [0], z: [2], p: 0.8, d: 1.2, c: 0.8, k: 0.3, sd: 77, ...o }; H.fx({ kind: 'display_charge', s: 0.3, p: q.p, a: q.a, z: q.z, sd: q.sd }); H.step(0.3); Object.assign(H.el, { q: q.q, k: q.k }); H.fx(q); return q; };
const X = (m, k) => m.j[k].rotation.x, back = (m) => X(m, 'head') + X(m, 'neck');
// ---- the envelope of the pose, whatever goes through them: every body, every way they are, jolts of every kind on end
const MODES = Object.keys(IN.volt), fine = (H, at) => { const m = H.m, env = DP.envelope(m.dispCur || { arm: 0.35, leg: 0.25, hip: 10, tilt: 0 }), lim = env.legEff * DP.LEG_RAD;
  for (const k of ['hipL', 'hipR']) { worst(R, 'thigh', X(m, k), at); worst(R, 'wide', Math.abs(m.j[k].rotation.z) - lim, at); } worst(R, 'knee', Math.max(X(m, 'kneeL'), X(m, 'kneeR')), at); worst(R, 'elbow', Math.max(-X(m, 'elbowL'), -X(m, 'elbowR'), X(m, 'elbowL') - 2.6, X(m, 'elbowR') - 2.6), at);
  for (const k in m.j) { const r = m.j[k].rotation; if (!Number.isFinite(r.x + r.y + r.z + m.j[k].position.y)) worst(R, 'junk', 1, `${at} ${k}`); } R.n = (R.n || 0) + 1; };
for (const [i, app] of IN.apps.slice(0, 4).entries()) for (const [c, cfg] of [{}, { arm: 1, leg: 1, hip: 45 }, { arm: 0, leg: 0.4, hip: -20, tilt: 20 }].entries()) {
  const H = held(app, { cfg }); let k = 0;
  for (const mode of MODES) { H.disp.m = mode; H.disp.sg = IN.volt[mode][0]; H.disp.sa = IN.volt[mode][1]; Object.assign(H.el, { b: 0.7, t: 0.8, d: (k % 3) / 2 }); const q = jolt(H, { a: [[0], [1], [2], [0, 1], [4]][k % 5], z: [[2], [3], [0], [2, 3], [1]][k % 5], p: [1, 0.3, 0.8][k % 3], sd: k * 7 + i, k: k / 9, ...(k === 7 ? { back: 1 } : {}) }); k++;
    H.step(1.4, (h) => fine(h, `body ${i} cfg ${c} ${mode}`)); }
  H.el.z = [0, 6]; H.s.uncon = true; H.step(3, (h) => { H.el.z = [H.el.z[0] + 1 / 60, 6]; fine(h, `body ${i} cfg ${c} fit`); }); if (H.D._errs.size) R.errs = [...H.D._errs.entries()].slice(0, 3).map(String);
}
// ---- nobody shocks them: nothing of it on them.  What it has left - singed hair, burnt skin - is no pose
{ const H = held(IN.apps[0]), I = held(IN.apps[0]); I.el.r = 0.5; I.el.c = [0.6, 0.6, 0, 0, 0]; H.m.t = I.m.t = 9; H.step(2); I.step(2); H.m.t = I.m.t = 9; H.step(1 / 60); I.step(1 / 60); R.none = H.m.volt === null && !H.vis().cur; R.stays = apart(H.look(), I.look())[0]; }
// ---- one jolt, by its parts
for (const [i, app] of IN.apps.slice(0, 4).entries()) {
  const H = held(app), twin = held(app), m = H.m, was = { back: back(m), knee: X(m, 'kneeL'), toe: X(m, 'ankleL'), arm: X(m, 'elbowL') }, at = `body ${i}`; H.disp.m = 'seized'; let light = 0, prev = 0, most = 0, step = 0, moved = 0, low = 0; const J = {};
  const each = () => { const c = H.vis().cur; if (c) { most = Math.max(most, c.n); step = Math.max(step, Math.abs(c.light - prev)); prev = c.light; light = Math.max(light, c.light); } };
  jolt(H, { p: 1, d: 1.5, c: 1 }); H.step(0.6, each); J.back = back(m) - was.back; J.knee = -X(m, 'kneeL'); J.toe = was.toe - X(m, 'ankleL'); J.arm = X(m, 'elbowL') - was.arm; J.bones = H.vis().cur.bones ? 1 : 0; let p0 = H.look(); H.step(0.3, () => { const p1 = H.look(); moved = Math.max(moved, apart(p0, p1)[0]); p0 = p1; each(); }); J.shake = moved;
  Object.assign(H.el, { b: 0.9, t: 0.9 }); H.step(0.6, each); let jerk = 0; p0 = H.look(); H.step(0.9, () => { const p1 = H.look(); jerk = Math.max(jerk, apart(p0, p1)[0]); p0 = p1; each(); }); J.jerk = jerk; H.disp.m = 'volt_spent'; H.disp.sa = 0.85; H.step(2, each); J.hang = was.back - back(m); H.step(0.1);
  H.disp.m = 'endure'; H.disp.sa = 0.05; for (const k in H.el) delete H.el[k]; H.step(25, each); const c = H.vis().cur; J.left = c && (!c.idle || c.n || c.busy) ? 1 : 0; twin.step(2); twin.m.t = m.t = 60; H.step(1.5); twin.step(1.5); J.still = 0; for (const q in m.j) for (const a of ['x', 'y', 'z']) J.still = Math.max(J.still, Math.abs(m.j[q].rotation[a] - twin.m.j[q].rotation[a]), Math.abs(m.j[q].position[a] - twin.m.j[q].position[a]) * m.s); J.beads = most; J.light = light; J.jump = step; J.after = prev;
  for (const k in J) { const v0 = R[k + '-'], v1 = R[k + '+']; if (!(v0 && v0[0] <= J[k])) R[k + '-'] = [+J[k].toFixed(3), at]; if (!(v1 && v1[0] >= J[k])) R[k + '+'] = [+J[k].toFixed(3), at]; }
}
// ---- a fit beats them, slower and slower; a heart that stands still: nothing moves
{ const H = held(IN.apps[0]), beats = []; H.el.q = 9; H.el.k = 1; H.s.uncon = true; H.disp.m = 'limp'; H.el.z = [0, 10]; H.step(10, () => { H.el.z = [H.el.z[0] + 1 / 60, 10]; for (const w of H.m.volt.said) if (w[0] === 'beat') { beats.push(H.t); } H.m.volt.said.length = 0; }); R.beats = beats.length; R.first = beats[0] - 1; const g = beats.slice(1).map((t, i) => t - beats[i]); R.quick = g[1]; R.slow = g[g.length - 2]; }
{ const H = held(IN.apps[0]); H.el.q = 9; H.el.k = 1; H.el.t = 0.8; H.el.b = 0.9; jolt(H, { q: 10, stop: 1, d: 0.6, c: 0.4 }); H.el.h = 2; H.s.uncon = true; H.disp.m = 'limp'; H.disp.sa = 0.85; H.step(2.2); let a = H.look(), most = 0; H.step(1, () => { const b = H.look(); most = Math.max(most, apart(a, b)[0]); a = b; }); R.dead = most; R.redheart = !!(H.vis().cur && H.vis().cur.bones && H.vis().cur.bones.heart.visible); }
// ---- between two of them everybody moves in the way of what they are doing
{ const T = {}; for (const mode of MODES) { const H = held(IN.apps[0]); H.disp.m = mode; Object.assign(H.el, { q: 5, k: 0.3, b: 0.3, t: 0.3 }); H.step(2); const base = H.look(), tr = []; let most = 0; H.step(5, () => { const p = H.look(); tr.push(p); most = Math.max(most, apart(p, base)[0]); }); T[mode] = tr; (R.moves = R.moves || {})[mode] = +most.toFixed(3); }
  R.alike = []; for (let i = 0; i < MODES.length; i++) for (let k = i + 1; k < MODES.length; k++) { const a = T[MODES[i]], b = T[MODES[k]]; let d = 0; for (let t = 0; t < a.length; t++) d = Math.max(d, apart(a[t], b[t])[0]); if (d < 0.05) R.alike.push([MODES[i], MODES[k], +d.toFixed(3)]); } }
// ---- wet cloth, singed hair: on cloth, in hair, and nowhere else
for (const [i, app] of IN.apps.slice(0, 4).entries()) {
  const m = body(app), g = m.skin.canvas.getContext('2d'), W = m.skin.canvas.width, all = () => g.getImageData(0, 0, W, W).data.slice(), c0 = all(), U = SK.U, diff = (a, b, f) => { for (let y = 0; y < W; y++) for (let x = 0; x < W; x++) { const q = (y * W + x) * 4; if (a[q] !== b[q] || a[q + 1] !== b[q + 1] || a[q + 2] !== b[q + 2] || a[q + 3] !== b[q + 3]) f(x / U, y / U, q); } };
  m.setStain(0.9, 0.3, 0); let n = 0, out = 0, holes = 0; const c1 = all(); diff(c0, c1, (x, y, q) => { n++; if (y < 16) out++; if (c1[q + 3] < c0[q + 3]) holes++; }); (R.wet = R.wet || []).push([n, out, holes]);
  m.setStain(0, 0, 0); let again = 0; diff(c0, all(), () => again++); m.setStain(0, 0, 0.8); let hair = 0, off = 0; const o = m.skin.layout; diff(c0, all(), (x, y) => { hair++; if (y < 16 && x < 32) off++; if (y >= 16 && y < 32) off++; }); (R.singed = R.singed || []).push([hair, off, again]);
}
"""


# ------------------------------------------------------------------------------------------------ animals
SECTIONS["beasts"] = r"""
const MO = await import('./models.mjs'), BE = await import('./weapons/beasts.mjs');
const m4 = new THREE.Matrix4(), box3 = new THREE.Box3(), way = { l: [1, 0], r: [-1, 0], f: [0, 1], b: [0, -1] }, PL = [...PARTS, 'l_shin', 'r_thigh', 'l_hand'];
const make = (B) => { const g = new THREE.Group(), m = new MO.CreatureModel(B); g.add(m.group); m.t = 3; m.phase = 0; if (m.k) m.k.fly = B.air ? 1 : 0; return m; };
const run = (m, s, secs, each = null, fps = 60, pos = O) => { for (let i = 0, n = Math.round(secs * fps); i < n; i++) { m.update(1 / fps, s, { worldPos: pos, boxes: (x, y) => (y < 0 ? [[-9, -1, -9, 9, 0, 9]] : []), wet: () => false }); if (each) each((i + 1) / fps); } };
// all of its pieces, where they are: the lowest corner of any, and how far any has gone from where another of its kind has it
const pieces = (m) => { const l = []; m.group.updateMatrixWorld(true); m.group.traverse((o) => { if (o.isMesh && !o.userData.mark) l.push(o); }); return l; };
const PTS = new Map(), pts = (o) => { let a = PTS.get(o.geometry.uuid); if (!a) { const P = o.geometry.attributes.position, S = new Set(); a = []; for (let i = 0; i < P.count; i++) { const k = P.getX(i).toFixed(4) + P.getY(i).toFixed(4) + P.getZ(i).toFixed(4); if (S.has(k)) continue; S.add(k); a.push(P.getX(i), P.getY(i), P.getZ(i)); } PTS.set(o.geometry.uuid, a); } return a; };
const low = (m) => { let y = 9; for (const o of pieces(m)) { const a = pts(o), e = o.matrixWorld.elements; for (let i = 0; i < a.length; i += 3) { const q = e[1] * a[i] + e[5] * a[i + 1] + e[9] * a[i + 2] + e[13]; if (q < y) y = q; } } return y; };
const spots = (m) => pieces(m).map((o) => new THREE.Vector3().setFromMatrixPosition(o.matrixWorld));
const off = (a, b) => { let d = 0; for (let i = 0; i < a.length; i++) { const q = a[i].distanceTo(b[i]); if (!(q <= d)) d = q; } return d; };
const same = (a, b) => { const A = pieces(a), B = pieces(b); let d = 0; for (let i = 0; i < A.length; i++) for (let k = 0; k < 16; k++) { const q = Math.abs(A[i].matrixWorld.elements[k] - B[i].matrixWorld.elements[k]); if (!(q <= d)) d = q; } return d; };
const R = out.beasts = {}, ways = {}; let blows = 0, n = 0;
for (const B of IN.beasts) {
  if (B.model === 'biped') continue;
  const m = make(B), t = make(B), g = m.geo, H = Math.max(g.H, (g.long || 0) * 0.5), name = B.sp;               // (a crocodile is measured by its length)
  run(m, B, 0.2); run(t, B, 0.2);
  const stood = low(m);
  // ---- every kind of harm, from every side
  for (const dt of DTS) for (const side of ['l', 'r', 'f', 'b']) {
    n++; blows++;
    const part = PL[(n * 7) % PL.length], sev = [0.2, 0.5, 0.9][n % 3], at = name + ' ' + dt + ' ' + part + ' ' + side + ' ' + sev;
    const on = m.react('flinch', part, way[side], sev, dt, [], {});
    if (!on || !(on.f >= 0 && on.f < 4)) { worst(R, 'where', 1, at); continue; }
    ways[(m.rx.moves[0] || {}).name + '/' + m.rx.kind] = 1;
    let most = 0, soon = 0;
    run(m, B, 1.0, (q) => { if (Math.round(q * 60) % 3) return; run(t, B, 0.05, null, 60); const a = spots(m), d = off(a, spots(t)) / H; most = Math.max(most, d); if (q < 0.31) soon = Math.max(soon, d); const y = low(m); worst(R, B.model === 'fish' ? 'finsunk' : 'sunk', (-y + Math.min(0, stood)) / H, at + ' ' + q.toFixed(2)); });
    if (!(most >= 0.035)) worst(R, 'still', 1 - most, at + ' ' + most.toFixed(3));
    if (!(soon >= 0.02)) worst(R, 'late', 1 - soon, at + ' ' + soon.toFixed(3));
    worst(R, 'far', most, at);
    run(m, B, 2.6); run(t, B, 2.6);
    m.t = t.t; m.phase = t.phase; run(m, B, 1 / 60); run(t, B, 1 / 60);
    worst(R, 'left', same(m, t), at);
  }
  // ---- over on its side, and up again; dead, and it stays there
  for (const [how, s] of [['down', { ...B, anim: 'down', dl: 1.5 }], ['out', { ...B, anim: 'down', kn: 1 }], ['dead', { ...B, anim: 'dead', dead: true }]]) for (const side of ['l', 'r']) {
    const d = make(B); run(d, B, 0.3); d.react('flinch', 'chest', way[side], 0.8, 'blunt', [], { dead: how === 'dead' });
    let t1 = 0; const at = name + ' ' + how + ' ' + side;
    run(d, s, 1.1, (q) => { if (how === 'down') s.dl = 1.5 - q; if (q > 0.15 && !(Math.round(q * 60) % 4)) worst(R, B.model === 'fish' ? 'finsunk' : 'liesunk', (-low(d) + Math.min(0, stood)) / H, at + ' ' + q.toFixed(2)); });
    const up = new THREE.Vector3(0, 1, 0).transformDirection(d.root.matrixWorld);
    // (what is broad and flat goes right over, onto its back)
    if (up.y > (d.rx.over && up.y < -0.7 && d.geo.W > 1.5 * d.geo.Ho ? -0.7 : 0.35) || up.y < -0.35 && !(d.geo.W > 1.5 * d.geo.Ho)) worst(R, 'upright', Math.abs(up.y), at);
    if (up.y > -0.7 && (up.x > 0) !== (side === 'l')) worst(R, 'side', 1, at + ' ' + up.x.toFixed(2));                       // (away from the blow)
    worst(R, 'floats', low(d), at);
    if (how === 'dead') { const a = spots(d); run(d, s, 1.2); const b = spots(d); run(d, s, 1.5); worst(R, 'twitch', off(b, spots(d)) / H, at); const z = make(B); run(z, s, 0.1); worst(R, 'found', off(spots(z), spots(d)) / H, at); } else { run(d, B, 3.2); const z = make(B); run(z, B, 1); d.t = z.t; d.phase = z.phase; run(d, B, 1 / 60); run(z, B, 1 / 60); worst(R, 'rise', same(d, z), at); }
  }
  // ---- the part under the crosshair is the part that is struck, and the other way round
  for (const part of PL) for (let f = 0; f < 4; f++) {
    if (!m.legs.length && /^[lr]_/.test(part) || B.model === 'jelly') continue;                                      // (a fish has no arms; a jellyfish is all one)
    const p = m.skinPoint({ part, f, u: 0.4, v: 0.45 }, new THREE.Vector3(), u); if (!Number.isFinite(p.x + p.y + p.z)) { worst(R, 'nowhere', 1, name + ' ' + part + ' ' + f); continue; }
    const q = m.partAt(p.clone().addScaledVector(u, 0.6 * H), u.clone().negate());
    if (!q) { R.unseen = (R.unseen || 0) + 1; continue; }
    const p2 = m.skinPoint({ part: q.part, f: q.face, u: q.u, v: q.v }, new THREE.Vector3()), hitAt = p.clone().addScaledVector(u, 0.6 * H - q.t);
    if (q.t < 0.52 * H) { R.behind = (R.behind || 0) + 1; continue; }                                                // (behind something else of it: a leg behind a leg)
    R.seen = (R.seen || 0) + 1;
    if (Math.abs(q.t - 0.6 * H) < 0.08 * H) { R.onhide = (R.onhide || 0) + 1; worst(R, 'aim', p2.distanceTo(hitAt) / H, name + ' ' + part + ' ' + f + ' -> ' + q.part + ' ' + q.face); if (q.part !== part && q.part.slice(2) !== part.slice(2)) R.other = (R.other || 0) + 1; }
  }
  // ---- marks on its hide, and none when there are none
  const mk = IN.marks || [[2, 2, 0.6, 2, 0.4, 0.4, 0.4, 0, 1, 0], [4, 7, 0.6, 3, 0.5, 0.5, 0, 0.2, 0, 0], [12, 4, 0.6, 2, 0.5, 0.4, 0, 0, 1, 0], [0, 3, 0.5, 0, 0.5, 0.5, 0, 0, 0, 0], [3, 8, 0.6, 2, 0.5, 0.5, 0, 0, 0, 0], [5, 1, 0.6, 1, 0.5, 0.5, 0.5, 0, 0, 0]];
  run(m, { ...B, mk, mkv: 5 }, 0.1); const M1 = (m.rx.mks || []).length; if (M1 < 5) worst(R, 'marks', 9 - M1, name);
  run(m, { ...B, mkv: 5 }, 0.1); if ((m.rx.mks || []).length !== M1) worst(R, 'marks', 9, name + ' gone'); run(m, B, 0.1); if (m.rx.mks) worst(R, 'marks', 9, name + ' stay');
  // ---- a leg it does not put down: carried, standing and walking
  if (m.legs.length === 4) for (let i = 0; i < 4; i++) {
    const lm = [0, 0, 0, 0]; lm[i] = 1; const d = make(B), s = { ...B, lm }, foot = (k) => new THREE.Vector3(...(d.legs[k].userData.foot || [0, -g.legH, 0])).applyMatrix4(d.legs[k].matrixWorld);
    run(d, s, 1.5); d.group.updateMatrixWorld(true); const f = [0, 1, 2, 3].map((k) => foot(k)), rest = Math.max(...f.map((p, k) => (k === i ? -9 : p.y)));
    if (!(f[i].y > rest + 0.02 * H)) worst(R, 'carried', 1, name + ' ' + i + ' ' + (f[i].y - rest).toFixed(3));
    const w = { ...s, anim: 'walk', speed: 1 }, r = [0, 1, 2, 3].map(() => [9, -9]); run(d, w, 4, (q) => { if (q > 2) for (let k = 0; k < 4; k++) { const a = d.legs[k].rotation.x; r[k][0] = Math.min(r[k][0], a); r[k][1] = Math.max(r[k][1], a); } });
    const sw = r.map((a) => a[1] - a[0]); worst(R, 'limp', sw[i] / Math.max(...sw), name + ' ' + i); worst(R, 'walksunk', (-low(d) + Math.min(0, stood)) / H, name + ' ' + i);
  }
  m.dispose(); t.dispose();
}
out.blows = blows; out.ways = Object.keys(ways).length; out.moves = BE.BEAST_MOVES.filter((k) => !Object.keys(ways).some((w) => w.startsWith(k + '/')));
// ---- out of the sky, all the way down
{
  for (const B of IN.beasts.filter((q) => q.model === 'bird')) { const m = make({ ...B, air: 1, anim: 'fly' }), p = new THREE.Vector3(0, 6, 0), s = { ...B, air: 1, anim: 'fly' }; run(m, s, 0.5, null, 60, p); m.react('flinch', 'chest', way.l, 0.8, 'bullet_lo', ['death'], { dead: true });
    let vy = 0, spun = 0; const d = { ...B, dead: true, anim: 'dead' }; m.group.position.copy(p); run(m, d, 1.6, (q) => { vy -= 22 / 60; p.y = Math.max(0, p.y + vy / 60); m.group.position.copy(p); spun = Math.max(spun, m.rx.spin); }, 60, p);
    if (!(spun > 2)) worst(R, 'tumbles', 9 - spun, B.sp); const y = low(m); worst(R, 'landed', Math.abs(y) / Math.max(1, m.geo.H), B.sp); }
}
// ---- the walking dead: thrown about as people are, no pain in it, down and up, dead and down
{
  for (const B of IN.beasts.filter((q) => q.model === 'biped')) { const m = make(B); run(m, B, 0.3); const p0 = m.partPoint('chest').clone(); const on = m.react('flinch', 'chest', way.f, 0.8, 'bullet_hi', [], {}); if (!on) worst(R, 'dead', 1, B.sp);
    let d = 0; run(m, { ...B, anim: 'reel' }, 0.6, () => { d = Math.max(d, m.partPoint('chest').distanceTo(p0)); }); if (!(d > 0.03)) worst(R, 'dead', 1, B.sp + ' unmoved ' + d.toFixed(3));
    const h0 = m.partPoint('head').y; m.react('flinch', 'head', way.l, 0.9, 'blunt', ['knockdown'], {}); const s = { ...B, anim: 'down', dl: 2.2 }; let lo = 9; run(m, s, 1.6, (q) => { s.dl = 2.2 - q; lo = Math.min(lo, m.partPoint('head').y); }); if (!(lo < h0 * 0.6)) worst(R, 'dead', 1, B.sp + ' stands ' + lo.toFixed(2));
    run(m, B, 3); if (!(m.partPoint('head').y > h0 * 0.85)) worst(R, 'dead', 1, B.sp + ' lies ' + m.partPoint('head').y.toFixed(2)); m.react('flinch', 'chest', way.f, 0.9, 'chop', ['death'], { dead: true }); run(m, { ...B, dead: true, anim: 'dead' }, 2.5); if (!(m.partPoint('head').y < h0 * 0.45)) worst(R, 'dead', 1, B.sp + ' dead on its feet ' + m.partPoint('head').y.toFixed(2)); m.dispose(); }
}
// ---- each cries out in a voice of its own
{
  const heard = {}; for (const B of IN.beasts) for (const dt of ['shock', 'cut', 'blunt']) { const l = [], a = { ctx: {}, vol: { voices: 1, effects: 1 } }; for (const k of ['_voice', '_burst', '_tone', '_sweep']) a[k] = (...x) => { l.push(k + Math.round(Math.log2(Math.max(20, x[0])) * 2)); for (const y of x) if (typeof y === 'number' && !Number.isFinite(y)) worst(R, 'mute', 1, B.sp); };
    BE.beastCry(a, B.sp, B.h, { sev: 0.8, dt }, 3); if (!l.length && B.model !== 'fish' && B.model !== 'jelly') worst(R, 'mute', 1, B.sp + ' ' + dt); heard[BE.kindOfBeast(B.sp)] = l.length; }
  out.voices = Object.values(heard).filter((x) => x).length;
}
out.kinds = IN.beasts.length;
"""

# ------------------------------------------------------------------------------------------------ on the ground
SECTIONS["lying"] = LOOK + r"""
const { Entities, ItemSim } = await import('./entities.mjs'), AR = await import('./weapons/index.mjs'), LY = await import('./weapons/lying.mjs'), shapes = await import('./shapes.mjs');
shapes.setup([{ name: 'air', shape: 'none' }, { name: 'stone', shape: 'cube', solid: true }, { name: 'snow', shape: 'layer', solid: true }]);
const clock = globalThis.performance; let NOW = 0; Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
class El { constructor() { this.style = {}; this.childNodes = []; } appendChild(c) { this.childNodes.push(c); return c; } removeChild() {} remove() {} replaceChildren() {} set textContent(v) {} get textContent() { return ''; } }
globalThis.window = { innerWidth: 800, innerHeight: 600 };
const node = new Proxy(function () {}, { get: (t, k) => k === Symbol.toPrimitive ? () => 1 : k === 'then' ? undefined : k === 'getChannelData' ? () => new Float32Array(8) : k === 'currentTime' ? 0 : k === 'sampleRate' ? 44100 : node, apply: () => node, construct: () => ({}), set: () => true });
const one = [...new Map(IN.weapons.map((w) => [w.a, w])).values()], corner = (b, i) => v.set(i & 1 ? b.max.x : b.min.x, i & 2 ? b.max.y : b.min.y, i & 4 ? b.max.z : b.min.z), whole = (p) => p.map((c) => +c.toFixed(2)); let n = 0;
const stage = (get, Y, cam) => { const scene = new THREE.Scene(), game = { scene, audio: node, link: { send() {} }, world: { get, getMeta: () => 1, lightAt: () => [15, 0] }, env: { daylight: 1 }, settings: { gameplay: { show_names: false } }, admin: { active: false }, player: { pos: [0, Y, 4], yaw: 0, camera: cam } };
  NOW = 0; const E = game.entities = new Entities(game); E.labels = new El(); if (!E.group.parent) scene.add(E.group); return { scene, game, E }; };
// ---- let fall, on every kind of ground
{
  const R = out.fall = {}, cam = new THREE.PerspectiveCamera(70, 1.33, 0.05, 300); cam.position.set(0, 62, -8); cam.lookAt(0, 60, 0); cam.updateMatrixWorld();
  const G = { level: (x, y) => (y < 60 ? 1 : 0), wall: (x, y) => (y < 60 || (x >= 1 && y < 63) ? 1 : 0), corner: (x, y, z) => (y < 60 || ((x >= 1 || z >= 1) && y < 63) ? 1 : 0), step: (x, y) => (y < 60 || (x >= 1 && y < 61) ? 1 : 0), edge: (x, y) => (y < (x >= 1 ? 57 : 60) ? 1 : 0), snow: (x, y) => (y < 60 ? 1 : y === 60 ? 2 : 0) };
  for (const [wn, wf] of Object.entries(G)) for (const w of one) for (let k = 0; k < 2; k++) {
    const { game, E } = stage(wf, 60, cam); let knocks = 0, q0 = null, p0 = null, t = 0, tick = 0;
    const ars = game.arsenal = { get: () => w, dropped: (s) => new LY.Lying(s, ars, k * 1.7 + n * 0.31), knock: () => { knocks++; }, glint: () => {}, glints: 0 };
    const a = n * 2.399, x = wn === 'level' ? 0.5 : 0.35 + 0.5 * ((n * 0.618) % 1), z = wn === 'corner' ? 0.3 + 0.5 * ((n * 0.381) % 1) : 0.5, sim = new ItemSim([x, 61, z], [Math.sin(a) * 1.3, 1.5, Math.cos(a) * 1.3], game.world), at = `${w.a} ${wn} #${k}`; n++;
    const free = (x, y, z) => { const by = Math.floor(y), c = wf(Math.floor(x), by, Math.floor(z)); return c === 0 || c === 2 && y - by >= 0.104; };
    const deep = (x, y, z) => { if (free(x, y, z)) return 0; for (let d = 0.01; d < 1.2; d += 0.01) if (free(x, y + d, z) || free(x + d, y, z) || free(x - d, y, z) || free(x, y, z + d) || free(x, y, z - d) || free(x - d, y, z - d)) return d; return 1.2; };
    for (let f = 0; f < 200; f++) {
      NOW += 1 / 60; t += 1 / 60;
      for (; tick * 0.05 < t; tick++) { sim.advance(game.world, 0.05); if (tick % 2 === 0) { const s = { id: 'i1', type: 'item', k: 'wpn_' + w.a, n: 1, wid: w.id, p: whole(sim.p) }; if (!sim.rest) s.v = whole(sim.v); E.onSnapshot({ t: 'ents', tick, list: [s] }); } }
      E.update(1 / 60, cam); const e = E.map.get('i1'), L = e && e.model; if (!L || !L.lie || !L.group.visible) continue;
      const g = L.w.group; g.updateWorldMatrix(true, true); const q = L.group.getWorldQuaternion(new THREE.Quaternion()), p = L.group.getWorldPosition(new THREE.Vector3());
      if (q0) { worst(R, wn === 'edge' ? 'deep' : 'jump', p.distanceTo(p0) * 60, at + ' ' + t.toFixed(2)); worst(R, 'turn', q.angleTo(q0) * 60, at + ' ' + t.toFixed(2)); } q0 = q; p0 = p;
      if (f < 199) continue;
      let dp = 0, lo = 9; const b = L.w.asset.bbox;
      for (let i = 0; i < 8; i++) { if (w.a === 'whip') v.copy(L.mid).add(u.set(i & 1 ? 20 : -20, i & 2 ? 10 : -10, i & 4 ? 1.5 : -1.5)); else corner(b, i); v.applyMatrix4(g.matrixWorld); dp = Math.max(dp, deep(v.x, v.y + 0.012, v.z)); const fl = E._lieFloor(v.x, v.y + 0.3, v.z); if (Number.isFinite(fl)) lo = Math.min(lo, v.y - fl); }
      worst(R, 'in', dp, at); worst(R, 'over', lo, at); worst(R, 'tilt', 1 - Math.abs(v.set(0, 0, 1).applyQuaternion(q).y), at); if (L.down < 1) worst(R, 'restless', 1, at); if (knocks !== 1) worst(R, 'knocks', Math.abs(knocks - 1), at + ' ' + knocks);
    }
  }
  R.n = n;
}
// ---- struck out of a hand, taken up, booted: the arsenal itself, and the page's own people and things
const cam = new THREE.PerspectiveCamera(70, 1.33, 0.05, 300); cam.position.set(0, 1.6, -4); cam.lookAt(0, 0.6, 0); cam.updateMatrixWorld();
const flat = (x, y) => (y < 0 ? 1 : 0), SELF = NW.arsenal;
const run = (w, o, app, secs, each) => {
  const S = stage(flat, 0, cam), ars = S.game.arsenal = new AR.Arsenal(S.game); ars.init(S.scene); NW.setArsenal(ars); ars.learn(w); if (o) ars.learn(o); S.E.onApps({ a: app }); S.ars = ars; S.t = 0; let tick = 0;
  while (S.t < secs) { NOW += 1 / 60; S.t += 1 / 60; for (; tick * 0.05 < S.t; tick++) { const l = each.tick(S, tick * 0.05, tick); if (tick % 2 === 0) S.E.onSnapshot({ t: 'ents', tick, list: l }); } S.E.update(1 / 60, cam); ars.update(1 / 60); S.scene.updateMatrixWorld(true); const e = S.E.map.get('a'); if (e && e.model && e.model.j) each.frame(S, e.model); }
  return S;
};
const lies = (S, id) => { const i = S.E.map.get(id); return i && i.model && i.model.lie ? i.model : null; }, npc = (yaw, w, more) => ({ id: 'a', type: 'npc', p: [0, 0, 0], yaw, anim: 'idle', hw: w ? w.id : null, held: w ? 'wpn_' + w.a : null, look: null, wc: 'low', ...more });
const thing = (w, p, vel) => { const s = { id: 'i1', type: 'item', k: 'wpn_' + w.a, n: 1, wid: w.id, p: whole(p) }; if (vel) s.v = whole(vel); return s; };
{
  const R = out.struck = {}; let k = 0;
  for (const w of one) {
    const T0 = 0.8, at = w.a; let sim = null, prev = null, sent = false; k++;
    run(w, null, IN.apps[k % 4], 2.6, { tick(S, st, tick) {
      if (st >= T0 && !sent) { sent = true; const p = [0.35, 1.0, -0.4], vel = [Math.sin(k) * 1.2, 1.4, Math.cos(k) * 1.2]; sim = new ItemSim(p, vel, S.game.world); S.ars.onFx({ t: 'fx', kind: 'drop_held', id: 'a', k: 'wpn_' + w.a, why: 'hit', p, v: vel }); } else if (sim) sim.advance(S.game.world, 0.05);
      const l = [npc(0, st < T0 + 0.05 ? w : null)]; if (sim && st > T0 + 0.1) l.push(thing(w, sim.p, sim.rest ? null : sim.v)); return l; },
    frame(S, m) {
      const L = lies(S, 'i1'), G = (S.E.ghosts || []).filter((g) => g.mesh && g.lie), seen = (m.arms.w ? 1 : 0) + (L && L.group.visible ? 1 : 0) + G.length; if (S.t > 0.4 && seen !== 1) worst(R, 'seen', 1 + Math.abs(seen - 1), `${at} ${S.t.toFixed(2)}: ${seen}`);
      const g = m.arms.w ? m.arms.w.group : L ? L.w.group : G.length ? G[0].lie.w.group : null; if (!g || S.t < T0 - 0.1) return; g.updateWorldMatrix(true, false);
      const p = v.copy(G.length ? G[0].lie.mid : L ? L.mid : v.set(0, 0, 0)).applyMatrix4(g.matrixWorld).clone(); if (prev && prev.id === (m.arms.w ? 1 : 2)) worst(R, 'jump', p.distanceTo(prev.p) * 60, `${at} ${S.t.toFixed(2)}`); prev = { p, id: m.arms.w ? 1 : 2 }; } });
  }
}
{
  const R = out.taken = {}; let k = 0;
  for (const w of IN.weapons) {
    const ang = k * 2.399, d0 = 0.3 + 0.42 * ((k * 0.618) % 1), item = [Math.sin(ang) * d0, 0.001, -Math.cos(ang) * d0], yaw = Math.atan2(-item[0], -item[2]), at = `${w.a} body${k % 4}`, T0 = 0.8, T1 = T0 + 0.85, T2 = T1 + 0.6; let got = null, prev = null, picked = false; k++;
    const S = run(w, null, IN.apps[(k - 1) % 4], T2 + 1.0, { tick(S, st) {
      if (st >= T1 && !picked) { picked = true; S.ars.lifted({ t: 'pickup', id: 'i1', by: 'a', k: 'wpn_' + w.a, n: 1 }); S.E.forget('i1'); }
      const l = [npc(yaw, picked ? w : null, { wp: st < T0 || st >= T2 ? null : st < T1 ? ['takeup', +(st - T0).toFixed(2), 0, 1, 'i1', 'item', 0, 0.5, 0.5] : ['takeup', +(st - T0).toFixed(2), 0, 1] })]; if (!picked) l.push(thing(w, item)); return l; },
    frame(S, m) {
      const L = lies(S, 'i1'), up = [...S.ars.up.values()][0], A = m.arms, M = A.w ? A.w.group.matrixWorld : L ? L.w.group.matrixWorld : up ? up.M : null, h = m.j.gripR.getWorldPosition(new THREE.Vector3()), q = `${at} ${S.t.toFixed(2)}`;
      if (!M) { if (picked) worst(R, 'nowhere', 1, q); return; }
      const p = new THREE.Vector3().setFromMatrixPosition(M); if (prev && S.t > T0) { worst(R, 'jump', p.distanceTo(prev[0]) * 60, q); worst(R, 'hand', h.distanceTo(prev[1]) * 60, q); } prev = [p, h];
      if (A.w && !got) { got = S.t; worst(R, 'off', h.distanceTo(p), at); if (!A.draw) worst(R, 'popped', 1, at); }
      if (A.w && !A.lash) for (let i = 0; i < 8; i++) worst(R, 'in', -corner(A.w.asset.bbox, i).applyMatrix4(M).y, q);
      const [low, who] = lowest(m); worst(R, 'body', -low, `${who} ${q}`); } });
    if (!got) worst(R, 'never', 1, at); if (S.ars.up.size) worst(R, 'left', 1, at);
  }
  R.n = k;
}
{
  const R = out.boot = {}; let k = 0, least = [9, '']; const D = 0.45, BOOT = 0.34;
  for (const o of IN.weapons.filter((w, i) => i % 2 === 0 && w.a !== 'whip')) {
    const w = IN.weapons[(k * 7 + 5) % IN.weapons.length], bare = k % 5 === 4, ang = k * 2.399, item = [Math.sin(ang) * D, 0.001, -Math.cos(ang) * D], first = item.slice(), yaw = Math.atan2(-item[0], -item[2]), T0 = 0.8, at = `${o.a} by ${bare ? 'nothing' : w.a}`; let vel = null, went = false, sent = false, moved = null, near = [9, 0], q0 = null, spun = 0; k++;
    run(w, o, IN.apps[k % 4], T0 + 2.2, { tick(S, st) {
      if (st >= T0 && !sent) { sent = true; S.ars.onFx({ t: 'fx', kind: 'kicked', by: 'a', id: 'i1', s: BOOT, p: whole(item) }); }
      if (st >= T0 + BOOT && !went) { went = true; vel = [Math.sin(ang) * 6.4, 0.9, -Math.cos(ang) * 6.4]; }
      if (vel) { vel[1] -= 1.1; for (const q of [0, 2]) item[q] += vel[q] * 0.05; const y = item[1] + vel[1] * 0.05; if (y <= 0.001) { item[1] = 0.001; vel[1] = 0; const s = Math.hypot(vel[0], vel[2]), g = s > 0.3 ? Math.max(0, s - 0.25) / s : 0; vel[0] *= g; vel[2] *= g; if (!g) vel = null; } else item[1] = y; }
      return [npc(yaw, bare ? null : w, { anim: 'fight_stance' }), thing(o, item, vel)]; },
    frame(S, m) {
      const L = lies(S, 'i1'), q = `${at} ${S.t.toFixed(2)}`; if (!L) { if (S.t > 0.4) worst(R, 'gone', 1, q); return; }
      const g = L.w.group, b = L.w.asset.bbox, toe = m.j.ankleR.localToWorld(new THREE.Vector3(0, -0.6, -2.6)), d = g.localToWorld(b.clampPoint(g.worldToLocal(toe.clone()), new THREE.Vector3())).distanceTo(toe), P = S.E.map.get('i1').obj.position;
      if (S.t > T0 && d <= near[0] + 1e-3) near = [Math.min(d, near[0]), S.t]; if (moved === null && Math.hypot(P.x - first[0], P.z - first[2]) > 0.04) moved = S.t;
      if (S.t > T0) { let lo = 9; for (let i = 0; i < 8; i++) lo = Math.min(lo, corner(b, i).applyMatrix4(g.matrixWorld).y); worst(R, 'in', -lo, q); worst(R, 'over', lo, q); const Q = L.group.quaternion.clone(); if (q0) spun += Q.angleTo(q0); q0 = Q; }
      const [low, who] = lowest(m); worst(R, 'body', -low, `${who} ${q}`); } });
    worst(R, 'gap', near[0], at); if (moved === null) worst(R, 'stays', 1, at); else worst(R, 'apart', Math.abs(moved - near[1]), at); if (spun < least[0]) least = [+spun.toFixed(2), at];
  }
  R.n = k; R.spun = least;
}
NW.setArsenal({ get: (id) => byId[id] || null }); Object.defineProperty(globalThis, 'performance', { value: clock, configurable: true, writable: true });
"""

# ------------------------------------------------------------------------------------------------ what must hold
# (lengths on people in skin pixels, 1 = 5.3 cm; heights over the ground and distances to a target in metres, speeds in m/s)
def top(d, k):
    v = d.get(k)
    return (v[0], "%s: %s" % (v[0], v[1])) if v else (0, "none")


def under(d, k, most, what):
    v, at = top(d, k)
    check(v <= most, "%s (at the worst %s; %s allowed)" % (what, at, most))


def never(d, k, what):
    check(k not in d, "%s%s" % (what, " - but: %s" % d[k][1] if k in d else ""))


def c_moves(d):
    check(d["n"] > 20000 and not d["bad"], "%d ways to be struck: each has a move, and it is well formed %s" % (d["n"], d["bad"][:4] or ""))
    check(d["all"] >= 140 and d["distinct"] >= 440, "%d moves written, %d different answers" % (d["all"], d["distinct"]))
    check(d["arm"] >= 13, "one and the same arm answers %d kinds of harm in %d different ways" % (d["of"], d["arm"]))
    inside = sorted({ev for ev, _ in hits_inside()})
    check(not d["plain"] and sorted(d["signs"]) == inside, "what a blow does inside them is answered as that, whatever did it - and a current, fire, cold and a lash as what they are %s" % (d["plain"][:3] or sorted(set(inside) - set(d["signs"])) or ""))
    check(d["written"] >= 14 and len({i for v in d["signs"].values() for i in v}) >= 14, "%d moves for it" % d["written"])


def c_walk(d):
    slow = max((r[3], r) for r in d["rows"] if abs(r[1]) < 2)
    fast = max((r[3], r) for r in d["rows"])
    check(slow[0] < 0.05, "a planted foot stays where it was put, walking any way (it slides %.3f m/s at the most)" % slow[0])
    check(fast[0] < 0.65, "... and gives a little when running (%.3f m/s)" % fast[0])
    low = min(r[4] for r in d["rows"])
    check(low > -0.1, "nobody wades in the ground (%.3f m)" % low)


def c_falls(d):
    never(d, "off", "%d falls in %d styles, every one of them played" % (d["n"], len(d["styles"])))
    check(len(d["styles"]) >= 7, "how they go down goes by what hit them and where: %s" % ", ".join(sorted(d["styles"])))
    under(d, "shape", 0.3, "a falling body keeps its shape")
    under(d, "under", 0.0, "... never goes below the ground")
    under(d, "high", 0.6, "... and is down: the neck at less than 0.6 of its height")
    under(d, "far", 1.1, "... near where it stood")
    under(d, "low", 0.01, "who was only knocked down stands again at their full height")
    never(d, "still", "... and is done with it")


def c_poses(d):
    check(d["n"] >= 50, "%d ways to answer a weapon" % d["n"])
    under(d, "under", 0.1, "nobody in the floor")
    under(d, "over", 0.05, "nobody off it")
    under(d, "fast", 15.0, "no part of them is anywhere at once")
    check(d["least"][0] > 0.08, "every one of them is to be seen (the smallest moves them %s m: %s)" % tuple(d["least"]))
    under(d, "after", 0.09, "and they stand as they stood when it is over")


def c_aid(d):
    check(len(d["poses"]) == 13 and d["n"] > 170, "%d times somebody has their hands on somebody who is hurt, in %d ways" % (d["n"], len(d["poses"])))
    never(d, "nowhere", "whoever has come to lie says where they do")
    never(d, "nohand", "there is a hand on them all the time")
    never(d, "nothing", "... and who it is, is known")
    check(d["half"] < 1.4 and d["most"] < 5.0, "the hands are where it hurts: half the time within %.1f pixels, 95 of 100 within %.1f" % (d["half"], d["most"]))
    under(d, "one", 9.0, "... the one that leads never further off")
    under(d, "both", 11.0, "... nor the other")
    under(d, "heads", 0.75, "never nearer, head to head, than 25 cm (counted down from a metre)")
    under(d, "moved", 1.0, "nobody is far from where the server has them")
    check(d["cloth"] >= 30, "a bandage is wound %d times" % d["cloth"])
    never(d, "cloth?", "... and only when one is")
    under(d, "under", 0.1, "nobody in the floor")
    under(d, "fast", 9.0, "no hand is anywhere at once")
    never(d, "error", "nothing goes wrong")
    never(d, "left", "nothing is left of it when it is over")
    under(d, "after", 0.09, "... and they stand as they stood")


def c_holds(d):
    want = {"pistol", "long", "pistol2", "heavy", "knife", "great", "sword", "chop", "axe", "spear", "club", "whip", "prod"}
    check(set(d["kinds"]) == want, "%d holds of %d kinds of weapon" % (d["n"], len(d["kinds"])))
    never(d, "none", "every weapon there is has a hold")
    under(d, "right", 3.0, "the right hand is on it (or on top of one stood on the ground)")
    under(d, "left", 1.3, "the left where it belongs, %d times" % d["two"])
    under(d, "hand", 1.0, "no hand is in their own body")
    under(d, "through", 0.9, "no weapon is through whoever holds it")
    under(d, "ground", 0.03, "... or in the ground")
    under(d, "under", 0.1, "nobody in the floor")
    under(d, "fast", 10.0, "nothing jumps")
    under(d["wrong"], "left", 0.6, "somebody who doesn't know how holds it wrong, but holds it")


def c_worn(d):
    never(d, "nowhere", "%d weapons worn: every one is to be seen on them" % d["n"])
    under(d, "through", 1.4, "on the back, at the hip: not in them")
    under(d, "ground", 0.05, "... and clear of the ground (counted from 5 cm above it)")


def c_strikes(d):
    check(d["n"] > 320 and len(d["names"]) >= 25, "%d blows, %d kinds of them" % (d["n"], len(d["names"])))
    under(d, "off", 0.26, "each lands where it was aimed")
    under(d, "right", 0.5, "the right hand is on the weapon all the way")
    under(d, "left", 2.0, "... the left too, where it takes two")
    under(d, "through", 1.9, "the weapon goes round them, not through")
    under(d, "hand", 1.5, "... and so do their hands")
    under(d, "under", 0.09, "nobody in the floor")
    under(d, "fast", 25.0, "fast, but no jump")
    never(d, "stuck", "every one of them ends")


def c_steady(d):
    check(d["n"] > 800 and d["shaken"] <= 5, "%d blows from 0.65 m to 2.2 m: %d of them shake" % (d["n"], d["shaken"]))
    under(d, "shake", 0.05, "... by a hand's breadth at no time")


def c_acts(d):
    never(d, "stuck", "%d things done with a weapon, each draw and putting away, each reload: every one of them ends" % d["acts"])
    never(d, "nowhere", "it hangs on them before it is drawn")
    under(d, "right", 1.0, "the right hand is on it")
    under(d, "left", 1.8, "... the left where it should be, %d times" % d["two"])
    under(d, "hand", 1.8, "no hand in their own body")
    under(d, "through", 2.1, "no weapon through them for longer than a blink")
    under(d, "ground", 0.05, "... or in the ground")
    under(d, "under", 0.09, "nobody in the floor")
    under(d, "fast", 20.0, "nothing jumps")
    want = {"mag", "cylinder", "drum", "tube", "muzzle", "belt", "cell", "battery", "break"}
    check(set(d["feeds"]) == want, "nine ways to load a weapon: %s" % ", ".join("%s (%d)" % (k, v["n"]) for k, v in sorted(d["feeds"].items())))
    need = {"mag": "mag_out mag_in", "drum": "mag_out mag_in", "belt": "mag_out mag_in", "cylinder": "empties shell_in", "tube": "shell_in", "break": "empties shell_in",
            "muzzle": "powder shell_in rod", "cell": "battery", "battery": "battery"}
    bad = {k: v["heard"] for k, v in d["feeds"].items() if not set(need.get(k, "").split()) <= set(v["heard"])}
    check(not bad, "each of them heard as what it is %s" % (bad or ""))
    never(d, "silent", "none of them without a sound")
    never(d, "rounds", "each time the hand goes to it, a round goes in")
    under(d, "home", 1e-6, "and every part of the weapon is back where it was")


def c_hits(d):
    under(d, "under", 0.11, "%d blows taken: nobody in the floor" % d["n"])
    under(d, "fast", 17.0, "... no jump")
    check(d["least"][0] > 0.15, "every blow moves them (the least of them %s m: %s)" % tuple(d["least"]))
    under(d, "after", 0.13, "and they stand as they stood")
    check(d["alike"] <= 2 and d["median"] > 0.4, "of %d pairs of blows on one place, %d look alike %s" % (d["pairs"], d["alike"], [c for c in d["closest"] if c[0] < 0.06]))
    for k, (far, back) in d["left"].items():
        check(far > 0.15 and back < 0.09, "%s: to be seen for as long as the server says so (%.2f m), and gone after it (%.2f m)" % (k, far, back))


def c_lying(d):
    f, s, t, b = d["fall"], d["struck"], d["taken"], d["boot"]
    under(f, "in", 0.07, "%d weapons let fall: at rest none of them is in the ground, a wall or a step" % f["n"])
    under(f, "over", 0.03, "... nor over it")
    under(f, "tilt", 0.02, "... each flat on its side")
    never(f, "restless", "they all come to rest")
    never(f, "knocks", "with one knock each")
    under(f, "jump", 9.0, "and none of them jumps on the way")
    under(f, "deep", 14.0, "... nor over an edge, three metres down")
    never(s, "seen", "struck out of a hand: there is always the one weapon to be seen, no second one and no gap")
    under(s, "jump", 9.0, "... which goes on from where it was")
    for k, what in (("nowhere", "taken up, it is always somewhere"), ("popped", "it doesn't pop into the hand"), ("never", "everybody has it in the end"), ("left", "nothing of it is left on the ground")):
        never(t, k, what)
    under(t, "off", 0.17, "%d taken up: the hand is on it where it lies" % t["n"])
    under(t, "jump", 10.0, "... and it comes up with the hand")
    under(t, "hand", 10.0, "... no hand jumps")
    under(t, "in", 0.11, "... no end of it goes into the ground")
    under(t, "body", 0.11, "... nor they themselves")
    never(b, "gone", "sent off with a boot, it stays in sight")
    under(b, "gap", 0.05, "%d of them booted: the boot is at the thing" % b["n"])
    never(b, "stays", "... which goes")
    under(b, "apart", 0.07, "... at that moment")
    under(b, "in", 0.02, "... along the ground")
    under(b, "over", 0.03, "... not over it")
    under(b, "body", 0.11, "... whoever does it stays on it as well")
    check(b["spun"][0] > 2.0, "... and it spins as it goes (the least of them %s rad: %s)" % tuple(b["spun"]))


def c_barred(d):
    check(not d["errs"], "somebody who cannot get at the other one: no errors %s" % (d["errs"][:2] or ""))
    under(d, "high", 0.09, "%d times something is taken up to be thrown: the hand goes right to the ground" % d["n"])
    never(d, "other", "... it is in that hand")
    check(d["late"] == 0 and d["threw"] == d["n"], "... when it is due, and is thrown when it is due (%d late, %d of %d thrown) %s" % (d["late"], d["threw"], d["n"], d.get("lateat", "")))
    under(d, "under", 0.11, "... nobody goes into the ground")
    under(d, "ground", 0.08, "... nor what they have in the other hand")
    under(d, "fast", 13.0, "... and nobody jumps")
    under(d, "from", 0.14, "it leaves the hand that throws it")
    under(d, "wide", 0.12, "... and comes to the very place it is meant for")
    under(d, "jump", 30.0, "... without a jump on the way")
    under(d, "short", 0.2, "%d blows on what is in the way: each gets there" % d["blows"])
    under(d, "due", 0.09, "... when it is due")
    under(d, "into", 0.16, "... and nothing goes on in through it")
    check(d["left"] == 0 and d["held"] == 0, "and nothing of it is left behind (%d, %d)" % (d["left"], d["held"]))


def c_beasts(d):
    b = d["beasts"]
    print("     %d blows on %d kinds of animal; %d ways to take one" % (d["blows"], d["kinds"], d["ways"]))
    never(b, "where", "every blow lands somewhere on it")
    never(b, "still", "... and it is seen to")
    never(b, "late", "... at once")
    under(b, "far", 1.75, "nobody is thrown out of their own skin (parts of its height)")
    under(b, "sunk", 0.2, "nor into the floor")
    under(b, "left", 0.002, "and it stands as it stood")
    check(not d["moves"], "everything an animal can do about it is done by some %s" % (d["moves"] or ""))
    never(b, "upright", "knocked over, out cold or dead it lies on its side")
    never(b, "side", "... away from the blow")
    under(b, "liesunk", 0.2, "... on the ground, not in it")
    under(b, "floats", 0.12, "... nor above it (m)")
    under(b, "rise", 0.002, "and it stands again as it stood")
    under(b, "twitch", 0.01, "the dead lie still")
    under(b, "found", 0.12, "... as they lie for anybody who comes by later")
    never(b, "nowhere", "every part of it has a place on its hide")
    check(b["onhide"] >= 0.75 * b["seen"], "and that place is on the hide (%d of %d in view)" % (b["onhide"], b["seen"]))
    under(b, "aim", 0.18, "what the crosshair is on is what is struck (parts of its height)")
    # (their parts are shaped, and lie into each other: a shoulder over the chest, a thigh over the flank)
    check(b.get("other", 0) <= 0.16 * b["onhide"], "... and called by its name (%d of %d by a neighbour's)" % (b.get("other", 0), b["onhide"]))
    never(b, "marks", "marks sit on its hide for as long as the server says so")
    never(b, "carried", "a lame leg is held up")
    under(b, "limp", 0.62, "... and hardly swings, walking")
    under(b, "walksunk", 0.09, "... without going through the ground")
    never(b, "tumbles", "shot in flight it tumbles")
    under(b, "landed", 0.12, "... and lies on the ground where it comes down (m; parts of its height, of the tall ones)")
    never(b, "dead", "the walking dead are thrown about, knocked down and up again, and fall when they are done")
    never(b, "mute", "everything with a voice cries out")
    check(d["voices"] >= 12, "... each kind in its own (%d)" % d["voices"])


def c_wounds(d):
    f, p, g, b = d["face"], d["place"], d["signs"], d["bleed"]
    check(f["least"][0] >= 1, "%d wounds of the face, on five of them: each of them shows (the least, in texels: %s)" % (f["n"], f["least"]))
    never(f, "scar", "... and the scar it leaves")
    under(f, "eyes", 9, "... a wound beside an eye does not take the eye with it")
    never(f, "left", "healed, nothing of it is left")
    check(f["shut"][0] >= 6 and "side" not in f, "an eye swollen shut is that eye and not the other (%s)" % (f.get("side") or f["shut"]))
    check(min(f[k][0] for k in ("hang", "gape", "nose", "mouth")) >= 3, "a broken jaw hangs, shut or crying out; blood runs from the nose, from the mouth (%s)" % [f[k][0] for k in ("hang", "gape", "nose", "mouth")])
    never(f, "told", "all of it as the server tells it")
    never(f, "dead", "... and it stays on the dead")
    never(p, "back", "the whole of the back is the back")
    check(p["hid"] < 0.15 * p["n"], "%d places on the skin aimed at, %d of them behind an arm" % (p["n"], p["hid"]))
    under(p, "off", 0.15, "... the place under the crosshair is the place the mark is painted")
    never(g, "not", "what is hit inside is answered as that")
    under(g, "under", 0.11, "%d hurt inside: nobody in the floor" % g["n"])
    check(g["least"][0] > 0.25, "it moves them (the least of them %s m: %s)" % tuple(g["least"]))
    under(g, "reach", 0.2, "... a hand goes where it hurts")
    check(g["held"][0] > 0.4, "... and stays there (%s of the time: %s)" % tuple(g["held"]))
    under(g, "after", 0.13, "and they stand as they stood")
    check(b["cough"][0] >= 4 and b["bent"] > 0.25 and b["heard"] > 6, "a fit of coughing: seen, heard, and it bends them (%s, %s sounds, %s m)" % (b["cough"], b["heard"], b["bent"]))
    check(b["stands"] < 0.13 and b["out"] == 0, "... then they stand again; out cold nobody coughs (%s)" % b["stands"])
    check(b["spurt"][1] > b["weak"][1] > 8, "an open artery spurts with every beat, less as there is less to come (%s, %s)" % (b["spurt"], b["weak"]))
    check(b["bound"] == [0, 0] and b["none"] == [0, 0], "... until it is bound; and none of it for whoever wants no blood")
    check(b["drip"][1] >= 4 and b["dressed"] == [0, 0] and b["off"] == [0, 0], "an open wound drips, a dressed one does not, and far off nobody troubles with it (%s)" % b["drip"])
    check(b["left"] == [0, 0] and not b["errs"], "nothing of it is left behind %s" % (b["errs"][:2] or b["left"]))


def c_current(d):
    never(d, "junk", "a current through every body in every way they are held: every joint a number")
    check(not d.get("errs"), "... and nothing of the stand's own drawing goes wrong (%s)" % (d.get("errs"),))
    under(d, "thigh", 0.88, "the thighs never swing further forward than the stand's envelope, whatever goes through them")
    under(d, "wide", 0.002, "... and the legs no further apart than it")
    under(d, "knee", 0.05, "... no knee bends the wrong way")
    under(d, "elbow", 0.02, "... nor an elbow")
    check(d["none"], "nobody shocks them: nothing of it on them, and nothing of it drawn")
    check(d["stays"] < 0.012, "what it has left on them - singed hair, burnt skin - is no pose of its own (%.3f m)" % d["stays"])
    lo, hi = (lambda k: d[k + "-"][0]), (lambda k: d[k + "+"][0])
    check(lo("back") > 0.5 and hi("knee") < 0.2 and lo("toe") > 0.3 and lo("arm") > 0.15, "while it runs: the head thrown back (%.2f rad at least), the legs driven straight (%.2f), the toes pointed (%.2f), the arms drawn in (%.2f)" % (lo("back"), hi("knee"), lo("toe"), lo("arm")))
    check(lo("shake") > 0.004 and lo("jerk") > 0.012, "... and all of them shaking (%.3f m from one frame to the next), then the jerks (%.3f m)" % (lo("shake"), lo("jerk")))
    check(lo("hang") > 0.12, "after it they hang from the cuffs, the chin on the chest (%.2f rad)" % lo("hang"))
    check(lo("beads") > 700 and lo("bones") == 1, "strands of it all along them (%d beads of light at the least), their bones standing in it" % lo("beads"))
    check(lo("light") > 0.4 and hi("jump") < 0.2, "how bright it is swells and fades: %.2f at the most, and never by more than %.2f from one frame to the next" % (hi("light"), hi("jump")))
    check(hi("left") == 0 and hi("after") < 0.01 and hi("still") < 0.03, "half a minute after it nothing of it is left, and they are held as they were (%.3f rad)" % hi("still"))
    check(d["first"] > 1.5 and d["beats"] >= 10 and d["slow"] > d["quick"] * 1.3, "a fit: rigid for %.1f s, then %d beats, every %.2f s at first and every %.2f s in the end" % (d["first"], d["beats"], d["quick"], d["slow"]))
    check(d["dead"] < 0.002 and d["redheart"], "a heart that stands still: nothing of them moves (%.4f m), and it is to be seen in them" % d["dead"])
    quiet = {k: v for k, v in d["moves"].items() if v < 0.02 and k not in ("seized",)}
    check(not quiet, "between two of them everybody is in motion (the least: %s)" % (min(d["moves"].items(), key=lambda q: q[1]),))
    check(not d["alike"], "... and each in a way of their own: begging, bargaining, raging, screaming for help, praying, out of their mind, broken (%s)" % (d["alike"][:4],))
    check(sum(n > 60 for n, _, _ in d["wet"]) >= 3 and all(up == 0 and holes == 0 for _, up, holes in d["wet"]), "wet through: the cloth over the thighs darkens (%s texels; a dress that leaves them bare: none), and nothing above the shoulders" % [q[0] for q in d["wet"]])
    check(all(n > 10 and off == 0 and again == 0 for n, off, again in d["singed"]), "singed: hair, and only hair (%s texels); dried, the cloth is as it was" % [q[0] for q in d["singed"]])


def c_stains(d):
    from sentient.sim import stains as ST
    for k, what in (("changes", "the same stain is the same every time it is drawn"), ("twins", "... and no two are alike"), ("nothing", "... and there is something of each"), ("twice", "no texel of it twice"),
                    ("tone", "... each as thick as blood gets"), ("doubled", "its rectangles do not lie over one another"), ("covers", "... and cover its texels, all of them and no others"),
                    ("gaps", "nothing is missing where the world is there"), ("floats", "every texel of it lies on something: a step, a carpet, a table, snow"), ("under", "... and in nothing")):
        never(d, k, "%s (%d of them)" % (what, d["n"]) if k == "changes" else what)
    under(d, "more", 1.32, "a pool is as big as it is said to be: no bigger")
    under(d, "less", 1.32, "... and no smaller")
    under(d, "far", 0.0, "nothing of it is farther off than it can have flown")
    under(d, "late", 14.0, "... and what runs down a wall is down before long (s)")
    under(d, "pieces", 0.85, "it takes fewer rectangles than texels")
    on = d["on"]
    check(set(on["slab"].get("2", {})) >= {"0.50"} and "0.50" not in on["slab"].get("1", {}), "what flies lands on a step, what runs does not climb it (%s; %s)" % (on["slab"].get("2"), on["slab"].get("1")))
    check("-1.00" in on["down"].get("2", {}) and not on["down"].get("1") and not on["pit"] and not on["pond"], "... it falls down a step; into a pit or a pond, and it is gone (%s)" % on["down"].get("2"))
    check(set(on["block"].get("2", {})) == set() and "1.00" not in on["block"].get("0", {}), "a whole block stops it")
    side, n, bad, at = d["wall"]
    check(side == 4 and n > 200 and bad == 0 and at == 3, "against a wall: on the wall, not in the gap in it nor behind what stands before it (%s texels)" % n)
    check(d["unloaded"] == [True, True], "where the world is not there yet it waits for it")
    p = d["page"]
    check(p["none"] == 0 and p["cells"] == 2 and p["meshes"] == 4 and p["same"], "the page draws all it is told of, two passes to a stretch of ground (%s)" % p)
    check(0 <= p["now"] <= 60, "... by the world's own clock (%s s)" % p["now"])
    check(p["washed"] and p["grows"], "washed at, it lies as it lay; when there is more of it it is laid anew")
    check(p["loads"] == [True, False], "what lay beyond the edge of the world is there when the world is")
    check(p["dug"], "a block goes from under it, and what lay there is gone with it")
    check(p["off"] is False and p["back"] is True, "none of it for whoever wants no blood")
    check(p["scrub"][0] >= 2 and p["scrub"][1] > 0 and p["settles"] == 0, "scrubbed at: seen and heard, and nothing left hanging about (%s)" % p["scrub"])
    check(p["left"] == [2, 4] and p["anew"][:2] == [1, 2] and p["anew"][2] and p["gone"] == [0, 0, 0] and p["listens"] == 0, "gone, it is gone, and no mesh of it left (%s, %s, %s)" % (p["left"], p["anew"], p["gone"]))
    check([float(x) for x in d["life"]] == [float(x) for x in ST.LIFE], "the page and the server agree how long it is there")
    check(not d["errs"], "nothing goes wrong over it %s" % (d["errs"][:2] or ""))


def c_events(d):
    game = open(os.path.join(ROOT, "web/js/game.js"), encoding="utf-8").read()
    known = set(re.findall(r"'(\w+)'", re.search(r"ARSENAL_FX = new Set\(\[(.*?)\]", game).group(1)))
    check(not d["errs"], "every event of every weapon is drawn without an error %s" % (d["errs"][:2] or ""))
    check(known <= set(d["kinds"]), "all that the page hands to the arsenal were tried %s" % (sorted(known - set(d["kinds"])) or ""))
    sent = set()
    for base, _, files in os.walk(os.path.join(ROOT, "sentient")):
        for f in files:
            if f.endswith(".py"):
                sent |= set(re.findall(r'"t": "fx", "kind": "(\w+)"', open(os.path.join(base, f), encoding="utf-8").read()))
    lost = sorted(k for k in sent if k not in known and "'%s'" % k not in game and not re.match(r"(hollow|display|breeder)_", k))
    check(not lost, "there is no effect the server sends that the page doesn't know %s" % (lost or ""))
    check(d["sounds"] > 1500, "they are heard (%d sounds made)" % d["sounds"])
    check(d["busy"] > 20 and d["burning"] > 5, "they are seen (%d effects at once; somebody on fire: %d)" % (d["busy"], d["burning"]))
    check(d["left"] == 0 and d["children"] == 0, "and nothing of them is left behind (%d, %d)" % (d["left"], d["children"]))
    check(d["asked"], "a weapon the browser doesn't know is asked for")
    check(d["panes"] > 20, "a pane of glass in the way of a shot is seen to be hit (%d)" % d["panes"])


def main():
    only = [a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--only=")]
    t0, sections = time.time(), only[0] if only else list(SECTIONS)
    if not HP.THREE or not shutil.which("node"):
        print("skipped: Node.js and the browser's 3D library are needed")
        return 0
    r = run(sections, "-v" in sys.argv)
    for k in sections:
        d = r.get(k) or {"error": "no result"}
        tops = d.pop("TOP", {})
        print("\n-- %s (%.1f s)" % (k, d.get("ms", 0) / 1000.0))
        if "-v" in sys.argv or tops:
            print(json.dumps(d)[:2600])
            for q, l in tops.items():
                print("     %-8s" % q, "; ".join("%s %s" % (b, a) for a, b in l))
        if "error" in d:
            check(False, "%s ran to its end: %s" % (k, d["error"]))
        else:
            globals()["c_" + k](d)
    print("\n%s in %.0f s" % ("ALL OK" if not FAILS else "%d FAILED:\n  " % len(FAILS) + "\n  ".join(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
