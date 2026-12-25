// The horizon: the land, its woods and its towns beyond the chunks that are loaded, out to where the air closes over them
// (docs/generation4.md "The horizon").  Three finenesses of ground, each showing only where nothing finer is there:
//
//   level 0   128 blocks, a corner every 4: round the edge of the loaded world, every tree of it where it really stands
//   level 1   256 blocks, a corner every 8
//   level 2   the grid the world was planned on, out to the end of sight
//
// and over it the towns, each building a few boxes with its windows lit by night.  Which chunks and tiles are there is kept in a
// small texture (uMask) that every fragment asks; the chunks dissolve at their edge in one pattern of pixels and this shows through
// in the other, so there is no seam, no wall of fog, and nothing missing while chunks are still on their way.
import * as THREE from 'three';
import { apiGet } from '../net.js';
import { BIOME_ID } from '../biomes.js';
import { Palette, parseTile, parseTown, landMesh, gridMesh, boxes, countOf } from './data.js';
import { LAND_VERT, LAND_FRAG, WATER_VERT, WATER_FRAG, BOX_VERT, BOX_FRAG } from './shaders.js';

const M = 128;                       // the mask: chunks a side (it repeats: what is farther than half of it is not asked for)
const CELLS = 32;                    // cells of the world's grid along a side of a tile of level 2
const TOWNS_EVERY = 40;              // seconds between two looks at which towns have changed
const AT_ONCE = 2;                   // requests under way
const LEAST = 0.0032;                // the smallest box drawn: of this size (blocks) to a block of distance - about three pixels
export const RANGES = { near: 900, middle: 1600, far: 2600 };

export class FarLand {
  constructor(game) {
    this.game = game;
    this.group = new THREE.Group(); this.group.name = 'horizon'; this.group.visible = false;
    this.base = null; this.grid = null;
    this.tiles = new Map();          // 'lv,x,z' -> { lv, x, z, group } | { wait: until } | { none: true }
    this.towns = new Map();          // id -> { x, z, r, v, got, mesh, wait }
    this.busy = 0; this.maskOf = ''; this.dirty = true; this.range = 0; this.checked = 0; this.t = 0;
    this.failed = 0;
  }

