p="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"; s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("""// ------------------------------------------------------------------------------------------------- the Vital Column
// The rail round""","""// a cable from point to point (null: nothing carries it there), sagging between them; a stretch that would stand in the way is left out, so that every end lies in what
// carries it. fn(points, the first one's number) draws one piece of at most `most` stretches
function* strung(B, P, sag, r, most, fn) {
  let run = [], i0 = 0;
  const go = () => { if (run.length > 1) fn(run, i0); run = []; };
  for (let i = 0; i < P.length; i++) {
    const a = P[i], b = P[i + 1], m = a && b && [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - sag, (a[2] + b[2]) / 2];
    if (!m || ![0, 0.25, 0.5, 0.75, 1].every((t) => { const q = t < 0.5 ? on([a, m], t * 2) : on([m, b], t * 2 - 1); return B.mask.ball(q[0], q[1], q[2], r); })) { go(); continue; }
    if (!run.length) { run.push(a); i0 = i; } run.push(m, b); if (run.length > most * 2) { go(); if (due(B)) yield; }
  }
  go(); if (due(B)) yield;
}

// ------------------------------------------------------------------------------------------------- the Vital Column
// The rail round""")
one("""  yield* B.module('haunch', at.haunch, function* (b) {""","""  const held = yield* B.module('haunch', at.haunch, function* (b) {""")
one("""  // from foot to foot a cable with the thread of light under it; a cable along either wall, through the haunches
  const m = nr / 8;
  for (let q = 0; q < 8; q++) {
    const line = (r, y, sag) => { const o = []; for (let i = 0; i <= m * 2; i++) { const a = (q * m + i / 2) / nr * TAU; o.push([X + cos(a) * r, f + y - (i % 2 ? sag : 0), Z + sin(a) * r]); } return o; };
    B.loft('chitin', rail(line(R, foot - 0.09, 0.07), UP), S4, 0.042, { col: acc, ao: 0.8 }); if (due(B)) yield;
    const F = rail(line(R, foot - 0.14, 0.07), UP), s0 = (q * m) / nr * TAU * R; B.loft('vein:' + (h.deck | 0), F, S4, 0.026, { t: (i) => s0 + F.s[i] }); if (due(B)) yield;
    for (const g of [-1, 1]) { B.loft('chitin', rail(line(R + g * 1.55, 3.42, 0.1), UP), S4, 0.075, { col: acc, ao: 0.6 }); if (due(B)) yield; }
  }
}""","""  // from foot to foot a cable with the thread of light under it; a cable along either wall, through the haunches
  const own = (l) => new Set(l.map((q) => q.from || q)), up = own(stand), hung = own(held), M4 = at.comb.map((q) => (up.has(q) ? [q.elements[12], f, q.elements[14]] : null)); M4.push(M4[0]);
  const high_ = (y) => M4.map((q) => q && [q[0], f + y, q[2]]), step = TAU / nr * R;
  yield* strung(B, high_(foot - 0.09), 0.07, 0.05, 4, (P) => B.loft('chitin', rail(P, UP), S4, 0.042, { col: acc, ao: 0.8 }));
  yield* strung(B, high_(foot - 0.14), 0.07, 0.03, 6, (P, i) => { const F = rail(P, UP); B.loft('vein:' + (h.deck | 0), F, S4, 0.026, { t: (k) => i * step + F.s[k] }); });
  for (const g of [0, 1]) {
    const P = at.haunch.filter((q) => q.g === g).map((q) => (hung.has(q) ? [X + cos(q.b) * (R + (g ? 1.55 : -1.55)), f + 3.42, Z + sin(q.b) * (R + (g ? 1.55 : -1.55)), q.i] : null)); if (P.length < 2) continue; P.push(P[0]);
    yield* strung(B, P.map((q, i) => q && q.slice(0, 3)), 0.1, 0.09, 4, (Q) => B.loft('chitin', rail(Q, UP), S4, 0.075, { col: acc, ao: 0.6 }));
  }
  // over the wheels the rails turn back on: the bearing, held off the vault by six arms, a ring of light round it
  for (const [x, z] of turn) {
    const y1 = c.top(floor(x), floor(z), h.box[4], f + 2), y0 = f + high + 0.05; if (y1 !== y1 || y1 - y0 < 0.5) continue; const U = under(B, mat([x, y0, z])), H = y1 - y0;
    if (!B.mask.ball(x, y0 + 0.4, z, 0.3)) continue;
    drum(U, 'cart', [0, 0.17, 0], UP, [1, 0, 0], 0.3, 0.34, { col: acc }); drum(U, 'chitin', [0, 0.45, 0], UP, [1, 0, 0], 0.24, 0.24, { col: acc, low: true }); U.loft('cart', rail([[0, 0.5, 0], [0, H, 0]], [1, 0, 0]), S6, 0.16, { col: acc, ao: 0.6 }); yield;
    for (let i = 0; i < 6; i++) { const a = (i + 0.5) / 6 * TAU, u = [cos(a), 0, sin(a)], w = [-u[2], 0, u[0]], at1 = (r, y) => [u[0] * r, y, u[2] * r]; rib(U, 'cart', [at1(0.22, 0.2), at1(0.62, 0.34), at1(1.0, H * 0.72), at1(1.22, H + 0.05)], 0.1, 0.07, w, { col: acc, e0: 0.9, e1: 0.9 }); if (due(B)) yield; }
    U.loft('glow', rail([0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => [cos(i / 8 * TAU) * 0.325, 0.17, sin(i / 8 * TAU) * 0.325]), UP), S4, 0.014, { col: acc, gi: 1 }); bead(U, [0, 0.1, 0], [0, -1, 0], 0.8, acc, 0.5); yield;
  }
}""")
one("""if (d > 0.12) at.haunch.push(spoke([X, Z], v.a, f).multiply(mat([v.r, 0, 0], half(g), [d, 1, 1])));""","""if (d > 0.12) { const m = spoke([X, Z], v.a, f).multiply(mat([v.r, 0, 0], half(g), [d, 1, 1])); m.g = g; m.b = v.a; m.i = i; at.haunch.push(m); }""")
open(p,"w").write(s)
