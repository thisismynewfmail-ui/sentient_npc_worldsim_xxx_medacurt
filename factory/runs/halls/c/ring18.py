p="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"; s=open(p).read()
def one(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
one("""  // (the middle line: half-way between the two rails, wherever the plan lays them; without any, half-way between the walls)
  const rr = []; for (const w of h.ways || []) if (w.m === 'rack') for (const [p] of w.at) { const r = hypot(p[0] - X, p[2] - Z); if (abs(r - nth(mid, 0.5)) < 1.5) rr.push(r); }
  const R = rr.length > 40 ? (max(...rr) + min(...rr)) / 2 : nth(mid, 0.5), top = roof.map((v) => (v.length ? nth(v, 0.4) : 5));""",
"""  // (the middle line: half-way between the two rails, wherever the plan lays them - the metres of rail at each radius decide, so that the lanes to the hatches and
  // the turns pull nothing; without any, half-way between the walls. The wheels a loop turns back on: where a rail of one side goes on as the other's)
  const Rm = nth(mid, 0.5), side = [[], []], turn = [];
  for (const w of h.ways || []) if (w.m === 'rack') for (const [p, q] of w.at) {
    const r = hypot(p[0] - X, p[2] - Z), e = hypot(q[0] - X, q[2] - Z), l = hypot(q[0] - p[0], q[2] - p[2]); if (abs(r - e) < 0.12 * l && abs(r - Rm) < 1.5) side[r > Rm ? 1 : 0].push([r, l]);
  }
  const heavy = (v) => { let s = 0; v.sort((a, b) => a[0] - b[0]); for (const q of v) s += q[1]; if (s < 20) return NaN; let t = 0; for (const q of v) if ((t += q[1]) >= s / 2) return q[0]; return NaN; };
  const r0 = heavy(side[0]), r1 = heavy(side[1]), railed = r0 === r0 && r1 === r1, R = railed ? (r0 + r1) / 2 : Rm, top = roof.map((v) => (v.length ? nth(v, 0.4) : 5));
  if (railed) for (const w of h.ways) if (w.m === 'rack') for (let i = 1; i < w.at.length; i++) {
    const [p, q] = w.at[i], a = hypot(p[0] - X, p[2] - Z) - R, b = hypot(q[0] - X, q[2] - Z) - R; if ((a > 0) === (b > 0)) continue;
    let s = 0, j = i, k = i; while (j > 0 && s < 2) { const u = w.at[--j]; s += hypot(u[1][0] - u[0][0], u[1][2] - u[0][2]); } s = 0; while (k < w.at.length - 1 && s < 2) { const u = w.at[++k]; s += hypot(u[1][0] - u[0][0], u[1][2] - u[0][2]); }
    const m = w.at[j][0], n = w.at[k][1], t = (r1 - r0) / 2; if (abs(abs(hypot(m[0] - X, m[2] - Z) - R) - t) > 0.12 || abs(abs(hypot(n[0] - X, n[2] - Z) - R) - t) > 0.12) continue;
    const o = [(m[0] + n[0]) / 2 - p[0], (m[2] + n[2]) / 2 - p[2]], l = hypot(o[0], o[1]); if (l > 0.5) turn.push([p[0] + o[0] / l * t, p[2] + o[1] / l * t]);
  }""")
open(p,"w").write(s)
