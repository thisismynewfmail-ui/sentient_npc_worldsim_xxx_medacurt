// WP-10b verifier (attempt 2): exports of biomech.js, bmat.js, textures.js at the base (8214747) vs the branch.
// usage: node api2.mjs <stage_base_dir> <stage_new_dir>
import { pathToFileURL } from 'node:url';
const [baseDir, newDir] = process.argv.slice(2);
const load = async (dir, rel) => import(pathToFileURL(`${dir}/js/${rel}`).href);
const out = { exports: {}, gens: {}, oldReach: {}, bmat: {}, textures: {} };

function header(fn) {
  const s = fn.toString();
  let m = s.match(/^(?:async\s+)?function\s*\*?\s*[\w$]*\s*\(([^)]*(?:\([^)]*\)[^)]*)*)\)/);
  if (m) return m[1].replace(/\s+/g, ' ').trim();
  m = s.match(/^(?:async\s+)?\(([^)]*)\)\s*=>/);
  if (m) return m[1].replace(/\s+/g, ' ').trim();
  m = s.match(/^(?:async\s+)?([\w$]+)\s*=>/);
  if (m) return m[1];
  return s.slice(0, 80);
}
const shape = (v) => (typeof v === 'function' ? 'function' : Array.isArray(v) ? 'array' : v && v.isBufferGeometry ? 'BufferGeometry' : v && typeof v === 'object' ? 'object' : typeof v);

for (const rel of ['hollow/biomech.js', 'hollow/bmat.js', 'textures.js']) {
  const A = await load(baseDir, rel), B = await load(newDir, rel);
  const rec = { removed: [], added: [], sig: [], valueChanged: [] };
  for (const k of Object.keys(A)) {
    if (!(k in B)) { rec.removed.push(k); continue; }
    const a = A[k], b = B[k];
    if (shape(a) !== shape(b)) { rec.sig.push(`${k}: ${shape(a)} -> ${shape(b)}`); continue; }
    if (typeof a === 'function') {
      const ha = header(a), hb = header(b);
      if (ha !== hb || a.length !== b.length) rec.sig.push(`${k}(${ha}) [${a.length}] -> (${hb}) [${b.length}]`);
    } else if (typeof a === 'string') {
      if (a !== b) rec.valueChanged.push(`${k}: string ${a.length} -> ${b.length} chars`);
    } else if (a && typeof a === 'object') {
      let sa, sb; try { sa = JSON.stringify(a); sb = JSON.stringify(b); } catch (e) { sa = sb = 'x'; }
      if (sa !== sb) {
        const ka = Object.keys(a), kb = Object.keys(b);
        rec.valueChanged.push({ k, missingKeys: ka.filter((x) => !kb.includes(x)), extraKeys: kb.filter((x) => !ka.includes(x)),
          changed: ka.filter((x) => kb.includes(x) && JSON.stringify(a[x]) !== JSON.stringify(b[x])).slice(0, 30) });
      }
    } else if (a !== b) rec.valueChanged.push(`${k}: ${a} -> ${b}`);
  }
  for (const k of Object.keys(B)) if (!(k in A)) rec.added.push(k);
  out.exports[rel] = rec;
}

