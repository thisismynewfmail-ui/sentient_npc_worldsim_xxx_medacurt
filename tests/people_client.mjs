// The people as the browser makes them (web/js/folk/): run by tests/test_people_client.py, which says what is held to here.
//   node tests/people_client.mjs <base url> <people.json>
import fs from 'node:fs';
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [base, file] = process.argv.slice(2), data = JSON.parse(fs.readFileSync(file, 'utf8')), errs = [];
const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', (e) => errs.push(String(e.stack || e).slice(0, 300))); p.on('console', (m) => { if (m.type() === 'error' && !/Failed to load/.test(m.text())) errs.push(m.text().slice(0, 300)); });
await p.goto(base + '/css/style.css');
const out = await p.evaluate(async (D) => {
  document.head.insertAdjacentHTML('beforeend', ''); const R = [], ok = (v, t) => R.push([!!v, t]);
  const map = document.createElement('script'); map.type = 'importmap'; map.textContent = JSON.stringify({ imports: { three: '/lib/three.module.min.js' } }); document.head.appendChild(map);
  const THREE = await import('/lib/three.module.min.js'), M = await import('/js/models.js'), S = await import('/js/folk/suit.js'), { measure, FORMS } = await import('/js/folk/measure.js'), { HAIR_NAMES, COVER } = await import('/js/folk/hair.js');
  M.initModels(await (await fetch('/api/registry')).json()); const make = (a) => new M.HumanModel(JSON.parse(JSON.stringify(a))), P = D.people, near = (a, c, e) => Math.abs(a - c) <= e;
  const verts = (m) => m.body.geometry.attributes.position.count, finite = (m) => { const a = m.body.geometry.attributes.position.array; for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) return false; return true; };

  // ---------------------------------------------------------------- the genes
  const F = P.find((q) => q.sex === 'f' && q.age >= 20), G = P.find((q) => q.sex === 'm' && q.age >= 20), bad = [], small = [];
  const BODY = { shoulders: ['chestW', 1], waist: ['waistW', -1], hips: ['hipsW', 1], thighs: ['legW', 1], neck: ['neckH', 1], leg_ratio: ['thighLen', 1], face_w: ['headW', 1], jaw: ['chinW', 1], cheek: ['cheekW', 1], chin: ['chinZ', 1], bust: ['bust', 1, 'f'] };
  for (const A of [F, G]) for (const form of FORMS) for (const [g, [k, d, only]] of Object.entries(BODY)) {
    if (only && only !== A.sex) continue; const v = [-1, -0.5, 0, 0.5, 1].map((x) => measure({ ...A, age: 28, form, fat: 0.26, build: 0, face: { ...A.face, hips: 0.4, waist: 0.4, thighs: 0.3, bust: 0.4, shoulders: 0, [g]: x } })[k]), dif = v.slice(1).map((x, i) => (x - v[i]) * d);
    if (dif.some((x) => x < -1e-6) || (v[4] - v[0]) * d <= 0) bad.push(`${A.sex} ${form} ${g}: ${v.map((x) => x.toFixed(2))}`); else if (Math.abs(v[4] - v[0]) < 0.1) small.push(`${form} ${g}`);
  }
  for (const A of [F, G]) for (const [g, d] of [['fat', 1], ['build', 1]]) { const v = (g === 'fat' ? [0.1, 0.2, 0.3, 0.42] : [-1, 0, 1]).map((x) => { const B = measure({ ...A, age: 28, [g]: x }); return B.chestW + B.armW; }); if (v.some((x, i) => i && x <= v[i - 1])) bad.push(`${A.sex} ${g}: ${v}`); void d; }
  ok(!bad.length, 'every gene of the figure moves the measure it is named for, one way, in every form' + (bad.length ? ': ' + bad.slice(0, 4).join('; ') : '')); ok(!small.length, 'and by enough to be seen' + (small.length ? ': ' + small.slice(0, 5).join('; ') : ''));
  const FACE = { eye_size: ['H', 1], eye_round: ['iw', 1], eye_gap: ['gap', 1], eye_tilt: ['slant', 1], lash: ['th', 1], brow: ['bh', 1], brow_arch: ['arch', 1], mouth_w: ['mk', 1], lips: ['full', 1], chin: ['my', 1], forehead: ['bot', 1] }, fb = [];
  for (const [g, [k, d]] of Object.entries(FACE)) { const v = [-1, 0, 1].map((x) => { const m = make({ ...F, face: { ...F.face, [g]: x } }), r = m.face[k]; m.dispose(); return r; }); if ((v[1] - v[0]) * d < -1e-6 || (v[2] - v[1]) * d < -1e-6 || (v[2] - v[0]) * d <= 0) fb.push(`${g} -> ${k}: ${v}`); }
  ok(!fb.length, 'and so does every gene of the face' + (fb.length ? ': ' + fb.join('; ') : ''));
  const forms = FORMS.map((f) => measure({ ...F, age: 28, form: f, fat: 0.26, build: 0 })), I = (f) => forms[FORMS.indexOf(f)];
  ok(I('sturdy').chestW > I('classic').chestW && I('classic').armW > I('slim').armW && I('thin_skin').hipsW / I('thin_skin').waistW > I('slim').hipsW / I('slim').waistW && I('skinny').legW < I('slim').legW, 'the forms are what they are called');

  // ---------------------------------------------------------------- everybody, in everything
  let n = 0, most = 0, ms = 0, full = 0; const broken = [];
  const build = (a, what) => { const t = performance.now(); let m = null; try { m = make(a); n++; ms += performance.now() - t; most = Math.max(most, verts(m)); full += m.C && m.C.full ? 1 : 0; if (!finite(m)) broken.push(what + ': not finite'); if (m.modelFail || !m.body) broken.push(what + ': no body'); } catch (e) { broken.push(what + ': ' + String(e).slice(0, 120)); } return m; };
  for (const a of P) { const m = build(a, `${a.cu} ${a.sex} ${a.age}`); if (m) m.dispose(); }
  ok(!broken.length && n === P.length, `people of every people, of every age, can be made (${n}, ${(ms / n).toFixed(1)} ms and at most ${most} corners each)` + (broken.length ? ': ' + broken.slice(0, 4).join('; ') : ''));
  // (made a piece at a time, as somebody is who comes into view while one walks along: entities.js _piece)
  const odd = [], alike = (x, y) => { if (x.length !== y.length) return false; for (let i = 0; i < x.length; i++) if (x[i] !== y[i]) return false; return true; }, px = (m) => m.skin.canvas.getContext('2d').getImageData(0, 0, m.skin.canvas.width, m.skin.canvas.height).data; let pieces = 0, longest = 0;
  for (const a of P) {
    const w = make(a), q = M.HumanModel.begin(JSON.parse(JSON.stringify(a))), who = `${a.cu} ${a.sex} ${a.age}`; if (!q) { odd.push(who + ': in one go only'); continue; } for (let r = null; !r || !r.done;) { const t = performance.now(); r = q.gen.next(); longest = Math.max(longest, performance.now() - t); pieces++; }
    const A = w.body.geometry, B = q.model.body.geometry; for (const k in A.attributes) if (!B.attributes[k] || !alike(A.attributes[k].array, B.attributes[k].array)) odd.push(`${who}: ${k}`); if (!alike(A.index.array, B.index.array)) odd.push(who + ': index'); if (!alike(px(w), px(q.model))) odd.push(who + ': painted otherwise'); if (!alike(w.face.img.data, q.model.face.img.data)) odd.push(who + ': another face');
    if (w.skirts.length !== q.model.skirts.length || w.skeleton.bones.length !== q.model.skeleton.bones.length) odd.push(who + ': hung otherwise'); w.dispose(); q.model.dispose();
  }
  ok(!odd.length && pieces > P.length * 8, `a body made a piece at a time is the body made in one go, to the last corner and the last pixel (${(pieces / P.length).toFixed(0)} pieces each, the longest ${longest.toFixed(1)} ms)` + (odd.length ? ': ' + odd.slice(0, 4).join('; ') : ''));
  broken.length = 0; n = 0; ms = 0; const worn = {};
  for (const g of D.garments) for (const form of ['thin_skin', 'sturdy']) { const sex = g.g === 'm' ? 'm' : g.g === 'f' ? 'f' : form === 'sturdy' ? 'm' : 'f', a = { ...(sex === 'f' ? F : G), cu: g.folk, form, age: 30, outfit: { ...g.with, [g.inst.slot]: g.inst } }, bare = { ...a, outfit: { ...g.with } }; delete bare.outfit[g.inst.slot]; const m = build(a, g.key + ' on ' + form), q = m && make(bare); if (m && (g.inst.slot === 'hat' ? !m.C.info.hat : verts(m) + (m.skirts || []).length * 100 <= verts(q) + (q.skirts || []).length * 100 && g.inst.slot !== 'feet_inner' && !m.C.info.masked)) worn[g.key] = 1; /* (a hat takes some of the hair away) */ if (m) m.dispose(); if (q) q.dispose(); }
  ok(!broken.length && !Object.keys(worn).length, `every garment a people makes can be worn, on a slight body and a stout one, and there is something of it to see (${D.garments.length})` + (broken.length ? ': ' + broken.slice(0, 4).join('; ') : '') + (Object.keys(worn).length ? '; nothing to see: ' + Object.keys(worn) : ''));
  ok(full <= 3, `and there is room for it all on the sheet it is painted on (${full} times not)`);
  broken.length = 0; for (const s of HAIR_NAMES) for (const hat of [null, 'straw', 'helmet', 'hood', 'circlet']) { const m = build({ ...(s === 'receding' ? G : F), hairstyle: { style: s, facial: 'none' }, outfit: { ...F.outfit, ...(hat ? { hat: { k: 'cloth:x', slot: 'hat', q: 1, col: '#aa8844', col2: '#222222', pat: 'solid', seed: 3, shape: { kind: 'hat', style: hat } } } : { hat: undefined }) } }, s + ' under ' + hat); if (m) m.dispose(); }
  ok(!broken.length && HAIR_NAMES.length > 50, `every head of hair can be made, under every kind of hat (${HAIR_NAMES.length})` + (broken.length ? ': ' + broken.slice(0, 4).join('; ') : '')); void COVER;

  // ---------------------------------------------------------------- what is under it: the plain layer, and the female form
  // Men and children are still in their smallclothes whatever their age. An adult woman painted as herself is the exception:
  // her anatomy is the point, so the plain layer does not go over it. The sites are face-local texels (faceIter's fx/fy) on
  // the trunk's front and back faces, read off the real atlas the real build painted.
  const skinless = []; for (const age of [6, 15, 30, 70]) for (const sex of ['f', 'm']) {
    const m = make({ ...(sex === 'f' ? F : G), age, outfit: {}, layers: null }), C = m.C, L = C.L.body, U = 2, d = m.skin.canvas.getContext('2d').getImageData(0, 0, 256, 256).data, tone = C.sk, AT = 256, far = (x, y) => { const i = ((L.base[1] + 4) * U + y) * AT * 4 + ((L.base[0] + 4) * U + x) * 4; return Math.abs(d[i] - tone[0]) + Math.abs(d[i + 1] - tone[1]) + Math.abs(d[i + 2] - tone[2]) > 40; };
    const leg = C.L.rleg, lf = (x, y) => { const i = ((leg.base[1] + 4) * U + y) * AT * 4 + ((leg.base[0] + 4) * U + x) * 4; return Math.abs(d[i] - tone[0]) + Math.abs(d[i + 1] - tone[1]) + Math.abs(d[i + 2] - tone[2]) > 40; };
    let hip = 0, chest = 0; for (let x = 3; x < 13; x++) { hip += far(x, 21) && far(x, 22); chest += far(x, 7) && far(x, 8); } if (!(sex === 'f' && age >= 18) && (hip < 9 || ((sex === 'f' || age < 13) && chest < 9))) skinless.push(`${sex} ${age}: hips ${hip}, chest ${chest}`); void lf; m.dispose();
  }
  ok(!skinless.length, 'whoever has nothing on is still in their smallclothes, whatever their age (an adult woman painted as herself is the exception)' + (skinless.length ? ': ' + skinless.join('; ') : ''));
  // the female form, on the real pipeline: one person, painted as a woman and as a man and as a child - the same seed, the
  // same tone, the same genes, only the sex and age as the measure reads them. Sites are face-local texels (faceIter's
  // fx/fy) on the trunk's front and back faces, read off the atlas the real build painted: front [u+4, v+4], back [u+16, v+4].
  const pxOf = (m, face, x, y) => { const C = m.C, L = C.L.body, U = 2, F = face === 'front' ? [L.base[0] + 4, L.base[1] + 4] : [L.base[0] + 16, L.base[1] + 4], d = m.skin.canvas.getContext('2d').getImageData(0, 0, 256, 256).data, i = ((F[1] * U + y) * 256 + F[0] * U + x) * 4; return [d[i], d[i + 1], d[i + 2]]; };
  const dsum = (a, b) => Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2]);
  const lumOf = (c) => c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11;
  const aF = make({ ...F, age: 30, outfit: {}, layers: null }), aM = make({ ...F, sex: 'm', age: 30, outfit: {}, layers: null }), aKid = make({ ...F, age: 9, outfit: {}, layers: null }), aKidM = make({ ...F, sex: 'm', age: 9, outfit: {}, layers: null });
  const at = (m, face, x, y) => pxOf(m, face, x, y);
  const sites = { nippleL: ['front', 4, 6], nippleR: ['front', 11, 6], moundL: ['front', 4, 4], moundR: ['front', 11, 4], sternum: ['front', 7, 7], vulva: ['front', 7, 21], mons: ['front', 7, 19], cheekL: ['back', 3, 17], cheekR: ['back', 12, 17], cleft: ['back', 7, 15], anus: ['back', 7, 22], plain: ['front', 1, 1] };
  const nums = {}; for (const [nm, [f, x, y]] of Object.entries(sites)) nums[nm] = { f_vs_m: dsum(at(aF, f, x, y), at(aM, f, x, y)), child_vs_m: dsum(at(aKid, f, x, y), at(aKidM, f, x, y)), lum_f: lumOf(at(aF, f, x, y)), lum_m: lumOf(at(aM, f, x, y)) };
  console.log('  anatomy sites: ' + JSON.stringify(nums));
  const bad2 = [];
  for (const nm of ['nippleL', 'nippleR']) if (nums[nm].f_vs_m < 25) bad2.push(`${nm}: not distinct from the man (${nums[nm].f_vs_m})`);
  if (nums.sternum.f_vs_m > 6) bad2.push(`between the breasts: not plain (${nums.sternum.f_vs_m})`);
  if (!(nums.moundL.lum_f > nums.moundL.lum_m) || !(nums.moundR.lum_f > nums.moundR.lum_m)) bad2.push('the mounds do not read as light');
  if (nums.vulva.f_vs_m < 100) bad2.push(`the vulva does not show (${nums.vulva.f_vs_m})`);
  if (nums.anus.f_vs_m < 100) bad2.push(`the anus does not show (${nums.anus.f_vs_m})`);
  if (!(nums.anus.lum_f < nums.cleft.lum_f)) bad2.push('the anus is not darker than the cleft');
  if (nums.cleft.f_vs_m < 1 || nums.cleft.f_vs_m > 20) bad2.push(`the cleft is not a whisper (${nums.cleft.f_vs_m})`);
  for (const nm of ['cheekL', 'cheekR']) if (nums[nm].f_vs_m > 6) bad2.push(`${nm}: shaded (should be plain, ${nums[nm].f_vs_m})`);
  if (nums.plain.f_vs_m > 6) bad2.push(`the plain corner is not plain (${nums.plain.f_vs_m})`);
  for (const nm of ['nippleL', 'vulva', 'anus']) if (nums[nm].child_vs_m > 6) bad2.push(`a child is not the plain mannequin at the ${nm} (${nums[nm].child_vs_m})`);
  for (const m of [aF, aM, aKid, aKidM]) m.dispose();
  ok(!bad2.length, 'the adult woman is painted as herself: two nipples centred on their mounds, the vulva at the belly floor, the anus at the foot of a whisper of a cleft, the man and the child plain' + (bad2.length ? ': ' + bad2.join('; ') : ''));

  // ---------------------------------------------------------------- layer by layer; a skin file
  const hat = { k: 'cloth:x', slot: 'hat', q: 1, col: '#aa8844', col2: '#222222', pat: 'solid', seed: 3, shape: { kind: 'hat', style: 'beanie' } }, dressed = { ...F, hairstyle: { style: 'high_ponytail', facial: 'none' }, outfit: { ...F.outfit, hat } };
  const a0 = make(dressed), a1 = make({ ...dressed, layers: { hat: false } }), a2 = make({ ...dressed, outfit: { ...F.outfit, hat: undefined } }); ok(verts(a1) === verts(a2) && a1.C.hr.cover === 0 && a0.C.hr.cover > 0, 'a hat taken off, and the whole head of hair is there');
  const kidOf = (l) => make({ ...F, age: 9, form: 'slim', layers: l }), k0 = kidOf(null), k1 = kidOf({ top: false, bottom: false, shoes: false }), w1 = make({ ...F, layers: { top: false } }), w0 = make({ ...F, layers: null }); ok(verts(k0) === verts(k1) && verts(w1) !== verts(w0), "an adult can be looked at without the top; a child's clothes stay on"); for (const m of [a0, a1, a2, k0, k1, w0, w1]) m.dispose();
  const wait = (id) => new Promise((r) => { if (S.skinFile(id, () => r(S.skinFile(id)))) r(S.skinFile(id)); setTimeout(() => r(null), 5000); }), A = await wait(D.skins[0]), B = await wait(D.skins[1]), O = await wait(D.skins[2]), N = await wait(D.skins[3]);
  ok(A && B && O && A.slim && !B.slim && !O.slim && !N, 'a skin file is known by its arms, the old half sheet too, and what is none is none'); ok(A && near(A.tone[0], 246, 14) && near(A.tone[2], 184, 16) && A.eye && A.eye[1] > A.eye[0] && A.own && !B.own && B.hat, 'its skin, its eyes, its hair and its hat are told apart');
  const suit = (f, l, o) => make({ ...F, skinfile: f, layers: l || null, outfit: o || F.outfit }), sA = suit(D.skins[0]), s2 = suit(D.skins[0], { jacket: false, sleeves: false, legs: false }), s3 = suit(D.skins[0], { top: false, bottom: false, shoes: false }), s4 = suit(D.skins[0], null, {});
  ok(sA.B.form === 'thin_skin' || ['slim', 'skinny'].includes(sA.B.form), 'narrow arms go on a body with narrow arms'); ok(verts(sA) > verts(s2) && verts(s2) > verts(s3) && verts(s3) === verts(s4), 'what it wears comes off in layers, and is off when the outfit is'); for (const m of [sA, s2, s3, s4]) m.dispose();

  // ---------------------------------------------------------------- where they are hit, where they look, how low they go
  const miss = []; let shots = 0;
  for (const a of P.filter((q) => q.age >= 12).slice(0, 26)) { const m = make(a), f = m.face, s = m.dims.s; m.group.position.set(0, 0, 0); m.group.updateMatrixWorld(true); const h = m.j.head;
    for (const side of [-1, 1]) { const px = side * (f.gap + f.W / 2) / 8, py = 8 - (f.T + f.bot) / 2 / 8, at = h.localToWorld(new THREE.Vector3(px, py, -4.2)), from = h.localToWorld(new THREE.Vector3(px, py, -60)), q = m.partAt(from, at.clone().sub(from).normalize()); shots++; const x = q ? Math.abs(2 * q.u - 1) : 9; if (!q || q.part !== 'head' || q.face !== 0 || x < 0.14 || x > 0.74 || q.v < 0.5 || q.v > 0.73) miss.push(`${a.cu} ${a.sex}: ${JSON.stringify(q)}`); else { const r = f.fromPlace(q.u, q.v); if (!near(Math.abs(2 * r[0] - 1) * 32, f.gap + f.W / 2, 1.5) || !near(r[1] * 64, (f.T + f.bot) / 2, 1.5)) miss.push(`${a.cu}: and back ${r}`); } }
    const top = h.localToWorld(new THREE.Vector3(1.5, 6.6, -60)), q = m.partAt(top, h.localToWorld(new THREE.Vector3(1.5, 6.6, -4)).sub(top).normalize()); if (!q || q.v >= 0.5) miss.push(`${a.cu}: the brow is an eye ${JSON.stringify(q)}`); m.dispose(); void s; }
  ok(!miss.length, `a shot at the eye that is seen is a shot in the eye, wherever the genes put it, and the mark of it is there (${shots})` + (miss.length ? ': ' + miss.slice(0, 3).join('; ') : ''));
  const off = []; for (const a of [F, G]) for (const [x, y] of [[0, 0], [0.5, 0.1], [-0.6, -0.1], [0.9, 0.2]]) {
    const m = make(a), T = new THREE.Vector3(Math.sin(x) * -4, m.dims.eye + Math.sin(y) * 4, -Math.cos(x) * 4); const st = { anim: 'idle', yaw: 0, look: [T.x, T.y, T.z], speed: 0, expr: ['neutral', 0] }; let best = 9; for (let i = 0; i < 120; i++) { m.update(1 / 30, st, { dist: 3, worldPos: new THREE.Vector3() }); if (i > 60) { m.group.updateMatrixWorld(true); const s = m.sight(); best = Math.min(best, Math.abs(((s.yaw - Math.atan2(-(T.x - s.at.x), -(T.z - s.at.z)) + Math.PI * 3) % (Math.PI * 2)) - Math.PI)); } } off.push(best); m.dispose(); }
  ok(off.every((v) => v < 0.06), 'their eyes are on what they look at, to the side as well (off by ' + off.map((v) => (v * 57.3).toFixed(1)).join(', ') + ' degrees)');
  const high = (st, secs) => { const m = make({ ...F, h: 1.68 }); for (let i = 0; i < secs * 30; i++) m.update(1 / 30, st, { dist: 3, worldPos: new THREE.Vector3(0, 0, i * -0.02) }); m.group.updateMatrixWorld(true); m.skeleton.update(); const g = m.body.geometry, pos = g.attributes.position, v = new THREE.Vector3(); let hi = -9, lo = 9; for (let i = 0; i < pos.count; i += 3) { v.fromBufferAttribute(pos, i); m.body.applyBoneTransform(i, v); v.applyMatrix4(m.body.matrixWorld); hi = Math.max(hi, v.y); lo = Math.min(lo, v.y); } m.dispose(); return [lo, hi]; };
  const cr = high({ anim: 'walk', speed: 0.7, crawl: 1, yaw: 0, expr: ['neutral', 0] }, 2.5), up = high({ anim: 'idle', speed: 0, yaw: 0, expr: ['neutral', 0] }, 1); ok(cr[1] < 1.02 && cr[0] > -0.12 && up[1] > 1.55 && up[1] < 2.05, `on hands and knees they fit under one block (${cr.map((v) => v.toFixed(2))}), and standing they are as tall as they are (${up.map((v) => v.toFixed(2))})`);
  return R;
}, data);
for (const [v, t] of out) console.log((v === null ? '     ' : v ? 'ok   ' : 'FAIL ') + t); console.log((errs.length ? 'FAIL ' : 'ok   ') + 'no errors in the browser' + (errs.length ? ': ' + [...new Set(errs)].slice(0, 3).join(' | ') : ''));
await b.close(); process.exit(out.some((r) => r[0] === false) || errs.length ? 1 : 0);
