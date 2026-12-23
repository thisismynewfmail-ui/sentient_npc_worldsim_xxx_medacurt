// F2 attacked from other sides: the live model's face through holdPose for the echo with every expression face.js knows, every
// mode, lids and struggle; a registered pose that says shut: true, live and in the crowd; the echo broken holds (junk mode).
const [, , R, three] = process.argv;
const P = await import(R + '/js/hollow/poses.js');
const S = await import(R + '/js/hollow/standins.js');
const fs = await import('node:fs');
const src = fs.readFileSync(new URL(R + '/js/face.js'), 'utf8');
const EXPR = {}; for (const m of src.matchAll(/^  ([a-z]+): \['([a-z]+)', \[[^\]]*\], '([a-z0-9]+)'\]/gm)) EXPR[m[1]] = m[3];
const OPEN = new Set(['o', 'grin', 'cry', 'talk1', 'talk2']);
console.log('expressions ' + Object.keys(EXPR).length + ', open-mouthed: ' + Object.keys(EXPR).filter((k) => OPEN.has(EXPR[k])).join(' '));
const B = S.standinB(0);
const model = () => ({ B, s: 1.65 / 32, t: 0, dims: { H: 1.65, s: 1.65 / 32, legLen: 12 * 1.65 / 32 }, app: { seed: 7 } });
P.registerPose('zz_shut', { shut: true, pose(p, o) { P.stand(p); P.arms(p, 0.1); } });
P.registerPose('zz_shut_hum', { shut: true, pose(p, o) { P.stand(p); P.arms(p, 0.1); } });
P.registerPose('zz_open', { pose(p, o) { P.stand(p); P.arms(p, 0.1); } });
const res = {};
for (const k of ['echo', 'zz_shut', 'zz_open']) {
  let n = 0, open = 0; const ex = new Set();
  for (const m of Object.keys(P.MODES).concat(['junkmode', undefined])) for (const en of Object.keys(EXPR).concat(['junk', null])) for (const ei of [0, 0.2, 0.26, 0.7, 1]) for (const ey of [NaN, 0, 0.5, 1]) for (const sg of [0, 1]) {
    const mo = model(), p = {};
    const s = { expr: en === null ? null : [en, ei] };
    const o = P.holdPose(mo, p, s, { k, m, sg, sa: 0, ey, at: [0, 0, 0], f: 0, s: 0 }, 1 / 60);
    // person.js: const [en, ei] = (ho && ho.expr) || s.expr || ['neutral', 0]
    const [e2, i2] = o.expr || s.expr || ['neutral', 0];
    const shape = i2 < 0.25 ? 'neutral' : EXPR[e2] || 'neutral';
    n++; if (OPEN.has(shape)) { open++; if (ex.size < 6) ex.add(m + '/' + en + ' -> ' + e2 + ' (' + shape + ')'); }
  }
  res[k] = { cases: n, openMouthed: open, ex: [...ex] };
}
for (const k in res) console.log('live ' + k + ': ' + JSON.stringify(res[k]));
let bad = 0, cases = 0;
for (const k of ['echo', 'zz_shut']) for (const m of Object.keys(P.MODES).concat(['junk', undefined, 5])) for (const ey of [NaN, undefined, null, -1, 0, 0.42, 0.5, 1, 9]) { cases++; if (S.faceOf(k, m, ey) === S.FACE_AFRAID) bad++; }
console.log('crowd echo + shut pose: ' + cases + ' cases, afraid face ' + bad);
// (which other holds may wear the crowd's afraid face, and in which modes: the shipped kinds' own stand-in moods reach them?)
const kinds = ['berth', 'frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'wheel', 'maw', 'beam', 'sling'];
const DV = await import(R + '/js/hollow/devices.js');
for (const [kind, K] of Object.entries(DV.KIND || {})) { const sp = S.standinSpec(kind, DV.kindDef ? DV.kindDef(kind) : null); if (!sp.pose) continue; const moods = new Set([sp.mood.on, sp.mood.off, sp.mood.night].concat((sp.mood.mix || []).map((e) => e[0])).filter(Boolean)); console.log('  ' + kind + ' (' + (Array.isArray(sp.pose) ? sp.pose.join('/') : sp.pose) + '): ' + [...moods].map((m) => m + '=' + S.faceOf(Array.isArray(sp.pose) ? sp.pose[0] : sp.pose, m, P.MODES[m] ? P.MODES[m].lids : NaN)).join(' ')); }
