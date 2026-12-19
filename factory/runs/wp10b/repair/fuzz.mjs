// WP-10b repair: odd inputs to every generator the art pass added (and the changed old ones): nothing may throw or make
// a non-finite position/normal/attribute. usage: node fuzz.mjs <stage>
import { pathToFileURL } from 'node:url';
const B = await import(pathToFileURL(`${process.argv[2]}/js/hollow/biomech.js`).href);
const Z = [[0, 0, 0], [0, 0, 0]], ONE = [[0, 0, 0]], NONE = [], NANP = [[0, 0, 0], [NaN, 1, 0], [0, 2, 0]], J = 'x';
const S = [[0, 0, 0], [0.5, 0.6, 0.2], [1.0, 0.3, -0.4]];
const cases = {};
const add = (k, f) => { cases[k] = f; };
for (const [pn, P] of Object.entries({ Z, ONE, NONE, NANP })) {
  add('tubeGrid ' + pn, () => B.tubeGrid(P, () => 0.05, { cap: true }));
  add('conduit ' + pn, () => B.conduit(P, 0.08));
  add('collarAt ' + pn, () => B.collarAt(P, 0.5, 0.08));
  add('tendonWrap ' + pn, () => B.tendonWrap(P, 0.2, 0.4, 0.08));
  add('boneClamp ' + pn, () => B.boneClamp(P, 0.5, 0.08, { to: [0, 1, 0] }));
  add('spineColumn ' + pn, () => B.spineColumn(P));
  add('ribBand ' + pn, () => B.ribBand(P, 0.04));
  add('knuckles ' + pn, () => B.knuckles(P));
  add('cableBundle ' + pn, () => B.cableBundle(P));
  add('carapace ' + pn, () => B.carapace(P, 0.1));
  add('webbing a ' + pn, () => B.webbing(P, S));
  add('webbing b ' + pn, () => B.webbing(S, P));
  add('frameAt ' + pn, () => { const f = B.frameAt(P, 0.5); return [f.P.x, f.P.y, f.P.z, f.T.x, f.N.x, f.B.x]; });
  add('pathLength ' + pn, () => [B.pathLength(P)]);
}
add('longBone same', () => B.longBone([1, 1, 1], [1, 1, 1]));
add('longBone nan', () => B.longBone([0, 0, 0], [NaN, 1, 0]));
add('longBone r0', () => B.longBone([0, 0, 0], [0, 1, 0], { r: 0 }));
add('rootFlare n0', () => B.rootFlare([0, 0, 0], [0, 0, 0], 0.1));
add('rootFlare r0', () => B.rootFlare([0, 0, 0], [0, 1, 0], 0));
add('rootFlare nan', () => B.rootFlare([NaN, 0, 0], [0, 1, NaN], NaN));
add('boneKnot r0', () => B.boneKnot([0, 0, 0], 0));
add('boneKnot nan', () => B.boneKnot([NaN, 0, 0], NaN));
add('tendonWrap t0=t1', () => B.tendonWrap(S, 0.4, 0.4, 0.08));
add('tendonWrap junk', () => B.tendonWrap(S, NaN, J, NaN, { turns: J }));
add('collarAt junk', () => B.collarAt(S, NaN, NaN, { spines: J }));
add('boneClamp junk', () => B.boneClamp(S, J, NaN, { to: [NaN, 0, 0] }));
add('conduit r0', () => B.conduit(S, 0));
add('conduit rNaN', () => B.conduit(S, NaN, { collarEvery: J, ribs: J, flare: [NaN, J] }));
add('conduit rfn', () => B.conduit(S, () => NaN));
add('ribBand w0', () => B.ribBand(S, 0));
add('ribBand junk', () => B.ribBand(S, NaN, { k: J, head: NaN, tip: J, twist: NaN, width: () => NaN }));
add('spineColumn junk', () => B.spineColumn(S, { pitch: -1, scale: () => NaN, discs: J }));
add('flask h0', () => B.flask({ h: 0, r: 0 }));
add('flask neg', () => B.flask({ h: -1, r: -0.1, neck: -1, lean: NaN, lobes: J, claws: -2, tubes: -1 }));
add('flask junk', () => B.flask({ h: J, r: J, rings: NaN, fill: 5, wall: 9 }));
add('spinePiston 0', () => B.spinePiston({ r: 0, len: 0, stroke: 0 }));
add('spinePiston neg', () => B.spinePiston({ r: -0.1, len: -1, stroke: -1, ribs: -1, bands: J }));
add('ribBellows 0', () => B.ribBellows({ r0: 0, r1: 0, h: 0, folds: 0, straps: 0 }));
add('ribBellows neg', () => B.ribBellows({ r0: 0.5, r1: 0.2, h: -1, folds: -3, straps: J, pinch: NaN }));
add('knuckles r0', () => B.knuckles(S, { r: 0, pitch: 0 }));
add('knuckles neg', () => B.knuckles(S, { r: -0.03, pitch: -1 }));
add('plateX 0 0', () => B.plateX(0, 0));
add('plateX 0.5 0', () => B.plateX(0.5, 0));
add('plateX nan', () => B.plateX(NaN, J, { th: NaN, bevel: J, seams: [J, -1] }));
add('plateX neg', () => B.plateX(-1, -1));
add('cableBundle n0', () => B.cableBundle(S, { n: 0, r: 0 }));
add('cableBundle junk', () => B.cableBundle(S, { n: J, r: NaN, twist: NaN, bindEvery: -1, clampEvery: J }));
add('webbing same', () => B.webbing(S, S));
add('webbing junk', () => B.webbing(S, S.map((p) => [p[0], p[1], p[2] + 1]), { nu: J, nv: NaN, sag: NaN, ties: J }));
add('carapace r0', () => B.carapace(S, 0, { n: 0 }));
add('carapace junk', () => B.carapace(S, NaN, { n: J, flare: NaN, keel: J }));
add('iris scale 0', () => B.iris({ style: 'scale', R: 0, blades: 0 }));
add('iris scale junk', () => B.iris({ style: 'scale', R: NaN, blades: J, th: NaN }));
add('ribCage 0', () => B.ribCage({ h: 0, w: 0, d: 0, n: 0 }));
add('ribCage junk', () => B.ribCage({ h: NaN, r0: NaN, r1: J, n: J }));
add('vertebra junk', () => B.vertebra({ r: NaN, h: J }));
add('ribArch 0', () => B.ribArch(0, 0, 0));
add('ribArch band 0', () => B.ribArch(0, 0, 0, { style: 'band' }));
add('seat junk', () => B.seatGeo('throne', { h: NaN, w: J }));
const bad = {};
let n = 0;
for (const [k, f] of Object.entries(cases)) {
  n++;
  try {
    const r = f();
    const gs = Array.isArray(r) ? null : (r && r.isBufferGeometry ? [r] : Object.values(r || {}).filter((x) => x && x.isBufferGeometry));
    if (!gs) { if (!r.every(Number.isFinite)) bad[k] = 'non-finite ' + r; continue; }
    let nf = 0;
    for (const g of gs) for (const key of ['position', 'normal', 'uv', 'aT', 'aW', 'aR', 'aK']) { const a = g.attributes[key]; if (a) for (const v of a.array) if (!Number.isFinite(v)) nf++; }
    if (nf) bad[k] = 'non-finite x' + nf;
  } catch (e) { bad[k] = 'THROWS ' + String(e.message).slice(0, 80); }
}
console.log(JSON.stringify({ n, bad: Object.keys(bad).length, cases: bad }, null, 1));
