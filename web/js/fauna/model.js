// An animal, alive: its body (looks.js, plans.js) and how it carries it.  The server says what it is doing (anim: idle, walk, run,
// graze, drink, eat, sleep, alert, stalk, attack, warn, fly, swim) and how fast it goes; update() blends into each pose.  Feet keep to
// the ground (the stride follows from the length of the leg and the speed): a walk of four beats, a trot of two, a gallop; hares and
// frogs leap; wings beat, glide and fold away; ears turn, tails follow, jaws chew.  The walking dead reuse the person model.
import * as THREE from 'three';
import { rng } from '../util.js';
import { HumanModel, shadedMaterial } from '../person.js';
import { BeastReact, beastCry, partAt, placeOn, pelt } from '../weapons/beasts.js';
import { hideMaterial } from './clay.js';
import { maker } from './plans.js';
import { sculpt, measure } from './looks.js';

// the big animals that rear up on their hind legs to warn someone off
const REARS = { bear: 0.55, polar_bear: 0.55, horse: 0.45, elk: 0.4, yak: 0.25, mountain_goat: 0.35, goat: 0.35, boar: 0.2, zebra: 0.45, husk_stag: 0.4, bison: 0.2, elephant: 0.18 };
const TAU = Math.PI * 2, clamp = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), smooth = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, S = Math.sin, C = Math.cos;
// which part of the stride each foot is at (left fore, right fore, left hind, right hind), as turns of it
const WALK = [0.25, 0.75, 0, 0.5], TROT = [0, 0.5, 0.5, 0], RUN = [0.5, 0.62, 0, 0.12];

