p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/halls_great.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
sub("  const WEB = [[0, 0.12, 0.25], [0.62, 0.07, 0.6],", "  const WEB = [[-0.25, 0.12, 0.25], [0.62, 0.07, 0.6],")
sub("[0.62, -0.07, 0.6], [0, -0.12, 0.25]];\n  B.kit('haunch'", "[0.62, -0.07, 0.6], [-0.25, -0.12, 0.25]];\n  B.kit('haunch'")
sub("const Y = low ? [[2.9, 0.27, 0.6], [3.9, 0.92, 1], [crown - 0.9, 0.95, 0.5]] : [[2.9, 0.27, 0.6], [3.3, 0.52, 0.8], [3.95, 0.92, 1], [4.7, 1, 1], [crown - 0.9, 0.93, 0.45]];",
    "const Y = low ? [[3.02, 0.3, 0.6], [3.9, 0.92, 1], [crown - 0.9, 0.95, 0.5]] : [[3.02, 0.3, 0.6], [3.35, 0.56, 0.8], [3.95, 0.92, 1], [4.7, 1, 1], [crown - 0.9, 0.93, 0.45]];")
i = s.index("  for (let i = 0; i < nr; i++) {\n    const a = i / nr * TAU, F = band(a, f + 3.9)"); j = s.index("    // the comb between the streams, a small lamp in its foot", i)
s = s[:i] + r'''  // the wall's face nearest to a bearing (its middle, the way it looks: along x or z, the round being laid in blocks), where it stands unbroken from the floor to 4 m
  const face = (a, g) => {
    let best = null, bd = 0.8 / R;
    for (let k = -7; k <= 7; k++) {
      const b = a + k * 0.1 / R, dx = cos(b), dz = sin(b); let px = floor(X + dx * R), pz = floor(Z + dz * R);
      for (let d = 0.05; d < 2.9; d += 0.05) {
        const r = g ? R + d : R - d, cx = floor(X + dx * r), cz = floor(Z + dz * r); if (cx === px && cz === pz) continue;
        if (!c.solid(cx, floor(f) + 1, cz)) { px = cx; pz = cz; continue; }
        const nx = cx !== px && (cz === pz || c.solid(cx, floor(f) + 1, pz)) ? px - cx : 0, nz = nx ? 0 : pz - cz, ox = nx ? cx : px, oz = nx ? pz : cz; if (!nx && !nz) break;
        let ok = true; for (let y = 0; y < 4 && ok; y++) ok = c.solid(ox, floor(f) + y, oz) && !c.solid(ox + nx, floor(f) + y, oz + nz);
        if (ok) { const x = nx ? ox + (nx > 0 ? 1 : 0) : ox + 0.5, z = nx ? oz + 0.5 : oz + (nz > 0 ? 1 : 0), e = atan2(z - Z, x - X), w = abs(atan2(sin(e - a), cos(e - a))); if (w < bd) { bd = w; best = { x, z, n: [nx, 0, nz], a: e, r: hypot(x - X, z - Z) }; } }
        break;
      }
    }
    return best;
  };
  for (let i = 0; i < nr; i++) {
    const a = i / nr * TAU, m = spoke([X, Z], a, f), M = under(B, spoke([X, Z], a));
    for (const g of [0, 1]) {
      const v = face(a, g); B.put('saddle', m.clone().multiply(mat([R, 0, 0], g ? [[1, 0, 0], UP, Tt] : flip)), { col: acc });
      if (!v) continue;
      const d = abs(v.r - R) - wide1; if (d > 0.12) B.put('haunch', spoke([X, Z], v.a, f).multiply(mat([v.r, 0, 0], g ? [[1, 0, 0], UP, Tt] : flip, [d, 1, 1])), { col: acc });
      if (B.put('leg', mat([v.x, f, v.z], [v.n.map((q) => -q), UP, cross(v.n.map((q) => -q), UP)]), { col: acc }) && i % 2 === 0) slit(B, [v.x + v.n[0] * 0.27, f + 0.35, v.z + v.n[2] * 0.27], 0.7, v.n, acc, i % 4 ? 0.5 : 0.95);
    }
''' + s[j:]
# the bearing helper `band` stays for the middle line only
open(p, "w", encoding="utf-8").write(s)
