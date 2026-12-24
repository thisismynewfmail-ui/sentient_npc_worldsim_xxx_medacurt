// Where the androids' machines stand in the running world (machines.js makes them; the server's side: sentient/androids/machines.py,
// works.py).  The chunk mesher leaves these blocks out ("furniture": "amount"); each one near the camera is built here from its block,
// its facing (the block's meta) and its tile:
//
//   {type: "amount", k, f, occ, look, name, on}   a machine: who is in it - drawn as anybody is (entities.js), and from `look` when
//                                                  they are too far off to be in this browser's world yet
//   {type: "abin", k, f, l: [looks]}               a bin, a heap, a rail: what is in it
//   the three stations                             (their boxes are blocks; only what stands on them is drawn here)
//
// Most of them are machines that do what they do (dev/): the server says when one is told to do something (sentient/androids/ops.py andop), and the machine
// has hold of the head that is in it - pose(id) says where, for whoever draws that head (entities.js).
//
// One that changes (somebody put in, an arm taken out) is built again.  Errors never stop the frame: each is updated by itself.
import * as THREE from 'three';
import { clamp } from '../util.js';
import { build, stand, free } from './machines.js';
import { loose } from './model.js';
import { Device, DEV, FX, PX, HEAT, forget } from './dev/index.js';
import { litBy } from './mat.js';
import { WORLD_H } from '../shapes.js';
import { parseLook, KEYS } from './designs.js';

const H = WORLD_H, NEAR = 58, FAR = 70, KEEP = 56;               // metres: built within NEAR of the camera, freed past FAR; so many shapes kept
// the ones that are fitted to the head that is in them: a band at its brow, hooks at its lids (dark.js)
const SHAPED = new Set(['head_merry', 'head_proxy', 'head_dreamer', 'head_overseer', 'head_litany', 'head_judge', 'head_saint', 'head_loyal', 'head_threnody', 'head_knell', 'head_planter', 'head_switch', 'head_numbers']);
const STATIONS = ['assembly_cradle', 'android_desk', 'recycler_press'];
const DIR = [[0, -1], [1, 0], [0, 1], [-1, 0]];               // which way each facing looks (blocks.py DIRS)
const AROUND = [[0, 0, 0], [0, 1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]];
const hash = (x, y, z) => { let h = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) % 9973; };

const FR = new THREE.Frustum(), PM = new THREE.Matrix4(), SPH = new THREE.Sphere(new THREE.Vector3(), 1.7);

export class Fixtures {
  constructor(game) {
    this.game = game; this.map = new Map(); this.shapes = new Map(); this.t = 0; this.look = 0; this._warned = new Set(); this.who = new Map(); this.hid = new Map(); this.P = { d: [0, 0, 0], r: null, x: null, op: false, show: true, dev: null };
    this.kind = new Map(); this.at = {};
    for (const b of game.reg.blocks) if (b && !String(b.name).startsWith('plant_') && (b.furniture === 'amount' || STATIONS.includes(b.name))) this.kind.set(b.id, b.name);      // (a plant's own are drawn by plant/view.js)
    this.is = new Uint8Array(game.reg.blocks.length); for (const id of this.kind.keys()) this.is[id] = 1;             // (every block of a new chunk is looked up: a table)
    for (const m of (game.reg.androids || {}).machines || []) this.at[m.k] = m.at;
    this.group = new THREE.Group(); this.group.name = 'android-machines'; if (game.scene) game.scene.add(this.group);
    this._onBlock = this._onBlock.bind(this); if (game.world && game.world.listeners) game.world.listeners.push(this._onBlock);
    this._off = game.on ? game.on('chunk', (c) => this.onChunk(c)) : null;
    if (game.world && game.world.chunks) for (const c of game.world.chunks.values()) this.onChunk(c);
  }

