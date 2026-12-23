def F(p,rs):
    t=open(p).read()
    for a,b in rs:
        assert t.count(a)==1,(p,t.count(a),a[:100]); t=t.replace(a,b)
    open(p,'w').write(t)
F('sentient/hollow/dev_galley.py',[
('"ship": 0, "cpl": 1, "rel": 0.0}','"ship": 0, "wr": 0, "cpl": 1, "rel": 0.0}'),
('''if nid and crew.inboard[i])
''','''if nid and crew.inboard[i])
        st["wr"] = sum(1 << i for i, nid in enumerate(crew.nid) if nid and P._place(dev, i).get("wrap"))
'''),
('''        place(dev, slot)["wrap"] = True
''','''        place(dev, slot)["wrap"] = True
        self.tile(H, dev, hive)
'''),
('label="Wrap her hands", when=lambda c: "Her hands are wrapped." if c.v["wrap"] else None)','label="Wrap her loom", when=lambda c: "It is wrapped." if c.v["wrap"] else None,\n                 tip="Cloth where her hands go: her forearms ache less.")'),
('"Gasket flesh"','"Oarlocks and pumps"'),
])
F('sentient/hollow/klines/galley.py',[('"Cloth round both palms. She','"Cloth wound round the loom where her hands go. She')])
F('sentient/hollow/kspec/galley.py',[('"ship": 0, "cpl": 0, "rel": 0.25}','"ship": 0, "wr": 0, "cpl": 0, "rel": 0.25}')])
G='web/js/hollow/kind_galley.js'
F(G,[
('Eight\n// oars cross the rowers\' laps, pivot in sockets of flesh and end on the rack;','Eight\n// oars cross the rowers\' laps, pivot in oarlocks strung with sinew and end on the rack;'),
('''squeezed on every pull; the pipes overhead - st.sap, the whole hive's, surging with the stroke; the valve on the keel -
// st.rel, its breath of sap in the air.''','''squeezed on every pull; the pipes overhead - st.sap, the whole hive's: they fill from the main at the stern toward the bow, and
// past the sap they are empty ribs; the loops on each loom - shut over her hands while the oar is hers, hanging open when it is
// in; the cloth on it - st.wr; the valve on the keel - st.rel, its breath of sap in the air.'''),
('longBone, vertebralArch, collarAt, sac, seatGeo, torus, sph }','longBone, vertebralArch, collarAt, sac, torus, sph, frameAt }'),
('// the sockets of flesh the oars pivot in','// the oarlocks the oars pivot in'),
('''const PIPE = (s) => [[s * 0.24, -0.05, 5.15], [s * 0.3, 1.1, 5.38], [s * 0.42, 2.35, 4.95], [s * 0.56,''','''// the sap main: one, out of the floor at the stern, where it goes to every deck; it parts into two pipes that run forward under
// the spine to the bow. MAIN_T: its share of their length, as the fluid's level counts it (0 the floor, 1 the bow)
const MAIN = [[0, -0.12, 5.06], [0, 0.32, 5.05], [0, 0.78, 5.13]], MAIN_T = 0.1;
const PIPE = (s) => [[0, 0.7, 5.12], [s * 0.13, 1.12, 5.2], [s * 0.3, 1.75, 5.14], [s * 0.45, 2.45, 4.7], [s * 0.56,'''),
('B_LEVER = 14, N_BONES = 15;','B_LEVER = 14, B_LOOP = 15;      // (15-22: each oar\'s two loops)'),
('''      put(i, ribBand([at(-0.18),''','''      // the loops: two bands of sinew an oar, turning on the loom - over her hands, or hanging open under it
      for (const x of OAR.hand) put(B_LOOP + i, sweep([-1.8, -1.2, -0.6, 0, 0.6, 1.2, 1.8].map((b) => [s * x, LOOP_R * Math.cos(b), LOOP_R * 1.12 * Math.sin(b)]), (t) => 0.017 * (0.3 + 0.7 * Math.sin(Math.PI * t)), { radial: 4, nseg: 8, q: 1, up: [1, 0, 0], profile: (b) => [1.5 * Math.cos(b), 0.42 * Math.sin(b)] }));
      put(i, ribBand([at(-0.18),'''),
('const keyed = (g, k)','const LOOP_R = 0.074;\nconst keyed = (g, k)'),
# hammer
('''  // the hammer: a neck of vertebrae with a heavy skull-less head, a knob of bone wrapped in sinew
''','''  // the hammer: a neck of vertebrae that ends in a beak - a hooked blade toward the skin, a crest swept back, plates down its cheeks
'''),
('''  put(B_HAMMER, sac({ r: [0.11, 0.125, 0.15], c: [0, HAMMER_L, -0.03], seg: 10, ring: 7, stalk: 0, lobes: [[1.57, -1.57, 0.25, 0.6], [1.0, 1.2, 0.18, 0.5]], q: far ? 0.45 : 0.8 }));
''','''  put(B_HAMMER, ribBand([[0, HAMMER_L + 0.13, 0.3], [0, HAMMER_L + 0.1, 0.13], [0, HAMMER_L + 0.05, 0], [0, HAMMER_L - 0.03, -0.12], [0, HAMMER_L - 0.15, -0.17]], 0.115, { q: far ? 0.45 : 0.8, k: 0.55, up: [1, 0, 0], head: 0.35, tip: 0.2, keel: 0.5, segs: 18,
    width: (t) => 0.3 + 0.9 * Math.pow(Math.sin(Math.PI * Math.min(1, t * 0.86 + 0.06)), 1.3) }));
  if (!far) for (const s of [-1, 1]) for (let k = 0; k < 3; k++) put(B_HAMMER, ribBand([[s * 0.02, HAMMER_L + 0.12 - k * 0.07, 0.1 - k * 0.09], [s * 0.13, HAMMER_L + 0.05 - k * 0.08, 0.05 - k * 0.08], [s * (0.1 + 0.02 * k), HAMMER_L - 0.09 - k * 0.05, 0.03 - k * 0.055]], 0.05, { q: 0.6, up: [0, 0, 1], tip: 0.15, segs: 14, radial: 5 }));
'''),
# shapes
('''the drum's skin: a dish drawn tight, its middle free to move; and the four pumps, which are the same wet membrane''','''the drum's skin: a dish drawn tight, its middle free to move'''),
('''  g.galleyPumps = mergeX(PUMPS.map((z, i) => sac({''','''  // the four pumps and the eight oarlocks' webs: one veined membrane, in the colour the panel gives it (aW: how much a pull moves it)
  const lock = (i) => { const h = sac({ r: [0.095, 0.105, 0.12], c: [bankOf(i) * GATE_X, GATE_Y, gateZ(i)], seg: 10, ring: 6, stalk: 0, lobes: [[1.57, 0.4, 0.14, 0.5], [1.4, 3.3, 0.16, 0.5], [0.5, 1.8, 0.12, 0.5]], q: 0.8 }); h.attributes.aW.array.fill(0.12); return h; };
  g.galleyPumps = mergeX([...Array.from({ length: 8 }, (_, i) => lock(i)), ...PUMPS.map((z, i) => sac({'''),
('''[0.5, 0.17], [0.7, 0.13]], q: 0.9 })));
''','''[0.5, 0.17], [0.7, 0.13]], q: 0.9 }))]);
  // cloth wound on a loom where her hands go (st.wr)
  g.galleyCloth = sweep([[-0.1, 0, 0], [0, 0, 0], [0.1, 0, 0]], (t) => 0.043 + 0.004 * Math.sin(t * 31), { radial: 6, nseg: 6, cap: true, q: 1 });
'''),
('''two pipes, one draw (the fluid program draws its own glass)
''','''the main and its two pipes, one draw; aT along them all from the floor to the bow (uLevel: how far the sap has come)
'''),
('''  const tube = (q, n, radial) => mergeX([-1, 1].map((s) => sweep(PIPE(s), (t) => 0.066 * (1 + 0.16 * Math.sin(t * 60) * Math.sin(t * 60)), { nseg: n, radial, q, aK: 0 })));
''','''  const along = (h, a, b) => { const T = h.attributes.aT.array; for (let i = 0; i < T.length; i++) T[i] = a + (b - a) * T[i]; return h; };
  const tube = (q, n, radial) => mergeX([along(sweep(MAIN, (t) => 0.105 - 0.02 * t, { nseg: 4, radial: radial + 1, q }), 0, MAIN_T), ...[-1, 1].map((s) => along(sweep(PIPE(s), 0.06, { nseg: n, radial, q, cap: true }), MAIN_T * 0.86, 1))]);
'''),
("reads: ['on', 'sr', 'sap', 'ship', 'cpl', 'rel']","reads: ['on', 'sr', 'sap', 'ship', 'wr', 'cpl', 'rel']"),
("ship: 0, cpl: 1, rel: 0 }, st2","ship: 0, wr: 0, cpl: 1, rel: 0 }, st2"),("ship: 36, cpl: 0","ship: 36, wr: 10, cpl: 0"),
("0.9, 'glow', (d)","0.9, '#ff9a6a', (d)"),("2.0, 'sap', (d)","2.0, '#ffc040', (d)"),
("chitin = [], flesh = [], glow = [];","chitin = [], cart = [], glow = [];"),
# spine
("scale: (t) => 1.9 - 0.85 * t, vert: { r: 0.115, h: 0.2, proc: 0.2, trans: 0.13 }","scale: (t) => 1.95 - 0.8 * t, vert: { r: 0.115, h: 0.275, proc: 0.2, trans: 0.13 }"),
("sweep(HULL, (t) => 0.21 - 0.1 * t, { radial: 7, nseg: 25, q: 1 })","sweep(HULL, (t) => 0.15 - 0.07 * t, { radial: 5, nseg: 20, q: 1 })"),
("vert: { r: 0.1, h: 0.17, proc: 0.07, trans: 0.16 }, back: [0, 1, 0] }","vert: { r: 0.105, h: 0.25, proc: 0.07, trans: 0.16 }, back: [0, 1, 0] }"),
("(0.13 + 0.1 * Math.sin(Math.PI * t)) * (1 + 0.12 * Math.pow(Math.cos(t * 37), 6)), { radial: 8, nseg: 36, q: 1, profile: (a) => [Math.cos(a), 1.55 * Math.sin(a)] }","(0.11 + 0.08 * Math.sin(Math.PI * t)), { radial: 6, nseg: 24, q: 1, profile: (a) => [Math.cos(a), 1.55 * Math.sin(a)] }"),
('''    bone.push(rootFlare([0, 0, 5.47]''','''    // light in the seams: down both flanks of the keel, under the rack
    if (!far) for (const s of [-1, 1]) glow.push(sweep([[s * 0.17, 0.25, 4.3], [s * 0.3, 0.2, 2.5], [s * 0.34, 0.19, 0], [s * 0.31, 0.19, -2.4], [s * 0.18, 0.16, -4.2]], (t) => 0.004 + 0.007 * Math.pow(Math.sin(t * 34), 2), { radial: 3, nseg: 40, q: 1 }));
    bone.push(rootFlare([0, 0, 5.47]'''),
# bench
('''        const b = seatGeo('bench', { q: 0.3, len: 1.16, d: 0.42, h: SEAT_Y - 0.01, seed: 5 + i, stretcher: false });
        bone.push(b.frame.translate(s * BANK, 0, z + 0.05)); chitin.push(b.pad.translate(s * BANK, 0, z + 0.05));
        chitin.push(sweep([[s * 0.12, 0.1, z + 0.34], [s * 0.6, 0.05, z + 0.42], [s * 1.1, 0.05, z + 0.26], [s * 1.5, 0.08, z + 0.2]], (t) => 0.095 - 0.05 * t, { radial: 5, nseg: 8, q: 1, knot: 0.3 }));
        bone.push(sweep([[s * 1.3, 0.13, z - 0.5], [s * 1.95, 0.1, z - 0.56], [s * 2.52, 0.13, z - 0.5]], (t) => 0.034 + 0.05 * (t - 0.5) * (t - 0.5), { radial: 5, nseg: 3, cap: true, q: 1 }));
''','''        // (a saddle on a stump of the root, no wider than her hips: a skirt falls past it on every side)
        chitin.push(sac({ r: [0.225, 0.05, 0.17], c: [s * BANK, SEAT_Y - 0.052, z + 0.02], seg: 12, ring: 6, stalk: 0, sq: [0.6, 0.6], q: 0.8 }));
        bone.push(sweep([[s * BANK, SEAT_Y - 0.07, z + 0.03], [s * BANK, 0.27, z + 0.05], [s * (BANK - 0.02), 0.12, z + 0.08], [s * (BANK - 0.05), 0.03, z + 0.1]], (t) => 0.062 + 0.07 * Math.pow(1 - t, 5) + 0.06 * t * t * t, { radial: 7, nseg: 8, q: 1, knot: 0.13 }));
        chitin.push(sweep([[s * 0.12, 0.1, z + 0.34], [s * 0.6, 0.05, z + 0.42], [s * 1.1, 0.05, z + 0.26], [s * 1.6, 0.05, z + 0.16], [s * 2.05, 0.04, z + 0.1], [s * 2.42, 0.0, z - 0.02]], (t) => 0.095 - 0.075 * t, { radial: 5, nseg: 9, q: 1, knot: 0.3 }));
        for (const d of [-1, 1]) bone.push(ribBand([[s * BANK + d * 0.03, 0.16, z + 0.06], [s * BANK + d * 0.13, 0.12, z + 0.0], [s * BANK + d * 0.17, 0.0, z - 0.1]], 0.034, { q: 0.6, up: [0, 1, 0], tip: 0.12, segs: 12, radial: 5 }));
'''),
('(where her feet push: a plate of bone grown up off the rail, falling away','(where her feet push: a plate of bone grown up off the floor, falling away'),
('[[s * BANK, 0.235, z - 0.27], [s * BANK, 0.168, z - 0.39]','[[s * BANK, 0.2, z - 0.27], [s * BANK, 0.155, z - 0.39]'),
('// the socket: a claw of bone reaching out of the keel, a ball of flesh held in it, the oar through the ball','// the oarlock: a claw of bone reaching out of the keel, horns up either side of the oar, a web of sinew strung between (shapes)'),
('''        flesh.push(sac({ r: [0.095, 0.1, 0.115], c: [s * GATE_X, GATE_Y, gz], seg: 10, ring: 6, stalk: 0, lobes: [[1.57, 0.4, 0.14, 0.5], [1.4, 3.3, 0.16, 0.5], [0.5, 1.8, 0.12, 0.5]], q: 0.8 }));
''',''),
# drum scutes
('''    if (!far) {
      for (let k = 0; k < 10; k++) { const a''','''    if (!far) {
      // pointed plates over the shell, each root under the next one's edge, from the rim back to the crown
      for (let k = 0; k < 9; k++) {
        const a = (k + 0.5) / 9 * TAU, p = (r, z, t) => [DRUM[0] + Math.cos(t) * r, DRUM[1] + Math.sin(t) * r, DRUM[2] - z];
        chitin.push(ribBand([p(0.7, 0.06, a), p(0.64, 0.22, a + 0.05), p(0.46, 0.39, a + 0.13), p(0.2, 0.5, a + 0.26), p(0.04, 0.6, a + 0.4)], 0.2, { q: 0.6, k: 0.16, keel: 0.9, keelSide: 1, up: p(0.94, 0.3, a + 0.05).map((v, i) => v - DRUM[i]), head: 0.8, tip: 0.1, segs: 9, radial: 6 }));
      }
      for (let k = 0; k < 10; k++) { const a'''),
# pumps
('''        flesh.push(sweep([[0, 0.36, z], [0, 0.5, z], [0, RACK_Y - 0.1, z]], (t) => 0.13 - 0.07 * t, { radial: 7, nseg: 3, q: 1 }));
''','''        chitin.push(sweep([[0, 0.36, z], [0, 0.5, z], [0, RACK_Y - 0.1, z]], (t) => 0.13 - 0.07 * t, { radial: 7, nseg: 3, q: 1 }));
'''),
(' + 0.03 * Math.pow(t, 8), { radial: 5, nseg: 14, q: 1 }));',', { radial: 5, nseg: 14, q: 1 }));\n        bone.push(boneKnot([s * 0.6, 3.17, z], 0.1, { q: 0.6, seed: 90 + i, sz: 1.5 }));      // (where it grows into the pipe)'),
('''chitin.push(torus(0.185, 0.026, [0, RACK_Y + 0.1, z], [Math.PI / 2, 0, 0], 3, 11), torus(0.165, 0.022, [0, RACK_Y - 0.03, z], [Math.PI / 2, 0, 0], 3, 11));       // (hooped, as a cask is)
        bone.push(collarAt(up, 0.42 + 0.06 * i, 0.045, { q: 0.6, seed: 24 + i, w: 0.05 }));
''','''for (const [t, y] of [[0.3, 0.13], [-0.34, 0.05]]) chitin.push(torus(0.19, 0.022, [0, RACK_Y + y, z], [Math.PI / 2 + t, t * 0.6, 0], 3, 10));       // (strapped crosswise with sinew)
'''),
('''      // the pipes hang from the spine in slings of bone
''','''      // the pipes' own bones: hoops of cartilage on a dark strap, there whether sap stands in them or not
      cart.push(...[[MAIN, 3, 0.1]].flatMap(([P, n, r]) => Array.from({ length: n }, (_, k) => hoop(P, (k + 0.6) / n, r, 9))));
      for (const s of [-1, 1]) {
        const P = PIPE(s);
        for (let k = 0; k < 25; k++) cart.push(hoop(P, (k + 0.7) / 25.4, 0.062, 7));
        chitin.push(sweep(P.map((p) => [p[0] * 1.02, p[1] - 0.062, p[2]]).slice(2), 0.02, { radial: 3, nseg: 14, q: 1 }));
      }
      bone.push(rootFlare([0, 0, 5.06], [0, 1, 0], 0.1, { q: 0.6, seed: 21, spread: 2.1, h: 0.24, roots: 4, seg: 10, nv: 4 }), boneKnot([0, 0.74, 5.13], 0.13, { q: 0.6, seed: 23, sx: 1.2 }));
      // the skull the spine ends in: it holds the drum, and the pipes run home into it
      bone.push(boneKnot([0, 2.86, -5.02], 0.2, { q: 0.8, seed: 61, sx: 1.7, sy: 0.75, sz: 1.25, lobes: 8 }));
      // the pipes hang from the spine in slings of bone
'''),
('[s * 0.3, 2.9, -4.3], [s * 0.16, 2.78, -4.95]];','[s * 0.3, 2.92, -4.3], [s * 0.16, 2.85, -4.95]];'),
('return { base: far ? { bone, chitin } : { bone, chitin, flesh, glow } };','return { base: far ? { bone, chitin } : { bone, chitin, cart, glow } };'),
('// ---- the shapes whose channels',"""// a hoop of cartilage round a path at t
function hoop(P, t, r, ts) {
  const f = frameAt(P, t), m = new THREE.Matrix4().makeBasis(f.N, f.B, f.T).setPosition(f.P);
  return torus(r, 0.013, [0, 0, 0], [0, 0, 0], 3, ts).applyMatrix4(m);
}

// ---- the shapes whose channels"""),
# build
('''    v.pump = { uLL: dev.u.uLL, uGlowC: rawCol(1, 0.5, 0.14), uGlowI: 0, uPh: Math.PI / 2, uAmp: 0.01, uK: 0 };
    D._mesh(g.galleyPumps, S.m.mv('flesh', 'BREATHE'), v.pump, near);
''','''    v.pump = D._memb(v, { uLL: dev.u.uLL, uTint: hexCol('#7a3a34'), uAlpha: 0.97, uVeinC: rawCol(0.2, 0.04, 0.04), uVein: 0.9, uInnerC: rawCol(1, 0.5, 0.14), uInner: 0, uSeed: 5 + dev.seed % 7, uPh: Math.PI / 2, uAmp: 0.01, uK: 0 });
    D._mesh(g.galleyPumps, S.m.mv('membF', 'BREATHE'), v.pump, near).renderOrder = 9;
    // the cloth on the looms: two an oar, none until somebody winds it
    v.cloth = D._inst(g.galleyCloth, S.m.sinew, dev.u, 16, near); v.cloth.count = 0; v.cloth.visible = false;
    v.cm = new THREE.Matrix4();
'''),
('uLevel: 1, uSep: 0.4, uFlow: 0.05, uBub: 0.6, uI: 0, uMode: 1,','uLevel: 0.5, uSep: 0.4, uFlow: 0.05, uBub: 0.6, uI: 0, uMode: 0,'),
('    let n = 0;\n','    let n = 0, wound = 0;\n    const cloth = st.wr | 0;\n'),
('''      m[12] = i % 2 ? -GATE_X : GATE_X; m[13] = GATE_Y; m[14] = ROWS[i >> 1] + OAR.pz;
''','''      m[12] = i % 2 ? -GATE_X : GATE_X; m[13] = GATE_Y; m[14] = ROWS[i >> 1] + OAR.pz;
      // its loops, turned about the loom: over her hands, or let go and hanging under it
      const o = M[B_LOOP + i].elements, q = Math.PI * (z < 0.4 ? z * 2.5 : 1), cq = Math.cos(q), sq1 = Math.sin(q);
      for (let k = 0; k < 3; k++) { o[k] = m[k]; o[4 + k] = cq * m[4 + k] + sq1 * m[8 + k]; o[8 + k] = cq * m[8 + k] - sq1 * m[4 + k]; o[12 + k] = m[12 + k]; }
      if (f.full && there && ((cloth >> i) & 1)) for (let k = 0; k < 2; k++) {
        const x = OAR.hand[k] * (i % 2 ? -1 : 1), c = v.cm.elements;
        for (let j = 0; j < 12; j++) c[j] = m[j];
        c[12] = m[12] + x * m[0]; c[13] = m[13] + x * m[1]; c[14] = m[14] + x * m[2];
        v.cloth.setMatrixAt(wound++, v.cm);
      }
'''),
('''    v.first = false;
    // 3.''','''    v.first = false;
    if (f.full) { v.cloth.count = wound; v.cloth.visible = wound > 0; if (wound > 0) v.cloth.instanceMatrix.needsUpdate = true; }
    // 3.'''),
('v.pump.uGlowI += glowStep((0.08 + 0.35 * s.sq) * lit - v.pump.uGlowI);','v.pump.uInner += glowStep((0.1 + 0.5 * s.sq) * (0.3 + 0.7 * s.sap) * lit - v.pump.uInner);'),
('v.sap.uI += glowStep((0.08 + 0.72 * s.sap + 0.16 * s.sq) * lit - v.sap.uI);\n    v.sap.uAlpha = 0.55 + 0.4 * s.sap;','v.sap.uLevel = 0.015 + 0.985 * s.sap;                                        // (the length of pipe that has sap in it)\n    v.sap.uI += glowStep((0.12 + 0.62 * s.sap + 0.16 * s.sq) * lit - v.sap.uI);\n    v.sap.uAlpha = 0.86;'),
('v.web.uVeinC.copy(c); v.drum.uVeinC.copy(c); v.pump.uGlowC.copy(c).lerp(v.sap.uC1, 0.5); }','v.pump.uTint.copy(c); v.web.uVeinC.copy(c); v.drum.uVeinC.copy(c); }'),
('v.haze.uColor.copy(c); }','v.haze.uColor.copy(c); v.pump.uInnerC.copy(c); }'),
])
t=open(G).read().replace("export default KIND;","KIND._shapes = shapes;                                                  // (for whoever weighs them without a scene)\nexport default KIND;"); open(G,'w').write(t)
F('web/js/hollow/pose_galley.js',[
("if (h.m === 'whisper') p.headY = (p.headY || 0) + 0.24 * bank;       // (toward the bench across the keel)","if (h.m === 'talk') p.headY = (p.headY || 0) + 0.24 * bank;          // (a whisper: toward the bench across the keel)"),
("    if (C.md.talk) p.headY = (p.headY || 0) + 0.2 * C.side;\n",""),
("the gasket it pivots in","the oarlock it pivots in"),
])
