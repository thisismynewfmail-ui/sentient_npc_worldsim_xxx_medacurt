"""The Hollow's harrow-ship, tethers and effects in the browser (web/js/hollow/ufo.js, tether.js, fx.js) and the rope they
hang on (web/js/chain.js), run in Node.js on the browser's own code with a stand-in for the page and the sound card:

  * the collar's chain is exactly what it was: chain.js with no options moves every link to the same place as the
    original code (kept below, as it was before the rope was generalised) over hundreds of steps of a swinging hand -
    taut and slack, a tug, a new length, an end let go and picked up, a teleport, links on the ground - and draws the
    same links and makes the same sounds;
  * every look of the rope builds, follows its ends and frees itself (its own geometry and material, never shared ones):
    links, stretched segments (a place along it in each instance colour), a smooth tube (rings round it; a stiffness
    that keeps it from folding back, round solids it never passes into, a point it is drawn over, a steady pull); a far
    rope stepped every third frame still follows its ends; a still rope sleeps and wakes when an end moves;
  * the ship builds, goes through every state (docked, lift, cruise, seek, hover, beam, descend, landed, unload) and
    frees itself: legs out to land and telescoping to the ground (standing up on them when set down too low), the
    ramp down to unload, the beam from the emitter to the ground under the person it lifts, the plates left out far
    away, drawn nearer inside the far plane past 1100 m, a hum for each of the nearest three ships; its lights never
    strobe (every light within 0.56..1 of its brightness, at most 0.25 a frame);
  * the tethers come and go with the snapshots: a tow tether for every lead (none for someone on a collar's chain:
    game.js draws that), two feed tubes on a harvest frame, two crown cables to a loom and one to a dynamo's axle, ten
    contact filaments resting on the hair on a memory loom (never a needle: audit D4) - hidden out of range and freed a
    few seconds later, freed when the snapshot drops them;
  * crown cables run to the socket a kind declares (KIND.crown through the hub: CLIENT 11.4's stair and galley, here
    as kinds of the test's own): one cable from the crown to a socket that follows her stall along the rail, or her
    bench along the keel; a crowned woman whose device has no socket gets none; the v1 loom's and dynamo's sockets are
    where they always were; a woman the crowd draws far off (her model hidden) has her ropes hidden with it;
  * every effect runs without an error with and without a sound card (the fake card refuses what a browser refuses),
    and ends; a flash and the lash's arc never change by more than 0.25 a frame;
  * the factory's effects (CLIENT 8.2, integration 3.5; plan WP-26): every kind - the generic ones fx.js draws (a vented
    line's vapour by what it carried, a jam's dust and grinding sparks, a husk cracking off a grown device, an
    overload's sparks and smoke with no flash, a flask's glint) and the device-bound ones it only sounds (arc, peal,
    haze, startle, bobbin, heart, strike, scream, seen, missing), a capsule's rush and irises at the stations it
    finds by id, a noisy hold's whine - with junk fields (no pos, NaN, strings, unknown k and what, a sequence of junk)
    runs without an error, with and without a sound card, and ends; each is heard (a sound helper called for it); none
    draws a flash, and their rings change by at most 0.25 a frame; an effect on a deck the hub hides is heard, quieter,
    and not drawn;
  * every sound helper of CLIENT 8.3 (and the hold's whine, the breath's graph) exists, plays with a sound card and is
    silent without one; the landmark and deck gains are the formulas of 8.1 and 8.4.

    python tests/test_hollow_ufo_client.py
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


# web/js/chain.js as it was before the rope was generalised (the collar's chain): the reference for the run below
ORIG_CHAIN = r"""// The NPC Collar's chain: simulated, not animated.
//
// A Verlet chain of short rigid links between two pinned ends - the player's hand and the ring on the collar.  Each
// frame is split into small substeps (stable at any frame rate).  In each substep the free links move under gravity
// with a little drag, the length constraints are relaxed many times in alternating sweeps (one-sided: a chain can
// bunch up and pile on the ground, but never stretch), and every link is pushed out of the blocks of the world with
// friction where it rests on them - so the chain sags, swings with the hand that holds it, whips straight and taut
// when the person on it is pulled or pulls back, drags along the ground and drapes over a ledge or a fence.  It is
// drawn as interlocking oval steel links (one instanced mesh), each turned a quarter turn from the last, and it
// rattles: a clink when it snaps taut, a soft rattle as it moves.
import * as THREE from 'three';
import { blockBoxes } from './physics.js';

const GRAV = 9.81;
const R = 0.022;                  // collision radius of a link

export class Chain {
  constructor(scene, world, length = 4.2, segments = 34, audio = null) {
    this.scene = scene;
    this.world = world;
    this.audio = audio;
    this.n = segments;
    this.L = length;
    this.seg = length / segments;
    const m = segments + 1;
    this.p = new Float32Array(m * 3);
    this.q = new Float32Array(m * 3);
    this.ground = new Uint8Array(m);
    this.ready = false;
    this.tension = 0;
    this.taut = false;
    this.prevA = new THREE.Vector3();
    this.prevB = new THREE.Vector3();
    // links: an oval steel ring, a quarter turn from the next
    const g = new THREE.TorusGeometry(0.026, 0.0068, 6, 14);
    g.scale(1, 1.75, 1);
    const mat = new THREE.MeshPhongMaterial({ color: 0x7b8088, specular: 0xe6e9f0, shininess: 70, emissive: 0x16181c });
    this.mesh = new THREE.InstancedMesh(g, mat, segments);
    this.mesh.frustumCulled = false;
    this.mesh.castShadow = false;
    this.mesh.name = 'collar-chain';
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
  }

  dispose() {
    this.scene.remove(this.mesh);
    this.mesh.geometry.dispose();
    this.mesh.material.dispose();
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
  }

  // a: the hand (world) - or null: nobody holds it, its end trails free - and b: the collar ring (world)
  update(dt, a, b) {
    const free = !a;
    if (free) a = this._freeEnd || (this._freeEnd = new THREE.Vector3());
    if (free) a.set(this.p[0], this.p[1], this.p[2]);
    if (!this.ready || this.free !== free) { this.free = free; this.reset(free && !this.ready ? null : a, b); if (free) a.set(this.p[0], this.p[1], this.p[2]); }
    dt = Math.min(dt, 1 / 20);
    // a teleport (or the person shoved far): start again rather than snap the simulation
    if (this.prevB.distanceTo(b) > 3 || (!free && this.prevA.distanceTo(a) > 3)) { this.reset(free ? null : a, b); if (free) a.set(this.p[0], this.p[1], this.p[2]); }
    const sub = Math.max(2, Math.min(8, Math.ceil(dt / (1 / 240))));
    const h = dt / sub;
    const n = this.n, p = this.p, q = this.q;
    const drag = Math.pow(0.9, h * 10);          // air and link friction
    const gy = -GRAV * h * h;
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
      }
      // pin the ends (the hand only if someone holds it)
      if (!free) { p[0] = ax; p[1] = ay; p[2] = az; }
      const e = n * 3;
      p[e] = bx; p[e + 1] = by; p[e + 2] = bz;
      // the links: never longer than a link (but free to bunch up), relaxed in alternating sweeps
      const seg = this.seg;
      for (let it = 0; it < 14; it++) {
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
      }
      // the world: out of blocks, resting on top of them
      for (let i = free ? 0 : 1; i < n; i++) this._collide(i);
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

