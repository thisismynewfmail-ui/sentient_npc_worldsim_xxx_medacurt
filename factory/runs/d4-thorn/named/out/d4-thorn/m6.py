import re
p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn/web/js/hollow/kind_thorn.js'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b)
i=s.index("    chitin.push(tubeGrid([[0.02, 0.12, 0.95], [-0.02, 0.0"); j=s.index("cap: true }));",i)+len("cap: true }));")
s=s[:i]+"""    for (const [x, z, k] of [[-0.17, -0.3, 1], [0.14, -0.14, 0.9], [0.19, -0.42, 0.8]]) {
      chitin.push(sweep([[x * 0.3, 0.02, 0.5], [x * 1.3, 0.03, 0.06], [x * 1.45, 0.2, z * 0.7], [x * 0.9, 0.36, z], [x * 0.7, 0.46, z]], (t) => k * (0.034 + 0.02 * Math.pow(Math.abs(2 * t - 1), 3)), { radial: far ? 3 : 5, nseg: far ? 4 : 8, knot: 0.25, cap: true }));
    }"""+s[j:]
r("the lap: a root that runs under the floor's skin and rises beneath her,","the lap: three thin roots that run under the floor's skin and rise beneath her,")
r("function limbs() {","""// a growth of the tree: a limpet of `n` sharp ridges round the middle c, r across and h tall (never a smooth knob)
const ridged = (c, r, h, n, q, sg = 1) => tubeGrid([[c[0], c[1] - h * 0.5 * sg, c[2]], [c[0], c[1], c[2]], [c[0], c[1] + h * 0.5 * sg, c[2]]],
  (t, a) => r * (0.12 + 0.88 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.22 + 0.76 * t)), 0.8)) * (1 + 0.24 * Math.cos(n * a) * (1 - 0.5 * t)), { radial: Math.max(5, Math.round(n * 2 * q)), nseg: q < 0.7 ? 3 : 5, twist: 3, q: 1, cap: true });
function limbs() {""")
i=s.index("    out.push(keyed(boneKnot([0, 0, 0], 0.085"); j=s.index("  });",i)
s=s[:i]+"    out.push(keyed(ridged([0, 0, 0], 0.1 - 0.014 * i, 0.1, 7 - i, 1), 7 + i));\n"+s[j:]
i=s.index("    bone.push(boneKnot([0, 2.74, 0.82]"); j=s.index("\n",i)
s=s[:i]+"""    const hub = at(0.665);
    bone.push(tubeGrid(pathArc([hub[0], 2.7, hub[2] + 0.02], 0.215, 0, TAU, 14, 'y'), (t, a) => 0.052 * (1 + 0.45 * Math.pow(Math.abs(Math.sin(t * TAU * 3.5)), 5)) * (1 + 0.2 * Math.cos(3 * a)), { closed: true, radial: far ? 4 : 6, nseg: far ? 9 : 26, q: 1 }));
    bone.push(ridged(at(0.99), 0.13, 0.17, 6, q));"""+s[j:]
r("a knot of bone where the boughs hang","a knuckled collar of bone the boughs hang from")
r("chitin.push(boneKnot(f.bend, 0.075, { q: 0.5, seed: 20 + i }));","chitin.push(ridged(f.bend, 0.085, 0.13, 5, 0.8));")
i=s.index("    bone.push(boneKnot([bx, by - 0.02, bz]"); j=s.index("\n",i)
s=s[:i]+"    bone.push(ridged([bx, by - 0.03, bz], 0.13, 0.12, 7, q, -1), ridged([bx, by + BOLE_H + 0.02, bz], 0.1, 0.12, 6, q));"+s[j:]
r(" boneKnot,","")
open(p,'w').write(s)
