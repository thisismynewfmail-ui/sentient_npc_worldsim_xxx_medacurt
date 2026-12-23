// WP-10b verifier: compare the exports of biomech.js, bmat.js, textures.js between the base (8214747) and the branch.
// usage: node api_probe.mjs <stage_base_dir> <stage_new_dir>
import { pathToFileURL } from 'node:url';
const [baseDir, newDir] = process.argv.slice(2);
const load = async (dir, rel) => import(pathToFileURL(`${dir}/js/${rel}`).href);
const out = { removed: {}, sigChanged: {}, added: {}, objects: {}, gens: {}, bmat: {}, textures: {} };

function header(fn) {
  const s = fn.toString();
  // parameters of a function or arrow
  let m = s.match(/^(?:async\s+)?function\s*\*?\s*[\w$]*\s*\(([^)]*)\)/);
  if (m) return m[1].replace(/\s+/g, ' ').trim();
  m = s.match(/^(?:async\s+)?\(([^)]*)\)\s*=>/);
  if (m) return m[1].replace(/\s+/g, ' ').trim();
  m = s.match(/^(?:async\s+)?([\w$]+)\s*=>/);
  if (m) return m[1];
  return s.slice(0, 60);
}
function shape(v) {
  if (typeof v === 'function') return 'function';
  if (Array.isArray(v)) return 'array';
  if (v && v.isBufferGeometry) return 'BufferGeometry';
  if (v && typeof v === 'object') return 'object';
  return typeof v;
}

for (const rel of ['hollow/biomech.js', 'hollow/bmat.js', 'textures.js']) {
  const A = await load(baseDir, rel), B = await load(newDir, rel);
  const removed = [], sig = [], added = [], objs = [];
  for (const k of Object.keys(A)) {
    if (!(k in B)) { removed.push(k); continue; }
    const a = A[k], b = B[k];
    if (shape(a) !== shape(b)) { sig.push(`${k}: ${shape(a)} -> ${shape(b)}`); continue; }
    if (typeof a === 'function') {
      const ha = header(a), hb = header(b);
      if (ha !== hb || a.length !== b.length) sig.push(`${k}(${ha}) [len ${a.length}] -> (${hb}) [len ${b.length}]`);
    } else if (a && typeof a === 'object' && !a.isBufferGeometry && !a.isVector3) {
      const ka = Object.keys(a), kb = Object.keys(b);
      const miss = ka.filter((x) => !kb.includes(x)), extra = kb.filter((x) => !ka.includes(x));
      let changed = [];
      for (const x of ka) if (kb.includes(x)) { try { if (JSON.stringify(a[x]) !== JSON.stringify(b[x])) changed.push(x); } catch (e) {} }
      if (miss.length || extra.length || changed.length) objs.push({ k, missing: miss, extra, changed: changed.slice(0, 40) });
      if (Array.isArray(a)) { // order of an array export
        for (let i = 0; i < a.length; i++) if (JSON.stringify(a[i]) !== JSON.stringify(b[i])) { objs.push({ k, orderChangedAt: i, a: a[i], b: b[i] }); break; }
      }
    } else if (typeof a !== 'object') {
      if (a !== b) objs.push({ k, value: [a, b] });
    }
  }
  for (const k of Object.keys(B)) if (!(k in A)) added.push(k);
  out.removed[rel] = removed; out.sigChanged[rel] = sig; out.added[rel] = added; out.objects[rel] = objs;
}

