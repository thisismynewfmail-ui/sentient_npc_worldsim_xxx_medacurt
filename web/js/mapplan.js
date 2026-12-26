// The land as a deck plan: what the world map lays under its towns and roads. The server's map picture (one point for every
// 16 or 32 blocks, coloured by biome and shaded by its hills) is read back into land and water, kinds of country and relief,
// and drawn the way a ship's plan is - black water ruled in blue, dark teal land with its coast a bright chamfered line, thin
// lines where one kind of country meets another, and small marks for woods, mountains, dunes and waste. The coast and the
// borders are kept as paths, so they stay sharp however near the map is brought.
//
//   landPlan(img)              reads the picture (once for each picture the server sends)
//   drawPlan(g, plan, view)    lays it under the map; view: {w, h, toX, toY, scale, size}
//   planColour(rgb)            a colour of the world itself - a roof, a lawn - as the plan shows it (the blocks round you)
import { circuitTile } from './minimap.js';

// the server's colours (sentient/world/worldmap.py BIOME_INFO), and what the plan makes of each: its colour, its border
// group, the mark it is strewn with
const LAND = [
  ['ocean', [40, 82, 170], null], ['deep_ocean', [28, 60, 140], null], ['river', [54, 108, 200], null],
  ['beach', [222, 210, 160], '#2c5a49', 1], ['plains', [122, 172, 80], '#0b4a3a', 2], ['meadow', [140, 186, 92], '#0f5542', 2],
  ['forest', [70, 130, 56], '#073a2b', 3, 'tree'], ['birch_forest', [104, 150, 72], '#0a4534', 3, 'tree'], ['dark_forest', [46, 92, 40], '#042a1f', 4, 'tree'],
  ['taiga', [70, 110, 90], '#0a3c40', 5, 'pine'], ['tundra', [226, 236, 240], '#2b6a70', 6, 'dot'], ['snowy_peaks', [244, 248, 250], '#4b8d97', 7, 'peak'],
  ['mountains', [128, 128, 128], '#2b4b50', 7, 'peak'], ['desert', [228, 206, 140], '#5a4a1e', 8, 'dune'], ['savanna', [176, 170, 90], '#3d4a20', 9, 'dot'],
  ['jungle', [40, 130, 40], '#05452a', 4, 'tree'], ['swamp', [76, 96, 60], '#1a3a27', 10, 'reed'], ['wasteland', [110, 96, 86], '#33312f', 11, 'waste'],
  ['autumn_forest', [196, 112, 46], '#5a3512', 12, 'tree'], ['cherry_grove', [232, 166, 196], '#592c49', 13, 'tree'], ['snowy_taiga', [196, 214, 210], '#285d64', 6, 'pine'],
  ['giant_taiga', [58, 92, 64], '#08382e', 5, 'pine'], ['alpine_meadow', [150, 176, 110], '#1d5a49', 2], ['badlands', [196, 110, 60], '#5c3214', 14, 'waste'],
  ['highlands', [132, 150, 96], '#2a5441', 2, 'dot'], ['tropical_beach', [238, 222, 170], '#2c5a49', 1], ['volcanic', [62, 52, 52], '#2c1517', 15, 'waste'],
  ['bamboo_forest', [96, 168, 64], '#0c5a34', 3, 'tree'],
].map(([name, rgb, col, group, mark]) => ({ name, rgb, col: col && [1, 3, 5].map((i) => parseInt(col.slice(i, i + 2), 16)), group: group || 0, mark, dir: unit(rgb), lum: lumOf(rgb) }));
const RIVER = 2;
function unit([r, g, b]) { const l = Math.hypot(r, g, b) || 1; return [r / l, g / l, b / l]; }
function lumOf([r, g, b]) { return r * 0.3 + g * 0.59 + b * 0.11; }

// which kind of country a point of the picture is, and how the light lies on it (1: level ground): the same hue, near
// enough as bright
const memo = new Map();
function read(r, g, b) {
  const key = (r << 16) | (g << 8) | b;
  let v = memo.get(key);
  if (v !== undefined) return v;
  const d = unit([r, g, b]), L = lumOf([r, g, b]);
  let best = 0, bd = Infinity;
  for (let i = 0; i < LAND.length; i++) {
    const q = LAND[i], hue = (d[0] - q.dir[0]) ** 2 + (d[1] - q.dir[1]) ** 2 + (d[2] - q.dir[2]) ** 2, k = L / q.lum;
    const off = k < 0.55 ? 0.55 - k : k > 1.35 ? k - 1.35 : 0, s = hue + off * off * 0.12 + Math.abs(k - 1) * 0.004;
    if (s < bd) { bd = s; best = i; }
  }
  v = [best, Math.max(0.45, Math.min(1.6, L / LAND[best].lum))];
  if (memo.size < 60000) memo.set(key, v);
  return v;
}

