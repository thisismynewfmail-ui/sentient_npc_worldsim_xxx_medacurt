// An android as somebody to look at: the parts it is made of (limbs.js, torso.js, heads.js) hung on the skeleton every person
// has (person.js HumanModel, which this extends), so whatever a body does in this world - walks a kerb, takes a blow, sits,
// aims, falls and gets up - an android's does too, with its own weight, its own stops and stutters (moves.js).
//
// Every part is its own true size.  A nandroid with a labor robot's arm has a labor robot's arm: the shoulder stands out as
// far as the arm needs, the other one is still her own.  Legs that don't match are brought to one length with a strut at the
// hip.  What isn't there isn't drawn: a socket, its wires.
//
//   whole   a figure.   head, bust   a thing: it lies as it was dropped, rolls over the ground it is kicked across, looks
//   about with what it has.  In a machine it is held by the neck and may turn as far as the machine lets it (TURN).
//
// `new HumanModel(app)` gives one of these for an android's appearance (sentient/androids/person.py appearance: {android,
// head: a look, body: a look or null, outfit, dirt}): the class registers itself below.
//   loose(look, body)  a part, or a head and what is under it, as a thing by itself: on the ground, in a hand, in a bin
import * as THREE from 'three';
import { HumanModel } from '../person.js';
import { NpcArms } from '../weapons/npcweapon.js';
import { BodyReact } from '../weapons/reactions.js';
import { Fall } from '../weapons/fall.js';
import { angleDiff } from '../util.js';
import { LOOK_PX, KIND, PAT, Kit, fin, clamp, lerp } from './kit.js';
import { parseLook } from './designs.js';
import { buildArm, buildLeg } from './limbs.js';
import { buildTorso } from './torso.js';
import { buildHead } from './heads.js';
import { rigOf } from './rigs.js';
import { AndroidFace } from './face.js';
import { STILL } from './yard.js';
import { androidMaterial } from './mat.js';
import { Moves } from './moves.js';
import { Nod } from './nod.js';
import { dress } from './clothes.js';

const SIDE = { l_arm: -1, l_leg: -1, r_arm: 1, r_leg: 1 };
// how far a head in a machine can turn and nod: [side to side, up, down]
const TURN = { android_rack: [0.5, 0.2, 0.3], cortex_terminal: [0.6, 0.2, 0.4], cortex_server: [0.2, 0.05, 0.1], head_lamp: [1.1, 0.1, 0.75], head_harness: [0, 0, 0], head_plinth: [0.8, 0.25, 0.4], head_sign: [0.7, 0.2, 0.4],
  head_turnstile: [1.2, 0.2, 0.4], head_vendor: [0.5, 0.15, 0.3], head_jukebox: [0.7, 0.2, 0.35], head_scarecrow: [0.4, 0.1, 0.3], head_intercom: [0.35, 0.1, 0.3],
  head_clock: [0.35, 0.1, 0.35], head_mirror: [0.8, 0.2, 0.35], head_teller: [0.7, 0.2, 0.45], head_press: [0.8, 0.2, 0.4], head_vane: [0.5, 0.1, 0.5], head_siren: [0.9, 0.15, 0.4], head_switch: [0.6, 0.15, 0.4], head_examiner: [0.7, 0.2, 0.55], head_safe: [0.25, 0.08, 0.15],
  head_mender: [0.9, 0.2, 0.5], head_appraiser: [0.6, 0.15, 0.45], head_tutor: [1.0, 0.2, 0.4], head_confessor: [0.4, 0.1, 0.35], head_organ: [0.6, 0.35, 0.3], head_arcade: [0.5, 0.15, 0.35], head_striker: [0.5, 0.35, 0.3], head_fountain: [0.12, 0.05, 0.1], head_boiler: [0.3, 0.1, 0.2],
  head_cradle: [0.7, 0.1, 0.75], head_chess: [0.6, 0.15, 0.6], head_tank: [0.8, 0.25, 0.3], head_planter: [0.7, 0.2, 0.35], head_hatstand: [0.9, 0.2, 0.5], head_beer: [0.8, 0.2, 0.45], head_toaster: [0.4, 0.15, 0.35], head_range: [0.8, 0.2, 0.6],
  head_still: [0.2, 0.05, 0.15], head_minute: [0.5, 0.2, 0.3], head_tuner: [0.1, 0.05, 0.1], head_lethe: [0.35, 0.05, 0.05], head_copy: [0.5, 0.1, 0.2], head_merry: [0.5, 0.25, 0.4], head_dreadful: [0.3, 0.12, 0.2], head_proxy: [0.12, 0.05, 0.1], head_dreamer: [0.3, 0.05, 0.6],
  head_breather: [0.4, 0.1, 0.5], head_understudy: [0.8, 0.2, 0.45], head_judas: [0.6, 0.12, 0.35], head_grader: [0.3, 0.05, 0.85], head_trough: [0.7, 0.15, 0.5], head_vat: [0.9, 0.2, 0.6], head_furnace: [0.6, 0.12, 0.5], head_knell: [0.15, 0.05, 0.15], head_overseer: [0.8, 0.05, 0.8],
  head_ear: [0.12, 0.06, 0.08], head_loyal: [0.1, 0.05, 0.08], head_saint: [0.3, 0.1, 0.5], head_pawn: [0.6, 0.55, 0.3], head_judge: [0.7, 0.1, 0.7], head_loom: [0.35, 0.08, 0.4], head_scraper: [0.1, 0.45, 0.05], head_trophy: [0.7, 0.15, 0.4], head_numbers: [0.2, 0.08, 0.3],
  head_litany: [0.7, 0.2, 0.4], head_herald: [0.2, 0.15, 0.15], head_threnody: [0.12, 0.08, 0.12] };

// what a yard machine is doing when it is doing it (sentient/androids/errand.py)
const WORKING = new Set(['sweep', 'wipe', 'work', 'reach_up', 'reach', 'water', 'farm', 'build', 'offer', 'play', 'shelter', 'bear', 'call', 'mop', 'pour', 'look_around', 'harvest', 'fit']), NONE = {};
// what a face shows, as a frame has it: [shrinking from it, squaring up to it, let down by it]
const MOOD = { scared: [1, 0, 0], scream: [1, 0, 0], gasp: [0.7, 0, 0], worried: [0.45, 0, 0.1], uneasy: [0.25, 0, 0], surprised: [0.3, 0, 0], pain: [0.55, 0.1, 0.2], agony: [0.9, 0.2, 0.3], wince: [0.5, 0, 0], seized: [0.9, 0, 0], angry: [0, 1, 0], gritted: [0.1, 0.8, 0], disgusted: [0, 0.4, 0], sad: [0, 0, 0.8], crying: [0.1, 0, 1], ashamed: [0.2, 0, 0.6] };

// ------------------------------------------------------------------------------------------------- parts, made once
const cache = new Map();
const KEEP = 190;
export function part(p) {
  const key = p.str.split('+')[0] + (SIDE[p.s] ? ':' + p.s[0] : '');
  let e = cache.get(key);
  if (e) { cache.delete(key); cache.set(key, e); return e; }
  const o = p.s === 'head' ? buildHead(p) : p.s === 'torso' ? buildTorso(p) : p.s.endsWith('arm') ? buildArm(p, SIDE[p.s]) : buildLeg(p, SIDE[p.s]);
  o.geos = o.S.build();
  for (const k in o.geos) o.geos[k].userData.shared = true;             // (whoever wears one: never freed with them)
  o.S.k = {};
  e = o; cache.set(key, e);
  if (cache.size > KEEP) for (const [k, v] of cache) { if (cache.size <= KEEP) break; if (v.used) { v.used = 0; continue; } cache.delete(k); for (const g in v.geos) v.geos[g].dispose(); }
  return e;
}

// ------------------------------------------------------------------------------------------------- a figure
export class AndroidModel extends HumanModel {
  // (called by HumanModel's constructor: nothing of this class's own is set before it)
  _parts(app) {
    const head = parseLook(app.head) || parseLook('b.0.h.3.777777700000'), body = app.cube ? null : parseLook(app.body);
    const P = this.P = { head: part(head), torso: body ? part(body) : null }; this.looks = { head, body };
    for (const s of ['l_arm', 'r_arm', 'l_leg', 'r_leg']) { const q = body && body.on[s]; P[s] = q && !(P.torso.tracked && s.endsWith('leg')) ? part(q) : null; }
    for (const k in P) if (P[k]) P[k].used = 1;
    return P;
  }