// ---- generators with defaults: vertex counts, attributes, keys
const BA = await load(baseDir, 'hollow/biomech.js'), BB = await load(newDir, 'hollow/biomech.js');
const P = [[0, 0, 0], [0.2, 0.6, 0.1], [0.1, 1.2, 0.3], [0, 1.8, 0]];
function tri(g) { return g.index ? g.index.count / 3 : g.attributes.position.count / 3; }
function summary(g) {
  if (!g) return null;
  if (g.isBufferGeometry) return { v: g.attributes.position.count, t: tri(g), attrs: Object.keys(g.attributes).sort() };
  if (typeof g === 'object') { const o = {}; for (const k of Object.keys(g)) o[k] = g[k] && g[k].isBufferGeometry ? summary(g[k]) : shape(g[k]); return o; }
  return shape(g);
}
function samePos(a, b) {
  if (!a || !b) return false;
  if (a.isBufferGeometry && b.isBufferGeometry) {
    const pa = a.attributes.position.array, pb = b.attributes.position.array;
    if (pa.length !== pb.length) return `len ${pa.length / 3} vs ${pb.length / 3}`;
    let d = 0; for (let i = 0; i < pa.length; i++) d = Math.max(d, Math.abs(pa[i] - pb[i]));
    return d < 1e-6 ? true : `maxdiff ${d.toFixed(5)}`;
  }
  const r = {}; for (const k of Object.keys(a)) r[k] = a[k] && a[k].isBufferGeometry ? samePos(a[k], b[k]) : 'n/a';
  return r;
}
const calls = {
  sweep: (M) => M.sweep(P, 0.05), ribTube: (M) => M.ribTube(P, 0.06), vertebra: (M) => M.vertebra(), vertebraQ: (M) => M.vertebra({ q: 0.45 }),
  vertebralArch: (M) => M.vertebralArch(P), vertebralArchQ: (M) => M.vertebralArch(P, { q: 0.45 }), ribCage: (M) => M.ribCage(), ribCageQ: (M) => M.ribCage({ q: 0.45 }), ribCageZ: (M) => M.ribCage({ axis: 'z' }),
  sac: (M) => M.sac(), sacV: (M) => M.sac({ veins: 3 }), piston: (M) => M.piston(), bellowsGeo: (M) => M.bellowsGeo(), vessel: (M) => M.vessel(),
  ringTube: (M) => M.ringTube(0.6, 0.05), gland: (M) => M.gland(), tendril: (M) => M.tendril(), tendrilBundle: (M) => M.tendrilBundle([0, 0, 0], [[0.3, 1, 0], [-0.3, 1, 0.2]]),
  plates: (M) => M.plates(P, { n: 6 }), spar: (M) => M.spar([0, 0, 0], [0, 1, 0]), cable: (M) => M.cable(P), glyphBand: (M) => M.glyphBand(0.5, 0.1),
  lamp: (M) => M.lamp(), capsule: (M) => M.capsule(), iris: (M) => M.iris(), filaments: (M) => M.filaments([P]), coral: (M) => M.coral(), horn: (M) => M.horn(P),
  armChain: (M) => M.armChain(), ribArch: (M) => M.ribArch(2.4, 2.2, 0.6), ribArchQ: (M) => M.ribArch(2.4, 2.2, 0.6, { q: 0.45 }),
  latheX: (M) => M.latheX([[0.1, 0], [0.2, 0.5], [0.05, 1]]), flexTubes: (M) => M.flexTubes(2, 8, 5), ribbonStrips: (M) => M.ribbonStrips(2, 8),
};
const SEATS = ['chair', 'throne', 'stool', 'bench', 'seatN', 'couch', 'deep', 'bed', 'trough', 'board', 'capsule', 'hammock'];
for (const t of SEATS) { calls['seatGeo_' + t] = (M) => M.seatGeo(t); calls['seatGeoQ_' + t] = (M) => M.seatGeo(t, { q: 0.45 }); }
calls.seatRow = (M) => M.seatRow('stool', 3, 0.8);
for (const [name, fn] of Object.entries(calls)) {
  let a, b, ea = null, eb = null, ga, gb;
  try { ga = fn(BA); a = summary(ga); } catch (e) { ea = String(e.message || e); }
  try { gb = fn(BB); b = summary(gb); } catch (e) { eb = String(e.message || e); }
  const issues = [];
  if (!ea && eb) issues.push('new throws: ' + eb);
  if (ea) issues.push('base throws: ' + ea);
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    if (a.v !== undefined) {
      if (b.v === undefined) issues.push('shape changed');
      else { for (const at of a.attrs) if (!b.attrs.includes(at)) issues.push('lost attribute ' + at); if (a.v !== b.v) issues.push(`verts ${a.v} -> ${b.v} (tris ${a.t} -> ${b.t})`); }
    } else {
      for (const k of Object.keys(a)) {
        if (!(k in b)) { issues.push('lost key ' + k); continue; }
        const x = a[k], y = b[k];
        if (x && typeof x === 'object' && x.v !== undefined) {
          if (!y || y.v === undefined) issues.push(`key ${k} shape changed`);
          else { for (const at of x.attrs) if (!y.attrs.includes(at)) issues.push(`key ${k} lost attribute ${at}`); if (x.v !== y.v) issues.push(`${k} verts ${x.v} -> ${y.v} (tris ${x.t} -> ${y.t})`); }
        } else if (JSON.stringify(x) !== JSON.stringify(y)) issues.push(`key ${k} ${JSON.stringify(x)} -> ${JSON.stringify(y)}`);
      }
      for (const k of Object.keys(b)) if (!(k in a)) issues.push('new key ' + k);
    }
  }
  if (!ea && !eb && issues.length) { const sp = samePos(ga, gb); if (sp !== true) issues.push('positions: ' + JSON.stringify(sp)); }
  out.gens[name] = issues.length ? issues : 'same';
}

