p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def block(a, b, t):
    global s
    assert s.count(a) == 1 and s.count(b) >= 1, (s.count(a), s.count(b), a[:80])
    i = s.index(a); j = s.index(b, i + 1); s = s[:i] + t + s[j:]
block("// ---- the Long Throat: two streams", "function* longThroat(B, h) {", r'''// ---- the Long Throat: two streams of racks pass overhead, one on either side of its middle line (transport.md 3.1). The rings stand round them: up either wall a leg
// and a swelling haunch of cartilage, across the crown a saddle that dips over both rails (for them to be bound to), and in the hand's breadth between the streams a comb
// of bone, thin as a blade, with a light in its foot; one thread of light runs from foot to foot under the racks with the deck's slow pulse in it, and draws the curve.
// The room each stream needs (metres from the middle line, from .. to; over the floor, from .. to), 5 cm to spare:
const RACKS = [0.05, 1.1, 3.3, 5.98];
''')
block("  const nr = max(16, 8 * round(TAU * R / (low ? 5.8 : 3.15) / 8)),", "// ---- stairs: an arch over every step", r'''  const nr = max(16, 8 * round(TAU * R / (low ? 5.8 : 3.15) / 8)), flip = [[-1, 0, 0], UP, [0, 0, -1]], [slot, wide1, under1, high] = RACKS, crown = max(...top), Tt = [0, 0, 1];
  B.glow = acc; B.amb = 0.025;
  for (let i = 0; i < nr; i++) { const a = (i + 0.5) / nr * TAU, r = R + (i % 2 ? 0.8 : -0.8); if (i % 4 < 3 || !low) B.lamp([X + cos(a) * r, f + 3.1, Z + sin(a) * r], 2.2, i % 4 ? 0.5 : 1.0); }
  yield;
  // the parts, for the ring's outer half (the inner one is the same turned round): a leg against the wall; the haunch (a web standing out from the wall with a flange along
  // its edge, one metre deep, drawn in to the depth there is); the saddle's half; the comb
  const WEB = [[0, 0.12, 0.25], [0.62, 0.07, 0.6], [0.82, 0.24, 0.85], [1, 0.08, 1], [1, -0.08, 1], [0.82, -0.24, 0.85], [0.62, -0.07, 0.6], [0, -0.12, 0.25]];
  B.kit('haunch', 'cart', () => sketch((b, name) => { const Y = low ? [[2.9, 0.27, 0.6], [3.9, 0.92, 1], [crown - 0.9, 0.95, 0.5]] : [[2.9, 0.27, 0.6], [3.3, 0.52, 0.8], [3.95, 0.92, 1], [4.7, 1, 1], [crown - 0.9, 0.93, 0.45]]; b.skin(name, Y.length, 8, (i, j) => [-WEB[j][0] * Y[i][1], Y[i][0], WEB[j][1] * (0.75 + 0.5 * Y[i][1]), WEB[j][2] * Y[i][2]], { flip: true }); }));
  B.kit('saddle', 'cart', () => sketch((b, name) => b.loft(name, rail([[1.05, high + 0.16, 0], [0.55, high + 0.13, 0], [0.24, lerp(high, crown, 0.62), 0], [-0.02, crown - 0.16, 0]], [0, 0, -1]), RIB, (t) => [0.12, 0.26 - 0.06 * t], { open: true, ao: (i) => (i < 1 ? 0.6 : 1) })));
  B.kit('leg', 'bone', () => sketch((b, name) => hose(b, name, [[-0.125, 0, 0], [-0.125, 3.1, 0]], (t) => [0.12, 0.18 * (1 + 0.5 * smooth(0.14, 0, t))], low ? 5 : 1.55, [0, 0, -1], { sec: RIB, open: true })));
  const foot = under1 - 0.02, thin = slot - 0.012;
  B.kit('comb', 'bone', () => sketch((b, name) => {
    const P = [[crown, 0.34, 0.5]], m = low ? 3 : 5; for (let i = 0; i < m; i++) { const y = lerp(crown - 0.55, foot + 0.5, i / (m - 1)), v = lerp(0.3, 0.17, i / (m - 1)); P.push([y + 0.2, v * 0.32, 0.6], [y, v, 1]); } P.push([foot, 0.03, 1]);
    b.loft(name, rail(P.map((q) => [0, q[0], 0]), [0, 0, 1]), [[1, 0, 1], [0, 1, 0.8], [-1, 0, 1], [0, -1, 0.8]], (t, i) => [thin, P[i][1]], { ao: (i) => P[i][2] });
  }));
  for (let i = 0; i < nr; i++) {
    const a = i / nr * TAU, F = band(a, f + 3.9), G = band(a, f + 1.5), m = spoke([X, Z], a, f), M = under(B, spoke([X, Z], a));
    for (const g of [0, 1]) {
      const v = F[g], v0 = G[g], sg = g ? 1 : -1, turn = g ? [[1, 0, 0], UP, Tt] : flip;
      B.put('saddle', m.clone().multiply(mat([R, 0, 0], turn)), { col: acc });
      if (!v || abs(v - R) > 2.9) continue;
      const d = abs(v - R) - wide1; if (d > 0.12) B.put('haunch', m.clone().multiply(mat([v, 0, 0], turn, [d, 1, 1])), { col: acc });
      if (!v0 || abs(v0 - v) > 0.4) continue;
      if (B.put('leg', m.clone().multiply(mat([v0, 0, 0], turn)), { col: acc }) && i % 2 === 0) slit(M, [v0 - sg * 0.27, f + 0.35, 0], 0.7, [-sg, 0, 0], acc, i % 4 ? 0.5 : 0.95);
    }
    // the comb between the streams, a small lamp in its foot
    if (B.put('comb', m.clone().multiply(mat([R, 0, 0])), { col: acc })) { M.loft('glow', rail([[R, f + foot - 0.13, 0], [R, f + foot + 0.02, 0]], Tt), S4, 0.036, { col: acc, gi: 1 }); sheet(M, 'glowSoft', [R, f + foot - 0.06, 0], [1, 0, 0], UP, 0.4, 0.4, acc, 0.6); }
    if (i % 4 === 3) yield;
  }
  // from foot to foot a cable with the thread of light under it; a cable along either wall, through the haunches
  const m = nr / 8;
  for (let q = 0; q < 8; q++) {
    const line = (r, y, sag) => { const o = []; for (let i = 0; i <= m * 2; i++) { const a = (q * m + i / 2) / nr * TAU; o.push([X + cos(a) * r, f + y - (i % 2 ? sag : 0), Z + sin(a) * r]); } return o; };
    B.loft('chitin', rail(line(R, foot - 0.09, 0.07), UP), S4, 0.042, { col: acc, ao: 0.8 }); if (due(B)) yield;
    const F = rail(line(R, foot - 0.14, 0.07), UP), s0 = (q * m) / nr * TAU * R; B.loft('vein:' + (h.deck | 0), F, S4, 0.026, { t: (i) => s0 + F.s[i] }); if (due(B)) yield;
    for (const g of [-1, 1]) { B.loft('chitin', rail(line(R + g * 1.55, 3.42, 0.1), UP), S4, 0.075, { col: acc, ao: 0.6 }); if (due(B)) yield; }
  }
}

''')
open(p, "w", encoding="utf-8").write(s)
# the stand-in racks to the corrected rails
import re
for q in ("look.mjs", "peek.mjs"):
    q = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/halls/c/" + q; t = open(q).read()
    assert t.count("[[28.85, 0], [27.15, 0.37]]") == 1 and t.count("f + 5.75") == 1
    t = t.replace("[[28.85, 0], [27.15, 0.37]]", "[[28.55, 0], [27.45, 0.37]]").replace("f + 5.75", "f + 5.5")
    open(q, "w").write(t)