export function landPlan(img) {
  const W = img.naturalWidth || img.width, H = img.naturalHeight || img.height;
  const c = document.createElement('canvas');
  c.width = W; c.height = H;
  const g = c.getContext('2d', { willReadFrequently: true });
  g.drawImage(img, 0, 0);
  const px = g.getImageData(0, 0, W, H), d = px.data, N = W * H;
  const kind = new Uint8Array(N), light = new Float32Array(N);
  for (let i = 0; i < N; i++) { const [k, s] = read(d[i * 4], d[i * 4 + 1], d[i * 4 + 2]); kind[i] = k; light[i] = s; }
  // water: the sea, and lakes - rivers one point wide are left to the lines the map draws for them
  const wet = (x, y) => x < 0 || y < 0 || x >= W || y >= H || kind[y * W + x] <= RIVER;
  const water = new Uint8Array(N);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    if (!wet(x, y)) continue;
    let in4 = false;
    for (const [ox, oy] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) if (wet(x + ox, y + oy) && wet(x + ox + 1, y + oy) && wet(x + ox, y + oy + 1) && wet(x + ox + 1, y + oy + 1)) { in4 = true; break; }
    if (in4) water[y * W + x] = 1;
  }
  // (a point of river on land takes the country round it)
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = y * W + x;
    if (kind[i] > RIVER || water[i]) continue;
    const n = new Map();
    for (let q = -2; q <= 2; q++) for (let p = -2; p <= 2; p++) { const X = x + p, Y = y + q; if (X < 0 || Y < 0 || X >= W || Y >= H) continue; const k = kind[Y * W + X]; if (k > RIVER) n.set(k, (n.get(k) || 0) + 1); }
    let bk = 4, bn = 0;
    for (const [k, v] of n) if (v > bn) { bn = v; bk = k; }
    kind[i] = bk; light[i] = 1;
  }
  // the land's own colours, blown up smooth, strewn with their marks
  for (let i = 0; i < N; i++) {
    const q = LAND[kind[i]], col = q.col || [6, 54, 44], s = 0.55 + 0.55 * light[i] ** 1.7;
    d[i * 4] = Math.min(255, col[0] * s); d[i * 4 + 1] = Math.min(255, col[1] * s); d[i * 4 + 2] = Math.min(255, col[2] * s); d[i * 4 + 3] = 255;
  }
  g.putImageData(px, 0, 0);
  const S = Math.max(2, Math.min(12, Math.floor(2048 / Math.max(W, H))));
  const base = document.createElement('canvas');
  base.width = W * S; base.height = H * S;
  const b = base.getContext('2d');
  b.imageSmoothingEnabled = true; b.imageSmoothingQuality = 'high';
  b.drawImage(c, 0, 0, W * S, H * S);
  marks(b, kind, light, water, W, H, S);
  return { W, H, base, land: new Path2D(outline(water, W, H)), borders: new Path2D(borders(kind, water, W, H)) };
}

