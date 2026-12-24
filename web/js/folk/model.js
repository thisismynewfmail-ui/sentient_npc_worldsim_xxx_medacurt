// A person: the body everybody born in this world has (androids are built in android/model.js, the Hollow's true forms by
// person.js; both keep their own). `new HumanModel(app)` makes one of these for anybody else (it registers itself below).
//
// The skeleton and everything update() does with it are person.js HumanModel's, which this extends: how they walk, take a
// blow, carry a weapon, fall and get up, how a device holds them. What is new is what hangs on it - one skinned body with
// hands, feet, a face in layers, hair and cloth that hang and swing - and what is said through the same hook an android's
// ways come by (this.andr: folk/ways.js): how somebody crawls, climbs, lands, and how a people holds itself.
//
//   build     measure.js -> body.js (skin, base layer, figure) -> wear.js (clothes) -> hair.js, hats.js, adorn.js -> one mesh
//   update    person.js's pose, then what follows from it: the eyes on what they look at (gaze.js), hands and feet, hair and
//             cloth (chains.js, skirt.js), the face (face.js)
import * as THREE from 'three';
import { HumanModel, PERSON_OPTS } from '../person.js';
import { isAlienApp, isMaskApp, MaskTells } from '../hollow/alien.js';
import { templ } from '../skin.js';
import { NpcArms } from '../weapons/npcweapon.js';
import { BodyReact } from '../weapons/reactions.js';
import { Fall } from '../weapons/fall.js';
import { clamp, lerp } from '../util.js';
import { AT, U } from '../skin.js';
import { measure } from './measure.js';
import { Ctx } from './ctx.js';
import { profiles, figure, underskin, smallclothes, hosiery, handOf, footOf } from './body.js';
import { folkMaterial } from './material.js';
import { FolkFace } from './face.js';
import { hair } from './hair.js';
import { wear } from './wear.js';
import { hat, faceWear } from './hats.js';
import { adorn } from './adorn.js';
import { skinFile, asShown, worn, suit, headdress, layered } from './suit.js';
import { Chains } from './chains.js';
import { Gaze } from './gaze.js';
import { Ways } from './ways.js';
import { handPose } from './hands.js';
import { settle, settled, renew } from '../matrices.js';