  _collide(i) {
    const p = this.p, q = this.q, k = i * 3;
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
    const p = this.p, n = this.n;
    const d = this._d, c = this._c, m = this._m;
    for (let i = 0; i < n; i++) {
      const k0 = i * 3, k1 = k0 + 3;
      d.set(p[k1] - p[k0], p[k1 + 1] - p[k0 + 1], p[k1 + 2] - p[k0 + 2]);
      const len = d.length();
      c.set((p[k0] + p[k1]) * 0.5, (p[k0 + 1] + p[k1 + 1]) * 0.5, (p[k0 + 2] + p[k1 + 2]) * 0.5);
      if (len < 1e-5) d.set(0, 1, 0); else d.multiplyScalar(1 / len);
      if (d.y < 0) d.multiplyScalar(-1);          // a ring looks the same either way up: keep clear of the flip
      this._qa.setFromUnitVectors(this._Y, d);
      if (i & 1) this._qa.multiply(this._twist); // each link a quarter turn from the last: interlocking
      // a bunched-up stretch: the links lie a little shorter along the chain
      const sy = Math.max(0.55, Math.min(1.0, len / this.seg));
      this._s.set(1, sy, 1);
      m.compose(c, this._qa, this._s);
      this.mesh.setMatrixAt(i, m);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}
"""

RUN_JS = r"""
globalThis.window = { innerWidth: 1280, innerHeight: 720, addEventListener() {}, removeEventListener() {} };
const fails = [];
const _warn = console.warn, _err = console.error;
console.warn = (...a) => { fails.push(a.map((x) => String(x && x.stack || x)).join(' ')); };
console.error = console.warn;
let NOW = 1000;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
const timers = [];
globalThis.setTimeout = (fn, ms) => { const t = { fn, at: NOW + (ms || 0) / 1000, live: true }; timers.push(t); return t; };
globalThis.clearTimeout = (t) => { if (t) t.live = false; };
function tick(dt) { NOW += dt; for (const t of timers) if (t.live && t.at <= NOW) { t.live = false; t.fn(); } }
const THREE = await import('three');
const shapes = await import('./js/shapes.js');
shapes.setup([{ name: 'air', shape: 'air' }, { name: 'stone', shape: 'cube', solid: true, opaque: true }, { name: 'slab', shape: 'slab', solid: true },
  { name: 'fence', shape: 'fence', solid: true }]);
const G = 60;
const world = { get(x, y, z) { if (y < G) return 1; if (x === 2 && z === 0 && y < G + 2) return 1; if (x === -2 && z === 1 && y === G) return 2;
  if ((x === 0 || x === 1) && z === 3 && y === G) return 3; return 0; }, getMeta() { return 0; }, getTile() { return null; } };
function seeded(seed) { let s = seed >>> 0; return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; }; }
const out = {};
const fin = (arr) => Array.prototype.every.call(arr, Number.isFinite);

// ================================================================== the collar's chain: exactly as before
try {
  const run = async (path) => {
    const mod = await import(path);
    Math.random = seeded(7);
    const scene = new THREE.Scene();
    const log = [];
    const c = new mod.Chain(scene, world, 4.2, 34, { chain: (l, t) => log.push([l, t]) });
    const a = new THREE.Vector3(), b = new THREE.Vector3();
    const snaps = [];
    for (let i = 0; i < 420; i++) {
      const t = i / 60;
      const dt = [1 / 60, 1 / 30, 1 / 144, 1 / 20, 0.1][i % 5];
      a.set(Math.cos(t * 1.3) * 2.5, G + 1.2 + Math.sin(t * 2.1) * 0.5, Math.sin(t * 0.7) * 2);
      b.set(Math.sin(t) * 0.5 + (i > 250 ? 1.5 : 0), G + 1.4, 0.5 + Math.cos(t * 0.9));
      if (i === 120 || i === 330) c.tug();
      if (i === 160) c.setLength(3.2);
      if (i >= 300) b.x += 5;
      if (i >= 360) a.set(b.x + 6, G + 1.5, b.z);
      c.update(dt, i >= 200 && i < 240 ? null : a, b);
      if (i % 7 === 0) snaps.push([Array.from(c.p), Array.from(c.q), Array.from(c.mesh.instanceMatrix.array), c.tension, c.taut, Array.from(c.ground)]);
    }
    let disposed = 0;
    c.mesh.geometry.addEventListener('dispose', () => disposed++);
    c.mesh.material.addEventListener('dispose', () => disposed++);
    const name = c.mesh.name, count = c.mesh.count;
    c.dispose();
    return { snaps, log, name, count, disposed, left: scene.children.length };
  };
  const A = await run('./js/chain_orig.js'), B = await run('./js/chain.js');
  const sa = JSON.stringify(A), sb = JSON.stringify(B);
  let diff = -1;
  for (let i = 0; i < Math.min(sa.length, sb.length); i++) if (sa[i] !== sb[i]) { diff = i; break; }
  out.chain = { same: sa === sb, diff, at: diff >= 0 ? sb.slice(Math.max(0, diff - 80), diff + 40) : null, sounds: A.log.length, taut: A.log.filter((x) => x[1]).length,
    ground: A.snaps.some((s) => s[5].some(Boolean)), steps: A.snaps.length, disposed: B.disposed, left: B.left };
} catch (e) { out.chainError = String(e && e.stack || e); }

// ================================================================== every look of the rope
try {
  const { Chain } = await import('./js/chain.js');
  const scene = new THREE.Scene();
  const sharedGeo = new THREE.CylinderGeometry(0.01, 0.01, 1, 5, 1), sharedMat = new THREE.MeshBasicMaterial();
  let sharedFreed = 0;
  sharedGeo.addEventListener('dispose', () => sharedFreed++);
  sharedMat.addEventListener('dispose', () => sharedFreed++);
  const res = {};
  const sphere = { a: new THREE.Vector3(0.6, G + 2.2, 0.1), b: null, r: 0.25 };
  const looks = {
    links: {}, segments: { look: 'segments', geo: sharedGeo, mat: sharedMat, flow: true }, segOwn: { look: 'segments', gravity: 3, drag: 0.8, iters: 8 },
    tube: { look: 'tube', thick: 0.03, sides: 7, collide: false, bend: 0.8 }, solid: { look: 'tube', collide: false, bend: 0.7 },
    via: { look: 'tube', collide: false }, far: { look: 'segments', stepEvery: 3 }, sleepy: { look: 'tube', sleep: true, collide: false, drag: 0.3 } };
  for (const [name, opts] of Object.entries(looks)) {
    const c = new Chain(scene, world, 2.0, 14, null, opts);
    if (name === 'solid') c.solids = [sphere];
    if (name === 'via') { c.via = { i: 8, at: new THREE.Vector3(0.5, G + 2.1, 0.4), k: 0.5 }; c.pull = { x: 0, y: 0, z: 1.5 }; }
    const a = new THREE.Vector3(0, G + 3, 0), b = new THREE.Vector3(1.2, G + 2, 0.3);
    let ok = true, endErr = 0, minBend = 1e9, inSolid = 0, sleptAt = -1, woke = false, viaD = 1e9;
    for (let i = 0; i < 400; i++) {
      const still = name === 'sleepy' && i >= 60 && i < 330;
      if (!still) b.x = 1.2 + Math.sin(i / 20) * 0.3;
      c.update(1 / 60, a, b);
      if (name === 'sleepy') { if (c.asleep && sleptAt < 0) sleptAt = i; if (sleptAt >= 0 && i >= 331 && !c.asleep) woke = true; }
      if (!fin(c.p)) ok = false;
      if (c.look === 'tube' && !fin(c.mesh.geometry.attributes.position.array)) ok = false;
      const e = c.n * 3;
      endErr = Math.max(endErr, Math.hypot(c.p[0] - a.x, c.p[1] - a.y, c.p[2] - a.z), Math.hypot(c.p[e] - b.x, c.p[e + 1] - b.y, c.p[e + 2] - b.z));
      if (i > 200) {
        for (let k = 0; k + 2 <= c.n; k++) minBend = Math.min(minBend, Math.hypot(c.p[k * 3 + 6] - c.p[k * 3], c.p[k * 3 + 7] - c.p[k * 3 + 1], c.p[k * 3 + 8] - c.p[k * 3 + 2]));
        if (name === 'solid') for (let k = 1; k < c.n; k++) if (Math.hypot(c.p[k * 3] - sphere.a.x, c.p[k * 3 + 1] - sphere.a.y, c.p[k * 3 + 2] - sphere.a.z) < sphere.r - 1e-3) inSolid++;
        if (name === 'via') viaD = Math.max(viaD === 1e9 ? 0 : viaD, Math.hypot(c.p[24] - c.via.at.x, c.p[25] - c.via.at.y, c.p[26] - c.via.at.z));
      }
    }
    const meshName = c.mesh.name;
    let freed = 0;
    c.mesh.geometry.addEventListener('dispose', () => freed++);
    c.mesh.material.addEventListener('dispose', () => freed++);
    c.dispose();
    res[name] = { ok, endErr, minBend, seg2: 2 * c.seg, inSolid, sleptAt, woke, viaD, freed, ic: !!c.mesh.instanceColor, meshName, inst: !!c.mesh.isInstancedMesh,
      u0: c.mesh.instanceColor ? c.mesh.instanceColor.array[0] : null };
  }
  res.left = scene.children.length;
  res.sharedFreed = sharedFreed;
  out.looks = res;
} catch (e) { out.looksError = String(e && e.stack || e); }

// ================================================================== a sound card that refuses what a browser refuses
function fakeAudioCtx() {
  const made = { osc: 0, started: 0, stopped: 0, nodes: 0 };
  const bad = (v) => { if (!Number.isFinite(v)) throw new TypeError('non-finite audio value'); };
  const param = (v = 0) => ({ _v: v, get value() { return this._v; }, set value(x) { bad(x); this._v = x; },
    setValueAtTime(x, t) { bad(x); bad(t); return this; }, linearRampToValueAtTime(x, t) { bad(x); bad(t); return this; },
    exponentialRampToValueAtTime(x, t) { bad(x); bad(t); if (x <= 0) throw new RangeError('exponential ramp to ' + x); return this; },
    setTargetAtTime(x, t, c) { bad(x); bad(t); bad(c); return this; }, cancelScheduledValues() { return this; } });
  const node = (extra) => { made.nodes++; return Object.assign({ connect() {}, disconnect() {} }, extra); };
  const ctx = { currentTime: 0, sampleRate: 44100, state: 'running', made,
    createGain: () => node({ gain: param(1) }),
    createOscillator: () => { made.osc++; return node({ type: 'sine', frequency: param(440), detune: param(0), start(t = 0) { bad(t); made.started++; }, stop(t = 0) { bad(t); made.stopped++; } }); },
    createBiquadFilter: () => node({ type: 'lowpass', frequency: param(350), Q: param(1), gain: param(0) }),
    createBufferSource: () => node({ buffer: null, loop: false, playbackRate: param(1), start(t = 0, o = 0) { bad(t); bad(o); }, stop(t = 0) { bad(t); } }),
    createBuffer: (c, n, r) => ({ getChannelData: () => new Float32Array(n) }), resume() {} };
  return ctx;
}
const { Audio } = await import('./js/audio.js');
function audio(on) {
  const au = new Audio({});
  if (on) { au.ctx = fakeAudioCtx(); au.master = au.ctx.createGain(); au.noise = au.ctx.createBuffer(1, 10, 44100); }
  return au;
}

// a person as person.js builds one (the joints in skin pixels under a root scaled to metres), no skin needed
function mockPerson(id, x, y, z, yaw, snap, scene) {
  const B = { chestW: 7.55, chestD: 3.8, chestH: 6, waistH: 2, hipsH: 4, armW: 3, armD: 4, upperArm: 6, lowerArm: 6, legLen: 12, thighLen: 6, shinLen: 6, legX: 1.9, head: 8, total: 32 };
  const s = 1.7 / 32, group = new THREE.Group(), j = {};
  const J = (n, p, a, b, c) => { const o = new THREE.Object3D(); o.name = n; o.position.set(a, b, c); p.add(o); j[n] = o; return o; };
  const root = J('root', group, 0, 0, 0); root.scale.setScalar(s);
  J('hips', root, 0, B.legLen, 0); J('spine', j.hips, 0, B.hipsH, 0); J('chest', j.spine, 0, B.waistH, 0); J('neck', j.chest, 0, B.chestH, 0); J('head', j.neck, 0, 0, 0);
  for (const sd of ['L', 'R']) {
    const sx = sd === 'L' ? -1 : 1;
    J('shoulder' + sd, j.chest, sx * (B.chestW / 2 + B.armW / 2), B.chestH - 1.5, 0); J('elbow' + sd, j['shoulder' + sd], 0, -(B.upperArm - 1.5), 0);
    J('wrist' + sd, j['elbow' + sd], 0, -B.lowerArm, 0); J('grip' + sd, j['elbow' + sd], 0, -B.lowerArm + 1.3, -0.3);
    J('hip' + sd, j.hips, sx * B.legX, 0, 0); J('knee' + sd, j['hip' + sd], 0, -B.thighLen, 0); J('ankle' + sd, j['knee' + sd], 0, -B.shinLen, 0);
  }
  const model = { group, j, B, s, dims: { H: 1.7 }, lightF: 1, setLight(f) { this.lightF = f; }, collarPoint: null };
  const obj = new THREE.Group(); obj.add(group); obj.position.set(x, y, z); obj.rotation.y = yaw; scene.add(obj);
  return { id, type: 'npc', obj, model, pos: [x, y, z], last: Object.assign({ id, type: 'npc', p: [x, y, z], yaw }, snap), dist: 5 };
}
function mockGame(on) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(70, 1.6, 0.05, 1200);
  camera.position.set(4, G + 2, 6); camera.lookAt(0, G + 1, 0); camera.updateMatrixWorld();
  const ents = { map: new Map() };
  return { scene, camera, world, entities: ents, audio: audio(on), admin: null, env: { daylight: 1 } };
}
const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
// CLIENT 8.3's helpers (and a noisy hold's whine, the breath's graph)
const HELPERS = ['hollowBeat', 'hollowBreath', 'hollowPeal', 'hollowRatchet', 'hollowArc', 'hollowWhoosh', 'hollowIris', 'hollowGulp', 'hollowDrum', 'hollowHiss',
  'hollowChime', 'hollowCrackle', 'hollowShriek', 'hollowGlass', 'hollowGrind', 'hollowExhale', 'hollowBell', 'hollowSink', 'hollowGasp', 'hollowCreak', 'hollowWhine'];