// ---- generators: call every old generator with its defaults (sample args where it needs them) in both versions
const BA = await load(baseDir, 'hollow/biomech.js'), BB = await load(newDir, 'hollow/biomech.js');
const P = [[0, 0, 0], [0.2, 0.6, 0.1], [0.1, 1.2, 0.3], [0, 1.8, 0]];
const calls = {
  sweep: (M) => M.sweep(P, 0.05), ribTube: (M) => M.ribTube(P, 0.06), vertebra: (M) => M.vertebra(), vertebraQ: (M) => M.vertebra({ q: 0.45 }),
  vertebralArch: (M) => M.vertebralArch(P), ribCage: (M) => M.ribCage(), ribCageQ: (M) => M.ribCage({ q: 0.45 }), ribCageZ: (M) => M.ribCage({ axis: 'z' }),
  sac: (M) => M.sac(), piston: (M) => M.piston(), bellowsGeo: (M) => M.bellowsGeo(), vessel: (M) => M.vessel(),
  ringTube: (M) => M.ringTube(0.6, 0.05), gland: (M) => M.gland(), tendril: (M) => M.tendril(), tendrilBundle: (M) => M.tendrilBundle([0, 0, 0], [[0.3, 1, 0], [-0.3, 1, 0.2]]),
  plates: (M) => M.plates(P, { n: 6 }), spar: (M) => M.spar([0, 0, 0], [0, 1, 0]), cable: (M) => M.cable(P), glyphBand: (M) => M.glyphBand(0.5, 0.1),
  lamp: (M) => M.lamp(), capsule: (M) => M.capsule(), iris: (M) => M.iris(), filaments: (M) => M.filaments([P]), coral: (M) => M.coral(), horn: (M) => M.horn(P),
  armChain: (M) => M.armChain(), ribArch: (M) => M.ribArch(2.4, 2.2, 0.6), ribArchQ: (M) => M.ribArch(2.4, 2.2, 0.6, { q: 0.45 }),
  latheX: (M) => M.latheX([[0.1, 0], [0.2, 0.5], [0.05, 1]]),
};
for (const t of ['chair', 'throne', 'stool', 'bench', 'seatN', 'couch', 'deep', 'bed', 'trough', 'board', 'capsule']) {
  calls['seatGeo_' + t] = (M) => M.seatGeo(t); calls['seatGeoQ_' + t] = (M) => M.seatGeo(t, { q: 0.45 });
}
calls.seatRow = (M) => M.seatRow('stool', 3, 0.8);
function summary(g) {
  if (!g) return null;
  if (g.isBufferGeometry) return { v: g.attributes.position.count, attrs: Object.keys(g.attributes).sort(), idx: g.index ? g.index.count : 0 };
  if (typeof g === 'object') { const o = {}; for (const k of Object.keys(g)) o[k] = g[k] && g[k].isBufferGeometry ? summary(g[k]) : shape(g[k]); return o; }
  return shape(g);
}
for (const [name, fn] of Object.entries(calls)) {
  let a, b, ea = null, eb = null;
  try { a = summary(fn(BA)); } catch (e) { ea = String(e.message || e); }
  try { b = summary(fn(BB)); } catch (e) { eb = String(e.message || e); }
  const rec = { base: ea ? 'ERR ' + ea : a, new: eb ? 'ERR ' + eb : b };
  // keys / attrs superset check
  const issues = [];
  if (!ea && eb) issues.push('new throws');
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    if (a.v !== undefined) {
      if (b.v === undefined) issues.push('shape changed');
      else { for (const at of a.attrs) if (!b.attrs.includes(at)) issues.push('lost attribute ' + at); if (a.v !== b.v) issues.push(`verts ${a.v} -> ${b.v}`); }
    } else {
      for (const k of Object.keys(a)) {
        if (!(k in b)) { issues.push('lost key ' + k); continue; }
        const x = a[k], y = b[k];
        if (x && typeof x === 'object' && x.v !== undefined) {
          if (!y || y.v === undefined) issues.push(`key ${k} shape changed`);
          else { for (const at of x.attrs) if (!y.attrs.includes(at)) issues.push(`key ${k} lost attribute ${at}`); if (x.v !== y.v) issues.push(`${k} verts ${x.v} -> ${y.v}`); }
        } else if (JSON.stringify(x) !== JSON.stringify(y)) issues.push(`key ${k} ${JSON.stringify(x)} -> ${JSON.stringify(y)}`);
      }
      for (const k of Object.keys(b)) if (!(k in a)) issues.push('new key ' + k);
    }
  }
  out.gens[name] = issues.length ? issues : 'same';
}

