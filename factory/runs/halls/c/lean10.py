p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
# arches: long barrels in the legs, two or three in a limb; a knuckle at the springings only where asked (o.knots)
sub("// o: y0 its feet, ys its springing, yc its point, top the ceiling, d half its depth, b half its breadth along the way, pitch (its joints), name, col, bare (no legs), far",
    "// o: y0 its feet, ys its springing, yc its point, top the ceiling, d half its depth, b half its breadth along the way, pitch (a barrel's length), name, col, bare (no legs), far,\n// knots (false: no knuckles at the springings)")
sub("p = o.pitch || 0.8, T = (g) =>", "p = o.pitch || 1.3, T = (g) =>")
sub("for (let i = 0; i <= 7; i++) { const t = i / 7, k = t * PI / 2; q.push([X(g, d + ((E - A) / 2 - d)", "for (let i = 0; i <= 6; i++) { const t = i / 6, k = t * PI / 2; q.push([X(g, d + ((E - A) / 2 - d)")
sub("if (!o.bare) { for (const g of [0, 1]) drum(U, name, [X(g, d + 0.04)", "if (!o.bare) { if (o.knots !== false) for (const g of [0, 1]) drum(U, name, [X(g, d + 0.04)")
sub("b * (1 + 0.5 * smooth(0.14, 0, t))], p, T(g), op)) done.legs[g] = 1;", "b * (1 + 0.5 * smooth(0.14, 0, t))], max(p, 1.55), T(g), op)) done.legs[g] = 1;")
sub("d: 0.135, b: 0.21, pitch: 0.8, col: acc, far: 2 });", "d: 0.135, b: 0.21, col: acc, far: 2 });")
sub("[[w / 2, yc - 0.13, s], [w / 2, yc - 0.13, e]], [0.1, 0.17], 0.5, [1, 0, 0], { col: acc, sec: S5 });", "[[w / 2, yc - 0.13, s], [w / 2, yc - 0.13, e]], [0.1, 0.17], 0.75, [1, 0, 0], { col: acc, sec: S5 });")
sub("top: g[1], d: 0.115, b: o.b || 0.15, pitch: 0.95, col });", "top: g[1], d: 0.115, b: o.b || 0.15, knots: false, col });")
sub("yc: g[1] - 0.06, d: 0.06, b: 0.09, pitch: 1.3, name: 'chitin', col, bare: true });", "yc: g[1] - 0.06, d: 0.06, b: 0.09, pitch: 3, name: 'chitin', col, bare: true });")
sub("d: last ? 0.2 : 0.14, b: last ? 0.26 : 0.19, pitch: last ? 0.7 : 0.8, col, far: 2, bare: false });", "d: last ? 0.2 : 0.14, b: last ? 0.26 : 0.19, pitch: last ? 0.8 : 1, col, far: 2 });")
# the throat
sub("const nr = max(16, 4 * round(TAU * R / (low ? 4.4 : 2.2) / 4)),", "const nr = max(16, 8 * round(TAU * R / (low ? 5.8 : 2.75) / 8)),")
sub("for (let j = 0; j <= 6; j++) { const x = x0 * (1 - j / 6); pts.push([x, ring(x), 0]); }", "for (let j = 0; j <= 5; j++) { const x = x0 * (1 - j / 5); pts.push([x, ring(x), 0]); }")
sub("    drum(b, name, [0.02, ring(0) - 0.01, 0], [0, 0, 1], [1, 0, 0], 0.17, 0.6, { low: true });\n", "")
sub("rail([[1, -0.72, 0], [0.62, -0.5, 0], [0.2, -0.14, 0], [-0.04, 0.04, 0]], [0, 0, -1]), RIB, (t) => [0.19 - 0.02 * t, 0.3 - 0.05 * t], { open: true, ao: (i) => [0.4, 0.7, 0.95, 0.8][i] })", "rail([[1, -0.72, 0], [0.5, -0.42, 0], [-0.04, 0.04, 0]], [0, 0, -1]), RIB, (t) => [0.19 - 0.02 * t, 0.3 - 0.05 * t], { open: true, ao: (i) => [0.4, 0.9, 0.8][i] })")
sub("(t) => [0.12, 0.17 * (1 + 0.5 * smooth(0.14, 0, t))], 0.79, [0, 0, -1], { sec: RIB, open: true })));", "(t) => [0.12, 0.17 * (1 + 0.5 * smooth(0.14, 0, t))], 1.58, [0, 0, -1], { sec: RIB, open: true })));")
sub("B.loft('bone', rail(line(R + g * 1.24, 3.34, 0.09), UP), S5, 0.07, { col: acc, ao: 0.3 });", "B.loft('chitin', rail(line(R + g * 1.24, 3.34, 0.09), UP), S4, 0.075, { col: acc, ao: 0.6 });")
sub("B.loft('bone', rail(line(R, max(...top) - 0.36, -0.08), UP), S6, [0.13, 0.2], { col: acc, ao: 0.7 });", "B.loft('bone', rail(line(R, max(...top) - 0.36, -0.06), UP), S5, [0.13, 0.2], { col: acc, ao: (i) => (i % 2 ? 1 : 0.5) });")
# pipes: eight rows, six or seven sides
sub("const PIPE = [[0, 0.62, 0.5], [0.08, 1, 1], [0.2, 1, 1], [0.215, 0.7, 0.35], [0.25, 0.7, 0.35], [0.265, 1, 1], [0.94, 1, 1], [0.955, 1.22, 1], [1, 1.22, 0.8], [1, 0.8, 0.15]];",
    "const PIPE = [[0, 0.62, 0.5], [0.08, 1, 1], [0.2, 1, 0.9], [0.225, 0.7, 0.25], [0.262, 1, 0.9], [0.945, 1, 1], [0.955, 1.2, 1], [1, 1.2, 0.7]];")
sub("PIPE_SEC(low ? 5 : 8)", "PIPE_SEC(low ? 4 : 6)")
sub("B.kit('pipe', 'metal', pipeGeo(B.low ? 5 : 8));", "B.kit('pipe', 'metal', pipeGeo(B.low ? 4 : 7));")
sub("yield* ring('bone', rr, yt - 0.42, [0.16, 0.24], 0.3); if (!low) { yield* ring('chitin', rr * 0.55, yt - 0.3, [0.1, 0.14], 0.24, 4);", "yield* ring('bone', rr, yt - 0.42, [0.16, 0.24], 0.5); if (!low) { yield* ring('chitin', rr * 0.55, yt - 0.3, [0.1, 0.14], 0.45, 4);")
sub("[0.13, 0.22], 0.28, T, { col, gi: 0.6 });", "[0.13, 0.22], 0.5, T, { col, gi: 0.6 });")
sub("['bone', 1.95, yt - 0.3, [0.2, 0.26], 0.32], ['chitin', 2.5, yt - 0.42, [0.1, 0.13], 0.24]", "['bone', 1.95, yt - 0.3, [0.2, 0.26], 0.4], ['chitin', 2.5, yt - 0.42, [0.1, 0.13], 0.5]")
open(p, "w", encoding="utf-8").write(s)