// ================================================================== the ship
try {
  const { UfoView } = await import('./js/hollow/ufo.js');
  const res = {};
  for (const on of [false, true]) {
    const g = mockGame(on), hub = {};
    const view = new UfoView(g, hub);
    hub.ufos = view;
    const obj = new THREE.Group(); g.scene.add(obj);
    const m = view.makeModel({ id: 'u1', type: 'ufo', p: [0, G + 40, 0], yaw: 0, st: 'cruise', beam: 0, bt: null, lights: 1 });
    obj.add(m.group);
    const her = mockPerson('c1', 0, G, 0, 0, { hold: { k: 'beam' } }, g.scene);
    g.entities.map.set('c1', her);
    const freedMats = [], mats = new Set(), geos = new Set();
    m.group.traverse((o) => { if (o.material) mats.add(o.material); if (o.geometry) geos.add(o.geometry); });
    for (const mt of mats) mt.addEventListener('dispose', () => freedMats.push(mt));
    let geoFreed = 0;
    for (const ge of geos) ge.addEventListener('dispose', () => geoFreed++);
    const seen = {};
    let bad = 0, maxDL = 0, lo = 9, hi = 0;
    let prevG = null;
    const states = [['docked', G + 2.45], ['lift', G + 8], ['cruise', G + 40], ['seek', G + 30], ['hover', G + 14], ['beam', G + 14], ['descend', G + 6], ['landed', G + 1.2], ['unload', G + 2.45], ['cruise', G + 40]];
    for (const [st, y] of states) {
      for (let i = 0; i < 150; i++) {
        tick(1 / 60);
        obj.position.set(st === 'cruise' ? i * 0.23 : 0, y, 0);
        if (st === 'beam') her.pos[1] = G + i * 0.02;
        her.obj.position.set(her.pos[0], her.pos[1], her.pos[2]);
        m.update(1 / 60, { id: 'u1', type: 'ufo', p: [0, y, 0], yaw: 0.3, st, beam: st === 'beam' ? Math.min(1, i / 40) : 0, bt: st === 'beam' ? 'c1' : null, lights: 1 });
        g.scene.updateMatrixWorld(true);
        view.update(1 / 60, g.camera);
        // the lights: each within 0.56..1 of the snapshot's brightness, never more than 0.25 a frame
        const ic = m.lights.instanceColor.array;
        const gs = [];
        for (let k = 0; k < 16; k++) gs.push(ic[k * 3 + 1]);
        if (prevG) for (let k = 0; k < 16; k++) maxDL = Math.max(maxDL, Math.abs(gs[k] - prevG[k]));
        if (m.lightsK > 0.999) for (const v of gs) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
        prevG = gs;
      }
      g.scene.updateMatrixWorld(true);
      m.group.traverse((o) => { if (!fin(o.matrixWorld.elements)) bad++; });
      const wp = new THREE.Vector3();
      const feet = m.legs.map((L) => { L.foot.getWorldPosition(wp); return wp.y; });
      seen[st] = { legs: +m.legsK.toFixed(2), legsShown: m.legs.every((L) => L.root.visible), ramp: m.ramp.visible, beam: m.beamGrp.visible,
        cone: +m.cone.scale.y.toFixed(2), lift: +m.lift.toFixed(2), feet: +Math.min(...feet).toFixed(2), maxFeet: +Math.max(...feet).toFixed(2), herLight: her.model.lightF };
    }
    // far off: the plates left out; past the far plane: drawn nearer, smaller
    obj.position.set(0, G + 60, -300); m.update(1 / 60, { st: 'cruise', beam: 0, lights: 1 }); view.update(1 / 60, g.camera);
    const far300 = { detail: m.detail.visible, scale: m.group.scale.x };
    obj.position.set(0, G + 60, -1500); m.update(1 / 60, { st: 'cruise', beam: 0, lights: 1 }); view.update(1 / 60, g.camera);
    g.scene.updateMatrixWorld(true);
    const wp = new THREE.Vector3(); m.group.getWorldPosition(wp);
    const far1500 = { scale: +m.group.scale.x.toFixed(3), drawnAt: +wp.distanceTo(g.camera.position).toFixed(1) };
    obj.position.set(0, G + 20, 0); m.update(1 / 60, { st: 'hover', beam: 0, lights: 1 }); view.update(1 / 60, g.camera);
    const back = { scale: m.group.scale.x, detail: m.detail.visible };
    // a second and third and fourth ship: hums for the nearest three only
    const more = [1, 2, 3].map((k) => { const o = new THREE.Group(); g.scene.add(o); o.position.set(k * 20, G + 20, 0); const s = view.makeModel({ id: 'u' + (k + 1), st: 'hover' }); o.add(s.group); return s; });
    for (let i = 0; i < 5; i++) { tick(1 / 60); for (const s of [m, ...more]) s.update(1 / 60, { st: 'hover', beam: 0, lights: 1 }); g.scene.updateMatrixWorld(true); view.update(1 / 60, g.camera); }
    const hums = view.hums.size;
    view.onFx({ kind: 'hollow_beam', ufo: 'u1', on: 1 });
    view.onFx({ kind: 'hollow_land', ufo: 'u1', pos: [0, G, 0] });
    const flare = m.flare, bumpT = m.bumpT;
    const nMats = mats.size;
    m.dispose();
    const afterModel = { freedMats: freedMats.length, nMats, inParent: !!m.group.parent, models: view.models.size };
    view.dispose();
    for (let i = 0; i < 60; i++) tick(0.05);
    res[on ? 'sound' : 'quiet'] = { seen, bad, maxDL, lo, hi, far300, far1500, back, hums, flare, bumpT, afterModel, geoFreed, geos: geos.size, models: view.models.size,
      humsAfter: view.hums.size, osc: on ? g.audio.ctx.made.osc : 0, started: on ? g.audio.ctx.made.started : 0, stopped: on ? g.audio.ctx.made.stopped : 0 };
  }
  out.ship = res;
} catch (e) { out.shipError = String(e && e.stack || e); }

