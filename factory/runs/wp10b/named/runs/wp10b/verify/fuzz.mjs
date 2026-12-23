import { pathToFileURL } from 'node:url';
const B = await import(pathToFileURL(`${process.argv[2]}/js/hollow/biomech.js`).href);
const P2 = [[0, 0, 0], [0, 1, 0]], P1 = [[0, 0, 0]], Pdup = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], Pz = [[0, 0, 0], [0, 0, 1e-7]];
const geoms = (g) => (g && g.isBufferGeometry ? [g] : g && typeof g === 'object' ? Object.values(g).filter((x) => x && x.isBufferGeometry) : []);
const bad = (g) => { for (const x of geoms(g)) { const a = x.attributes.position.array; for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) return 'NaN pos'; const n = x.attributes.normal && x.attributes.normal.array; if (n) for (let i = 0; i < n.length; i++) if (!Number.isFinite(n[i])) return 'NaN normal'; if (x.index) { const c = x.attributes.position.count; for (const v of x.index.array) if (v >= c) return 'index out of range'; } } return null; };
const cases = {
  'tubeGrid 2pt': () => B.tubeGrid(P2, () => 0.05), 'tubeGrid dup': () => B.tubeGrid(Pdup, () => 0.05), 'tubeGrid r NaN': () => B.tubeGrid(P2, () => NaN),
  'longBone same pts': () => B.longBone([0, 0, 0], [0, 0, 0]), 'longBone q0': () => B.longBone([0, 0, 0], [0, 1, 0], { q: 0 }),
  'conduit 2pt': () => B.conduit(P2, 0.08), 'conduit dup': () => B.conduit(Pdup, 0.08), 'conduit r0': () => B.conduit(P2, 0), 'conduit tiny': () => B.conduit(Pz, 0.08),
  'rootFlare r0': () => B.rootFlare([0, 0, 0], [0, 1, 0], 0), 'rootFlare n0': () => B.rootFlare([0, 0, 0], [0, 0, 0], 0.1),
  'tendonWrap t0=t1': () => B.tendonWrap(P2, 0.5, 0.5, 0.05), 'boneClamp no to': () => B.boneClamp(P2, 0.3, 0.08), 'boneKnot r0': () => B.boneKnot([0, 0, 0], 0),
  'spineColumn 2pt': () => B.spineColumn(P2), 'spineColumn tiny': () => B.spineColumn(Pz), 'ribBand 2pt': () => B.ribBand(P2, 0.04), 'ribBand dup': () => B.ribBand(Pdup, 0.04),
  'flask q0': () => B.flask({ q: 0 }), 'flask tubes0': () => B.flask({ tubes: 0 }), 'flask junk': () => B.flask({ r: NaN, h: 'x' }),
  'spinePiston q0': () => B.spinePiston({ q: 0 }), 'spinePiston feed false': () => B.spinePiston({ feed: false }), 'spinePiston junk': () => B.spinePiston({ r: -1, len: 0 }),
  'ribBellows q0': () => B.ribBellows({ q: 0 }), 'ribBellows folds1': () => B.ribBellows({ folds: 1 }), 'ribBellows straps0': () => B.ribBellows({ straps: 0 }),
  'knuckles 2pt': () => B.knuckles(P2), 'knuckles tiny': () => B.knuckles(Pz), 'plateX 0': () => B.plateX(0, 0), 'cableBundle 2pt': () => B.cableBundle(P2), 'cableBundle dup': () => B.cableBundle(Pdup),
  'webbing same': () => B.webbing(P2, P2), 'webbing 1pt': () => B.webbing(P1, P1), 'carapace 2pt': () => B.carapace(P2, 0.1), 'carapace n0': () => B.carapace(P2, 0.1, { n: 0 }),
  'iris scale blades0': () => B.iris({ style: 'scale', blades: 0 }), 'collarAt': () => B.collarAt ? B.collarAt(P2, 0.5, 0.08) : null, 'frameAt': () => B.frameAt(P2, 0.5), 'pathLength 1pt': () => B.pathLength(P1),
  'vertebra junk': () => B.vertebra({ r: NaN }), 'ribCage n0': () => B.ribCage({ n: 0 }), 'ribArch zero': () => B.ribArch(0, 0, 0, { style: 'band' }),
};
const out = {};
for (const [k, f] of Object.entries(cases)) { try { const g = f(); out[k] = bad(g) || 'ok'; } catch (e) { out[k] = 'THROWS ' + String(e.message).slice(0, 70); } }
for (const [k, v] of Object.entries(out)) if (v !== 'ok') console.log(k.padEnd(24), v);
console.log('cases', Object.keys(out).length, 'not ok', Object.values(out).filter((v) => v !== 'ok').length);