  _measure(app) {
    const P = this._parts(app), h = P.head, t = P.torso, L = P.l_leg, R = P.r_leg, la = P.l_arm, ra = P.r_arm, any = (a, b, f, d) => { const v = [a, b].filter(Boolean).map(f); return v.length ? Math.max(...v) : d; };
    this.kind = !t ? 'head' : t.tracked || L || R || la || ra ? 'whole' : 'bust';
    const c = h.S.c, A = t && t.tracked ? 1 : any(L, R, (x) => x.A, 1), S = t && t.tracked ? 1 : any(L, R, (x) => x.B, 1), arm = ra || la, legs = t && !t.tracked && (L || R);
    const B = { age: 30, grow: 1, child: 1, fem: c === 'fembot' ? 1 : c === 'nandroid' ? 0.55 : 0, masc: 0, adultF: 0, form: 'slim', slimTex: true, sex: app.sex, head: h.h,
      chestW: t ? t.chestW : 4, chestD: t ? t.chestD : 3, chestH: t ? t.chestH : 1, waistW: t ? t.waistW : 3, waistD: t ? t.waistD : 2, waistH: t ? t.waistH : 0.5, hipsW: t ? Math.min(t.hipsW, 8) : 4, hipsD: t ? Math.min(t.hipsD, 5) : 3, hipsH: t ? t.hipsH : 0.5, hipsZ: t ? t.hipsZ : 0, bust: t ? t.bust : 0,
      armW: arm ? arm.w : 2, armD: arm ? arm.d : 2, upperArm: (arm ? arm.U : 4) + 1.5, lowerArm: arm ? arm.L + arm.H * 0.45 + 1.3 : 5,
      thighLen: A, shinLen: S, legW: any(L, R, (x) => x.w, 2), legD: any(L, R, (x) => x.w, 2), shinW: any(L, R, (x) => x.shin, 1.6), shinD: any(L, R, (x) => x.shin, 1.6), gap: 0.2, neckH: t ? t.neckH : 0 };
    B.legX = legs ? Math.max(t.hip[0], (L ? L.w : 0) * 0.5 + 0.05, (R ? R.w : 0) * 0.5 + 0.05) : 1.4;
    B.legLen = legs ? A + S : t && t.tracked ? 0 : 0; B.torsoH = t ? t.chestH + t.waistH + t.hipsH : 0;
    B.total = B.legLen + B.torsoH + B.neckH + h.h;
    return B;
  }

  // a piece at a time (HumanModel.begin): what takes most of it are the parts, and those are kept (part) - each by itself, then all of it put together
  *stages(app) {
    const no = this._no = (this._no || 0) + 1, one = (p) => { if (p) part(p).used = 1; return p ? p.s : 'nothing'; };
    if (app.cube) for (const q of (app.cube.of || []).flatMap((l) => String(l).split('+'))) yield one(parseLook(q));        // (what is in a cube: _cubing)
    else {
      const head = parseLook(app.head), body = parseLook(app.body); if (head) yield one(head);
      if (body) { yield one(body); const t = part(body); for (const s of ['l_arm', 'r_arm', 'l_leg', 'r_leg']) if (body.on[s] && !(t.tracked && s.endsWith('leg'))) yield one(body.on[s]); }
    }
    if (this.gone || this._no !== no) return;
    for (const q of this._make(app)) { yield q; if (this.gone || this._no !== no) return; }
  }

  build(app) { this._no = (this._no || 0) + 1; for (const q of this._make(app)) void q; }

