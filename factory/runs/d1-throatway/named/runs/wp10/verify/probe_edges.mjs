// Verifier probe (WP-10): the part library and the materials at their edges, in Node.
// node probe_edges.mjs <staged dir (stage.sh output)>
const DIR = process.argv[2];
const THREE = null;
const B = await import(DIR + '/js/hollow/biomech.js');
const M = await import(DIR + '/js/hollow/bmat.js');
const T3 = null;
const out = {};
const G = (name, fn) => { try { out[name] = fn(); } catch (e) { out[name] = { err: String(e && e.message || e).slice(0, 300) }; } };
const finiteGeo = (g) => {
  if (!g || !g.attributes) return 'no geometry';
  const p = g.attributes.position.array;
  for (const v of p) if (!Number.isFinite(v)) return 'NaN position';
  const n = g.attributes.normal && g.attributes.normal.array;
  if (n) for (const v of n) if (!Number.isFinite(v)) return 'NaN normal';
  for (const k of ['aT', 'aW', 'aR', 'aK']) if (g.attributes[k]) for (const v of g.attributes[k].array) if (!Number.isFinite(v)) return 'NaN ' + k;
  if (g.boundingSphere && !Number.isFinite(g.boundingSphere.radius)) return 'NaN sphere';
  return 'ok ' + g.attributes.position.count;
};
const warn = console.warn, errs = [];
console.warn = (...a) => errs.push(a.join(' ').slice(0, 200));
console.error = (...a) => errs.push(a.join(' ').slice(0, 200));
// degenerate paths
G('sweep_samePoints', () => finiteGeo(B.sweep([[0, 0, 0], [0, 0, 0]], 0.05)));
G('sweep_twoPoints', () => finiteGeo(B.sweep([[0, 0, 0], [0, 1, 0]], 0.05, { cap: true })));
G('sweep_vertical_up_parallel', () => finiteGeo(B.sweep([[0, 0, 0], [0, 1, 0], [0, 2, 0]], 0.05)));
G('sweep_tiny', () => finiteGeo(B.sweep([[0, 0, 0], [0, 1e-5, 0]], 0.01)));
G('sweep_r0', () => finiteGeo(B.sweep([[0, 0, 0], [1, 0, 0]], 0)));
G('ribTube_samePoints', () => finiteGeo(B.ribTube([[0, 0, 0], [0, 0, 0]], 0.05)));
G('cable_samePoints', () => { const c = B.cable([[0, 0, 0], [0, 0, 0]]); return finiteGeo(c); });
G('cable_long', () => { const c = B.cable([[0, 0, 0], [30, 0, 0]]); return finiteGeo(c); });
G('filaments_samePoints', () => finiteGeo(B.filaments([[[0, 0, 0], [0, 0, 0]]])));
G('filaments_empty', () => finiteGeo(B.filaments([])));
G('mergeX_empty', () => finiteGeo(B.mergeX([])));
G('tendrilBundle_tipAtRoot', () => finiteGeo(B.tendrilBundle([0, 0, 0], [[0, 0, 0]])));
G('vertebralArch_short', () => finiteGeo(B.vertebralArch([[0, 0, 0], [0, 0.05, 0]])));
G('vertebralArch_samePoints', () => finiteGeo(B.vertebralArch([[0, 0, 0], [0, 0, 0]])));
G('spar_samePoints', () => finiteGeo(B.spar([0, 0, 0], [0, 0, 0])));
G('plates_short', () => finiteGeo(B.plates([[0, 0, 0], [0.05, 0, 0]])));
G('horn_samePoints', () => finiteGeo(B.horn([[0, 0, 0], [0, 0, 0]])));
G('sac_zeroR', () => finiteGeo(B.sac({ r: [0, 0, 0] })));
G('coral_depth0', () => finiteGeo(B.coral({ depth: 0 })));
G('coral_depth6', () => finiteGeo(B.coral({ depth: 6 })));
G('ribCage_n1', () => finiteGeo(B.ribCage({ n: 1 })));
G('ribArch_depth0', () => finiteGeo(B.ribArch(2, 2, 0)));
G('vessel_noNeckProfile', () => { const v = B.vessel({ profile: [[0.05, 0], [0.05, 0.3]] }); return [finiteGeo(v.glass), finiteGeo(v.fluid), finiteGeo(v.cap)]; });
G('vessel_neckDeep', () => { const v = B.vessel({ neck: 0.5 }); return [finiteGeo(v.glass), finiteGeo(v.fluid)]; });
G('seatGeo_unknown', () => { const s = B.seatGeo('zzz'); return [finiteGeo(s.frame), finiteGeo(s.pad), !!s.back]; });
G('seatGeo_couch_back', () => { const s = B.seatGeo('couch'); return { frame: finiteGeo(s.frame), pad: finiteGeo(s.pad), back: finiteGeo(s.back), hinge: s.hinge }; });
G('seatRow_couch', () => { const s = B.seatRow('couch', 3, 0.8); return [finiteGeo(s.frame), finiteGeo(s.pad)]; });
G('glyphBand_q0', () => finiteGeo(B.glyphBand(1, 0.2, { q: 0 })));
G('sweep_q0', () => finiteGeo(B.sweep([[0, 0, 0], [1, 0, 0]], 0.05, { q: 0 })));
G('flex_set_zero', () => {
  const f = B.flexTubes(2, 8, 5), a = { x: 1, y: 1, z: 1 };
  f.set(0, a, a, 0, 0.01); f.set(1, a, { x: 1, y: 2, z: 1 }, 0, 0.01, { x: 0, y: 1, z: 0 });   // zero length; straight up with up = the tangent
  let bad = 0; for (const v of f.geometry.attributes.position.array) if (!Number.isFinite(v)) bad++;
  let badN = 0; for (const v of f.geometry.attributes.normal.array) if (!Number.isFinite(v)) badN++;
  f.set(5, a, a); f.hide(-1);
  return { bad, badN };
});
G('ribbons_nocam_vertical', () => {
  const r = B.ribbonStrips(1, 4), pts = new Float32Array(15);
  for (let k = 0; k <= 4; k++) pts[k * 3 + 1] = k * 0.2;
  r.set(0, pts, 0.1, 0.5, null);
  const p = r.geometry.attributes.position.array; let w = 0;
  for (let k = 0; k <= 4; k++) w = Math.max(w, Math.hypot(p[(k * 2 + 1) * 3] - p[k * 2 * 3], p[(k * 2 + 1) * 3 + 2] - p[k * 2 * 3 + 2]));
  return { maxWidth: +w.toFixed(4) };
});
// the materials: variants, unknown names, mv on missing names
G('mats', () => {
  const U = M.makeUniforms(), m = M.makeMaterials(U, M.deviceTextures());
  const r = {};
  r.mvMissing = m.mv('nope', 'BREATHE') === undefined;
  r.mvNoDefs = m.mv('flesh') === m.flesh;
  r.mvTwoDefs = (() => { const v = m.mv('flesh', 'PERI+BREATHE'); return v && Object.keys(v.defines).sort().join(','); })();
  r.mvOrder = m.mv('flesh', 'PERI+BREATHE') === m.mv('flesh', 'BREATHE+PERI');
  r.glowSway = (() => { const v = m.mv('glow', 'SWAY'); return v !== m.glow && 'SWAY' in v.defines; })();
  r.fluidPeriShares = m.mv('fluid', 'PERI').uniforms.uTime === U.uTime;
  r.bioUniformShared = m.chitin.uniforms.uBio === U.uBio && m.glyph.uniforms.uBio === U.uBio;
  r.sides = Object.fromEntries(Object.entries(m).filter(([k, v]) => v && v.isShaderMaterial).map(([k, v]) => [k, v.side]));
  r.depthWrite = Object.fromEntries(['fluid', 'vein', 'glyph', 'glassF', 'membF', 'haze'].map((k) => [k, m[k].depthWrite]));
  r.transparentLit = Object.keys(M.LIT).filter((k) => m[k].transparent);
  return r;
});
// the program forms: does every material + variant used in PROGRAM_FORMS exist?
G('forms', () => {
  const U = M.makeUniforms(), m = M.makeMaterials(U, M.deviceTextures());
  return M.PROGRAM_FORMS.filter(([n]) => !(n.includes('+') ? m.mv(n.split('+')[0], n.split('+').slice(1).join('+')) : m[n])).map(([n]) => n);
});
// stepLamp: alternating ids every frame (two Vigils fighting over a slot): does the light rule hold and does it ever light?
G('lampFlap', () => {
  const U = M.makeUniforms(), L = U.uLamps.value[0];
  let prev = L.w, jump = 0, maxW = 0;
  for (let f = 0; f < 60; f++) { M.stepLamp(U, 0, f % 2 ? 'a' : 'b', f, 0, 0, 1); jump = Math.max(jump, Math.abs(L.w - prev)); prev = L.w; maxW = Math.max(maxW, L.w); }
  // NaN want
  M.stepLamp(U, 1, 'c', 0, 0, 0, NaN);
  return { jump, maxW, nanW: U.uLamps.value[1].w };
});
// setWord with junk
G('setWord', () => {
  const dv = M.setWord({}, [1, 2, 'x', null, 300, -5, 2.7]);
  return { n: dv.uWordN, w0: dv.uWord[0].toArray(), w1: dv.uWord[1].toArray() };
});
out.consoleWarnings = [...new Set(errs)].slice(0, 20);
console.log(JSON.stringify(out, null, 1));
