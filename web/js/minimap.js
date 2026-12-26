// The deck plan in the corner of the HUD: what is round you, seen from above - north up, you in the middle.
//
// A slice through the loaded blocks at the height you stand at, drawn the way a ship's plan is: open floor dark and plain,
// walls as bright lines round it, what is lower than a wall (a table, a hedge, the next step of a hillside) dimmer, doors
// in amber, glass in ice blue, water ruled in blue, and circuitry behind everything that is solid. Climb a flight of
// stairs and the plan is that floor's. You are the red arrow; your party and your animals are always on it; anybody else
// only when you have seen them (a dot fades out where they were last in sight - it never tells you who is behind a wall).
// Your map marker shows as an amber star, at the plan's edge while it is farther off.
//
// The blocks are read anew when you step into another cell, change level, or every second or so (somebody may have built);
// between that only the finished picture moves. The map window's MINIMAP key takes it away or brings it back (kept in this
// browser); it is not drawn while a window, the overseer's view or anything else hides it.
import { T, WORLD_H as H } from './shapes.js';

const PX = 4;                      // px a block, at the HUD's own scale
export const MINI = { w: 188, h: 142 };
const STORE = 'rb_minimap';
const REREAD = 1100, FRAME = 66;   // ms: the blocks looked at again; the picture moved
const SEEN = 5;                    // s a dot stays after somebody was last in sight
const FAR = 30;                    // blocks: nobody farther is on it

// what a cell is to somebody standing at that height
const OPEN = 0, LOW = 1, WALL = 2, GLASS = 3, DOOR = 4, WATER = 5, DROP = 6, NONE = 7;

// circuitry: conductors and pads on black, as behind a deck plan. One tile, repeating (also the world map's backdrop)
const tiles = new Map();
export function circuitTile(size = 96, k = 1, seed = 5) {
  const key = size + '|' + k + '|' + seed;
  if (tiles.has(key)) return tiles.get(key);
  const c = document.createElement('canvas');
  c.width = c.height = Math.round(size * k);
  const g = c.getContext('2d');
  g.scale(k, k);
  let s = seed * 7919 + 11;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  const at = () => Math.floor(r() * size / 6) * 6 + 0.5;
  const COL = ['rgba(18,104,84,.5)', 'rgba(18,104,84,.32)', 'rgba(104,84,48,.36)', 'rgba(92,60,48,.3)', 'rgba(30,86,104,.36)'];
  g.lineWidth = 1;
  // (every run is drawn at the tile's other sides too, so that it goes on into the next one)
  const run = (pts, col) => {
    for (const ox of [-size, 0, size]) for (const oy of [-size, 0, size]) {
      g.strokeStyle = col;
      g.beginPath();
      pts.forEach(([x, y], i) => (i ? g.lineTo(x + ox, y + oy) : g.moveTo(x + ox, y + oy)));
      g.stroke();
      const [ex, ey] = pts[pts.length - 1];
      g.fillStyle = col;
      g.fillRect(ex + ox - 1.5, ey + oy - 1.5, 3, 3);
    }
  };
  for (let i = 0; i < size * size / 260; i++) {
    let x = at(), y = at();
    const pts = [[x, y]], n = 1 + Math.floor(r() * 3);
    let hz = r() < 0.5;
    for (let j = 0; j < n; j++) {
      const d = (1 + Math.floor(r() * 6)) * 6 * (r() < 0.5 ? -1 : 1);
      if (hz) x += d; else y += d;
      hz = !hz;
      pts.push([x, y]);
    }
    run(pts, COL[Math.floor(r() * COL.length)]);
  }
  tiles.set(key, c);
  return c;
}

export class MiniMap {
  constructor(game, el, canvas) {
    this.game = game;
    this.el = el;
    this.cv = canvas;
    this.g = canvas.getContext('2d');
    this.layer = document.createElement('canvas');
    this.lg = this.layer.getContext('2d');
    this.seen = new Map();          // id -> { x, z, t, col, r }: who has been seen, and where last
    this.on = true;
    try { this.on = localStorage.getItem(STORE) !== '0'; } catch (e) { /* private mode */ }
    this.el.classList.toggle('off', !this.on);
    this.resize(1);
  }

  // on or off (the map window's key), kept in this browser
  set(on) {
    this.on = !!on;
    this.el.classList.toggle('off', !this.on);
    this.at = null;
    try { localStorage.setItem(STORE, this.on ? '1' : '0'); } catch (e) { /* private mode */ }
  }

