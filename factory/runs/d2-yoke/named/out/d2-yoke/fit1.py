def ed(p,L):
    s=open(p).read()
    for a,b in L:
        assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    open(p,"w").write(s)
ed("sentient/hollow/kspec/yoke.py",[('''    verbs={"free": "release"}, effects={},                            # (written from the panel's table at registration)
''','''    # (as the panel's table compiles them: the docs' dump reads the row without the game)
    verbs={"level": "care", "drink": "care", "true": "care", "speak": "care", "tap": "care", "dial": "care", "free": "release", "both": "release",
           "sigil": "release", "foul": "sabotage", "latch": "sabotage", "miscount": "sabotage", "ov_open": "sabotage", "ov_push": "sabotage",
           "lamp": "loot", "scale": "loot", "retune": "hive", "restart": "hive"},
    effects={"sigil": "lockout:2", "foul": "stop", "latch": "lockout:2", "miscount": "stale:ledger", "lamp": "take:lumen_cell:1", "scale": "take:salt:1",
             "ov_open": "(step)", "ov_push": "break"},
''')])
ed("docs/hollow-kinds/yoke.md",[("# The Twin Yoke (`yoke`)","# Twin Yoke (`yoke`)")])
p="web/js/hollow/kind_yoke.js"; s=open(p).read()
i=s.index("// the bar across her shoulders:"); j=s.index("function shapes(g)")
s=s[:i]+"""// the bar across her shoulders: a jawbone worn from behind.  Its arch lies low, behind the shoulder blades, so her head can go back; its rami rise over
// the shoulders outside her head and arms and come down in front to a grip across each palm.
// Origin: the middle of the line between her shoulder joints; the grips' middles at (+-HALF0, 1.0 px, -5.2 px)
const LUG = [0.365, 0.2, 0.03];                                      // where a cord is tied to it (the other mirrored)
function bar(q) {
  const w = HALF0, gy = 1.0 * PX0, gz = -5.2 * PX0, far = q < 0.7, half = [[0.43, gy + 0.01, gz - 0.01], [0.43, 0.13, gz + 0.06], [0.385, 0.195, -0.08], [0.365, 0.19, 0.06], [0.31, 0.09, 0.2], [0.18, -0.03, 0.245]];
  const u = [...half.map(mir), [0, -0.055, 0.245], ...half.slice().reverse()];
  const L = [sweep(u, (t) => 0.034 + 0.012 * Math.cos((t - 0.5) * TAU), { q, radial: far ? 5 : 8, segs: far ? 20 : 15, profile: [[1, 0], [0.7, 0.6], [0, 0.72], [-0.7, 0.6], [-1, 0], [-0.7, -0.5], [0, -0.6], [0.7, -0.5]].reverse() })];
  for (const s of [-1, 1]) {
    L.push(sweep([[s * 0.445, gy, gz], [s * w, gy + 0.006, gz], [s * (w - 0.085), gy, gz]], (t) => 0.02 * (1 - 0.35 * t), { q: 1, radial: far ? 4 : 6, nseg: far ? 2 : 5, cap: true }));      // the grip
    L.push(boneKnot([s * LUG[0], LUG[1], LUG[2]], 0.045, { q: far ? 0.3 : 0.5, seed: 5 + s }));                                                                                          // the lug its cord is tied to
    if (!far) L.push(knuckles([[s * 0.34, 0.15, 0.15], [s * 0.2, -0.01, 0.25]], { r: 0.022, out: [0, 0.3, 1], q: 0.35, seed: 9 + s }));
  }
  if (!far) L.push(knuckles([[-0.07, -0.05, 0.255], [0.07, -0.05, 0.255]], { r: 0.026, out: [0, 0, 1], q: 0.4, seed: 14 }));
  return mergeX(L);
}
"""+s[j:]
open(p,"w").write(s)
ed(p,[("P0.z = z * 0.33;","P0.z = z * 0.38;"),("P1.y = B[o] + 0.17 * B[o + 2]; P1.z = B[o + 4] + z * HALF0 * 1.12 * B[o + 1];","P1.y = B[o] + LUG[1] * B[o + 2]; P1.z = B[o + 4] + z * LUG[0] * B[o + 1];"),
 ("[s * END, y - 0.02, 0.18], [s * END, y - 0.13, 0.34]","[s * END, y + 0.02, 0.2], [s * END, y - 0.12, 0.39]"),("[s * END, y - 0.02, -0.18], [s * END, y - 0.13, -0.34]","[s * END, y + 0.02, -0.2], [s * END, y - 0.12, -0.39]"),
 ("[s * (END + 0.12), y - 0.02, 0], [s * (END + 0.2), y - 0.16, 0]","[s * (END + 0.12), y + 0.05, 0], [s * (END + 0.24), y - 0.02, 0]"),
 ("[[0, 0.06], [0.36, 0.06], [0.43, 0.035]","[[0, 0.05], [0.36, 0.05], [0.43, 0.035]"),("pathArc([s * END, 0.056, 0]","pathArc([s * END, 0.049, 0]")])
