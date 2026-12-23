p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80])
    s = s.replace(a, b)
# the frames also turn directions, and the sheets of light follow them
sub("""  o.at = (q) => xp(e, q);
  return o;""", """  o.at = (q) => xp(e, q); o.dir = (q) => xd(e, q);
  return o;""")
sub("""  const pl = B.pile(name), i0 = pl.nv; pl.need(4, 6);
""", """  if (B.dir) { p = B.at(p); a = B.dir(a); b = B.dir(b); }
  const pl = B.pile(name), i0 = pl.nv; pl.need(4, 6); pl.mark();
""")
a = s.index("// ------------------------------------------------------------------------------------------------- the table")
s = s[:a] + r'''// ------------------------------------------------------------------------------------------------- the ways
// the decks' own accents (layout.md 3.3): 1 green, 2 red, 3 cyan - and between two decks the one running into the other
const ACC = [SEA, [0.36, 1, 0.58], [1, 0.32, 0.22], [0.32, 0.84, 1]];
const accentAt = (y) => { const k = clamp((-13.5 - y) / 11, 0, 2), i = min(1, floor(k)); return mix3(ACC[i + 1], ACC[i + 2], smooth(0.15, 0.85, k - i)); };
// the highest open stretch over a floor cell, three metres high or more: [its foot, its ceiling, does a step lie there], or null
function gap(c, x, z, y1, y0) {
  let t = null;
  for (let y = y1; y >= y0 - 1; y--) {
    const o = c.open(x, y, z);
    if (o && t === null) t = y + 1;
    if (!o && t !== null) { if (t - y - 1 >= 3) return [y + 1, t, c.at(x, y + 1, z) === CLS.STEP]; t = null; }
  }
  return null;
}
// a straight way through the voxels in a frame of its own: u across it (0 .. w), y up, s along it (0 .. len) toward S
function lane(B, x0, z0, x1, z1, S) {
  const V = cross(UP, S), c = B.cells, X = S[0] || V[0], Z = S[2] || V[2], U = under(B, mat([X > 0 ? x0 : x1 + 1, 0, Z > 0 ? z0 : z1 + 1], [V, UP, S]));
  return { U, w: S[0] ? z1 - z0 + 1 : x1 - x0 + 1, len: S[0] ? x1 - x0 + 1 : z1 - z0 + 1,
    cls: (u, y, s) => { const p = U.at([u, y, s]); return c.at(floor(p[0]), floor(p[1]), floor(p[2])); },
    solid: (u, y, s) => { const p = U.at([u, y, s]); return c.solidAt(p[0], p[1], p[2]); },
    gap: (u, s, y1, y0) => { const p = U.at([u, 0, s]); return gap(c, floor(p[0]), floor(p[2]), y1, y0); } };
}
const WEDGE = [[1, 0.8, 0.3], [1, -0.8, 0.3], [-0.2, -1, 0.75], [-1, -0.42, 1], [-1, 0.42, 1], [-0.2, 1, 0.75]];   // (a rib's section: broad at the wall, a blunt edge to the way)
// an arch across a way at s: a leg up either wall - where there is one, no deeper than a body's half-width - and two limbs that meet at
// its point. o: y0 its feet, ys its springing, yc its point, d half its depth, b half its breadth along the way, pitch (its joints), name, col
function arch(L, s, o) {
  const U = L.U, d = o.d || 0.13, b = o.b || 0.17, w = L.w, name = o.name || 'bone', legs = [0, 0], op = { sec: WEDGE, cut: o.cut || 0.84, col: o.col, gi: o.gi };
  let n = 0;
  for (const g of [0, 1]) {
    const X = (a) => (g ? w - a : a), out = g ? w + 0.5 : -0.5, T = [0, 0, g ? -1 : 1];
    if (!o.bare && L.solid(out, o.y0 + 0.6, s) && L.solid(out, o.y0 + 1.7, s) && hose(U, name, [[X(d + 0.01), o.y0, s], [X(d + 0.01), o.ys, s]], [d, b], o.pitch || 0.5, T, op)) { legs[g] = 1; n++; }
    if (!L.solid(out, o.ys + 0.3, s)) continue;
    for (const drop of [0, 0.3, 0.6]) {
      const yc = o.yc - drop, pts = []; if (yc - o.ys < 0.25) break;
      for (let i = 0; i <= 6; i++) { const t = i / 6, q = t * PI / 2; pts.push([X(d + (w / 2 - d) * (1 - cos(q))), lerp(o.ys, yc, 0.86 * sin(q) + 0.14 * t), s]); }
      if (!pts.every((q) => U.free(q, d))) continue;
      if (hose(U, name, pts, (t) => [d * (1 + 0.25 * t), b * (1 - 0.15 * t)], o.pitch || 0.5, T, op)) n++;
      break;
    }
  }
  return n ? legs : null;
}
// a slit of light: a thin upright line in its own soft halo (n: the way it faces)
function slit(U, p, len, n, col, k = 1, r = 0.016) {
  const a = cross(UP, n);
  if (U.free && !U.free([p[0], p[1] + len / 2, p[2]], 0.01)) return;
  U.loft('glow', rail([p, [p[0], p[1] + len, p[2]]], a), S4, r, { col, gi: k });
  sheet(U, 'glowSoft', [p[0] + n[0] * 0.02, p[1] + len / 2, p[2] + n[2] * 0.02], a, UP, 0.28, len * 0.9 + 0.2, col, 0.42 * k);
}
// a cable from a to b, hanging g metres at its middle
const cable = (U, name, a, b, g, r, o = {}) => { const pts = []; for (let i = 0; i <= 4; i++) { const t = i / 4; pts.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t) - 4 * g * t * (1 - t), lerp(a[2], b[2], t)]); } return U.loft(name, rail(pts), o.sec || S4, r, o); };

// ---- the spokes: straight bone frames, a lighter one between two, cables slung from frame to frame, a keel along the ceiling; the light
// grows toward the column, and at every frame's foot stands a slit in the deck's own accent: two rows of them run together at the well
function* spokes(B, h) {
  const [x0, , z0, x1, , z1] = h.box, X = x1 - x0 > z1 - z0, f = h.feet, low = B.low, acc = ACC[h.deck] || SEA;
  const L = lane(B, x0, z0, x1, z1, X ? [x0 < AXIS[0] ? 1 : -1, 0, 0] : [0, 0, z0 < AXIS[1] ? 1 : -1]), U = L.U, w = L.w, S = [];
  B.glow = acc; B.amb = 0.025;
  for (let s = 0.5; s < L.len; s++) { let n = 0; for (const u of [-0.5, w + 0.5]) for (const y of [f + 1.5, f + 3.5]) if (L.cls(u, y, s) === CLS.BONE) n++; if (n > 1) S.push(s); }
  if (S.length < 2) return;
  const near = (s) => s / L.len;
  S.forEach((s, i) => { if (i % 2 === 0 || s > L.len - 3) B.lamp(U.at([w / 2, f + 3.9, s + 0.9]), 2.5, 0.35 + 0.75 * near(s)); });
  B.lamp(U.at([w / 2, f + 3.2, L.len + 1]), 5, 1.2);
  const roof = (s) => { const g = L.gap(w / 2, s, h.box[4], f); return g ? g[1] : f + 5; };
  for (let i = 0; i < S.length; i++) {
    const s = S[i], yc = roof(s), e = i + 1 < S.length ? S[i + 1] : L.len, m = (s + e) / 2;
    arch(L, s, { y0: f, ys: f + 3.1, yc: yc - 0.16, d: 0.135, b: 0.2, pitch: 0.44, name: 'bone', col: acc });
    if (due(B)) yield;
    arch(L, s, { y0: f, ys: f + 3.05, yc: yc - 0.06, d: 0.06, b: 0.36, pitch: 0.9, name: 'chitin', col: acc, gi: 0.5 });
    if (due(B)) yield;
    if (!low && e - s > 1.5) { arch(L, m, { y0: f, ys: f + 3.15, yc: yc - 0.1, d: 0.07, b: 0.1, pitch: 0.4, name: 'chitin', col: acc, bare: true }); if (due(B)) yield; }
    for (const g of [0, 1]) if (L.solid(g ? w + 0.5 : -0.5, f + 0.9, s)) slit(U, [g ? w - 0.285 : 0.285, f + 0.35, s], 0.7, [g ? -1 : 1, 0, 0], acc, 0.55 + 0.45 * near(s));
    // the keel, and the cables from this frame to the next
    hose(U, 'cart', [[w / 2, yc - 0.13, s], [w / 2, yc - 0.13, e]], [0.09, 0.15], 0.3, [1, 0, 0], { col: acc });
    if (due(B)) yield;
    for (const g of [0, 1]) for (const [a, y, r, sag] of low ? [[0.4, 3.62, 0.07, 0.16]] : [[0.32, 3.5, 0.07, 0.12], [0.5, 3.86, 0.05, 0.2], [0.24, 3.92, 0.035, 0.06]]) {
      const u = g ? w - a : a; if (L.solid(g ? w + 0.5 : -0.5, f + 3.6, m)) cable(U, 'chitin', [u, f + y, s], [u, f + y, e], sag, r, { col: acc, sec: r > 0.06 ? S5 : S4 });
    }
    if (due(B)) yield;
  }
}

// ---- the Long Throat: rings of cartilage open below, one every couple of metres, their horns on the walls three metres up; on the
// shell's bone a leg under each; two nerve cables with their thin threads of light, and a keel along the crown - all round the deck
function* longThroat(B, h) {
  const f = h.feet, low = B.low, acc = ACC[h.deck] || SEA, c = B.cells, X = (h.box[0] + h.box[3] + 1) / 2, Z = (h.box[2] + h.box[5] + 1) / 2, R1 = (h.box[3] - h.box[0] + 1) / 2 + 1;
  const open = (a, r, y) => !c.solid(floor(X + cos(a) * r), floor(y), floor(Z + sin(a) * r));
  // the way's faces at a bearing: [the inner, the outer], 0: none there
  const band = (a, y) => {
    let r = R1; while (r > 6 && !open(a, r, y)) r -= 0.05; if (r > R1 - 0.1) { r = R1 - 3; let q = r; while (q > 6 && open(a, q, y)) q -= 0.05; return [q > 6 ? q : 0, 0]; }
    let q = r; while (q > 6 && open(a, q, y) && r - q < 6) q -= 0.05; return [r - q < 5.6 ? q : 0, r];
  };
  const n0 = 48, mid = []; for (let i = 0; i < n0; i++) { const b = band((i + 0.37) / n0 * TAU, f + 3.5); if (b[0] && b[1]) mid.push((b[0] + b[1]) / 2); }
  if (mid.length < 8) return;
  mid.sort((p, q) => p - q); const R = mid[mid.length >> 1], nr = max(16, 2 * round(TAU * R / (low ? 3.7 : 1.85) / 2)), T = [0, 0, 1];
  B.glow = acc; B.amb = 0.025;
  for (let i = 0; i < 16; i++) { const a = (i + 0.5) / 16 * TAU; B.lamp([X + cos(a) * R, f + 4.4, Z + sin(a) * R], 3, i % 2 ? 0.35 : 0.95); }
  yield;
  for (let i = 0; i < nr; i++) {
    const a = i / nr * TAU, F = band(a, f + 3.5), U = under(B, spoke([X, Z], a)), big = c.at(floor(X + cos(a) * (F[1] + 0.3)), floor(f + 2), floor(Z + sin(a) * (F[1] + 0.3))) === CLS.BONE;
    const roof = (r) => { const y = c.top(floor(X + cos(a) * r), floor(Z + sin(a) * r), h.box[4], f + 2); return y === y ? y : f + 5; };
    for (const g of [0, 1]) {
      const w = F[g], sg = g ? -1 : 1; if (!w || abs(w - R) > 2.9) continue;
      const pts = [[w + sg * 0.13, f + 3.12, 0], [w + sg * 0.14, f + 3.9, 0]];
      for (let j = 1; j <= 5; j++) { const t = j / 5, r = lerp(w + sg * 0.2, R, t); pts.push([r, min(lerp(f + 4.3, f + 6.75, sin(t * PI / 2)), roof(r) - 0.17), 0]); }
      const k = big ? 1.25 : 1; B.meter.rings = (B.meter.rings || 0) + 1;
      U.loft('cart', rail(pts, [0, 0, g ? -1 : 1]), WEDGE, (t) => { const e = 1 + 0.35 * smooth(0.2, 0, t); return [0.12 * k * e, 0.22 * k * e]; }, { col: acc });
      if (due(B)) yield;
      if (big || i % 6 === 0) {
        const v = band(a, f + 1.5)[g]; if (v && abs(v - R) < 2.9) { hose(U, 'bone', [[v + sg * 0.12, f, 0], [v + sg * 0.12, f + 3.1, 0]], [0.115, 0.16], 0.44, [0, 0, g ? -1 : 1], { sec: WEDGE, col: acc }); slit(U, [v + sg * 0.26, f + 0.35, 0], 0.7, [sg, 0, 0], acc, 0.9); }
        if (due(B)) yield;
      }
    }
  }
  // the cables, an eighth of the round at a time, and the keel
  const m = nr / 8;
  for (let q = 0; q < 8; q++) {
    const line = (r, y, sag) => { const o = []; for (let i = 0; i <= m * 2; i++) { const a = (q * m + i / 2) / nr * TAU; o.push([X + cos(a) * r, f + y - (i % 2 ? sag : 0), Z + sin(a) * r]); } return o; };
    for (const g of [-1, 1]) {
      B.loft('sinew', rail(line(R + g * 1.24, 3.34, 0.07), UP), S5, 0.075, { col: acc }); if (due(B)) yield;
      if (!low) { B.loft('chitin', rail(line(R + g * 1.4, 3.66, 0.05), UP), S4, 0.05, { col: acc }); if (due(B)) yield; }
      const P = line(R + g * 1.12, 3.5, 0.05), F = rail(P, UP), s0 = (q * m) / nr * TAU * R;
      B.loft('vein:' + (h.deck | 0), F, S4, 0.022, { t: (i) => s0 + F.s[i] }); if (due(B)) yield;
    }
    hose(B, 'bone', line(R, 6.62, 0), [0.12, 0.17], low ? 0.7 : 0.46, UP, { col: acc }); if (due(B)) yield;
  }
}

// ---- stairs: an arch over every step, going down with them, a hand rail along either wall, slits of light in the colour of the deck
// they are nearest to; at the turn the ribs spread from the wall between the flights
function* flight(B, L, y1, y0, o = {}) {
  const U = L.U, w = L.w, hand = [[], []], low = B.low, every = low ? 2 : 1;
  for (let i = 0; i < L.len; i++) {
    const s = i + 0.5, g = L.gap(w / 2, s, y1, y0);
    if (!g || g[1] - g[0] > 7) { for (const q of [0, 1]) yield* railing(q); continue; }
    const top = g[0] + (g[2] ? 4 : 3), col = o.col ? o.col(g[0]) : accentAt(g[0]);
    if (i % 3 === 1) B.lamp(U.at([w / 2, g[0] + 2.4, s]), 2.3, o.k ? o.k(g[0]) : 0.55);
    if (i % every === 0) {
      arch(L, s, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.1, d: 0.105, b: o.b || 0.15, pitch: 0.5, name: 'bone', col });
      if (due(B)) yield;
      if (o.tight && !low) { arch(L, s + 0.5, { y0: g[0], ys: top + 0.04, yc: g[1] - 0.06, d: 0.06, b: 0.09, pitch: 0.6, name: 'chitin', col, bare: true }); if (due(B)) yield; }
    }
    for (const q of [0, 1]) {
      const x = q ? w - 0.2 : 0.2, y = g[0] + (g[2] ? 1.5 : 1);
      if (L.solid(q ? w + 0.5 : -0.5, y, s)) hand[q].push([x, y, s]); else yield* railing(q);
      if (i % 2 === 0 && L.solid(q ? w + 0.5 : -0.5, g[0] + 1.6, s)) slit(U, [q ? w - 0.24 : 0.24, g[0] + (g[2] ? 1.1 : 0.4), s], 0.45, [q ? -1 : 1, 0, 0], col, o.lit ? o.lit(g[0]) : 0.8);
    }
  }
  for (const q of [0, 1]) yield* railing(q);
  function* railing(q) {
    const P = hand[q]; hand[q] = []; if (P.length < 2) return;
    U.loft('bone', rail(P, [1, 0, 0]), S5, [0.045, 0.06], { col: accentAt(P[0][1]), cap: 3 }); if (due(B)) yield;
    U.loft('chitin', rail(P.map((p) => [q ? p[0] + 0.09 : p[0] - 0.09, p[1] - 0.12, p[2]]), [1, 0, 0]), S4, 0.05, { col: accentAt(P[0][1]) }); if (due(B)) yield;
  }
}
// ribs spreading from a corner or a wall's end over a turn: from p (x, z) at the bearings A out to the walls and down them
function* fan(B, p, A, y1, y0, col) {
  const c = B.cells;
  for (const a of A) {
    const dx = cos(a), dz = sin(a), g = gap(c, floor(p[0] + dx), floor(p[1] + dz), y1, y0); if (!g) continue;
    const U = under(B, spoke(p, a)), yc = g[1] - 0.12, T = [0, 0, 1]; let r = 0.3;
    while (r < 9 && !c.solid(floor(p[0] + dx * r), floor(yc - 0.6), floor(p[1] + dz * r))) r += 0.05;
    if (r > 8.9 || r < 1.2) continue;
    const pts = []; for (let i = 0; i <= 7; i++) { const t = i / 7, q = t * PI / 2; pts.push([lerp(0.02, r - 0.11, sin(q)), lerp(g[0] + 3.05, yc, cos(q) ** 0.6), 0]); }
    rib(U, 'bone', pts, 0.13, 0.12, T, { sec: WEDGE.map((q) => [-q[0], q[1], q[2]]), e0: 0.7, e1: 1, col: col(g[0]) }); if (due(B)) yield;
    hose(U, 'bone', [[r - 0.11, g[0] + 3.08, 0], [r - 0.11, g[0], 0]], [0.1, 0.13], 0.5, T, { col: col(g[0]) }); if (due(B)) yield;
  }
}
function* stairs(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box;
  B.glow = accentAt(y0 + 3); B.amb = 0.03;
  for (const x of [x0, x1 - 2]) yield* flight(B, lane(B, x, z0, x + 2, z1, [0, 0, 1]), y1, y0, { col: accentAt });
  const m = (x0 + x1 + 1) / 2; let z = z1 + 1; const c = B.cells, g = gap(c, x0 + 1, z1, y1, y0); if (!g) return;
  while (z > z0 && !c.solid(floor(m), g[0] + 1, z - 1)) z--;                     // (where the wall between the flights ends)
  yield* fan(B, [m, z + 0.02], (B.low ? [30, 90, 150] : [12, 38, 64, 90, 116, 142, 168]).map((d) => d * PI / 180), y1, y0, accentAt);
}
// ---- the way down from the surface: the squeeze. The ribs stand twice as close, the daylight of the first steps dies into green
function* ramp(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, day = [0.72, 0.86, 1], col = (y) => mix3(ACC[1], day, smooth(-7, 0, y));
  B.glow = ACC[1]; B.amb = 0.02;
  const o = { col, tight: true, b: 0.19, k: (y) => 0.3 + 0.5 * smooth(-6, 0, y), lit: (y) => 0.55 + 0.25 * smooth(-9, -14, y) };
  yield* flight(B, lane(B, x1 - 2, z0, x1, z1 - 3, [0, 0, 1]), y1, y0, o);
  yield* fan(B, [x1 - 2 + 0.02, z1 - 2 + 0.02], (B.low ? [20, 45, 70] : [6, 26, 45, 64, 84]).map((d) => d * PI / 180), y1, y0, col);
  yield* flight(B, lane(B, x0, z1 - 2, x1 - 3, z1, [-1, 0, 0]), y1, y0, o);
}
function* foot(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box;
  B.glow = ACC[1]; B.amb = 0.02;
  yield* flight(B, lane(B, x0, z0, x1, z1, x1 - x0 < z1 - z0 && h.id !== 'ramp_foot' ? [0, 0, 1] : [-1, 0, 0]), y1, y0, { tight: true, b: 0.19, k: () => 0.35 });
}
// the towers' corridors: the spokes' frames, closer and lower
function* corridor(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, X = x1 - x0 > z1 - z0, col = ACC[h.deck] || SEA, L = lane(B, x0, z0, x1, z1, X ? [1, 0, 0] : [0, 0, 1]), n = max(1, round(L.len / 1.6));
  B.glow = col; B.amb = 0.025; B.lamp([(x0 + x1 + 1) / 2, y0 + 2.6, (z0 + z1 + 1) / 2], 4, 0.6);
  for (let i = 0; i < n; i++) {
    const s = (i + 0.5) * L.len / n, g = L.gap(L.w / 2, s, y1, y0); if (!g) continue;
    arch(L, s, { y0: g[0], ys: g[0] + 3.04, yc: g[1] - 0.1, d: 0.12, b: 0.17, name: 'bone', col }); if (due(B)) yield;
    for (const q of [0, 1]) if (L.solid(q ? L.w + 0.5 : -0.5, g[0] + 0.9, s)) slit(L.U, [q ? L.w - 0.27 : 0.27, g[0] + 0.35, s], 0.6, [q ? -1 : 1, 0, 0], col, 0.7);
    if (!B.low && i) arch(L, s - L.len / n / 2, { y0: g[0], ys: g[0] + 3.04, yc: g[1] - 0.06, d: 0.06, b: 0.09, name: 'chitin', col, bare: true }); if (due(B)) yield;
  }
}
for (const f of [longThroat, stairs, ramp, foot, corridor, spokes]) f.free = true;
// ---- the vestibule: ten ribs a metre apart pressing low over the seal-door, then rising toward the column's light
function* vestibule(B, h) {
  const [x0, y0, z0, x1, y1, z1] = h.box, L = lane(B, x0, z0, x1, z1, [0, 0, -1]), f = y0, low = B.low, col = SEA;
  B.glow = col; B.amb = 0.018;
  B.lamp([(x0 + x1 + 1) / 2 + 1, f + 3, z0 + (z1 - z0) * 0.55], 2.6, 0.5); B.lamp([x0 - 1, f + 3, z0 - 2], 5, 1.5);
  for (let i = 0; i < L.len; i += low ? 2 : 1) {
    const s = i + 0.5, t = i / (L.len - 1), yc = f + lerp(3.72, 6.3, smooth(0.45, 1, t));
    arch(L, s, { y0: f, ys: f + 3.04, yc, d: 0.13, b: 0.19, pitch: 0.42, name: 'bone', col }); if (due(B)) yield;
    if (!low) { arch(L, s + 0.5, { y0: f, ys: f + 3.1, yc: yc + 0.1, d: 0.07, b: 0.12, pitch: 0.4, name: 'chitin', col, bare: true }); if (due(B)) yield; }
    // (struts from each rib's back up into the dark)
    for (const u of [0.24, 0.5, 0.76]) if (f + 7 - yc > 0.8) { blade(L.U, 'chitin', [L.w * u, f + 7.02, s], [L.w * u, lerp(f + 3.2, yc, sin(PI * u) ** 0.6), s], 0.1, 0.05, 0.07, [0, 0, 1], { lift: [1, 0, 0], bow: 0.25 * (u - 0.5), n: 2, col }); if (due(B)) yield; }
    if (i % 2) for (const q of [0, 1]) if (L.solid(q ? L.w + 0.5 : -0.5, f + 0.9, s)) slit(L.U, [q ? L.w - 0.275 : 0.275, f + 0.35, s], 0.7, [q ? -1 : 1, 0, 0], col, 0.35 + 0.5 * t);
  }
  hose(B, 'cart', [[(x0 + x1 + 1) / 2, f + 3.72, z1 + 1], [(x0 + x1 + 1) / 2, f + 3.8, z0 + (z1 - z0) * 0.6]], [0.1, 0.16], 0.3, [1, 0, 0], { col });
}
vestibule.free = true;

''' + s[a:]
sub("""  'landing_d*': landing,
};""", """  'landing_d*': landing,
  'spoke*': spokes, 'throat_*': longThroat,
  'stair_*': stairs, masks_stair: stairs, ramp, ramp_foot: foot, 'tower_*': corridor, vestibule,
};""")
open(p, "w", encoding="utf-8").write(s)
