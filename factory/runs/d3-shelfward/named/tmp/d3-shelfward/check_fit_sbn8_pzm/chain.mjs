// The NPC Collar's chain - and every other rope, cord, tube and cable the game hangs between two moving points:
// simulated, not animated.
//
// A Verlet chain of short rigid links between two pinned ends - the player's hand and the ring on the collar.  Each
// frame is split into small substeps (stable at any frame rate).  In each substep the free links move under gravity
// with a little drag, the length constraints are relaxed many times in alternating sweeps (one-sided: a chain can
// bunch up and pile on the ground, but never stretch), and every link is pushed out of the blocks of the world with
// friction where it rests on them - so the chain sags, swings with the hand that holds it, whips straight and taut
// when the person on it is pulled or pulls back, drags along the ground and drapes over a ledge or a fence.  It is
// drawn as interlocking oval steel links (one instanced mesh), each turned a quarter turn from the last, and it
// rattles: a clink when it snaps taut, a soft rattle as it moves.
//
// The same rope serves other things through an optional sixth argument (none given: the collar's chain exactly as it
// always was): its own shared geometry and material, a lighter or heavier hang, no collisions, a stiffness that keeps
// a tube from coiling (bend), a look of separate stretched pieces ('segments') or one smooth tube along the rope
// ('tube', its uv.y running 0..1 from end a to end b for flowing shaders), round solids it lies on and slides round (a
// person's head, torso and arms: chain.solids, set by the caller every frame), a link drawn toward a point it passes
// over (chain.via: a tube over a shoulder), a steady pull besides gravity (chain.pull), and two economies for many ropes:
// stepping only every few frames far away (the ends still followed in between) and sleeping while nothing moves.
import * as THREE from 'file:///home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward/web/lib/three.module.min.js';
import { blockBoxes } from './physics.mjs';

const GRAV = 9.81;
const R = 0.022;                  // collision radius of a link