  // ---------------------------------------------------------------- where they are
  _track(x, y, z, kind, meta, tile) {
    const key = x + ',' + y + ',' + z; let f = this.map.get(key);
    if (!f || f.kind !== kind) { if (f) this._remove(f); f = { key, kind, pos: [x, y, z], seed: hash(x, y, z), vis: null, far: 0, light: [1, 0], lt: Math.random() * 0.5 }; this.map.set(key, f); }
    const t = tile && (tile.type === 'amount' || tile.type === 'abin') ? tile : null; f.f = t && Number.isInteger(t.f) && t.type === 'abin' ? t.f & 3 : meta & 3; f.tile = t; f.items = t && t.l || []; if (f.occ && this.who.get(f.occ) === f) this.who.delete(f.occ); f.occ = t && t.occ || null; if (f.occ) this.who.set(f.occ, f); f.on = !t || t.on !== false;
    // (what it is built from: another, and it is built again)
    const dev = DEV[kind]; f.cls = f.occ && t && t.look && (dev || SHAPED.has(kind)) ? String(t.look)[0] : ''; const want = dev ? [kind, f.occ ? 1 : 0, f.cls].join('|') : [kind, f.seed % 24, f.occ ? 1 : 0, f.cls, f.kind === 'head_plinth' && t && t.look ? parseModel(t.look) : '', f.items.join(',')].join('|');
    if (want !== f.want) { f.want = want; f.stale = !!f.vis; }
    return f;
  }
  onChunk(c) {
    if (!c || !c.ids || this.gone) return;
    try {
      const K = this.kind, is = this.is, ids = c.ids;
      for (let i = 0; i < ids.length; i++) { if (!is[ids[i]]) continue; const k = K.get(ids[i]); const y = i % H, col = (i - y) / H; this._track(c.cx * 16 + (col >> 4), y, c.cz * 16 + (col & 15), k, c.meta[i], c.tiles[i]); }
    } catch (e) { this._fail('chunk', e); }
  }
  _onBlock(x, y, z, id, meta) {
    if (this.gone) return;
    try { const k = this.kind.get(id), key = x + ',' + y + ',' + z; if (k) this._track(x, y, z, k, meta ?? this.game.world.getMeta(x, y, z), this.game.world.getTile(x, y, z)); else if (this.map.has(key)) this._remove(this.map.get(key)); } catch (e) { this._fail('block', e); }
  }
  _remove(f) { this._drop(f); this.map.delete(f.key); if (f.occ && this.who.get(f.occ) === f) this.who.delete(f.occ); }

  // ---------------------------------------------------------------- what they are told to do
  onOp(m) {
    if (this.gone || !Array.isArray(m.p)) return; const f = this.map.get(m.p.join(',')); if (m.end) { if (f && f.vis && f.vis.dev) f.vis.dev.stop(); if (f) f.op = null; return; } if (m.x && m.x.made) this.hid.set(m.x.made, performance.now() + ((m.at || 1) + 3.4) * 1000); if (!f || !DEV[f.kind]) return;
    const c = this.game.camera && this.game.camera.position; if (c && Math.hypot(f.pos[0] - c.x, f.pos[1] - c.y, f.pos[2] - c.z) > 46) { if (m.x && m.x.made) this.hid.delete(m.x.made); return; }
    try { if (!f.vis || f.stale) { if (f.vis) this._drop(f); this._build(f); this._lit(f); } if (m.fn === 'mount' && f.vis.dev && f.vis.dev.op) return; f.vis.dev.run(m); } catch (e) { this._fail('told ' + m.fn, e); }
  }
  // where the machine that has somebody holds them just now: {d: how far from where they are said to be, r: how turned, x: what is in their face, show}
  pose(id) { const f = this.who.get(id), D = f && f.vis && f.vis.dev; return D && f.vis.g.visible !== null && (D.d < 40) ? D.pose(this.P) : null; }
  // (somebody who is being made: nobody has seen them yet)
  hidden(id) { const t = this.hid.get(id); if (t === undefined) return false; if (performance.now() > t) { this.hid.delete(id); return false; } return true; }
  // the one at a place (or just under it) does what it does
  work(p) { for (const dy of [0, 1, 2]) { const f = p && this.map.get(Math.floor(p[0]) + ',' + (Math.floor(p[1] + 0.01) - dy) + ',' + Math.floor(p[2])); if (f && f.vis) { f.vis.v.work(); return f; } } return null; }