// ---- bmat: uniforms, materials, per keys, program forms
const MA = await load(baseDir, 'hollow/bmat.js'), MB = await load(newDir, 'hollow/bmat.js');
const UA = MA.makeUniforms(), UB = MB.makeUniforms();
out.bmat.uniformsMissing = Object.keys(UA).filter((k) => !(k in UB));
out.bmat.uniformsAdded = Object.keys(UB).filter((k) => !(k in UA));
const mA = MA.makeMaterials(UA, null), mB = MB.makeMaterials(UB, null);
out.bmat.materialsMissing = Object.keys(mA).filter((k) => !(k in mB));
out.bmat.materialsAdded = Object.keys(mB).filter((k) => !(k in mA));
const perDiff = {}, uniDiff = {};
for (const k of Object.keys(mA)) {
  const a = mA[k], b = mB[k];
  if (!a || !b || !a.isMaterial) continue;
  const pa = Object.keys((a.userData && a.userData.per) || {}), pb = Object.keys((b.userData && b.userData.per) || {});
  const lostP = pa.filter((x) => !pb.includes(x)), addP = pb.filter((x) => !pa.includes(x));
  if (lostP.length || addP.length) perDiff[k] = { lost: lostP, added: addP };
  const ua = Object.keys(a.uniforms || {}), ub = Object.keys(b.uniforms || {});
  const lostU = ua.filter((x) => !ub.includes(x)), addU = ub.filter((x) => !ua.includes(x));
  if (lostU.length || addU.length) uniDiff[k] = { lost: lostU, added: addU };
  for (const key of ['transparent', 'depthWrite', 'side', 'blending']) if (a[key] !== b[key]) (uniDiff[k] = uniDiff[k] || {})[key] = [a[key], b[key]];
  const da = JSON.stringify(a.defines || {}), db = JSON.stringify(b.defines || {});
  if (da !== db) (uniDiff[k] = uniDiff[k] || {}).defines = [da, db];
}
out.bmat.perDiff = perDiff; out.bmat.uniformDiff = uniDiff;
out.bmat.programForms = [MA.PROGRAM_FORMS.length, MB.PROGRAM_FORMS.length, JSON.stringify(MA.PROGRAM_FORMS) === JSON.stringify(MB.PROGRAM_FORMS)];
out.bmat.variants = JSON.stringify(MA.VARIANTS) === JSON.stringify(MB.VARIANTS);
out.bmat.uToneDefault = UB.uTone && UB.uTone.value; out.bmat.uSheenDefault = UB.uSheen && UB.uSheen.value;

// ---- textures: layer order
const TA = await load(baseDir, 'textures.js'), TB = await load(newDir, 'textures.js');
const la = TA.bioLayers ? TA.bioLayers({}) : null, lb = TB.bioLayers ? TB.bioLayers({}) : null;
if (la && lb) {
  out.textures.counts = [la.count, lb.count];
  out.textures.namesPrefix = la.names.every((n, i) => lb.names[i] === n);
  out.textures.size = [la.size, lb.size];
  out.textures.dataLen = [la.data.length, lb.data.length];
  const changed = [];
  for (let i = 0; i < la.count; i++) {
    let d = 0; const n = 32 * 32 * 4;
    for (let j = 0; j < n; j++) d += Math.abs(la.data[i * n + j] - lb.data[i * n + j]);
    if (d) changed.push(`${la.names[i]}:${(d / n).toFixed(1)}`);
  }
  out.textures.layersChanged = changed;
  out.textures.returnKeys = [Object.keys(la).sort().join(','), Object.keys(lb).sort().join(',')];
}
console.log(JSON.stringify(out, null, 1));
