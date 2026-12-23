// F1 attacked with real outfits: server look == browser look; in the GPU buffers of the crowd every garment box is the garment's
// one drawn colour, >= 96 from her skin; the torso, waist, hips, upper legs never skin; which boxes are bare and why.
const [, , R, three, data] = process.argv;
const fs = await import('node:fs');
const S = await import(R + '/js/hollow/standins.js');
const D = JSON.parse(fs.readFileSync(data, 'utf8'));
const reg = { clothes: D.clothes };
const mat = {}; let mismatch = 0, ex = null;
const crowd = new S.Crowd(new (await import(three)).MeshBasicMaterial(), 4);
const b = crowd.alloc();
const dist = (a, c) => Math.abs(((a >> 16) & 255) - ((c >> 16) & 255)) + Math.abs(((a >> 8) & 255) - ((c >> 8) & 255)) + Math.abs((a & 255) - (c & 255));
const col = (arr, k) => (Math.round(arr[k * 3] * 255) << 16) | (Math.round(arr[k * 3 + 1] * 255) << 8) | Math.round(arr[k * 3 + 2] * 255);
const names = ['head', 'cap', 'hair', 'torso', 'waist', 'hips', 'upperArmL', 'upperArmR', 'foreL', 'foreR', 'thighL', 'thighR', 'shinL', 'shinR', 'shoeL', 'shoeR', 'crown'];
let n = 0, minD = 1e9, closest = null, covered = 0; const bare = {}, viol = [], sk = { shoesNearSkin: 0 };
const check = (L, tag, app) => {
  n++;
  crowd.setLook(b, L, false, 0);
  const c0 = (i) => col(crowd.c0.array, b * S.BOXES + i), c1 = (i) => col(crowd.c1.array, b * S.BOXES + i);
  const top = c0(3), bot = c0(5);
  for (const i of [3, 4, 5, 10, 11]) for (const c of [c0(i), c1(i)]) if (c === L.skin || dist(c, L.skin) < 96) viol.push([tag, names[i], c.toString(16), L.str]);
  if (c0(4) !== top || c0(10) !== bot || c0(11) !== bot) viol.push([tag, 'not one colour', L.str]);
  // the limbs: each is the garment's drawn colour, or exactly the skin where the look's own table leaves it bare
  const arms = L.sl, legs = L.bk;
  const want = (i, garment, isBare) => { const x = c0(i), y = c1(i); const ok = isBare ? x === L.skin && y === L.skin : x === garment && y === garment; if (!ok) viol.push([tag, names[i], x.toString(16) + '/' + y.toString(16), L.str]); if (isBare) bare[names[i]] = (bare[names[i]] || 0) + 1; else covered++; };
  if (arms === 1) { if (c0(6) !== top || c1(6) !== L.skin) viol.push([tag, 'short sleeve', L.str]); } else { want(6, top, arms === 0); want(7, top, arms === 0); }
  want(8, top, arms !== 2); want(9, top, arms !== 2);
  want(12, bot, legs === 1); want(13, bot, legs === 1);
  for (const c of [top, bot]) { const d = dist(c, L.skin); if (d < minD) { minD = d; closest = L.str; } }
  if (dist(L.shoe, L.skin) < 96) sk.shoesNearSkin++;
};
const kinds = {};
for (const p of D.people) {
  const L = S.lookOfApp(p.app, reg);
  if (L.str !== p.look) { mismatch++; if (!ex) ex = [p.look, L.str, p.set, JSON.stringify(p.app.outfit).slice(0, 300)]; }
  check(L, p.set, p.app);
  const o = p.app.outfit || {}, key = ['jacket', 'outer_top', 'outer_bottom', 'inner_top', 'inner_bottom'].filter((s) => o[s]).join('+');
  kinds[key] = (kinds[key] || 0) + 1;
}
console.log('real outfits ' + n + ', server look == browser look: ' + (n - mismatch) + (ex ? ' first mismatch ' + JSON.stringify(ex) : ''));
console.log('outfit layers ' + JSON.stringify(kinds));
console.log('violations ' + viol.length + ' ' + JSON.stringify(viol.slice(0, 5)) + ', closest garment to skin ' + minD + ' (' + closest + '), limb boxes covered ' + covered + ', bare by the table ' + JSON.stringify(bare) + ', shoes near skin ' + sk.shoesNearSkin);
// default looks (what every stand-in wears while tiles carry no lk) and junk strings
viol.length = 0; const n0 = n; const seen = new Set();
for (let i = 0; i < 3000; i++) { const L = S.parseLook(i % 3 ? null : 'a:zz:' + i, 'k' + i); seen.add([L.skin, L.hair, L.hl, L.top, L.sl, L.bot, L.bk, L.shoe, L.h, L.b].join()); check(L, 'default', null); }
console.log('default/junk looks ' + (n - n0) + ': violations ' + viol.length + ', distinct looks ' + seen.size + ' -> ' + [...seen][0]);
// random look strings over the whole grammar: every top/bottom near every skin
viol.length = 0; const n1 = n; let rnd = 5; const r = () => (rnd = (rnd * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
const hx = (v) => ('00000' + v.toString(16)).slice(-6);
for (let i = 0; i < 60000; i++) { const skin = (Math.floor(r() * 256) << 16) | (Math.floor(r() * 256) << 8) | Math.floor(r() * 256), near = () => { let c = 0; for (const s of [16, 8, 0]) c |= Math.max(0, Math.min(255, ((skin >> s) & 255) + Math.round((r() - 0.5) * 80))) << s; return c; };
  check(S.parseLook(['a', hx(skin), '3a2a1a', 2, hx(near()), Math.floor(r() * 3), hx(near()), Math.floor(r() * 3), hx(near()), '165', '0', i % 99999].join(':'), 'x'), 'random', null); }
console.log('random near-skin looks ' + (n - n1) + ': violations ' + viol.length + ' ' + JSON.stringify(viol.slice(0, 3)) + ', closest ' + minD);
