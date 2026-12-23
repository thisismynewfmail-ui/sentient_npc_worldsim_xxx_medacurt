p="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"; s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:110]); s=s.replace(a,b)
one("at = { leg: [], haunch: [], saddle: [], comb: [] }","at = { leg: [], saddle: [], comb: [] }, fans = [[], []]")
one("""      const d = abs(v.r - R) - wide1, w = v.n.map((q) => -q); if (d > 0.12) { const m = spoke([X, Z], v.a, f).multiply(mat([v.r, 0, 0], half(g), [d, 1, 1])); m.g = g; m.b = v.a; m.r = v.r; at.haunch.push(m); }
""","""      const w = v.n.map((q) => -q); if (abs(v.r - R) > EDGE + 0.12) fans[g].push({ a: v.a, d: abs(v.r - R), g: g ? 1 : -1 });
""")
one("""  const at = { leg: []""","""  const EDGE = wide1 + 0.1, BEAM = high - 0.1, at = { leg: []""") if False else None
s=s.replace("at = { leg: [], saddle: [], comb: [] }, fans = [[], []]","EDGE = wide1 + 0.1, BEAM = high - 0.1, at = { leg: [], saddle: [], comb: [] }, fans = [[], []]")
a=s.index("  // a leg flat against the wall; the haunch: a web standing out"); b=s.index("  const foot = under1 - 0.02, thin = slot - 0.004")
s=s[:a]+"""  // a leg flat against the wall with a capital of bone; from it three ribs fan out, lean in along the racks' flank and carry a beam that follows both streams round the ring;
  // over the racks the saddles, half and half, to a keel
  const op = { sec: RIB, open: true, col: acc };
  yield* B.module('leg', at.leg, function* (b) {
    hose(b, 'cart', [[-0.125, 0, 0], [-0.125, 3.02, 0]], (t) => [0.12, 0.18 * (1 + 0.5 * smooth(0.14, 0, t))], 1.02, [0, 0, -1], op); yield;
    drum(b, 'bone', [-0.13, 2.98, 0], UP, [0, 0, -1], [0.14, 0.25], 0.22, { col: acc, low: true }); yield; });
  const held = new Set();
  for (const l of fans) for (const q of l) {
    const pt = (r, y, t) => { const b = q.a + t / R; return [X + cos(b) * (R + q.g * r), f + y, Z + sin(b) * (R + q.g * r)]; }, side = [-sin(q.a), 0, cos(q.a)]; q.pt = pt;
    for (const j of low ? [0] : [0, -1, 1]) {
      const P = curve([pt(q.d - 0.13, 3, 0.04 * j), pt(q.d - 0.18, 3.65, 0.12 * j), pt(lerp(q.d, EDGE, 0.5), 4.55, 0.48 * j), pt(EDGE + 0.1, 5.3, 0.95 * j), pt(EDGE, BEAM, 1.32 * j)], low ? 4 : 6);
      if (rib(B, j ? 'chitin' : 'cart', P, j ? 0.05 : 0.085, j ? 0.075 : 0.1, side, { sec: S5, e0: 1.2, e1: 0.8, col: acc }) && !j) held.add(q);
      if (due(B)) yield;
    }
    if (held.has(q)) { drum(B, 'bone', pt(EDGE, BEAM, 0), side, UP, 0.14, 0.2, { col: acc, low: true }); if (due(B)) yield; }
  }
  for (const l of fans) { if (l.length < 2) continue; const P = l.map((q) => (held.has(q) ? q.pt(EDGE, BEAM, 0) : null)); P.push(P[0]); yield* strung(B, P, 0, 0.09, 4, (Q) => B.loft('bone', rail(Q, UP), S5, 0.075, { col: acc, ao: 0.8 })); }
  const yc = crown - 0.14; yield* B.module('saddle', at.saddle, function* (b) { b.loft('cart', rail([[1.02, high + 0.13, 0], [0.88, lerp(high + 0.13, yc, 0.5), 0], [0.55, lerp(high + 0.13, yc, 0.86), 0], [-0.02, yc, 0]], [0, 0, -1]), RIB, [0.1, 0.17], { open: true, col: acc, ao: (i) => (i < 1 ? 0.5 : 1) }); yield; });
  const ridge = at.comb.map((q) => { const e = q.elements, y = c.top(floor(e[12]), floor(e[14]), h.box[4], f + 2); return y === y && y - f > crown - 0.1 ? [e[12], f + crown - 0.09, e[14]] : null; }); ridge.push(ridge[0]);
  yield* strung(B, ridge, 0, 0.07, 4, (Q) => B.loft('bone', rail(Q, UP), S5, [0.1, 0.075], { col: acc, ao: 0.8 }));
"""+s[b:]
one("up = own(stand), hung = own(held), M4 =","up = own(stand), M4 =")
one("""    const P = at.haunch.filter((q) => q.g === g).map((q) => { const r = R + (g ? 1 : -1) * max(wide1 + 0.1, abs(q.r - R) - 0.34); return hung.has(q) ? [X + cos(q.b) * r, f + 3.44, Z + sin(q.b) * r] : null; }); if (P.length < 2) continue; P.push(P[0]);""","""    const P = fans[g].map((q) => (held.has(q) ? q.pt(q.d - 0.2, 3.42, 0) : null)); if (P.length < 2) continue; P.push(P[0]);""")
one("""if (i % 4 < 3 || !low) B.lamp([X + cos(a) * r, f + 3.1, Z + sin(a) * r], 2.2, i % 4 ? 0.5 : 1.0); }""","""if (i % 4 < 3 || !low) B.lamp([X + cos(a) * r, f + 3.1, Z + sin(a) * r], 2.2, i % 4 ? 0.5 : 1.0); if (i % 2) for (const g of [-1.2, 1.2]) B.lamp([X + cos(a) * (R + g), f + 4.9, Z + sin(a) * (R + g)], 1.7, 0.45); }""")
open(p,"w").write(s)