export class Chain {
  // opts: {geo, mat (shared: never disposed here), name, radius (collision), gravity, drag (velocity kept per tenth of
  // a second), iters (constraint sweeps), collide, bend (0..1: links i and i+2 at least bend * 2 links apart),
  // look: 'links' | 'segments' | 'tube', thick and sides (the tube's radius and ring), flow ('segments': each piece's
  // place along the rope, (i + 0.5) / n, in its instance colour's red for a shader), stepEvery (simulate every Nth
  // update only), sleep (rest while both ends and the rope are still)}
  constructor(scene, world, length = 4.2, segments = 34, audio = null, opts = null) {
    const o = opts || {};
    this.scene = scene;
    this.world = world;
    this.audio = audio;
    this.n = segments;
    this.L = length;
    this.seg = length / segments;
    this.R = Number.isFinite(o.radius) ? o.radius : R;
    this.gravity = Number.isFinite(o.gravity) ? o.gravity : GRAV;
    this.drag = Number.isFinite(o.drag) ? o.drag : 0.9;
    this.iters = Number.isFinite(o.iters) ? Math.max(1, Math.round(o.iters)) : 14;
    this.collide = o.collide !== false;
    this.bend = Number.isFinite(o.bend) ? Math.max(0, Math.min(1, o.bend)) : (o.bend === true ? 0.85 : 0);
    this.look = o.look === 'segments' || o.look === 'tube' ? o.look : 'links';
    this.stepEvery = Number.isFinite(o.stepEvery) ? Math.max(1, Math.round(o.stepEvery)) : 1;
    this.sleep = !!o.sleep;
    this.solids = [];                 // [{a, b (null: a sphere), r}] in the world: the links kept out of them
    this.pull = null;                 // {x, y, z} m/s^2 besides gravity (a tube's own set: bowing forward)
    this.via = null;                  // {i, at, k}: link i drawn toward the point at (k of the way each substep: a soft pin)
    this.asleep = false;
    this._stepN = 0;
    this._acc = 0;
    this._still = 0;
    const m = segments + 1;
    this.p = new Float32Array(m * 3);
    this.q = new Float32Array(m * 3);
    this.ground = new Uint8Array(m);
    this.ready = false;
    this.tension = 0;
    this.taut = false;
    this.prevA = new THREE.Vector3();
    this.prevB = new THREE.Vector3();
    this._ownGeo = !o.geo;
    this._ownMat = !o.mat;
    if (this.look === 'tube') this._makeTube(o);
    else {
      let g = o.geo;
      if (!g && this.look === 'links') {
        // links: an oval steel ring, a quarter turn from the next
        g = new THREE.TorusGeometry(0.026, 0.0068, 6, 14);
        g.scale(1, 1.75, 1);
      } else if (!g) g = new THREE.CylinderGeometry(0.012, 0.012, 1, 6, 1);      // a piece one unit long: stretched to fit
      const mat = o.mat || new THREE.MeshPhongMaterial({ color: 0x7b8088, specular: 0xe6e9f0, shininess: 70, emissive: 0x16181c });
      this.mesh = new THREE.InstancedMesh(g, mat, segments);
      if (this.look === 'segments' && o.flow) {
        const c = new THREE.Color();
        for (let i = 0; i < segments; i++) this.mesh.setColorAt(i, c.setRGB((i + 0.5) / segments, 0, 0, THREE.LinearSRGBColorSpace));
      }
    }
    this.mesh.frustumCulled = false;
    this.mesh.castShadow = false;
    this.mesh.name = o.name || 'collar-chain';
    scene.add(this.mesh);
    this._m = new THREE.Matrix4();
    this._qa = new THREE.Quaternion();
    this._qt = new THREE.Quaternion();
    this._qq = new THREE.Quaternion();
    this._d = new THREE.Vector3();
    this._c = new THREE.Vector3();
    this._s = new THREE.Vector3(1, 1, 1);
    this._Y = new THREE.Vector3(0, 1, 0);
    this._twist = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), Math.PI / 2);
    this.rattleT = 0;
  }

  // one ring of `sides` vertices round every point of the rope (the seam doubled for the uv), rewritten as it moves
  _makeTube(o) {
    const n = this.n, sides = Math.max(3, Math.round(o.sides || 6)), ring = sides + 1;
    this.sides = sides;
    this.thick = Number.isFinite(o.thick) ? o.thick : (Number.isFinite(o.radius) ? o.radius : 0.02);
    const nv = (n + 1) * ring;
    const g = new THREE.BufferGeometry();
    const pos = new THREE.BufferAttribute(new Float32Array(nv * 3), 3);
    const nor = new THREE.BufferAttribute(new Float32Array(nv * 3), 3);
    pos.setUsage(THREE.DynamicDrawUsage);
    nor.setUsage(THREE.DynamicDrawUsage);
    const uv = new Float32Array(nv * 2);
    for (let i = 0; i <= n; i++) for (let k = 0; k <= sides; k++) { const v = i * ring + k; uv[v * 2] = k / sides; uv[v * 2 + 1] = i / n; }
    const idx = [];
    for (let i = 0; i < n; i++) {
      for (let k = 0; k < sides; k++) {
        const a = i * ring + k, b = a + ring;
        idx.push(a, b, a + 1, a + 1, b, b + 1);
      }
    }
    g.setAttribute('position', pos);
    g.setAttribute('normal', nor);
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setIndex(idx);
    this._ownGeo = true;                        // (a tube's shape is its own, whatever geo was offered)
    this._T = new Float32Array((n + 1) * 3);
    this._n0 = new THREE.Vector3(0, 1, 0);
    const mat = o.mat || new THREE.MeshPhongMaterial({ color: 0x3a3236, specular: 0x886677, shininess: 60 });
    this.mesh = new THREE.Mesh(g, mat);
  }

  // a new length (from a hand, the chain is shorter by the hand's reach; from a hook on the wall it runs full length)
  setLength(L) {
    if (Math.abs(L - this.L) < 1e-3) return;
    this.L = L;
    this.seg = L / this.n;
  }

  // a sharp yank from the hand: the links nearest the hand jump back toward it and the wave runs down the chain
  tug() {
    if (!this.ready || this.free) return;
    const p = this.p, q = this.q, n = this.n;
    const hx = p[0], hy = p[1], hz = p[2];
    for (let i = 1; i < n; i++) {
      const k = i * 3, f = Math.pow(1 - i / n, 1.6) * 0.16;
      const dx = hx - p[k], dy = hy - p[k + 1], dz = hz - p[k + 2];
      const d = Math.hypot(dx, dy, dz) || 1;
      q[k] -= dx / d * f; q[k + 1] -= dy / d * f - f * 0.25; q[k + 2] -= dz / d * f;    // a velocity toward the hand (and a little up)
    }
    this.asleep = false;
    this._still = 0;
  }

  dispose() {
    this.scene.remove(this.mesh);
    if (this._ownGeo) this.mesh.geometry.dispose();
    if (this._ownMat) this.mesh.material.dispose();
    this.mesh.dispose && this.mesh.dispose();
  }

  // lay the chain out between the two ends, sagging under its own weight (no hand: hanging straight down)
  reset(a, b) {
    const n = this.n;
    if (!a) a = new THREE.Vector3(b.x, b.y - this.L, b.z);
    const d = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z);
    const sag = d < this.L ? Math.sqrt(Math.max(0, this.L * this.L - d * d)) * 0.5 : 0;
    for (let i = 0; i <= n; i++) {
      const f = i / n;
      const k = i * 3;
      this.p[k] = a.x + (b.x - a.x) * f;
      this.p[k + 1] = a.y + (b.y - a.y) * f - Math.sin(f * Math.PI) * sag;
      this.p[k + 2] = a.z + (b.z - a.z) * f;
      this.q[k] = this.p[k]; this.q[k + 1] = this.p[k + 1]; this.q[k + 2] = this.p[k + 2];
    }
    this.prevA.copy(a);
    this.prevB.copy(b);
    this.ready = true;
    this.asleep = false;
    this._still = 0;
  }

  // a: the hand (world) - or null: nobody holds it, its end trails free - and b: the collar ring (world)
  update(dt, a, b) {
    const free = !a;
    if (free) a = this._freeEnd || (this._freeEnd = new THREE.Vector3());
    if (free) a.set(this.p[0], this.p[1], this.p[2]);
    if (!this.ready || this.free !== free) { this.free = free; this.reset(free && !this.ready ? null : a, b); if (free) a.set(this.p[0], this.p[1], this.p[2]); }
    // (the economies, only when asked for: a rope at rest, or far away between its steps, just follows its ends)
    if ((this.sleep || this.stepEvery > 1) && this._idle(dt, a, b, free)) return;
    if (this._acc) { dt += this._acc; this._acc = 0; }
    dt = Math.min(dt, 1 / 20);
    // a teleport (or the person shoved far): start again rather than snap the simulation
    if (this.prevB.distanceTo(b) > 3 || (!free && this.prevA.distanceTo(a) > 3)) { this.reset(free ? null : a, b); if (free) a.set(this.p[0], this.p[1], this.p[2]); }
    const sub = Math.max(2, Math.min(8, Math.ceil(dt / (1 / 240))));
    const h = dt / sub;
    const n = this.n, p = this.p, q = this.q;
    const drag = Math.pow(this.drag, h * 10);          // air and link friction
    const gy = -this.gravity * h * h;
    const iters = this.iters, bend = this.bend, coll = this.collide;
    for (let s = 1; s <= sub; s++) {
      const f = s / sub;
      // the ends follow the hand and the collar smoothly through the substeps
      const ax = this.prevA.x + (a.x - this.prevA.x) * f, ay = this.prevA.y + (a.y - this.prevA.y) * f, az = this.prevA.z + (a.z - this.prevA.z) * f;
      const bx = this.prevB.x + (b.x - this.prevB.x) * f, by = this.prevB.y + (b.y - this.prevB.y) * f, bz = this.prevB.z + (b.z - this.prevB.z) * f;
      // integrate the free links
      for (let i = free ? 0 : 1; i < n; i++) {
        const k = i * 3;
        const fr = this.ground[i] ? 0.55 : 1.0;           // resting on something: friction slows it along the surface
        const vx = (p[k] - q[k]) * drag * fr, vy = (p[k + 1] - q[k + 1]) * drag, vz = (p[k + 2] - q[k + 2]) * drag * fr;
        q[k] = p[k]; q[k + 1] = p[k + 1]; q[k + 2] = p[k + 2];
        p[k] += vx; p[k + 1] += vy + gy; p[k + 2] += vz;
        if (this.pull) { const h2 = h * h; p[k] += this.pull.x * h2; p[k + 1] += this.pull.y * h2; p[k + 2] += this.pull.z * h2; }
      }
      // pin the ends (the hand only if someone holds it)
      if (!free) { p[0] = ax; p[1] = ay; p[2] = az; }
      const e = n * 3;
      p[e] = bx; p[e + 1] = by; p[e + 2] = bz;
      // the links: never longer than a link (but free to bunch up), relaxed in alternating sweeps
      const seg = this.seg;
      for (let it = 0; it < iters; it++) {
        const fwd = (it & 1) === 0;
        for (let j = 0; j < n; j++) {
          const i = fwd ? j : n - 1 - j;
          const k0 = i * 3, k1 = k0 + 3;
          const dx = p[k1] - p[k0], dy = p[k1 + 1] - p[k0 + 1], dz = p[k1 + 2] - p[k0 + 2];
          const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
          if (dist <= seg || dist < 1e-6) continue;
          const w0 = i === 0 && !free ? 0 : 1, w1 = i + 1 === n ? 0 : 1;
          const wsum = w0 + w1;
          if (!wsum) continue;
          const c = (dist - seg) / dist / wsum;
          if (w0) { p[k0] += dx * c; p[k0 + 1] += dy * c; p[k0 + 2] += dz * c; }
          if (w1) { p[k1] -= dx * c; p[k1 + 1] -= dy * c; p[k1 + 2] -= dz * c; }
        }
        if (bend > 0) this._bend(free, seg * 2 * bend);
      }
      // the world: out of blocks, resting on top of them
      if (coll) for (let i = free ? 0 : 1; i < n; i++) this._collide(i);
      if (this.via) {
        // (the link and, half as hard, its neighbours: a soft bend over the point, not a kink)
        const v = this.via, i0 = Math.max(1, Math.min(n - 1, v.i | 0)), w = Math.max(0, Math.min(1, v.k ?? 0.5));
        for (let i = Math.max(1, i0 - 1); i <= Math.min(n - 1, i0 + 1); i++) {
          const k = i * 3, ww = i === i0 ? w : w * 0.5;
          p[k] += (v.at.x - p[k]) * ww; p[k + 1] += (v.at.y - p[k + 1]) * ww; p[k + 2] += (v.at.z - p[k + 2]) * ww;
        }
      }
      if (this.solids.length) this._pushSolids(free);
    }
    if (free) a.set(p[0], p[1], p[2]);
    this.prevA.copy(a);
    this.prevB.copy(b);
    // tension: how far beyond its length the ends are pulled
    const span = a.distanceTo(b);
    const t = free ? 0 : Math.max(0, Math.min(1, (span - this.L * 0.97) / (this.L * 0.06)));
    if (t > 0.6 && !this.taut && this.audio) this.audio.chain && this.audio.chain(0.6 + t * 0.4, true);
    this.taut = t > 0.6;
    this.tension = t;
    // a soft rattle while it swings
    let mv = 0;
    for (let i = 1; i < n; i += 4) { const k = i * 3; mv += Math.abs(p[k] - q[k]) + Math.abs(p[k + 1] - q[k + 1]) + Math.abs(p[k + 2] - q[k + 2]); }
    this.rattleT -= dt;
    if (this.audio && this.audio.chain && mv / (dt * 9) > 1.2 && this.rattleT <= 0) {
      this.rattleT = 0.12 + Math.random() * 0.15;
      this.audio.chain(Math.min(0.5, mv / (dt * 9) * 0.06), false);
    }
    this._draw();
  }

  // stiffness: a tube or cable can't fold back on itself (links i and i+2 never nearer than minD)
  _bend(free, minD) {
    const p = this.p, n = this.n;
    for (let i = 0; i + 2 <= n; i++) {
      const k0 = i * 3, k2 = k0 + 6;
      const dx = p[k2] - p[k0], dy = p[k2 + 1] - p[k0 + 1], dz = p[k2 + 2] - p[k0 + 2];
      const dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
      if (dist >= minD || dist < 1e-6) continue;
      const w0 = i === 0 && !free ? 0 : 1, w2 = i + 2 === n ? 0 : 1;
      const wsum = w0 + w2;
      if (!wsum) continue;
      const c = (dist - minD) / dist / wsum * 0.5;
      if (w0) { p[k0] += dx * c; p[k0 + 1] += dy * c; p[k0 + 2] += dz * c; }
      if (w2) { p[k2] -= dx * c; p[k2 + 1] -= dy * c; p[k2 + 2] -= dz * c; }
    }
  }

  // out of round solids: each link to the surface of a sphere (b null) or a capsule (the segment a-b) of radius r
  _pushSolids(free) {
    const p = this.p, n = this.n;
    for (let i = free ? 0 : 1; i < n; i++) {
      const k = i * 3;
      for (const s of this.solids) {
        let cx = s.a.x, cy = s.a.y, cz = s.a.z;
        if (s.b) {
          const ex = s.b.x - cx, ey = s.b.y - cy, ez = s.b.z - cz, ll = ex * ex + ey * ey + ez * ez;
          const t = ll > 1e-9 ? Math.max(0, Math.min(1, ((p[k] - cx) * ex + (p[k + 1] - cy) * ey + (p[k + 2] - cz) * ez) / ll)) : 0;
          cx += ex * t; cy += ey * t; cz += ez * t;
        }
        const dx = p[k] - cx, dy = p[k + 1] - cy, dz = p[k + 2] - cz, d2 = dx * dx + dy * dy + dz * dz;
        if (d2 >= s.r * s.r) continue;
        const d = Math.sqrt(d2);
        if (d < 1e-6) { p[k + 1] = cy + s.r; continue; }
        const f = s.r / d;
        p[k] = cx + dx * f; p[k + 1] = cy + dy * f; p[k + 2] = cz + dz * f;
      }
    }
  }

  // asleep, or between the steps of a far rope: carried along with its ends (each point by its share of the two ends'
  // moves, its velocity kept) and drawn - true when this frame needs no simulation
  _idle(dt, a, b, free) {
    const dA = this.prevA.distanceToSquared(a), dB = this.prevB.distanceToSquared(b);
    if (this.sleep) {
      if (dA > 1e-8 || dB > 1e-8) { this.asleep = false; this._still = 0; }
      else if (!this.asleep) {
        let mv = 0;
        const p = this.p, q = this.q;
        for (let i = (free ? 0 : 3); i < p.length - 3; i++) mv = Math.max(mv, Math.abs(p[i] - q[i]));     // (the free links)
        this._still = mv < 1e-4 ? this._still + dt : 0;
        if (this._still > 0.4) this.asleep = true;
      }
      if (this.asleep) return true;
    }
    if (this.stepEvery <= 1) return false;
    this._stepN = (this._stepN + 1) % this.stepEvery;
    if (this._stepN === 0) return false;
    this._acc = Math.min(0.25, this._acc + dt);
    if (dA > 9 || dB > 9) return false;                 // (a jump: the step resets it)
    const n = this.n, p = this.p, q = this.q;
    const ax = free ? b.x - this.prevB.x : a.x - this.prevA.x, ay = free ? b.y - this.prevB.y : a.y - this.prevA.y, az = free ? b.z - this.prevB.z : a.z - this.prevA.z;
    const bx = b.x - this.prevB.x, by = b.y - this.prevB.y, bz = b.z - this.prevB.z;
    for (let i = 0; i <= n; i++) {
      const w = i / n, k = i * 3;
      const sx = ax + (bx - ax) * w, sy = ay + (by - ay) * w, sz = az + (bz - az) * w;
      p[k] += sx; p[k + 1] += sy; p[k + 2] += sz;
      q[k] += sx; q[k + 1] += sy; q[k + 2] += sz;
    }
    if (free) a.set(p[0], p[1], p[2]);
    this.prevA.copy(a);
    this.prevB.copy(b);
    this._draw();
    return true;
  }

  _collide(i) {
    const p = this.p, q = this.q, k = i * 3, R = this.R;
    this.ground[i] = 0;
    for (let pass = 0; pass < 2; pass++) {
      const x = p[k], y = p[k + 1], z = p[k + 2];
      const cx = Math.floor(x), cz = Math.floor(z);
      const cy = Math.floor(pass === 0 ? y - R : y + R);
      if (pass === 1 && cy === Math.floor(y - R)) break;
      let boxes;
      try { boxes = blockBoxes(this.world, cx, cy, cz); } catch (e) { boxes = []; }
      for (const bb of boxes) {
        const x0 = cx + bb[0] - R, y0 = cy + bb[1] - R, z0 = cz + bb[2] - R, x1 = cx + bb[3] + R, y1 = cy + bb[4] + R, z1 = cz + bb[5] + R;
        if (x <= x0 || x >= x1 || y <= y0 || y >= y1 || z <= z0 || z >= z1) continue;
        // out along the shallowest way
        const pen = [x - x0, x1 - x, y - y0, y1 - y, z - z0, z1 - z];
        let m = 0;
        for (let j = 1; j < 6; j++) if (pen[j] < pen[m]) m = j;
        if (m === 0) p[k] = x0; else if (m === 1) p[k] = x1;
        else if (m === 2) p[k + 1] = y0; else if (m === 3) { p[k + 1] = y1; this.ground[i] = 1; }
        else if (m === 4) p[k + 2] = z0; else p[k + 2] = z1;
        if (m === 3) {
          // resting on it: no bounce, and friction along the surface
          q[k + 1] = p[k + 1];
          q[k] += (p[k] - q[k]) * 0.35;
          q[k + 2] += (p[k + 2] - q[k + 2]) * 0.35;
        }
        return;
      }
    }
  }

  _draw() {
    if (this.look === 'tube') { this._drawTube(); return; }
    const p = this.p, n = this.n, links = this.look === 'links';
    const d = this._d, c = this._c, m = this._m;
    for (let i = 0; i < n; i++) {
      const k0 = i * 3, k1 = k0 + 3;
      d.set(p[k1] - p[k0], p[k1 + 1] - p[k0 + 1], p[k1 + 2] - p[k0 + 2]);
      const len = d.length();
      c.set((p[k0] + p[k1]) * 0.5, (p[k0 + 1] + p[k1 + 1]) * 0.5, (p[k0 + 2] + p[k1 + 2]) * 0.5);
      if (len < 1e-5) d.set(0, 1, 0); else d.multiplyScalar(1 / len);
      if (links) {
        if (d.y < 0) d.multiplyScalar(-1);          // a ring looks the same either way up: keep clear of the flip
        this._qa.setFromUnitVectors(this._Y, d);
        if (i & 1) this._qa.multiply(this._twist); // each link a quarter turn from the last: interlocking
        // a bunched-up stretch: the links lie a little shorter along the chain
        const sy = Math.max(0.55, Math.min(1.0, len / this.seg));
        this._s.set(1, sy, 1);
      } else {
        // a piece the length of its segment (a hair over, so the joins never open), lying along it
        this._qa.setFromUnitVectors(this._Y, d);
        this._s.set(1, Math.max(1e-4, len * 1.03), 1);
      }
      m.compose(c, this._qa, this._s);
      this.mesh.setMatrixAt(i, m);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }

  // the tube: rings round the rope on frames carried along it (parallel transport: no twisting as it bends), the
  // first frame kept from the last so the surface does not swim as the rope moves
  _drawTube() {
    const p = this.p, n = this.n, T = this._T, sides = this.sides, ring = sides + 1, r = this.thick;
    const g = this.mesh.geometry, pos = g.attributes.position.array, nor = g.attributes.normal.array;
    for (let i = 0; i <= n; i++) {
      const i0 = Math.max(0, i - 1), i1 = Math.min(n, i + 1);
      let tx = p[i1 * 3] - p[i0 * 3], ty = p[i1 * 3 + 1] - p[i0 * 3 + 1], tz = p[i1 * 3 + 2] - p[i0 * 3 + 2];
      const l = Math.hypot(tx, ty, tz);
      if (l < 1e-7) { if (i > 0) { tx = T[i * 3 - 3]; ty = T[i * 3 - 2]; tz = T[i * 3 - 1]; } else { tx = 0; ty = 1; tz = 0; } } else { tx /= l; ty /= l; tz /= l; }
      T[i * 3] = tx; T[i * 3 + 1] = ty; T[i * 3 + 2] = tz;
    }
    // the first normal: last frame's, made square to the first tangent (or any square direction)
    let nx = this._n0.x, ny = this._n0.y, nz = this._n0.z;
    for (let i = 0; i <= n; i++) {
      const tx = T[i * 3], ty = T[i * 3 + 1], tz = T[i * 3 + 2];
      const dd = nx * tx + ny * ty + nz * tz;
      nx -= tx * dd; ny -= ty * dd; nz -= tz * dd;
      let l = Math.hypot(nx, ny, nz);
      if (l < 1e-5) {
        if (Math.abs(tx) < 0.9) { nx = 0; ny = -tz; nz = ty; } else { nx = tz; ny = 0; nz = -tx; }
        l = Math.hypot(nx, ny, nz) || 1;
      }
      nx /= l; ny /= l; nz /= l;
      if (i === 0) this._n0.set(nx, ny, nz);
      const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx;
      const cx = p[i * 3], cy = p[i * 3 + 1], cz = p[i * 3 + 2];
      for (let k = 0; k <= sides; k++) {
        const ang = (k / sides) * Math.PI * 2, ca = Math.cos(ang), sa = Math.sin(ang);
        const ox = nx * ca + bx * sa, oy = ny * ca + by * sa, oz = nz * ca + bz * sa;
        const v = (i * ring + k) * 3;
        pos[v] = cx + ox * r; pos[v + 1] = cy + oy * r; pos[v + 2] = cz + oz * r;
        nor[v] = ox; nor[v + 1] = oy; nor[v + 2] = oz;
      }
    }
    g.attributes.position.needsUpdate = true;
    g.attributes.normal.needsUpdate = true;
  }
}