  // the picture's own pixels: one to one with the screen's at the HUD's scale, a block a whole number of them
  resize(s) {
    const dpr = Math.min(2, window.devicePixelRatio || 1), k = Math.max(0.5, s * dpr);
    this.k = k;
    this.cell = Math.max(2, Math.round(PX * k));
    this.cv.width = Math.round(MINI.w * k);
    this.cv.height = Math.round(MINI.h * k);
    this.nx = Math.ceil(this.cv.width / this.cell / 2) + 1;         // cells each way from yours
    this.nz = Math.ceil(this.cv.height / this.cell / 2) + 1;
    this.layer.width = (2 * this.nx + 1) * this.cell;
    this.layer.height = (2 * this.nz + 1) * this.cell;
    this.kind = new Uint8Array((2 * this.nx + 3) * (2 * this.nz + 3));
    this.pat = null;
    this.at = null;
  }

  // is it to be seen at all just now?
  _shown() {
    const g = this.game, cl = g.ui && g.ui.hud && g.ui.hud.classList;
    return this.on && !!g.player && !!g.player.ready && !!cl && !cl.contains('hidden') && !cl.contains('windowed') && !cl.contains('docked')
      && !(g.admin && g.admin.camOn) && !document.body.classList.contains('desk-on');
  }

  tick() {
    const now = performance.now();
    if (now - (this.t || 0) < FRAME) return;
    this.t = now;
    this._look(now / 1000);
    if (!this._shown()) return;
    const p = this.game.player.pos, x = Math.floor(p[0]), y = Math.floor(p[1] + 0.05), z = Math.floor(p[2]);
    const at = x + ',' + y + ',' + z;
    if (this.at !== at || now - this.read > REREAD) { this.at = at; this.read = now; this._read(x, y, z); this.cx = x; this.cz = z; }
    this._draw(p, now / 1000);
  }

  // who is in sight now goes on the plan; whoever is not, fades
  _look(t) {
    const g = this.game, E = g.entities && g.entities.map;
    if (!E || !g.player || !g.player.pos) return;
    const p = g.player.pos, me = g.playerId;
    for (const [id, e] of E) {
      const s = e.last;
      if (!s || !e.pos || id === me || (s.type !== 'npc' && s.type !== 'creature')) continue;
      if (Math.abs(e.pos[0] - p[0]) > FAR || Math.abs(e.pos[2] - p[2]) > FAR || Math.abs(e.pos[1] - p[1]) > 5) continue;
      const mine = !!s.party || s.owner === 'player';
      if (!mine && !(e.obj && e.obj.visible && !e.veiled && !e._deckHid && this._before(e.pos))) continue;
      let r = this.seen.get(id);
      if (!r) this.seen.set(id, (r = {}));
      r.x = e.pos[0]; r.z = e.pos[2]; r.t = t;
      r.col = s.dead ? '#5d6b68' : s.hostile ? '#ff3a5a' : mine ? '#7dd6f3' : s.type === 'creature' ? '#e8a13c' : '#01febd';
      r.r = s.type === 'creature' && (s.h || 1) < 0.8 ? 1.1 : 1.6;
    }
    for (const [id, r] of this.seen) if (t - r.t > SEEN || !E.has(id)) this.seen.delete(id);
  }

  // is a spot before your eyes (within the picture's width, near enough)?
  _before(q) {
    const g = this.game, p = g.player.pos, dx = q[0] - p[0], dz = q[2] - p[2], d = Math.hypot(dx, dz);
    if (d < 1.5) return true;
    const fx = -Math.sin(g.player.yaw), fz = -Math.cos(g.player.yaw);
    return (dx * fx + dz * fz) / d > 0.5;
  }

  // at(height): the block there, in the column of the cell in question (1 under the world, 0 above it, -1 where nothing is loaded)
  _kind(at, y) {
    const a = at(y + 1);
    if (a < 0) return NONE;
    const b = at(y), sa = T.shape[a], sb = T.shape[b];
    if (sa === 'door' || sb === 'door' || sb === 'gate') return DOOR;
    if (a > 0 && T.solid[a] && !T.leaves[a]) {
      if (T.pane[a] || sa === 'pane') return GLASS;
      return T.kit[a] || T.station[a] ? LOW : WALL;
    }
    if (T.liquid[b]) return WATER;
    if (b > 0 && T.solid[b] && !T.leaves[b]) return T.pane[b] || sb === 'pane' ? GLASS : LOW;
    const c = at(y - 1);
    if (T.liquid[c]) return WATER;
    if (c > 0 && T.solid[c]) return OPEN;
    for (let k = 2; k < 5; k++) { const q = at(y - k); if (T.liquid[q]) return WATER; if (q !== 0 && T.solid[q]) return k > 3 ? DROP : OPEN; }
    return DROP;
  }

