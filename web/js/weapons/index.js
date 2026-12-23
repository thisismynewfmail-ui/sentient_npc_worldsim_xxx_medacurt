// The arsenal in the browser: the specs of the weapons this browser has seen (its own pack's, a shop's, those in people's
// hands, on their hips and on the ground - asked of the server by id: 'wspec'), and every effect a weapon makes in the
// world: tracers and bolts and beams (in the weapon's own projectile colour), the electric arc between a prod's prongs,
// muzzle flashes, black-powder smoke, casings spat out of the ejection port, sparks off stone, blood off flesh (Settings >
// Gameplay > gore), and the sounds of them all. What is seen and heard where a blow lands on someone is impact.js.
import * as THREE from 'three';
import { buildWeapon } from './wmodel.js';
import { landed, cry, felt } from './impact.js';
import { Ablaze } from './ablaze.js';
import { Aid } from './aid.js';
import { Lying, knockOf } from './lying.js';
import { Bleed } from './bleed.js';
import { Stains } from './stains.js';
import { Barred } from './barred.js';
import { T } from '../shapes.js';

const tmpV = new THREE.Vector3(), tmpV2 = new THREE.Vector3();
const hex = (c, d = 0xffe0a0) => { try { return new THREE.Color(c || d); } catch (e) { return new THREE.Color(d); } };

// Light that is only added to what is behind it is white against a bright wall and its colour is lost. So every glowing
// thing here has two layers: a body of its hue, deep and saturated, painted over the scene - and the light added on top.
export function deepOf(col) {
  const c = new THREE.Color(col), h = {};
  c.getHSL(h, THREE.SRGBColorSpace);
  return c.setHSL(h.h, 1, 0.5, THREE.SRGBColorSpace);
}
const hotOf = (col) => new THREE.Color(col).lerp(new THREE.Color(1, 1, 1), 0.65);
const paint = (color, opacity = 1) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false });
const light = (color, opacity = 1) => new THREE.MeshBasicMaterial({ color, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending });

