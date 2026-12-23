// F2 / finding 5 on a pose that really registers `shut` (the Lung, wip/d1-lung): her own model's face through holdPose, every
// expression face.js knows, every mode, lids, struggle.
const [, , R] = process.argv;
const P = await import(R + '/js/hollow/poses.js');
const S = await import(R + '/js/hollow/standins.js');
await import(R + '/js/hollow/pose_lung.js');
const fs = await import('node:fs');
const src = fs.readFileSync(new URL(R + '/js/face.js'), 'utf8'), EXPR = {};
for (const m of src.matchAll(/^  ([a-z]+): \['([a-z]+)', \[[^\]]*\], '([a-z0-9]+)'\]/gm)) EXPR[m[1]] = m[3];
const OPEN = new Set(['o', 'grin', 'cry', 'talk1', 'talk2']);
const KEYS = fs.readFileSync(new URL(R + "/js/hollow/poses.js"), "utf8").match(/P_KEYS = (?:Object.freeze\()?\[([^\]]*)\]/)[1].match(/[A-Za-z]+/g), full = () => Object.fromEntries(KEYS.concat(["wrL", "wrR"]).map((q) => [q, 0]));
let broke = 0;
for (const k of ['echo', 'lung']) {
  let n = 0, open = 0; const by = {}, modes = new Set();
  for (const m of Object.keys(P.MODES)) for (const en of Object.keys(EXPR).concat([null])) for (const ei of [0.3, 0.7, 1]) for (const sg of [0, 0.8]) {
    const mo = { B: S.standinB(0), s: 1.65 / 32, t: 0, dims: { H: 1.65, s: 1.65 / 32, legLen: 12 * 1.65 / 32 }, app: { seed: 7 } };
    const s = { expr: en === null ? null : [en, ei] }, o = P.holdPose(mo, full(), s, { k, m, sg, sa: 0, ey: 1, at: [0, 0, 0], f: 0, s: 0 }, 1 / 60);
    const [e2, i2] = o.expr || s.expr || ['neutral', 0], shape = i2 < 0.25 ? 'neutral' : EXPR[e2] || 'neutral';
    if (mo.poseBroken) broke++;
    n++; if (OPEN.has(shape)) { open++; const q = (en || 'no expression') + ' -> ' + e2 + ' (' + shape + ')'; by[q] = (by[q] || 0) + 1; modes.add(m); }
  }
  console.log(k + ': cases ' + n + ', open-mouthed ' + open + ' ' + JSON.stringify(by) + ' in modes ' + [...modes].join(' '));
}
console.log("broken poses " + broke);
console.log('modes that hum: ' + Object.keys(P.MODES).filter((m) => P.MODES[m].hum).join(' ') + '; faces: ' + JSON.stringify(EXPR));