  // ---------------------------------------------------------------- what is drawn
  _shape(f) {
    let b = this.shapes.get(f.want); if (b) { this.shapes.delete(f.want); this.shapes.set(f.want, b); return b; }
    const t = f.tile || {}; b = build(f.kind, { seed: 1 + f.seed % 24, occ: !!f.occ, cls: f.cls, items: f.items, model: t.look ? parseModel(t.look) : null }); b.refs = 0; this.shapes.set(f.want, b);
    if (this.shapes.size > KEEP) for (const [k, v] of this.shapes) { if (this.shapes.size <= KEEP) break; if (v.refs <= 0 && v !== b) { free(v); this.shapes.delete(k); } }
    return b;
  }
  _build(f) {
    if (DEV[f.kind]) { const [dx, dz] = DIR[f.f], D = new Device(f.kind, { game: this.game, seed: 1 + f.seed, neck: this.at[f.kind], occ: !!f.occ, cls: f.cls, pos: [f.pos[0] + 0.5, f.pos[1], f.pos[2] + 0.5], yaw: Math.atan2(-dx, -dz) }); D.d = f.d ?? 9; this.group.add(D.group); f.vis = { b: null, v: D, dev: D, g: D.group, head: null }; f.stale = false; return; }
    const b = this._shape(f), v = stand(f.kind, { built: b, seed: f.seed, on: f.on }); b.refs++; const g = new THREE.Group(), [dx, dz] = DIR[f.f]; g.position.set(f.pos[0] + 0.5, f.pos[1], f.pos[2] + 0.5); g.rotation.y = Math.atan2(-dx, -dz); g.add(v.group);
    // (nothing of it moves but what turns: the rest is placed once)
    const spins = new Set(v.spin); g.traverse((o) => { if (spins.has(o)) return; o.updateMatrix(); o.matrixAutoUpdate = false; }); this.group.add(g); f.vis = { b, v, g, head: null }; f.stale = false;
  }
  _drop(f) { const s = f.vis; if (!s) return; f.vis = null; if (s.head) { s.head.dispose(); if (s.head.group.parent) s.head.group.parent.remove(s.head.group); } s.v.dispose(); if (s.b) s.b.refs--; if (s.g.parent) s.g.parent.remove(s.g); }

  // whoever is in it, for as long as they are not in this browser's world themselves: a head as it was last seen
  _head(f, near) {
    const s = f.vis, look = f.occ && f.tile && f.tile.look, want = look && near && !(this.game.entities && this.game.entities.map.has(f.occ) && this.game.entities.map.get(f.occ).model) ? look : null;
    if ((s.head ? s.head.key : null) === want) return; if (s.head) { s.head.dispose(); if (s.head.group.parent) s.head.group.parent.remove(s.head.group); s.head = null; } if (!want) return;
    const h = loose(want, null, { on: 1 }), at = this.at[f.kind] || [0, 0.3, 0]; if (!h) return; h.key = want; if (s.dev) { this.group.add(h.group); h.group.rotation.order = 'YXZ'; } else { h.group.position.set(at[0], at[1], -at[2]); s.g.add(h.group); } s.head = h; h.update(0.05);
  }

  // the light it stands in: the best of its own cell and those round it
  _lit(f) { const w = this.game.world, [x, y, z] = f.pos; let s = 0, b = 0; for (const [i, j, k] of AROUND) { const L = w.lightAt(x + i, y + j, z + k); if (L[0] > s) s = L[0]; if (L[1] > b) b = L[1]; } f.light[0] = Math.pow(s / 15, 1.6); f.light[1] = Math.pow(b / 15, 1.5); }