// ================================================================== the tethers
try {
  const { Tethers } = await import('./js/hollow/tether.js');
  // the hub tells the ropes the crown sockets of kinds it knows (KIND.crown): a stair whose socket hangs over each stall
  // (it follows her along the rail: local x) and a galley whose socket sits on the keel by her bench (local z)
  const SOCK = { stepmill: { at: [0, 2.1, -0.6], follow: 'x', n: 1, slack: 1.08 }, galley: { at: [0, 0.9, 0], follow: 'z', n: 1, slack: 1.08 } };
  const g = mockGame(true), hub = { crownOf: (h) => (h && Object.prototype.hasOwnProperty.call(SOCK, h.k) ? SOCK[h.k] : null) };
  const T = new Tethers(g, hub);
  const E = g.entities.map;
  const add = (e) => { E.set(e.id, e); return e; };
  const alien = add(mockPerson('a1', 0, G, 0, -Math.PI / 2, { al: 1 }, g.scene));
  const led = add(mockPerson('c1', 2.5, G, 0.2, -Math.PI / 2, { lead: ['a1', 3, 0] }, g.scene));
  const slung = add(mockPerson('c2', -2.5, G + 0.5, 0, Math.PI / 2, { lead: ['a1', 3, 1], hold: { k: 'sling' } }, g.scene));
  const collared = add(mockPerson('c3', 4, G, 3, 0, { lead: ['a1', 3, 0], collar: 1 }, g.scene));
  const loose = add(mockPerson('c4', 6, G, -3, 0, { lead: ['nobody', 3, 0] }, g.scene));
  const frame = add(mockPerson('c5', 0.5, G + 0.0625, 8.5, Math.PI, { hold: { k: 'frame', at: [0, G, 8], f: 2 } }, g.scene));
  const loom = add(mockPerson('c6', 4.5, G + 0.625, 8.5, Math.PI, { crown: [1, 0.5], hold: { k: 'loom', at: [4, G, 8], f: 2 } }, g.scene));
  const wheel = add(mockPerson('c7', 8.5, G, 8.5, 0, { crown: [1, 0], hold: { k: 'wheel', at: [8, G + 3, 8], f: 0 } }, g.scene));
  const memo = add(mockPerson('c8', -4.5, G + 0.2, 8.5, Math.PI, { hold: { k: 'memory', at: [-5, G, 8], f: 2 } }, g.scene));
  const noCrown = add(mockPerson('c9', 12.5, G + 0.625, 8.5, Math.PI, { hold: { k: 'loom', at: [12, G, 8], f: 2 } }, g.scene));
  // the stair (anchor at x 16, facing +x: f 1) - she climbs in the stall 2 m along it; the galley (anchor 20, facing -z) -
  // she rows on the bench 1.5 m aft; a crowned woman in a kind with no socket (no cable)
  const stair = add(mockPerson('c10', 16.5, G, 10.5, -Math.PI / 2, { crown: [1, 0], hold: { k: 'stepmill', at: [16, G, 8], f: 1 } }, g.scene));
  const rower = add(mockPerson('c11', 20.5, G + 0.46, 9.5, 0, { crown: [1, 0], hold: { k: 'galley', at: [20, G, 8], f: 0 } }, g.scene));
  const noSock = add(mockPerson('c12', 24.5, G, 8.5, 0, { crown: [1, 0], hold: { k: 'zzunknown', at: [24, G, 8], f: 0 } }, g.scene));
  const frameLate = { k: 'frame', at: [0, G, 8], f: 2 };
  const names = () => { const n = {}; T.group.traverse((o) => { if (o.name && o !== T.group) n[o.name] = (n[o.name] || 0) + (o.visible ? 1 : 0); }); return n; };
  let bad = 0;
  const step = (n) => { for (let i = 0; i < n; i++) { tick(1 / 60); alien.pos[2] = Math.sin(NOW) * 0.2; for (const e of E.values()) { e.obj.position.set(...e.pos); e.dist = Math.hypot(e.pos[0] - g.camera.position.x, e.pos[2] - g.camera.position.z); } g.scene.updateMatrixWorld(true); T.update(1 / 60, g.camera); } };
  step(90);
  const first = { keys: [...T.items.keys()].sort(), names: names() };
  // where the new kinds' cables end: the socket (the rope's first end) against the declared one, her crown (its last end)
  const ends = (id) => { const it = T.items.get(id + ':crown'); if (!it || !it.chains.length) return null; const c = it.chains[0].p, n = c.length;
    const c2 = it.chains[1] ? it.chains[1].p : null;
    return { n: it.chains.length, sock: it.sock, a: [c[0], c[1], c[2]], b: [c[n - 3], c[n - 2], c[n - 1]], a2: c2 ? [c2[0], c2[1], c2[2]] : null }; };
  // the v1 sockets kept by the refactor (CROWN_V1): the loom's two cables from the desk's socket 1 m along its facing, 0.95 m
  // up, 5 cm either side; the dynamo's one cable up to the axle 0.5 m over its anchor, at her place along it
  const crowns = { stair: ends('c10'), rower: ends('c11'), loom: ends('c6'), wheel: ends('c7') };
  // drawn by the crowd far off (her model hidden for it: e._crowd), her ropes hide with her model; her model back, they are back
  E.get('c5')._crowd = true; E.get('c6')._crowd = true;
  step(2);
  const crowdHid = names();
  E.get('c5')._crowd = false; E.get('c6')._crowd = false;
  step(2);
  const crowdBack = names();
  for (const it of T.items.values()) for (const c of it.chains) if (!fin(c.p)) bad++;
  T.onFx({ kind: 'hollow_pulse', id: 'c6' });
  const flash = T.items.get('c6:crown') ? T.items.get('c6:crown').flash : null;
  T.onFx({ kind: 'hollow_stun', id: 'c1', by: 'a1' });
  // the snapshots change: her lead is taken off, the frame's captive freed, the memory loom's out of range
  delete led.last.lead;
  delete frame.last.hold;
  memo.pos[0] = 60; memo.obj.position.x = 60;
  step(10);
  const later = { keys: [...T.items.keys()].sort(), names: names() };
  step(200);
  const gone = { keys: [...T.items.keys()].sort() };
  frame.last.hold = frameLate;
  step(5);
  const back = [...T.items.keys()].includes('c5:feed');
  const groupKids = T.group.children.length;
  T.dispose();
  out.tethers = { first, flash, later, gone, back, bad, groupKids, after: T.group.children.length, inScene: !!T.group.parent, items: T.items.size, crowns, G,
    crowdHid, crowdBack };
} catch (e) { out.tethersError = String(e && e.stack || e); }

