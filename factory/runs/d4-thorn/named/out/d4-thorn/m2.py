p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn/web/js/hollow/kind_thorn.js'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b)
i=s.index("    const apron = plateX("); j=s.index("    chitin.push(sweep([[0, 0.2, 0.95]"); s=s[:i]+s[j:]
r("under a plate, the hide pad","under the hide pad"); r("seatGeo, plateX }","seatGeo }")
r("[-0.62, 0.34, -0.68]","[-0.63, 0.46, -0.68]"); r("[0.63, 0.35, -0.7]","[0.64, 0.47, -0.7]")
r("longBone([-0.62, 0.33, -0.74], [0.63, 0.34, -0.76]","longBone([-0.62, 0.46, -0.735], [0.63, 0.465, -0.745]")
r("bone.push(longBone([s * 0.5, 0.745, 0.2], [s * 0.42, 0.86, -0.37], { q: h, r: 0.03, ends: 1.4, seed: 11 + s }));",
  "bone.push(ribBand([[s * 0.52, 0.72, 0.22], [s * 0.47, 0.785, -0.06], [s * 0.435, 0.835, -0.32], [s * 0.42, 0.8, -0.45], [s * 0.43, 0.72, -0.5]], 0.05, { q: h, tip: 0.2, keel: 0, up: [0, 1, 0] }));")
r(", drop] of",", drop] of")
r("0.33 - 0.21 * t + 0.12 * Math.exp(-((t / 0.07) ** 2))","0.33 - 0.21 * t + 0.24 * Math.exp(-((t / 0.075) ** 2))")
i=s.index("    chitin.push(rootFlare("); j=s.index("\n",i); s=s[:i].rstrip(' ')+s[j+1:]; r(" rootFlare,","")
r("0.17 * Math.cos(5 * a) - 0.05","0.24 * Math.cos(5 * a) - 0.07"); r("twist: 1.6,","twist: 2.3,")
i=s.index("      if (far) chitin.push(sweep(p, r, { radial: 4, nseg: 6 }));"); j=s.index("\n    }",i)
s=s[:i]+"      chitin.push(sweep(p, (t) => r * (1 + 0.35 * Math.exp(-((t / 0.12) ** 2)) + 0.3 * Math.exp(-(((1 - t) / 0.12) ** 2))), { radial: far ? 4 : 8, nseg: far ? 6 : 12, knot: far ? 0 : 0.2, q: 1 }));"+s[j:]
r("for (const [p, r, sd] of [[limb, 0.075, 3], [back, 0.055, 6]])","for (const [p, r] of [[limb, 0.075], [back, 0.052]])"); r("  conduit, coral","  coral"); r("SEAT[2] + 0.38)","SEAT[2] + 0.41)")
r("r: 0.05, ends: 1.5,","r: 0.05, ends: 1.25,"); r("r: 0.038, ends: 1.55,","r: 0.038, ends: 1.3,")
i=s.index("        const c = cu[i].pos, sg"); j=s.index("        T.set(i, a, b",i); k=s.index("\n",j)
s=s[:i]+'''        // (a hoop of tendon: up from the rest's outer edge, over her sleeve's end, down to its inner edge)
        const c = cu[i], a = v.a, b = v.b, w = v.c;
        w.x = c.pos.x; w.y = c.pos.y; w.z = c.pos.z; D._toLocal(dev, w, w);
        a.x = w.x - c.r - 0.035; b.x = w.x + c.r + 0.035; a.y = b.y = Math.min(0.83, w.y - 0.02); a.z = b.z = w.z;
        const up = w.y + c.r * 1.35 - a.y; D._toWorld(dev, a); D._toWorld(dev, b);
        T.set(i, a, b, -up, 0.011);'''+s[k:]
open(p,'w').write(s)
