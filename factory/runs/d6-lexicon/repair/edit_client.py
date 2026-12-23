import re
P='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon/web/js/hollow/kind_lexicon.js'
s=open(P,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80])
    s=s.replace(a,b)
def span(a,b,new):
    """replace from the start of a up to the start of b"""
    global s
    assert s.count(a)==1,(s.count(a),a[:80])
    i=s.index(a); j=s.index(b,i)
    s=s[:i]+new+s[j:]

span('// kind_lexicon.js','import * as THREE','''// kind_lexicon.js - the Lexicon Well: the listening hook. One spine grows out of a root behind the seat, climbs over her head
// and bends down to hold a hopper of black plates; the seat is a scuted saddle on a tail of the same root; a second, small
// spine rises before her and carries a tray. Things from the Vault Hall drop one by one down the throat in the hook into the
// hopper; three tendrils take one at a time and set it on the tray; an ear of cartilage on a coiled root, off to her left,
// listens to what she calls it; then the tray tips and one of five ringed throats, fanned at five heights, takes the thing.
//
// WHAT EACH PART SHOWS: the parcels in the hopper - st.q less the one on the tray; the thing on the tray - st.it, the very
// thing; the tray's tilt, the open lid and the lit plaque - st.rt (0 food, 1 tools, 2 medicine, 3 coins, 4 valuables; -1 not
// yet); the tray stuck halfway - st.jam; the plaques' glyphs one place on - st.swap; the plaques lit in turn - st.clue (the
// lock's order); the ear's bearing and its light - does it ask (st.on, power, her hold's `ask`), does she speak; its greying
// - st.salt; the thread along the hook - does the Well run.
''')
rep('''longBone, conduit, spineColumn, horn, plateX, box,
  collarAt, seatGeo, torus }''','''conduit, carapace, spineColumn, horn, box, seatGeo }''')
rep('''const EAR_PATH = [EAR, [-0.93, 1.26, -0.12], [-0.92, 1.54, -0.32], [-0.79, 1.68, -0.45], [-0.63, 1.7, -0.52]];''',
'''const EAR_PATH = [EAR, [-0.96, 1.26, -0.12], [-0.97, 1.54, -0.32], [-0.86, 1.68, -0.45], [-0.7, 1.71, -0.52]];
// the ear's fan: the bearing of each of its seven spokes about the horn's axis, and its length (no two alike)
const FAN = [[0.15, 0.26], [1.0, 0.205], [1.8, 0.24], [2.75, 0.18], [3.7, 0.215], [4.5, 0.19], [5.4, 0.25]];''')

# ---- plaque frames, after the lids
rep('''// parcels in the hopper: where each lies''','''// the brow of each throat: a tablet that hangs outside the rim, toward whoever stands before the Well, and its frame
const BROW = GUL.map((g, i) => {
  const d = new THREE.Vector3(g[0] * 0.5, 0, g[2] + 0.45).normalize(), n = d.clone().addScaledVector(AX[i], 0.3).normalize();
  const x = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), n).normalize(), y = new THREE.Vector3().crossVectors(n, x);
  const p = new THREE.Vector3(g[0], g[1], g[2]).addScaledVector(d, g[3] * 1.08 + 0.045).addScaledVector(AX[i], -0.05);
  return { p, n, m: new THREE.Matrix4().makeBasis(x, y, n) };
});

// parcels in the hopper: where each lies''')