// ================================================================== every effect, with and without sound
// the factory's effects (CLIENT 8.2, integration 3.5) at a place near the camera, and their junk
const FACTORY_FX = (G) => [
  { kind: 'hollow_vent', pos: [0.4, G + 1, 0], k: 'sap' }, { kind: 'hollow_vent', pos: [0.4, G + 1, 0], k: 'pneuma' }, { kind: 'hollow_vent', pos: [0.4, G + 1, 0], k: 'heat' },
  { kind: 'hollow_vent', pos: [0.4, G + 1, 0], k: 'air' }, { kind: 'hollow_jam', pos: [0, G + 0.5, 1] }, { kind: 'hollow_grow', pos: [1, G, 1], kind2: 'lung' },
  { kind: 'hollow_overload', pos: [0, G + 1, 0.5] }, { kind: 'hollow_flask', pos: [0, G + 1, 0], k: 'haem' }, { kind: 'hollow_flask', pos: [0, G + 1, 0], k: 'serum' },
  { kind: 'hollow_missing', pos: [0, G + 1.4, 0] }, { kind: 'hollow_hold_noise', pos: [0, G + 1, 0], a: 'ov_push', noise: 0.9 }, { kind: 'hollow_hold_noise', pos: [0, G + 1, 0], a: 'prise', noise: 0.4 },
  { kind: 'hollow_arc', pos: [0, G + 2, 0] }, { kind: 'hollow_peal', pos: [0, G + 3, 0], seq: [0, 3, 5, 7], pat: 'fold' }, { kind: 'hollow_haze', pos: [0, G + 2, 0], on: 1 },
  { kind: 'hollow_haze', pos: [0, G + 2, 0], on: 0 }, { kind: 'hollow_startle', pos: [0, G + 1, 0], slot: 2 }, { kind: 'hollow_bobbin', pos: [0, G + 1, 0] },
  { kind: 'hollow_heart', pos: [0, G + 2, 0], what: 'stop' }, { kind: 'hollow_heart', pos: [0, G + 2, 0], what: 'shock' }, { kind: 'hollow_heart', pos: [0, G + 2, 0], what: 'restart' },
  { kind: 'hollow_heart', pos: [0, G + 2, 0], what: 'handover' }, { kind: 'hollow_strike', pos: [0, G + 2, 0] }, { kind: 'hollow_scream', pos: [0, G + 1, 0], deck: 2 },
  { kind: 'hollow_seen', pos: [0, G + 1.5, 0] }, { kind: 'hollow_capsule', id: 'cap1', from: 'st1', to: 'st2', dur: 9, cargo: 'goods', nid: null },
  { kind: 'hollow_capsule', id: 'cap1', from: null, to: 'st2', dur: 6, cargo: 'goods', nid: 'c1' }];
const FACTORY_JUNK = (G) => [
  { kind: 'hollow_vent' }, { kind: 'hollow_vent', pos: [NaN, G, 0], k: 7 }, { kind: 'hollow_vent', pos: [0, G + 1, 0], k: 'nonsense' }, { kind: 'hollow_jam', pos: 'here' },
  { kind: 'hollow_grow', pos: [0, G, 0], kind2: null }, { kind: 'hollow_grow', pos: [1e9, 0, 0] }, { kind: 'hollow_overload', pos: [0, null, 0] }, { kind: 'hollow_flask', pos: [0, G + 1, 0], k: { x: 1 } },
  { kind: 'hollow_hold_noise', pos: [0, G + 1, 0], noise: 'loud' }, { kind: 'hollow_hold_noise', pos: [0, G + 1, 0], a: null, noise: NaN }, { kind: 'hollow_peal', pos: [0, G + 3, 0], seq: 'abc' },
  { kind: 'hollow_peal', pos: [0, G + 3, 0], seq: [NaN, null, 'x', 1e9, -1e9, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13] }, { kind: 'hollow_heart', pos: [0, G + 2, 0], what: 7 },
  { kind: 'hollow_capsule', id: null, from: 3, to: {}, dur: 'soon' }, { kind: 'hollow_capsule', from: 'nowhere', to: 'nowhere', dur: NaN }, { kind: 'hollow_capsule' },
  { kind: 'hollow_missing', pos: [0, G, -900] }, { kind: 'hollow_scream', pos: [0, G + 1, -300], deck: 'x' }, { kind: 'hollow_arc', pos: null }];
