p='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/kind_look.js'
s=open(p).read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep("""// one mass (a beetle's back on two rooted feet), one spine along its ridge (the pale contour that reads at 30 m), seven ribs
// that grip it,""","""// one mass (a beetle: black plates over an olive belly, on two rooted feet), one spine along its ridge (the pale contour that
// reads at 30 m), seven ribs that grip it,""")
# the belly, and points on the whole skin (armour or belly, whichever stands out)
rep("""const axis = (t) => C.getTangentAt(t).toArray();
""","""const axis = (t) => C.getTangentAt(t).toArray();
// the belly under the plates, turned toward her and down (2.3 rad from the ridge): sinew, the middle value between lacquer and bone
const BA = 2.3, belly = (n) => Array.from({ length: n + 1 }, (_, k) => { const t = 0.07 + 0.86 * k / n; return on(t, BA, -0.45 * R(t)); });
const skin = (t, a, d) => { const r = R(t), b = Math.abs(a - BA), k = 0.55 * r * Math.sin(b), B = b < 1.3 && k < 0.72 * r ? 0.55 * r * Math.cos(b) + Math.sqrt(0.5184 * r * r - k * k) : 0; return on(t, a, Math.max(r * 1.05, B) - r + d); };
""")
i=s.index("// ---- MOVE 4 and 7, the ribs:"); j=s.index("// ---- MOVE 5, the forelimbs")
s=s[:i]+"""// ---- MOVE 4 and 7, the ribs: [t, how far round (rad), breadth]. Uneven steps, seven lengths, each from the ridge over the black
// plates and closed on the belly; none behind her head (x -0.4..0.35 stays a calm dark plate). The sixth broke once and is bound
const RIBS = [[0.165, 2.35, 0.05], [0.245, 2.0, 0.062], [0.325, 2.75, 0.074], [0.4, 1.3, 0.052], [0.625, 2.6, 0.07], [0.705, 1.15, 0.056], [0.785, 2.2, 0.052]];
const rib = ([t, a1]) => { const L = []; for (let k = 0; k <= 7; k++) { const u = k / 7; L.push(skin(t + 0.016 * Math.sin(u * 3), -0.12 + (a1 + 0.12) * u, 0.034 - 0.022 * u * u)); } return L; };

"""+s[j:]
i=s.index("    // the middle value: skin between two pairs of ribs"); j=s.index("    // the feet: the arch grows out of the floor")
s=s[:i]+"""    // the belly: one segment for every plate, sunk between them
    const nb = far ? 8 : 12; sinew.push(carapace(belly(nb), (t) => 0.72 * R(0.07 + 0.86 * t), { n: nb, keel: 0, flare: 0.1, overlap: 0.15, radial: 12, q: far ? 0.4 : 0.6 }));
"""+s[j:]
rep("cart = far ? bone : [], membF = [], membB = [], glow = [];","cart = far ? bone : [], glow = [];")
rep("return { base: { bone, chitin, membF, glow } }; }      // (far they rest: no draw of their own; one pass of skin)","return { base: { bone, chitin, glow } }; }      // (far they rest: no draw of their own)")
rep("const far = q < 0.7, bone = [], chitin = [], sinew = far ? chitin : [],","const far = q < 0.7, bone = [], chitin = [], sinew = [],")
rep("return { base: { bone, chitin, glow } }; }","return { base: { bone, chitin, sinew, glow } }; }")
rep("return { base: { bone, chitin, sinew, cart, membF, membB, glow }, plates };","return { base: { bone, chitin, sinew, cart, glow }, plates };")
rep("vert: { r: 0.092, h: 0.13, proc: 0.13, trans: 0.1 }, back: [0, 0.25, 1], discs: 0, seed: 4 }","vert: { r: 0.1, h: 0.15, proc: 0.1, trans: 0.09 }, back: [0, 0.25, 1], discs: 0, seed: 4 }")
rep("webbing, ","")
# the light: between belly and plates
rep("for (const [t, a0, a1] of [[0.292, 0.7, 2.3], [0.375, 0.5, 2.5], [0.672, 0.8, 2.3]]) { const p = []; for (let k = 0; k <= 10; k++) p.push(on(t, a0 + (a1 - a0) * k / 10, 0.004));","for (const [t, a0, a1] of [[0.29, 1.55, 2.9], [0.372, 1.5, 3.0], [0.668, 1.55, 2.9]]) { const p = []; for (let k = 0; k <= 10; k++) p.push(skin(t, a0 + (a1 - a0) * k / 10, 0.004));")
# the spoon: 3 cm further back, 2.5 cm lower
rep("[0, 0.97, 0.34], [0, 0.985, 0.215]]","[0, 0.945, 0.36], [0, 0.96, 0.245]]")
rep("(x +-0.17, y 0.39 .. 0.6 over the seat, its face at z 0.17)","(x +-0.17, y 0.375 .. 0.575 over the seat, its face at z 0.2)")
rep(".translate(0, 0.98, 0.198));",".translate(0, 0.955, 0.228));")
rep("[[-w, 0.98 + y, 0.196], [-w * 0.6, 0.98 + y * 1.05, 0.232], [0, 0.975 + y * 0.9, 0.25], [w * 0.6, 0.98 + y * 1.05, 0.232], [w, 0.98 + y, 0.196]]","[[-w, 0.955 + y, 0.226], [-w * 0.6, 0.955 + y * 1.05, 0.262], [0, 0.95 + y * 0.9, 0.28], [w * 0.6, 0.955 + y * 1.05, 0.262], [w, 0.955 + y, 0.226]]")
rep("budget: { draws: 9, drawsFar: 4, tris: 14000 },","budget: { draws: 7, drawsFar: 4, tris: 14000 },")
open(p,'w').write(s)
p='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/check_fit.py'
s=open(p).read()
rep('"hair": 0.055}','"hair": 0.1}')
open(p,'w').write(s)
# the value classes by the materials' own brightness: dark < 0.2 <= middle < 0.7 <= bone
p='/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/look/sketch.mjs'
s=open(p).read()
rep("CLS = { chitin: 0, metal: 0, throat: 0, sinew: 0, flesh: 1, cart: 1, resin: 1, membF: 1, membB: 1, bone: 2 };","CLS = { chitin: 0, metal: 0, throat: 0, flesh: 0, sinew: 1, cart: 1, resin: 1, membF: 1, membB: 1, bone: 2 };      // (LIT's colours: under 0.2, up to 0.7, over)")
open(p,'w').write(s)
