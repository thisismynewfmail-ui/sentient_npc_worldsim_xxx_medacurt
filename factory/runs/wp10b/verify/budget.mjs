// WP-10b verifier: triangles and vertices of the library's parts at full (q 1) and far (q 0.45) quality, base vs branch,
// against CLIENT 0.4 (a kind near: hero 30k tris, standard 14k, row 8k, fixture 14k; far <= 40 % of near; static
// vertices <= 20k (hero 32k), far part <= 6k). usage: node budget.mjs <stage_base> <stage_new>
import { pathToFileURL } from 'node:url';
const [baseDir, newDir] = process.argv.slice(2);
const load = async (dir, rel) => import(pathToFileURL(`${dir}/js/${rel}`).href);
const BA = await load(baseDir, 'hollow/biomech.js'), B = await load(newDir, 'hollow/biomech.js');
const S = [[0, 0, 0], [0.6, 0.4, 0.2], [1.2, 1.1, -0.1], [1.8, 1.4, 0.3], [2.6, 1.2, 0.5]];
const tri = (g) => (g.index ? g.index.count / 3 : g.attributes.position.count / 3);
const gens = {
  tubeGrid: (M, q) => M.tubeGrid(S, (t, a) => 0.05 * (1 + 0.2 * Math.cos(3 * a)), { q, cap: true }),
  longBone: (M, q) => M.longBone([0, 0, 0], [0.3, 1.2, 0.1], { q }),
  conduit3m: (M, q) => { const c = M.conduit(S, 0.08, { q, flare: [0.6, 0.4] }); return [c.sheath, c.collars]; },
  rootFlare: (M, q) => M.rootFlare([0, 0, 0], [0, 1, 0], 0.1, { q }),
  tendonWrap: (M, q) => M.tendonWrap(S, 0.4, 0.5, 0.08, { q }),
  boneClamp: (M, q) => M.boneClamp(S, 0.3, 0.08, { q, to: [0, 1.5, 0] }),
  boneKnot: (M, q) => M.boneKnot([0, 0, 0], 0.08, { q }),
  spineColumn: (M, q) => { const c = M.spineColumn([[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]], { q }); return [c.bone, c.discs, c.ligament].filter(Boolean); },
  ribBand: (M, q) => M.ribBand(M.pathArc([0, 1, 0], 0.5, 0.2, 2.6, 12), 0.04, { q }),
  flask: (M, q) => { const f = M.flask({ q }); return Object.values(f).filter((g) => g && g.isBufferGeometry); },
  spinePiston: (M, q) => { const f = M.spinePiston({ q }); return Object.values(f).filter((g) => g && g.isBufferGeometry); },
  ribBellows: (M, q) => { const f = M.ribBellows({ q }); return Object.values(f).filter((g) => g && g.isBufferGeometry); },
  knuckles3m: (M, q) => M.knuckles(S, { q }),
  plateX: (M, q) => M.plateX(0.6, 0.4, { q }).plate,
  cableBundle3m: (M, q) => { const f = M.cableBundle(S, { q }); return Object.values(f).filter((g) => g && g.isBufferGeometry); },
  webbing: (M, q) => M.webbing([[0, 2, 0], [1, 2.2, 0], [2, 2, 0]], [[0, 2, 1], [1, 2.3, 1], [2, 2, 1]], { q, ties: 3 }),
  carapace: (M, q) => M.carapace(S, 0.12, { q, n: 10 }),
  irisScale: (M, q) => { const f = M.iris({ q, style: 'scale' }); return [f.blade, f.ring]; },
  // existing generators whose default changed
  vertebra: (M, q) => M.vertebra({ q }),
  vertebralArch24: (M, q) => M.vertebralArch([[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]], { q }),
  ribCage: (M, q) => M.ribCage({ q }),
  ribArch: (M, q) => M.ribArch(2.2, 2.6, 1.2, { q }),
  throne: (M, q) => { const f = M.seatGeo('throne', { q }); return [f.frame, f.pad].filter(Boolean); },
  seatN: (M, q) => { const f = M.seatGeo('seatN', { q }); return [f.frame, f.pad].filter(Boolean); },
  trough: (M, q) => { const f = M.seatGeo('trough', { q }); return [f.frame, f.pad].filter(Boolean); },
  // kinds' parts as client_arch section 6 names them (approximate)
  lungCage: (M, q) => M.ribCage({ h: 7.8, w: 4.8, d: 4.0, n: 9, open: 0, r0: 0.11, r1: 0.05, q }),
  bloomTrough: (M, q) => M.ribCage({ h: 2.2, w: 0.9, d: 0.5, n: 8, open: Math.PI, flare: 0.35, axis: 'z', q }),
  lavageArch: (M, q) => M.ribArch(2.4, 3.0, 0.5, { q }),
  galleyHull: (M, q) => M.ribArch(5.2, 4.2, 6, { q }),
};
const sum = (gs, f) => (Array.isArray(gs) ? gs : [gs]).reduce((a, g) => a + f(g), 0);
const out = [];
for (const [k, fn] of Object.entries(gens)) {
  const r = { k };
  for (const [lab, M] of [['new', B], ['base', BA]]) {
    try {
      const n = fn(M, 1), f = fn(M, 0.45);
      r[lab] = { vN: sum(n, (g) => g.attributes.position.count), tN: sum(n, tri), vF: sum(f, (g) => g.attributes.position.count), tF: sum(f, tri) };
      r[lab].farPct = Math.round(100 * r[lab].tF / r[lab].tN);
    } catch (e) { r[lab] = 'n/a (' + String(e.message).slice(0, 40) + ')'; }
  }
  out.push(r);
}
for (const r of out) {
  const n = r.new, b = r.base;
  const fmt = (x) => (typeof x === 'string' ? x : `v ${x.vN}/${x.vF}  tris ${x.tN}/${x.tF} (far ${x.farPct}%)`);
  console.log(r.k.padEnd(16), 'NEW', fmt(n).padEnd(48), ' BASE', fmt(b));
}
// six thrones as the Lattice's base (hero 30k near): what the throne alone costs
const th = gens.throne(B, 1), th0 = gens.throne(BA, 1);
console.log('six thrones near tris: new', 6 * sum(th, tri), 'base', 6 * sum(th0, tri), '(hero budget 30000)');