  // the blocks round x, y, z made into the plan's picture
  _read(x, y, z) {
    const { nx, nz, cell: S, kind: K, lg: g } = this, W = 2 * nx + 3;
    // (a chunk at a time: this is done at every step one takes)
    const X0 = x - nx - 1, Z0 = z - nz - 1, NZ = 2 * nz + 3, C = this.game.world.chunks;
    let ids = null, o = 0;
    const at = (q) => (q < 0 ? 1 : q >= H ? 0 : ids === null ? -1 : ids[o + q]);
    for (let cx = X0 >> 4; cx <= (X0 + W - 1) >> 4; cx++) for (let cz = Z0 >> 4; cz <= (Z0 + NZ - 1) >> 4; cz++) {
      const c = C.get(cx + ',' + cz), x1 = Math.min(X0 + W, (cx + 1) << 4), z1 = Math.min(Z0 + NZ, (cz + 1) << 4);
      ids = (c && c.ids) || null;
      for (let zz = Math.max(Z0, cz << 4); zz < z1; zz++) for (let xx = Math.max(X0, cx << 4); xx < x1; xx++) { o = (((xx & 15) << 4) | (zz & 15)) * H; K[(zz - Z0) * W + xx - X0] = this._kind(at, y); }
    }
    const LW = this.layer.width, LH = this.layer.height;
    if (!this.pat) this.pat = g.createPattern(circuitTile(96, Math.max(1, Math.round(this.k)), 5), 'repeat');
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.fillStyle = '#000';
    g.fillRect(0, 0, LW, LH);
    // (the circuitry belongs to the place, not to you: it goes by as you walk)
    const ox = -(((x - nx) * S) % this.pat96()), oz = -(((z - nz) * S) % this.pat96());
    g.save();
    g.translate(ox, oz);
    g.fillStyle = this.pat;
    g.fillRect(-ox - this.pat96(), -oz - this.pat96(), LW + 2 * this.pat96(), LH + 2 * this.pat96());
    g.restore();
    const FILL = { [OPEN]: '#03110d', [LOW]: '#041e17', [DOOR]: '#2a1704', [WATER]: '#031d2b', [GLASS]: '#0b2a33', [DROP]: '#010605' };
    for (let j = 1; j < 2 * nz + 2; j++) for (let i = 1; i < W - 1;) {      // (as long a stretch as is alike in one go)
      const c = K[j * W + i], i0 = i; do i++; while (i < W - 1 && K[j * W + i] === c);
      const f = FILL[c];
      if (f) { g.fillStyle = f; g.fillRect((i0 - 1) * S, (j - 1) * S, (i - i0) * S, S); }
    }
    // water ruled in blue, a drop dotted
    g.fillStyle = '#0d4f6b';
    const lw = Math.max(1, Math.round(this.k * 0.8));
    for (let j = 1; j < 2 * nz + 2; j++) for (let i = 1; i < W - 1; i++) {
      const c = K[j * W + i];
      if (c === WATER && ((z + j - nz - 1) & 1)) g.fillRect((i - 1) * S, (j - 1) * S + (S >> 1), S, lw);
    }
    // the lines: where what is walked on meets what is not
    const solid = (c) => (c === WALL || c === NONE ? 2 : c === GLASS ? 3 : c === LOW ? 1 : 0);
    const lines = { wall: [], glass: [], low: [], water: [], drop: [] };
    for (let j = 0; j < 2 * nz + 2; j++) for (let i = 0; i < W - 1; i++) {
      const a = K[j * W + i];
      for (const [di, dj] of [[1, 0], [0, 1]]) {
        const b = K[(j + dj) * W + i + di];
        if (a === b) continue;
        const p = solid(a), q = solid(b), L = [i, j, di];
        if (a === NONE || b === NONE) lines.drop.push(L);
        else if (p !== q && (p >= 2 || q >= 2)) (p === 3 || q === 3 ? (p === 2 || q === 2 ? lines.wall : lines.glass) : lines.wall).push(L);
        else if (p !== q) lines.low.push(L);
        else if (a === WATER || b === WATER) lines.water.push(L);
        else if (a === DROP || b === DROP) lines.drop.push(L);
      }
    }
    const COL = { drop: '#0a3d30', low: '#0d6a54', water: '#1c86a6', glass: '#6bf0f9', wall: '#2fe8c0' };
    for (const k of ['drop', 'low', 'water', 'glass', 'wall']) {
      g.fillStyle = COL[k];
      const w = k === 'wall' || k === 'glass' ? Math.max(1, Math.round(this.k * 1.15)) : lw;
      for (const [i, j, di] of lines[k]) {
        if (di) g.fillRect(i * S - (w >> 1), (j - 1) * S - (w >> 1), w, S + w); else g.fillRect((i - 1) * S - (w >> 1), j * S - (w >> 1), S + w, w);
      }
    }
    // a door: an amber bar in its frame
    g.fillStyle = '#ffb84a';
    const d = Math.max(1, Math.round(S * 0.32));
    for (let j = 1; j < 2 * nz + 2; j++) for (let i = 1; i < W - 1; i++) {
      if (K[j * W + i] !== DOOR) continue;
      const across = solid(K[j * W + i - 1]) >= 2 || solid(K[j * W + i + 1]) >= 2;
      if (across) g.fillRect((i - 1) * S, (j - 1) * S + ((S - d) >> 1), S, d); else g.fillRect((i - 1) * S + ((S - d) >> 1), (j - 1) * S, d, S);
    }
  }
  pat96() { return 96 * Math.max(1, Math.round(this.k)); }