  // (yield: here it may be left for the next frame)
  *_make(app) {
    this._dropTools(); this.toolMesh = null; this.toolKey = null;
    this._freeOwn();
    for (const ch of [...this.group.children]) this.group.remove(ch);
    this.app = app;
    const B = this.B = this._measure(app), P = this.P, s = this.s = LOOK_PX, H = this.head = P.head;
    this.alien = null; this.dims = { H: B.total * s, s, B, child: 1, legLen: Math.max(0.35, B.legLen * s), view: this.kind === 'whole' ? 1.04 : app.body ? 1.35 : 1.95 };
    { const T = P.torso; if (T && T.errand) { const D = this.dims, F = T.frame; D.eye = (B.total - H.h * 0.45) * s; D.H = Math.max(D.H, T.high * s); if (F) D.frame = [F[0] * s, Math.max(F[1], B.total + 1) * s]; } }
    this.skin = { pieces: [], canvas: null, texture: null };
    this.cls = H.S.c;
    const face = this.aface = new AndroidFace(H.S, H.S.d, H.S.c); if (app.blind) { face.blind = true; face.draw(); }
    this.face = { tex: face.tex, hl: face.hl, update: (st) => { face.update(st, this._fdt || 0.033); this.face.hl = face.hl; }, dispose: () => face.dispose() }; yield 'face';
    const mat = this.mat = this.faceMat = androidMaterial({ face: face.tex }); face.lazy = true; mat.onBeforeRender = () => face.seen();
    mat.userData.uDirt.value = Math.max(clamp(app.dirt || 0) * 0.9, P.torso && P.torso.errand ? 0.34 : 0);
    this.materials = [mat];
    this.mask = null; this.tells = new Blink(this.cls, app.seed || 7, this); this.cloakF = 0; this.cloakOn = false;
    const J = (name, parent, x = 0, y = 0, z = 0) => { const o = new THREE.Object3D(); o.name = name; o.position.set(x, y, z); parent.add(o); return o; };
    const root = this.root = J('root', this.group); root.scale.setScalar(s);
    const T = P.torso, j = this.j = {}, tr = T && T.tracked;
    // (a head by itself: its neck is where it is, there is nothing under it)
    const some = T ? 1 : 0;
    j.hips = J('hips', root, 0, B.legLen, 0);
    j.spine = J('spine', j.hips, tr ? T.post[0] : 0, B.hipsH * some, tr ? T.post[1] : 0);
    j.chest = J('chest', j.spine, 0, B.waistH * some, 0);
    j.neck = J('neck', j.chest, 0, B.chestH * some, 0);
    j.head = J('head', j.neck, 0, B.neckH || 0, 0);
    this.legs = { L: !!P.l_leg, R: !!P.r_leg }; this.arm = { L: P.l_arm, R: P.r_arm };
    for (const side of ['L', 'R']) {
      const sx = side === 'L' ? -1 : 1, a = side === 'L' ? P.l_arm : P.r_arm, U = a ? a.U : B.upperArm - 1.5, F = a ? a.L : 4, sh = T ? T.sh : [2, 1, 0];
      const S = J('shoulder' + side, j.chest, sx * (sh[0] + (a ? a.inset : 0.5)), sh[1], sh[2]); S.rotation.order = 'ZXY'; j['shoulder' + side] = S;
      const E = j['elbow' + side] = J('elbow' + side, S, 0, -U, 0);
      j['wrist' + side] = J('wrist' + side, E, 0, -B.lowerArm, 0);
      j['grip' + side] = J('grip' + side, E, 0, -(a ? a.L + a.H * 0.45 : B.lowerArm - 1.3), -0.3);
      const hd = j['hand' + side] = J('hand' + side, E, 0, -F, 0); hd.rotation.order = 'YXZ';
      j['fingers' + side] = J('fingers' + side, hd, 0, -(a ? a.knuckle : 0.7), 0);
      j['hip' + side] = J('hip' + side, j.hips, sx * B.legX, 0, T ? T.hip[1] : 0);
      j['knee' + side] = J('knee' + side, j['hip' + side], 0, -B.thighLen, 0);
      j['ankle' + side] = J('ankle' + side, j['knee' + side], 0, -B.shinLen, 0);
    }
    j.gripTip = J('gripTip', j.elbowR, 0, -B.lowerArm - 0.4, -0.3);
    // ---- the parts on their joints
    this.meshes = {}; this.hinges = []; this.skirts = []; this.spins = []; this.own = []; this.worn = []; this.ties = [];
    const put = (o, geo, name) => { if (!geo) return null; const m = new THREE.Mesh(geo, mat); o.add(m); if (name) this.meshes[name] = m; return m; };
    put(j.head, H.geos.head, 'head');
    // (what it is in, if it is in something one carries: rigs.js - drawn round it, and the head set where its collar is)
    this.rg = null; const RD = app.rig && !T ? rigOf(app.rig) : null;
    if (RD) { const G = {}; for (const n in RD.at) put(G[n] = J('rig_' + n, root, ...RD.at[n]), RD.parts[n]); this.rg = { d: RD, J: G }; j.chest.position.set(...RD.neck); j.chest.scale.setScalar(RD.k || 1); this.dims.H = Math.max(this.dims.H, RD.h * s); this.dims.frame = [-1.5 * s, (RD.h + 1.5) * s]; this.dims.eye = (RD.neck[1] + H.h * 0.5) * s; }
    // (what hangs from what hangs: a ponytail is a chain of them)
    this.hairs = []; const hang = {};
    for (const h of H.swing) { const up = h.on && hang[h.on], piv = up ? J('hinge_' + h.j, up.piv, h.at[0] - up.at[0], h.at[1] - up.at[1], h.at[2] - up.at[2]) : J('hinge_' + h.j, j.head, ...h.at); put(piv, H.geos[h.j]); const e = hang[h.j] = { piv, at: h.at, sway: h.sway, side: h.side || 0, on: up || null, deep: up ? up.deep + 1 : 0, back: h.at[2] > this.head.w * 0.8 || String(h.j).startsWith('hairB'), x: 0, z: 0, vx: 0, vz: 0, k: (app.seed || 1) % 6 + h.at[0] }; this.hairs.push(e); }
    if (T) {
      put(j.chest, T.geos.chest, 'chest'); put(j.spine, T.geos.spine, 'spine'); put(j.hips, T.geos.hips, 'hips');
      this.rig = null; if (T.rig) { const G = this.rig = { hips: j.hips, spine: j.spine, chest: j.chest, neck: j.neck, root }; for (const q of T.rig) put(G[q.j] = J('r_' + q.j, G[q.on] || j.hips, ...q.at), T.geos[q.j]); }
      if (tr) { this.belt = put(j.hips, T.geos.tracks); for (const q of T.spin) { const piv = J(q.j, j.hips, ...q.at); put(piv, T.geos[q.j]); this.spins.push({ piv, v: q.v, ax: q.ax || 'y' }); } }
      for (const side of ['L', 'R']) {
        const a = this.arm[side], l = side === 'L' ? P.l_leg : P.r_leg;
        if (a) { put(j['shoulder' + side], a.geos.upper, 'shoulder' + side); put(j['elbow' + side], a.geos.fore, 'elbow' + side); put(j['hand' + side], a.geos.hand); put(j['fingers' + side], a.geos.fingers); }
        else this._socket(j.chest, side, T, mat);
        if (l) {
          // (brought to the length of the longer: a little stretched, then a strut)
          const kA = Math.min(1.14, B.thighLen / l.A), kB = Math.min(1.14, B.shinLen / l.B), gap = B.thighLen - l.A * kA, gapB = B.shinLen - l.B * kB;
          const th = put(j['hip' + side], l.geos.thigh, 'hip' + side); th.scale.y = kA; th.position.y = -gap; if (gap > 0.25) this._strut(j['hip' + side], gap, l.w, mat);
          const sh = put(j['knee' + side], l.geos.shin, 'knee' + side); if (sh) { sh.scale.y = kB; sh.position.y = -gapB; if (gapB > 0.25) this._strut(j['knee' + side], gapB, l.shin, mat); }
          const ft = put(j['ankle' + side], l.geos.foot); void ft;
        }
      }
    }
    yield 'put together';
    // ---- what they have on
    try { dress(this, app.outfit || {}, put); } catch (e) { if (!AndroidModel._warned) { AndroidModel._warned = 1; console.warn('an android\'s clothes', e); } }
    yield 'dressed'; this.belly = null; this.pregF = 0;
    if (this.collar) this.collar.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
    this.collar = null; if (this.collarOn) { this.collarOn = false; this.setCollar(true); }
    this.gearMats = []; this.crown = null; this.crownAnchor = null; this.markMesh = null; this.markKind = 0; this.clamp = null; this.clampAnchor = null; this.glint = null;
    this.group.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; o.frustumCulled = true; } });
    this._applyLight();
    this.heldKey = null; this.heldMesh = null;
    if (this.arms) this.arms.dispose();
    this.arms = new NpcArms(this);
    if (!this.rx) this.rx = new BodyReact(this); if (!this.fall) this.fall = new Fall(this);
    if (!this.andr || this.andr.cls !== this.cls) this.andr = new Moves(this, this.cls);
    this.andr.m = this; this.power = this.power ?? 1; this._drawn = false; this._marksKey = null; this._ad = this._ad || {};
    // a head as a ball: what it rolls on
    this.ball = { c: H.h * 0.49, e: [H.w + 0.35, H.h * 0.5 + 0.1, H.w * 0.96 + 0.3] };
    // (and how far it reaches each way, hair and hat and all: [left, right], [down, up], [front, back] of its middle - it lies on that)
    const bb = H.geos.head && H.geos.head.boundingBox, c0 = this.ball.c, E = this.ball.e; this.ball.r = bb ? [[-bb.min.x, bb.max.x], [c0 - bb.min.y, bb.max.y - c0], [-bb.min.z, bb.max.z]].map((v, i) => v.map((x) => clamp(x, E[i] * 0.9, E[i] * 1.7))) : E.map((x) => [x, x]);
    this.cubeM = null; if (app.cube) { yield 'whole'; yield* this._cubing(app.cube); }
  }

  // through the compactor of a reclamation works (sentient/androids/plant): all of them, in a box - their own plates, their own hair, and on one side of it their
  // own face, that still moves.  c: {sz: how long an edge, of: the looks of what went in}   (AndroidModel.pressing: plant/cargo.js)
  *_cubing(c) {
    const f = AndroidModel.pressing; if (!f) return; const s = c.sz || 0.5; let geo = null; try { this.power = this.power ?? 1; geo = yield* f(c.of || [], [s, s, s], (this.app.seed || 7) % 9973, this); } catch (e) { console.error('a cube:', e); } if (!geo) return;
    this.own.push(geo); this.cubeM = new THREE.Mesh(geo, this.mat); this.cubeM.frustumCulled = true; this.group.add(this.cubeM); this.root.visible = false; this.dims.H = s; this.dims.eye = s * 0.55; this.dims.view = 1.5 * s + 0.35; const h = s / 2 / this.s; this.ball.c = h; this.ball.e = [h, h, h]; this.ball.r = [[h, h], [h, h], [h, h]];
  }

  // an arm socket with nothing in it: a dark cup, a contact ring, what was pulled out of it
  _socket(o, side, T, mat) {
    if (T.tracked) return;
    const s = side === 'L' ? -1 : 1, K = new Kit({ wear: 0.4, seed: 5 }), r = this.P.torso.S.c === 'labor' ? 1.1 : 0.62;
    K.push(s * (T.sh[0] + 0.02), T.sh[1], T.sh[2], 0, 0, -s * Math.PI / 2); K.lathe([[0.16, r], [0.1, r * 0.8], [-0.24, r * 0.7]], fin('#8b9097', { k: KIND.chrome, gloss: 0.4 }), { seg: 12 }); K.lathe([[-0.2, r * 0.72], [-0.22, 0.02]], fin('#15161a', { k: KIND.rubber, gloss: 0.1 }), { seg: 12 }); K.pop();
    if (this.P.torso.S.q <= 3) K.wires(s * (T.sh[0] + 0.1), T.sh[1] - 0.1, T.sh[2], 3, 2.2, { spread: 0.5 });
    this._add(o, K, mat);
  }
  // a hip with no leg in it
  _stump(side) { const T = this.P.torso; if (!T || T.tracked) return; const x = (side === 'L' ? -1 : 1) * this.B.legX, r = this.cls === 'labor' ? 1.25 : 0.8, K = new Kit({ wear: 0.4, seed: 8 }); K.push(x, -0.1, T.hip[1], Math.PI, 0, 0); K.lathe([[0.3, r], [0.1, r * 0.9], [-0.4, r * 0.8]], fin('#8b9097', { k: KIND.chrome, gloss: 0.4 }), { seg: 12 }); K.lathe([[0.02, r * 0.78], [0, 0.02]], fin('#15161a', { k: KIND.rubber, gloss: 0.1 }), { seg: 12 }); K.pop(); K.wires(x, -0.5, T.hip[1], 4, 2.6, { spread: 0.6 }); this._add(this.j.hips, K); }
  // one of its limbs is not there any more: nothing else about it changes, and it is where it was (plant/: taken off it, joint by joint)
  lose(slot) {
    const arm = slot.endsWith('arm'), X = slot[0] === 'l' ? 'L' : 'R', o = this.j[(arm ? 'shoulder' : 'hip') + X]; if (!o || !this.P[slot]) return false; o.visible = false; this.P[slot] = null; if (arm) { this.arm[X] = null; this._socket(this.j.chest, X, this.P.torso, this.mat); } else { this.legs[X] = false; this._stump(X); }
    this.group.traverse((q) => { if (q.isMesh) { q.castShadow = false; q.receiveShadow = false; } }); return true;
  }
  // nobody on it: a collar, and what was pulled out of it
  behead() { this.j.head.visible = false; this.power = 0; this.mat.userData.uPower.value = 0; const T = this.P.torso, K = new Kit({ wear: 0.5, seed: 4 }), r = T.neckR || 0.8; K.lathe([[0.7, r * 0.9], [0.5, r * 1.05], [0, r]], fin('#6d737a', { k: KIND.chrome, gloss: 0.3 }), { seg: 12 }); K.lathe([[0.55, r * 0.86], [0.5, 0.02]], fin('#15161a', { k: KIND.rubber, gloss: 0.1 }), { seg: 12 }); K.wires(0, 0.6, 0, 6, 2.4, { spread: 0.8 }); this._add(this.j.neck, K); }
  _strut(o, len, w, mat) {
    const K = new Kit({ wear: 0.4, seed: 3 }), b = fin('#7d828a', { k: KIND.chrome, gloss: 0.4 }), d = fin('#2f3136', { k: KIND.paint, gloss: 0.2 });
    K.rod([0, 0.1, 0], [0, -len - 0.4, 0], w * 0.2, b, { seg: 8 }); K.lathe([[-len * 0.2, w * 0.36], [-len * 0.2 - 0.4, w * 0.36]], d, { seg: 10, cap: true }); K.lathe([[-len + 0.2, w * 0.42], [-len - 0.3, w * 0.42]], d, { seg: 10, cap: true }); for (const s of [-1, 1]) K.rod([s * w * 0.32, 0, 0], [s * w * 0.32, -len - 0.2, 0], 0.09, b, { seg: 5 });
    this._add(o, K, mat);
  }
  // geometry that is this model's own (freed with it)
  _add(o, K, mat = this.mat) { const g = K.build(); if (!g) return null; this.own.push(g); const m = new THREE.Mesh(g, mat); o.add(m); return m; }
  _freeOwn() { if (this.own) for (const g of this.own) g.dispose(); this.own = []; if (this.props) for (const k in this.props) for (const g of this.props[k].g) g.dispose(); this.props = null; if (this.face) this.face.dispose(); if (this.mat) this.mat.dispose(); }
  dispose() {
    this.gone = true;
    if (this.arms) { this.arms.dispose(); this.arms = null; }
    this._dropTools();
    if (this.collar) this.collar.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
    if (this.heldMesh && this.heldMesh.userData.free) this.heldMesh.userData.free();
    for (const k of this.skirts || []) if (k.dispose) k.dispose();
    this._freeOwn();
    if (this.group.parent) this.group.parent.remove(this.group);
  }

  voice() { const c = this.cls, r = ((this.app.seed || 7) % 97) / 97; return { f: { basic: 118, fembot: 205, nandroid: 262, labor: 76, tracked: 140, errand: 92 }[c] + r * 34, kid: false, robot: { basic: 1, tracked: 1, errand: 0.95, labor: 0.8, fembot: 0.4, nandroid: 0.3 }[c] }; }
  setPregnancy() {}

  // what flies off when they are struck (weapons/impact.js), and what they ring like: chips of the shell in its own colour, sparks, coolant
  get pelt() {
    const p = this.looks && (this.looks.body || this.looks.head), k = p ? this.P[this.looks.body ? 'torso' : 'head'].S.shellHex : '#9a9a9a', c = this.cls;
    return this._pelt && this._pelt.c === k ? this._pelt : (this._pelt = { c: k || '#9a9a9a', n: 4, size: c === 'labor' ? 0.034 : 0.024, box: true, life: 1.3, grav: 9.8, blood: [0x1c4650, 0x3a7c86], sparks: true,
      ring(ars, w, d, sev, o) { const au = ars.game.audio, v = 1 / (1 + d * 0.2); if (/shock|zap|sizzle|frost|crack/.test(w) || !au || !au._burst) return ars.sound(w, d, o); if (c === 'nandroid' || c === 'fembot') { au._burst(2900, 0.05, (0.24 + sev * 0.3) * v, 5); au._burst(900, 0.07, 0.3 * v, 1.6); if (c === 'nandroid') au._tone(1900 + Math.random() * 500, 0.11, 0.05 * v, 'triangle', 0.8); } else { au._tone(c === 'labor' ? 120 : 210, 0.24, (0.14 + sev * 0.16) * v, 'triangle', 0.72); au._burst(700, 0.08, (0.3 + sev * 0.4) * v, 2.4); au._burst(3200, 0.03, 0.2 * v, 6); } } });
  }

  // ------------------------------------------------------------------------------------------------- each frame
  update(dt, s, ctx = {}) {
    const ad = s.ad || {}, u = this.mat.userData; this._ad = ad; this._fdt = dt;
    const dark = !!(s.uncon || s.dead || ad.dk || s.slump), ch = ad.c ?? 1, gl = clamp(ad.g || 0);
    this.t2 = (this.t2 || 0) + dt;
    // the light behind the eyes: full, low, or going out
    const want = dark ? 0 : ch < 0.07 ? 0.3 + 0.25 * Math.sin(this.t2 * 2.1) : clamp(0.62 + ch * 0.6);
    this.power += (want - this.power) * (1 - Math.exp(-dt * (dark ? 3.2 : 2.2)));
    if (Math.abs(this.power - want) < 0.004) this.power = want;
    const stut = gl > 0.3 && Math.random() < gl * dt * 9 ? 0.45 : 1;
    u.uPower.value = this.power * stut; u.uTime.value = this.t2;
    this.aface.power = this.power; this.aface.glitch = gl; this.aface.off = this.power < 0.05;
    if (!s.breath) s.breath = this.cls === 'nandroid' ? [1.2, 0.008] : [1, 0];
    if (this.cubeM) { this._thing(dt, s, { ...ad, f: 'head', m: 'android_rack' }, ctx); this._drawn = true; const tr = this.power > 0.1 && (s.expr && s.expr[0] === 'scared') ? Math.sin(this.t2 * 47) * 0.004 : 0; this.cubeM.rotation.set(tr, 0, tr); return; }
    if (this.kind !== 'whole' || ad.f === 'head' || ad.f === 'bust' || ad.m || ad.car) { this._thing(dt, s, ad, ctx); this._drawn = true; return; }
    this.andr.shape(this.P.torso.tracked ? 'track' : ad.l || (this.legs.L && this.legs.R ? 'walk' : this.legs.L || this.legs.R ? 'hop' : 'crawl'), true);
    if (this.P.torso.tracked && s.sit) s.sit = false;
    super.update(dt, s, ctx);
    this._finish(dt, s, ad, ctx);
  }

  _finish(dt, s, ad, ctx) {
    const j = this.j, B = this.B, M = this.andr, g = M.gait, S = this.s;
    if (this._tilted) { this.root.quaternion.identity(); this._tilted = false; }
    if (g === 'track' && this.rig) this._errand(dt, s, ad, ctx);
    else if (g === 'track') {
      // a chassis: it stays on its tracks whatever else happens to it, and shivers with its motor
      const v = s.speed || 0, on = this.power > 0.1, r = on ? Math.sin(this.t * 38) * 0.02 + (v > 0.2 ? Math.sin(this.t * 13) * 0.05 : 0) : 0;
      this.root.rotation.set(v > 0.2 ? Math.sin(this.t * 9) * 0.006 : 0, 0, 0); this.root.position.set(0, 0, 0); j.hips.position.set(0, r, 0); j.hips.rotation.set(0, 0, 0);
      if (!on) { j.neck.rotation.x = lerp(j.neck.rotation.x, -0.5, 0.2); }
      const d = (s.mv && s.mv[0] < 0 ? -1 : 1) * v * dt / S; this.mat.userData.uTread.value = (this.mat.userData.uTread.value + d) % 1000;
      const work = on && (v > 0.15 || s.anim === 'sweep') ? 1 : 0; this.spinV = (this.spinV || 0) + (work - (this.spinV || 0)) * Math.min(1, dt * 3); for (const q of this.spins) q.piv.rotation[q.ax] += q.v * this.spinV * dt;
    } else if (g === 'crawl') {
      // on its front, hauling itself along on what hands it has
      const v = s.speed || 0, mv = v > 0.06; this.haul = ((this.haul || 0) + dt * (mv ? Math.max(0.35, v / 0.5) : 0)) % 1;
      const f = this.haul * Math.PI * 2, two = this.arm.L && this.arm.R, a = Math.sin(f), up = 0.42 + (mv ? 0.08 * Math.sin(f * (two ? 2 : 1)) : 0.02 * Math.sin(this.t));
      this.root.rotation.set(-(Math.PI / 2 - up), 0, mv ? a * 0.1 : 0); this.root.position.set(0, (B.hipsD * 0.5 + 0.2) * S, 0.3 * B.torsoH * S); j.hips.position.set(0, 0, 0); j.hips.rotation.set(0, 0, mv ? -a * 0.08 : 0);
      j.spine.rotation.set(0.16, 0, 0); j.chest.rotation.set(0.14, 0, mv ? a * 0.1 : 0);
      for (const [n, ph, sx] of [['L', 0, -1], ['R', Math.PI, 1]]) { const b = Math.sin(f + (two ? ph : 0)), r = mv ? b * 0.5 + 0.5 : 0.55; j['shoulder' + n].rotation.set(lerp(1.25, 2.35, r), sx * 0.1, sx * 0.3); j['elbow' + n].rotation.x = lerp(1.35, 0.42, r); }
      j.neck.rotation.x += 0.4; j.head.rotation.x += 0.55 * (this.power > 0.1 ? 1 : 0.2);
    }
    // the hands: their own turn at the wrist, and how far the fingers are closed
    const H = M.hand, k = 1 - Math.exp(-dt * 10);
    for (const [n, sx] of [['L', -1], ['R', 1]]) { const h = H[n], o = j['hand' + n]; o.rotation.x = lerp(o.rotation.x, h[0], k); o.rotation.y = lerp(o.rotation.y, h[1], k); o.rotation.z = lerp(o.rotation.z, h[2], k); const q = j['fingers' + n]; q.rotation.z = lerp(q.rotation.z, -sx * (this.power < 0.06 ? 0.7 : n === 'L' ? H.cL : H.cR), k); }
    M.after(j, dt, s, ad);
    this._prop(M.prop);
    if (!ctx.far) this._swing(dt, s);
  }

  // ---- a yard machine: it goes on what it was given, on joints of its own (errands.js).  What its frame is told, every frame: how it is going and what
  // it is doing; what it feels (the frame shrinks from things, and squares up to them); what has just hit it; what it is looking at; how much is left in the cell
  _errand(dt, s, ad, ctx) {
    let v = (s.mv && s.mv[0] < 0 ? -1 : 1) * (s.speed || 0) / this.s; const j = this.j, S = this.s, G = this.go || (this.go = { gone: (this.app.seed || 1) % 40, k: 0, on: 1, work: 0, at: 0, act: '', v: 0, climb: 0, af: 0, fear: 0, anger: 0, grief: 0, j: [0, 0], jv: [0, 0], rat: 0 }), e = (r) => 1 - Math.exp(-dt * r), on = this.power > 0.1 ? 1 : 0;
    // (up a wall there is no ground speed to go by: how fast it rises is how fast its feet go)
    if ((ad.sp || {}).cl && ctx.worldPos) { const y = ctx.worldPos.y; if (this._wy !== undefined && dt > 0) v = clamp((y - this._wy) / dt / S, -60, 60); this._wy = y; } else this._wy = undefined;
    if (G.act !== s.anim) { G.act = s.anim; G.at = 0; } else G.at += dt;
    const v0 = G.v; G.v += (v - G.v) * e(9); G.af += ((dt > 0 ? clamp((G.v - v0) / dt, -260, 260) : 0) - G.af) * e(14);
    G.gone += v * dt; G.k += ((Math.abs(v) > 1.2 ? 1 : 0) - G.k) * e(7); G.on += (on - G.on) * e(on ? 2.2 : 3.4); if (Math.abs(on - G.on) < 0.002) G.on = on; G.work += ((on && WORKING.has(s.anim) ? 1 : 0) - G.work) * e(5); G.climb += (((ad.sp || {}).cl ? 1 : 0) - G.climb) * e(4);
    const M = MOOD[(s.expr || NONE)[0]] || NONE, mi = clamp(((s.expr || NONE)[1] || 0) * 1.35) * on; G.fear += ((M[0] || 0) * mi - G.fear) * e(6); G.anger += ((M[1] || 0) * mi - G.anger) * e(6); G.grief += ((M[2] || 0) * mi - G.grief) * e(4);
    for (let n = Math.max(1, Math.ceil(dt / 0.016)), h = dt / n; n > 0; n--) for (const i of [0, 1]) { G.jv[i] += (-110 * G.j[i] - 4.6 * G.jv[i]) * h; G.j[i] = clamp(G.j[i] + G.jv[i] * h, -0.5, 0.5); } G.rat *= Math.exp(-dt * 2.4); const ch = ad.c ?? 1;
    this.root.rotation.set(0, 0, 0); this.root.position.set(0, 0, 0); j.hips.position.set(0, 0, 0); j.hips.rotation.set(0, 0, 0); j.spine.rotation.set(0, 0, 0); j.chest.rotation.set(0, 0, 0);
    this.P.torso.go(this.rig, { dt, t: this.t, v: G.v, gone: G.gone, k: G.k, on: G.on, work: G.work, act: s.anim, at: G.at, turn: this.yawV || 0, yv: this.yawV || 0, af: G.af, climb: G.climb, talk: s.talk || 0, fear: G.fear, anger: G.anger, grief: G.grief, jolt: G.j, rattle: G.rat, low: clamp((0.24 - ch) / 0.24), ch, glitch: clamp(ad.g || 0), lx: this.headYaw || 0, ly: this.headPitch || 0, sp: ad.sp || NONE, far: ctx.far }, this);
    if (!on) j.neck.rotation.x = lerp(j.neck.rotation.x, -0.42, 0.2);
    this._tilted = G.climb > 0.01;
  }
  // (struck: the frame rings with it, and rocks the way it was sent)
  react(r, part, dir, sev, dt, ev, o) {
    const at = super.react(r, part, dir, sev, dt, ev, o), G = this.go; if (G && this.rig && Array.isArray(dir)) { const y = this.group.rotation.y, c = Math.cos(y), n = Math.sin(y), x = dir[0] * c - dir[dir.length - 1] * n, z = dir[0] * n + dir[dir.length - 1] * c, k = 1.2 + clamp(sev || 0.4) * 2.6; G.jv[0] -= x * k; G.jv[1] += z * k; G.rat = Math.max(G.rat, 0.35 + clamp(sev || 0.4) * 0.65); }
    return at;
  }

  // ---- what hangs from the head: each lock a weight on a thread.  It streams out behind her as she sets off and drops as she stops, is
  // left behind on a turn and comes round after her, jumps a little at every step
  _swing(dt, s) {
    const H = this.hairs, j = this.j, mv = s.mv, vf = mv ? mv[0] : s.speed || 0, K = this.sw || (this.sw = { vf: 0, yv: 0, hy: 0, y: j.hips.position.y, dn: 0 }), h = Math.max(dt, 1e-3), e = 1 - Math.exp(-dt * 11);
    this._spd = (this._spd || 0) + (vf - (this._spd || 0)) * e; if (!H.length && !this.ties.length) return;
    // (how the head goes: ahead, round, and down at each footfall)
    const hy = j.hips.rotation.y + j.spine.rotation.y + j.chest.rotation.y + j.neck.rotation.y + j.head.rotation.y, yv = clamp((this.yawV || 0) + clamp((hy - K.hy) / h, -8, 8), -10, 10); K.hy = hy;
    const af = clamp((vf - K.vf) * 11, -14, 14), ay = clamp((yv - K.yv) * 11, -60, 60), G = this.gait, foot = (G.L[2] < 1 ? 1 : 0) + (G.R[2] < 1 ? 2 : 0), step = foot !== K.dn && (s.speed || 0) > 0.3; K.dn = foot; K.vf += (vf - K.vf) * e; K.yv += (yv - K.yv) * e;
    const nape = j.spine.rotation.x + j.chest.rotation.x + j.neck.rotation.x + j.head.rotation.x, roll = j.hips.rotation.z + j.spine.rotation.z + j.chest.rotation.z + j.head.rotation.z, tilt = Math.abs(this.root.rotation.x), lie = tilt > 0.6;
    for (const o of H) {
      const g = o.sway / 0.5, b = o.back ? 1 : o.side ? 0.4 : 0.25, up = o.on; let x = o.x, z = o.z, vx = o.vx, vz = o.vz;
      const stream = clamp(vf * 0.34, -0.12, 0.95) * b * g, tx = up ? Math.abs(up.x) * 0.34 - stream * 0.12 : (lie ? 0 : -nape * 0.92) - stream, tz = up ? 0 : (lie ? 0 : -roll * 0.9) - yv * 0.11 * b * g, w0 = up ? 8.5 : 7.2, dm = up ? 3.4 : 4.4;
      const fx = -af * 0.75 * b * g - (o.side ? o.side * ay * 0.05 * g : 0) + (up ? -up.vx * 1.6 : 0), fz = -ay * 0.075 * b * g + (up ? -up.vz * 1.6 : 0); if (step) vx -= (0.55 + 0.35 * Math.min(3, Math.abs(vf))) * b * g * (up ? 1.3 : 1);
      for (let n = Math.max(1, Math.ceil(dt / 0.022)), q = dt / n; n > 0; n--) { vx += ((tx - x) * w0 * w0 - vx * dm + fx) * q; vz += ((tz - z) * w0 * w0 - vz * dm + fz) * q; x += vx * q; z += vz * q; }
      // (never through her head, or her neck)
      const x0 = up ? -0.95 : -1.5, x1 = up ? 0.8 : o.back ? 0.07 : 0.42; if (x < x0 || x > x1) { x = clamp(x, x0, x1); vx *= -0.2; } const zl = o.side < 0 ? -0.9 : o.side > 0 ? -0.07 : -0.85, zh = o.side < 0 ? 0.07 : o.side > 0 ? 0.9 : 0.85; if (z < zl || z > zh) { z = clamp(z, zl, zh); vz *= -0.2; }
      o.x = x; o.z = z; o.vx = vx; o.vz = vz; o.piv.rotation.set(x + Math.sin(this.t * 1.5 + o.k) * 0.012 * g, 0, z);
    }
    // (the tails of a bow: off the skirt as she hurries, back down on it when she stops)
    const hr = j.hips.rotation.z + j.spine.rotation.z;
    for (const o of this.ties) {
      let { x, z, vx, vz } = o; const tx = -clamp(vf * 0.17, 0, 0.75), tz = -hr * 0.8 - yv * 0.05; if (step) vx -= 0.5 + 0.3 * Math.min(3, Math.abs(vf));
      for (let n = Math.max(1, Math.ceil(dt / 0.022)), q = dt / n; n > 0; n--) { vx += ((tx - x) * 58 - vx * 5.2 - af * 0.5) * q; vz += ((tz - z) * 58 - vz * 5.2 - ay * 0.05) * q; x += vx * q; z += vz * q; }
      if (x > 0.02) { x = 0.02; vx *= -0.2; } o.x = Math.max(-1.2, x); o.z = clamp(z, -0.5, 0.5); o.vx = vx; o.vz = vz; o.piv.rotation.set(o.x, 0, o.z);
    }
  }

  // ---- a broom, a duster, a book: what the work wants in the hand
  _prop(name) {
    if (name === this._propK) return; this._propK = name;
    if (this._propM) { for (const m of this._propM) m.parent && m.parent.remove(m); this._propM = null; }
    if (!name || !this.arm.R && !this.arm.L) return;
    const P = this.props || (this.props = {}), q = P[name] || (P[name] = makeProp(name)), side = this.arm.R ? 'R' : 'L';
    this._propM = q.at.map(([n, g]) => { const m = new THREE.Mesh(g, this.mat); this.j[n + side].add(m); return m; });
  }

  // ---- a head, or a head and the torso it is on, being a thing
  _thing(dt, s, ad, ctx) {
    const j = this.j, S = this.s, H = this.head, root = this.root, bust = this.kind !== 'head', dark = this.power < 0.05, tm = ad.m && TURN[ad.m], b = this.ball;
    this.t = (this.t || 0) + dt;
    // which way it is looking: at whoever the server says, as far as the neck goes - on the ground there is no neck to turn, only eyes
    let ty = 0, tp = 0; const wp = ctx.worldPos;
    if (Array.isArray(s.look) && s.look[0] !== 'yaw' && wp && !dark) {
      const eye = [wp.x, wp.y + H.h * 0.5 * S, wp.z], dx = s.look[0] - eye[0], dy = s.look[1] - eye[1], dz = s.look[2] - eye[2];
      ty = angleDiff(s.yaw || 0, Math.atan2(-dx, -dz)); tp = -Math.atan2(dy, Math.hypot(dx, dz) || 1e-3);
    }
    const rg = this.rg, lim = tm || (rg ? (rg.d.key === 'shield' ? [0.12, 0.08, 0.1] : [0.5, 0.22, 0.3]) : bust ? [0.9, 0.4, 0.5] : [0, 0, 0]), hy = clamp(ty, -lim[0], lim[0]), hp = clamp(tp, -lim[1], lim[2]);
    this.headYaw = lerp(this.headYaw, hy, 1 - Math.exp(-dt * 5)); this.headPitch = lerp(this.headPitch, dark && tm ? Math.min(0.24, lim[2]) : hp, 1 - Math.exp(-dt * 5));
    const loose = !tm && !bust && !dark && !rg;
    j.neck.rotation.set(0, 0, 0); j.head.rotation.set(-this.headPitch, this.headYaw, (tm ? Math.sin(this.t * 0.6) * 0.015 : 0));
    j.hips.rotation.set(0, 0, 0); j.spine.rotation.set(0, 0, 0); j.chest.rotation.set(0, 0, 0);
    // what it does with itself, by what it is (nod.js), as far as what it is in lets it: a neck in a clamp turns, a head in the grass can only rock
    let nd = null; if (!dark && !bust && !rg && !ctx.still && !ctx.far && this.looks.head) {
      const N = this.nod || (this.nod = new Nod(this.looks.head.c, this.looks.head.key, dice((this.app && this.app.seed || 1) * 7919 + 11))), e = s.expr || NONE, fear = /scared|scream|worried|agony|crying/.test(e[0] || '') ? 0.5 + 0.5 * (e[1] || 0) : 0.15; nd = this.nd || (this.nd = [0, 0, 0]); N.step(dt, true, fear, 0, nd, ALONE, wp || V1.set(0, 0, 0), s.yaw || 0);
      const k = (ad.m ? (tm ? clamp(lim[0] / 0.7) : 0.2) : ad.car ? 0.6 : 0) * (Array.isArray(s.look) ? 0.5 : 1); if (k) { j.head.rotation.x -= clamp(nd[0], -0.4, 0.5) * k; j.head.rotation.y += clamp(nd[1], -0.6, 0.6) * k; j.head.rotation.z += nd[2] * k; }
    }
    // ---- how it lies
    if (rg) {
      // (in something that stands up by itself, or leans on what is there)
      const D = rg.d, held = !!(ad.m || ad.car); root.quaternion.identity(); root.position.set(0, held ? 0 : (D.stand || 0) * S, 0); if (!held && D.lean) root.rotation.x = -D.lean; j.hips.position.set(0, 0, 0); j.chest.rotation.set(...D.face); this.q = null;
    }
    else if (ad.m || ad.car) {
      root.quaternion.identity(); root.position.set(0, 0, 0); j.hips.position.set(0, 0, 0); this.q = null;
      // (hit up the rail of a high striker: up, a moment at the top, the bell or no bell, and down again)
      if (this.up) { const u = this.up, a = (u.t += dt) / 0.5, top = u.h; if (u.t > 2.2) this.up = null; else { const k = a < 1 ? 1 - (1 - a) ** 2 : 0, f = Math.max(0, u.t - 0.62), y = a < 1 ? top * k : top - 4.9 * f * f, b2 = y < 0 ? Math.abs(Math.sin((u.t - 0.62 - Math.sqrt(top / 4.9)) * 13)) * 0.1 * Math.exp(-(u.t - 0.62) * 1.6) : y; root.position.y = b2; j.head.rotation.x += a < 1 ? 0.2 * (1 - a) : -0.25 * clamp(f * 3) * (y > 0 ? 1 : 0); } }
    }
    else {
      const yaw = s.yaw || 0, r = ad.r || [0, 0];
      if (bust) j.hips.position.set(0, 0.9, 0); else j.hips.position.set(0, 0, 0);
      const cy = bust ? this.B.torsoH * 0.5 : b.c, e = bust ? [this.B.chestW * 0.55, this.B.torsoH * 0.5 + 0.9, this.B.chestD * 0.6] : b.e, R = e[0] * S;
      Q0.setFromAxisAngle(Y1, yaw); E0.set(r[0], 0, r[1], 'YXZ'); Q1.setFromEuler(E0); Q0.multiply(Q1);                     // (at rest: as the server says it lies)
      if (!this.q) { this.q = Q0.clone(); this.w = new THREE.Vector3(); this.wp = null; }
      if (wp) {
        const p = this.wp || (this.wp = wp.clone()), dx = wp.x - p.x, dy = wp.y - p.y, dz = wp.z - p.z, d = Math.hypot(dx, dz); this.wp.copy(wp);
        const v = d / Math.max(dt, 1e-3), air = Math.abs(dy) > 0.02 * Math.max(1, dt * 60);
        if (d < 2 && v > 0.12) { V0.set(dz / d, 0, -dx / d); this.w.lerp(V0.multiplyScalar(v / R * (bust ? 0.25 : 1)), air ? 0.1 : 0.6); }                  // (rolling: about the level axis across its way)
        else if (!air) this.w.multiplyScalar(Math.exp(-dt * 9));
        const sp = this.w.length(); if (sp > 0.02) { Q1.setFromAxisAngle(V0.copy(this.w).divideScalar(sp), sp * dt); this.q.premultiply(Q1); }
        if (sp < 2.4 && !air) this.q.slerp(Q0, 1 - Math.exp(-dt * (sp < 0.6 ? 5.5 : 1.6)));                                                               // (and it settles)
      } else this.q.copy(Q0);
      Q1.setFromAxisAngle(Y1, -yaw); Q2.copy(Q1).multiply(this.q); if (nd && this.w.lengthSq() < 0.3) Q2.premultiply(Q1.setFromEuler(E0.set(-nd[0] * 0.24, nd[1] * 0.12, nd[2] * 0.3, 'YXZ'))); root.quaternion.copy(Q2);
      // resting on its own surface whichever way it lies: how far down its shell reaches below its middle
      V0.set(0, -1, 0).applyQuaternion(Q1.copy(Q2).invert()); const br = bust ? null : b.r, ex = br ? br[0][V0.x > 0 ? 1 : 0] : e[0], ey = br ? br[1][V0.y > 0 ? 1 : 0] : e[1], ez = br ? br[2][V0.z > 0 ? 1 : 0] : e[2], down = Math.sqrt((V0.x * ex) ** 2 + (V0.y * ey) ** 2 + (V0.z * ez) ** 2);
      V1.set(0, cy, 0).applyQuaternion(Q2); root.position.set(-V1.x * S, (down - V1.y) * S, -V1.z * S); this._tilted = true;
      if (bust && !dark) { j.neck.rotation.x = Math.sin(this.t * 0.9) * 0.03; }
    }
    // ---- the face, the hair, the light
    const ey = clamp(ty - this.headYaw, -0.7, 0.7), ep = clamp(tp - this.headPitch, -0.6, 0.6);
    // (lying over on a cheek, "to one side" is another way for the eyes)
    const roll = !ad.m && !ad.car && !bust ? (ad.r || [0, 0])[1] : 0, gx = loose || roll ? ey * Math.cos(roll) + ep * Math.sin(roll) : ey, gy = loose || roll ? ep * Math.cos(roll) - ey * Math.sin(roll) : ep;
    this.eyeYaw = lerp(this.eyeYaw, gx + Math.sin(this.t * 0.41) * 0.05, 1 - Math.exp(-dt * 14)); this.eyePitch = lerp(this.eyePitch, gy, 1 - Math.exp(-dt * 14));
    const tl = this.tells.step(dt); let talk = 0; if (s.speech && !dark) { this.talkT += dt; talk = (Math.sin(this.talkT * 15) * 0.5 + 0.5) * (Math.sin(this.talkT * 2.7) > -0.55 ? 1 : 0.05); } else this.talkT = 0;
    if (!ctx.far) this.face.update({ expr: nd && this.nod.face && (!s.expr || s.expr[0] === 'neutral' || s.expr[1] < 0.25) ? this.nod.face : s.expr || ['neutral', 0], open: dark ? 0 : tl.open, gaze: [clamp(this.eyeYaw / 0.3, -1, 1), clamp(this.eyePitch / 0.3, -1, 1)], talk, blush: 0, closed: dark });
    if (rg) rg.d.step(rg.J, { t: this.t, dt, on: this.power, rs: ad.rs || NONE, talk, worn: !!ad.car });
    V0.set(0, -1, 0).applyQuaternion(Q1.copy(root.quaternion).invert());
    for (const h of this.hairs) { const q = h.on ? 0.3 : 1, a = ad.m || ad.car ? 0 : Math.atan2(V0.z, -V0.y) * q, c = ad.m || ad.car ? 0 : Math.atan2(V0.x, -V0.y) * q, w = Math.sin(this.t * 1.4 + h.k) * 0.03; h.piv.rotation.x = lerp(h.piv.rotation.x, clamp(-a, -1.4, 1.4) + w, 1 - Math.exp(-dt * 7)); h.piv.rotation.z = lerp(h.piv.rotation.z, clamp(c, -1.4, 1.4) + w * h.side, 1 - Math.exp(-dt * 7)); }
    // (a current in a head with no body: it rattles where it lies)
    const gl = clamp(ad.g || 0); if (gl > 0.3) { root.position.x += (Math.random() - 0.5) * 0.02 * gl; root.position.z += (Math.random() - 0.5) * 0.02 * gl; j.head.rotation.z += Math.sin(this.t * 63) * 0.05 * gl; }
  }

  // a ray against it, when it is a thing
  rayThing(o, d, max) {
    this.root.updateWorldMatrix(true, false); const S = this.s; if (this.rg) { V1.set(0, this.rg.d.mid, 0).applyMatrix4(this.root.matrixWorld); const t = raySphere(o, d, V1, this.rg.d.rad * S * 1.1); return t !== null && t <= max ? t : null; } V1.set(0, this.kind === 'head' ? this.ball.c : this.B.torsoH + this.B.neckH + this.ball.c + (this.j.hips.position.y || 0), 0).applyMatrix4(this.root.matrixWorld);
    let best = raySphere(o, d, V1, this.ball.e[0] * S * 1.08); if (this.kind !== 'head') { V1.set(0, this.B.torsoH * 0.5 + 0.9, 0).applyMatrix4(this.root.matrixWorld); const t = raySphere(o, d, V1, this.B.torsoH * 0.5 * S); if (t !== null && (best === null || t < best)) best = t; }
    return best !== null && best <= max ? best : null;
  }
}
const ALONE = { cam: null, camd: 99, next: null, stare: null }, dice = (z) => { z = (z % 2147483646) + 1; return () => { z = (z * 16807) % 2147483647; return (z - 1) / 2147483646; }; };
const Q0 = new THREE.Quaternion(), Q1 = new THREE.Quaternion(), Q2 = new THREE.Quaternion(), V0 = new THREE.Vector3(), V1 = new THREE.Vector3(), E0 = new THREE.Euler(), Y1 = new THREE.Vector3(0, 1, 0);
function raySphere(o, d, c, r) { const x = o.x - c.x, y = o.y - c.y, z = o.z - c.z, b = x * d.x + y * d.y + z * d.z, q = x * x + y * y + z * z - r * r, h = b * b - q; if (h < 0) return null; const t = -b - Math.sqrt(h); return t >= 0 ? t : q < 0 ? 0 : null; }

