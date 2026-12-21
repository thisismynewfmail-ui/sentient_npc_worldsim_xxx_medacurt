// The arsenal in the browser: the specs of the weapons this browser has seen (its own pack's, a shop's, those in people's
// hands, on their hips and on the ground - asked of the server by id: 'wspec'), and every effect a weapon makes in the
// world: tracers and bolts and beams (in the weapon's own projectile colour), the electric arc between a prod's prongs and
// into whatever it touches, muzzle flashes, black-powder smoke, casings spat out of the ejection port, sparks off stone,
// blood off flesh (Settings > Gameplay > gore), and the sounds of them all.
import * as THREE from 'three';
import { buildWeapon } from './wmodel.js';

const tmpV = new THREE.Vector3(), tmpV2 = new THREE.Vector3();
const hex = (c, d = 0xffe0a0) => { try { return new THREE.Color(c || d); } catch (e) { return new THREE.Color(d); } };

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
    this.smokeTex = radialTexture('rgba(255,255,255,0.8)', 'rgba(255,255,255,0.35)');
    this.listeners = new Set();      // models waiting for a spec (they rebuild when it arrives)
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

  gore() { const g = this.game.settings && this.game.settings.gameplay; return !g || g.gore !== false; }

  // a bright streak flying from a to b (a bullet's tracer), or a slower glowing bolt (energy), or a beam held a moment
  projectile(from, to, opt = {}) {
    const a = new THREE.Vector3(...from), b = new THREE.Vector3(...to);
    const dist = a.distanceTo(b);
    if (!(dist > 0.05)) return;
    const col = hex(opt.color, 0xffe0a0);
    const dir = b.clone().sub(a).normalize();
    if (opt.beam) {
      // a beam: a column of light from muzzle to target (a projector, a railgun's slug leaving a trail), wavering
      const g = new THREE.BoxGeometry(0.05, 0.05, dist);
      const m = new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.9, blending: THREE.AdditiveBlending, depthWrite: false });
      const mesh = new THREE.Mesh(g, m);
      mesh.position.copy(a).add(b).multiplyScalar(0.5);
      mesh.lookAt(b);
      const halo = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.16, dist), new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 0.3,
        blending: THREE.AdditiveBlending, depthWrite: false }));
      mesh.add(halo);
      this._add({ obj: mesh, t: 0, dur: opt.dur || 0.28, update: (f) => { m.opacity = 0.9 * (1 - f); halo.material.opacity = 0.3 * (1 - f); mesh.scale.x = mesh.scale.y = 1 + Math.sin(f * 40) * 0.25; } });
      if (opt.spiral) this.spiral(a, b, col);
      return;
    }
    const speed = opt.speed || (opt.energy ? 70 : 320);
    const len = opt.energy ? 0.7 : Math.min(2.2, 0.6 + dist * 0.04);
    const w = opt.energy ? 0.07 : 0.022;
    const g = new THREE.BoxGeometry(w, w, len);
    const m = new THREE.MeshBasicMaterial({ color: col, transparent: true, opacity: 1, blending: THREE.AdditiveBlending, depthWrite: false });
    const mesh = new THREE.Mesh(g, m);
    mesh.lookAt(dir);
    const grp = new THREE.Group();
    grp.add(mesh);
    if (opt.energy) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
      sp.scale.setScalar(0.45);
      grp.add(sp);
    }
    const dur = Math.max(0.05, dist / speed);
    grp.position.copy(a);
    this._add({ obj: grp, t: 0, dur, update: (f) => { grp.position.copy(a).addScaledVector(dir, dist * f); m.opacity = 1 - f * 0.3; } });
    if (opt.onArrive) setTimeout(opt.onArrive, dur * 1000);
  }

  spiral(a, b, col) {
    // the railgun's corkscrew of ionised air along the slug's path
    const pts = [];
    const dir = b.clone().sub(a);
    const L = dir.length();
    dir.normalize();
    const side = new THREE.Vector3(0, 1, 0).cross(dir).normalize();
    const up = dir.clone().cross(side).normalize();
    for (let i = 0; i <= 80; i++) {
      const f = i / 80, ang = f * L * 4.0;
      pts.push(a.clone().addScaledVector(dir, L * f).addScaledVector(side, Math.cos(ang) * 0.12).addScaledVector(up, Math.sin(ang) * 0.12));
    }
    const geo = new THREE.BufferGeometry().setFromPoints(pts);
    const mat = new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false });
    this._add({ obj: new THREE.Line(geo, mat), t: 0, dur: 0.9, update: (f) => { mat.opacity = 0.8 * (1 - f); } });
  }

  // jagged electric arcs between two points, re-struck every frame (a prod's prongs, the current into a body, a chain-arc)
  arc(a, b, opt = {}) {
    const A = a.isVector3 ? a.clone() : new THREE.Vector3(...a), Bv = b.isVector3 ? b.clone() : new THREE.Vector3(...b);
    const col = hex(opt.color, 0x9ad8ff);
    const n = opt.n || 2;
    const lines = [];
    const grp = new THREE.Group();
    const segs = opt.segs || 9;
    for (let k = 0; k < n; k++) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array((segs + 1) * 3), 3));
      const mat = new THREE.LineBasicMaterial({ color: k === 0 ? new THREE.Color(1, 1, 1) : col, transparent: true, opacity: 1,
        blending: THREE.AdditiveBlending, depthWrite: false });
      const line = new THREE.Line(geo, mat);
      line.frustumCulled = false;
      grp.add(line);
      lines.push(line);
    }
    const glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    glow.scale.setScalar(opt.glow || 0.35);
    grp.add(glow);
    const jag = opt.jag || 0.06;
    const restrike = () => {
      const d = Bv.clone().sub(A);
      const L = d.length() || 0.001;
      const side = new THREE.Vector3(0, 1, 0).cross(d).normalize();
      if (side.lengthSq() < 0.01) side.set(1, 0, 0);
      const up = d.clone().cross(side).normalize();
      for (const line of lines) {
        const arr = line.geometry.attributes.position.array;
        for (let i = 0; i <= segs; i++) {
          const f = i / segs, env = Math.sin(f * Math.PI);
          const p = A.clone().addScaledVector(d, f).addScaledVector(side, (Math.random() - 0.5) * jag * L * 2 * env).addScaledVector(up, (Math.random() - 0.5) * jag * L * 2 * env);
          arr[i * 3] = p.x; arr[i * 3 + 1] = p.y; arr[i * 3 + 2] = p.z;
        }
        line.geometry.attributes.position.needsUpdate = true;
      }
      glow.position.copy(Bv);
    };
    restrike();
    if (opt.parent) opt.parent.add(grp);
    let acc = 0;
    return this._add({ obj: grp, t: 0, dur: opt.dur || 0.22, update: (f, dt) => {
      acc += dt;
      if (acc > 0.03) { acc = 0; if (opt.follow) { const r = opt.follow(); if (r) { A.copy(r[0]); Bv.copy(r[1]); } } restrike(); }
      for (const l of lines) l.material.opacity = 1 - f * 0.6;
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
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0.6 }));
    halo.scale.setScalar(size * 2.4);
    sp.add(halo);
    halo.scale.setScalar(2.4);
    if (opt.parent) { opt.parent.add(sp); sp.position.set(0, 0, 0); }
    this._add({ obj: sp, t: 0, dur: opt.dur || 0.06, update: (f) => { sp.material.opacity = 1 - f; halo.material.opacity = 0.6 * (1 - f); } });
  }

  smoke(pos, opt = {}) {
    // a cloud of black-powder smoke: grows, rises, drifts, thins
    const n = opt.n || 5;
    for (let i = 0; i < n; i++) {
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.smokeTex, color: new THREE.Color(0.85, 0.85, 0.82), transparent: true, opacity: 0.55, depthWrite: false }));
      const p = new THREE.Vector3(...pos);
      const v = new THREE.Vector3((Math.random() - 0.5) * 0.5, 0.25 + Math.random() * 0.35, (Math.random() - 0.5) * 0.5);
      if (opt.dir) v.addScaledVector(new THREE.Vector3(...opt.dir), 1.2 + Math.random());
      sp.position.copy(p);
      const s0 = (opt.size || 0.5) * (0.6 + Math.random() * 0.6);
      this._add({ obj: sp, t: 0, dur: 1.6 + Math.random() * 1.4, update: (f, dt) => { sp.position.addScaledVector(v, dt); v.multiplyScalar(1 - dt * 1.2); sp.scale.setScalar(s0 * (1 + f * 3)); sp.material.opacity = 0.55 * (1 - f); } });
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
    for (let i = 0; i < n; i++) {
      const m = new THREE.Mesh(geo, mat);
      m.position.set(...pos);
      const v = new THREE.Vector3((Math.random() - 0.5) * 2, Math.random() * 1.5 + 0.3, (Math.random() - 0.5) * 2).multiplyScalar(opt.speed || 2.5);
      if (opt.dir) v.addScaledVector(new THREE.Vector3(...opt.dir), (opt.push || 2.5) * (0.6 + Math.random() * 0.8));
      const spin = new THREE.Vector3(Math.random() * 12, Math.random() * 12, Math.random() * 12);
      let rest = false;
      this._add({ obj: m, t: 0, dur: (opt.life || 0.6) * (0.6 + Math.random() * 0.8), dispose: () => { if (i === n - 1) { geo.dispose(); mat.dispose(); } },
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

  blood(pos, dir, amount = 1) {
    if (!this.gore()) return;
    this.debris(pos, { n: Math.round(6 + amount * 10), color: 0x7a0a0a, size: 0.035, dir, push: 2.5, speed: 1.4, life: 0.9 });
    this.debris(pos, { n: Math.round(3 + amount * 4), color: 0xa01010, size: 0.06, dir, push: 1.2, speed: 0.6, life: 1.2 });
  }

  sparks(pos, dir, col = 0xffd070, n = 10) { this.debris(pos, { n, color: col, size: 0.03, dir, push: 1.5, speed: 3.2, life: 0.4, additive: true, grav: 6 }); }

  // ---------------------------------------------------------------------------------------------- the server's events
  _entity(id) { return id ? this.game.entities.map.get(id) : null; }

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
      if (!m.beam) this.flash(from, { color: energy ? (m.pc || '#9a5cff') : 0xffd890, size: energy ? 0.35 : m.a === 'shotgun' || m.a === 'blunderbuss' ? 0.7 : 0.45 });
      if (m.smoke) this.smoke(from, { n: 6, size: 0.6, dir: [(m.to[0] - from[0]) * 0.05, 0, (m.to[2] - from[2]) * 0.05] });
      const ej = this._anchorOf(m.by, 'eject');
      if (ej && !energy && m.a !== 'revolver' && m.a !== 'blunderbuss') this.casing(ej.toArray(), [(Math.random() - 0.5), 0.6, (Math.random() - 0.5)], m.a === 'shotgun' ? 'shell' : 'brass');
      if (!m.hit) { const d = [m.to[0] - from[0], m.to[1] - from[1], m.to[2] - from[2]]; this.sparks(m.to, d.map((v) => -v * 0.1), 0xffd070, 6); }
      weaponSound(g.audio, shotSoundKind(m.a, m.dt, m.beam), this._distTo(from));
      return;
    }
    if (m.kind === 'melee') {
      const e = this._entity(m.by);
      if (e && e.model && e.model.weaponSwing) e.model.weaponSwing(m.a, m.dt);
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
      if (e && e.model && e.model.weaponReload) e.model.weaponReload(m.time || 2);
      const d = this._distTo(e ? e.pos : null);
      weaponSound(g.audio, 'mag_out', d);
      setTimeout(() => weaponSound(g.audio, 'mag_in', d), (m.time || 2) * 700);
      return;
    }
    if (m.kind === 'jam') { const e = this._entity(m.id); weaponSound(g.audio, 'jam', this._distTo(e ? e.pos : null)); return; }
    if (m.kind === 'drop_held') { const e = this._entity(m.id); if (e && e.model && e.model.weaponDrop) e.model.weaponDrop(); }
  }

  onHit(m) {
    const g = this.game;
    const isMe = m.id === 'player' || m.id === (g.playerId || 'player');
    const e = isMe ? null : this._entity(m.id);
    // where on them: the part's centre, from their model
    let at = null;
    if (e && e.model && e.model.partPoint) at = e.model.partPoint(m.part);
    if (!at && e && e.pos) at = new THREE.Vector3(e.pos[0], e.pos[1] + 1.1, e.pos[2]);
    const dir = m.dir ? [m.dir[0], 0.15, m.dir[1]] : [0, 0, 0];
    if (e && e.model && e.model.react) e.model.react(m.r || 'flinch', m.part, m.dir || [0, 0], m.sev || 0.3, m.dt, m.ev || []);
    const dt = m.dt;
    if (at) {
      if (dt === 'shock' || dt === 'neural') {
        // the current into the body: from the prongs (if the one who did it is drawn) to the point it touched
        const A = this._anchorOf(m.by, 'tip') || this._anchorOf(m.by, 'prongA');
        if (A) this.arc(A, at, { color: '#cfeeff', dur: 0.45, n: 3, jag: 0.14, glow: 0.3 });
        this.sparks(at.toArray(), dir, 0xbfe8ff, 10);
      } else if (dt === 'plasma' || dt === 'burn') {
        this.sparks(at.toArray(), dir, 0xff9040, 8);
        this.smoke(at.toArray(), { n: 2, size: 0.25 });
      } else if (dt === 'blunt' || dt === 'fist') {
        if ((m.sev || 0) > 0.35) this.debris(at.toArray(), { n: 3, color: 0xd0c8b8, size: 0.02, dir, push: 1, speed: 1, life: 0.3 });
      } else if (dt === 'whip') {
        // a lash: no gout of blood - a spray of sweat and, struck again on a welt, a little
        if ((m.sev || 0) > 0.5) this.blood(at.toArray(), dir, 0.2);
      } else {
        this.blood(at.toArray(), dir, Math.min(2, (m.sev || 0.3) * (m.n || 1)));
      }
      const fl = ['bullet_lo', 'bullet_hi', 'pellet', 'kinetic', 'cut', 'chop', 'pierce'].includes(dt);
      weaponSound(g.audio, fl ? 'flesh' : dt === 'blunt' || dt === 'fist' ? 'thud' : dt === 'cut' ? 'slash' : 'flesh', this._distTo(at.toArray()));
    }
    if (isMe) {
      // you: a flash of red, a shake of the view, the hurt
      g.audio && g.audio.hurt && g.audio.hurt();
      const p = g.player;
      p.camKick = (p.camKick || 0) - 0.04 * (0.5 + (m.sev || 0.3));
      p.camKickYaw = (p.camKickYaw || 0) + (Math.random() - 0.5) * 0.06 * (m.sev || 0.3);
      const v = document.getElementById('hurt-flash');
      if (v) { v.style.opacity = String(Math.min(0.75, 0.25 + (m.sev || 0.3) * 0.6)); v.style.background = dt === 'shock' ? 'radial-gradient(transparent 40%, rgba(120,200,255,0.55))' : 'radial-gradient(transparent 40%, rgba(160,0,0,0.6))'; setTimeout(() => { v.style.opacity = '0'; }, 140); }
    }
  }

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
    case 'thud': B(220, 0.14, 0.7, 1, 'lowpass'); T(70, 0.12, 0.4, 'sine', 0.5); break;
    case 'flesh': B(400, 0.12, 0.5, 1, 'lowpass'); B(1200, 0.06, 0.2, 2, 'bandpass', 0.02); break;
    case 'ricochet': T(2400 + Math.random() * 1500, 0.25, 0.12, 'sine', 0.4); B(5000, 0.05, 0.2, 2, 'highpass'); break;
    case 'dry': audio._tone(1800, 0.02, 0.25, 'square'); break;
    case 'jam': B(400, 0.08, 0.5, 2, 'bandpass'); B(900, 0.06, 0.35, 3, 'bandpass', 0.07); break;
    case 'mag_out': B(2200, 0.04, 0.35, 3, 'bandpass'); B(1400, 0.05, 0.2, 3, 'bandpass', 0.06); break;
    case 'mag_in': B(1800, 0.05, 0.45, 3, 'bandpass'); B(3000, 0.03, 0.3, 4, 'bandpass', 0.05); break;
    case 'bolt': B(2600, 0.04, 0.4, 3, 'bandpass'); B(1700, 0.05, 0.4, 3, 'bandpass', 0.12); break;
    case 'shell_in': B(1500, 0.05, 0.3, 3, 'bandpass'); break;
    case 'pump': B(900, 0.07, 0.5, 2, 'bandpass'); B(1500, 0.06, 0.45, 2, 'bandpass', 0.15); break;
    case 'battery': B(1200, 0.05, 0.35, 3, 'bandpass'); T(880, 0.25, 0.08, 'sine', 1.6, 0.1); break;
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