  _draw(p, t) {
    const { g, cv, k, cell: S } = this, w = cv.width, h = cv.height;
    const X = (x) => w / 2 + (x - p[0]) * S, Z = (z) => h / 2 + (z - p[2]) * S;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.drawImage(this.layer, Math.round(X(this.cx - this.nx)), Math.round(Z(this.cz - this.nz)));
    // the way you look: a wedge of light
    const yaw = this.game.player.yaw, a = -Math.PI / 2 - yaw, R = 17 * S / 2;
    const cone = g.createRadialGradient(w / 2, h / 2, 2, w / 2, h / 2, R);
    cone.addColorStop(0, 'rgba(1,254,189,.34)'); cone.addColorStop(1, 'rgba(1,254,189,0)');
    g.fillStyle = cone;
    g.beginPath(); g.moveTo(w / 2, h / 2); g.arc(w / 2, h / 2, R, a - 0.62, a + 0.62); g.closePath(); g.fill();
    // who is there
    for (const r of this.seen.values()) {
      const x = X(r.x), z = Z(r.z);
      if (x < 0 || z < 0 || x > w || z > h) continue;
      g.globalAlpha = Math.max(0, 1 - (t - r.t) / SEEN);
      g.fillStyle = '#000';
      g.beginPath(); g.arc(x, z, (r.r + 1) * k, 0, Math.PI * 2); g.fill();
      g.fillStyle = r.col;
      g.beginPath(); g.arc(x, z, r.r * k, 0, Math.PI * 2); g.fill();
    }
    g.globalAlpha = 1;
    // your marker, at the edge while it is farther off
    const mk = this.game.marker;
    if (mk) {
      const m = 8 * k, dx = X(mk.x) - w / 2, dz = Z(mk.z) - h / 2;
      const f = Math.min(1, (w / 2 - m) / Math.max(1e-6, Math.abs(dx)), (h / 2 - m) / Math.max(1e-6, Math.abs(dz)));
      const x = w / 2 + dx * f, z = h / 2 + dz * f, q = 5.4 * k;
      g.beginPath();
      for (let i = 0; i < 8; i++) { const b = i * Math.PI / 4 - Math.PI / 2, l = i % 2 ? q * 0.38 : q; g.lineTo(x + Math.cos(b) * l, z + Math.sin(b) * l); }
      g.closePath();
      g.lineWidth = 2.4 * k; g.strokeStyle = '#000'; g.stroke();
      g.fillStyle = '#ffb84a'; g.fill();
    }
    // north is up
    g.fillStyle = '#13e9b1'; g.font = `${Math.round(8.5 * k)}px Michroma, Electrolize, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'top';
    g.fillText('N', w / 2, 3 * k);
    // you
    g.save();
    g.translate(w / 2, h / 2);
    g.rotate(-yaw);
    g.beginPath(); g.moveTo(0, -5.6 * k); g.lineTo(3.9 * k, 4.2 * k); g.lineTo(0, 2 * k); g.lineTo(-3.9 * k, 4.2 * k); g.closePath();
    g.lineWidth = 2.2 * k; g.lineJoin = 'miter'; g.strokeStyle = '#000'; g.stroke();
    g.fillStyle = '#ff2f4e'; g.fill();
    g.lineWidth = 0.9 * k; g.strokeStyle = '#ffd9d0'; g.stroke();
    g.restore();
  }

  dispose() { this.seen.clear(); this.layer.width = this.layer.height = 1; this.game = { ui: null }; }
}
