p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)
sub("""  let n = 0;
  for (const g of [0, 1]) {
    const X = (a)""", """  let n = 0;
  if (!L.solid(-0.5, o.ys + 0.3, s) || !L.solid(w + 0.5, o.ys + 0.3, s)) return null;     // (half an arch would hang in the air)
  for (const g of [0, 1]) {
    const X = (a)""")
sub("""    if (!L.solid(out, o.ys + 0.3, s)) continue;
""", "")
sub("sec: WEDGE.map((q) => [-q[0], q[1], q[2]]), e0: 0.7", "sec: WEDGE, e0: 0.7")
sub(" B.meter.rings = (B.meter.rings || 0) + 1;", "")
sub("yield* flight(B, lane(B, x0, z0, x1, z1, x1 - x0 < z1 - z0 && h.id !== 'ramp_foot' ? [0, 0, 1] : [-1, 0, 0]), y1, y0,", "yield* flight(B, lane(B, x0, z0, x1, z1, [-1, 0, 0]), y1, y0,")
a = s.index("// ------------------------------------------------------------------------------------------------- the table")
s = s[:a] + r'''// ------------------------------------------------------------------------------------------------- the great rooms
// how far the wall is from (x, z) along a bearing at height y (metres), or 0
function reach(c, x, z, a, y, r0, r1) { const dx = cos(a), dz = sin(a), Y = floor(y); for (let r = r0; r < r1; r += 0.05) if (c.solid(floor(x + dx * r), Y, floor(z + dz * r))) return r; return 0; }
// an organ pipe standing on p (or hanging from it: len < 0): foot, mouth, body and lip
const PIPE = [[0, 0.62, 0.5], [0.08, 1, 1], [0.2, 1, 1], [0.215, 0.7, 0.35], [0.25, 0.7, 0.35], [0.265, 1, 1], [0.94, 1, 1], [0.955, 1.22, 1], [1, 1.22, 0.8], [1, 0.8, 0.15]];
const pipeGeo = (n) => () => sketch((b, name) => b.loft(name, rail(PIPE.map((q) => [0, q[0], 0]), [0, 0, 1]), ringSec(n), (t, i) => PIPE[i][1], { ao: (i) => PIPE[i][2] }));
function pipe(B, p, len, r) { B.kit('pipe', 'bone', pipeGeo(B.low ? 5 : 8)); return B.put('pipe', mat(p, len < 0 ? [[-1, 0, 0], [0, -1, 0], [0, 0, 1]] : [[1, 0, 0], UP, [0, 0, 1]], [r, abs(len), r])); }

// ---- the Shelf Wards: two storeys of niches down either wall. Organ pipes stand between the niches, each niche has its hood of bone, a toothed
// edge and a rail of ribs run along the catwalks, and the vault's ribs meet on a hanging keel: a long nave with cold light from its walls
const COLD = [0.8, 0.95, 1];
function* shelf(B, h) {
  const [x0, f, z0, x1, y1, z1] = h.box, c = B.cells, low = B.low, xm = (x0 + x1 + 1) / 2, zm = (z0 + z1) >> 1, col = COLD, slabs = [];
  for (let y = f + 1; y < y1; y++) if (c.solid(x0, y, zm) && c.open(x0, y + 1, zm) && c.open(x0, y - 1, zm)) slabs.push(y);
  let W = 1; if (slabs.length) while (W < 5 && c.solid(x0 + W, slabs[0], zm)) W++;
  B.glow = col; B.amb = 0.025;
  const side = (g, z, y = 0) => (g ? mat([x1 + 1, y, z], [[-1, 0, 0], UP, [0, 0, -1]]) : mat([x0, y, z], [[1, 0, 0], UP, [0, 0, 1]])), wall = (g) => (g ? x1 + 1 : x0 - 1);
  const feet = [f, ...slabs.map((y) => y + 1)], last = feet[feet.length - 1], bone = (z) => c.at(x0 - 1, y1 - 1, z) === CLS.BONE || c.at(x1 + 1, y1 - 1, z) === CLS.BONE;
  const hoods = [], posts = [], pillars = [], edges = [];
  for (let z = z0; z <= z1; z++) for (const g of [0, 1]) {
    feet.forEach((y, k) => {
      if (c.open(wall(g), y, z) && c.open(wall(g), y + 1, z) && c.solid(wall(g), y + 2, z) && !c.open(wall(g), y, z + 1) && !c.open(wall(g), y, z - 1)) {
        (y === last ? hoods : posts).push(side(g, z + 0.5, y)); B.lamp([g ? x1 + 0.6 : x0 + 0.4, y + 1.4, z + 0.5], 1.5, 0.5);
      }
    });
    if (!bone(z) && bone(z - 1) && bone(z + 1) && c.solid(wall(g), f + 1, z) && c.solid(wall(g), last + 1, z)) pillars.push(side(g, z + 0.5));
  }
  for (const y of slabs) for (let z = z0; z + 1 <= z1; z += 2) for (const g of [0, 1]) {
    const x = g ? x1 + 1 - W : x0 + W - 1, o = g ? x - 1 : x + 1;
    if ([z, z + 1].every((q) => c.at(x, y + 1, q) === CLS.BARS && c.open(o, y, q))) edges.push(side(g, g ? z + 2 : z, y));
  }
  yield;
  const Tu = [1, 0, 0], Tz = [0, 0, 1], halves = [-1, 1];
  yield* B.module('hood', hoods, function* (b) {
    for (const g of halves) rib(b, 'bone', [[0.1, 0, 0.66 * g], [0.1, 1.1, 0.66 * g], [0.1, 2, 0.64 * g], [0.12, 2.44, 0.46 * g], [0.14, 2.8, 0.18 * g], [0.15, 3.05, 0]], 0.1, 0.085, Tu, { e0: 1.2, e1: 0.8, sec: S6, col });
    blade(b, 'bone', [0.14, 2.7, 0], [0.24, 3.5, 0], 0.1, 0.03, 0.06, Tz, { lift: Tu, n: 2, col });
    sheet(b, 'glowSoft', [0.24, 2.42, 0], Tz, UP, 0.42, 0.42, col, 0.75); yield;
  });
  yield* B.module('post', posts, function* (b) { for (const g of halves) rib(b, 'bone', [[0.1, 0, 0.64 * g], [0.1, 1, 0.64 * g], [0.13, 1.7, 0.62 * g], [0.17, 1.98, 0.56 * g]], 0.1, 0.085, Tu, { e0: 1.2, e1: 1.3, sec: S6, col }); sheet(b, 'glowSoft', [0.05, 1.8, 0], Tz, UP, 0.5, 0.3, col, 0.3); yield; });
  // three pipes between two niches, through every storey
  yield* B.module('pillar', pillars, function* (b) {
    for (let k = 0; k < feet.length; k++) {
      const y = feet[k], top = k + 1 < feet.length ? feet[k + 1] - 1 : min(y + 3.2, y1 + 0.2), H = top - y;
      for (const [t, q, r] of low ? [[0, 1, 0.12]] : [[-0.23, k + 1 < feet.length ? 1 : 0.8, 0.085], [0, 1, 0.115], [0.23, k + 1 < feet.length ? 1 : 0.88, 0.085]]) {
        b.loft('bone', rail(PIPE.map((v) => [0.14, y + v[0] * H * q, t]), Tz), ringSec(low ? 5 : 7), (u, i) => r * PIPE[i][1], { ao: (i) => PIPE[i][2], col }); yield;
      }
    }
  });
  // the catwalk's edge, two metres of it: a dark ribbed fascia with bone teeth, ribs bowed out to a hand rail
  yield* B.module('edge', edges, function* (b) {
    const n = low ? 2 : 4, R = []; for (let i = 0; i < n; i++) R.push([i / n * 2, 0.8], [(i + 0.2) / n * 2, 1], [(i + 0.8) / n * 2, 1]); R.push([2, 0.8]);
    const E = [[0.01, 0.99], [0.2, 0.93], [0.27, 0.6], [0.2, 0.2], [0.01, 0.03]];
    b.skin('chitin', R.length, E.length, (i, j) => [W + E[j][0] * R[i][1], E[j][1], R[i][0], R[i][1] < 1 ? 0.35 : 1], { col, gi: 0.4 }); yield;
    for (let i = 0; i < n; i++) { const t = (i + 0.5) / n * 2; blade(b, 'bone', [W + 0.17, 0.92, t], [W + 0.25, 0.04, t], 0.05, 0.02, 0.06, Tz, { lift: Tu, bow: 0.02, n: 2, col }); rib(b, 'bone', [[W + 0.05, 0.98, t], [W + 0.24, 1.25, t], [W + 0.26, 1.6, t], [W + 0.02, 1.92, t], [W - 0.45, 2.08, t]], 0.045, 0.05, Tz, { sec: S5, e0: 1.2, e1: 0.9, col }); yield; }
    hose(b, 'bone', [[W - 0.5, 2.08, 0], [W - 0.5, 2.08, 2]], [0.055, 0.08], 0.25, UP, { cut: 0.86, col }); yield;
  });
  // the vault: a rib from every pillar to the keel, a slighter one between; under the keel a second, tied to it
  const ys = min(last + 3.04, y1 + 0.2), top = (x, z) => { const y = c.top(floor(x), z, y1, f + 3); return y === y ? y : y1 + 1; };
  for (let z = z0; z <= z1; z++) {
    const big = !bone(z), Z = z + 0.5; if (low && !big) continue;
    for (const g of [0, 1]) {
      const wx = g ? x1 + 1 : x0, sg = g ? -1 : 1; if (!c.solid(wall(g), floor(ys + 0.4), z)) continue;
      const pts = []; for (let i = 0; i <= 8; i++) { const t = i / 8, x = lerp(wx + sg * 0.14, xm, 1 - cos(t * PI / 2)); pts.push([x, min(lerp(ys, y1 + 0.8, 0.9 * sin(t * PI / 2) + 0.1 * t), top(x, z) - 0.15), Z]); }
      if (big) hose(B, 'bone', pts, (t) => [0.15, 0.17 - 0.04 * t], 0.5, [0, 0, g ? -1 : 1], { sec: WEDGE, col }); else rib(B, 'chitin', pts, 0.09, 0.08, Tz, { e0: 1, e1: 1, sec: S4, col });
      if (due(B)) yield;
      if (big && !low) blade(B, 'bone', [xm - sg * 1.5, top(xm - sg * 1.5, z) - 0.25, Z], [xm - sg * 0.05, y1 - 0.55, Z], 0.08, 0.05, 0.07, Tz, { bow: -0.18, col });
    }
    if (big && z + 1 < z1) { hose(B, 'chitin', [[xm, y1 + 0.78, Z], [xm, y1 + 0.78, Z + 2]], [0.13, 0.17], 0.25, Tu, { col }); if (!low) hose(B, 'bone', [[xm, y1 - 0.6, Z], [xm, y1 - 0.6, Z + 2]], [0.1, 0.13], 0.34, Tu, { col }); if (due(B)) yield; }
    if (z % 8 === 1) B.lamp([xm, y1 - 0.8, Z], 3.4, 0.4);
  }
  // the far end: ribs rising from a boss over the bridge, a pale light behind them
  for (const [z, d] of [[z0, -1], [z1, 1]]) {
    if (!c.solid(floor(xm), last + 2, z + d)) continue;
    const Z = d < 0 ? z + 0.14 : z + 0.86, y = last + 3.1;
    for (let i = 0; i < 7; i++) { const a = (i + 0.5) / 7 * PI, r = min(3.6, 1.7 + 1.1 * sin(a)); if (!blade(B, 'bone', [xm + cos(a) * 0.3, y + sin(a) * 0.3, Z], [xm + cos(a) * r * 1.35, min(y + sin(a) * r, y1 + 0.7), Z], 0.12, 0.05, 0.08, Tz, { col })) continue; if (due(B)) yield; }
    drum(B, 'bone', [xm, y, Z], Tz, UP, 0.34, 0.24, { col }); sheet(B, 'glowSoft', [xm, y + 0.4, Z - d * 0.1], Tu, UP, 2.6, 2, col, 0.4); B.lamp([xm, y + 0.4, Z - d], 3, 0.8);
  }
}
shelf.free = true;

// ---- the Bell-Well: a cage of rods round the open middle, hung between a crown ring and the balcony's rail, the dome's ribs on its shoulders
const BRONZE = [1, 0.66, 0.3];
function* bellWell(B, h) {
  const [x0, f, z0, x1, y1, z1] = h.box, c = B.cells, low = B.low, X = (x0 + x1) / 2 + 0.5, Z = (z0 + z1) / 2, Zc = floor(Z) === Z ? Z : Z + 0.0, col = BRONZE, T = [0, 0, 1], n = low ? 8 : 16;
  let slab = 0, hand = 0; for (let y = f + 1; y < y1 - 1; y++) if (c.solid(floor(X + 3.6), y, floor(Zc)) && c.open(floor(X + 3.6), y + 1, floor(Zc))) { slab = y; break; }
  if (!slab) return;
  for (let y = slab + 1; y < slab + 4; y++) if (c.at(floor(X + 2.1), y, floor(Zc)) === CLS.BARS) hand = y + 1;
  B.glow = col; B.amb = 0.025; B.lamp([X, y1 - 1, Zc], 5, 1.2); B.lamp([X, slab + 0.4, Zc], 4, 0.5);
  const ring = function* (name, r, y, w, pitch, k = 8) { for (let q = 0; q < k; q++) { const P = []; for (let i = 0; i <= 4; i++) { const a = (q + i / 4) / k * TAU; P.push([X + cos(a) * r, y, Zc + sin(a) * r]); } hose(B, name, P, w, pitch, UP, { col, gi: 0.5 }); if (due(B)) yield; } };
  yield* ring('metal', 2.42, slab + 1.2, [0.13, 0.17], 0.3);
  yield* ring('metal', 2.16, y1 - 0.35, [0.14, 0.2], 0.3);
  if (hand) yield* ring('bone', 2.12, hand + 0.08, [0.06, 0.09], 0.26);
  if (!low) yield* ring('chitin', 1.25, y1 + 0.55, [0.1, 0.13], 0.22);
  const ys = slab + 4.05;
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / n * TAU, U = under(B, spoke([X, Zc], a)), wy = min(ys + 0.6, y1 + 0.4), w = reach(c, X, Zc, a, wy, 3, 9);
    // the rods, two and two, with a weight of bone on each
    if (hand) { U.loft('metal', rail([[2.16, y1 - 0.4, 0], [2.14, hand + 0.1, 0]], T), S5, 0.03, { col }); drum(U, 'bone', [2.15, lerp(hand, y1, 0.35 + 0.3 * (i % 2)), 0], UP, T, 0.1, 0.26, { col }); if (due(B)) yield; }
    if (w) {
      const top = (r) => { const y = c.top(floor(X + cos(a) * r), floor(Zc + sin(a) * r), y1, f + 3); return y === y ? y : y1 + 1; }, pts = [];
      for (let j = 0; j <= 7; j++) { const t = j / 7, r = lerp(w - 0.14, 2.2, 1 - cos(t * PI / 2)); pts.push([r, min(lerp(ys, y1 - 0.2, sin(t * PI / 2)), top(r) - 0.16), 0]); }
      hose(U, 'bone', pts, [0.14, 0.14], 0.5, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;
      blade(U, 'metal', [2.2, y1 - 0.3, 0], [1.3, y1 + 0.5, 0], 0.09, 0.05, 0.05, T, { col, n: 2 });
      // a chain from the shoulder, short, a plumb of bone at its end
      if (!low && i % 2) { const r = 3.5, yt = top(r) - 0.3, yb = max(ys + 0.1, yt - 1.6); if (yt - yb > 0.6) { hose(U, 'metal', [[r, yt, 0], [r, yb + 0.25, 0]], 0.035, 0.12, T, { cut: 0.4, sec: S4, col }); blade(U, 'bone', [r, yb + 0.36, 0], [r, yb, 0], 0.075, 0.02, 0.075, T, { n: 2, col }); } }
    }
    if (due(B)) yield;
  }
  sheet(B, 'glowSoft', [X, y1 + 0.4, Zc], [1, 0, 0], T, 2.4, 2.4, col, 0.5);
}
bellWell.free = true; bellWell.feet = [-11];

// ---- the Choir Crown: the dome is the organ. Its ribs run up to a sounding ring, pipes hang between them in long waves, the four bone pillars open into fans,
// and the whole north wall is a facade of pipes over the alcoves
const VIOLET = [0.62, 0.46, 1], INDIGO = [0.36, 0.42, 1];
function* choirCrown(B, h) {
  const [x0, f, z0, x1, y1, z1] = h.box, c = B.cells, low = B.low, X = (x0 + x1 + 1) / 2, Z = (z0 + z1 + 1) / 2, T = [0, 0, 1], col = VIOLET, yt = y1 + 1;
  B.glow = col; B.amb = 0.028;
  const top = (x, z) => { const y = c.top(floor(x), floor(z), y1, f + 2); return y === y ? y : yt; };
  B.lamp([X, yt - 1.6, Z], 7, 1.7); B.lamp([X, f + 4, Z - 1], 5, 0.7);
  for (const q of [-1, 1]) B.lamp([X + q * 7, f + 4.2, z0 + 5], 5, 0.8);
  const rr = 2.5, ring = function* (name, r, y, w, pitch, k = 8) { for (let q = 0; q < k; q++) { const P = []; for (let i = 0; i <= 4; i++) { const a = (q + i / 4) / k * TAU; P.push([X + cos(a) * r, y, Z + sin(a) * r]); } hose(B, name, P, w, pitch, UP, { col, gi: 0.5 }); if (due(B)) yield; } };
  yield* ring('bone', rr, yt - 0.42, [0.16, 0.24], 0.3); if (!low) { yield* ring('chitin', rr * 0.55, yt - 0.3, [0.1, 0.14], 0.24, 4); yield* ring('bone', 5.7, yt - 0.62, [0.09, 0.14], 0.4); }
  sheet(B, 'glowSoft', [X, yt - 0.3, Z], [1, 0, 0], T, 2.6, 2.6, col, 0.8);
  const n = low ? 8 : 16;
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / n * TAU, U = under(B, spoke([X, Z], a)); let w = 0, ys = f + 3.15;
    for (; ys < yt - 3; ys += 0.5) if ((w = reach(c, X, Z, a, ys, 5, 14)) && reach(c, X, Z, a, ys + 1, 5, 14)) break;
    if (!w) continue;
    const pts = [[w - 0.14, ys, 0]]; for (let j = 0; j <= 9; j++) { const t = j / 9, r = lerp(w - 0.2, rr, 1 - cos(t * PI / 2)); pts.push([r, min(lerp(max(ys + 0.5, yt - 5), yt - 0.36, sin(t * PI / 2)), top(X + cos(a) * r, Z + sin(a) * r) - 0.2), 0]); }
    hose(U, 'bone', pts, (t) => [0.2, 0.2 - 0.05 * t], 0.6, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;
    // the hung pipes between this rib and the next: two ranks, their length a slow wave round the dome
    for (const [r, m, len, wd] of low ? [[4.4, 2, 2.6, 0.13]] : [[4.1, 3, 2.9, 0.12], [7.2, 5, 1.9, 0.1]]) for (let k = 0; k < m; k++) {
      const b = a + (k + 1) / (m + 1) / n * TAU, x = X + cos(b) * r, z = Z + sin(b) * r, y = top(x, z) + 0.05, L = len * (0.72 + 0.28 * cos(b * 4)) * (0.86 + 0.14 * cos((k - (m - 1) / 2) * 1.6));
      if (y - L > f + 3.3 && y > f + 6) pipe(B, [x, y, z], -L, wd * (0.8 + 0.2 * cos(k * 2.1)));
    }
    if (due(B)) yield;
  }
  // the pillars (whatever single columns of bone stand in the room): a fluted sleeve, a fan of ribs to the vault
  for (let x = floor(X) - 8; x <= X + 8; x++) for (let z = floor(Z) - 8; z <= Z + 8; z++) {
    if (c.at(x, f + 1, z) !== CLS.BONE || c.at(x, f + 4, z) !== CLS.BONE || c.solid(x + 1, f + 1, z) || c.solid(x - 1, f + 1, z) || c.solid(x, f + 1, z + 1) || c.solid(x, f + 1, z - 1)) continue;
    const px = x + 0.5, pz = z + 0.5, yp = top(x + 1.5, z), Q = []; for (let y = f; y < yp - 2.2; y += 0.55) Q.push([px, y, pz], [px, y + 0.27, pz]); Q.push([px, yp - 2.2, pz]);
    B.loft('bone', rail(Q, T), LOBES, (t, i) => (i % 2 ? 0.78 : 0.74), { ao: (i) => (i % 2 ? 1 : 0.55), col, force: true }); if (due(B)) yield;
    for (let k = 0; k < (low ? 4 : 8); k++) { const a = (k + 0.5) / (low ? 4 : 8) * TAU, U = under(B, spoke([px, pz], a)), pts = []; for (let j = 0; j <= 5; j++) { const t = j / 5; pts.push([0.5 + 1.5 * t * t, lerp(yp - 3.4, yp - 0.12, sin(t * PI / 2)), 0]); } rib(U, 'bone', pts, 0.1, 0.13, T, { sec: S5, e0: 0.8, e1: 0.7, col }); if (due(B)) yield; }
  }
  // the facade over the alcoves: ranks of pipes on a wind chest, rising and falling like three towers
  let zf = null; for (let z = floor(Z); z > z0 - 4; z--) if (c.solid(floor(X) - 1, f + 4, z)) { zf = z + 1; break; }
  if (zf === null) return;
  const xa = X - 10.5, xb = X + 10.5, st = low ? 0.9 : 0.46; B.lamp([X, f + 5, zf + 2.6], 5, 1.1);
  for (let x = xa, k = 0; x <= xb; x += st, k++) {
    if (!c.solid(floor(x), f + 4, zf - 1)) continue;
    const u = (x - X) / 10.5, tw = 0.5 + 0.5 * cos(u * PI * 3), H = min(2 + 2.9 * tw * (1 - 0.35 * abs(u)) + 0.18 * (k % 2), top(x, zf) - f - 3.5), r = st * (0.3 + 0.12 * tw);
    if (H > 0.8) pipe(B, [x, f + 3.3, zf + 0.12 + r + (k % 2 ? 0.14 : 0)], H, r);
    if (k % 12 === 11) yield;
  }
  for (let x = xa; x < xb - 1; x += 2) { if (c.solid(floor(x + 1), f + 4, zf - 1)) { hose(B, 'chitin', [[x, f + 3.22, zf + 0.22], [x + 2, f + 3.22, zf + 0.22]], [0.13, 0.22], 0.28, T, { col, gi: 0.6 }); if (due(B)) yield; } }
  for (const q of [-7, 0, 7]) sheet(B, 'glowSoft', [X + q, f + 4.6, zf + 0.75], [1, 0, 0], UP, 2.6, 2.4, q ? INDIGO : col, 0.32);
}
choirCrown.free = true;

// ---- the Paddock: a socket of bone open to the sky. Ribs climb from the wall to a ring about the shaft; the day falls through it
const SKY = [0.62, 0.78, 1];
function* paddock(B, h) {
  const [x0, f, z0, x1, y1, z1] = h.box, c = B.cells, low = B.low, X = (x0 + x1 + 1) / 2, Z = (z0 + z1 + 1) / 2, T = [0, 0, 1], col = SKY, yt = y1 + 1, n = low ? 8 : 16;
  B.glow = col; B.amb = 0.03; B.lamp([X, yt - 0.6, Z], 6, 1.9); B.lamp([X, f + 1.2, Z], 5, 0.7);
  const top = (r, a) => { const y = c.top(floor(X + cos(a) * r), floor(Z + sin(a) * r), y1, f + 2); return y === y ? y : yt; };
  for (let i = 0; i < n; i++) {
    const a = (i + 0.5) / n * TAU, U = under(B, spoke([X, Z], a)), w = reach(c, X, Z, a, f + 3.6, 5, 10); if (!w) continue;
    const glass = c.at(floor(X + cos(a) * (w + 0.2)), f + 3, floor(Z + sin(a) * (w + 0.2))) === CLS.GLASS, v = reach(c, X, Z, a, f + 1.5, 5, 10), W1 = reach(c, X, Z, a, f + 5.4, 5, 10) || w;
    const pts = [[w - 0.14, f + 3.1, 0], [W1 - 0.16, f + 5, 0]]; for (let j = 1; j <= 8; j++) { const t = j / 8, r = lerp(W1 - 0.3, 1.95, t), y = top(r, a); pts.push([r, min(lerp(f + 5.8, yt - 0.3, sin(t * PI / 2)), y - 0.16), 0]); }
    hose(U, 'bone', pts, (t) => [0.19, 0.24 - 0.09 * t], 0.55, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield;
    if (v && !glass) { hose(U, 'bone', [[v - 0.13, f, 0], [v - 0.13, f + 3.1, 0]], [0.12, 0.2], 0.44, [0, 0, -1], { sec: WEDGE, col }); if (due(B)) yield; }
    if (!low) { const b = a + PI / n, q = [], V = under(B, spoke([X, Z], b)), w2 = reach(c, X, Z, b, f + 5.4, 5, 10) || W1; for (let j = 0; j <= 7; j++) { const t = j / 7, r = lerp(w2 - 0.2, 2.1, t), y = top(r, b); q.push([r, min(lerp(f + 5.2, yt - 0.25, sin(t * PI / 2)), y - 0.1), 0]); } rib(V, 'chitin', q, 0.11, 0.09, T, { sec: S4, e0: 1, e1: 0.7, col }); if (due(B)) yield; }
  }
  for (const [name, r, y, w, p] of [['bone', 1.95, yt - 0.3, [0.2, 0.26], 0.32], ['chitin', 2.5, yt - 0.42, [0.1, 0.13], 0.24]]) for (let q = 0; q < 8; q++) { const P = []; for (let i = 0; i <= 4; i++) { const a = (q + i / 4) / 8 * TAU; P.push([X + cos(a) * r, y, Z + sin(a) * r]); } hose(B, name, P, w, p, UP, { col }); if (due(B)) yield; }
  for (let i = 0; i < 16; i++) { const a = (i + 0.5) / 16 * TAU, U = under(B, spoke([X, Z], a)); blade(U, 'bone', [1.82, yt - 0.35, 0], [1.3, yt - 0.85, 0], 0.13, 0.03, 0.07, T, { bow: 0.05, n: 2, col }); }
  // the day itself: a shaft of it to the floor, and the pool it makes there
  B.shaft([X, yt + 0.6, Z], 1.5, 11.5, col, 0.4, 3); B.shaft([X, yt + 0.6, Z], 0.8, 9, [0.86, 0.94, 1], 0.4, 2);
  sheet(B, 'glowSoft', [X, f + 0.04, Z], [1, 0, 0], T, 2.6, 2.6, col, 0.55);
}
function* lightShaft(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, X = (x0 + x1 + 1) / 2, Z = (z0 + z1 + 1) / 2, hw = (x1 - x0 + 1) / 2, col = SKY;
  B.glow = col; B.amb = 0.05; B.lamp([X, y1 + 0.7, Z], 3.5, 2.2);
  for (let y = y0 + 0.5; y < y1 + 1; y += 1) for (let k = 0; k < 4; k++) { const a = k * PI / 2, U = under(B, spoke([X, Z], a)); hose(U, 'bone', [[hw - 0.12, y, -hw], [hw - 0.12, y, hw]], [0.12, 0.16], 0.25, UP, { col }); if (due(B)) yield; }
  for (let k = 0; k < 4; k++) { const a = (k + 0.5) * PI / 2, U = under(B, spoke([X, Z], a)); hose(U, 'chitin', [[hw * 1.3, y0, 0], [hw * 1.3, y1 + 0.95, 0]], 0.15, 0.3, [0, 0, 1], { col }); }
  B.shaft([X, y1 + 0.9, Z], 1, 7, [0.86, 0.94, 1], 0.5, 2);
}
paddock.free = lightShaft.free = true;

''' + s[a:]
sub("""'tower_*': corridor, vestibule,
};""", """'tower_*': corridor, vestibule,
  shelf_n: shelf, shelf_s: shelf, bell_well: bellWell, choir_crown: choirCrown, paddock, light_shaft: lightShaft,
};""")
sub("import { CLS, TAU, clamp, cross, curve, lerp, mat, rail, ringSec, smooth } from './halls_core.js';", "import { CLS, TAU, clamp, cross, curve, lerp, mat, rail, ringSec, sketch, smooth } from './halls_core.js';")
open(p, "w", encoding="utf-8").write(s)