  update(dt) {
    if (this.gone) return; const g = this.game, cam = g.admin && g.admin.camOn ? g.admin.camera : g.camera; if (!cam || !g.world) return; this.t += dt;
    const c = cam.position, day = g.env ? g.env.daylight : 1, bright = g.env && g.env.clock && g.env.clock.bright_night, cut = g.admin && g.admin.cutAt ? g.admin.cutAt() : Infinity, t0 = performance.now(); let made = 0; HEAT.length = 0; const real = g.parley ? 0 : Math.min(2, (t0 - (this.was || t0)) / 1000); this.was = t0; cam.updateMatrixWorld(); PM.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); FR.setFromProjectionMatrix(PM); PX.v = (g.renderer ? g.renderer.domElement.height : 720) * 0.5 * cam.projectionMatrix.elements[5]; const plant = !!(g.androids && g.androids.air !== undefined && [...g.androids.plants.values()].some((p) => p.group && p.group.visible)); if (!plant) FX.TIME.value = (FX.TIME.value + dt) % 3600;
    // (which are near: looked through a few times a second, the nearest first when there is something to build)
    this.look -= dt; const scan = this.look <= 0; if (scan) { this.look = 0.25; this.near = []; for (const f of this.map.values()) { const d = Math.hypot(f.pos[0] + 0.5 - c.x, f.pos[1] + 0.5 - c.y, f.pos[2] + 0.5 - c.z); f.d = d; if (d < FAR) this.near.push(f); else if (f.vis && (f.far += 0.25) > 2) { this._drop(f); f.far = 0; } } this.near.sort((a, b) => a.d - b.d); }
    for (const f of this.near || []) {
      if (!this.map.has(f.key)) continue;
      try {
        if ((!f.vis && f.d < NEAR || f.stale) && (made === 0 || performance.now() - t0 < 5)) { const id = g.world.get(...f.pos); if (this.kind.get(id) !== f.kind) { if (id >= 0) this._remove(f); continue; } if (f.stale) this._drop(f); this._build(f); this._lit(f); made++; }
        const s = f.vis; if (!s) continue; f.far = 0; s.g.visible = f.pos[1] < cut + 0.5; if (!s.g.visible) { if (s.head) s.head.group.visible = false; continue; }
        f.lt -= dt; if (f.lt <= 0) { f.lt = 0.6 + Math.random() * 0.3; this._lit(f); this._head(f, f.d < 46); }
        const sky = f.light[0] * (0.12 + day * 0.98), blk = f.light[1], torch = blk > 0.05 ? clamp(blk / (blk + sky * 1.3 + 0.05)) : 0, L = clamp(Math.max(sky * 1.12, blk * 0.95, bright ? 0.5 : 0.06), 0.06, 1.2);
        // (a street lamp is on when it is dark; a machine with nobody in it has its lights low)
        const on = !f.on ? 0 : f.kind === 'head_lamp' ? (f.occ ? clamp(1.15 - sky * 1.1, 0.12, 1) : 0.1) : this.at[f.kind] && !f.occ ? 0.45 : 1;
        if (s.dev) {
          const D = s.dev, oc = f.kind === 'head_vane' && f.occ && g.entities && g.entities.map.get(f.occ); SPH.center.set(f.pos[0] + 0.5, f.pos[1] + 1.2, f.pos[2] + 0.5); const seen = f.d < 3 || FR.intersectsSphere(SPH); s.g.visible = seen; D.step(dt, { light: L, torch, on, level: f.tile && f.tile.lv || 0, d: f.d, unseen: !seen, real, wind: oc && oc.last ? (oc.last.yaw || 0) - D.yaw : undefined });
          if (s.head) { const h = s.head, q = D.headAt(), x = q.x || {}; h.group.visible = seen && q.show; h.group.position.set(...q.p); h.group.rotation.set(q.r[0], q.r[1], q.r[2], 'YXZ'); h.model.setLight(L, torch); if (f.d < 24 && seen) { D.dress(h.model); h.update(dt, { ad: { f: 'head', m: f.kind, c: 1 }, expr: x.expr || ['neutral', 0], look: x.look ? [x.look.x, x.look.y, x.look.z] : null, speech: x.say ? 1 : 0, uncon: !!x.dark, yaw: q.r[1] }, { worldPos: h.group.position }); } } continue;
        }
        const oc = f.kind === 'head_vane' && f.occ && this.game.entities && this.game.entities.map.get(f.occ); s.v.step(dt, { light: L, torch, on, level: f.tile && f.tile.lv || 0, wind: oc && oc.last ? (oc.last.yaw || 0) - s.g.rotation.y : undefined }); if (s.head) { s.head.model.setLight(L, torch); if (f.d < 24) s.head.update(dt); }
      } catch (e) { this._fail(f.kind, e); if (f.vis) this._drop(f); f.far = 0; this._remove(f); }
    }
    if (!plant) litBy(HEAT, c, dt);
  }
  _fail(where, e) { const k = where + (e && e.message); if (this._warned.has(k)) return; this._warned.add(k); console.error('android machines: ' + where, e); }
  dispose() {
    if (this.gone) return; this.gone = true; const w = this.game.world; if (w && w.listeners) { const i = w.listeners.indexOf(this._onBlock); if (i >= 0) w.listeners.splice(i, 1); } if (this._off) this._off();
    for (const f of [...this.map.values()]) this._drop(f); this.map.clear(); for (const b of this.shapes.values()) free(b); this.shapes.clear(); forget(); if (this.group.parent) this.group.parent.remove(this.group); this.game = null;
  }
}
// what the card on a plinth says: the model
function parseModel(look) { const p = parseLook(look); return p && KEYS[p.c] ? String(KEYS[p.c][p.m] || '').replace(/_/g, ' ') : null; }