// how each kind blinks: a doll often, and twice when she is nervous; a Basic's lamp now and then; a lens hardly
class Blink {
  constructor(cls, seed, m) { this.c = cls; this.m = m; this.t = 1 + (seed % 30) / 10; this.b = 0; this.glint = 0; this.r = { open: 1, glint: 0 }; }
  step(dt) {
    const em = this.m._em, c = this.c; void em;
    this.t -= dt; if (this.t <= 0) { this.b = c === 'labor' ? 0.26 : c === 'nandroid' ? 0.19 : 0.15; this.t = { nandroid: 1.6 + Math.random() * 3.6, fembot: 2.4 + Math.random() * 4.6, basic: 5 + Math.random() * 7, labor: 6 + Math.random() * 9, tracked: 7 + Math.random() * 9 }[c]; if (c === 'nandroid' && Math.random() < 0.22) this.t = 0.3; }
    this.b = Math.max(0, this.b - dt); const d = c === 'labor' ? 0.26 : c === 'nandroid' ? 0.19 : 0.15; this.r.open = this.b > 0 ? Math.abs(this.b / d * 2 - 1) : 1; return this.r;
  }
}

function makeProp(name) {
  const K = new Kit({ seed: 4 }), wood = fin('#8a5f38', { k: KIND.wood, gloss: 0.3, pat: [PAT.grain, 0, 0, 0] }), straw = (h) => fin(h, { k: KIND.hair, gloss: 0.1, pat: [PAT.strand, 3, 0.6, 0] });
  if (name === 'broom') { K.push(0, 0, 0, -0.95, 0, -0.35); K.rod([0, 10, 0], [0, -14, 0], 0.24, wood, { seg: 7 }); K.lathe([[-13.4, 0.5], [-14.4, 0.8], [-17.4, 1.9, 1.0]], straw('#c9a860'), { seg: 12, bot: true }); K.ring(0, -14.3, 0, 0.8, 0.12, fin('#a8392c', { k: KIND.cloth })); K.pop(); return { at: [['grip', K.build()]], g: [] }; }
  if (name === 'duster') { K.push(0, 0, 0, -0.5, 0, 0); K.rod([0, 1.4, 0], [0, -3.0, 0], 0.16, wood, { seg: 6 }); for (let i = 0; i < 9; i++) { const a = i * 2.4; K.ball(Math.sin(a) * 0.36, -3.4 - i * 0.24, Math.cos(a) * 0.36, [0.66, 0.6, 0.66], straw(i % 2 ? '#e9c9d2' : '#f2dfe4'), { seg: 8, n: 5 }); } K.pop(); return { at: [['grip', K.build()]], g: [] }; }
  if (name === 'book') { const c = fin('#7a2f34', { k: KIND.cloth, gloss: 0.2, pat: [PAT.leather, 0, 0, 0] }), pg = fin('#f0e8d4', { k: KIND.cloth, gloss: 0.05 }); K.push(-1.6, 0.4, -1.1, -1.1, 0, 0); for (const s of [-1, 1]) { K.push(0, 0, 0, 0, s * 0.3, 0); K.box(s * 1.25, 0, 0.08, 2.4, 3.3, 0.14, c, { ch: 0.03 }); K.box(s * 1.2, 0, -0.1, 2.25, 3.1, 0.26, { ...pg, pat: [PAT.rib, 0.36, 0.16, 0] }, { ch: 0.02 }); K.pop(); } K.pop(); return { at: [['grip', K.build()]], g: [] }; }
  if (name === 'cloth') { const c = fin('#e8e2d0', { k: KIND.cloth, gloss: 0.05, pat: [PAT.checker, 1, 0, 0xb8483a] }); K.push(0, -1.3, 0.75, -1.32, 0, 0); K.box(0, 0, 0, 3.4, 0.36, 2.8, c, { ch: 0.1 }); K.box(0.7, -0.1, -1.7, 2.2, 0.24, 1.6, c, { ch: 0.06, r: [0.3, 0.2, 0.1] }); K.box(-0.9, 0.24, 0.5, 1.6, 0.3, 1.5, c, { ch: 0.06, r: [-0.1, 0.4, 0] }); K.pop(); return { at: [['grip', K.build()]], g: [] }; }
  if (name === 'stamp') { const b = fin('#c39a4c', { k: KIND.chrome, gloss: 0.6 }); K.push(0, -0.5, 0.2, -1.5, 0, 0); K.lathe([[1.5, 0.5], [1.0, 0.62], [0.2, 0.34], [-1.0, 0.3], [-1.4, 0.7]], wood, { cap: true }); K.box(0, -1.75, 0, 1.7, 0.6, 1.2, b, { ch: 0.1 }); K.box(0, -2.12, 0, 1.5, 0.16, 1.0, fin('#a8283a', { k: KIND.rubber })); K.pop(); return { at: [['grip', K.build()]], g: [] }; }
  if (name === 'poker') { const b = fin('#2e3034', { k: KIND.paint, gloss: 0.25 }); K.push(0, 0, 0, -1.1, 0, 0); K.rod([0, 2.2, 0], [0, -13, 0], 0.22, b); K.rod([0, -11.6, 0], [1.2, -12.6, 0], 0.18, b); K.ball(0, 2.6, 0, 0.5, fin('#c39a4c', { k: KIND.chrome, gloss: 0.6 })); K.rod([0, -12.2, 0], [0, -13.1, 0], 0.26, fin('#ff7a30', { glow: 0.8, paint: 0 })); K.pop(); return { at: [['grip', K.build()]], g: [] }; }
  if (name === 'can') { const c = fin('#4f8a86', { k: KIND.paint, gloss: 0.4 }), d = fin('#3a6a66', { k: KIND.paint, gloss: 0.4 }); K.push(0, -0.4, 1.3, -1.34, 0, 0); K.lathe([[-0.6, 1.5], [-1.0, 1.9], [-4.2, 2.1]], c, { bot: true, top: fin('#16201f') }); K.lathe([[-1.9, 2.0], [-2.3, 2.02]], d); K.tube([[0, -3.4, -1.8], [0, -2.4, -3.8], [0, -0.6, -5.4]], 0.42, c, { seg: 4 }); K.lathe([[0.5, 0.9], [0, 0.5]].map(([y, r]) => [y - 0.5, r, r, 0, -5.6]), d, { top: fin('#c9d6d2', { k: KIND.chrome }) }); K.tube([[0, -0.7, -1.2], [0, 1.0, -0.6], [0, 1.1, 0.8], [0, -0.6, 1.5], [0, -2.4, 2.4], [0, -3.4, 1.9]], 0.26, d, { seg: 4 }); K.pop(); return { at: [['grip', K.build()]], g: [] }; }
  return { at: [], g: [] };
}