# ---- ear geometry, cuffs
span('const earGeo = (q)','// a cuff: a broad','''// the ear: a long horn that opens into a fan of seven spokes, webbed between them, its rim notched where a spoke stands out,
// two ridges round its floor
function earGeo(q) {
  const at = (k, f) => earAt(FAN[k % 7][0], FAN[k % 7][1] * f, 0.05 * f * f), n = FAN.length, list = [horn(EAR_PATH, { q, r0: 0.045, r1: 0.085, flare: 2, radial: 9, segs: 13 })];
  for (let k = 0; k < n; k++) {
    const line = (j) => [at(j, 0.3), at(j, 0.62), at(j, 0.9)];
    list.push(ribBand([at(k, 0.28), at(k, 0.65), at(k, 1.04)], 0.016, { q, segs: 26, tip: 0.2, up: ear3(EAR_D) }), webbing(line(k), line((k + 1) % n), { nu: 6, nv: 4, q, sag: 0.022, sagDir: ear3(EAR_D).map((x) => -x) }));
  }
  if (q > 0.7) for (const f of [0.5, 0.74]) { const ring = []; for (let k = 0; k < n; k++) { const a = at(k, f + (k % 2) * 0.05), b = at(k + 1, f + ((k + 1) % 2) * 0.05); ring.push(a, a.map((x, i) => (x + b[i]) / 2 - EAR_D.getComponent(i) * 0.012)); } list.push(sweep(ring, 0.009, { closed: true, radial: 4, segs: 14 })); }
  return mergeX(list);
}
''')
span('// a cuff: a broad','function shapes(g)','''// a cuff: a low strap over the wrist whose two ends grow out of the edges of the small plate under it (that plate toward +x;
// girth 1: her forearm is a box of 1 each way)
function cuffGeo() {
  const path = [];
  for (let i = 0; i <= 16; i++) { const a = 0.8 + i / 16 * (TAU - 1.6), r = 1.07 / Math.pow(Math.max(Math.abs(Math.cos(a)), Math.abs(Math.sin(a))), 0.9); path.push([Math.cos(a) * r, 0, Math.sin(a) * r]); }
  const strap = sweep(path, 0.42, { radial: 6, nseg: 18, cap: true, up: [0, 1, 0], profile: (a) => [Math.cos(a), 0.17 * Math.sin(a)] });
  const plate = [box(0.12, 1.5, 1.7, [1.1, 0, 0]), box(0.16, 0.9, 0.5, [1.12, 0, 0.92]), box(0.16, 0.9, 0.5, [1.12, 0, -0.92])];
  return mergeX([strap, ...plate, ...[-0.55, 0, 0.55].map((y) => box(0.05, 0.12, 1.5, [1.02, y, 0]))]);
}
// a point of the ear's fan: r off the horn's axis at the bearing a, f metres out of its mouth; the axis itself; a ring round it
const EAR_C = new THREE.CatmullRomCurve3(EAR_PATH.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
const EAR_D = EAR_C.getTangentAt(1), EAR_U = new THREE.Vector3(0, 1, 0).addScaledVector(EAR_D, -EAR_D.y).normalize(), EAR_W = new THREE.Vector3().crossVectors(EAR_D, EAR_U);
const ear3 = (p) => [p.x, p.y, p.z];
function earAt(a, r, f) { return ear3(EAR_C.getPointAt(1).addScaledVector(EAR_U, Math.cos(a) * r).addScaledVector(EAR_W, Math.sin(a) * r).addScaledVector(EAR_D, f)); }
function earRing(f, r, n = 14) { const out = []; for (let i = 0; i < n; i++) { const a = i / n * TAU; out.push(earAt(a, r * (1 + 0.1 * Math.sin(a * 2 + 0.6)), f)); } return out; }
''')
rep('''list.push(key(mergeX([sweep(cuffPath(), 0.075, { radial: 6, segs: 5, cap: true, up: [0, 1, 0], profile: (a) => [Math.cos(a), 4 * Math.sin(a)] })]), B_CUFF + s));''','''list.push(key(cuffGeo(), B_CUFF + s));''')
span("  // the ear's light: two broken rings","  const p = [0, 1, 2]",'''  // the ear's light: two uneven rings on the floor of the fan and a small one in the horn's mouth
  g.lexEar = mergeX([[0.02, 0.105, 0.0055], [0.006, 0.066, 0.0045], [-0.02, 0.045, 0.004]].map(([f, r, w]) => sweep(earRing(f, r), w, { closed: true, radial: 4, segs: 14 })));
  // the life in it: a thread of light on the hook's inner side, from her shoulders to the hopper, thick and thin, and a ring
  // at the hopper's foot where the thing comes out
  const seam = [];
  for (let i = 0; i <= 14; i++) { const a = spineAt(0.26 + 0.68 * i / 14), b = spineAt(0.28 + 0.68 * i / 14), l = Math.hypot(b.y - a.y, b.z - a.z) || 1, k = 0.13 - 0.055 * i / 14; seam.push([a.x + 0.05, a.y + (b.z - a.z) / l * k, a.z - (b.y - a.y) / l * k]); }
  g.lexThread = mergeX([sweep(seam, (t) => 0.0125 + 0.006 * Math.sin(t * 19), { radial: 4, segs: 9 }), sweep(pathArc([0, 2.045, HOP[2]], 0.088, 0, TAU, 12), 0.008, { closed: true, radial: 4, segs: 12 })]);
''')
span('const HANDS = new','const TILT =','''const HANDS = new THREE.Vector3(0.5, 1.3, -1.42);  // where a Drone holds its load out to the tendrils
const RIM = lidHinge[4].p.clone().addScaledVector(AX[4], 0.01), NECK = new THREE.Vector3(...GUL[4]).addScaledVector(AX[4], -0.2);     // the outer throat: its lid's hinge, its neck
''')
rep('SEAT_Y + PLATE.y - 0.03, SEAT_Z + PLATE.z + 0.06)','SEAT_Y + PLATE.y - 0.06, SEAT_Z + PLATE.z + 0.06)')
rep('''const scaleTo =''','''const FALL = 0.5, DROPS = 8;                       // a parcel's way down the throat: its time (s), the points it passes
const scaleTo =''')
rep("reads: ['on', 'it', 'rt', 'q', 'salt'],","reads: ['on', 'it', 'rt', 'q', 'salt', 'swap', 'jam'],")
rep("beacons: [[TRAY[0], TRAY[1] + 0.35, TRAY[2], 0.7, 'glow'], [-0.63, 1.7, -0.52, 0.4, 'glow']],","beacons: [[TRAY[0], TRAY[1] + 0.35, TRAY[2], 0.7, 'glow'], [-0.7, 1.71, -0.52, 0.4, 'glow']],")
span("  // a unit's hands, always on","  sound: {",'''  // a unit's hands, always on the machine and before her knees: a load held out to the tendrils; the outer throat's lid, its neck
  service: { carry: ['carry', [HANDS.x, HANDS.y, HANDS.z], 'crate'], unjam: ['lever', [RIM.x, RIM.y, RIM.z]], restart: ['tap', [RIM.x, RIM.y, RIM.z]], repair: ['tend', [RIM.x, RIM.y, RIM.z]], service: ['tend', [NECK.x, NECK.y, NECK.z]] },
''')
span('  parts(q) {','  build(D, dev, v) {','''  parts(q) {
    const far = q < 0.7, bone = [], chitin = [], sinew = far ? bone : [], qb = far ? q : 0.55;          // (far off sinew and bone are one)
    // a scute: a pointed leaf of chitin from its root to its tip, keeled, broad across `up`
    const scute = (path, w, up, k = 0.2) => chitin.push(ribBand(path, w, { q: far ? 0.45 : 0.75, k, keel: 0.8, up, segs: 22, maxSegs: 9, radial: 8, twist: 0, width: (t) => (0.45 + 1.1 * t - 1.0 * t * t * t) * (t > 0.7 ? 1 - ((t - 0.7) / 0.3) ** 1.6 * 0.93 : 1) }));
    // the hook: one spine, from the root over her head to the hopper
    if (far) bone.push(sweep(SPINE, (t) => 0.125 - 0.06 * t, { radial: 5, segs: 5, knot: 0.35, q: 1 }));
    else {
      const sp = spineColumn(SPINE, { q: 0.36, pitch: 0.3, scale: (t) => 1.25 - 0.62 * t, vert: { r: 0.092, h: 0.12, proc: 0.12, trans: 0.07 }, back: [0, 0, 1] });
      bone.push(sp.bone); sinew.push(sp.discs, sp.ligament);
    }
    sinew.push(rootFlare([0.12, 0, 0.74], [0, 1, 0], 0.13, { q: qb, seed: 6, spread: 2.4, h: 0.34, roots: 7 }));
    // two roots run round the seat to the small spine before her: one body
    for (const s of [-1, 1]) sinew.push(sweep([[0.12 + s * 0.14, 0.08, 0.7], [s * 0.6, 0.05, 0.35], [s * 0.64, 0.045, -0.35], [s * 0.4, 0.05, -0.92], [0.06 + s * 0.05, 0.1, -1.12]], (t) => 0.055 - 0.02 * Math.sin(Math.PI * t), { q: qb, radial: 6, segs: 6, knot: 0.25 }));
    // the seat: a banded tail out of the great root, risen under her; pointed scutes round its head, a ribbed hide on it. It
    // is narrow and open beside and below: a skirt hangs free of it
    chitin.push(carapace([[0.1, 0.13, 0.68], [0.05, 0.12, 0.36], [0.01, 0.13, 0.08], [0, 0.23, -0.14], [0, 0.49, -0.26]], (t) => 0.135 - 0.03 * Math.sin(Math.PI * t), { n: far ? 4 : 8, q: far ? 0.3 : 0.45, keel: 0.35, flare: 0.22, up: [0, 1, 0] }));
    [[-2.75, 0.3], [-1.95, 0.22], [-1.1, 0.24], [-0.3, 0.32], [0.65, 0.2], [2.35, 0.25]].forEach(([a, dy]) => {
      const c = Math.cos(a), z = Math.sin(a);
      scute([[c * 0.165, 0.535, -0.262 + z * 0.15], [c * 0.185, 0.45, -0.262 + z * 0.165], [c * 0.14, 0.53 - dy, -0.25 + z * 0.13]], 0.085, [-z, 0, c]);
    });
    const chair = seatGeo('stool', { q: far ? 0.3 : 0.55, h: SEAT_Y - 0.01 });
    sinew.push(chair.pad.scale(0.78, 1, 0.76).translate(0, 0, SEAT_Z + 0.022)); chair.frame.dispose();
    if (!far) for (const [z, w] of [[-0.12, 0.17], [-0.03, 0.195], [0.06, 0.2], [0.15, 0.175]]) bone.push(sweep([[-w, 0.505, SEAT_Z + z], [-w * 0.6, 0.548, SEAT_Z + z], [w * 0.6, 0.548, SEAT_Z + z], [w, 0.505, SEAT_Z + z]], 0.011, { q: 1, radial: 5, nseg: 7, cap: true }));
    for (const s of [-1, 1]) sinew.push(sweep([[s * 0.05, 0.26, -0.16], [s * 0.2, 0.17, -0.24], [s * 0.38, 0.06, -0.3], [s * 0.64, 0.03, -0.3 + s * 0.05]], (t) => 0.05 - 0.018 * t, { q: qb, radial: 6, segs: 9, knot: 0.17 }));
    // a rail for her feet
    bone.push(sweep([[-0.63, 0.05, -0.5], [-0.36, 0.24, -0.66], [0, 0.262, -0.69], [0.36, 0.24, -0.66], [0.63, 0.05, -0.5]], 0.026, { q: qb, radial: 6, segs: 9, knot: 0.2 }));
    // her back: seven unequal scutes, one over the next like a pangolin's, off the spine and down toward the small of her back
    for (const [x, y, z, h, w, l] of [[0.0, 0.94, 0.05, 0.4, 0.17, 0.02], [-0.045, 1.2, 0.13, 0.42, 0.2, -0.03], [0.05, 1.45, 0.21, 0.4, 0.175, 0.03], [-0.035, 1.69, 0.29, 0.38, 0.14, -0.02], [0.02, 1.92, 0.34, 0.36, 0.105, -0.06], [-0.24, 1.14, 0.17, 0.36, 0.095, 0.07], [0.25, 1.24, 0.19, 0.44, 0.105, -0.08]])
      scute([[x + l, y + h, z + 0.2], [x + l * 0.5, y + h * 0.55, z + 0.055], [x, y, z]], w, [1, 0, 0], 0.16);
    const ribs = [];
    [[0.24, 1.12, 0.35, 0.2], [0.315, 1.44, 0.4, 0.2], [0.395, 1.78, 0.32, 0.27]].forEach(([t, y, x, z], i) => {
      for (const s of [-1, 1]) {
        const a = spineAt(t), w = s < 0 && i === 2 ? 0.62 : 1;                         // (one is short: broken, and bound)
        const path = [[a.x + s * 0.03, a.y, a.z - 0.03], [s * x * 0.72 * w, y + 0.05, 0.5], [s * x * w, y - 0.03, z + 0.13], [s * x * 0.88 * w, y - 0.1, z + 0.02]];
        ribs.push(path); bone.push(ribBand(path, 0.03 - i * 0.003, { q: qb, segs: 11, tip: 0.3, keelSide: s, up: [0, 1, 0] }));
      }
    });
    if (!far) {
      sinew.push(tendonWrap(ribs[4], 0.5, 0.95, 0.028, { q: 0.5, turns: 4 }), webbing(ribs[1], ribs[3], { q: 0.6, sag: 0.05, ties: 2 }), webbing(ribs[0], ribs[2], { q: 0.6, sag: 0.03, ties: 1 }), webbing(ribs[3], ribs[5], { q: 0.6, sag: 0.04, ties: 1 }));
      for (const t of [0.24, 0.395]) { const a = spineAt(t); sinew.push(boneKnot([a.x, a.y, a.z - 0.02], 0.08, { q: 0.5, seed: 11 + (t * 100 | 0) })); }
    }
    // the throat in the hook's crook, from the hall's chute to the hopper, and the bone that grips it
    const th = conduit(THROAT, 0.145, { q: far ? 0.3 : 0.45, ribs: 6, collarEvery: far ? 9 : 0.42, flare: [0.35, 0.3], seed: 8, flutes: 0 });
    chitin.push(th.sheath); if (!far) sinew.push(th.collars); else th.collars.dispose();
    for (const [t, u] of [[0.62, 0.2], [0.76, 0.52], [0.9, 0.86]]) {
      const a = spineAt(t), b = throatAt(u);
      bone.push(ribBand([[a.x, a.y, a.z], [(a.x + b.x) / 2 - 0.03, Math.max(a.y, b.y) + 0.13, (a.z + b.z) / 2], [b.x + 0.13, b.y + 0.06, b.z], [b.x + 0.12, b.y - 0.1, b.z + 0.03]], 0.028, { q: qb, segs: 12, tip: 0.35, up: [0, 0, 1] }));
    }
    // the hopper: black plates below, seven bars above (what waits is seen between them), five pointed scales at its mouth
    const at = (r, y, a) => [Math.cos(a) * r, y, HOP[2] + Math.sin(a) * r];
    chitin.push(latheX([[0.105, 2.02], [0.135, 2.05], [0.15, 2.16], [0.225, 2.3], [0.235, 2.36], [0.215, 2.36], [0.2, 2.31], [0.13, 2.17], [0.1, 2.05]], { seg: 7, q: 1 }).translate(0, 0, HOP[2]));
    bone.push(sweep(pathArc([0, 2.8, HOP[2]], 0.285, 0, TAU, 14), 0.024, { closed: true, q: qb, radial: 6, segs: 10, knot: 0.12 }));
    for (let i = 0; i < 7; i++) {
      const a = (i + 0.5) / 7 * TAU, k = i === 4 ? 0.55 : 1;                            // (one bar gnawed short)
      sinew.push(ribBand([at(0.285, 2.82, a), at(0.295, 2.6, a + 0.08), at(0.232, 2.34 + (1 - k) * 0.3, a + 0.12), ...(k < 1 ? [] : [at(0.165, 2.17, a + 0.1)])], 0.02, { q: qb, segs: 9, tip: 0.4, up: [0, 1, 0] }));
    }
    if (!far) for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + 0.2; chitin.push(ribBand([at(0.13, 2.1, a), at(0.135, 2.02, a), at(0.1, 1.95 - (i % 2) * 0.025, a)], 0.036, { q: 0.55, tip: 0.12, up: [Math.cos(a), 0, Math.sin(a)] })); }
    // the small spine and what it carries: the brackets under her plates
    if (far) bone.push(sweep(STEM, 0.05, { q: 1, radial: 5, segs: 6 }));
    else { const st = spineColumn(STEM, { q: 0.33, pitch: 0.26, scale: (t) => 0.92 - 0.3 * t, vert: { r: 0.088, h: 0.15, proc: 0.08, trans: 0.06 }, back: [0, 0, -1] }); bone.push(st.bone); sinew.push(st.discs); st.ligament.dispose(); }
    sinew.push(rootFlare([0.06, 0, -1.14], [0, 1, 0], 0.085, { q: qb, seed: 14, spread: 2.2, h: 0.2, roots: 6 }));
    for (const s of [-1, 1]) {
      const y = SEAT_Y + PLATE.y - 0.215, z = SEAT_Z + PLATE.z;
      sinew.push(ribBand([[s * 0.05, 0.99, -1.09], [s * 0.27, 0.95, -1.0], [s * 0.4, 0.9, -0.86], [s * PLATE.x, y - 0.015, z + 0.03]], 0.028, { q: qb, segs: 14, tip: 0.8, up: [0, 1, 0] }));
    }
    // the five throats: five-cornered gullets on their own stalks out of one root, ringed with cartilage, a keel down the back
    // of each, and at the rim a brow that carries its glyph
    GUL.forEach(([x, y, z, r], i) => {
      const n = AX[i], path = [[0.06 + x * 0.25, 0.02, -1.14 + (z + 1.3) * 0.25], [x * 0.72, 0.22, z * 0.98], [x * 1.02 - n.x * 0.24, y - 0.34, z - n.z * 0.3], [x - n.x * 0.1, y - n.y * 0.1, z - n.z * 0.1], [x, y, z]];
      const rad = (t) => 0.045 + (r * 0.96 - 0.045) * (Math.exp(4.6 * t) - 1) / (Math.exp(4.6) - 1);
      chitin.push(horn(path, { q: far ? 0.5 : 0.8, r0: 0.045, r1: r * 0.96, flare: 4.6, radial: far ? 5 : 6, segs: 9 }));
      const u = lidHinge[i].t, w = new THREE.Vector3().crossVectors(u, n), rim = [], b = BROW[i];
      for (let k = 0; k < 10; k++) { const a = k / 10 * TAU, c = r * (k % 2 ? 0.93 : 1.08); rim.push([x + (u.x * Math.cos(a) + w.x * Math.sin(a)) * c, y + (u.y * Math.cos(a) + w.y * Math.sin(a)) * c, z + (u.z * Math.cos(a) + w.z * Math.sin(a)) * c]); }
      bone.push(sweep(rim, 0.013, { closed: true, q: far ? 0.5 : 0.8, radial: 5, segs: 12 }));
      chitin.push(latheX([[0, 0], [0.084, 0], [0.09, -0.012], [0.06, -0.03], [0, -0.034]], { seg: 5, q: 1 }).rotateX(Math.PI / 2).applyMatrix4(b.m).translate(b.p.x, b.p.y, b.p.z));
      if (far) return;
      sinew.push(latheX([[0.08, 0.002], [0.09, 0.011], [0.103, 0.0], [0.09, -0.024]], { seg: 5, q: 1 }).rotateX(Math.PI / 2).applyMatrix4(b.m).translate(b.p.x, b.p.y, b.p.z));
      const C5 = new THREE.CatmullRomCurve3(path.map((p) => new THREE.Vector3(...p)), false, 'centripetal'), back = [];
      for (let k = 0; k < 5; k++) {
        const t = 0.3 + k * 0.135 + 0.02 * ((i * 3 + k * 2) % 3), c = C5.getPointAt(t), d = C5.getTangentAt(t), m = new THREE.Matrix4().makeRotationFromQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d)), rr = rad(t);
        sinew.push(latheX([[rr * 0.96, -0.026], [rr + 0.013, -0.008], [rr + 0.011, 0.01], [rr * 0.98, 0.024]], { seg: 7, q: 1 }).applyMatrix4(m).translate(c.x, c.y, c.z));
      }
      for (let k = 0; k <= 4; k++) { const t = 0.34 + k * 0.155, c = C5.getPointAt(t), k2 = rad(t) + 0.012; back.push([c.x + b.n.x * k2, c.y + b.n.y * k2, c.z + b.n.z * k2]); }
      back.push([b.p.x - b.n.x * 0.03, b.p.y - 0.05, b.p.z - b.n.z * 0.03]);
      bone.push(ribBand(back, 0.015, { q: 0.5, segs: 13, tip: 1.2, head: 0.5, k: 0.6, up: [b.n.z, 0, -b.n.x] }));
    });
    // the ear's root: a limb from the great root, coiled on itself like a snail's shell where the ear turns
    sinew.push(sweep([[0, 0.24, 0.76], [-0.42, 0.14, 0.72], [-0.8, 0.3, 0.52], [-0.94, 0.52, 0.3]], (t) => 0.06 - 0.01 * t, { q: qb, radial: 7, segs: 9, knot: 0.22 }));
    const coil = [];
    for (let k = 0; k <= 26; k++) { const a = k / 26 * TAU * 2.35, r = 0.3 * Math.exp(-a * 0.125); coil.push([EAR[0] - 0.09 + a * 0.008, EAR[1] - 0.13 - Math.cos(a * 1 - 0.45) * r * 0.95, EAR[2] + 0.03 + Math.cos(a - 0.45 - Math.PI / 2) * -r]); }
    bone.push(sweep(coil, (t) => (0.066 - 0.046 * t) * (1 + (far ? 0 : 0.1 * Math.cos(t * 92))), { q: far ? q : 0.8, radial: 7, segs: far ? 10 : 15, cap: true }));
    if (far) {                                                                          // (what moves near stands still far off)
      bone.push(earGeo(0.45), trayGeo(0.45).rotateX(TRAY_REST).translate(...TRAY));
      return { base: { bone, chitin } };
    }
    return { base: { bone, chitin, sinew } };
  },

''')
# ---- build
rep("S.m.mv('bone', 'SKIN')","S.m.mv('cart', 'SKIN')")
span("    PARCEL.forEach((p, i) => v.parcels","    v.earDv =","""    v.parcels.count = 0;
    v.fall = new Float64Array(Q_MAX); v.next = -1;                                     // (what lay there when it was built has fallen already)
    v.threadDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.thread = D._mesh(S.g.lexThread, S.m.glow, v.threadDv, v.grp); v.thread.renderOrder = 9;
""")
rep("uI: 1.2, uCells","uI: 0, uCells")
span("    const marks = GUL.map(","    v.plaques.instanceMatrix.needs",'''    const marks = GUL.map((g, i) => glyphWord('order:' + LOCK + ':' + i)[0]);
    v.toks = new Set(marks).size < GUL.length ? marks.map((x, i) => GLYPH_NUM0 + (i + 1) % 6) : marks; v.sw = 0;
    BROW.forEach((b, i) => {
      v.plaques.setMatrixAt(i, M1.copy(b.m).scale(SC.setScalar(0.135)).setPosition(A.copy(b.p).addScaledVector(b.n, 0.007)));
      v.plaques.instanceColor.setXYZ(i, (v.toks[i] + 0.01) / 255, 0, 0);
    });
''')
rep("v.waited = 0; v.said = 0; v.thump = 0; v.clat = 0; v.next = 0;","v.said = 0; v.thump = 0; v.clat = 0;")
rep("lit: 0.3, hold: 0.01, phase: 0.01 };","hold: 0.01, phase: 0.01, settle: 0.01, stuck: 0.01, clock: 0.01 };")
# ---- frame
rep("run = live * dev.pwK, glow = (0.25 + 0.75 * live) * dev.glowK, rt","run = live * dev.pwK, glow = live * dev.glowK, jam = !!st.jam, rt")
span("    s.talk += (speaks","    s.limp +=","""    const asks = h && h.ask === 0 ? 0 : 1;                                              // (0: it rests her voice, or eases her)
    s.talk += (speaks * asks * (0.75 + 0.25 * Math.sin(s.phase * 5.1)) - s.talk) * k5;
    s.ask += ((h && m !== 'doze' ? asks : 0.35) * run - s.ask) * k2;
""")
rep("v.earDv.uI += glowStep((0.22 + 0.62 * s.talk) * glow * (0.4 + 0.6 * s.ask) - v.earDv.uI);","""v.earDv.uI += glowStep((0.03 + 0.25 * s.ask + 0.62 * s.talk) * glow - v.earDv.uI);
    v.threadDv.uI += glowStep(0.85 * run * dev.glowK * (0.88 + 0.12 * Math.sin(s.phase * 1.7)) - v.threadDv.uI);""")