// small marks, one here and there: a tree, a pine, a peak, a dune, reeds, broken ground
function marks(g, kind, light, water, W, H, S) {
  let s = 1234567;
  const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  g.lineWidth = Math.max(1, S * 0.13); g.lineCap = 'butt'; g.lineJoin = 'miter';
  const M = {
    tree: (x, y, u) => { g.moveTo(x - u, y); g.lineTo(x, y - u * 1.1); g.lineTo(x + u, y); },
    pine: (x, y, u) => { g.moveTo(x, y + u * 0.7); g.lineTo(x, y - u); g.moveTo(x - u * 0.7, y - u * 0.1); g.lineTo(x, y - u); g.lineTo(x + u * 0.7, y - u * 0.1); },
    peak: (x, y, u) => { g.moveTo(x - u * 1.5, y + u); g.lineTo(x - u * 0.2, y - u); g.lineTo(x + u * 0.5, y + u * 0.1); g.lineTo(x + u, y - u * 0.3); g.lineTo(x + u * 1.8, y + u); },
    dune: (x, y, u) => { g.moveTo(x - u * 1.4, y); g.lineTo(x - u * 0.4, y - u * 0.5); g.lineTo(x + u * 1.4, y); },
    reed: (x, y, u) => { g.moveTo(x - u * 1.2, y); g.lineTo(x + u * 1.2, y); g.moveTo(x - u * 0.4, y); g.lineTo(x - u * 0.4, y - u); g.moveTo(x + u * 0.4, y); g.lineTo(x + u * 0.4, y - u * 0.7); },
    waste: (x, y, u) => { g.moveTo(x - u, y - u * 0.5); g.lineTo(x, y); g.lineTo(x - u * 0.3, y + u * 0.7); g.moveTo(x, y); g.lineTo(x + u, y + u * 0.2); },
    dot: (x, y, u) => { g.moveTo(x - u * 0.35, y); g.lineTo(x + u * 0.35, y); },
  };
  const HOW = { tree: 0.3, pine: 0.3, peak: 0.34, dune: 0.2, reed: 0.22, waste: 0.18, dot: 0.13 };
  const byCol = new Map();
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = y * W + x, q = LAND[kind[i]];
    if (water[i] || !q.mark || r() > HOW[q.mark]) continue;
    const L = byCol.get(q) || byCol.set(q, []).get(q);
    L.push([(x + 0.25 + r() * 0.5) * S, (y + 0.25 + r() * 0.5) * S, S * (q.mark === 'peak' ? 0.42 : 0.3) * (0.8 + r() * 0.5)]);
  }
  for (const [q, L] of byCol) {
    const c = q.col.map((v) => Math.min(255, Math.round(v * 1.9 + 34)));
    g.strokeStyle = `rgba(${c},.62)`;
    g.beginPath();
    for (const [x, y, u] of L) M[q.mark](x, y, u);
    g.stroke();
  }
}

// the edge of the land as closed rings, its corners cut: marching squares between the points of the picture
function outline(water, W, H) {
  const land = (x, y) => (x < 0 || y < 0 || x >= W || y >= H ? 0 : water[y * W + x] ? 0 : 1);
  const key = (x, y) => y * (2 * W + 6) + x;                   // (points in half steps)
  const next = new Map();
  const add = (x0, y0, x1, y1) => { const k = key(x0, y0); const L = next.get(k); if (L) L.push([x1, y1]); else next.set(k, [[x1, y1]]); };
  // a square between four points: its edges' middles are t, r, b, l; land kept on the right of the way
  for (let y = -1; y < H; y++) for (let x = -1; x < W; x++) {
    const a = land(x, y), b = land(x + 1, y), c = land(x + 1, y + 1), d = land(x, y + 1), k = a * 8 + b * 4 + c * 2 + d;
    if (!k || k === 15) continue;
    const X = 2 * x + 2, Y = 2 * y + 2, t = [X + 1, Y], r = [X + 2, Y + 1], m = [X + 1, Y + 2], l = [X, Y + 1];
    const E = { 1: [[m, l]], 2: [[r, m]], 3: [[r, l]], 4: [[t, r]], 5: [[t, l], [m, r]], 6: [[t, m]], 7: [[t, l]], 8: [[l, t]], 9: [[m, t]], 10: [[l, m], [r, t]], 11: [[r, t]], 12: [[l, r]], 13: [[m, r]], 14: [[l, m]] }[k];
    for (const [p, q] of E) add(p[0], p[1], q[0], q[1]);
  }
  const out = [];
  for (const [k, L] of next) {
    while (L.length) {
      const w = 2 * W + 6, sx = k % w, sy = (k - sx) / w, ring = [[sx, sy]];
      let [x, y] = L.pop();
      for (let n = 0; n < 1e6 && !(x === sx && y === sy); n++) { ring.push([x, y]); const Q = next.get(key(x, y)); if (!Q || !Q.length) break; [x, y] = Q.pop(); }
      if (ring.length < 4) continue;
      const pts = ring.filter((p, i) => { const a = ring[(i + ring.length - 1) % ring.length], b = ring[(i + 1) % ring.length]; return (p[0] - a[0]) * (b[1] - p[1]) !== (p[1] - a[1]) * (b[0] - p[0]); });
      out.push('M' + pts.map(([p, q]) => `${(p - 1) / 2} ${(q - 1) / 2}`).join('L') + 'Z');
    }
  }
  return out.join('');
}