// ---- is WP-10's geometry reachable by an option? (exact positions)
const reach = {
  'vertebra v1': [() => BA.vertebra(), () => BB.vertebra({ style: 'v1' })],
  'vertebra v1 q.45': [() => BA.vertebra({ q: 0.45 }), () => BB.vertebra({ style: 'v1', q: 0.45 })],
  'vertebralArch vert.style v1': [() => BA.vertebralArch(P), () => BB.vertebralArch(P, { vert: { style: 'v1' } })],
  'vertebralArch style v1': [() => BA.vertebralArch(P), () => BB.vertebralArch(P, { style: 'v1' })],
  'ribCage style tube': [() => BA.ribCage(), () => BB.ribCage({ style: 'tube' })],
  'ribCage style tube + vert v1': [() => BA.ribCage(), () => BB.ribCage({ style: 'tube', vert: { style: 'v1' } })],
  'ribCage spine:false style tube': [() => BA.ribCage({ spine: false }), () => BB.ribCage({ spine: false, style: 'tube' })],
  'ribCage axis z style tube': [() => BA.ribCage({ axis: 'z' }), () => BB.ribCage({ axis: 'z', style: 'tube' })],
  'ribArch default': [() => BA.ribArch(2.4, 2.2, 0.6), () => BB.ribArch(2.4, 2.2, 0.6)],
  'ribArch style v1': [() => BA.ribArch(2.4, 2.2, 0.6), () => BB.ribArch(2.4, 2.2, 0.6, { style: 'v1' })],
  'iris default': [() => BA.iris(), () => BB.iris()],
};
for (const t of SEATS) {
  reach['seatGeo ' + t + ' default'] = [() => BA.seatGeo(t), () => BB.seatGeo(t)];
  reach['seatGeo ' + t + ' style v1'] = [() => BA.seatGeo(t), () => BB.seatGeo(t, { style: 'v1' })];
  reach['seatGeo ' + t + ' style tube'] = [() => BA.seatGeo(t), () => BB.seatGeo(t, { style: 'tube' })];
}
for (const [k, [fa, fb]] of Object.entries(reach)) {
  try { out.oldReach[k] = samePos(fa(), fb()); } catch (e) { out.oldReach[k] = 'ERR ' + e.message; }
}

