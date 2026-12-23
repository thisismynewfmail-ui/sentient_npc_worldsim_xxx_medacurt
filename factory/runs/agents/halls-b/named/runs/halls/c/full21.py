p="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"; s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:110]); s=s.replace(a,b)
import re
s=re.sub(r'  if \(globalThis\.DBG\).*\n','',s)
# A: the comb between the two streams: as thin as the room there
one("const RACKS = [0.05, 1.1, 3.3, 5.98];","const RACKS = [0.02, 1.1, 3.3, 5.99];")
one("thin = slot - 0.012","thin = slot - 0.004")
# B: soft light asks the mask like everything else (B.disc)
one("""  const pl = B.pile(name), i0 = pl.nv; pl.need(4, 6); pl.mark();
  for (const [s, t] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) B._v(pl, p[0] + a[0] * s * ra + b[0] * t * rb, p[1] + a[1] * s * ra + b[1] * t * rb, p[2] + a[2] * s * ra + b[2] * t * rb, 0, 1, 0, s / 2 + 0.5, t / 2 + 0.5, 0, k, col);
  pl.I.set([i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3], pl.ni); pl.ni += 6;
}""","""  return B.disc(p, a, b, ra, rb, col, k, 0, 1, name);
}
// a shaft of light falling from [x, y1, z] to y0, r wide, brightest at its top, in n crossed sheets: where a machine hangs in it, it stops over it and goes on under it
function beam(B, name, x, z, r, y1, y0, col, k, n) {
  const L = y1 - y0, m = ceil(L / 0.25), free = (y) => [0, 1, 2, 3, 4, 5, 6, 7].every((i) => !B.mask.hit(x + cos(i * PI / 4) * r * 0.9, y, z + sin(i * PI / 4) * r * 0.9, true)) && !B.mask.hit(x, y, z, true); let s = -1;
  for (let i = 0; i <= m; i++) {
    const ok = i < m && free(y1 - (i + 0.5) / m * L); if (ok && s < 0) s = i; if (ok || s < 0) continue;
    if (i - s > 2) for (let j = 0; j < n; j++) { const a = (j + 0.2) / n * PI; B.disc([x, y1, z], [cos(a), 0, sin(a)], [0, -1, 0], r, L, col, k, 0.5 + 0.5 * s / m, 0.5 + 0.5 * i / m, name); } s = -1;
  }
}""")
# C: what the devices of a hall take beyond their blocks and hulls
one("""// (a rib or a rail may clasp a thin main: only the capsules' own line, by far the widest, keeps its room)
function clasped(fn) {
  const g = function* (B, h) { for""","""// what two machines take beyond their blocks: the Choir Lung's hoses, from its foot to the seats round it; a throatway's own bars in the rail
function bodies(B, h) {
  const c = h.cells;
  for (const l of B.devs ? B.devs('lung') : []) for (const d of c.dev) if (d[1] === l[1] && hypot(d[0] + 0.5 - AXIS[0], d[2] + 0.5 - AXIS[1]) < 9) B.mask.rod([AXIS[0], l[1] + 2.2, AXIS[1]], [d[0] + 0.5, l[1] + 1.5, d[2] + 0.5], 0.4, WHY.DEVICE);
  for (const t of B.devs ? B.devs('throatway') : []) for (const [x, z] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (c.at(t[0] + x, t[1], t[2] + z) === CLS.BARS) B.mask.box(t[0] + x, t[1], t[2] + z, t[0] + x + 1, t[1] + 2, t[2] + z + 1, WHY.DEVICE);
}
// (a rib or a rail may clasp a thin main: only the capsules' own line, by far the widest, keeps its room)
function clasped(fn) {
  const g = function* (B, h) { bodies(B, h); for""")
