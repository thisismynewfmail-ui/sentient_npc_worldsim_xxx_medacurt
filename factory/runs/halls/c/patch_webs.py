p = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/art-h3/web/js/hollow/conduits.js"
s = open(p, encoding="utf-8").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110])
    s = s.replace(a, b)
sub("  // webbing: two runs climbing the column side by side (vertical stretches within 2.6 m, 2 m of height in common)\n",
    "  // two runs climbing the column side by side (vertical stretches within 2.6 m, 2 m of height in common) are laced together: cords of sinew from one to\n  // the other and back, slack between them, a turn of each round its main (a sheet of webbing there stood in the well like a painted board)\n")
sub("      this.acc[d < 0 ? 0 : d].flesh.push(withAttr(webbing(pa, pb, { sag: 0.12, sagDir: [0, 0, 0], ties: Math.max(1, Math.round((hi - lo) / 3)), nu: 10, nv: 4, q: 0.6 }), 'aR', 0));\n      yield;\n",
    r'''      const n = Math.max(2, Math.round((hi - lo) / 1.7)), h = (hi - lo - 0.8) / n, at = (q, k) => [q[0][0], hi - 0.4 - k * h, q[0][2]];
      for (let k = 0; k < n; k++) for (const [u, v] of [[pa, pb], [pb, pa]]) {
        const a = at(u, k), b = at(v, k + 0.62), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 0.16, (a[2] + b[2]) / 2];
        this.acc[d < 0 ? 0 : d].flesh.push(withAttr(sweep([a, m, b], (t) => 0.03 + 0.045 * Math.pow(Math.abs(2 * t - 1), 2.5), { nseg: 7, radial: 5, twist: 5, profile: FLAT(0.7) }), 'aR', 0));
        if (k % 4 === 3) yield;
      }
      yield;
''')
sub("import { conduit, sweep, rootFlare, boneKnot, tendonWrap, boneClamp, webbing, mergeX,", "import { conduit, sweep, FLAT, rootFlare, boneKnot, tendonWrap, boneClamp, mergeX,")
open(p, "w", encoding="utf-8").write(s)