// ---- bmat: uniforms, materials, per keys, program forms
const MA = await load(baseDir, 'hollow/bmat.js'), MB = await load(newDir, 'hollow/bmat.js');
const UA = MA.makeUniforms(), UB = MB.makeUniforms();
out.bmat.uniformsMissing = Object.keys(UA).filter((k) => !(k in UB));
out.bmat.uniformsAdded = Object.keys(UB).filter((k) => !(k in UA)).map((k) => `${k}=${JSON.stringify(UB[k].value)}`);
const mA = MA.makeMaterials(UA, null), mB = MB.makeMaterials(UB, null);
out.bmat.materialsMissing = Object.keys(mA).filter((k) => !(k in mB));
out.bmat.materialsAdded = Object.keys(mB).filter((k) => !(k in mA));
const perDiff = {}, uniDiff = {};
for (const k of Object.keys(mA)) {
  const a = mA[k], b = mB[k];
  if (!a || !b || !a.isMaterial) continue;
  const pa = (a.userData && a.userData.per) || {}, pb = (b.userData && b.userData.per) || {};
  const lostP = Object.keys(pa).filter((x) => !(x in pb)), addP = Object.keys(pb).filter((x) => !(x in pa));
  const chP = Object.keys(pa).filter((x) => x in pb && JSON.stringify(pa[x]) !== JSON.stringify(pb[x]));
  if (lostP.length || addP.length || chP.length) perDiff[k] = { lost: lostP, added: addP.map((x) => `${x}=${JSON.stringify(pb[x])}`), changed: chP };
  const ua = Object.keys(a.uniforms || {}), ub = Object.keys(b.uniforms || {});
  const lostU = ua.filter((x) => !ub.includes(x)), addU = ub.filter((x) => !ua.includes(x));
  const chU = ua.filter((x) => ub.includes(x) && !(x in pa) && !(x in UA) && JSON.stringify(a.uniforms[x].value) !== JSON.stringify(b.uniforms[x].value));
  if (lostU.length || addU.length || chU.length) uniDiff[k] = { lost: lostU, added: addU, fixedChanged: chU.map((x) => `${x}: ${JSON.stringify(a.uniforms[x].value)} -> ${JSON.stringify(b.uniforms[x].value)}`) };
  for (const key of ['transparent', 'depthWrite', 'side', 'blending']) if (a[key] !== b[key]) (uniDiff[k] = uniDiff[k] || {})[key] = [a[key], b[key]];
  const da = JSON.stringify(a.defines || {}), db = JSON.stringify(b.defines || {});
  if (da !== db) (uniDiff[k] = uniDiff[k] || {}).defines = [da, db];
}
out.bmat.perDiff = perDiff; out.bmat.uniformDiff = uniDiff;
out.bmat.programForms = [MA.PROGRAM_FORMS.length, MB.PROGRAM_FORMS.length, JSON.stringify(MA.PROGRAM_FORMS) === JSON.stringify(MB.PROGRAM_FORMS)];
out.bmat.variants = JSON.stringify(MA.VARIANTS) === JSON.stringify(MB.VARIANTS);
out.bmat.LITchanged = Object.keys(MA.LIT).filter((k) => JSON.stringify(MA.LIT[k]) !== JSON.stringify(MB.LIT[k])).map((k) => `${k}: ${JSON.stringify(MA.LIT[k])} -> ${JSON.stringify(MB.LIT[k])}`);
// every GLSL chunk export: identifiers declared newly (uniform names, function names) - collision risk for includers
const decl = (s) => { const u = new Set(); for (const m of s.matchAll(/uniform\s+\w+\s+([\w\s,\[\]]+);/g)) for (const n of m[1].split(',')) u.add('U:' + n.trim().replace(/\[.*$/, '')); for (const m of s.matchAll(/\n\s*(?:vec[234]|float|void|int|bool|mat[34])\s+(\w+)\s*\(/g)) u.add('F:' + m[1]); return u; };
const chunks = {};
for (const k of Object.keys(MA)) if (typeof MA[k] === 'string' && typeof MB[k] === 'string' && MA[k] !== MB[k]) {
  const da = decl(MA[k]), db = decl(MB[k]);
  chunks[k] = { added: [...db].filter((x) => !da.has(x)), removed: [...da].filter((x) => !db.has(x)) };
}
out.bmat.glslDecl = chunks;

// ---- textures: layer order and changes
const TA = await load(baseDir, 'textures.js'), TB = await load(newDir, 'textures.js');
const PMn = await load(newDir, 'hollow/panel_math.js');
const la = TA.bioLayers({ glyphs: PMn.GLYPHS }), lb = TB.bioLayers({ glyphs: PMn.GLYPHS });
out.textures.counts = [la.count, lb.count];
out.textures.namesPrefix = la.names.every((n, i) => lb.names[i] === n);
out.textures.newNames = lb.names.slice(la.count);
out.textures.returnKeys = [Object.keys(la).sort().join(','), Object.keys(lb).sort().join(',')];
const changed = []; const n = la.size * la.size * 4;
for (let i = 0; i < la.count; i++) {
  let d = 0, dA = 0; for (let j = 0; j < n; j += 4) { for (let c = 0; c < 3; c++) d += Math.abs(la.data[i * n + j + c] - lb.data[i * n + j + c]); dA += Math.abs(la.data[i * n + j + 3] - lb.data[i * n + j + 3]); }
  if (d || dA) changed.push(`${la.names[i]}: rgb ${(d / (n * 0.75)).toFixed(1)} a ${(dA / (n / 4)).toFixed(1)}`);
}
out.textures.layersChanged = changed;
// the wall painters: same output? (P.hollow_* used by the terrain)
const otherExportsSame = {};
for (const k of Object.keys(TA)) {
  if (typeof TA[k] === 'function' && TA[k].toString() !== TB[k].toString()) otherExportsSame[k] = 'source differs';
}
out.textures.functionSourceDiffers = otherExportsSame;
console.log(JSON.stringify(out, null, 1));