const shapeOf = (inst) => (inst && inst.shape) || (templ(inst) || {}).shape || {};
const _v = new THREE.Vector3(), _v2 = new THREE.Vector3(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion();

export class PersonModel extends HumanModel {
  static takes(app) { return !!app && !app.android && !isAlienApp(app); }

  _measure(app) { return measure(app, { skinny: PERSON_OPTS.skinny || this.opts.skinny }); }

  _joint(name, parent, x, y, z) { const o = new THREE.Object3D(); o.name = name; o.position.set(x, y, z); parent.add(o); return o; }

  build(app) { this._no = (this._no || 0) + 1; for (const q of this._make(app)) void q; }
  // ... a piece at a time (HumanModel.begin); not gone on with once somebody has built it anew in one go, or it is gone
  *stages(app) { const no = this._no = (this._no || 0) + 1; for (const q of this._make(app)) { yield q; if (this.gone || this._no !== no) return; } }

  // (yield: here it may be left for the next frame. Everything about a body in the making is in C and in this)
  *_make(app) {
    // (looked at without some of it; wearing a skin file: suit.js - which may still be on its way here)
    const whole = app; app = layered(app); const sf = app.skinfile ? skinFile(app.skinfile, () => { if (this.group && !this.gone && this.whole === whole) this.build(whole); }) : null; if (sf) app = asShown(sf, app); this.whole = whole;
    this._dropTools(); this.toolMesh = null; this.toolKey = null; this._freeBody();
    for (const ch of [...this.group.children]) this.group.remove(ch);
    this.app = app; this.alien = null; this._hit = null;
    const B = this.B = this._measure(app), H = clamp(app.h || 1.7, 0.45, 2.3), s = this.s = H / B.total;
    this.dims = { H, s, B, child: B.grow, legLen: B.legLen * s, eye: (B.total - 8 + 2.1) * s };
    const root = this.root = this._joint('root', this.group, 0, 0, 0); root.scale.setScalar(s);
    const C = this.C = new Ctx(app, B, this), j = this.j = {}, J = (n, p, x, y, z) => { j[n] = C.bone(n, p, x, y, z).o; };
    // ---- the joints: person.js's, and a hand's and a foot's own
    J('hips', null, 0, B.legLen, 0); J('spine', 'hips', 0, B.hipsH, 0); J('chest', 'spine', 0, B.waistH, 0); J('neck', 'chest', 0, B.chestH, 0); J('head', 'neck', 0, B.neckH, 0);
    const hd = handOf(B), ft = footOf(B);
    for (const sd of ['L', 'R']) {
      const x = sd === 'L' ? -1 : 1;
      J('shoulder' + sd, 'chest', x * (B.chestW / 2 + B.armW / 2 - 0.05), B.chestH - 1.62, 0); j['shoulder' + sd].rotation.order = 'ZXY';
      J('elbow' + sd, 'shoulder' + sd, 0, -(B.upperArm - 1.5), 0);
      j['wrist' + sd] = this._joint('wrist' + sd, j['elbow' + sd], 0, -B.lowerArm, 0); j['grip' + sd] = this._joint('grip' + sd, j['elbow' + sd], 0, -B.lowerArm + B.grip, -0.3);
      J('hand' + sd, 'elbow' + sd, 0, hd.y, 0); J('fing' + sd, 'hand' + sd, 0, -hd.palm, 0); J('tips' + sd, 'fing' + sd, 0, -hd.f1, 0); J('thumb' + sd, 'hand' + sd, -x * hd.w * 0.22, 0, -hd.d * 0.5);
      J('hip' + sd, 'hips', x * B.legX, 0, 0); J('knee' + sd, 'hip' + sd, x * B.kneeX, -B.thighLen, 0); J('ankle' + sd, 'knee' + sd, 0, -B.shinLen, 0); J('toe' + sd, 'ankle' + sd, 0, 0, ft.ball);
    }
    j.gripTip = this._joint('gripTip', j.elbowR, 0, -B.lowerArm - 0.4, -0.3);
    // ---- the skin, and what is worn on it
    const P = C.prof = profiles(B), o = C.o;
    C.shapeOf = shapeOf; yield 'joints';
    underskin(C);
    const under = new Uint8ClampedArray(C.P.d);                       // (bare, before anything is painted over it: weapons/marks.js)
    yield 'skin';
    if (sf) {
      const on = worn(app); C.o = {}; smallclothes(C, shapeOf); C.hat = sf.hat && on.hat && !sf.own ? { style: 'beanie' } : null; C.cut = {}; C.kid = B.grow < 0.6;
      figure(C.S, P, C.L, B, C); yield 'figure'; suit(C, sf, on); yield 'suit'; if (!headdress(C, sf, on) && on.hair) hair(C); else C.hr = C.hr || { v: 0.2, cover: 0, m: 1 };
    } else {
      smallclothes(C, shapeOf); if (o.feet_inner) hosiery(C, o.feet_inner, shapeOf(o.feet_inner));
      C.hat = o.hat ? shapeOf(o.hat) : null;
      yield 'linen'; figure(C.S, P, C.L, B, C); yield 'figure';
      yield* wear(C); hair(C); yield 'hair'; if (o.hat) hat(C, o.hat, C.hat); if (o.face) faceWear(C, o.face, shapeOf(o.face)); adorn(C);
    }
    yield 'adorned';
    // ---- the atlas
    const canvas = document.createElement('canvas'); canvas.width = canvas.height = AT;
    canvas.getContext('2d').putImageData(new ImageData(C.P.d, AT, AT), 0, 0);
    const texture = new THREE.CanvasTexture(canvas); texture.colorSpace = THREE.SRGBColorSpace; texture.magFilter = texture.minFilter = THREE.NearestFilter; texture.generateMipmaps = false;
    this.skin = { canvas, texture, pieces: C.pieces, info: C.info, layout: C.L, under };
    yield 'atlas'; this.face = new FolkFace(app, C, this); yield 'face';
    // ---- one mesh on the bones
    const mat = this.mat = folkMaterial({ map: texture }), faceMat = this.faceMat = folkMaterial({ map: this.face.tex, alphaTest: 0 });
    this.materials = [mat, faceMat];
    const geo = C.S.build(); yield 'mesh'; const mesh = this.body = new THREE.SkinnedMesh(geo, [mat, faceMat]);
    mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, B.total * 0.5, 0), B.total * 1.4);
    this.skeleton = new THREE.Skeleton(C.list, C.list.map((_, i) => { const a = [...C.bones.values()].find((b) => b.i === i).at; return new THREE.Matrix4().makeTranslation(-a[0], -a[1], -a[2]); }));
    root.add(mesh); mesh.bind(this.skeleton, new THREE.Matrix4());
    this.skirts = C.skirts; for (const k of this.skirts) { k.attach(mat); j.hips.add(k.mesh); }
    this.chains = new Chains(this, C.chains); this.hinges = [];
    this._belly(C, mat);
    // ---- the rest of what person.js keeps
    this.mask = isMaskApp(app) ? app.mask : null; this.tells = this.mask ? new MaskTells(app.seed || 7, this.mask.tell) : null;
    this.cloakF = 0; this.cloakOn = false; this.pregF = 0; this.collar = null;
    if (this.collarOn) { this.collarOn = false; this.setCollar(true); }
    this.gearMats = []; this.crown = null; this.crownAnchor = null; this.markMesh = null; this.markKind = 0; this.clamp = null; this.clampAnchor = null; this.glint = null;
    this.gaze = new Gaze(this); this.andr = this.ways = this.ways || new Ways(this); this.ways.fit(this);
    this.group.traverse((q) => { if (q.isMesh) { q.castShadow = false; q.receiveShadow = false; } });
    this._applyLight();
    this.heldKey = null; this.heldMesh = null;
    if (this.arms) this.arms.dispose(); this.arms = new NpcArms(this);
    if (!this.rx) this.rx = new BodyReact(this);
    if (!this.fall) this.fall = new Fall(this);
    this._drawn = false; this._marksKey = null; this._stainKey = null; this.stain = null; this._parts = null;
    C.P = null; C.S = null;                                          // (drawn: neither is wanted again)
  }

  _freeBody() {
    if (this.skeleton) { this.skeleton.dispose(); this.skeleton = null; }
    if (this._parts) { for (const k in this._parts) this._parts[k].geometry.dispose(); this._parts = null; }
    for (const k of this.skirts || []) k.dispose();
  }
  dispose() { this.gone = true; this._freeBody(); super.dispose(); }
  // seen again after a while (entities.js keeps the bodies of those who have gone from view): nothing of where they were then
  back() { this._yaw = undefined; this.yawV = 0; this.ways.y = null; this.ways.vy = 0; this.ways.air = 0; this.chains.reset(); for (const k of this.skirts) k.last = null; if (this.fall) this.fall.stop(); }

  // ------------------------------------------------------------------------------------------------- each frame
  update(dt, s, ctx = {}) {
    s = this.ways.before(dt, s, ctx);
    this._fdt = dt; this._s = s;
    super.update(dt, s, ctx);
    const near = !ctx.far;
    this.ways.after(dt, s, ctx);
    handPose(this, dt, s);
    // every joint where it is now - once: the renderer has nothing to work out for this body after this (matrices.js)
    const g = this.group; g.updateWorldMatrix(true, false); settle(g);
    if (near) { const z = this.gaze.step(dt, s, ctx); if (this.face.show(dt, z)) settle(this.j.head); }          // (the lids and the brows have moved)
    this.chains.step(dt, s, ctx); for (const k of this.skirts) k.step(dt, s, this, ctx);
    settled(g);
  }

  // where they are looking, as they are drawn: from between the eyes, along both of them (the vision cone of F7: debug.js) -> {at, yaw, pitch}
  sight() {
    const h = this.j && this.j.head, g = this.gaze; if (!h || !g) return null; const o = this._sight || (this._sight = { at: new THREE.Vector3(), yaw: 0, pitch: 0 });
    h.updateWorldMatrix(true, false); o.at.set(0, 1.95, -4).applyMatrix4(h.matrixWorld); const a = (g.x[0] + g.x[1]) / 2, b = (g.y[0] + g.y[1]) / 2; _v.set(-Math.sin(a) * Math.cos(b), Math.sin(b), -Math.cos(a) * Math.cos(b)).transformDirection(h.matrixWorld);
    o.yaw = Math.atan2(-_v.x, -_v.z); o.pitch = Math.asin(clamp(_v.y, -1, 1)); return o;
  }

  // ------------------------------------------------------------------------------------------------- carrying a child
  _belly(C, mat) {
    this.belly = null;
    const B = this.B; if (!(B.adultF > 0.5 && (this.app.age ?? 30) >= 18)) return;
    // a round of its own on the waist, in the rows of the trunk it lies on, under the clothes and over them
    const W = B.waistW * 0.9, mk = (layer, ov) => {
      const [u, v] = C.L.body[layer], pos = [], uv = [], ix = [], N = 6, M = 5, y0 = B.hipsH * 0.35, y1 = B.hipsH + B.waistH + B.chestH * 0.18;
      for (let i = 0; i <= M; i++) for (let k = 0; k <= N; k++) { const a = (i / M) * Math.PI, b = (k / N - 0.5) * Math.PI, r = Math.sin(a); pos.push(Math.sin(b) * r * (W / 2 + ov), lerp(y1 + ov, y0 - ov, i / M), -Math.cos(b) * r * (1 + ov * 0.35)); uv.push((u + 4 + 1 + (1 - k / N) * 6) / 128, 1 - (v + 4 + 5.2 + (i / M) * 5.4) / 128); }
      for (let i = 0; i < M; i++) for (let k = 0; k < N; k++) { const q = i * (N + 1) + k; ix.push(q, q + N + 1, q + 1, q + 1, q + N + 1, q + N + 2); }
      return { pos, uv, ix };
    };
    const a = mk('base', 0), b = mk('over', 0.3), n = a.pos.length / 3, g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(a.pos.concat(b.pos), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(a.uv.concat(b.uv), 2)); g.setIndex(a.ix.concat(b.ix.map((i) => i + n))); g.computeVertexNormals();
    const q = new Float32Array(n * 2).fill(1); g.setAttribute('aSh', new THREE.BufferAttribute(q, 1));
    this.belly = new THREE.Mesh(g, folkMaterial({ map: mat.map, side: THREE.DoubleSide })); this.materials.push(this.belly.material);
    this.belly.position.set(0, 0, -B.waistD / 2 + 0.5); this.belly.visible = false; this.j.hips.add(this.belly);
  }
  setPregnancy(f) {
    f = clamp(f || 0);
    if (!this.belly || Math.abs(f - this.pregF) < 0.005) return;
    this.pregF = f; const e = Math.pow(clamp((f - 0.15) / 0.75), 0.8);
    this.belly.visible = e > 0.02; this.belly.scale.set(0.8 + 0.2 * e, 0.9 + 0.1 * e, Math.max(0.001, 0.5 + e * 3.1));
  }

  // ------------------------------------------------------------------------------------------------- what is put on them
  // (a collar, a clamp: made for the bottom of a head with no neck under it - brought in to the neck there is now)
  _neckfit(g) { if (!g) return; const k = (this.B.neckW + 1.5) / 9.4; g.scale.set(k, Math.min(1, k * 1.5), k); this.j.neck.add(g); g.position.set(0, -0.25, 0.1); }
  setCollar(on) { const was = !!this.collarOn; super.setCollar(on); if (this.collar && (!was || this.collar.parent === this.j.head)) this._neckfit(this.collar); }
  setClamp(on) { const was = this.clamp; super.setClamp(on); if (this.clamp && this.clamp !== was) this._neckfit(this.clamp); }
  setMark(k) { const was = this.markMesh; super.setMark(k); if (this.markMesh && this.markMesh !== was) { const h = handOf(this.B); this.markMesh.position.set(-h.w / 2 - 0.03, -h.palm * 0.5, 0); this.j.handL.add(this.markMesh); } }

  // ------------------------------------------------------------------------------------------------- where a line meets them
  // the body as boxes on its joints (skin pixels): what a shot, a prod or the hand of whoever looks at them finds
  _boxes() {
    if (this._hit) return this._hit;
    const B = this.B, z = B.hipsZ, L = [];
    const add = (j, part, c, s) => L.push({ j, part, c, s });
    add('head', 'head', [0, 4, 0], [8.4, 8, 8.4]); add('chest', 'chest', [0, B.chestH / 2, -B.bust * 0.3], [B.chestW, B.chestH, B.chestD + B.bust * 0.6]); add('spine', 'abdomen', [0, B.waistH / 2, -B.belly * 0.3], [B.waistW + 0.3, B.waistH + 0.2, B.waistD + B.belly]); add('hips', 'pelvis', [0, B.hipsH / 2, z], [B.hipsW, B.hipsH, B.hipsD + B.rear * 0.6]);
    for (const sd of ['L', 'R']) {
      const p = sd === 'L' ? 'l_' : 'r_';
      add('shoulder' + sd, p + 'upper_arm', [0, 1.5 - B.upperArm / 2, 0], [B.armW, B.upperArm, B.armD]); add('elbow' + sd, p + 'forearm', [0, -B.lowerArm / 2, 0], [B.armW * 0.9, B.lowerArm + 0.4, B.armD * 0.92]);
      add('hip' + sd, p + 'thigh', [0, -B.thighLen / 2 + 0.35, 0], [B.legW, B.thighLen + 0.7, B.legD]); add('knee' + sd, p + 'shin', [0, -B.shinLen / 2, -0.2], [B.shinW, B.shinLen + 0.3, B.shinD + 0.6]);
    }
    return (this._hit = L);
  }
  _ray(origin, dir) {
    renew(this.group);
    let best = null; const o = _v, d = _v2;
    for (const b of this._boxes()) {
      _m.copy(this.j[b.j].matrixWorld).invert(); o.copy(origin).applyMatrix4(_m); d.copy(origin).add(dir).applyMatrix4(_m).sub(o);
      let near = -Infinity, far = Infinity, ax = 0;
      for (let i = 0; i < 3; i++) { const v = d.getComponent(i) || 1e-9, c = o.getComponent(i), a = (b.c[i] - b.s[i] / 2 - c) / v, e = (b.c[i] + b.s[i] / 2 - c) / v; if (Math.min(a, e) > near) { near = Math.min(a, e); ax = i; } far = Math.min(far, Math.max(a, e)); }
      if (near > far || near < 0 || near > 300 || (best && near >= best.t)) continue;
      best = { t: near, b, ax, sg: d.getComponent(ax) > 0 ? -1 : 1, loc: [o.x + d.x * near, o.y + d.y * near, o.z + d.z * near], d: [d.x, d.y, d.z] };
    }
    return best;
  }
  partAt(origin, dir) {
    const h = this.j && this._ray(origin, dir); if (!h) return null;
    const { b, loc } = h, B = this.B; let ax = h.ax, sg = h.sg, part = b.part;
    if (ax === 1) { if (b.j === 'head' || Math.abs(h.d[0]) + Math.abs(h.d[2]) > 1e-6) { ax = Math.abs(h.d[0]) > Math.abs(h.d[2]) ? 0 : 2; sg = h.d[ax] > 0 ? -1 : 1; } else { ax = 2; sg = -1; } }
    const face = ax === 2 ? (sg < 0 ? 0 : 1) : sg > 0 ? 3 : 2, x = (loc[0] - b.c[0]) / b.s[0] + 0.5, z = (loc[2] - b.c[2]) / b.s[2] + 0.5; let v = (b.c[1] + b.s[1] / 2 - loc[1]) / b.s[1];
    let u = face === 0 ? 1 - x : face === 1 ? x : face === 3 ? 1 - z : z;
    if (b.j.startsWith('elbow')) { const k = 0.65 * B.lowerArm; if (loc[1] < -k) { part = part.replace('forearm', 'hand'); v = (-k - loc[1]) / (0.35 * B.lowerArm); } else v = (0.2 - loc[1]) / (k + 0.2); }
    if (b.j.startsWith('knee')) { const k = 0.84 * B.shinLen; if (loc[1] < -k) { part = part.replace('shin', 'foot'); v = (-k - loc[1]) / (0.16 * B.shinLen); } else v = -loc[1] / k; }
    if (b.j === 'head' && loc[1] < (face === 0 ? 0.25 : 0.8)) { part = 'neck'; v = 0.5; }
    if (face === 1 && (b.j === 'chest' || b.j === 'spine')) { part = 'back'; v = b.j === 'chest' ? clamp(v) * 0.6 : 0.6 + clamp(v) * 0.4; }
    if (face === 1 && b.j === 'hips') part = 'buttocks';
    if (part === 'head' && face === 0 && this.face && this.face.toPlace) [u, v] = this.face.toPlace(clamp(u), clamp(v));      // (an eye is an eye wherever this face has it)
    const r = (q) => Math.round(clamp(q) * 100) / 100;
    return { part, face, u: r(u), v: r(v) };
  }
  partPoint(part) {
    if (!this.j) return null;
    const J = { neck: 'head', back: 'chest', buttocks: 'hips' }, sd = part[0] === 'l' ? 'L' : 'R', jn = /hand$/.test(part) ? 'hand' + sd : /foot$/.test(part) ? 'ankle' + sd : null;
    renew(this.group);
    if (jn) return this.j[jn].localToWorld(new THREE.Vector3(0, jn[0] === 'h' ? -0.7 : 0.6, jn[0] === 'h' ? 0 : -0.8));
    const b = this._boxes().find((q) => q.part === part || q.j === J[part]) || this._boxes()[1];
    return this.j[b.j].localToWorld(new THREE.Vector3(b.c[0], part === 'neck' ? 0 : b.c[1], b.c[2]));
  }

  // the body joint by joint, for whoever lights it from inside (weapons/current.js): made the first time it is asked for
  get meshes() {
    if (this._parts) return this._parts;
    const out = {}, g = this.body && this.body.geometry, C = this.C; if (!g) return out;
    const p = g.attributes.position.array, uv = g.attributes.uv.array, si = g.attributes.skinIndex.array, sw = g.attributes.skinWeight.array, ix = g.index.array, n0 = g.groups[0].count, names = [...C.bones.keys()], up = (n) => { while (n && !JOINTS.has(n)) n = C.bones.get(n).parent; return n || 'hips'; }, own = names.map(up), acc = {};
    for (let i = 0; i < ix.length; i += 3) {
      let b = 0, w = -1; for (let k = 0; k < 4; k++) { const q = sw[ix[i] * 4 + k]; if (q > w) { w = q; b = si[ix[i] * 4 + k]; } }
      const n = own[b], at = C.bones.get(n).at, a = acc[n] || (acc[n] = { p: [], uv: [[], []], q: [[], []] }), grp = i < n0 ? 0 : 1;
      for (let k = 0; k < 3; k++) { const v = ix[i + k]; a.q[grp].push(p[v * 3] - at[0], p[v * 3 + 1] - at[1], p[v * 3 + 2] - at[2]); a.uv[grp].push(uv[v * 2], uv[v * 2 + 1]); }
    }
    for (const n in acc) {
      const a = acc[n], q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(a.q[0].concat(a.q[1]), 3)); q.setAttribute('uv', new THREE.Float32BufferAttribute(a.uv[0].concat(a.uv[1]), 2)); q.computeVertexNormals();
      const c = a.q[0].length / 3, e = a.q[1].length / 3; if (e) { q.addGroup(0, c, 0); q.addGroup(c, e, 1); }
      out[n] = new THREE.Mesh(q, e ? [this.mat, this.faceMat] : this.mat);
    }
    return (this._parts = out);
  }
}
const JOINTS = new Set(['head', 'chest', 'spine', 'hips', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'hipL', 'hipR', 'kneeL', 'kneeR']);
void U; void _q;

HumanModel.Person = PersonModel;