# the floor of the well is nobody's walk: the rail round it is closed
one("""// the well's light by its depth:""","""// inside the rail nobody walks (on the deepest deck the well has a floor): no headroom to keep there
function pit(B, h, O, y) { const m = B.mask, c = h.cells; for (let x = -8; x < 8; x++) for (let z = -8; z < 8; z++) if (hypot(x + 0.5, z + 0.5) < O.edge(atan2(z + 0.5, x + 0.5)) - 0.3) for (let j = 0; j < 4; j++) { const i = c.idx(floor(AXIS[0]) + x, y + j, floor(AXIS[1]) + z); if (i >= 0) m.F[i] &= 254; } }
// the well's light by its depth:""")
one("""  B.glow = tint(f + 3); B.amb = 0.03;
  wellLamps(B, f, f + 10);""","""  B.glow = tint(f + 3); B.amb = 0.03; pit(B, h, O, f);
  wellLamps(B, f, f + 10);""")
# D: the crown leaves the machine under it its room: it climbs at once from the piers' heads and lies flat under the vault
a=s.index("  // the crown: eight great ribs running on"); b=s.index("  for (const [r, y, w, p] of low ? [[1.2, 0.5, 0.17, 0.3]]")
s=s[:a]+"""  // the crown: eight great ribs running on from the piers and eight lesser between them, to a boss ringed with vertebrae. (The Choir Lung hangs here up to a metre
  // under the vault: they climb at once and lie flat over it)
  const O = octagonAt(h, h.box[1]) || { r: 4.74, at: [0, 1, 2, 3, 4, 5, 6, 7].map((k) => (k + 0.5) / 8 * TAU), edge: () => 4.3 }, T = [0, 0, 1];
  pit(B, h, O, h.box[1]);
  const GREATER = [[O.r - 0.1, 1.8], [4.3, 1.22], [3.85, 0.84], [3.35, 0.6], [2.6, 0.47], [1.9, 0.42], [1.2, 0.4]], LESSER = [[O.r - 0.4, 1.7], [3.95, 1.02], [3.4, 0.7], [2.4, 0.5], [1.2, 0.4]];
  for (let k = 0; k < 8; k++) {
    const a = O.at[k], b = O.at[(k + 1) % 8], m = a + atan2(sin(b - a), cos(b - a)) / 2;
    for (const [q, line, w, d] of low ? [[a, GREATER, 0.1, 0.24]] : [[a, GREATER, 0.1, 0.24], [m, LESSER, 0.055, 0.15]]) {
      const pts = curve(line.map(([r, y]) => [r, yc - y, 0]), 8), U = under(B, spoke(AXIS, q)), F = rail(pts, T);
      rib(U, 'bone', pts, w, d, T, { e0: 1, e1: 0.8, col: SEA });
      if (q === a) { const n = 7; for (let i = 0; i < n; i++) { const [p, t] = along(F, F.len * (i + 0.5) / n), l = p[0] > 3.7 ? 0.5 : 0.26; drum(U, 'bone', p, t, T, [0.2 - 0.008 * i, 0.24 - 0.012 * i], 0.2, { col: SEA }); if (!low) blade(U, 'bone', [p[0], p[1] - 0.12, 0], [p[0] - 0.1, p[1] - 0.12 - l, 0], 0.08, 0.02, 0.04, T, { n: 2, lift: [1, 0, 0], col: SEA }); } }
      if (due(B)) yield;
    }
  }
"""+s[b:]
one("[3.5, 0.78, 0.1, 0.24]])","[3.55, 0.7, 0.1, 0.24]])")
# E: the cords under the great ribs
one("""pts = [], n = low ? 5 : 8; for (let i = 0; i <= n; i++) { const t = i / n; pts.push([lerp(1.25, rt, t), lerp(yc - 0.95, yc - 2.3, 1 - cos(t * PI / 2)), 0]); }""","""pts = curve([[1.25, yc - 0.7, 0], [2.3, yc - 0.79, 0], [3.2, yc - 0.9, 0], [3.62, yc - 1.25, 0], [rt, yc - 2.3, 0]], low ? 6 : 10);""")
one("q[1] - (q[0] < rt - 0.01 ? 0.03 : 0)","q[1] - (q[0] < 3.3 ? 0.03 : 0)")
# F: the air in the well: through its middle where nothing hangs there, else round what hangs there
a=s.index("  // the air in the well: slow mist lit from above"); b=s.index("  yield;\n}\nwell.free = true;")
s=s[:a]+"""  // the air in the well: slow mist lit from above, and from below by the Heart. Through its middle where nothing hangs there, else between the piers, round what does
  const ring = [0, 1, 2, 3, 4, 5, 6, 7].map((k) => { const a = O.at[k], b = O.at[(k + 1) % 8], m = a + atan2(sin(b - a), cos(b - a)) / 2; return [cos(m), 0, sin(m)]; }), open = (y0, y1) => { for (let y = y0; y <= y1; y += 0.5) for (const r of [0, 2, 3.2]) if (B.mask.hit(X + r, y, Z, true)) return false; return true; };
  for (const [y, k] of [[yc - 2, 0.2], [yc - 6.5, 0.24], [-14.6, 0.16], [-19.5, 0.16], [-25.6, 0.2], [-30, 0.3], [-33.4, 0.42]]) {
    if (open(y, y)) sheet(B, 'haze', [X, y, Z], [1, 0, 0], [0, 0, 1], 5, 5, wellCol(y), k); else for (const u of ring) sheet(B, 'haze', [X + u[0] * 4.6, y, Z + u[2] * 4.6], u, [-u[2], 0, u[0]], 1.1, 1.9, wellCol(y), k * 1.3);
  }
  yield;
  const n = low ? 2 : 3;
  for (const [y, rb, col, k, part] of [[-9.3, 7.5, SEA, 0.34, [[-7.9, 3.3], [-16.4, 3.4]]], [-20, 6.4, DUSK, 0.16, [[-20, 4.5]]], [-30.5, 7, EMBER, 0.36, [[-27, 4.2], [-33.4, 2.4]]]]) {
    if (open(y - rb * 0.7, y + rb * 0.7)) for (let i = 0; i < n; i++) { const a = (i + 0.5) / n * PI; sheet(B, 'haze', [X, y, Z], [cos(a), 0, sin(a)], UP, 4.6, rb, col, k); }
    else for (const [q, r] of part) for (const u of low ? ring.filter((_, i) => i % 2) : ring) sheet(B, 'haze', [X + u[0] * 3.74, q, Z + u[2] * 3.74], [-u[2], 0, u[0]], UP, 1.6, r, col, k * 0.55);
    yield;
  }
"""+s[b:]
# G: the day in the Paddock
one("""  B.shaft([X, yt + 0.6, Z], 1.7, 12.5, col, 0.55, 3); B.shaft([X, yt + 0.6, Z], 0.9, 10.5, [0.86, 0.94, 1], 0.5, 2);
  for (const a of [0.3, 1.35, 2.4]) sheet(B, 'haze', [X, f + 5, Z], [cos(a), 0, sin(a)], UP, 1.9, 6.6, col, 0.5);""","""  beam(B, 'glowSoft', X, Z, 1.7, yt + 0.6, f - 1.9, col, 0.55, 3); beam(B, 'glowSoft', X, Z, 0.9, yt + 0.6, f + 0.1, [0.86, 0.94, 1], 0.5, 2); beam(B, 'haze', X, Z, 1.9, yt + 0.6, f - 3, col, 0.5, 3);""")
one("""  B.shaft([X, y1 + 0.9, Z], 1, 7, [0.86, 0.94, 1], 0.5, 2);""","""  beam(B, 'glowSoft', X, Z, 0.95, y1 + 0.9, y0, [0.86, 0.94, 1], 0.5, 2);""")
open(p,"w").write(s)