try {
  const { HollowFx } = await import('./js/hollow/fx.js');
  const res = {};
  for (const on of [false, true]) {
    const g = mockGame(on);
    // the hub's device records (a capsule's two stations, by id) - the manager's devs map, its records' id and middle
    const devs = new Map([['10,60,0', { id: 'st1', pos: [10, G, 0], mid: new THREE.Vector3(10.5, G + 0.5, 0.5), kind: 'throatway', st: {} }],
      ['-6,60,4', { id: 'st2', pos: [-6, G, 4], mid: new THREE.Vector3(-5.5, G + 0.5, 4.5), kind: 'throatway', st: {} }]]);
    const hub = { devices: { devs } };
    const F = new HollowFx(g, hub);
    const E = g.entities.map;
    E.set('c1', mockPerson('c1', 0, G, 0, 0, { crown: [1, 1] }, g.scene));
    E.set('a1', mockPerson('a1', 0.9, G, -0.6, -2, { al: 1 }, g.scene));
    g.scene.updateMatrixWorld(true);
    const kinds = [
      { kind: 'hollow_strip', id: 'c1', pos: [0, G, 0] }, { kind: 'hollow_shed', id: 'a1', pos: [0.9, G, -0.6] }, { kind: 'hollow_mask', id: 'a1' },
      { kind: 'hollow_gem', pos: [0, G + 1, 0], k: 'gem:emerald' }, { kind: 'hollow_gem', pos: [0, G + 1, 0], k: null }, { kind: 'hollow_beam', ufo: 'u1', id: 'c1', on: 1 },
      { kind: 'hollow_beam', ufo: 'u1', id: 'c1', on: 0 }, { kind: 'hollow_stun', id: 'c1', by: 'a1' }, { kind: 'hollow_stun', id: 'c1', by: 'nobody' },
      { kind: 'hollow_mark', id: 'c1' }, { kind: 'hollow_chord', pos: [0, G, 0], n: 4, broken: 0 }, { kind: 'hollow_chord', pos: [0, G, 0], n: 2, broken: 1 },
      { kind: 'hollow_screech', id: 'a1', pos: [0.9, G, -0.6] }, { kind: 'hollow_crack', pos: [0, G + 1, 0] }, { kind: 'hollow_pulse', id: 'c1' },
      { kind: 'hollow_land', ufo: 'u1', pos: [0, G, 0] }, { kind: 'hollow_land', ufo: 'nope' }, { kind: 'hollow_strip', id: 'gone' }, { kind: 'hollow_mark', id: 'gone' },
      { kind: 'hollow_gem', pos: [0, G + 1, -400], k: 'ruby' }, { kind: 'hollow_nonsense' }, { kind: 7 }, null,
      // the factory's (plan WP-26), each also with junk fields
      ...FACTORY_FX(G), ...FACTORY_JUNK(G)];
    const before = fails.length;
    // every factory effect heard: a sound helper called for each (counted on the card, spied by name)
    const heard = {};
    if (on) for (const h of Object.getOwnPropertyNames(Audio.prototype).filter((n) => /^hollow[A-Z]/.test(n))) {
      const f = g.audio[h]; g.audio[h] = function (...a) { heard[h] = (heard[h] || 0) + 1; return f.apply(this, a); };
    }
    const heardBy = {};
    for (const m of kinds) {
      const n0 = Object.values(heard).reduce((a, b) => a + b, 0), f0 = F.fx.length;
      F.onFx(m);
      const flash = F.fx.slice(f0).some((f) => f.kind === 'flash');
      if (m && typeof m.kind === 'string' && FACTORY_FX(G).some((x) => x.kind === m.kind) && m.pos !== undefined || (m && m.kind === 'hollow_capsule')) {
        const k = m.kind;
        heardBy[k] = heardBy[k] || { heard: 0, flash: 0 };
        heardBy[k].heard += Object.values(heard).reduce((a, b) => a + b, 0) - n0;
        if (flash) heardBy[k].flash++;
      }
      for (let i = 0; i < 3; i++) { tick(1 / 60); F.update(1 / 60, g.camera); }
    }
    const running = F.fx.length;
    // the factory's rings and sparks within the light rule: a jam, a husk, an overload at their own pace
    let maxRing = 0;
    { const f0 = F.fx.length;
      F.onFx({ kind: 'hollow_overload', pos: [0, G + 1, 0.5] }); F.onFx({ kind: 'hollow_grow', pos: [1, G, 1] }); F.onFx({ kind: 'hollow_jam', pos: [0, G + 0.5, 1] });
      const mine = F.fx.slice(f0), prev = new Map();
      for (let i = 0; i < 200; i++) {
        tick(1 / 60); F.update(1 / 60, g.camera);
        for (const f of mine) if (f.mat) { maxRing = Math.max(maxRing, Math.abs(f.mat.opacity - (prev.get(f) || 0))); prev.set(f, f.mat.opacity); }
      } }
    // the haze breathes out as it begins, never as it ends (on: 0)
    const all = () => Object.values(heard).reduce((a, b) => a + b, 0), hears = (m) => { const n0 = all(); F.onFx(Object.assign({ pos: [0, G + 2, 0] }, m)); return all() - n0; };
    const haze = [1, 0, false].map((v) => hears({ kind: 'hollow_haze', on: v }));
    // a carillon rings as loud as its player set it (cfg.peal, 0.7 as made), another's or none beside it changes nothing
    const louds = []; { const f = g.audio.hollowPeal; g.audio.hollowPeal = (l) => { louds.push(+l.toFixed(4)); };
      const ring = (cfg, x = 0) => { devs.set('car', { id: 'car', pos: [x, G, 0], kind: 'carillon', st: {}, cfg }); F.onFx({ kind: 'hollow_peal', pos: [0.5, G + 3, 0.5], seq: [0] }); devs.delete('car'); };
      ring(undefined); ring({ peal: 0.7 }); ring({ peal: 0.35 }); ring({ peal: 1 }); ring({ peal: 0 }); ring({ peal: 'x' }); ring({ peal: 0 }, 40);
      g.audio.hollowPeal = f; }
    // ... and its strokes fall one by one, 0.45 s apart: a wedge under the striker or a caught spindle ends the peal there; the
    // alarm's stillness rings its round out; a stroke gone by while the window was away is not made up for
    const strokes = []; { const f = g.audio.hollowPeal; let at = 0, got = [];
      F.peals.length = 0;                                                  // (those of the cells above still ringing)
      g.audio.hollowPeal = (l, i, d) => { got.push([i, +(at + d).toFixed(2)]); };
      const go = (frames, dt = 1 / 60) => { for (let i = 0; i < frames; i++) { at += dt; F.update(dt, g.camera); } };
      const peal = (then) => { got = []; at = 0; const car = { id: 'car', pos: [0, G, 0], kind: 'carillon', st: {}, cfg: {} }; devs.set('car', car);
        F.onFx({ kind: 'hollow_peal', pos: [0.5, G + 3, 0.5], seq: [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7] }); then(car.st); go(400); devs.delete('car'); strokes.push(got); };
      peal(() => {}); peal((st) => { go(60); st.wedge = 1; }); peal((st) => { go(60); st.still = 1; }); peal((st) => { go(60); st.still = 2; }); peal(() => { go(60); go(1, 2.0); });
      strokes.push(F.peals.length);
      g.audio.hollowPeal = f; }
    const gulp = [hears({ kind: 'hollow_gulp' }), heard.hollowIris || 0];     // (a belt's intake: the dry clicks of its blades)
    // on a deck the camera cannot see (the hub's deck culling): heard 9 dB a boundary quieter, not drawn
    let hidden = null;
    { hub.hides = (x, y, z) => y < G - 5; hub.deckSteps = () => 2;
      const f0 = F.fx.length, sp0 = F.S ? F.S.sp.next : 0, so0 = F.S ? F.S.soft.next : 0, n0 = Object.values(heard).reduce((a, b) => a + b, 0);
      F.onFx({ kind: 'hollow_overload', pos: [0, G - 12, 0] }); F.onFx({ kind: 'hollow_vent', pos: [0, G - 12, 0], k: 'sap' });
      hidden = { drawn: F.fx.length - f0 + ((F.S ? F.S.sp.next : 0) - sp0) + ((F.S ? F.S.soft.next : 0) - so0), heard: Object.values(heard).reduce((a, b) => a + b, 0) - n0 };
      delete hub.hides; delete hub.deckSteps; }
    // a flash and the lash's arc at their own pace: never more than 0.25 a frame (sampled at 60 frames a second)
    F.onFx({ kind: 'hollow_gem', pos: [0, G + 1, 0], k: 'diamond' });
    F.onFx({ kind: 'hollow_stun', id: 'c1', by: 'a1' });
    const fl = F.fx.find((f) => f.kind === 'flash' && f.r > 0.2), arc = F.fx.find((f) => f.kind === 'arc');
    let prev = 0, prevA = 0, maxD = 0;
    for (let i = 0; i < 300; i++) {
      tick(1 / 60); F.update(1 / 60, g.camera);
      if (fl && fl.mat) { maxD = Math.max(maxD, Math.abs(fl.mat.opacity - prev)); prev = fl.mat.opacity; }
      if (arc && arc.mat) { maxD = Math.max(maxD, Math.abs(arc.mat.opacity - prevA)); prevA = arc.mat.opacity; }
    }
    if (!fl || !arc) maxD = 9;
    const left = F.fx.length;
    const sparksLive = F.S ? F.S.sp.live : -1;
    F.dispose();
    for (let i = 0; i < 40; i++) tick(0.05);
    res[on ? 'sound' : 'quiet'] = { errors: fails.slice(before), running, left, maxD, sparksLive, osc: on ? g.audio.ctx.made.osc : 0, nodes: on ? g.audio.ctx.made.nodes : 0,
      after: F.group.children.length, inScene: !!F.group.parent, heardBy, maxRing, hidden, haze, gulp, louds, strokes };
  }
  out.fx = res;
  // every new sound alone, with a card and without one
  const helpers = ['hollowSweep', 'hollowClink', 'hollowStrip', 'hollowShed', 'hollowMask', 'hollowGem', 'hollowStun', 'hollowMark', 'hollowChord', 'hollowScreech',
    'hollowCrack', 'hollowPulse', 'hollowLand', ...HELPERS];
  const snd = { missing: helpers.filter((h) => typeof Audio.prototype[h] !== 'function'), errors: [], silent: [], made: {} };
  for (const on of [false, true]) {
    const au = audio(on);
    for (const h of helpers) {
      const n0 = on ? au.ctx.made.nodes : 0;
      try { au[h](0.7, true); au[h](0.2, false); au[h](0.5, 2, 1.5); au[h](0, NaN, -1); } catch (e) { snd.errors.push(h + (on ? ' (card)' : ' (none)') + ': ' + e.message); }
      if (on) { snd.made[h] = au.ctx.made.nodes - n0; if (snd.made[h] === 0 && h !== 'hollowBreath') snd.silent.push(h); }
      // a loudness no sound card takes (NaN, infinite, negative, a string): silent - nothing made, nothing thrown
      if (on && h !== 'hollowBreath') {
        const n1 = au.ctx.made.nodes;
        try { au[h](NaN, NaN, NaN); au[h](Infinity, 1); au[h](-1, 1); au[h]('x', 'y'); } catch (e) { snd.errors.push(h + ' (junk loudness): ' + e.message); }
        if (au.ctx.made.nodes !== n1) (snd.junkLoud = snd.junkLoud || []).push(h);
      }
    }
    // the breath's graph: made with a card (and freed: every node let go once stopped), none without one
    try {
      const b = au.hollowBreath(0.4);
      if (on && !b) snd.errors.push('no breath graph with a card');
      if (!on && b) snd.errors.push('a breath graph without a card');
      if (b) { b.set(0.5, 0.2); b.set(0.5, 0.7); b.set(NaN, 0.3); b.set(0.5, Infinity); b.stop(); b.stop(); b.set(0.5, 0.1); snd.breath = b.nodes.length; }
    } catch (e) { snd.errors.push('breath: ' + e.message); }
    try { const hum = au.hollowHum(1.02); if (on && !hum) snd.errors.push('no hum with a card'); if (!on && hum) snd.errors.push('a hum without a card'); if (hum) { hum.set(0.05); hum.set(NaN); hum.stop(); hum.stop(); } } catch (e) { snd.errors.push('hum: ' + e.message); }
    try { au._sweep(100, 2000, 1, 0.2); au._voice(220, 1, 0.1, { vib: 5 }); } catch (e) { snd.errors.push('primitives: ' + e.message); }
    if (on) snd.nodes = au.ctx.made.nodes;
  }
  for (let i = 0; i < 40; i++) tick(0.05);
  out.sounds = snd;
} catch (e) { out.fxError = String(e && e.stack || e); }

// the landmark and deck gains (CLIENT 8.4: base x (1 - d / R) x 0.5 a deck; CLIENT 8.1: -9 dB a deck)
try {
  const A = await import('./js/audio.js');
  out.gains = { heart0: A.landmarkGain(0.9, 0, 90, 0), heart45: A.landmarkGain(0.9, 45, 90, 0), heart45d2: A.landmarkGain(0.9, 45, 90, 2), lung70: A.landmarkGain(0.5, 70, 60, 0),
    junk: [A.landmarkGain(NaN, 1, 90, 0), A.landmarkGain(0.9, 1, 0, 0), A.landmarkGain(0.9, NaN, 90, 0), A.landmarkGain(0.9, 10, 90, 'x')], deck0: A.deckGain(0), deck1: A.deckGain(1),
    deck2: A.deckGain(2), deckJunk: A.deckGain(NaN) };
} catch (e) { out.gainsError = String(e && e.stack || e); }

