p="web/js/hollow/kind_galvanic.js"; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
i=s.index("const TAIL = ["); j=s.index("\n",i)
s=s[:i]+"const TAIL = [[1.32, 0], [0.95, 0.42], [0.5, 0.98], [-0.45, 0.8], [-0.85, 0.3], [-0.85, -0.3], [-0.45, -0.8], [0.5, -0.98], [0.95, -0.42]];   // its section: a blade along the back"+s[j:]
r("const VERT = 46;","const VERT = 40;")
r("""    bone.push(vertebralArch(spine, { q: 0.4, pitch: 0.68, scale: (t) => 1.15 - 0.3 * t, vert: { r: 0.14, h: 0.42, proc: 0.26, trans: 0.13 }, back: [0, 1, 0.4] }));
    chitin.push(sweep(spine, 0.085, { radial: 5, nseg: 44 }));
""","""    bone.push(sweep(spine, tail, { q: 1, profile: TAIL, nseg: VERT * 3, up: [0, 0, 1], cap: true }));
    // from every vertebra a hooked process hangs over the shells
    const C = new THREE.CatmullRomCurve3(spine.map((p) => new THREE.Vector3(p[0], p[1], p[2])), false, 'centripetal');
    for (let j = 2; j < 36; j++) {
      const p = C.getPointAt((j + 0.85) / VERT), w = 0.85 + 0.3 * Math.sin(j * 2.4);
      chitin.push(sweep([[p.x, p.y - 0.02, p.z - 0.06], [p.x + S * 0.1, p.y + 0.05, p.z - 0.27 * w], [p.x + S * 0.2, p.y - 0.17 * w, p.z - 0.4 * w]], (u) => 0.034 - 0.03 * u, { q: 1, radial: 3, nseg: 3 }));
    }
    // the cord is bound to the tail where it begins
    sinew.push(tendonWrap(spine, 0.082, 0.1, 0.165, { q: 0.6, turns: 3, w: 0.028 }));
""")
r("bone.push(rootFlare([S * -8.5, 0, 0.66], [0, 1, 0], 0.16,","bone.push(rootFlare([S * -8.51, 0, 0.67], [0, 1, 0], 0.13,")
r("[0.2, 2.28]]","[0.2, 2.2]]")
r("rootFlare([S * PILE_X, 0, 0], [0, 1, 0], 0.44, { q: far ? 0.45 : 0.55, seed: 11, spread: 2.1, h: 0.3, roots: 6 })","rootFlare([S * PILE_X, 0, 0], [0, 1, 0], 0.3, { q: far ? 0.45 : 0.55, seed: 11, spread: 2.9, h: 0.42, roots: 6 })")
r("""[[X + S * 0.25 + 0.05 * c, 3.05, 0.1 * s], [X + 0.5 * c, 2.95, 0.5 * s],""","""[[S * STING[0], STING[1], 0], [X + S * 0.12 + 0.5 * c, 3.0, 0.5 * s],""")
r("  // ---- the cord: braided, slung","  bone.push(boneKnot([S * STING[0], STING[1], 0], 0.19, { q: far ? 0.3 : 0.6, seed: 12, sy: 1.15 }));\n  // ---- the cord: braided, slung")
r("""    if (k % 3 === 1 && !far) bone.push(ribBand([[x, 2.0, 0.74], [x, 2.3, 0.95], [x, 2.75, 1.0]], 0.05, { q: 0.45, tip: 0.1 }));  // dorsal spines on the wall side
""","")
# seat
i=s.index("    chitin.push(sweep([[x, 0, 0.012]"); j=s.index("    const st = seatGeo(",i)
s=s[:i]+"""    // (the seat's block itself, 0.625 m each way, is drawn by the world under it: no waist can be cut into it, so the hull lies close on it)
    chitin.push(sweep([[x, 0, 0], [x, 0.3, 0], [x, SEAT.h - 0.012, 0]], (u) => 0.33 - 0.012 * u, { q: 1, cap: true, profile: HULL, nseg: far ? 1 : 2 }));
"""+s[j:]
r("    // a step under her feet, on two struts from the seat's foot\n","""    // four roots of bone climb its corners and run out over the floor; from the hind ones two ribs clasp each flank, below her hem
    for (const d of [-1, 1]) {
      for (const e of [-1, 1]) bone.push(sweep([[x + d * 0.5, 0.0, e * 0.44], [x + d * 0.4, 0.07, e * 0.37], [x + d * 0.325, 0.24, e * 0.322], [x + d * 0.305, 0.45, e * 0.305], [x + d * 0.29, SEAT.h - 0.03, e * 0.29]], (u) => 0.046 - 0.02 * u + 0.012 * Math.exp(-Math.pow((u - 0.42) / 0.1, 2)), { q: 1, radial: 5, nseg: 7 }));
      for (let j = 0; j < 2; j++) bone.push(sweep([[x + d * 0.3, 0.2 + 0.13 * j, 0.32], [x + d * 0.375, 0.15 + 0.13 * j, 0.14], [x + d * 0.37, 0.12 + 0.13 * j, -0.08], [x + d * 0.325, 0.16 + 0.12 * j, -0.26]], (u) => 0.026 - 0.016 * u, { q: 1, radial: 4, nseg: 6 }));
    }
    // a step under her feet, on two struts from the seat's foot
""")
i=s.index("      // an arm of bone out of the shell's foot"); j=s.index("    // her bypass:",i)
s=s[:i]+"""      // an arm of bone, knuckled, out of the shell's rim: it comes in low round her, bears the cushion and ends under the plate
      const rim = at(edge(OUTER, x, d, t), 0.36), L = (n) => [x + d * REST[n][0], SEAT.h + REST[n][1], SEAT.z + REST[n][2]];
      bone.push(sweep([[rim[0] + d * 0.01, rim[1], rim[2] + 0.02], [rim[0] - d * 0.05, rim[1] - 0.1, rim[2] - 0.12], [x + d * 0.6, py - 0.17, -0.02], low(L(0)), low(L(2)), low(L(3)), [px, py - 0.045, pz - 0.02]], ARM, { q: 1, radial: 6, nseg: 14, cap: true, profile: FLESHLESS, up: [0, 1, 0] }));
      // the plate, ribbed; behind it the cushion for her sleeve, quilted between the ribs that clasp it: sealed hide, dry
      chitin.push(latheX([[0.05, 0.0], [0.058, -0.01], [0.102, -0.004], [0.11, -0.03], [0.0, -0.05]], { seg: 8, q: 1 }).translate(px, py, pz - 0.02));
      sinew.push(sweep([0, 1, 2, 3].map(L), (u) => 0.055 * (0.62 + 0.38 * Math.pow(Math.sin(Math.PI * Math.min(1, 0.12 + u * 0.8)), 0.5)) * (1 - 0.13 * Math.pow(Math.cos(TAU * 1.5 * u), 6)), { q: 1, radial: 7, nseg: 9, cap: true, profile: PADDED, up: [0, 1, 0] }));
      for (const n of [1, 2]) {
        const c = L(n);
        bone.push(sweep([[c[0] - d * 0.058, c[1] + 0.012, c[2]], [c[0] - d * 0.05, c[1] - 0.024, c[2]], [c[0] + d * 0.05, c[1] - 0.026, c[2]], [c[0] + d * 0.064, c[1] + 0.022, c[2]]], 0.0095, { q: 1, radial: 3, nseg: 5 }));
      }
    }
"""+s[j:]
i=s.index("// the pedestal's section:"); j=s.index("const STEP_Y",i)
s=s[:i]+"""// the seat's hull: the block's own square with its edges broken
const HULL = [[1, 0.9], [0.9, 1], [-0.9, 1], [-1, 0.9], [-1, -0.9], [-0.9, -1], [0.9, -1], [1, -0.9]].map(([a, b]) => [a, b]);
const SQ = Object.assign((a) => { const c = Math.cos(a), s = Math.sin(a), r = 1 / Math.pow(c * c * c * c * c * c + s * s * s * s * s * s, 1 / 6); return [c * r, s * r]; }, { least: 12 });

"""+s[j:]
i=s.index("const PADDED ="); j=s.index("// three strands laid",i)
s=s[:i]+"""const PADDED = (a) => [0.42 * Math.cos(a), Math.sin(a)];
// where a sleeved forearm lies behind its plate, elbow to wrist (from her seat, her right side; her left is its mirror): the
// middle of the cushion, 2.3 cm under its face - low at the elbow, for the elbows of the small
const REST = [[0.385, 0.238, -0.045], [0.375, 0.255, -0.1], [0.355, 0.284, -0.15], [0.335, 0.302, -0.2]];
const low = (p) => [p[0], p[1] - 0.042, p[2]];       // (the arm runs this far under it)
const FLESHLESS = [[0.55, 0], [0.42, 0.7], [0, 1], [-0.45, 0.6], [-0.62, 0], [-0.45, -0.6], [0, -1], [0.42, -0.7]];      // its section: flat above, a keel below
// how thick the arm is along it: a trumpet where it leaves the shell, a knuckle at the bend, broad under the cushion, thin to the plate
const ARM = (u) => 0.03 + 0.045 * Math.exp(-u * 16) + 0.018 * Math.exp(-Math.pow((u - 0.36) / 0.05, 2)) + 0.02 * Math.exp(-Math.pow((u - 0.72) / 0.13, 2));
"""+s[j:]
open(p,"w").write(s)
