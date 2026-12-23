p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
def block(a, b, t):
    global s
    assert s.count(a) == 1 and s.count(b) >= 1, (s.count(a), s.count(b), a[:80])
    i = s.index(a); j = s.index(b, i + 1); s = s[:i] + t + s[j:]
block("// ---- the Long Throat: rings of cartilage open below", "function* longThroat(B, h) {", r'''// ---- the Long Throat: two streams of racks pass overhead, one on either side of its middle line (transport.md 3.1). The rings stand round them: a leg and a swelling
// haunch of cartilage up either wall, a saddle across the crown for the rails to be bound to, and down the very middle, between the streams, a hanging spine with a
// light in its tip; one thread of light runs from tip to tip with the deck's slow pulse in it, and draws the curve.
// The room the racks need (metres from the middle line, from .. to; over the floor, from .. to):
const RACKS = [0.25, 1.45, 3.1, 6.25];
''')
block("  const nr = max(16, 8 * round(TAU * R / (low ? 5.8 : 2.75) / 8)),", "// ---- stairs: an arch over every step", r'''  const nr = max(16, 8 * round(TAU * R / (low ? 5.8 : 3.15) / 8)), flip = [[-1, 0, 0], UP, [0, 0, -1]], [, wide1, , high] = RACKS, crown = max(...top);
  B.glow = acc; B.amb = 0.025;
  for (let i = 0; i < nr; i += 2) { const a = i / nr * TAU; B.lamp([X + cos(a) * R, f + 3.9, Z + sin(a) * R], 2.4, i % 4 ? 0.6 : 1.15); }
  yield;
  // the parts, for the ring's outer half (the inner one is the same turned round): a leg on the shell's bone, the haunch (a web standing out from the wall, a flange along its
  // edge; one metre deep, drawn in to the depth there is), the saddle's half, the spine
  const WEB = [[0, 0.1, 0.25], [0.6, 0.07, 0.7], [0.8, 0.23, 0.9], [1, 0.07, 1], [1, -0.07, 1], [0.8, -0.23, 0.9], [0.6, -0.07, 0.7], [0, -0.1, 0.25]];
  B.kit('haunch', 'cart', () => sketch((b, name) => { const Y = low ? [[2.95, 0.2, 0.5], [3.7, 0.85, 1], [6.1, 1, 0.5]] : [[2.95, 0.2, 0.5], [3.35, 0.62, 0.85], [4.1, 0.97, 1], [6.1, 1, 0.5]]; b.skin(name, Y.length, 8, (i, j) => [-WEB[j][0] * Y[i][1], Y[i][0], WEB[j][1] * (0.7 + 0.5 * Y[i][1]), WEB[j][2] * Y[i][2]]); }));
  B.kit('saddle', 'cart', () => sketch((b, name) => b.loft(name, rail([[1, high + 0.13, 0], [0.55, lerp(high + 0.13, crown - 0.2, 0.62), 0], [-0.02, crown - 0.2, 0]], [0, 0, -1]), RIB, (t) => [0.13, 0.25 - 0.05 * t], { open: true, ao: (i) => (i < 1 ? 0.6 : 1) })));
  B.kit('leg', 'bone', () => sketch((b, name) => hose(b, name, [[-0.125, 0, 0], [-0.125, 3.16, 0]], (t) => [0.12, 0.17 * (1 + 0.5 * smooth(0.14, 0, t))], 5, [0, 0, -1], { sec: RIB, open: true })));
  const tip = 3.35, joints = low ? [5.6, 4.3] : [5.85, 4.95, 4.15];
  B.kit('spine', 'bone', () => sketch((b, name) => {
    const P = [[crown, 0.8, 0.5]]; joints.forEach((y, i) => { const v = 1 - 0.14 * i; P.push([y + 0.17, v, 1], [y - 0.12, v, 0.9], [y - 0.3, 0.42 * v, 0.55]); }); P.push([tip, 0.2, 1]);
    b.loft(name, rail(P.map((q) => [0, q[0], 0]), [0, 0, 1]), S5, (t, i) => [0.17 * P[i][1], 0.2 * P[i][1]], { ao: (i) => P[i][2] });
    if (!low) joints.forEach((y, i) => { for (const g of [-1, 1]) blade(b, name, [0, y + 0.06, g * 0.14], [0, y - 0.4, g * (0.52 - 0.06 * i)], 0.09, 0.02, 0.05, [1, 0, 0], { n: 1 }); });
  }));
  for (let i = 0; i < nr; i++) {
    const a = i / nr * TAU, F = band(a, f + 3.9), G = band(a, f + 1.5), m = spoke([X, Z], a, f), M = under(B, spoke([X, Z], a)), Tt = [0, 0, 1];
    for (const g of [0, 1]) {
      const v = F[g], sg = g ? 1 : -1, turn = g ? [[1, 0, 0], UP, Tt] : flip;
      B.put('saddle', m.clone().multiply(mat([R, 0, 0], turn)), { col: acc });
      if (!v || abs(v - R) > 2.9) continue;
      const d = abs(v - R) - wide1; if (d > 0.08) B.put('haunch', m.clone().multiply(mat([v, 0, 0], turn, [d, 1, 1])), { col: acc });
      if (G[g] !== v || i % 2) continue;
      if (B.put('leg', m.clone().multiply(mat([v, 0, 0], turn)), { col: acc })) slit(M, [v - sg * 0.27, f + 0.35, 0], 0.7, [-sg, 0, 0], acc, i % 4 ? 0.5 : 0.95);
    }
    // the spine between the streams, a lamp in its tip that both walkers' ways see
    if (B.put('spine', m.clone().multiply(mat([R, 0, 0])), { col: acc })) { M.loft('glow', rail([[R, f + tip - 0.02, 0], [R, f + tip + 0.3, 0]], Tt), S4, (t) => 0.06 - 0.02 * t, { col: acc, gi: 1 }); sheet(M, 'glowSoft', [R, f + tip + 0.12, 0], [1, 0, 0], UP, 0.42, 0.6, acc, 0.5); }
    if (i % 4 === 3) yield;
  }
  // from tip to tip a cable with the thread of light under it; a cable along either wall; the keel
  const m = nr / 8;
  for (let q = 0; q < 8; q++) {
    const line = (r, y, sag) => { const o = []; for (let i = 0; i <= m * 2; i++) { const a = (q * m + i / 2) / nr * TAU; o.push([X + cos(a) * r, f + y - (i % 2 ? sag : 0), Z + sin(a) * r]); } return o; };
    B.loft('chitin', rail(line(R, tip + 0.03, 0.12), UP), S4, 0.05, { col: acc, ao: 0.8 }); if (due(B)) yield;
    const F = rail(line(R, tip - 0.03, 0.12), UP), s0 = (q * m) / nr * TAU * R; B.loft('vein:' + (h.deck | 0), F, S4, 0.026, { t: (i) => s0 + F.s[i] }); if (due(B)) yield;
    for (const g of [-1, 1]) { B.loft('chitin', rail(line(R + g * (wide1 + 0.16), 3.42, 0.1), UP), S4, 0.075, { col: acc, ao: 0.6 }); if (due(B)) yield; }
    B.loft('bone', rail(line(R, crown - 0.16, -0.04), UP), S4, [0.1, 0.16], { col: acc, ao: (i) => (i % 2 ? 1 : 0.5) }); if (due(B)) yield;
  }
}

''')
open(p, "w", encoding="utf-8").write(s)