out.fails = fails;
_warn(JSON.stringify(out));
"""


def write_modules(tmp):
    """The browser's modules (web/js and web/js/hollow) in tmp/js, three.js imported from its file; the old chain beside them."""
    three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
    for sub in ("", "hollow", "weapons"):
        src = os.path.join(ROOT, "web", "js", sub)
        dst = os.path.join(tmp, "js", sub)
        os.makedirs(dst, exist_ok=True)
        for fn in os.listdir(src):
            if fn.endswith(".js"):
                with open(os.path.join(src, fn), "r", encoding="utf-8") as f:
                    txt = f.read()
                with open(os.path.join(dst, fn), "w", encoding="utf-8") as f:
                    f.write(txt.replace("from 'three'", "from '%s'" % three))
    with open(os.path.join(tmp, "js", "chain_orig.js"), "w", encoding="utf-8") as f:
        f.write(ORIG_CHAIN.replace("from 'three'", "from '%s'" % three))
    with open(os.path.join(tmp, "package.json"), "w", encoding="utf-8") as f:
        f.write('{"type": "module"}')
    with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
        f.write(RUN_JS.replace("import('three')", "import('%s')" % three))


def main():
    t0 = time.time()
    node = shutil.which("node")
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    tmp = tempfile.mkdtemp(prefix="hollow_ufo_")
    try:
        write_modules(tmp)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs")], capture_output=True, text=True, timeout=300, cwd=tmp)
        try:
            res = json.loads(r.stderr.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the browser code ran in Node (%s)" % (r.stderr.strip()[-1500:] or r.stdout.strip()[-1500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # ---- the collar's chain
    if res.get("chainError"):
        check(False, "chain.js ran (%s)" % res["chainError"][:800])
    else:
        c = res["chain"]
        check(c["same"], "chain.js with no options moves, draws and sounds exactly as the original over %d snapshots of 420 steps "
              "(first difference: %s)" % (c["steps"], c["at"]))
        check(c["sounds"] > 5 and c["taut"] >= 1 and c["ground"], "... a run that clinks taut, rattles and rests links on the ground (%d sounds, %d taut)"
              % (c["sounds"], c["taut"]))
        check(c["disposed"] == 2 and c["left"] == 0, "and frees its own geometry and material (%s)" % c)

    # ---- every look
    if res.get("looksError"):
        check(False, "the rope's looks ran (%s)" % res["looksError"][:800])
    else:
        L = res["looks"]
        check(all(v["ok"] for k, v in L.items() if isinstance(v, dict)), "every look stays finite (%s)" % {k: v["ok"] for k, v in L.items() if isinstance(v, dict)})
        check(all(v["endErr"] < 1e-5 for k, v in L.items() if isinstance(v, dict)), "every look follows its two ends (%s)"
              % {k: round(v["endErr"], 6) for k, v in L.items() if isinstance(v, dict)})
        check(L["segments"]["ic"] and abs(L["segments"]["u0"] - 0.5 / 14) < 1e-6 and not L["segOwn"]["ic"],
              "segments carry their place along the rope in the instance colour when asked (%s)" % L["segments"]["u0"])
        check(not L["tube"]["inst"] and L["links"]["inst"] and L["segments"]["inst"] and L["links"]["meshName"] == "collar-chain",
              "the tube is one mesh, the links and segments instanced")
        check(L["tube"]["minBend"] >= 0.8 * L["tube"]["seg2"] * 0.97, "a stiff tube never folds back on itself (links i, i+2 at least %.3f apart: %.3f)"
              % (0.8 * L["tube"]["seg2"], L["tube"]["minBend"]))
        check(L["solid"]["inSolid"] == 0, "a rope never passes into a round solid (%d links inside)" % L["solid"]["inSolid"])
        check(L["via"]["viaD"] < 0.12, "a rope is drawn over the point it is to pass (%.3f m)" % L["via"]["viaD"])
        check(L["sleepy"]["sleptAt"] > 60 and L["sleepy"]["woke"], "a still rope sleeps, and wakes when an end moves (asleep from step %d, woke: %s)"
              % (L["sleepy"]["sleptAt"], L["sleepy"]["woke"]))
        own = {k: v["freed"] for k, v in L.items() if isinstance(v, dict)}
        check(own["segments"] == 0 and all(v == 2 for k, v in own.items() if k != "segments") and L["sharedFreed"] == 0 and L["left"] == 0,
              "each rope frees its own geometry and material, never shared ones, and leaves the scene (%s, shared freed %d)" % (own, L["sharedFreed"]))

    # ---- the ship
    if res.get("shipError"):
        check(False, "the ship ran (%s)" % res["shipError"][:800])
    else:
        for mode in ("quiet", "sound"):
            S = res["ship"][mode]
            s = S["seen"]
            tag = " (%s)" % ("with a sound card" if mode == "sound" else "no sound card")
            check(S["bad"] == 0, "the ship goes through every state with no broken transform" + tag)
            check(s["cruise"]["legs"] == 0 and not s["cruise"]["legsShown"] and s["landed"]["legs"] == 1 and s["landed"]["legsShown"] and s["docked"]["legs"] >= 0.9,
                  "legs drawn up in flight, out to land and docked" + tag + " %s" % {k: (v["legs"], v["legsShown"]) for k, v in s.items()})
            check(abs(s["landed"]["feet"] - 60.06) < 0.05 and abs(s["unload"]["feet"] - 60.06) < 0.05 and s["landed"]["lift"] > 1.0,
                  "it stands on its feet on the ground, also set down too low (feet at %s / %s, lifted %.2f m)" % (s["landed"]["feet"], s["unload"]["feet"], s["landed"]["lift"]) + tag)
            check(s["unload"]["ramp"] and not s["landed"]["ramp"] and not s["cruise"]["ramp"], "the ramp is down only to unload" + tag)
            check(s["beam"]["beam"] and 12 < s["beam"]["cone"] < 15 and not s["hover"]["beam"] and s["beam"]["herLight"] > 0.9,
                  "the beam from the emitter to the ground under her (%.2f m), lighting her (%.2f)" % (s["beam"]["cone"], s["beam"]["herLight"]) + tag)
            check(S["maxDL"] <= 0.25 and S["lo"] >= 0.55 and S["hi"] <= 1.001, "its lights never strobe: within %.2f..%.2f, at most %.3f a frame" % (S["lo"], S["hi"], S["maxDL"]) + tag)
            check(not S["far300"]["detail"] and S["back"]["detail"] and S["far1500"]["scale"] < 0.8 and abs(S["far1500"]["drawnAt"] - 1100) < 1.5 and S["back"]["scale"] == 1,
                  "far off its plates are left out; past the far plane it is drawn nearer (%s, %s)" % (S["far300"], S["far1500"]) + tag)
            check(S["flare"] > 0.9 and S["bumpT"] < 0.01, "a beam's fx flares the emitter, a landing's settles the hull" + tag)
            check(S["afterModel"]["freedMats"] == S["afterModel"]["nMats"] and not S["afterModel"]["inParent"] and S["models"] == 0 and S["geoFreed"] == S["geos"],
                  "it frees its own materials, the view the shared geometry (%s, %d of %d geometries)" % (S["afterModel"], S["geoFreed"], S["geos"]) + tag)
        Q, W = res["ship"]["quiet"], res["ship"]["sound"]
        check(Q["hums"] == 0 and W["hums"] == 3 and W["humsAfter"] == 0 and W["started"] > 0 and W["stopped"] >= W["started"],
              "a hum for each of the three nearest ships, stopped when freed (%d hums; %d started, %d stopped)" % (W["hums"], W["started"], W["stopped"]))

    # ---- the tethers
    if res.get("tethersError"):
        check(False, "the tethers ran (%s)" % res["tethersError"][:800])
    else:
        T = res["tethers"]
        f = T["first"]
        check(f["keys"] == ["c10:crown", "c11:crown", "c1:lead", "c2:lead", "c4:lead", "c5:feed", "c6:crown", "c7:crown", "c8:filaments"],
              "a rope for every lead (none for a collar's chain), frame, crowned worker and memory loom (none for a loom worker with no crown, "
              "none for a crowned woman whose device declares no socket) (%s)" % f["keys"])
        n = f["names"]
        check(n.get("tow-tether") == 3 and n.get("feed-tube") == 2 and n.get("crown-cable") == 5 and n.get("memory-filament") == 10 and "memory-needle" not in n,
              "three tow tethers, two feed tubes, two crown cables to the loom, one to the axle, one each to the stair's and the galley's "
              "sockets, ten contact filaments on the memory loom and no needle (%s)" % n)
        cw, g0 = T["crowns"], T["G"]
        st, ro = cw.get("stair"), cw.get("rower")
        # the stair (anchor 16,G,8 facing +x: local x runs along +z): the socket over her stall - at y G+2.1, 0.6 m in front
        # of the anchor's middle (local z -0.6: x 17.1), and along the rail where her crown is (z = the crown's z, 2 m along);
        # the galley (anchor 20,G,8 facing -z): the keel's socket at local x 0, y 0.9, and along the keel where her crown is
        near = lambda p, q: p is not None and all(abs(a - b) < 0.005 for a, b in zip(p, q))
        check(st is not None and st["n"] == 1 and near(st["sock"], [17.1, g0 + 2.1, st["b"][2]]) and abs(st["b"][2] - 10.5) < 0.05 and near(st["a"], st["sock"]),
              "a crown cable to the stair's socket over her stall, read from the kind (KIND.crown: it follows her crown along the rail) (%s)" % st)
        check(ro is not None and ro["n"] == 1 and near(ro["sock"], [20.5, g0 + 0.9, ro["b"][2]]) and abs(ro["b"][2] - 9.5) < 0.05 and near(ro["a"], ro["sock"]),
              "a crown cable to the galley's socket on the keel by her bench (KIND.crown: it follows her crown along the keel) (%s)" % ro)
        lo, wh = cw.get("loom"), cw.get("wheel")
        check(lo is not None and lo["n"] == 2 and near(lo["sock"], [4.5, g0 + 0.95, 9.5]) and near(lo["a"], [4.45, g0 + 0.95, 9.5])
              and near(lo["a2"], [4.55, g0 + 0.95, 9.5]),
              "the v1 loom's two crown cables from the desk's socket (1 m along its facing, 0.95 m up, 5 cm either side), as before the "
              "sockets came from the kinds (%s)" % lo)
        check(wh is not None and wh["n"] == 1 and near(wh["sock"], [wh["b"][0], g0 + 3.5, 8.5]) and abs(wh["b"][0] - 8.5) < 0.05 and near(wh["a"], wh["sock"]),
              "the v1 dynamo's one crown cable up to the axle (0.5 m over its anchor) at her place along it (%s)" % wh)
        ch, cb = T["crowdHid"], T["crowdBack"]
        check(not ch.get("feed-tube") and ch.get("crown-cable") == 3 and cb.get("feed-tube") == 2 and cb.get("crown-cable") == 5,
              "while the crowd draws her far off (her model hidden for it) her feed tubes and crown cables hide with her model; her model back, "
              "they are back (hidden %s; back %s)" % (ch, cb))
        check(T["bad"] == 0 and T["flash"] == 1, "every rope finite; a crown's pulse runs down its cables")
        check("c1:lead" not in T["later"]["keys"] and "c5:feed" not in T["later"]["keys"] and "c8:filaments" in T["later"]["keys"] and not T["later"]["names"].get("memory-filament"),
              "a lead or a hold dropped from the snapshot frees its rope at once; out of range it is hidden (%s)" % T["later"])
        check("c8:filaments" not in T["gone"]["keys"] and T["back"], "and freed a few seconds later; a hold that comes back gets its rope again (%s)" % T["gone"])
        check(T["after"] == 0 and not T["inScene"] and T["items"] == 0, "disposed: nothing left")

    # ---- the effects
    if res.get("fxError"):
        check(False, "the effects ran (%s)" % res["fxError"][:800])
    else:
        for mode in ("quiet", "sound"):
            F = res["fx"][mode]
            tag = " (%s)" % ("with a sound card" if mode == "sound" else "no sound card")
            check(not F["errors"], "every effect runs without an error%s (%s)" % (tag, F["errors"][:3]))
            check(F["left"] == 0 and F["after"] == 0 and not F["inScene"], "and ends, and nothing is left once disposed (%d running, %d left in its group)"
                  % (F["left"], F["after"]) + tag)
            check(F["maxD"] <= 0.25, "a flash and the lash's arc never change by more than 0.25 a frame (%.3f)" % F["maxD"] + tag)
        check(res["fx"]["sound"]["osc"] > 20, "the effects are heard (%d oscillators)" % res["fx"]["sound"]["osc"])
        HB = res["fx"]["sound"]["heardBy"]
        want = ["hollow_vent", "hollow_jam", "hollow_grow", "hollow_overload", "hollow_flask", "hollow_missing", "hollow_hold_noise", "hollow_arc", "hollow_peal",
                "hollow_haze", "hollow_startle", "hollow_bobbin", "hollow_heart", "hollow_strike", "hollow_scream", "hollow_seen", "hollow_capsule"]
        check(all(HB.get(k, {}).get("heard", 0) > 0 for k in want), "every factory effect is heard - a sound helper called for each (%s)"
              % {k: HB.get(k, {}).get("heard", 0) for k in want})
        check(not any(HB.get(k, {}).get("flash", 0) for k in want), "no factory effect draws a flash (the overload's sparks and smoke: CONTROLS 3.6) (%s)"
              % {k: v["flash"] for k, v in HB.items() if v.get("flash")})
        for mode in ("quiet", "sound"):
            F = res["fx"][mode]
            check(F["maxRing"] <= 0.25, "the factory's rings change by at most 0.25 a frame (%.3f, %s)" % (F["maxRing"], mode))
        hz = res["fx"]["sound"]["haze"]
        check(hz == [1, 0, 0], "the Censer's breath is heard as its haze begins, not as it ends (%s)" % hz)
        lo = res["fx"]["sound"]["louds"]
        check(len(lo) == 7 and lo[0] > 0 and lo[1] == lo[5] == lo[6] == lo[0] and abs(lo[2] - lo[0] * 0.5) < 2e-3 and abs(lo[3] - lo[0] / 0.7) < 2e-3 and lo[4] == 0,
              "a carillon rings as loud as its player set it: none, 0.7, 0.35, 1, 0, junk, one 40 m off (%s)" % lo)
        sk = res["fx"]["sound"]["strokes"]
        want = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8]
        in_time = all(abs(t - n * 0.45) <= 0.06 for g in (sk[0], sk[1], sk[2], sk[3]) for n, (_, t) in enumerate(g))
        check([i for i, _ in sk[0]] == want and [i for i, _ in sk[3]] == want and in_time and sk[5] == 0,
              "a peal's strokes fall one by one, 0.45 s apart, at most twelve - the alarm's stillness rings its round out (%s)" % sk[0])
        check([i for i, _ in sk[1]] == want[:3] and [i for i, _ in sk[2]] == want[:3],
              "a wedge under the striker, or its spindle caught, ends the peal where it is (%s, %s)" % (sk[1], sk[2]))
        check([i for i, _ in sk[4]] == want[:3] + want[6:], "strokes gone by while the window was away are not made up for (%s)" % sk[4])
        gp = res["fx"]["sound"]["gulp"]
        check(gp[0] == 1 and gp[1] >= 1, "a belt's intake taking a thing is heard: its blades' clicks (%s)" % gp)
        hd = res["fx"]["sound"]["hidden"]
        check(hd and hd["drawn"] == 0 and hd["heard"] > 0, "an effect on a deck the camera cannot see is heard and not drawn (%s)" % hd)
        S = res["sounds"]
        check(not S["missing"] and not S["errors"] and S.get("nodes", 0) > 50, "every new sound plays with a sound card and is silent without one (%s %s)"
              % (S["missing"], S["errors"][:3]))
        check(not S["silent"], "each of CLIENT 8.3's helpers makes sound with a card - none silent (%s)" % S["silent"])
        check(not S.get("junkLoud") and not [e for e in S["errors"] if "junk loudness" in e],
              "every helper is silent for a loudness no sound card takes (NaN, infinite, negative, a string): nothing made, nothing thrown (%s)"
              % (S.get("junkLoud") or [e for e in S["errors"] if "junk loudness" in e][:3]))
        check(S.get("breath") == 3, "the Lung's breath is one persistent graph (three nodes), stopped and freed twice harmlessly (%s)" % S.get("breath"))
    if res.get("gainsError"):
        check(False, "the landmark and deck gains ran (%s)" % res["gainsError"][:600])
    else:
        Gn = res["gains"]
        near = lambda a, b: abs(a - b) < 1e-9
        check(near(Gn["heart0"], 0.9) and near(Gn["heart45"], 0.45) and near(Gn["heart45d2"], 0.1125) and near(Gn["lung70"], 0.0),
              "the landmarks' loudness is base x (1 - d / R) x 0.5 a deck boundary (CLIENT 8.4) (%s)" % Gn)
        check(Gn["junk"] == [0, 0, 0, Gn["junk"][3]] and abs(Gn["junk"][3] - 0.8) < 1e-9 and near(Gn["deck0"], 1.0) and abs(Gn["deck1"] - 0.35481) < 1e-4
              and abs(Gn["deck2"] - 0.12589) < 1e-4 and near(Gn["deckJunk"], 1.0),
              "junk gives no landmark (a junk deck count none); an effect is 9 dB quieter a deck boundary (CLIENT 8.1) (%s)" % Gn)
    check(not res.get("fails"), "nothing failed along the way (%s)" % (res.get("fails") or [])[:3])

    print("\n%d checks failed" % len(FAILS) if FAILS else "\nall passed", "(%.1f s)" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