// ------------------------------------------------------------------------------------------------- a part by itself
// look: a part's (with whatever is on it); body: what is under a head.  -> {group, mat, face, size [w, h, d] metres, update(dt, st), dispose()}
//      ("rig:<key>": something to be carried with a head in it, and nobody in it yet - rigs.js)
export function loose(look, body, o = {}) {
  if (String(look).startsWith('rig:')) return empty(look.slice(4), o);
  const p = parseLook(look); if (!p) return null;
  const g = new THREE.Group(), inner = new THREE.Group(); inner.scale.setScalar(LOOK_PX * (o.k || 1)); g.add(inner);
  if (p.s === 'head') {
    const m = new AndroidModel({ android: 1, head: look, body: body || null, rig: o.rig || null, outfit: o.outfit || {}, seed: o.seed || 3, dirt: 0, sex: 'f', cube: o.cube || null }); m.power = o.on ? 1 : 0;
    g.remove(inner); g.add(m.group); const st = o.state || { ad: { f: body ? 'bust' : 'head', m: 'android_rack', c: o.on ? 1 : 0 }, uncon: !o.on };
    const up = (dt, q, ctx) => m.update(dt, { ...st, ...(q || {}) }, ctx || {}); up(0.05);
    return { group: g, mat: m.mat, model: m, size: o.cube ? [m.dims.H, m.dims.H, m.dims.H] : [m.head.w * 2 * m.s, m.dims.H, m.head.w * 2 * m.s], mid: o.cube ? m.dims.H * 0.5 : m.head.h * 0.5 * m.s, update: up, dispose: () => m.dispose() };
  }
  const e = part(p), mat = androidMaterial(), at = (par, x, y, z, rx = 0, rz = 0) => { const q = new THREE.Object3D(); q.position.set(x, y, z); q.rotation.set(rx, 0, rz); par.add(q); return q; }, put = (q, k, d = e) => { if (d.geos[k]) q.add(new THREE.Mesh(d.geos[k], mat)); };
  e.used = 1; mat.userData.uPower.value = o.on ? 1 : 0.0;
  const limb = (d, n, root, bend) => { if (n.endsWith('arm')) { put(root, 'upper', d); const f = at(root, 0, -d.U, 0, bend); put(f, 'fore', d); const h = at(f, 0, -d.L, 0); put(h, 'hand', d); const q = at(h, 0, -d.knuckle, 0, 0, (n[0] === 'l' ? 1 : -1) * 0.5); put(q, 'fingers', d); return d.U + d.L + d.H; } put(root, 'thigh', d); const k = at(root, 0, -d.A, 0, -bend); put(k, 'shin', d); put(at(k, 0, -d.B, 0), 'foot', d); return d.A + d.B; };
  let size, mid = 0;
  if (p.s === 'torso') {
    const h = at(inner, 0, 0, 0); put(h, 'hips'); if (e.tracked) { put(h, 'tracks'); for (const q of e.spin) put(at(h, ...q.at), q.j); } let pose = null; if (e.rig) { const J = { hips: h, root: inner }; for (const q of e.rig) if (q.on !== 'chest') put(J[q.j] = at(J[q.on] || h, ...q.at), q.j); J.chest = J.spine = J.neck = new THREE.Object3D(); for (const q of e.rig) if (!J[q.j]) J[q.j] = new THREE.Object3D(); pose = () => e.go(J, { ...STILL, on: o.on ? 1 : 0 }, { root: inner, s: 1 }); } const sp = at(h, e.tracked ? e.post[0] : 0, e.hipsH, e.tracked ? e.post[1] : 0); put(sp, 'spine'); const c = at(sp, 0, e.waistH, 0); put(c, 'chest');
    for (const n in p.on) { const d = part(p.on[n]), s = SIDE[n]; d.used = 1; limb(d, n, n.endsWith('arm') ? at(c, s * (e.sh[0] + d.inset), e.sh[1], e.sh[2], 0, s * 0.06) : at(h, s * Math.max(e.hip[0], d.w / 2 + 0.05), 0, e.hip[1]), 0.12); }
    const H = e.hipsH + e.waistH + e.chestH; size = [e.chestW + 1, H + 1, e.chestD]; mid = H / 2; if (pose) { pose(); const f = e.frame || [0, H]; if (e.lift) h.position.y -= e.lift; size = [Math.max(10, (f[1] - f[0]) * 0.6), f[1] - f[0], 10]; mid = (f[0] + f[1]) / 2 - (e.lift || 0); }
  } else { const L = limb(e, p.s, at(inner, 0, 0, 0), o.bend ?? 0.3); size = [e.w || 2, L, e.w || 2]; mid = -L / 2; }
  return { group: g, mat, size: size.map((v) => v * LOOK_PX * (o.k || 1)), mid: mid * LOOK_PX * (o.k || 1), update: () => {}, dispose: () => mat.dispose() };
}

function empty(key, o) {
  const D = rigOf(key); if (!D) return null; const g = new THREE.Group(), inner = new THREE.Group(), mat = androidMaterial(), J = {}, k = LOOK_PX * (o.k || 1); inner.scale.setScalar(k); g.add(inner); mat.userData.uPower.value = 0;
  inner.position.y = (D.stand || 0) * k; for (const n in D.at) { const q = J[n] = new THREE.Object3D(); q.position.set(...D.at[n]); if (D.parts[n]) q.add(new THREE.Mesh(D.parts[n], mat)); inner.add(q); }
  let t = 0; const up = (dt, q) => { t += dt; D.step(J, { t, dt, on: 0, rs: (q && q.rs) || NONE, talk: 0, worn: !!(q && q.worn) }); }; up(0.02);
  return { group: g, mat, rig: D, size: [D.rad * 2 * k, D.h * k, D.rad * 1.4 * k], mid: D.h * 0.5 * k, update: up, dispose: () => mat.dispose() };
}

HumanModel.Android = AndroidModel;