// ------------------------------------------------------------------------------------------------- shared sprites
function radialTexture(inner = 'rgba(255,255,255,1)', mid = 'rgba(255,255,255,0.45)') {
  const c = document.createElement('canvas');
  c.width = c.height = 32;
  const g = c.getContext('2d');
  const gr = g.createRadialGradient(16, 16, 0, 16, 16, 16);
  gr.addColorStop(0, inner); gr.addColorStop(0.35, mid); gr.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 32, 32);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function starTexture() {
  // a blocky muzzle star: a cross of light with a hot core, pixelated like the rest of the world
  const c = document.createElement('canvas');
  c.width = c.height = 16;
  const g = c.getContext('2d');
  g.fillStyle = 'rgba(255,240,200,0.9)';
  g.fillRect(7, 1, 2, 14); g.fillRect(1, 7, 14, 2);
  g.fillStyle = 'rgba(255,255,255,1)'; g.fillRect(5, 5, 6, 6);
  g.fillStyle = 'rgba(255,220,150,0.7)'; g.fillRect(3, 3, 2, 2); g.fillRect(11, 3, 2, 2); g.fillRect(3, 11, 2, 2); g.fillRect(11, 11, 2, 2);
  const t = new THREE.CanvasTexture(c);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

// a puff of smoke in the world's own blocky pixels: ragged at the edge, paler where the light is on it
function puffTexture() {
  const N = 16, c = document.createElement('canvas');
  c.width = c.height = N;
  const g = c.getContext('2d');
  let h = 7;
  const rnd = () => { h = (h * 1103515245 + 12345) & 0x7fffffff; return h / 0x7fffffff; };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const d = Math.hypot(x - 7.5, y - 7.5) / 8 + (rnd() - 0.5) * 0.28;
    if (d > 0.95) continue;
    const v = Math.round(255 - y * 5 - rnd() * 22);
    g.fillStyle = `rgba(${v},${v},${v},${d > 0.75 ? 0.35 : d > 0.5 ? 0.65 : 0.9})`;
    g.fillRect(x, y, 1, 1);
  }
  const t = new THREE.CanvasTexture(c);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter;
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const GLINT = [0xffffff, 0xd4ffd8, 0xcfe4ff, 0xecd6ff, 0xffe6b8];     // (by how rare it is)
const OVER = new Set(['over', 'two', 'maul', 'crack', 'ice']);      // (the blows that come down from above: strikes.js)
// which way somebody faces in the world (they are turned by what they stand in: entities.js)
const headingOf = (M) => { M.group.updateWorldMatrix(true, false); const e = M.group.matrixWorld.elements; return Math.atan2(e[8], e[10]); };

export class Arsenal {
  constructor(game) {
    this.game = game;
    this.specs = new Map();          // weapon id -> spec
    this.want = new Set();           // ids to ask the server for
    this.asked = new Map();          // id -> when asked
    this.fx = [];                    // live effects: {obj, t, dur, update(f, dt), done()}
    this.group = new THREE.Group();
    this.group.name = 'arsenal-fx';
    this.glowTex = radialTexture();
    this.starTex = starTexture();
    this.smokeTex = puffTexture();
    this.listeners = new Set();      // models waiting for a spec (they rebuild when it arrives)
    this.ablaze = new Ablaze(this);  // whoever is on fire (ablaze.js)
    this.aid = new Aid(game);        // hands on somebody else (aid.js)
    this.barred = new Barred(this, weaponSound);     // blows on what is in the way, stones thrown over it (barred.js)
    this.bleed = new Bleed(this, weaponSound);       // what wounds go on doing: spurting, dripping, a cough (bleed.js)
    this.stains = new Stains(this, weaponSound);     // and what has fallen to the ground, or against a wall (stains.js)
    this.blows = new Map();          // a blow on its way: whose, at whom -> when it is there (ms)
    this.up = new Map();             // a weapon just taken up off the ground: how it lay there, until it is in their hand
    this.glints = 0;
  }

  init(scene) { scene.add(this.group); }

  // ---------------------------------------------------------------------------------------------- specs
  learn(spec) { if (spec && spec.id && spec.st) this.specs.set(spec.id, spec); }
  learnInventory(slots) { for (const s of slots || []) if (s && s.w) this.learn(s.w); }
  get(id) {
    if (!id) return null;
    const s = this.specs.get(id);
    if (!s) this.want.add(id);
    return s || null;
  }
  onSpecs(m) {
    for (const [id, spec] of Object.entries(m.specs || {})) {
      this.asked.delete(id);
      if (spec) this.learn(spec);
    }
    for (const fn of this.listeners) { try { fn(); } catch (e) { /* one bad listener can't stop the rest */ } }
  }
  onChange(fn) { this.listeners.add(fn); return () => this.listeners.delete(fn); }
  _ask(now) {
    if (!this.want.size || now - (this._lastAsk || 0) < 0.25) return;
    const ids = [];
    for (const id of this.want) {
      if (this.specs.has(id)) { this.want.delete(id); continue; }
      if (now - (this.asked.get(id) ?? -1e9) < 3) continue;
      ids.push(id);
      this.asked.set(id, now);
      if (ids.length >= 30) break;
    }
    for (const id of ids) this.want.delete(id);
    if (ids.length) { this._lastAsk = now; this.game.link.send({ t: 'wspec', ids }); }
  }

  // one that nobody has hold of (lying.js)
  dropped(spec, id = '') { let h = 7; for (const c of String(id)) h = (h * 31 + c.charCodeAt(0)) % 997; return new Lying(spec, this, h / 9.7); }

  // it comes down: the sound of it, and a little dust
  knock(L, k, at) {
    const d = this._distTo(at), of = knockOf(L.spec.a);
    if (d > 45) return;
    weaponSound(this.game.audio, 'clatter', d, { k, of });
    if (d < 22) this.smoke([at[0], at[1] + 0.04, at[2]], { n: 1 + Math.round(k), size: 0.1 + k * 0.08, life: 0.35, grow: 1.7, color: 0xc4baa6, rise: 0.1 });
  }

  // the light on it, now and then, as it lies there
  glint(p, spec) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.starTex, color: new THREE.Color(GLINT[spec.r] || GLINT[0]), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0 }));
    sp.position.copy(p); const turn = Math.random() * 0.5;
    this._add({ obj: sp, t: 0, dur: 0.5, update: (f) => { const s = Math.sin(Math.PI * f); sp.scale.setScalar(0.03 + (0.13 + 0.03 * (spec.r || 0)) * s); sp.material.opacity = 0.9 * s; sp.material.rotation = turn + f * 0.9; } });
  }

  // Somebody takes it up.  The server's word of that is here at once, what they have in their hand a moment later (people are
  // drawn a little behind): it stays as it lies until then, and the hand has it from there (npcweapon.js)
  lifted(m) {
    const e = this.game.entities.map.get(m.id), L = e && e.model;
    if (!L || !L.lie || !L.spec || m.by === 'player' || m.by === (this.game.playerId || 'player')) return;
    const at = new THREE.Vector3().setFromMatrixPosition(L.group.parent.matrixWorld), o = new THREE.Group();
    o.position.copy(at); o.add(L.group); this.group.add(o); e.model = null;
    const old = this.up.get(L.spec.id); if (old) old.end();
    const r = { M: null, id: m.id, at, L, end: () => { if (this.up.get(L.spec.id) === r) this.up.delete(L.spec.id); if (o.parent) { o.parent.remove(o); L.dispose(); } } };
    o.updateWorldMatrix(true, true); r.M = L.grip();
    this.up.set(L.spec.id, r); this._later(1.0, r.end);
  }
  risen(wid, M) {
    const r = this.up.get(wid);
    if (!r) return null;
    r.end();
    const a = r.M.elements, b = M.group.matrixWorld.elements;
    return Math.hypot(a[12] - b[12], a[13] - b[13], a[14] - b[14]) < 2.6 ? r.M : null;
  }

  // Somebody lets go of it: from their hand, as they had it, down to where the server has it come to lie (m.p, m.v)
  letFall(e, m) {
    const M = e.model, w = M.arms && M.arms.w, spec = w && M.arms.spec, E = this.game.entities;
    const at = w && m.p && E.letFall ? w.group : null;
    if (at) { at.updateWorldMatrix(true, false); E.letFall(this, spec, m, at.matrixWorld); }
    M.weaponDrop();
  }

  // a weapon model for the world (dropped on the ground): lit by the scene, its length about `len` metres
  worldModel(spec, len = 0.8) {
    const w = buildWeapon(spec);
    const L = Math.max(10, w.length);
    w.group.scale.setScalar(len / L);
    const bb = w.asset.bbox;
    // centred on itself so it spins about its middle
    const cx = (bb.min.x + bb.max.x) / 2, cy = (bb.min.y + bb.max.y) / 2;
    const holder = new THREE.Group();
    w.group.position.set(-cx * len / L, -cy * len / L, 0);
    holder.add(w.group);
    holder.userData.weapon = w;
    return holder;
  }

  // ---------------------------------------------------------------------------------------------- effects
  _add(e) { this.fx.push(e); if (e.obj && !e.obj.parent) this.group.add(e.obj); return e; }

  update(dt) {
    const now = performance.now() / 1000;
    this._ask(now);
    this.ablaze.step(dt);
    this.aid.update(dt);
    this.bleed.step(dt);
    this.stains.update(dt);
    this._lying(now);
    for (let i = this.fx.length - 1; i >= 0; i--) {
      const e = this.fx[i];
      e.t += dt;
      const f = e.t / e.dur;
      if (f >= 1) {
        if (e.obj && e.obj.parent) e.obj.parent.remove(e.obj);
        if (e.dispose) e.dispose(); else if (e.obj) e.obj.traverse((o) => { if (o.geometry && !o.geometry.userData.shared) o.geometry.dispose(); if (o.material && !o.material.userData.shared) o.material.dispose(); });
        this.fx.splice(i, 1);
        continue;
      }
      if (e.update) e.update(f, dt);
    }
  }

  // how somebody has come to lie is worked out here (fall.js); the server is told, for whoever goes to them (ai/aftermath.py)
  _lying(now) {
    const g = this.game, L = this.lain || (this.lain = new Map());
    if (now < (this._lieT || 0) || !g.link || !g.entities || !g.entities.map) return;
    this._lieT = now + 0.25;
    for (const id of L.keys()) if (!g.entities.map.has(id)) L.delete(id);
    for (const [id, e] of g.entities.map) {
      const F = e.model && e.model.fall;
      if (!F || !F.on) { L.delete(id); continue; }
      const at = F.lies(), was = L.get(id);
      if (!at || (was && !at.some((v, i) => Math.abs(v - was[i]) > (i < 6 ? 0.15 : 0.3)))) continue;
      L.set(id, at); g.link.send({ t: 'lies', id, at });
    }
  }

  gore() { const g = this.game.settings && this.game.settings.gameplay; return !g || g.gore !== false; }

  // a bright streak flying from a to b (a bullet's tracer), or a slower glowing bolt (energy), or a beam held a moment
  // a pane of glass on the way of a shot: it goes through, and the pane is heard and seen to be hit
  _panes(from, to, energy) {
    const w = this.game.world; if (!w || !w.raycast || !T.pane) return;
    const a = new THREE.Vector3(...from), d = new THREE.Vector3(...to).sub(a), far = d.length(); if (!(far > 0.2)) return;
    d.divideScalar(far); const h = w.raycast(a, d, Math.min(far, 60), { skip: (id) => !T.pane[id] }); if (!h || !h.point) return;
    const p = h.point, near = this._distTo(p);
    weaponSound(this.game.audio, 'pane', near, { k: 1 }); if (near > 40) return;
    for (const s of [1, -1]) this.debris([p[0] + d.x * s * 0.04, p[1] + d.y * s * 0.04, p[2] + d.z * s * 0.04], { n: s > 0 ? 7 : 4, color: s > 0 ? '#e6f6fb' : '#b4dbe6', size: 0.022, dir: [d.x * s, 0.12, d.z * s], push: s > 0 ? 2.6 : 1.2, speed: 0.9, life: 1.0 });
    this.sparks(p, [-d.x, 0.1, -d.z], energy ? 0xbfe8ff : 0xffffff, 4);
  }

  projectile(from, to, opt = {}) {
    const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to);
    const dist = a.distanceTo(b);
    if (!(dist > 0.05)) return;
    const col = hex(opt.color, 0xffe0a0);
    const dir = b.clone().sub(a).normalize();
    const deep = deepOf(col), hot = hotOf(col);
    // a box `w` thick along the path, from the muzzle to `far` of the way (1: all of it)
    const rod = (w, mat, order) => {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, w, 1), mat);
      m.renderOrder = order;
      m.lookAt(dir);
      return m;
    };
    const lay = (m, from0, far) => { const L = Math.max(0.001, dist * (far - from0)); m.scale.z = L; m.position.copy(a).addScaledVector(dir, dist * from0 + L / 2); };
    if (opt.beam) {
      // a beam: a column of light from muzzle to target (a projector, a railgun's slug leaving a trail), wavering
      const grp = new THREE.Group();
      const body = rod(0.085, paint(deep, 0.85), 2), core = rod(0.04, light(hot, 1), 4), halo = rod(0.18, paint(deep, 0.28), 1);
      for (const m of [body, core, halo]) { lay(m, 0, 1); grp.add(m); }
      this._add({ obj: grp, t: 0, dur: opt.dur || 0.28, update: (f) => {
        const k = 1 - f, wob = 1 + Math.sin(f * 40) * 0.25;
        body.material.opacity = 0.85 * k; core.material.opacity = k; halo.material.opacity = 0.28 * k;
        body.scale.x = body.scale.y = wob; core.scale.x = core.scale.y = 1 / wob; halo.scale.x = halo.scale.y = wob;
      } });
      if (opt.spiral) this.spiral(a, b, col);
      return;
    }
    // a bolt (energy: slow enough to see, a blocky slug of its colour with a white heart, a glow round it) or a tracer (a
    // bullet: a quick thin streak) - and the line it drew through the air, which lingers a moment after it has gone
    const speed = opt.speed || (opt.energy ? 70 : 320);
    const len = Math.min(opt.energy ? 0.7 : Math.min(2.2, 0.6 + dist * 0.04), dist);
    const grp = new THREE.Group();
    const body = rod(opt.energy ? 0.12 : 0.036, paint(deep, 0.95), 2), core = rod(opt.energy ? 0.055 : 0.02, light(hot, 1), 4);
    const trail = rod(opt.energy ? 0.05 : 0.014, paint(opt.energy ? deep : 0xfff2d0, 0.45), 1);
    grp.add(trail, body, core);
    let glowA = null, glowB = null;
    if (opt.energy) {
      glowA = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: deep, depthWrite: false, transparent: true, opacity: 0.7 }));
      glowB = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
      glowA.scale.setScalar(0.5); glowB.scale.setScalar(0.4);
      glowA.renderOrder = 1; glowB.renderOrder = 3;
      grp.add(glowA, glowB);
    }
    const fly = Math.max(0.05, dist / speed), linger = opt.energy ? 0.16 : 0.09;
    const half = len / dist;
    const step = (t) => {
      const f = Math.min(1, t / fly), head = Math.min(1, half + f * (1 - half)), tail = Math.max(0, head - half);
      const flying = t < fly;
      body.visible = core.visible = flying;
      if (glowA) glowA.visible = glowB.visible = flying;
      if (flying) {
        lay(body, tail, head); lay(core, tail + half * 0.12, head - half * 0.05);
        if (glowA) { glowA.position.copy(a).addScaledVector(dir, dist * (tail + half * 0.6)); glowB.position.copy(glowA.position); }
      }
      lay(trail, 0, Math.max(0.002, flying ? tail : 1));
      trail.material.opacity = 0.45 * (flying ? 1 : Math.max(0, 1 - (t - fly) / linger));
    };
    step(0);
    const dur = fly + linger;
    this._add({ obj: grp, t: 0, dur, update: (f) => step(f * dur) });
    if (opt.onArrive) setTimeout(opt.onArrive, fly * 1000);
  }

  spiral(a, b, col) {
    // the railgun's corkscrew of ionised air along the slug's path: beads of it, thinning as they go
    const dir = b.clone().sub(a);
    const L = dir.length();
    dir.normalize();
    const side = new THREE.Vector3(0, 1, 0).cross(dir).normalize();
    if (side.lengthSq() < 0.01) side.set(1, 0, 0);
    const up = dir.clone().cross(side).normalize();
    const n = Math.min(420, Math.max(60, Math.round(L * 26)));
    const P = new Float32Array(n * 3), p = new THREE.Vector3();
    for (let i = 0; i < n; i++) {
      const f = i / (n - 1), ang = f * L * 4.0;
      p.copy(a).addScaledVector(dir, L * f).addScaledVector(side, Math.cos(ang) * 0.12).addScaledVector(up, Math.sin(ang) * 0.12);
      P[i * 3] = p.x; P[i * 3 + 1] = p.y; P[i * 3 + 2] = p.z;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
    const under = new THREE.Points(geo, new THREE.PointsMaterial({ map: this.glowTex, color: deepOf(col), size: 0.24, transparent: true, opacity: 0.6, depthWrite: false }));
    const over = new THREE.Points(geo, new THREE.PointsMaterial({ map: this.glowTex, color: hotOf(col), size: 0.1, transparent: true, opacity: 0.9, depthWrite: false, blending: THREE.AdditiveBlending }));
    under.renderOrder = 1; over.renderOrder = 3;
    under.frustumCulled = over.frustumCulled = false;
    const grp = new THREE.Group();
    grp.add(under, over);
    this._add({ obj: grp, t: 0, dur: 0.9, update: (f) => { under.material.opacity = 0.6 * (1 - f); over.material.opacity = 0.9 * (1 - f); under.material.size = 0.24 + f * 0.14; } });
  }

  // jagged electric arcs between two points, re-struck every frame (a prod's prongs, the current into a body, a chain-arc)
  arc(a, b, opt = {}) {
    const A = a.isVector3 ? a.clone() : new THREE.Vector3(...a), Bv = b.isVector3 ? b.clone() : new THREE.Vector3(...b);
    const col = hex(opt.color, 0x9ad8ff), deep = deepOf(col), hot = hotOf(col);
    const n = Math.min(4, opt.n || 2), segs = opt.segs || 9, jag = opt.jag || 0.06;
    const grp = new THREE.Group();
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    glow.scale.setScalar(opt.glow || 0.35);
    glow.renderOrder = 4;
    grp.add(glow);
    // (a line is a pixel wide whatever the screen: strands are drawn as beads of light, which keep their size in the world,
    // as many as it takes for them to run together)
    const strands = [];
    for (let k = 0; k < n; k++) {
      const size = (opt.bead || 0.11) * (k ? 0.5 : 1);
      const per = Math.max(3, Math.min(16, Math.ceil(A.distanceTo(Bv) * 1.35 / segs / (size * 0.3))));
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array((segs * per + 1) * 3), 3));
      const mk = (color, sz, opacity, blending, order) => {
        const pts = new THREE.Points(geo, new THREE.PointsMaterial({ map: this.glowTex, color, size: sz, sizeAttenuation: true, transparent: true, opacity, blending, depthWrite: false }));
        pts.frustumCulled = false;
        pts.renderOrder = order;
        grp.add(pts);
        return pts;
      };
      strands.push({ geo, per, knots: new Float32Array((segs + 1) * 3), aura: mk(deep, size * 2.7, 0.75, THREE.NormalBlending, 2), core: mk(hot, size, 1, THREE.AdditiveBlending, 3), k });
    }
    const d = new THREE.Vector3(), side = new THREE.Vector3(), up = new THREE.Vector3(), p = new THREE.Vector3();
    const restrike = () => {
      d.copy(Bv).sub(A);
      const L = d.length() || 0.001;
      side.set(0, 1, 0).cross(d);
      if (side.lengthSq() < 1e-4 * L * L) side.set(1, 0, 0);
      side.normalize();
      up.copy(d).cross(side).normalize();
      for (const S of strands) {
        const K = S.knots, P = S.geo.attributes.position.array, wide = jag * L * 2 * (S.k ? 1.5 : 1);
        for (let i = 0; i <= segs; i++) {
          const f = i / segs, env = Math.sin(f * Math.PI);
          p.copy(A).addScaledVector(d, f).addScaledVector(side, (Math.random() - 0.5) * wide * env).addScaledVector(up, (Math.random() - 0.5) * wide * env);
          K[i * 3] = p.x; K[i * 3 + 1] = p.y; K[i * 3 + 2] = p.z;
        }
        for (let j = 0; j <= segs * S.per; j++) {
          const u = j / S.per, i0 = Math.min(segs, Math.floor(u)), i1 = Math.min(segs, i0 + 1), t = u - i0;
          for (let c = 0; c < 3; c++) P[j * 3 + c] = K[i0 * 3 + c] * (1 - t) + K[i1 * 3 + c] * t;
        }
        S.geo.attributes.position.needsUpdate = true;
      }
      glow.position.copy(Bv);
    };
    restrike();
    if (opt.parent) opt.parent.add(grp);
    let acc = 0;
    return this._add({ obj: grp, t: 0, dur: opt.dur || 0.22, update: (f, dt) => {
      acc += dt;
      if (acc > 0.03) { acc = 0; if (opt.follow) { const r = opt.follow(); if (r) { A.copy(r[0]); Bv.copy(r[1]); } } restrike(); }
      const flick = 0.8 + Math.random() * 0.2;
      for (const S of strands) { S.core.material.opacity = flick * (1 - f * 0.6); S.aura.material.opacity = 0.7 * flick * (1 - f * 0.7); }
      glow.material.opacity = 1 - f;
    } });
  }

  flash(pos, opt = {}) {
    const col = hex(opt.color, 0xffd890);
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.starTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    const size = opt.size || 0.45;
    sp.scale.setScalar(size);
    sp.material.rotation = Math.random() * Math.PI;
    sp.position.set(...(pos.isVector3 ? pos.toArray() : pos));
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.4 }));
    halo.scale.setScalar(2.1);
    // (the star's own colour, painted: a bigger star under it, turned a little)
    const under = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.starTex, color: deepOf(col), depthWrite: false, transparent: true, opacity: 0.9 }));
    under.scale.setScalar(1.45);
    under.material.rotation = sp.material.rotation + 0.4;
    under.renderOrder = 1; halo.renderOrder = 2; sp.renderOrder = 3;
    sp.add(halo, under);
    if (opt.parent) { opt.parent.add(sp); sp.position.set(0, 0, 0); }
    this._add({ obj: sp, t: 0, dur: opt.dur || 0.06, update: (f) => { sp.material.opacity = 1 - f; halo.material.opacity = 0.4 * (1 - f); under.material.opacity = 0.9 * (1 - f * 0.6); } });
  }

  smoke(pos, opt = {}) {
    // a cloud of black-powder smoke: grows, rises, drifts, thins
    // (opt: color - or a warm grey -, rise m/s, life: how long against a cloud's, grow: how many times wider it ends)
    const n = opt.n || 5, k = opt.life || 1, up = opt.rise ?? 0.42, wide = opt.grow ?? 3;
    for (let i = 0; i < n; i++) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.smokeTex, color: opt.color !== undefined ? new THREE.Color(opt.color) : new THREE.Color().setHSL(0.09, 0.05, 0.66 + Math.random() * 0.14, THREE.SRGBColorSpace), transparent: true, opacity: 0.7, depthWrite: false,
        rotation: Math.floor(Math.random() * 4) * Math.PI / 2 }));
      const p = new THREE.Vector3(...pos), w = Math.min(1, (opt.size || 0.5) * 2);
      const v = new THREE.Vector3((Math.random() - 0.5) * 0.5 * w, up * (0.6 + Math.random() * 0.8), (Math.random() - 0.5) * 0.5 * w);
      if (opt.dir) v.addScaledVector(new THREE.Vector3(...opt.dir), 1.2 + Math.random());
      sp.position.copy(p);
      const s0 = (opt.size || 0.5) * (0.6 + Math.random() * 0.6); sp.scale.setScalar(s0);
      this._add({ obj: sp, t: 0, dur: (1.6 + Math.random() * 1.4) * k, update: (f, dt) => { sp.position.addScaledVector(v, dt); v.multiplyScalar(1 - dt * 1.2); sp.scale.setScalar(s0 * (1 + f * wide)); sp.material.opacity = 0.55 * (1 - f); } });
    }
  }

  // small things flung out under gravity: sparks, blood, casings, chips
  debris(pos, opt = {}) {
    const n = opt.n || 8;
    const col = hex(opt.color, 0xffd070);
    const size = opt.size || 0.04;
    const geo = opt.box ? new THREE.BoxGeometry(size * 0.6, size * 0.6, size * 1.6) : new THREE.BoxGeometry(size, size, size);
    const mat = new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 1, blending: opt.additive ? THREE.AdditiveBlending : THREE.NormalBlending,
      depthWrite: !opt.additive });
    const world = this.game.world;
    let left = n;                        // (the pieces share a shape and a colour: let go with the last of them to land)
    for (let i = 0; i < n; i++) {
      const m = new THREE.Mesh(geo, mat);
      m.position.set(...pos);
      const v = new THREE.Vector3((Math.random() - 0.5) * 2, Math.random() * 1.5 + 0.3, (Math.random() - 0.5) * 2).multiplyScalar(opt.speed || 2.5);
      if (opt.dir) v.addScaledVector(new THREE.Vector3(...opt.dir), (opt.push || 2.5) * (0.6 + Math.random() * 0.8));
      const spin = new THREE.Vector3(Math.random() * 12, Math.random() * 12, Math.random() * 12);
      let rest = false;
      this._add({ obj: m, t: 0, dur: (opt.life || 0.6) * (0.6 + Math.random() * 0.8), dispose: () => { if (--left <= 0) { geo.dispose(); mat.dispose(); } },
        update: (f, dt) => {
          if (rest) { mat.opacity = Math.min(mat.opacity, 1 - f); return; }
          v.y -= (opt.grav ?? 9.8) * dt;
          m.position.addScaledVector(v, dt);
          m.rotation.x += spin.x * dt; m.rotation.y += spin.y * dt;
          if (world && v.y < 0) {
            const id = world.get(Math.floor(m.position.x), Math.floor(m.position.y), Math.floor(m.position.z));
            if (id > 0) {
              if (opt.bounce && v.length() > 1.2) { v.y = -v.y * 0.35; v.x *= 0.5; v.z *= 0.5; m.position.y = Math.floor(m.position.y) + 1.01; }
              else { rest = true; m.position.y = Math.floor(m.position.y) + 1.01; }
            }
          }
          if (!opt.bounce) mat.opacity = 1 - f * f;
        } });
    }
  }

  casing(pos, dir, kind = 'brass') {
    const col = kind === 'shell' ? 0xb02a20 : kind === 'cell' ? 0x6a7a70 : 0xc8a040;
    this.debris(pos, { n: 1, color: col, size: kind === 'shell' ? 0.07 : 0.035, box: true, dir, push: 2.2, speed: 0.5, life: 3.5, bounce: true });
  }

  blood(pos, dir, amount = 1, col = null) {
    if (!this.gore()) return;
    this.debris(pos, { n: Math.round(6 + amount * 10), color: col ? col[0] : 0x7a0a0a, size: 0.035, dir, push: 2.5, speed: 1.4, life: 0.9 });
    this.debris(pos, { n: Math.round(3 + amount * 4), color: col ? col[1] : 0xa01010, size: 0.06, dir, push: 1.2, speed: 0.6, life: 1.2 });
  }

  sparks(pos, dir, col = 0xffd070, n = 10) {
    // (unlit, so they burn as bright by night; half in the colour, half in it deep, so they show by day)
    const o = { size: 0.032, dir, push: 1.5, speed: 3.2, life: 0.4, grav: 6 };
    this.debris(pos, { ...o, n: Math.ceil(n / 2), color: col });
    this.debris(pos, { ...o, n: Math.floor(n / 2), color: deepOf(col) });
  }

  // ---------------------------------------------------------------------------------------------- the server's events
  _entity(id) { return id ? this.game.entities.map.get(id) : null; }

  // whoever stands about there (a point in the world: what somebody is looking at), as a model, but not `not` itself
  someoneAt(p, not) {
    let best = null, bd = 0.8;
    for (const e of this.game.entities.map.values()) {
      if (e.type !== 'npc' || !e.model || e.model === not || !e.pos || !e.model.j) continue;
      const dx = e.pos[0] - p.x, dz = e.pos[2] - p.z, d = dx * dx + dz * dz; if (d < bd && Math.abs(e.pos[1] + 1.2 - p.y) < 1.6) { bd = d; best = e.model; }
    }
    return best;
  }

  // the world position of an anchor on someone's weapon (their muzzle, their prongs), or null
  _anchorOf(id, name) {
    const g = this.game;
    if (id === 'player' || id === (g.playerId || 'player')) return this._myAnchor(name);
    const e = this._entity(id);
    if (!e || !e.model || !e.model.weaponAnchor) return null;
    return e.model.weaponAnchor(name);
  }

  // an anchor of your own weapon (first person) as a point in the world: where it shows on the screen, a little way out
  // along that line of sight - so a prod's current leaves its prongs on the screen and runs into whoever it touched
  _myAnchor(name) {
    const p = this.game.player;
    const vm = p && p.wvm;
    if (!vm || !vm.visible || !p.vmCam || !p.camera) return null;
    const v = vm.anchorView(name);
    if (!v) return null;
    const ndc = v.clone().project(p.vmCam);
    const cam = p.camera;
    const pt = new THREE.Vector3(ndc.x, ndc.y, 0.5).unproject(cam);
    const dir = pt.sub(cam.position).normalize();
    return cam.position.clone().addScaledVector(dir, Math.min(0.9, Math.max(0.35, v.length())));
  }

  // done in so many seconds from now (a blow is told a moment before it is seen to land)
  _later(secs, fn) { if (secs < 0.012) fn(); else this._add({ t: 0, dur: secs, dispose: fn }); }

  // the place on somebody a blow is going to: () -> a point in the world, wherever that part of them is by then.  q: {part, f,
  // u, v (on the skin, where that is known)}; miss: past them, on this side or that
  _whereOn(id, q, miss = 0) {
    const g = this.game, V = new THREE.Vector3();
    if (id === 'player' || id === (g.playerId || 'player')) {
      const low = q.part === 'head' || q.part === 'neck' ? 0.02 : /thigh|shin|foot/.test(q.part || '') ? 1.15 : /pelvis|abdomen|buttocks/.test(q.part || '') ? 0.62 : 0.42, side = /^l_/.test(q.part || '') ? -0.2 : /^r_/.test(q.part || '') ? 0.2 : 0;
      return () => { const c = g.player.camera, y = g.player.yaw || 0; if (!c) return null; return V.set(c.position.x + Math.cos(y) * (side + miss), c.position.y - low, c.position.z - Math.sin(y) * (side + miss)); };
    }
    return () => {
      const e = this._entity(id), M = e && e.model;
      if (!M) return null;
      const p = q.f !== undefined && q.f !== null && Number.isFinite(q.u) && Number.isFinite(q.v) && M.skinPoint ? M.skinPoint(q, V) : M.partPoint ? M.partPoint(q.part || 'chest') : null;
      if (!p) return e.pos ? V.set(e.pos[0], e.pos[1] + 0.6, e.pos[2]) : null;
      if (p !== V) V.copy(p);
      if (miss) { const y = M.group ? headingOf(M) : 0; V.x += Math.cos(y) * miss; V.z -= Math.sin(y) * miss; }
      return V;
    };
  }

  // what people do with their own weapons (npcweapon.js, handling.js): heard, and some of it seen.  at: where, if it is to be
  // anywhere in particular
  handled(M, arms, kind, at, n) {
    const p = M.group.getWorldPosition(tmpV), q = this.game.player.pos, d = Math.hypot(p.x - q[0], p.z - q[2]);
    if (d > 42 || !M.group.visible) return;
    if (kind === 'puff') { if (at) this.smoke(at.toArray(), { n: 2, size: 0.07, life: 0.4, grow: 2.2, rise: 0.25 }); } else if (kind === 'lashdust') {
      const y = headingOf(M), x = p.x - Math.sin(y) * 2.1, z = p.z - Math.cos(y) * 2.1; this.smoke([x, p.y + 0.06, z], { n: 3, size: 0.16, life: 0.4, grow: 1.9, color: 0xc4baa6, rise: 0.2 }); return;
    } else if (kind === 'spit') {
      const pr = () => { const a = arms.anchor('prongA'), b = arms.anchor('prongB'); return a && b ? [a, b] : null; }, ab = pr();
      if (ab) { this.arc(ab[0], ab[1], { color: '#bfe8ff', dur: 0.26, n: 2, glow: 0.3, follow: pr }); this.sparks(ab[0].toArray(), [0, 0.3, 0], 0xbfe8ff, 4); if (M.flicker && d < 26) { M.flicker(0.5); this._later(0.05, () => M.flicker(0)); } }
      weaponSound(this.game.audio, 'shock', d * 1.6 + 6); return;
    }
    weaponSound(this.game.audio, kind, d, { n });
  }

  _distTo(p) { const q = this.game.player.pos; return p ? Math.hypot(p[0] - q[0], p[2] - q[2]) : 0; }

  onFx(m) {
    const g = this.game;
    const me = m.by === 'player' || m.by === (g.playerId || 'player');
    if (m.kind === 'shot') {
      const spec = m.w ? this.get(m.w) : null;
      const st = spec ? spec.st : {};
      if (me && !m.world) return;                      // (your own shots are drawn the moment you fire: localShot)
      let from = m.from;
      const mz = this._anchorOf(m.by, 'muzzle');
      if (mz) from = mz.toArray();
      const e = this._entity(m.by);
      if (e && e.model && e.model.weaponKick) e.model.weaponKick(st.rec || 3);
      const energy = (st.skill === 'energy') || m.dt === 'plasma' || m.dt === 'shock' || m.dt === 'neural';
      const n = Math.min(6, m.pel || 1);
      for (let i = 0; i < n; i++) {
        const to = n > 1 ? m.to.map((v, k) => v + (Math.random() - 0.5) * (k === 1 ? 0.6 : 0.9)) : m.to;
        this.projectile(from, to, { color: m.pc || (energy ? '#9a5cff' : '#ffe8b0'), energy, beam: m.beam || m.a === 'railgun', spiral: m.a === 'railgun' });
      }
      this._panes(from, m.to, energy);
      if (!m.beam) this.flash(from, { color: energy ? (m.pc || '#9a5cff') : 0xffd890, size: energy ? 0.35 : m.a === 'shotgun' || m.a === 'blunderbuss' ? 0.7 : 0.45 });
      if (m.smoke) this.smoke(from, { n: 6, size: 0.6, dir: [(m.to[0] - from[0]) * 0.05, 0, (m.to[2] - from[2]) * 0.05] });
      const ej = this._anchorOf(m.by, 'eject');
      if (ej && !energy && m.a !== 'revolver' && m.a !== 'blunderbuss') this.casing(ej.toArray(), [(Math.random() - 0.5), 0.6, (Math.random() - 0.5)], m.a === 'shotgun' ? 'shell' : 'brass');
      if (!m.hit) { const d = [m.to[0] - from[0], m.to[1] - from[1], m.to[2] - from[2]]; this.sparks(m.to, d.map((v) => -v * 0.1), energy ? (m.pc || 0xbfa0ff) : 0xffd070, 6); }
      weaponSound(g.audio, shotSoundKind(m.a, m.dt, m.beam), this._distTo(from));
      return;
    }
    // somebody drawing back to strike (sim/npcs.py wind_up): it is there in m.s seconds; 0: they think better of it
    if (m.kind === 'npc_wind') {
      const e = this._entity(m.by), M = e && e.model;
      if (!M || !M.weaponSwing) return;
      if (!m.s) { if (M.arms) M.arms.callOff(); return; }
      const where = this._whereOn(m.tid, { part: m.part });
      M.weaponSwing(m.a, m.dt, { wind: m.s, part: m.part, where, name: m.nm });
      // whoever it is for sees it too
      const T = m.df && this._entity(m.tid), TM = T && T.model;
      if (TM && TM.weaponBrace) {
        const S = M.arms && M.arms.swing, y = headingOf(TM), dx = e.pos[0] - T.pos[0], dz = e.pos[2] - T.pos[2];
        TM.weaponBrace(m.df, m.s, where(), !!S && OVER.has(S.name), dx * Math.cos(y) - dz * Math.sin(y) + (S && ['back', 'punch'].includes(S.name) ? 0.7 : -0.7) > 0 ? 1 : -1);
      }
      if (m.dt === 'shock' && !m.flat) { const pr = () => { const a = this._anchorOf(m.by, 'prongA'), b = this._anchorOf(m.by, 'prongB'); return a && b ? [a, b] : null; }, ab = pr(); if (ab) this.arc(ab[0], ab[1], { color: '#bfe8ff', dur: m.s + 0.1, n: 2, glow: 0.22, follow: pr }); weaponSound(g.audio, 'shock', this._distTo(e.pos) + 14); }
      return;
    }
    if (m.kind === 'melee') {
      const e = this._entity(m.by), M = e && e.model, T = this._entity(m.tid), TM = T && T.model;
      // the blow itself: it lands where it lands (or goes by), and what comes of it waits for that (onHit)
      let wait = 0, miss = m.hit || m.parry ? 0 : (Math.random() < 0.5 ? -1 : 1) * 0.34;
      const where = this._whereOn(m.tid, m, miss);
      if (M && M.weaponSwing) wait = Math.min(0.24, M.weaponSwing(m.a, m.dt, { hit: !!m.hit, parry: !!m.parry, part: m.part, where, name: m.nm }) || 0);
      if (wait > 0.012) this.blows.set(m.by + '>' + m.tid, performance.now() + wait * 1000); else this.blows.delete(m.by + '>' + m.tid);
      if (this.blows.size > 40) for (const [k, t] of this.blows) if (t < performance.now()) this.blows.delete(k);
      // ... caught on what they hold; or they were not there: back and aside, out of the way of it
      if (m.parry && TM && TM.arms) {
        const p = where(), S = M && M.arms && M.arms.swing, over = !!S && OVER.has(S.name); if (p) TM.arms.parry(p, over);
        this._later(wait, () => { const a = TM.weaponAnchor ? (TM.weaponAnchor('muzzle') || TM.weaponAnchor('tip')) : null, h = TM.weaponAnchor && TM.weaponAnchor('grip'), at = a && h ? h.lerp(a, 0.45) : where(); if (!at) return; if (m.parry === 'wood') this.debris(at.toArray(), { n: 5, color: 0x8a6a40, size: 0.022, speed: 1.6, life: 0.6 }); else this.sparks(at.toArray(), [0, 0.5, 0], 0xffe0a0, 12); weaponSound(g.audio, m.parry === 'wood' ? 'thwack' : 'clang', this._distTo(T.pos)); if (TM.rx && TM.rx.kick) { TM.rx.kick('bow', -0.12); TM.rx.kick('hz', 1.0); } });
      } else if (!m.hit && TM && TM.rx && TM.rx.kick && T.last && !T.last.dead && !T.last.uncon && !T.last.dn && !T.last.sleep) this._later(Math.max(0, wait - 0.1), () => { const s = miss > 0 ? 1 : -1, K = TM.rx; K.kick('sd', -0.3 * s); K.kick('hx', -1.7 * s); K.kick('hz', 1.3); K.kick('bow', /thigh|shin|foot/.test(m.part || '') ? 0.22 : -0.16); K.kick('cock', -0.2 * s); K.kick('look', 0.12 * s); });
      const d = this._distTo(e ? e.pos : null);
      if (m.dt === 'shock' && !m.flat) {
        // the prongs crackle (and, on a hit, the current leaps into them: onHit draws that)
        // (your own prod's prongs crackle in your hands already: the first-person view draws that)
        const A = me ? null : this._anchorOf(m.by, 'prongA'), B = me ? null : this._anchorOf(m.by, 'prongB');
        if (A && B) this.arc(A, B, { color: '#bfe8ff', dur: 0.35, n: 2, glow: 0.25, follow: () => { const a = this._anchorOf(m.by, 'prongA'), b = this._anchorOf(m.by, 'prongB'); return a && b ? [a, b] : null; } });
        weaponSound(g.audio, m.hit ? 'shock_hit' : 'shock', d);
      } else weaponSound(g.audio, m.a === 'whip' ? 'whip' : 'swing', d);
      return;
    }
    if (m.kind === 'arc') { this.arc(m.from, m.to, { color: '#bfe8ff', dur: 0.4, n: 3, jag: 0.1, glow: 0.4 }); weaponSound(g.audio, 'shock_hit', this._distTo(m.from)); return; }
    if (m.kind === 'reload') {
      const e = this._entity(m.id);
      // (each click of it as it happens - reload.js - from wherever they are by then; the spent cases flung out)
      if (e && e.model && e.model.weaponReload) {
        e.model.weaponReload(m.time || 2, m.n, (k, at, n) => {
          weaponSound(g.audio, k, this._distTo(e.pos));
          if (k === 'empties' && at) for (let i = 0; i < n; i++) this.casing(at.toArray(), [(Math.random() - 0.5) * 0.8, 0.25, (Math.random() - 0.5) * 0.8], (this.get(m.w) || {}).a === 'shotgun' ? 'shell' : 'brass');
        });
      } else weaponSound(g.audio, 'mag_in', this._distTo(e ? e.pos : null));
      return;
    }
    if (m.kind === 'jam') { const e = this._entity(m.id); weaponSound(g.audio, 'jam', this._distTo(e ? e.pos : null)); return; }
    if (m.kind === 'kicked') {
      // somebody's boot, at a weapon on the ground (ai/spoils.py): what lies there is drawn a moment behind, so is the boot
      if (!m.p) return;
      const e = this._entity(m.by), M = e && e.model, s = (m.s || 0.3) + 0.1, at = new THREE.Vector3(...m.p);
      const where = () => { const i = this.game.entities.map.get(m.id); return i && i.obj ? at.copy(i.obj.position) : at; };
      if (M && M.weaponSwing) M.weaponSwing(null, 'blunt', { wind: s, part: 'item', where, name: 'boot', sure: true });
      this._later(s, () => { weaponSound(g.audio, 'scrape', this._distTo(m.p)); this.smoke([m.p[0], m.p[1] + 0.05, m.p[2]], { n: 2, size: 0.055, life: 0.35, grow: 1.7, color: 0xc4baa6, rise: 0.1 }); });
      return;
    }
    if (m.kind === 'drop_held') { const e = this._entity(m.id); if (e && e.model && e.model.weaponDrop) this.letFall(e, m); }
    // knocked into a wall (sim/struck.py reeling): the thud of it, dust off the wall, their head snapping after
    if (m.kind === 'slam') {
      const e = this._entity(m.id), M = e && e.model;
      if (!M || !e.pos) return;
      const k = m.k || 0.4, at = M.partPoint ? M.partPoint('chest') : null, P = at ? at.toArray() : [e.pos[0], e.pos[1] + 1.1, e.pos[2]];
      weaponSound(g.audio, 'slam', this._distTo(e.pos), { k });
      this.smoke(P, { n: 2 + Math.round(k * 4), size: 0.16 + k * 0.12, life: 0.45, grow: 1.8, color: 0xcfc6b4, rise: 0.15 });
      if (M.rx && M.rx.kick) { M.rx.kick('nod', -0.55 * k - 0.15); M.rx.kick('bow', 0.2 * k); M.rx.kick('hz', -1.6 * k); M.rx.kick('aLx', 0.5 * k); M.rx.kick('aRx', 0.5 * k); }
      return;
    }
    if (m.kind === 'purse') { this.coins(m.id, m.to, m.n || 4); return; }
    if (m.kind === 'bash' || m.kind === 'scoop' || m.kind === 'thrown') { this.barred[m.kind](m); return; }
    if (m.kind === 'vomit') { this.sick(m.id); return; }
    if (m.kind === 'cough') { this.bleed.cough(m); return; }
    if (m.kind === 'scrub') { this.stains.scrub(m); return; }
    if (m.kind === 'doused') { const e = this._entity(m.id); if (e && e.model && e.model.skinPoint) this.ablaze.douse(m.id, e.model, this._distTo(e.pos)); }
  }

  // someone was struck (the server's word of it: who, where on them, how hard, with what, which way it went, what came of
  // it). Their body takes it (weapons/reactions.js), what it looks and sounds like where it landed is impact.js - and so is
  // what it is like when it was you.
  onHit(m) {
    // (a blow still on its way to them: as it gets there)
    const key = m.by + '>' + m.id, due = m.by ? this.blows.get(key) : 0;
    if (due) { this.blows.delete(key); const w = (due - performance.now()) / 1000; if (w > 0.012) { this._later(Math.min(w, (m.ev || []).includes('death') ? 0.06 : 0.24), () => this._struck(m)); return; } }
    this._struck(m);
  }
  _struck(m) {
    const g = this.game;
    if (m.id === 'player' || m.id === (g.playerId || 'player')) { felt(this, m); return; }
    const e = this._entity(m.id), M = e && e.model;
    if (!M) return;
    const d = e.pos ? this._distTo(e.pos) : 0;
    if (M.arms && M.arms.callOff && ((m.sev || 0.3) > 0.32 || m.dt === 'shock')) M.arms.callOff();      // (struck while drawn back to strike)
    const on = M.react ? M.react(m.r || 'flinch', m.part, m.dir || [0, 0], m.sev || 0.3, m.dt, m.ev || [], { f: m.f, u: m.u, v: m.v, g: m.g, a: m.a, n: m.n, dead: !!(e.last && e.last.dead) }) : null;
    if (on && M.skinPoint) landed(this, M, on, m, d);
    else if (M.partPoint || e.pos) {
      const at = M.partPoint ? M.partPoint(m.part) : null;
      this._plain(at ? at.toArray() : [e.pos[0], e.pos[1] + 0.6, e.pos[2]], m, d);
    }
    if (!(e.last && (e.last.dead || e.last.uncon || e.last.kn)) && !(m.ev || []).includes('death')) { if (M.cry) M.cry(g.audio, m, d); else if (M.voice) cry(g.audio, M.voice(), m, d); }
  }

  // (an animal, anything without a person's body)
  _plain(at, m, d) {
    const dir = m.dir ? [m.dir[0], 0.15, m.dir[1]] : [0, 0, 0], dt = m.dt;
    if (dt === 'shock' || dt === 'neural') {
      const A = this._anchorOf(m.by, 'tip') || this._anchorOf(m.by, 'prongA');
      if (A) this.arc(A, at, { color: '#cfeeff', dur: 0.45, n: 3, jag: 0.14, glow: 0.3 });
      this.sparks(at, dir, 0xbfe8ff, 10);
    } else if (dt === 'plasma' || dt === 'burn') { this.sparks(at, dir, 0xff9040, 8); this.smoke(at, { n: 2, size: 0.25 }); } else if (dt === 'blunt' || dt === 'fist') this.smoke(at, { n: 1, size: 0.15, life: 0.4, color: 0xcfc6b4 });
    else this.blood(at, dir, Math.min(1.5, (m.sev || 0.3) * (m.n || 1)));
    this.sound(dt === 'blunt' || dt === 'fist' ? 'thud' : dt === 'cut' ? 'slash' : 'flesh', d);
  }

  // money handed over at the point of a weapon (ai/gunpoint.py hand_over): gold from their hand to whoever asked for it
  coins(id, to, n) {
    const g = this.game, e = this._entity(id), M = e && e.model, d = this._distTo(e ? e.pos : null);
    if (!M || !M.j || !M.j.gripR || d > 40) return;
    const mine = to === 'player' || to === (g.playerId || 'player');
    const hand = (id2, v) => { const o = this._entity(id2), j = o && o.model && o.model.j; if (j && j.gripR) return j.gripR.getWorldPosition(v); return o && o.pos ? v.set(o.pos[0], o.pos[1] + 1, o.pos[2]) : null; };
    const goal = (v) => {
      if (!mine) return hand(to, v);
      const c = g.player && g.player.camera; if (!c) return null;
      return v.set(0.16, -0.42, -0.42).applyQuaternion(c.quaternion).add(c.position);
    };
    const geo = new THREE.BoxGeometry(0.05, 0.012, 0.05), mats = [0xffd34a, 0xd89a1e, 0xfff0a0].map((c) => new THREE.MeshBasicMaterial({ color: c }));
    const A = hand(id, new THREE.Vector3()), Z = new THREE.Vector3();
    if (!A) return;
    let left = n;
    for (let i = 0; i < n; i++) {
      const c = new THREE.Mesh(geo, mats[i % 3]), off = new THREE.Vector3((Math.random() - 0.5) * 0.12, (Math.random() - 0.5) * 0.06, (Math.random() - 0.5) * 0.12), up = 0.16 + Math.random() * 0.2, sp = 9 + Math.random() * 14;
      c.visible = false;
      let rung = false;
      this._add({ obj: c, t: -i * 0.06 - Math.random() * 0.03, dur: 0.46, dispose: () => { if (--left <= 0) { geo.dispose(); mats.forEach((q) => q.dispose()); } }, update: (f) => {
        if (f < 0) return;
        if (!c.visible) { c.visible = true; hand(id, A); }
        const z = goal(Z) || Z;
        c.position.lerpVectors(A, z, f).addScaledVector(off, Math.sin(f * Math.PI)); c.position.y += Math.sin(f * Math.PI) * up;
        c.rotation.set(f * sp, f * sp * 0.6, 0.4);
        if (f > 0.9 && !rung) { rung = true; weaponSound(g.audio, 'clink', d, { k: 1 - i / (n * 2) }); }
      } });
    }
  }

  // sick - a blow to the head, a poison, the gut (life/body.py) -: two or three heaves of it, bent over, the last of them dry
  sick(id) {
    const when = [0.42 + Math.random() * 0.15], n = 2 + (Math.random() < 0.6 ? 1 : 0);
    while (when.length < n) when.push(when[when.length - 1] + 0.62 + Math.random() * 0.3);
    // (somebody held in a pose, seated, or on the ground already keeps to it)
    const M0 = (this._entity(id) || {}).model, s0 = (this._entity(id) || {}).last;
    if (M0 && M0.rx && M0.rx.retch && s0 && !s0.dead && !s0.pose && !s0.sit && !s0.dn && !s0.uncon && !s0.sleep) M0.rx.retch(when);
    for (let i = 0; i < n; i++) this._later(when[i], () => {
      const e = this._entity(id), M = e && e.model, s = e && e.last;
      if (!M || !M.skinPoint || !s || s.dead) return;
      const d = this._distTo(e.pos), k = 1 - i * 0.3;
      if (M.rx && M.rx.kick && !s.pose && !s.sit && !s.dn && !s.uncon && !s.sleep) { M.rx.kick('bow', 0.1 * k); M.rx.kick('nod', 0.12 * k); M.rx.kick('shrug', 0.25 * k); }
      if (d < 40) weaponSound(this.game.audio, 'retch', d, { k });
      const p = d < 40 && k > 0.5 && this.gore() ? M.skinPoint({ part: 'head', f: 0, u: 0.5, v: 0.22 }) : null;
      if (!p) return;
      const y = headingOf(M), dir = [-Math.sin(y), -0.35, -Math.cos(y)];
      this.debris(p.toArray(), { n: 8, color: 0xa8a052, size: 0.03, dir, push: 1.1, speed: 0.35, life: 3 });
      this.debris(p.toArray(), { n: 5, color: 0x86703a, size: 0.045, dir, push: 0.9, speed: 0.3, life: 3.4 });
    });
  }

  // a body coming down (fall.js): how hard, where
  thud(k, p, d) {
    if (d > 60) return;
    weaponSound(this.game.audio, 'bodyfall', d, { k });
    if (d < 30) this.smoke([p.x, p.y - 0.08, p.z], { n: 1 + Math.round(k * 3), size: 0.14 + k * 0.14, life: 0.4, grow: 2, color: 0xc4baa6, rise: 0.12 });
  }

  sound(kind, dist, opt) { weaponSound(this.game.audio, kind, dist, opt); }

  // your own shot, drawn the moment you fire: from your weapon's muzzle (as you see it) along each ray to where it ended
  localShot(player, spec, res) {
    const st = spec.st || {};
    const cam = player.camera;
    // the muzzle as seen in the viewmodel, carried into the world: a point just ahead of the eye, low and to the right
    const vm = player.wvm && player.wvm.anchorView('muzzle', new THREE.Vector3());
    let from;
    if (vm) {
      // the viewmodel's camera sits at the world camera: its view-space point, placed by the world camera
      const v = vm.clone();
      v.multiplyScalar(1.0);
      from = v.applyMatrix4(cam.matrixWorld);
    } else from = cam.position.clone().add(new THREE.Vector3(0.2, -0.2, -0.6).applyQuaternion(cam.quaternion));
    const energy = st.skill === 'energy' || st.dt === 'plasma' || st.dt === 'shock';
    for (const end of res.ends || []) {
      this.projectile(from.toArray(), end.p.toArray(), { color: spec.pc || (energy ? '#9a5cff' : '#ffe8b0'), energy, beam: st.beam || spec.a === 'railgun', spiral: spec.a === 'railgun' });
      if (end.block) { const d = end.dir.clone().multiplyScalar(-1); this.sparks(end.p.toArray(), d.toArray(), energy ? (spec.pc || 0xbfa0ff) : 0xffd070, 6); this.debris(end.p.toArray(), { n: 3, color: 0x7a7060, size: 0.03, dir: d.toArray(), push: 1, speed: 1.2, life: 0.5 }); }
    }
    if (res.ends && res.ends[0]) this._panes(cam.position.toArray(), res.ends[0].p.toArray(), energy);
    if (st.smoke) this.smoke(from.toArray(), { n: 6, size: 0.55 });
  }
}