export class CreatureModel {
  constructor(snap) {
    this.group = new THREE.Group();
    this.sp = snap.sp; this.coatKey = snap.coat; this.sizeKey = snap.size || 1;
    const r = rng((snap.id || 'x') + ':t'); this.seed = r() * 100; this.t = r() * 10; this.phase = r() * 6; this.amp = 0; this.gw = [1, 0, 0];
    this.k = { sleep: 0, down: 0, up: 0, low: 0, fly: snap.air ? 1 : 0, rear: 0, sit: 0, swim: 0, bite: 0 };
    this.build(snap);
    this.H = this.H || (snap.h || 1.8) * (snap.size || 1);
    if (!this.human) this.rx = new BeastReact(this);            // (how it takes a blow: weapons/beasts.js)
  }
  dispose() {
    // the walking dead, skeletons, ghouls and night stalkers are person models: those free themselves (their heads
    // carry two materials, skin and face - an array, which has no dispose(): calling it threw, and the throw stopped
    // the entity list from ever removing anything after them - see entities.js _remove)
    if (this.human) this.human.dispose();
    this.group.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      const ms = Array.isArray(o.material) ? o.material : o.material ? [o.material] : [];
      for (const m of ms) { if (m.map && !m.map.isShared) m.map.dispose(); m.dispose(); }
    });
    if (this.group.parent) this.group.parent.remove(this.group);
  }
  build(snap) {
    if (snap.model === 'biped') return this._biped(snap);
    const H = this.H = (snap.h || 1) * (snap.size || 1);
    this.root = new THREE.Group(); this.group.add(this.root);
    this.mat = hideMaterial(); this.legs = []; this.tailRest = 0;
    sculpt(maker(this, null, snap, H, this.mat, rng(snap.id || 'x')), this.sp, snap.model); measure(this);
    this.rears = !!REARS[this.sp]; this.rearH = REARS[this.sp] || 0;
    if (this.neck) { this.neck0 = this.neck.position.clone(); this._reach(); }
  }
  // how far the neck goes down for the mouth to come to the ground
  _reach() {
    const h = this.head, q = h.geometry.parameters, v = new THREE.Vector3(), w = new THREE.Vector3(), E = new THREE.Euler(), H = this.H; this.downA = 0.6; this.downH = 0; this.downY = 0; let low = 9;
    // (one whose neck is short lets its shoulders down for it)
    for (let y = 0; y <= (this.legs.length === 4 ? 0.2 : 0); y += 0.04) for (let a = 0; a <= 2.35; a += 0.05) {
      const hd = clamp(a - 1.0, 0, 1.1); w.copy(h.position).applyEuler(E.set(-a, 0, 0)); if (w.z > -0.1 * H && a > 0.3) break;
      v.set(0, -q.height * 0.35, -q.depth * 0.5).applyEuler(E.set((this.headR || 0) + hd, 0, 0)).add(h.position).applyEuler(E.set(-a, 0, 0)); const at = v.y + this.neck.position.y - y * H;
      if (at < low - 0.004 * H) { low = at; this.downA = a; this.downH = hd; this.downY = y * H; } if (at < 0.035 * H) return;
    }
  }
  _biped(snap) {
    const sp = snap.sp;
    const skin = { risen_dead: '#9aa88a', skeleton: '#ece6d6', ghoul: '#8a94a0', night_stalker: '#3a3a46' }[sp] || '#9a9a9a';
    const tall = (snap.h || 1.8) * (snap.size || 1);
    const app = { sex: 'm', age: 30, h: tall, w: sp === 'skeleton' ? 45 : 65, fat: sp === 'skeleton' ? 0.06 : 0.12, build: sp === 'night_stalker' ? 1 : 0, skin,
      form: sp === 'skeleton' || sp === 'night_stalker' ? 'skinny' : 'classic',
      eye: sp === 'skeleton' ? '#101010' : '#c8d040', glow: sp === 'night_stalker' || sp === 'ghoul' ? '#ff3018' : sp === 'risen_dead' ? '#d8e050' : null,
      hair: '#2a2620', hairtex: 'straight', hairstyle: { style: sp === 'skeleton' || sp === 'night_stalker' ? 'bald' : 'messy', facial: 'none' },
      face: { shoulders: 0.4, leg_ratio: sp === 'night_stalker' ? 1.5 : 0 },
      traits: [], outfit: sp === 'skeleton' || sp === 'night_stalker' ? {} : {
        outer_top: { k: 'cloth:tunic', col: '#4a4038', col2: '#2a2420', q: 5, seed: 3, pat: 'solid', slot: 'outer_top' },
        outer_bottom: { k: 'cloth:work_trousers', col: '#3a3430', col2: '#222', q: 5, seed: 4, pat: 'solid', slot: 'outer_bottom' } }, seed: 77 };
    this.human = new HumanModel(app);
    this.group.add(this.human.group);
    if (sp === 'night_stalker') this.human.group.scale.set(0.85, 1, 0.85);
  }
  setLight(f, torch) {
    if (this.human) return this.human.setLight(f, torch);
    if (torch !== undefined && torch !== this._tf) { this._tf = torch; this.mat.userData.uTorch.value = torch; }
    if (this._lf !== undefined && Math.abs(this._lf - f) < 0.02) return;
    this._lf = f;
    this._applyLight();
  }
  _applyLight() {
    const f = (this._lf ?? 1) + (this.flickF || 0);
    this.mat.userData.uLight.value = f; for (const c in this._hides || {}) this._hides[c].userData.uLight.value = f;
  }

  // ------------------------------------------------------------------ the arsenal's hooks (weapons/beasts.js; as person.js's)
  // a blow: where on its hide it landed
  react(r, part, dir, sev, dt, ev, o) {
    if (this.human) return this.human.react(r, part, dir, sev, dt, ev, { ...o, g: 0.95 });        // (the dead feel nothing: thrown about by it, and that is all)
    return this.rx.hit({ ...o, r, part, dir, sev, dt, ev });
  }
  // such a place as a point in the world (and which way is out of the hide there)
  skinPoint(q, out = new THREE.Vector3(), n = null) {
    if (this.human) return this.human.skinPoint(q, out, n);
    const at = placeOn(this, q.part, q.f, q.u, q.v);
    at.node.updateWorldMatrix(true, false);
    if (n) n.copy(at.n).transformDirection(at.node.matrixWorld);
    return out.copy(at.p).applyMatrix4(at.node.matrixWorld);
  }
  partPoint(part) { return this.human ? this.human.partPoint(part) : this.skinPoint({ part: part || 'chest', f: /^r_/.test(part || '') ? 3 : /^l_/.test(part || '') ? 2 : 0, u: 0.5, v: 0.4 }); }
  // the part under a ray from the eye, and where on it (a shot, a prod); how far along the ray it is
  partAt(origin, dir) { return this.human ? this.human.partAt(origin, dir) : partAt(this, origin, dir); }
  rayBody(origin, dir, max) { const h = this.human ? null : partAt(this, origin, dir, max); return h ? h.t : null; }
  // lit for an instant by something on it
  flicker(k) { if (this.human) return this.human.flicker(k); if (k !== (this.flickF || 0)) { this.flickF = k; this._applyLight(); } }
  // what it cries out with; what flies off it, and what it bleeds
  cry(audio, m, d) { beastCry(audio, this.sp, this.H, m, d); }
  get pelt() { return this._pelt || (this._pelt = pelt(this)); }
  // a mark's colour, lit as the animal is
  _hide(c) {
    const H = this._hides || (this._hides = {});
    if (!H[c]) { H[c] = shadedMaterial({ color: new THREE.Color(c) }); H[c].userData.uLight.value = (this._lf ?? 1) + (this.flickF || 0); }
    return H[c];
  }
  // the walking dead are drawn as people: what is happening to one, as a person's snapshot says it
  _asPerson(s, dt) {
    const k = s.dead ? 3 : s.kn ? 2 : s.anim === 'down' ? 1 : 0, was = this.dnK;
    this.dnT = k && was === undefined ? 99 : k && was ? this.dnT + dt : 0; this.dnK = k;
    return { id: s.id, anim: s.anim === 'attack' ? 'fight_stance' : s.anim === 'graze' ? 'look_down' : s.anim === 'sleep' || s.anim === 'reel' || s.anim === 'down' ? 'idle' : s.anim, speed: s.speed, dead: s.dead,
      expr: ['angry', 0.8], yaw: s.yaw, look: null, mk: s.mk, mkv: s.mkv, dn: k ? [k, this.dnT, k === 1 ? s.dl ?? -1 : -1, null] : undefined };
  }

  // ------------------------------------------------------------------ how it goes
  // the stride: how often the legs swing at this speed so that a foot on the ground stays where it is; which gait
  _stride(dt, speed, moving) {
    const L = Math.max(0.05, this.geo.legH), K = this.k, n = this.legs.length;
    if (!moving) { this.gw = [1, 0, 0]; this.amp *= Math.exp(-dt * 8); this.phase += dt * K.swim * 3; return; }
    const F = speed * speed / (9.8 * L), hop = this.hopper || this.paddles && this.slide;
    const run = hop ? 1 : smooth((F - 1.9) / 1.8), trot = (1 - run) * smooth((F - 0.4) / 0.5); this.gw = [1 - run - trot, trot, run];
    const A = clamp(0.26 + 0.15 * Math.sqrt(F), 0.28, n === 8 ? 0.4 : 0.72);
    this.amp += (A * (1 - K.sleep) * (1 - K.fly) - this.amp) * Math.min(1, dt * 8);
    this.phase += dt * Math.min(hop ? 17 : n === 8 ? 30 : 25, Math.PI * speed / (2 * L * S(A)) * (1 - 0.42 * run) * (hop ? 0.75 : 1));
  }
  _legs(moving, t, p, A) {
    const K = this.k, n = this.legs.length, [w, tr, run] = this.gw, kn = this.knees || [];
    for (let i = 0; i < n; i++) {
      const L = this.legs[i], front = i < 2;
      if (this.frog) { const air = moving ? Math.max(0, S(p + 0.6)) : 0; L.rotation.x = front ? -0.5 * air + 0.5 * K.swim * S(t * 5) : -1.15 * air - 0.5 * K.swim * (1 + S(t * 5)); }
      else if (n === 4 && !this.paddles) {
        const f = p + TAU * (WALK[i] * w + TROT[i] * tr + RUN[i] * run), c = Math.max(0, C(f)); let r = S(f) * A * (1 + 0.25 * run) + (moving ? 0 : S(f) * 0.5 * K.swim), k = -(0.5 * w + 0.95 * tr + 1.35 * run) * c * Math.min(1, A * 2.6);
        if (kn[i]) { r += K.sleep * (front ? 0.92 : 1.12); k -= K.sleep * (front ? 2.5 : 2.25); r += K.sit * (front ? -0.55 : 1.2); k -= K.sit * (front ? 0.5 : 1.5); r += K.rear * (front ? 0.5 + 0.3 * S(t * 7 + i * 2) : -0.35); k -= K.rear * (front ? 1.3 : 0.2); r += K.low * (front ? 0.5 : 0.35); k -= K.low * (front ? 1.0 : 0.75); kn[i].rotation.x = k; }
        else r += K.sleep * (front ? -0.5 : 0.5);
        // (the paw behind it goes off over its toes: the leg is lifted by that much)
        if (L.userData.toe) L.position.y = L.userData.y0 = L.userData.b0 + Math.max(0, -r - k * 0.5) * L.userData.toe * (moving ? 0.9 : 0);
        L.rotation.x = r;
      } else if (n === 4) {
        // paddles: pulled back together, brought forward turned on edge
        const s = L.userData.paddle, q = S(p + (this.slide && !front ? 1.2 : 0)), a = moving ? 0.55 : 0.12 + 0.3 * K.swim; L.rotation.y = s * q * a * (front ? 1 : 0.5); L.rotation.x = 0.12 * S(t * 0.9 + i);
      } else if (n === 2) {
        const f = p + i * Math.PI, c = Math.max(0, C(f)); L.rotation.x = S(f) * A * 0.9 + K.sleep * -0.5 - K.fly * (this.long ? 1.42 : 1.15) + K.swim * S(t * 5 + i * Math.PI) * 0.5; if (kn[i]) kn[i].rotation.x = c * A * 1.5 + K.sleep * 1.4 + K.fly * (this.long ? 0.05 : 0.35);
      } else {
        const f = p + (i % 2 ? Math.PI : 0) + (i >> 1) * Math.PI * 0.9, un = L.children[0]; L.rotation.x = S(f) * A * (1 - K.sleep); if (un) { un.rotation.z = (i % 2 ? 1 : -1) * (0.9 + (moving ? Math.max(0, C(f)) * 0.28 : 0) + (i < 2 ? K.up * 0.5 + K.bite * 0.4 : 0)); if (L.userData.knee) L.userData.knee.rotation.z = 0; }
      }
    }
  }
  update(dt, s, ctx = {}) {
    this.t += dt;
    if (this.human) return this.human.update(dt, this._asPerson(s, dt), ctx);
    // (the dead are still, and lie alike for whoever comes by)
    const anim = s.dead ? 'dead' : (s.anim || 'idle'), dead = anim === 'dead', speed = dead ? 0 : s.speed || 0, K = this.k, H = this.H, t = dead ? 0 : this.t, sd = dead ? 0 : this.seed;
    // ease from pose to pose (lying down or getting up takes a moment)
    const ease = 1 - Math.exp(-dt * 6);
    const want = {
      sleep: anim === 'sleep' ? 1 : 0,
      down: anim === 'graze' || anim === 'drink' || anim === 'eat' ? 1 : 0,
      up: anim === 'alert' || anim === 'warn' ? 1 : 0,
      low: anim === 'stalk' ? 1 : 0,
      fly: anim === 'fly' || s.air ? 1 : 0,
      rear: anim === 'warn' && this.rears ? 1 : 0,
      sit: anim === 'alert' && this.sits ? 1 : 0,
      swim: anim === 'swim' ? 1 : 0,
      bite: anim === 'attack' ? 1 : 0,
    };
    for (const k in want) K[k] += (want[k] - K[k]) * ease;
    const moving = speed > 0.1 && anim !== 'sleep' && anim !== 'dead' && anim !== 'down', n = this.legs.length, awake = 1 - K.sleep, root = this.root, legH = this.legH, bodyL = this.bodyL;
    this._stride(dt, speed, moving); const p = dead ? 0 : this.phase, A = dead ? 0 : this.amp, [, tr, run] = this.gw; this._legs(moving, t, p, A);
    // ---- the body
    if (anim === 'dead') { root.rotation.set(0, 0, Math.PI / 2); root.position.set(0, (this.bodyY || 0.3) * 0.5, 0); }
    else {
      const leap = this.hopper && moving ? Math.max(0, S(p + 0.6)) * H * 0.26 : 0, bob = moving ? (Math.abs(S(p)) * 0.022 * (0.4 + tr) + run * Math.max(0, S(p + 0.9)) * 0.05) * Math.min(0.6 + H * 0.4, 1.6) * (n === 8 ? 0.3 : 1) : 0, drop = legH * (this.bird ? 0.92 : n === 8 ? 0.5 : 0.94) * K.sleep;
      root.rotation.set(this.rearH * 1.12 * K.rear + 0.95 * K.sit - 0.05 * K.low - (this.bird ? ((this.tilt ?? 0.3) * 0.8 + (moving ? 0.05 : 0)) * K.fly : 0) + (n === 4 && !this.paddles ? S(p + 0.4) * 0.085 * run * Math.min(1, A * 1.6) : 0), n === 4 ? S(p) * 0.03 * this.gw[0] * A * 2 : 0, n === 2 && moving ? S(p) * 0.05 * (1 - K.fly) : 0);
      root.position.set(0, bob + leap - drop - legH * (n === 8 ? 0.3 : 0.24) * K.low - legH * 0.45 * K.swim + S(t * 3) * 0.03 * K.swim + K.rear * bodyL * 0.42 * this.rearH / 0.55 + K.sit * bodyL * 0.32, -Math.max(0, S(t * 14)) * 0.1 * K.bite);
      if (this.body) { const b = 1 + S(t * (moving ? 5 : 1.7) + sd) * 0.012; this.body.scale.x = b; }
      if (this.slide && moving) root.rotation.x += Math.max(0, S(p)) * 0.08;
    }
    // ---- the head: down to graze, drink or eat; up when alert; low when stalking; resting when asleep; else looking about
    if (this.neck) {
      const nib = anim === 'drink' ? S(t * 9) * 0.03 : anim === 'eat' ? S(t * 7) * 0.08 : this.bird ? Math.max(0, S(t * 10)) * 0.3 : S(t * 2.3) * 0.045, D = this.browse && anim !== 'drink' ? -0.16 : this.downA, calm = awake * (1 - K.down) * (1 - K.bite) * (n || this.bell ? 1 : 0.3);
      let nx = S(t * 0.9 + sd) * 0.035 + (moving ? S(p * 2) * 0.05 * A : 0) + run * S(p + 1.4) * 0.1 * (n === 4 ? 1 : 0);
      nx += -K.down * (D + nib) + 0.26 * K.up - K.sleep * (this.bird ? -0.28 : Math.min(0.85, this.downA * 0.7)) - 0.3 * K.low + S(t * 14) * 0.35 * K.bite - 0.95 * K.sit - this.rearH * 0.7 * K.rear;
      if (this.bird) nx += K.fly * ((this.tilt ?? 0.3) * 0.55 - (this.long ? 1.05 : 0));
      this.neck.rotation.x = nx; this.neck.position.y = this.neck0.y - K.down * (D > 0 ? this.downY : 0);
      this.neck.rotation.y = (this.bird ? 2.6 : 0.5) * K.sleep + calm * (S(t * 0.37 + sd) * S(t * 0.23 + sd * 2)) * (this.bird ? 0.9 : 0.55) * (moving ? 0.3 : 1);
      this.head.rotation.x = (this.headR || 0) + K.down * (D > 0 ? this.downH : 0.1) + K.fly * (this.bird ? (this.long ? 0.95 : 0.12) : 0) - K.sleep * (this.bird ? 0.4 : -0.3);
      if (this.jaw) this.jaw.rotation.x = K.down * (anim === 'drink' ? 0.05 : 0.1 + 0.1 * S(t * 8)) + K.bite * (0.35 + 0.35 * S(t * 14 + 1.2)) + (this.rears || this.look && this.look.fangs ? K.up * 0.24 : 0) + (this.bird ? Math.max(0, S(t * 0.6 + sd) - 0.93) * 6 * Math.abs(S(t * 17)) * awake : 0);
      if (this.jaw) this.jaw.rotation.x *= -1;
    }
    if (this.ears) for (const [i, e] of this.ears.entries()) { const r = e.userData.r, q = Math.max(0, S(t * (0.9 + i * 0.23) + sd * (i + 1)) - 0.94) * 16; e.rotation.set(r[0] - 0.9 * K.low - 0.7 * K.bite - 0.35 * run + 0.16 * K.up, r[1] + e.userData.s * (q * S(t * 26) * 0.5), r[2] + e.userData.s * (0.3 * K.sleep + 0.25 * K.low)); }
    if (this.tail) {
      const sw = this.waves ? (moving ? S(p * 0.5) * 0.3 : S(t * 0.8 + sd) * 0.1) : S(t * (moving ? 6 : 1.9) + sd) * (moving ? 0.16 : 0.26);
      this.tail.rotation.y = sw * awake + (this.bird || this.waves ? 0.2 : 0.95) * K.sleep; this.tail.rotation.x = (this.tailRest || 0) - 0.25 * K.up + (n === 4 && !this.waves ? -0.45 * run * (this.tailRest > 0 ? 1 : 0) : 0) + (this.bird ? K.fly * (this.tilt ?? 0.3) * 0.5 : 0) - (this.sting ? K.up * 0.2 : 0);
      for (const [i, q] of (this.tails || []).entries()) { const lag = (i + 1) * 0.8; q.rotation.y = (this.waves ? (moving ? S(p * 0.5 - lag) * 0.34 : S(t * 0.8 + sd - lag) * 0.12) : S(t * (moving ? 6 : 1.9) + sd - lag) * (moving ? 0.12 : 0.2)) * awake + (this.waves ? 0.3 : 0.4) * K.sleep; q.rotation.x = (q.userData.r || 0) * (this.sting ? 1 - 0.3 * Math.max(0, S(t * 9)) * K.bite : 1); }
    }
    if (this.wings) {
      const beat = this.slow || (this.folds ? 13 : this.sp === 'lamp_moth' ? 15 : 46), glide = this.soar ? smooth(S(t * 0.42 + sd) * 1.6 + 0.5) : 0, open = this.folds ? clamp(K.fly + (this.rx ? this.rx.A.wing * 3 + this.rx.over : 0)) : 1;
      for (const [i, w] of this.wings.entries()) {
        const d = i ? -1 : 1, f = S(t * beat + (this.folds ? 0 : i * 0.0)); let a = K.fly * ((f * 0.8 + 0.06) * (1 - glide) - 0.16 * glide);
        if (!this.folds) a = K.fly * f * 0.9 + (1 - K.fly) * (this.sp === 'lamp_moth' ? -0.34 + S(t * 1.1 + sd) * 0.16 : 0.1);
        if (this.folds) a -= 3.4 * open * (1 - open);                                       // (unfolding, it is lifted clear of the ground)
        w.rotation.z = d * a;
        if (this.folds) { const c = 1 - open, F = this.folds[i], s2 = F.userData.s; w.rotation.x = (this.tilt ?? 0.3) * c * 0.8; F.rotation.set(1.32 * c, -s2 * 1.45 * c, 0); F.scale.x = 1 - 0.46 * c; F.scale.z = 1 - 0.42 * c; this.hands[i].rotation.z = d * K.fly * (S(t * beat - 1.0) * 0.55 * (1 - glide) - 0.1 * glide); this.hands[i].rotation.y = -s2 * (0.12 + 0.2 * c); }
        else w.rotation.y = d * (1 - K.fly) * (this.sp === 'lamp_moth' ? 0.5 : 0.9);
      }
    }
    if (this.claws) for (const [i, c] of this.claws.entries()) { c.rotation.x = 0.55 * K.up + S(t * 12 + i) * 0.3 * K.bite + S(t * 0.8 + i * 2 + sd) * 0.06; const q = this.nips && this.nips[i]; if (q) q.rotation.y = -q.userData.s * (0.12 + 0.5 * K.up + 0.5 * Math.max(0, S(t * 1.4 + i * 3 + sd)) * 0.5 + 0.5 * Math.abs(S(t * 11)) * K.bite); }
    // ---- in the water: a fish bends from side to side, a whale up and down
    if (!n && !this.bell) {
      const f = 1.3 + speed * 0.75 / Math.max(0.6, H), w = S(t * f * 2 + sd), w2 = S(t * f * 2 + sd - 1.0);
      if (this.fluke) { this.tail.rotation.x = w * 0.26; this.tails[0].rotation.x = w2 * 0.5; root.rotation.x += S(t * f * 2 + sd + 1.3) * 0.045; } else { this.tail.rotation.y = w * 0.4; this.tails[0].rotation.y = w2 * 0.55; root.rotation.y = S(t * f * 2 + sd + 1.5) * 0.09; this.neck.rotation.y = -root.rotation.y * 1.2; }
      if (this.pect) for (const q of this.pect) q.rotation.z = q.userData.s * (-0.24 + S(t * 0.9 + sd) * 0.12);
      this.jaw.rotation.x = -(0.07 * Math.max(0, S(t * 1.1 + sd)) + K.bite * 0.5 * Math.abs(S(t * 7)));
    }
    // ---- trunks curl, ears fan, hearts knock, bags of blood sway
    if (this.trunk) for (let i = 0; i < this.trunk.length; i++) this.trunk[i].rotation.x = (i ? 0.05 : -0.14) + S(t * 0.9 - i * 0.45 + sd) * 0.07 + K.down * (anim === 'drink' ? 0.04 : i > 2 ? -0.42 : 0.12) + K.up * (i < 3 ? 0.42 : -0.18) + K.bite * S(t * 9 - i) * 0.25;
    if (this.flaps) for (const q of this.flaps) q.rotation.y = -q.userData.s * (1.12 - Math.max(0, S(t * 1.3 + sd)) * 0.5 - K.up * 0.9);
    if (this.pump) { const b = 1 + Math.pow(Math.max(0, S(t * (4.4 + speed * 0.5))), 6) * 0.3; this.pump.scale.set(b, b, b); }
    if (this.sac) { const b = S(t * 2.1 + sd); this.sac.scale.set(1 + b * 0.04, 1 - b * 0.05, 1 + b * 0.04); this.sac.rotation.y = S(p) * 0.08; }
    if (this.abdomen) this.abdomen.rotation.x = S(t * 1.2 + sd) * 0.04 - K.bite * 0.2;
    if (this.throat) { const b = 1 + Math.max(0, S(t * 5 + sd)) * 0.35 * awake; this.throat.scale.set(b, b, b); }
    if (this.bell) { const b = S(t * 1.7 + sd); this.bell.scale.set(1 + b * 0.12, 1 - b * 0.14, 1 + b * 0.12); root.position.y += Math.max(0, -C(t * 1.7 + sd)) * 0.05; for (const [i, a] of this.arms.entries()) { a.rotation.x = S(t * 1.3 + i) * 0.2; a.rotation.z = C(t * 1.1 + i * 1.7) * 0.2; const q = a.userData.q; q.rotation.x = S(t * 1.3 + i - 0.9) * 0.3; q.rotation.z = C(t * 1.1 + i * 1.7 - 0.9) * 0.3; } }
    // ---- and what a blow does to all that; the marks on its hide
    this.rx.step(dt, s, moving, ctx.worldPos);
    if (s.mkv !== undefined ? !!s.mk : this.rx.mkv !== undefined) this.rx.marks(s.mk, s.mkv, (c) => this._hide(c));
  }
}