rep("    if (it !== v.has && (s.slide <= 0.02 || s.slide >= 1 || v.rt < 0)) {","    if ((it !== v.has && (s.slide <= 0.02 || s.slide >= 1 || v.rt < 0)) || (it && v.rt >= 0 && s.slide >= 1 && rt < 0)) {      // (the second: another of the same)")
rep("    s.tip += ((v.rt >= 0 && s.slide < 1 ? 1 : 0) - s.tip) * (1 - Math.exp(-dt * 4.5 * live));\n    if (v.rt >= 0 && s.slide < 1) {","    // (wedged: it stands halfway, whatever the hive's switch says, the thing askew on it)\n    s.stuck += ((jam ? 1 : 0) - s.stuck) * k5;\n    s.tip += ((jam ? 0.5 : v.rt >= 0 && s.slide < 1 ? 1 : 0) - s.tip) * (1 - Math.exp(-dt * 4.5 * (jam ? 1 : live)));\n    if (v.rt >= 0 && s.slide < 1 && !jam) {")
span("    // ---- a load come down","    const bones = v.bones;","""    // ---- the hopper: what waits (the thing on the tray is not among it). A load drops down the throat one by one and the
    // hopper shudders; when the tendrils take the lowest, the others settle
    const q = Math.max(0, Math.min(Q_MAX, st.q | 0)), n = Math.max(0, q - (it ? 1 : 0)), fall = v.fall;
    if (v.next !== n) {
      if (v.next >= 0 && n > v.next) { for (let i = v.next; i < n; i++) fall[i] = FALL * (i - v.next + 1); if (n > v.next + 2) { v.thump++; s.hold = 1; } }
      else if (n === v.next - 1) { s.settle = 1; for (let i = 0; i < n; i++) fall[i] = fall[i + 1]; }
      v.next = n;
    }
    s.hold *= Math.exp(-dt * 3); s.settle *= Math.exp(-dt * 5);
    const shake = s.hold * 0.016 * Math.sin(s.phase * 37);
""")
rep("    aim[0] = -0.85; turnX(Q2); Q.multiply(Q2);\n","    aim[0] = -0.85; turnX(Q2); Q.multiply(Q2); aim[0] = 0.7 * s.stuck; turnZ(Q2); Q.multiply(Q2); P.x += 0.05 * s.stuck;\n")
span("    const plain = shown &&","    if (plain) {","""    const plain = shown && !(v.pic && v.pic.mat);
    for (let i = 0; i < n; i++) {
      const p = PARCEL[i], p1 = PARCEL[i + 1 < Q_MAX ? i + 1 : i], k = s.settle > 0.01 ? s.settle : 0;
      A.x = p[0] + (p1[0] - p[0]) * k + shake; A.y = p[1] + (p1[1] - p[1]) * k + shake * 0.5; A.z = p[2] + (p1[2] - p[2]) * k;
      aim[0] = p[3] + (p1[3] - p[3]) * k + shake * 6; turnY(Q2); aim[0] = p[4];
      if (fall[i] > 0) {
        fall[i] -= dt;
        const u = fall[i] >= FALL ? 0 : fall[i] > 0 ? 1 - fall[i] / FALL : 1, w = u * u * DROPS, j = Math.min(DROPS - 1, Math.floor(w)), g = w - j, a0 = DROP[j], a1 = j + 1 < DROPS ? DROP[j + 1] : A;
        A.x = a0.x + (a1.x - a0.x) * g; A.y = a0.y + (a1.y - a0.y) * g; A.z = a0.z + (a1.z - a0.z) * g;
        if (u === 0) aim[0] = 0.001;
      }
      scaleTo(SC); v.parcels.setMatrixAt(i, M1.compose(A, Q2, SC));
    }
""")
rep("      wx += (HANDS.x + OFF","      if (s.hold > 0.02) { wx += shake * (i - 1) * 2.5; wy += shake * 2; }\n      wx += (HANDS.x + OFF")
span("    // the ear: up and toward her","    M2.compose(EAR_V","""    // the ear: up and toward her while it asks, a little nearer as she speaks; when it asks nothing it turns its fan away and sinks
    const nod = 0.025 * Math.sin(s.phase * 0.9) * s.ask - 0.07 * s.talk;
    aim[0] = 0.16 * (1 - s.ask); turnZ(Q); aim[0] = 0.95 * (1 - s.ask) - nod; turnY(Q2); Q.multiply(Q2);
""")
span("    // the lids and their plaques","    for (let i = 0; i < GUL.length; i++) {\n      const on","""    // the lock's order, shown on the plaques: 0.8 s each, then 1.6 s dark; held back while one takes a thing or they are swapped
    const col = v.plaques.instanceColor, clue = st.clue && st.clue[LOCK], sw = st.swap ? 1 : 0, busy = (v.rt >= 0 && sl < 1) || sw || v.sw !== sw;
    let told = -1, dark = v.sw !== sw;
    if (Array.isArray(clue) && clue.length && !busy && run > 0.2) {
      s.clock += dt; if (s.clock >= clue.length * 0.8 + 1.6) s.clock = 0;
      const j = Math.floor(s.clock / 0.8); if (j < clue.length && s.clock - j * 0.8 < 0.6) told = clue[j] | 0; else told = GUL.length;
    } else s.clock = 0;
    // swapped, every glyph hangs one throat on: they go dark, change, and light again
    if (dark && v.plaqueDv.uI < 0.02) { v.sw = sw; for (let i = 0; i < GUL.length; i++) col.array[i * 3] = (v.toks[(i + sw) % GUL.length] + 0.01) / 255; dark = false; }
    v.plaqueDv.uI += glowStep((dark || cf.glyphs === false && told < 0 ? 0 : 1.2 * glow) - v.plaqueDv.uI);
    // the lids and their plaques
""")
rep("      const on = v.rt === i && (s.tip > 0.25 || sl > 0.02) && sl < 1 ? 1 : 0,","      const on = v.rt === i && (s.tip > 0.25 || sl > 0.02) && sl < 1 ? jam ? 0.4 : 1 : 0,")
rep("v.lit[i] += glowStep((cf.glyphs === false ? 0 : v.rt === i ? 1 : 0.2) * Math.min(1, glow) - v.lit[i]);","v.lit[i] += glowStep((told >= 0 ? (told === i ? 1 : cf.glyphs === false ? 0 : 0.14) : cf.glyphs === false ? 0 : v.rt === i && sl < 1 ? 1 : 0.4) - v.lit[i]);")
rep("v.cr[0] = c.r + 0.012;","v.cr[0] = c.r + 0.004;")
rep("function throatAt(t) { return TH_C.getPointAt(t); }","function throatAt(t) { return TH_C.getPointAt(t); }\nconst DROP = []; for (let i = 0; i < DROPS; i++) DROP.push(throatAt(i / (DROPS - 1)));                 // the way a parcel falls")
s=s.replace("rawCol, setHex","rawCol, setHex")
open(P,'w',encoding='utf-8').write(s)
