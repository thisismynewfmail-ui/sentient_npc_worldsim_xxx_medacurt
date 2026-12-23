p='tests/test_hollow_decks.py'
t=open(p,encoding='utf-8').read()
def sub(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
sub("""  // what grips the Spine's wall - its collars, its clamps, the tendons round it: every point of the other sheaths' meshes by
  // it that is seen when no car is near (the knots of bone where runs meet aside)
""","""  // what grips the Spine's wall - its collars, its clamps, the tendons round it: every point of the other sheaths' meshes by
  // it that stands clear of the wall when no car is near - farther from the tube's line than any of the wall's own points
  // there: one sunk between them, over a flat of the seven-sided wall, the rounder swell may cover (the knots of bone where
  // runs meet, and what grips the other run there, aside)
  const crest = new Float32Array(400);
  for (let i = 0; i < wall.length; i += 3) { const n = nearest(net.byRun.get('spine').D, [wall[i], wall[i + 1], wall[i + 2]]); if (n[0] < 1.35) for (let k = Math.max(0, Math.floor(n[4] * 5) - 1); k <= Math.floor(n[4] * 5) + 1; k++) crest[k] = Math.max(crest[k], n[0]); }
""")
sub("    let bd = Infinity, bx = 0, by = 0, bz = 0; const q = D.pts;","    let bd = Infinity, bx = 0, by = 0, bz = 0, bs = 0; const q = D.pts;")
sub("if (d < bd) { bd = d; bx = x; by = y; bz = z; }\n    }\n    return [Math.sqrt(bd), bx, by, bz];","if (d < bd) { bd = d; bx = x; by = y; bz = z; bs = D.cum[i] + (D.cum[i + 1] - D.cum[i]) * u; }\n    }\n    return [Math.sqrt(bd), bx, by, bz, bs];")
sub("      if (nearest(spine, p)[0] < 1.6 && !knots","      const n = nearest(spine, p);\n      if (n[0] < 1.6 && n[0] > crest[Math.floor(n[4] * 5)] + 0.005 && !tubes.some((x) => x.D !== spine && nearest(x.D, p)[0] < 1.4) && !knots")
sub(" && standsOut(p) > 0.02) grips.push",") grips.push")
open(p,'w',encoding='utf-8').write(t)
