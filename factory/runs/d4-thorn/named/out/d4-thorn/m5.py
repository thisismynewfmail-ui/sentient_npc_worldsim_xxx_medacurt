import re
p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn/web/js/hollow/kind_thorn.js'; s=open(p).read()
i=s.index("    chitin.push(sweep([[0, 0.2, 0.95]"); j=s.index("\n",i)
s=s[:i]+"""    chitin.push(tubeGrid([[0.02, 0.12, 0.95], [-0.02, 0.0, 0.42], [0.02, 0.0, -0.06], [0, 0.17, -0.22], [0, 0.42, -0.24]], (t, a) => (0.12 + 0.05 * t) * (1 + 0.14 * Math.cos(4 * a)),
      { radial: far ? 5 : 9, segs: far ? 4 : 7, twist: 2, q: 1, cap: true }));"""+s[j:]
s=re.sub(r"c\.pad\.scale\([^)]*\)\.translate\([^)]*\)","c.pad.scale(0.88, 1, 0.8).translate(0, SEAT[1] - 0.575, SEAT[2] - 0.09)",s)
s=s.replace("the lap: a black bough out of the trunk under the hide pad","the lap: a root that runs under the floor's skin and rises beneath her, the hide pad (no wider than her\n    // skirt falls), her back's pad")
s=s.replace("""skirt falls), her back's pad of the library's couch on it, her back's pad leaned with her""","""skirt falls) and her back's pad leaned with her: the library's couch""")
s=s.replace("run = st.on ? dev.pwK : 0","run = st.on !== false ? dev.pwK : 0").replace("{ on: 1, tmp","{ tmp")
open(p,'w').write(s)