// lines between two kinds of country, run together where they go on
function borders(kind, water, W, H) {
  const grp = (x, y) => (water[y * W + x] ? -1 : LAND[kind[y * W + x]].group), out = [];
  for (let y = 1; y < H; y++) for (let x = 0, from = -1; x <= W; x++) {
    const on = x < W && grp(x, y) >= 0 && grp(x, y - 1) >= 0 && grp(x, y) !== grp(x, y - 1);
    if (on && from < 0) from = x; else if (!on && from >= 0) { out.push(`M${from} ${y}H${x}`); from = -1; }
  }
  for (let x = 1; x < W; x++) for (let y = 0, from = -1; y <= H; y++) {
    const on = y < H && grp(x, y) >= 0 && grp(x - 1, y) >= 0 && grp(x, y) !== grp(x - 1, y);
    if (on && from < 0) from = y; else if (!on && from >= 0) { out.push(`M${x} ${from}V${y}`); from = -1; }
  }
  return out.join('');
}

// water: short blue strokes, row under row
let sea = null;
function seaTile() {
  if (sea) return sea;
  sea = document.createElement('canvas');
  sea.width = 56; sea.height = 28;
  const g = sea.getContext('2d');
  g.fillStyle = 'rgba(34,116,150,.32)';
  for (const [x, y, w] of [[2, 3, 18], [30, 3, 9], [44, 10, 10], [14, 10, 13], [4, 17, 8], [24, 17, 20], [50, 24, 6], [0, 24, 5], [34, 24, 8]]) g.fillRect(x, y, w, 1);
  return sea;
}

export function drawPlan(g, plan, { w, h, toX, toY, scale, size }) {
  const x0 = toX(0), y0 = toY(0), px = size * scale, k = px / plan.W;
  const pat = (tile, ox, oy, m) => { const p = g.createPattern(tile, 'repeat'); g.save(); g.translate(((ox % m) + m) % m - m, ((oy % m) + m) % m - m); g.fillStyle = p; g.fillRect(0, 0, w + 2 * m, h + 2 * m); g.restore(); };
  // past the edge of the world: circuitry
  g.fillStyle = '#000'; g.fillRect(0, 0, w, h);
  pat(circuitTile(168, 1, 9), x0, y0, 168);
  // the sea
  g.save();
  g.beginPath(); g.rect(x0, y0, px, px); g.clip();
  g.fillStyle = '#010b11'; g.fillRect(0, 0, w, h);
  pat(seaTile(), x0, y0, 56);
  g.restore();
  // the land, and its lines
  g.save();
  g.translate(x0, y0); g.scale(k, k);
  g.save();
  g.clip(plan.land, 'evenodd');
  g.imageSmoothingEnabled = true;
  g.drawImage(plan.base, 0, 0, plan.W, plan.H);
  g.strokeStyle = 'rgba(64,214,184,.17)'; g.lineWidth = 1 / k;
  g.stroke(plan.borders);
  g.strokeStyle = 'rgba(1,254,189,.16)'; g.lineWidth = 9 / k;
  g.stroke(plan.land);
  g.restore();
  g.lineJoin = 'miter';
  g.strokeStyle = 'rgba(47,191,180,.2)'; g.lineWidth = 6 / k; g.stroke(plan.land);
  g.strokeStyle = '#35c9b8'; g.lineWidth = 1.5 / k; g.stroke(plan.land);
  g.restore();
  g.strokeStyle = 'rgba(53,189,178,.45)'; g.lineWidth = 1; g.strokeRect(Math.round(x0) - 0.5, Math.round(y0) - 0.5, Math.round(px) + 1, Math.round(px) + 1);
}

// the world's own colours on the plan: most of it teal by how light it is, a little of what it was
export function planColour([r, g, b], k = 1) {
  const L = lumOf([r, g, b]) / 255;
  const mix = (t, v) => Math.max(0, Math.min(255, Math.round((t * 0.62 + v * 0.34) * k)));
  return `rgb(${mix(4 + L * 62, r)},${mix(34 + L * 170, g)},${mix(28 + L * 140, b)})`;
}
