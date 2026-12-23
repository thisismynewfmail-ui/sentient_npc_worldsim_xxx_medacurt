// WP-10b repair: WP-10's geometry reachable - fingerprints of WP-10's parts (base 8214747) vs the branch's v1 styles.
// usage: node fp.mjs <stage_base> <stage_new>
import { pathToFileURL } from 'node:url';
const [baseDir, newDir] = process.argv.slice(2);
const BA = await import(pathToFileURL(`${baseDir}/js/hollow/biomech.js`).href), B = await import(pathToFileURL(`${newDir}/js/hollow/biomech.js`).href);
// the fingerprint the suite pins: count, then weighted sums of every attribute and the index (all in double)
export function fp(g) {
  const out = [g.attributes.position.count, g.index ? g.index.count : 0];
  for (const k of ['position', 'normal', 'uv', 'aT', 'aW', 'aR', 'aK']) {
    const a = g.attributes[k]; if (!a) { out.push(null); continue; }
    let s = 0, w = 0; const arr = a.array;
    for (let i = 0; i < arr.length; i++) { s += arr[i]; w += arr[i] * ((i % 7) + 1); }
    out.push(+s.toFixed(4), +w.toFixed(4));
  }
  let si = 0; if (g.index) for (let i = 0; i < g.index.count; i++) si += g.index.array[i] * ((i % 5) + 1);
  out.push(si);
  return out;
}
const S = [[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]];
const cases = {
  vertebra: [(M) => M.vertebra({}), (M) => M.vertebra({ style: 'v1' })],
  vertebraFar: [(M) => M.vertebra({ q: 0.45 }), (M) => M.vertebra({ q: 0.45, style: 'v1' })],
  vertebralArch: [(M) => M.vertebralArch(S, {}), (M) => M.vertebralArch(S, { style: 'v1' })],
  vertebralArchVert: [(M) => M.vertebralArch(S, {}), (M) => M.vertebralArch(S, { vert: { style: 'v1' } })],
  ribCage: [(M) => M.ribCage({}), (M) => M.ribCage({ style: 'tube' })],
  ribCageV1: [(M) => M.ribCage({}), (M) => M.ribCage({ style: 'v1' })],
  ribCageFar: [(M) => M.ribCage({ q: 0.45 }), (M) => M.ribCage({ q: 0.45, style: 'tube' })],
  ribCageZ: [(M) => M.ribCage({ axis: 'z', sternum: true }), (M) => M.ribCage({ axis: 'z', sternum: true, style: 'tube' })],
  lungCage: [(M) => M.ribCage({ h: 7.8, w: 4.8, d: 4.0, n: 9, open: 0, r0: 0.11, r1: 0.05 }), (M) => M.ribCage({ h: 7.8, w: 4.8, d: 4.0, n: 9, open: 0, r0: 0.11, r1: 0.05, style: 'tube' })],
  ribArch: [(M) => M.ribArch(2.2, 2.6, 1.2, {}), (M) => M.ribArch(2.2, 2.6, 1.2, { style: 'v1' })],
  ribArchFar: [(M) => M.ribArch(2.4, 3.0, 0.5, { q: 0.45 }), (M) => M.ribArch(2.4, 3.0, 0.5, { q: 0.45, style: 'v1' })],
};
for (const t of Object.keys(BA.SEAT_DEFS)) for (const part of ['frame', 'pad', 'back', 'backPad']) {
  cases[`seat_${t}_${part}`] = [(M) => M.seatGeo(t, {})[part], (M) => M.seatGeo(t, { style: 'v1' })[part]];
  if (part === 'frame') cases[`seat_${t}_frameFar`] = [(M) => M.seatGeo(t, { q: 0.45 })[part], (M) => M.seatGeo(t, { q: 0.45, style: 'v1' })[part]];
}
cases.seatRowThrone = [(M) => M.seatRow('throne', 3, 0.9, {}).frame, (M) => M.seatRow('throne', 3, 0.9, { style: 'v1' }).frame];
cases.seatRowTrough = [(M) => M.seatRow('trough', 2, 1.1, {}).frame, (M) => M.seatRow('trough', 2, 1.1, { style: 'v1' }).frame];
const res = {}, pins = {};
for (const [k, [old, nw]] of Object.entries(cases)) {
  const a = old(BA), b = nw(B);
  if (!a && !b) continue;
  const fa = a ? fp(a) : null, fb = b ? fp(b) : null;
  const same = JSON.stringify(fa) === JSON.stringify(fb);
  let exact = !!a && !!b && a.attributes.position.array.length === b.attributes.position.array.length && a.attributes.position.array.every((v, i) => v === b.attributes.position.array[i]);
  res[k] = { same, exact, n: fa && fa[0], nNew: fb && fb[0] };
  pins[k] = fa;
}
console.log(JSON.stringify({ res, pins }));