  init(scene, reg, tex, env) {
    this.pal = new Palette(reg.blocks, tex);
    const sh = this.shared = this.game.world.materials.shared;
    this.mask = new Uint8Array(M * M * 2);
    const t = this.maskTex = new THREE.DataTexture(this.mask, M, M, THREE.RGFormat, THREE.UnsignedByteType);
    t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = t.minFilter = THREE.NearestFilter; t.unpackAlignment = 1; t.needsUpdate = true;
    const sky = (env && env.skyU) || {}, u = {};
    for (const k of ['uDaylight', 'uMinLight', 'uFlash', 'uWet', 'uTime', 'uHaze', 'uFogNear', 'uFogFar', 'uFarEnd', 'uAltSnowY', 'uGroundFx', 'uTintOn', 'uWindowLit', 'uSunDir', 'uSunColor', 'uAmbColor', 'uFogColor', 'uFogSun', 'uHazeDir', 'uGrass',
      'uLeaf', 'uSnowField', 'uSnowWin', 'uCloudOff', 'uCloudCell', 'uCloudCover', 'uCloudScale', 'uCloudEvo', 'uCloudBase', 'uCloudShadow', 'uCloudMap', 'uCloudWin']) u[k] = sh[k];
    for (const k of ['uTop', 'uHorizon', 'uBottom', 'uSunGlow', 'uDuskCol', 'uDusk', 'uOvercast']) if (sky[k]) u[k] = sky[k];
    if (sky.uSunDir) u.uSkySun = sky.uSunDir;
    u.uMask = { value: t };
    const mk = (vertexShader, fragmentShader, level, o = {}) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader, fragmentShader, uniforms: { ...u, uLevel: { value: level } }, ...o });
    this.mat = {
      land: [0, 1, 2].map((l) => mk(LAND_VERT, LAND_FRAG, l)), water: [0, 1].map((l) => mk(WATER_VERT, WATER_FRAG, l, { polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 2 })),
      box: [0, 1].map((l) => mk(BOX_VERT, BOX_FRAG, l)), town: mk(BOX_VERT, BOX_FRAG, -1), sea: mk(WATER_VERT, WATER_FRAG, -1, { polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 8 }),
    };
    // a box: its top, and of its four sides the two that can be turned this way.  Each corner of a side is there twice, on the one and on the one across from it, and
    // the shader takes the side the eye is on (a hundred thousand boxes, and nobody ever sees the back of one).  (BoxGeometry's sides, four corners each: +x, -x, +y, -y, +z, -z)
    const g = new THREE.BoxGeometry(1, 1, 1), p = g.attributes.position, q = g.attributes.normal, take = (a, sides, d) => new THREE.Float32BufferAttribute(sides.flatMap((s) => [0, 1, 2, 3].flatMap((c) => [a.getX(s * 4 + c) + d, a.getY(s * 4 + c) + d, a.getZ(s * 4 + c) + d])), 3);
    this.boxPos = take(p, [0, 2, 4], 0.5); this.boxNor = take(q, [0, 2, 4], 0); this.boxBack = take(p, [1, 2, 5], 0.5); this.boxIdx = new THREE.Uint16BufferAttribute([0, 4, 8].flatMap((o) => [...g.index.array.slice(0, 6)].map((i) => i + o)), 1); g.dispose();
    scene.add(this.group);
    if (this.game.link) this.offs = [this.game.link.on('map_dirty', () => { this.checked = -1e9; })];
    this.load();
  }

  get on() { const g = this.game.settings && this.game.settings.graphics; return !g || g.distant_range !== 'off'; }

  async load() {
    try {
      const b = await apiGet('far/base');
      if (this.disposed || !b || !b.G) return;
      const r = await fetch('/api/far/grid'), buf = r.ok ? new Uint8Array(await r.arrayBuffer()) : null, n = b.G * b.G;
      if (this.disposed || !buf || buf.length < n * 2) return;
      const ground = {}; for (const k in b.ground) ground[BIOME_ID[k]] = b.ground[k];
      this.grid = { G: b.G, cell: b.cell, h: buf.subarray(0, n), b: buf.subarray(n, n * 2), ground, river: BIOME_ID.river };
      const c = this.pal.topOf(this.pal.id.water, BIOME_ID.ocean), S = 7000, geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.Float32BufferAttribute([-S, 0, -S, -S, 0, S, S, 0, S, S, 0, -S], 3));
      geo.setAttribute('aCol', new THREE.BufferAttribute(new Uint8Array([0, 1, 2, 3].flatMap(() => [c[0], c[1], c[2], 255])), 4, true)); geo.setIndex([0, 1, 2, 0, 2, 3]);
      this.sea = new THREE.Mesh(geo, this.mat.sea); this.sea.position.y = b.sea + 0.86; this.sea.frustumCulled = false; this.sea.renderOrder = 2; this.group.add(this.sea);
      this.base = b; this._towns(b.towns); this.checked = this.t;
    } catch (e) { if (!this.disposed) console.warn('the horizon', e.message); }
  }

  _towns(list) {
    const seen = new Set();
    for (const [id, x, z, r, v] of list) {
      seen.add(id); const t = this.towns.get(id);
      if (!t) this.towns.set(id, { id, x, z, r, v, got: null, mesh: null, wait: 0 }); else { t.v = v; t.r = r; }
    }
    for (const [id, t] of this.towns) if (!seen.has(id)) { if (t.mesh) this._drop(t.mesh); this.towns.delete(id); }
  }

  _bioAt(x, z) { const q = this.grid, i = Math.max(0, Math.min(q.G - 1, Math.floor(x / q.cell))), j = Math.max(0, Math.min(q.G - 1, Math.floor(z / q.cell))); return q.b[j * q.G + i]; }

  _drop(o) { this.group.remove(o); o.traverse((m) => { if (m.geometry) m.geometry.dispose(); }); }

  _land(g, mat, x, z) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(g.pos, 3)); geo.setAttribute('aGrad', new THREE.BufferAttribute(g.grad, 2));
    geo.setAttribute('aTop', new THREE.BufferAttribute(g.top, 4, true)); geo.setAttribute('aSide', new THREE.BufferAttribute(g.side, 4, true)); geo.setAttribute('aMisc', new THREE.BufferAttribute(g.misc, 4, true));
    geo.setIndex(new THREE.BufferAttribute(g.idx, 1)); geo.computeBoundingSphere();
    const m = new THREE.Mesh(geo, mat); m.position.set(x, 0, z); m.renderOrder = 1; m.matrixAutoUpdate = false; m.updateMatrix(); return m;
  }
  _water(w, mat, x, z) {
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.BufferAttribute(w.pos, 3)); geo.setAttribute('aCol', new THREE.BufferAttribute(w.col, 4, true)); geo.setIndex(new THREE.BufferAttribute(w.idx, 1)); geo.computeBoundingSphere();
    const m = new THREE.Mesh(geo, mat); m.position.set(x, 0, z); m.renderOrder = 2; m.matrixAutoUpdate = false; m.updateMatrix(); return m;
  }
  _boxes(q, mat, x, z, bioAt) {
    const b = boxes(q, this.pal, bioAt), geo = new THREE.InstancedBufferGeometry(); if (!b.n) return null;
    geo.setAttribute('position', this.boxPos); geo.setAttribute('normal', this.boxNor); geo.setAttribute('aBack', this.boxBack); geo.setIndex(this.boxIdx);
    geo.setAttribute('iPos', new THREE.InstancedBufferAttribute(b.pos, 3)); geo.setAttribute('iDim', new THREE.InstancedBufferAttribute(b.dim, 3));
    geo.setAttribute('iTop', new THREE.InstancedBufferAttribute(b.top, 4, true)); geo.setAttribute('iSide', new THREE.InstancedBufferAttribute(b.side, 4, true)); geo.instanceCount = b.n;
    let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < b.n; i++) { x0 = Math.min(x0, b.pos[i * 3]); x1 = Math.max(x1, b.pos[i * 3] + b.dim[i * 3]); z0 = Math.min(z0, b.pos[i * 3 + 2]); z1 = Math.max(z1, b.pos[i * 3 + 2] + b.dim[i * 3 + 2]); }
    const c = new THREE.Vector3((x0 + x1) / 2, (b.lo + b.hi) / 2, (z0 + z1) / 2); geo.boundingSphere = new THREE.Sphere(c, Math.hypot(x1 - x0, b.hi - b.lo, z1 - z0) / 2 + 1);
    const m = new THREE.Mesh(geo, mat); m.position.set(x, 0, z); m.renderOrder = 1; m.matrixAutoUpdate = false; m.updateMatrix(); m.userData.size = b.size; m.userData.at = [x + c.x, z + c.z, Math.max(x1 - x0, z1 - z0) / 2]; return m;
  }
  // of the boxes of a tile or a town only those that are large enough to be seen from here
  _enough(m, x, z) { const q = m.userData.at, d = Math.max(0, Math.hypot(q[0] - x, q[1] - z) - q[2]); m.geometry.instanceCount = countOf(m.userData.size, d * LEAST); m.visible = m.geometry.instanceCount > 0 && d < this.range; }

  // one request: its bytes, null (not made yet) or false (there is none)
  async _ask(path) {
    this.busy++;
    try { const r = await fetch('/api/far/' + path); if (r.status === 202) return null; if (!r.ok) return false; return await r.arrayBuffer(); } catch (e) { return null; } finally { this.busy--; }
  }

  async _tile(k, lv, x, z) {
    const e = { lv, x, z, wait: Infinity }; this.tiles.set(k, e);
    const buf = await this._ask('tile?lv=' + lv + '&x=' + x + '&z=' + z); if (this.disposed) return;
    if (!buf) { if (buf === false) e.none = true; else e.wait = this.t + 0.5; return; }
    if (this.tiles.get(k) !== e) return;
    try {
      const t = parseTile(buf), g = landMesh(t, this.pal, this.base.sea), o = e.group = new THREE.Group(), n = t.n, at = (a, b) => t.bs[Math.max(0, Math.min(n - 1, Math.round(a / t.step))) * n + Math.max(0, Math.min(n - 1, Math.round(b / t.step)))];
      o.add(this._land(g, this.mat.land[lv], t.x0, t.z0)); if (g.water) o.add(this._water(g.water, this.mat.water[lv], t.x0, t.z0));
      const bx = this._boxes(t.boxes, this.mat.box[lv], t.x0, t.z0, at); if (bx) { o.add(bx); e.box = bx; this._enough(bx, this.at[0], this.at[1]); }
      this.group.add(o); this.dirty = true; e.wait = 0;
    } catch (err) { e.none = true; if (!this.failed++) console.error('the horizon: a tile', err); }
  }

  async _town(t) {
    const v = t.v; t.wait = Infinity;
    const buf = await this._ask('town?id=' + encodeURIComponent(t.id)); if (this.disposed) return;
    if (!buf) { t.wait = buf === false ? this.t + 60 : this.t + 0.7; return; }
    try {
      const q = parseTown(buf), m = this._boxes(q.boxes, this.mat.town, q.x0, q.z0, (x, z) => this._bioAt(q.x0 + x, q.z0 + z));
      if (t.mesh) this._drop(t.mesh); t.mesh = m; if (m) { this.group.add(m); this._enough(m, this.at[0], this.at[1]); }
    } catch (err) { if (!this.failed++) console.error('the horizon: a town', err); }
    t.got = v; t.wait = 0;
  }

  // which chunks are drawn, and which tiles are there, round the middle
  _mask(cx, cz) {
    const m = this.mask, w = this.game.world, wrap = (v) => ((v % M) + M) % M; m.fill(0);
    for (const e of this.tiles.values()) if (e.group && e.lv < 2) {
      const n = this.base.tile[e.lv] / 16, v = e.lv ? 128 : 255;
      for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { const x = e.x * n + i, z = e.z * n + j; if (Math.abs(x - cx) >= M / 2 || Math.abs(z - cz) >= M / 2) continue; const k = (wrap(z) * M + wrap(x)) * 2 + 1; if (m[k] < v) m[k] = v; }
    }
    for (const c of w.chunks.values()) if (c.shown && Math.abs(c.cx - cx) < M / 2 && Math.abs(c.cz - cz) < M / 2) m[(wrap(c.cz) * M + wrap(c.cx)) * 2] = 255;
    this.maskTex.needsUpdate = true;
  }

  update(dt, cam) {
    if (this.disposed) return;
    this.t += dt;
    const g = this.game, sh = this.shared, on = !!(this.base && this.on && !g.underwater);
    sh.uFarOn.value = on ? 1 : 0; this.group.visible = on;
    if (!on) return;
    const gs = (g.settings && g.settings.graphics) || {}, R = this.range = RANGES[gs.distant_range] || RANGES.far, x = cam.x, z = cam.z, w = g.world, vd = w.viewDist * 16;
    sh.uFarEnd.value = R; this.at = [x, z];
    this.sea.position.x = Math.round(x / 64) * 64; this.sea.position.z = Math.round(z / 64) * 64; this.sea.updateMatrix();
    const cx = Math.floor(x / 16), cz = Math.floor(z / 16), mk = cx + ',' + cz + ',' + w.shownVersion;
    // ---- the coarse ground: made here, a few tiles a frame, nearest first
    const S2 = CELLS * this.grid.cell, n2 = Math.ceil(this.grid.G / CELLS), half = this.grid.cell / 2; let made = 0;
    const near = (size, tx, tz, o = 0) => Math.hypot(Math.max(0, Math.abs((tx + 0.5) * size + o - x) - size / 2), Math.max(0, Math.abs((tz + 0.5) * size + o - z) - size / 2));
    for (let r = 0; r <= Math.ceil(R / S2) + 1 && made < 3; r++) for (let i = -r; i <= r && made < 3; i++) for (let j = -r; j <= r && made < 3; j++) {
      if (Math.max(Math.abs(i), Math.abs(j)) !== r) continue;
      const tx = Math.floor(x / S2) + i, tz = Math.floor(z / S2) + j; if (tx < 0 || tz < 0 || tx >= n2 || tz >= n2 || near(S2, tx, tz, half) > R) continue;
      const k = '2,' + tx + ',' + tz; if (this.tiles.has(k)) continue;
      const o = new THREE.Group(); o.add(this._land(gridMesh(this.grid, tx, tz, CELLS, this.pal), this.mat.land[2], tx * S2 + half, tz * S2 + half)); this.group.add(o); this.tiles.set(k, { lv: 2, x: tx, z: tz, group: o }); made++;
    }
    // ---- the finer ground and the towns: asked for, nearest first
    const reach = [vd + 230, Math.min(900, R)], [s0, s1] = this.base.tile, want = [];
    if (this.busy < AT_ONCE) {
      for (const lv of [0, 1]) {
        const s = lv ? s1 : s0, q = reach[lv], N = Math.ceil(this.base.size / s);
        for (let tx = Math.max(0, Math.floor((x - q) / s)); tx <= Math.min(N - 1, Math.floor((x + q) / s)); tx++) for (let tz = Math.max(0, Math.floor((z - q) / s)); tz <= Math.min(N - 1, Math.floor((z + q) / s)); tz++) {
          const d = near(s, tx, tz); if (d > q) continue;
          const e = this.tiles.get(lv + ',' + tx + ',' + tz); if (e && (e.group || e.none || e.wait > this.t)) continue;
          if (lv === 0 && Math.hypot(Math.abs((tx + 0.5) * s - x) + s / 2, Math.abs((tz + 0.5) * s - z) + s / 2) < vd * 0.7) continue;       // (all of it under the loaded world)
          want.push([lv ? d + 260 : d, 0, lv, tx, tz]);
        }
      }
      for (const t of this.towns.values()) { const d = Math.max(0, Math.hypot(t.x - x, t.z - z) - t.r); if (d < R && t.got !== t.v && t.wait <= this.t) want.push([d * 0.6, 1, t]); }
      want.sort((a, b) => a[0] - b[0]); this.settled = !want.length && !made && ![...this.tiles.values()].some((e) => !e.group && !e.none);
      for (const q of want) { if (this.busy >= AT_ONCE) break; if (q[1]) this._town(q[2]); else this._tile(q[2] + ',' + q[3] + ',' + q[4], q[2], q[3], q[4]); }
    }
    // ---- what is far behind is let go
    if ((this.frame = (this.frame || 0) + 1) % 20 === 0) {
      for (const e of this.tiles.values()) if (e.box) this._enough(e.box, x, z); for (const t of this.towns.values()) if (t.mesh) this._enough(t.mesh, x, z);
    }
    if (this.frame % 60 === 0) {
      for (const [k, e] of this.tiles) {
        const s = e.lv === 2 ? S2 : this.base.tile[e.lv], lim = e.lv === 2 ? R + S2 : reach[e.lv] + s; if (near(s, e.x, e.z, e.lv === 2 ? half : 0) <= lim || e.wait === Infinity) continue;
        if (e.group) { this._drop(e.group); if (e.lv < 2) this.dirty = true; } this.tiles.delete(k);
      }
    }
    if (this.t - this.checked > TOWNS_EVERY) { this.checked = this.t; apiGet('far/base').then((b) => { if (!this.disposed && b && b.towns) this._towns(b.towns); }).catch(() => {}); }
    if (this.dirty || mk !== this.maskOf) { this.dirty = false; this.maskOf = mk; this._mask(cx, cz); }
  }

  stats() { let a = [0, 0, 0], b = 0, n = 0; for (const e of this.tiles.values()) if (e.group) { a[e.lv]++; e.group.traverse((m) => { if (m.geometry && m.geometry.instanceCount !== Infinity && m.geometry.instanceCount) b += m.geometry.instanceCount; }); } for (const t of this.towns.values()) if (t.mesh) { n++; b += t.mesh.geometry.instanceCount; } return { tiles: a, towns: n, boxes: b, busy: this.busy }; }

  dispose() {
    this.disposed = true; for (const f of this.offs || []) f();
    for (const e of this.tiles.values()) if (e.group) this._drop(e.group); for (const t of this.towns.values()) if (t.mesh) this._drop(t.mesh);
    if (this.sea) this._drop(this.sea); this.tiles.clear(); this.towns.clear(); if (this.maskTex) this.maskTex.dispose();
    if (this.group.parent) this.group.parent.remove(this.group);
  }
}
