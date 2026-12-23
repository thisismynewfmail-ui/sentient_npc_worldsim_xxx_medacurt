p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
sub("  const R = nth(mid, 0.5), W = nth(wide, 0.5), top = roof.map((v) => (v.length ? nth(v, 0.4) : 5)), roofAt = (x) => { const t = clamp(x / 0.5, 0, 3.99), i = floor(t); return lerp(top[i], top[i + 1], t - i); };\n",
    "  // (the middle line: half-way between the two rails, wherever the plan lays them; without any, half-way between the walls)\n  const rr = []; for (const w of h.ways || []) if (w.m === 'rack') for (const [p] of w.at) { const r = hypot(p[0] - X, p[2] - Z); if (abs(r - nth(mid, 0.5)) < 1.5) rr.push(r); }\n  const R = rr.length > 40 ? (max(...rr) + min(...rr)) / 2 : nth(mid, 0.5), top = roof.map((v) => (v.length ? nth(v, 0.4) : 5));\n")
sub("  const mid = [], wide = [], roof", "  const mid = [], roof")
sub("    mid.push((b[0] + b[1]) / 2); wide.push((b[1] - b[0]) / 2);\n", "    mid.push((b[0] + b[1]) / 2);\n")
open(p, "w", encoding="utf-8").write(s)
