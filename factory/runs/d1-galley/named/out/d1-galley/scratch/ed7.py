import re
exec(open('/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-galley/scratch/ed5.py').read().split("F('sentient")[0])
G='web/js/hollow/kind_galley.js'
t=open(G).read()
i=t.index("      bone.push(vertebralArch(HULL"); j=t.index("      // the hull's lines on the floor")
t=t[:i]+"""      bone.push(...column(HULL, 24, (t) => 0.235 - 0.115 * t, [0, 0, 1], 0.42));
      bone.push(...column(KEEL, 15, (t) => 0.15 + 0.07 * Math.sin(Math.PI * t), [1, 0, 0], 0));
"""+t[j:]
open(G,'w').write(t)
F(G,[
("// a hoop of cartilage round a path at t","""// a spine: vertebrae grown into one column - each a drum with a waist and two lips, a dark groove between it and the next -
// and off the back of each (proc) a blade raked toward the tail. r(t): how thick; back: which way its back lies
function column(P, n, r, back, proc) {
  const ts = [];
  for (let i = 0; i < n; i++) ts.push((i + 0.04) / n, (i + 0.16) / n, (i + 0.5) / n, (i + 0.84) / n, (i + 0.96) / n);
  const lobe = (t) => { const x = t * n - Math.floor(t * n), e = Math.min(x, 1 - x); return e < 0.06 ? 0.62 : e < 0.3 ? 1.12 : 0.84; };
  const out = [sweep(P, (t) => r(t) * lobe(t), { ts, radial: 7, q: 1, up: back })];
  if (proc > 0) for (let i = 1; i < n; i++) {
    const f = frameAt(P, (i + 0.5) / n, { up: back }), k = r(i / n) / 0.235, at = (d, l) => [f.P.x + f.N.x * d - f.T.x * l, f.P.y + f.N.y * d - f.T.y * l, f.P.z + f.N.z * d - f.T.z * l];
    out.push(sweep([at(0.12 * k, -0.06), at(0.32 * k, 0.05), at((0.12 + proc) * k, 0.3 * k)], (t) => 0.075 * k * (1.05 - t), { radial: 4, nseg: 3, q: 1, up: [f.B.x, f.B.y, f.B.z], profile: (a) => [0.4 * Math.cos(a), 1.5 * Math.sin(a)] }));
  }
  return out;
}
// a hoop of cartilage round a path at t"""),
("LOOP_R = 0.074","LOOP_R = 0.098"),
("(t) => 0.017 * (0.3 + 0.7","(t) => 0.02 * (0.3 + 0.7"),
("[[-0.1, 0, 0], [0, 0, 0], [0.1, 0, 0]]","[[-0.135, 0, 0], [0, 0, 0], [0.135, 0, 0]]"),
("S.m.sinew, dev.u, 16","S.m.cart, dev.u, 16"),
("0.004 + 0.007 * Math.pow(Math.sin(t * 34), 2)","0.007 + 0.013 * Math.pow(Math.sin(t * 34), 2)"),
("(0.12 + 0.62 * s.sap + 0.16 * s.sq) * lit","(0.06 + 0.3 * s.sap + 0.2 * s.sq) * lit"),
("uSep: 0.4, uFlow: 0.05","uSep: 0.9, uFlow: 0.05"),("v.sap.uAlpha = 0.86;","v.sap.uAlpha = 0.8;"),
("{ radial: 5, nseg: 14, q: 1 }));\n        bone.push(boneKnot([s * 0.6","{ radial: 5, nseg: 11, q: 1 }));\n        bone.push(boneKnot([s * 0.6"),
("(t) => 0.052 - 0.05 * t * (1 - t) - 0.008 * t, { radial: 6, nseg: 6, cap: true","(t) => 0.055 - 0.047 * t, { radial: 6, nseg: 4, cap: true"),
("[s * 0.09, HAMMER[1] + 0.04, HAMMER[2]]]","[s * 0.1, HAMMER[1] + 0.12, HAMMER[2] - 0.02]]"),
])