// --------------------------------------------------------------------------------------------- sounds
// synthesised like the rest (audio.js): a report by kind, the clack of the action, the crackle of a current
export function weaponSound(audio, kind, dist = 0, opt = {}) {
  if (!audio || !audio.ensure || !audio.ensure()) return;
  const f = Math.max(0.06, Math.min(1, 1 - dist / 140));
  const B = (fr, du, g, q, ty, de) => audio._burst(fr, du, g * f, q, ty, de || 0);
  const T = (fr, du, g, ty, sl, de) => audio._tone(fr, du, g * f, ty, sl, de || 0);
  switch (kind) {
    case 'scrub': for (let i = 0; i < 4; i++) B(i % 2 ? 1500 : 2300, 0.13, 0.07 * (opt.k ?? 1), 0.9, 'bandpass', i * 0.235 + Math.random() * 0.03); break;
    case 'pistol': B(1600, 0.18, 0.7, 0.6, 'lowpass'); T(110, 0.14, 0.45, 'sine', 0.4); B(3200, 0.25, 0.12, 0.5, 'bandpass', 0.03); break;
    case 'revolver': B(1100, 0.3, 0.9, 0.5, 'lowpass'); T(80, 0.25, 0.6, 'sine', 0.35); B(2600, 0.4, 0.16, 0.4, 'bandpass', 0.04); break;
    case 'smg': B(1900, 0.09, 0.5, 0.7, 'lowpass'); T(130, 0.07, 0.3, 'sine', 0.5); break;
    case 'rifle': B(1300, 0.32, 1.0, 0.5, 'lowpass'); T(65, 0.3, 0.7, 'sine', 0.35); B(4200, 0.12, 0.3, 0.5, 'highpass'); B(2400, 0.6, 0.14, 0.4, 'bandpass', 0.06); break;
    case 'sniper': B(900, 0.5, 1.1, 0.4, 'lowpass'); T(50, 0.45, 0.9, 'sine', 0.3); B(4800, 0.15, 0.4, 0.5, 'highpass'); B(1800, 1.2, 0.18, 0.3, 'bandpass', 0.1); break;
    case 'shotgun': B(700, 0.45, 1.2, 0.4, 'lowpass'); T(55, 0.4, 0.9, 'sine', 0.3); B(2200, 0.5, 0.2, 0.4, 'bandpass', 0.05); break;
    case 'blunderbuss': B(500, 0.7, 1.3, 0.35, 'lowpass'); T(45, 0.6, 1.0, 'sine', 0.3); B(1500, 1.0, 0.3, 0.3, 'bandpass', 0.08); break;
    case 'minigun': B(2100, 0.06, 0.45, 0.8, 'lowpass'); T(150, 0.05, 0.25, 'square', 0.6); break;
    case 'energy': T(1400, 0.16, 0.3, 'sawtooth', 0.25); T(700, 0.2, 0.2, 'square', 0.3); B(5000, 0.08, 0.2, 2, 'highpass'); break;
    case 'plasma': T(320, 0.3, 0.4, 'sawtooth', 0.4); B(900, 0.35, 0.4, 0.6, 'lowpass'); B(6000, 0.25, 0.12, 1, 'highpass', 0.05); break;
    case 'railgun':
      T(300, 0.7, 0.18, 'sawtooth', 4.0); B(1200, 0.25, 1.0, 0.5, 'lowpass', 0.7); T(60, 0.4, 0.8, 'sine', 0.3, 0.7); B(7000, 0.3, 0.3, 1, 'highpass', 0.72); break;
    case 'beam': T(520 + Math.random() * 60, 0.13, 0.18, 'sawtooth', 1.05); B(4000, 0.12, 0.12, 1.5, 'bandpass'); break;
    case 'shock':
      // the crackle of current: a rapid train of high clicks over a harsh buzz
      for (let i = 0; i < 10; i++) B(2500 + Math.random() * 4000, 0.018, 0.35 + Math.random() * 0.25, 4, 'bandpass', i * 0.022 + Math.random() * 0.01);
      T(120, 0.25, 0.22, 'sawtooth', 1.0); T(240, 0.25, 0.12, 'square', 1.0); break;
    case 'shock_hit':
      for (let i = 0; i < 16; i++) B(2000 + Math.random() * 5000, 0.02, 0.45 + Math.random() * 0.3, 4, 'bandpass', i * 0.025 + Math.random() * 0.01);
      T(100, 0.45, 0.3, 'sawtooth', 0.95); B(500, 0.15, 0.3, 1, 'lowpass'); break;
    case 'whip': B(6000, 0.035, 1.0, 1.5, 'highpass', 0.18); B(2500, 0.05, 0.5, 1, 'bandpass', 0.19); B(800, 0.2, 0.12, 0.6, 'highpass'); break;
    case 'swing': B(900, 0.16, 0.18, 0.6, 'highpass'); break;
    case 'slash': B(3500, 0.08, 0.35, 1.5, 'bandpass'); B(600, 0.12, 0.3, 1, 'lowpass', 0.02); break;
    // a body on the ground, or against a wall; somebody catching fire, burning, put out
    case 'bodyfall': { const k = 0.35 + 0.65 * (opt.k || 0.5); B(170, 0.2, 0.85 * k, 0.9, 'lowpass'); T(58, 0.17, 0.5 * k, 'sine', 0.5); B(1500, 0.1, 0.1 * k, 0.7, 'bandpass', 0.015); B(240, 0.12, 0.35 * k, 0.9, 'lowpass', 0.09 + Math.random() * 0.05); break; }
    case 'slam': { const k = 0.4 + 0.6 * (opt.k || 0.5); B(260, 0.16, 0.9 * k, 0.9, 'lowpass'); T(72, 0.15, 0.5 * k, 'sine', 0.5); B(900, 0.05, 0.3 * k, 1.2, 'bandpass'); break; }
    case 'retch': { const k = 0.4 + 0.6 * (opt.k || 0.5); B(480, 0.22, 0.4 * k, 1.6, 'bandpass'); T(150, 0.2, 0.16 * k, 'sawtooth', 0.7); B(900, 0.14, 0.3 * k, 0.8, 'lowpass', 0.24); break; }
    // air forced out past something that should not be there: the crack of it, the breath after; wet, a rattle in it
    case 'cough': {
      const k = 0.35 + 0.65 * (opt.k || 0.5), f = opt.f || 150;
      B(f * 5.5, 0.07, 0.75 * k, 1.1, 'bandpass'); T(f * 1.25, 0.09, 0.2 * k, 'sawtooth', 0.7); B(1900, 0.13, 0.2 * k, 0.7, 'bandpass', 0.03); B(700, 0.17, 0.16 * k, 0.6, 'lowpass', 0.06);
      if (opt.wet) for (let i = 0; i < 4; i++) B(420 + Math.random() * 500, 0.022, 0.24 * k, 3, 'bandpass', 0.06 + i * 0.03 + Math.random() * 0.02);
      break;
    }
    case 'ignite': B(420, 0.5, 0.5, 0.5, 'lowpass'); B(1600, 0.4, 0.22, 0.5, 'bandpass', 0.05); break;
    case 'crackle': { const k = 0.4 + 0.6 * (opt.k || 0.5); B(340, 0.36, 0.16 * k, 0.5, 'lowpass'); for (let i = 0; i < 3; i++) B(1800 + Math.random() * 3200, 0.014, 0.3 * k * Math.random(), 2.5, 'bandpass', Math.random() * 0.32); break; }
    case 'hiss': B(6200, 1.1, 0.3, 0.6, 'highpass'); B(2400, 0.6, 0.18, 0.6, 'bandpass', 0.04); break;
    // off the ground: a scrape, and it is in the hand
    case 'lift': B(1500, 0.09, 0.12, 1.4, 'bandpass'); T(1900, 0.05, 0.03, 'triangle', 1.15, 0.05); B(700, 0.05, 0.14, 1, 'lowpass', 0.09); break;
    // a weapon dropped: steel, wood or leather, once and again as it comes to lie
    case 'scrape': B(900, 0.05, 0.2, 1, 'lowpass'); B(2600, 0.5, 0.1, 2.2, 'bandpass', 0.03); T(1400, 0.05, 0.05, 'triangle', 0.8, 0.02); break;
    case 'clatter': {
      const k = 0.3 + 0.7 * (opt.k || 0.5), wood = opt.of === 'wood';
      if (opt.of === 'leather') { B(620, 0.08, 0.35 * k, 1, 'lowpass'); B(1900, 0.03, 0.12 * k, 1.5, 'bandpass', 0.02); break; }
      for (let i = 0, de = 0; i < 3; i++, de += 0.085 - i * 0.02) {
        const g = k * (1 - i * 0.3);
        if (wood) { B(820, 0.04, 0.5 * g, 2, 'bandpass', de); T(260 + Math.random() * 120, 0.05, 0.22 * g, 'triangle', 0.8, de); } else {
          B(2300 + Math.random() * 900, 0.03, 0.42 * g, 2.2, 'bandpass', de); T(2400 + Math.random() * 1500, 0.11, 0.06 * g, 'triangle', 0.97, de); B(480, 0.04, 0.28 * g, 1.4, 'lowpass', de);
        }
      }
      break;
    }
    case 'thud': B(220, 0.14, 0.7, 1, 'lowpass'); T(70, 0.12, 0.4, 'sine', 0.5); break;
    // struck, and it holds: a pane of glass; boards, a door, hollow behind.  What goes to pieces where it lands: a bottle, an egg
    case 'pane': { const k = 0.4 + 0.6 * (opt.k || 0.5); T(230, 0.3, 0.4 * k, 'sine', 0.94); T(610, 0.2, 0.14 * k, 'triangle', 0.97); B(1700, 0.04, 0.45 * k, 1.6, 'bandpass'); for (let i = 0; i < 4; i++) B(3400 + Math.random() * 1800, 0.015, 0.14 * k, 4, 'bandpass', 0.03 + i * 0.028); break; }
    case 'boards': { const k = 0.4 + 0.6 * (opt.k || 0.5); T(118, 0.2, 0.55 * k, 'sine', 0.72); B(330, 0.12, 0.8 * k, 1.1, 'lowpass'); B(1250, 0.03, 0.3 * k, 2, 'bandpass'); for (let i = 0; i < 3; i++) B(700 + Math.random() * 500, 0.02, 0.14 * k, 3, 'bandpass', 0.05 + i * 0.04); break; }
    case 'smash': B(5200, 0.12, 0.7, 0.8, 'highpass'); for (let i = 0; i < 7; i++) T(2600 + Math.random() * 3600, 0.1, 0.09, 'sine', 0.96, Math.random() * 0.16); B(3000, 0.05, 0.4, 1.5, 'bandpass', 0.05); break;
    case 'splat': B(520, 0.08, 0.5, 1, 'lowpass'); B(1900, 0.06, 0.22, 1, 'bandpass', 0.015); break;
    case 'flesh': B(400, 0.12, 0.5, 1, 'lowpass'); B(1200, 0.06, 0.2, 2, 'bandpass', 0.02); break;
    // a board across a back; a lash or a fist on skin; a point going in; an axe; a bone; skin on something hot; ice
    case 'thwack': B(1500, 0.05, 0.7, 1.2, 'bandpass'); B(330, 0.12, 0.7, 1.2, 'lowpass', 0.004); T(180, 0.07, 0.3, 'triangle', 0.6); break;
    case 'smack': B(2400, 0.035, 0.7, 0.9, 'bandpass'); B(700, 0.07, 0.4, 1, 'lowpass', 0.004); break;
    case 'stab': B(900, 0.05, 0.4, 1.5, 'bandpass'); B(320, 0.12, 0.35, 1, 'lowpass', 0.02); B(4200, 0.05, 0.12, 2, 'bandpass'); break;
    case 'chop': B(650, 0.09, 0.8, 1, 'lowpass'); B(2100, 0.05, 0.45, 1.5, 'bandpass', 0.01); break;
    case 'crack': B(2600, 0.022, 0.8, 2.5, 'bandpass'); B(1500, 0.03, 0.7, 2.5, 'bandpass', 0.028); T(240, 0.06, 0.2, 'triangle', 0.5); break;
    case 'sizzle': B(5200, 0.7, 0.16, 0.7, 'highpass'); for (let i = 0; i < 9; i++) B(3500 + Math.random() * 3500, 0.02, 0.12 + Math.random() * 0.1, 3, 'bandpass', Math.random() * 0.6); break;
    case 'frost': B(7000, 0.35, 0.18, 1, 'highpass'); for (let i = 0; i < 6; i++) T(2600 + Math.random() * 2600, 0.07, 0.06, 'triangle', 0.9, Math.random() * 0.25); break;
    case 'ricochet': T(2400 + Math.random() * 1500, 0.25, 0.12, 'sine', 0.4); B(5000, 0.05, 0.2, 2, 'highpass'); break;
    case 'dry': audio._tone(1800, 0.02, 0.25, 'square'); break;
    case 'jam': B(400, 0.08, 0.5, 2, 'bandpass'); B(900, 0.06, 0.35, 3, 'bandpass', 0.07); break;
    case 'mag_out': B(2200, 0.04, 0.35, 3, 'bandpass'); B(1400, 0.05, 0.2, 3, 'bandpass', 0.06); break;
    case 'mag_in': B(1800, 0.05, 0.45, 3, 'bandpass'); B(3000, 0.03, 0.3, 4, 'bandpass', 0.05); break;
    case 'bolt': B(2600, 0.04, 0.4, 3, 'bandpass'); B(1700, 0.05, 0.4, 3, 'bandpass', 0.12); break;
    case 'shell_in': B(1500, 0.05, 0.3, 3, 'bandpass'); break;
    case 'pump': B(900, 0.07, 0.5, 2, 'bandpass'); B(1500, 0.06, 0.45, 2, 'bandpass', 0.15); break;
    case 'battery': B(1200, 0.05, 0.35, 3, 'bandpass'); T(880, 0.25, 0.08, 'sine', 1.6, 0.1); break;
    // loading by hand: a cylinder or a breech snapped home; spent cases ringing on the ground; powder poured; the ramrod
    case 'snap': B(1300, 0.05, 0.6, 2, 'bandpass'); B(2800, 0.03, 0.35, 4, 'bandpass', 0.03); break;
    case 'empties': for (let i = 0; i < 4; i++) T(3000 + Math.random() * 1600, 0.09, 0.07, 'sine', 0.85, 0.12 + i * 0.05 + Math.random() * 0.04); B(1800, 0.05, 0.25, 3, 'bandpass'); break;
    case 'clink': { const q = 2900 + Math.random() * 1500; T(q, 0.13, 0.09 * (opt.k || 1), 'sine', 0.97); T(q * 1.51, 0.08, 0.05 * (opt.k || 1), 'sine', 0.97); break; }
    case 'powder': B(5200, 0.3, 0.12, 0.8, 'highpass'); break;
    case 'rod': B(2400, 0.12, 0.1, 1.5, 'bandpass'); B(420, 0.07, 0.4, 1.5, 'lowpass', 0.1); break;
    // a blade into its sheath, and out of it; a gun into leather, and out; a loose part shaken; a rag along steel; something
    // turned over and over in the air; a blade flicked with a nail; a butt struck on the ground; steel caught on steel
    case 'sheathe': B(3600, 0.16, 0.14, 2, 'bandpass'); B(900, 0.05, 0.3, 1.5, 'bandpass', 0.15); break;
    case 'draw_blade': B(4200, 0.18, 0.18, 2.5, 'bandpass'); T(2600, 0.35, 0.05, 'triangle', 1.12, 0.08); break;
    case 'holster': B(500, 0.09, 0.3, 1, 'lowpass'); B(1500, 0.04, 0.2, 3, 'bandpass', 0.07); break;
    case 'draw_gun': B(700, 0.08, 0.26, 1, 'lowpass'); B(2300, 0.035, 0.25, 3, 'bandpass', 0.06); break;
    case 'ratchet': for (let i = 0; i < 6; i++) B(2600, 0.012, 0.22, 4, 'bandpass', i * 0.035); break;
    case 'rattle': for (let i = 0; i < 4; i++) B(1700 + Math.random() * 900, 0.02, 0.2, 3, 'bandpass', i * 0.06 + Math.random() * 0.03); break;
    case 'wipe': B(2600, 0.24, 0.07, 0.7, 'bandpass'); break;
    case 'whirl': B(700, 0.14, 0.12, 0.7, 'bandpass'); break;
    case 'ring': T(3100, 0.7, 0.07, 'sine', 0.995); T(4700, 0.45, 0.035, 'sine', 0.995); break;
    case 'thump': B(180, 0.12, 0.6, 1, 'lowpass'); T(85, 0.09, 0.3, 'sine', 0.6); break;
    case 'puff': B(1800, 0.3, 0.05, 0.6, 'highpass'); break;
    case 'clang': T(1900 + Math.random() * 500, 0.4, 0.2, 'triangle', 0.98); T(3300 + Math.random() * 700, 0.28, 0.12, 'sine', 0.98); T(5200, 0.14, 0.07, 'square', 0.97); B(4000, 0.05, 0.6, 2, 'bandpass'); break;
    case 'spinup': T(140, 0.7, 0.2, 'sawtooth', 2.5); break;
    default: B(1200, 0.2, 0.6, 0.6, 'lowpass'); break;
  }
  void opt;
}

export function shotSoundKind(a, dt, beam) {
  if (beam) return 'beam';
  if (a === 'railgun') return 'railgun';
  if (dt === 'plasma') return 'plasma';
  if (dt === 'shock' || dt === 'neural') return 'energy';
  return { pistol: 'pistol', raygun: 'energy', revolver: 'revolver', smg: 'smg', rifle: 'rifle', sniper: 'sniper', shotgun: 'shotgun', blunderbuss: 'blunderbuss',
    minigun: 'minigun', plasma: 'plasma', projector: 'beam' }[a] || 'rifle';
}

void tmpV; void tmpV2;
