p='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d4-thorn/web/js/hollow/kind_thorn.js'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b)
r('''  return withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', k);
}
const keyed = (g, k) => withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', k);
''','''  return keyed(g, k);
}
// every vertex of a shape keyed to the limb's piece k (withAttr leaves an attribute that is already there)
function keyed(g, k) { withAttr(withAttr(withAttr(g, 'aT', 0), 'aW', 0), 'aK', k).attributes.aK.array.fill(k); return g; }
// a membrane seen from both sides in one draw (the shader throws away the back of a face): a second copy turned over, which
// breathes the same way (its weight is negative along the turned normal)
function twoSided(g) {
  const b = g.clone(), N = b.attributes.normal.array, W = b.attributes.aW.array, I = b.index.array;
  for (let i = 0; i < N.length; i++) N[i] = -N[i];
  for (let i = 0; i < W.length; i++) W[i] = -W[i];
  for (let i = 0; i < I.length; i += 3) { const t = I[i + 1]; I[i + 1] = I[i + 2]; I[i + 2] = t; }
  return mergeX([g, b]);
}
''')
r("{ q, nu: 12, nv: 4, sag: 0.09","{ q, nu: 9, nv: 3, sag: 0.09"); r("    return mergeX(out);\n  };\n  g.thornFans","    return twoSided(mergeX(out));\n  };\n  g.thornFans")
r("r = trunkR(t) * 1.02, c = Math.cos(a), s = Math.sin(a);","r = trunkR(t) * 1.08, c = Math.cos(a), s = Math.sin(a);")
i=s.index("    bone.push(ribBand(wind"); j=s.index("\n",i)
s=s[:i]+"    bone.push(sweep(wind, (t) => 0.05 * (1 - 0.65 * t) * (0.8 + 0.35 * Math.abs(Math.sin(t * 16))), { radial: far ? 4 : 6, nseg: far ? 12 : 28, cap: true }));"+s[j:]
r("0.013 * (1 - 0.6 * t)","0.019 * (1 - 0.6 * t)")
# the lap
i=s.index("    const lap = [["); j=s.index("    chitin.push(c.pad.translate")
s=s[:i]+'''    const apron = plateX(0.5, 0.62, { q: far ? 0.3 : 0.4, seams: [2, 1] });
    if (apron.studs) apron.studs.dispose();
    chitin.push(apron.plate.rotateX(-Math.PI / 2).translate(0, 0.46, 0.0));
    chitin.push(sweep([[0, 0.2, 0.95], [0, 0.32, 0.5], [0, 0.38, 0.0], [0, 0.42, -0.26]], (t) => 0.2 - 0.1 * t, { radial: far ? 5 : 8, nseg: far ? 3 : 6, cap: true, knot: 0.25 }));
'''+s[j:]
r("the lap: an apron of black plates over the anchor, the hide pad","the lap: a black bough out of the trunk under a plate, the hide pad")
r("c.backPad.rotateX(LEAN - 0.17).translate(0, 0.62, SEAT[2] + 0.36)","c.backPad.scale(1, 0.82, 1).rotateX(LEAN - 0.17).translate(0, 0.62, SEAT[2] + 0.38)")
r("[-0.68, 0.32, -0.04], [-0.55, 0.24, -0.66], [-0.6, -0.06, -1.02]","[-0.7, 0.36, -0.04], [-0.62, 0.34, -0.68], [-0.66, -0.06, -1.06]")
r("[0.7, 0.34, -0.1], [0.56, 0.26, -0.7], [0.7, -0.06, -1.0]","[0.71, 0.38, -0.1], [0.63, 0.35, -0.7], [0.76, -0.06, -1.04]")
r("[s * 0.55, 0.7, 0.24], [s * 0.53, 0.72, -0.36]","[s * 0.5, 0.745, 0.2], [s * 0.42, 0.86, -0.37]")
r("[s * 0.6, 0.52, 0.06], [s * 0.55, 0.69, 0.0]","[s * 0.6, 0.6, 0.06], [s * 0.48, 0.77, 0.02]")
r("bone.push(longBone([-0.56, 0.24, -0.72], [0.57, 0.26, -0.75], { q: h, r: 0.034, ends: 1.6, knobs: 3, seed: 6 }))","chitin.push(longBone([-0.62, 0.33, -0.74], [0.63, 0.34, -0.76], { q: far ? q : 0.6, r: 0.045, ends: 1.4, knobs: 3, bow: 0.01, seed: 6 }))")
r("a.x = sg * 0.6; a.y = 0.71; a.z = -0.2;","a.x = sg * 0.5; a.y = 0.8; a.z = -0.2;")
r("uTint: rawCol(0.16, 0.09, 0.06), uAlpha: 0.72","uTint: rawCol(0.24, 0.12, 0.075), uAlpha: 0.78")
# ember
r("import { FLUIDS, setWord } from './bmat.js';","import { FLUIDS, HIVE_GLOW, hexInto, setWord } from './bmat.js';")
r("    v.tick = 0;","    v.hue = null; v.tick = 0;")
r('''    if (v.gdv) v.gdv.uI''','''    // (the one tree in the hive with a fire of its own colour, unless the player gave the device another)
    if (v.hue !== dev.look.hue) { v.hue = dev.look.hue; if (v.hue === HIVE_GLOW) hexInto(dev.u.uGlowC, '#ff5a1a'); }
    if (v.gdv) v.gdv.uI''')
open(p,'w').write(s)
