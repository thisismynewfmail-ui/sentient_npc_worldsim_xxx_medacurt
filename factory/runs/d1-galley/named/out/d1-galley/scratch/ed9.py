exec(open('/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-galley/scratch/ed5.py').read().split("F('sentient")[0])
G='web/js/hollow/kind_galley.js'; P='web/js/hollow/pose_galley.js'
t=open(G).read(); i=t.index("      // the loops: two bands of sinew an oar"); j=t.index("      put(i, ribBand([at(-0.18)")
t=t[:i]+"""      // the loops: two straps of sinew an oar, from the loom past the ends of her fingers and back to it - shut before her hands, or hanging open under it
      for (const x of OAR.hand) put(B_LOOP + i, sweep([[-1, 0.02], [-0.93, -0.6], [-0.5, -1], [0.5, -1], [0.93, -0.6], [1, 0.02]].map(([a, b]) => [s * (x + a * LOOP_W), 0, b * LOOP_R]), (t) => 0.02 + 0.012 * Math.sin(Math.PI * t), { radial: 4, nseg: 8, q: 1, up: [0, 1, 0], profile: (b) => [1.35 * Math.cos(b), 0.45 * Math.sin(b)] }));
"""+t[j:]
open(G,'w').write(t)
F(G,[("const LOOP_R = 0.112;","const LOOP_R = 0.09, LOOP_W = 0.125;                                                                               // (how far it stands off the loom; half its length along it)"),
("q = Math.PI * (z < 0.4 ? z * 2.5 : 1)","q = -0.5 * Math.PI * (z < 0.4 ? z * 2.5 : 1)"),
("its loops, turned about the loom: over her hands","its loops, turned about the loom: shut before her hands"),
("the loops on each loom - shut over her hands while","the loops on each loom - shut before her hands while"),
("[s * BANK, 0.2, z - 0.27]","[s * BANK, 0.188, z - 0.27]"),
])
F(P,[("end: 0.835","end: 0.95"),("L = B.lowerArm - 1.3, b","L = B.lowerArm - 0.7, b"),
("// the elbow for the distance; w:","// the elbow for the distance (the bar lies 0.7 px short of her fingers' end); w:")])
