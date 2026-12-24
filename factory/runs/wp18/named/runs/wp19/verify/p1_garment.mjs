// Probe 1: the garment rule beyond boxes 3-5. A look whose bottom (or top) is her own skin tone: what colours do the
// hips, thighs, shins and sleeves get?
const R = process.argv[2];
const S = await import(R + '/js/hollow/standins.js');
const hex = (n) => ('00000' + (n >>> 0).toString(16)).slice(-6);
const cd = (a, b) => Math.abs(((a >> 16) & 255) - ((b >> 16) & 255)) + Math.abs(((a >> 8) & 255) - ((b >> 8) & 255)) + Math.abs((a & 255) - (b & 255));
const NAMES = ['head', 'hairCap', 'backHair', 'chest', 'waist', 'hips', 'uArmL', 'uArmR', 'fArmL', 'fArmR', 'thighL', 'thighR', 'shinL', 'shinR', 'footL', 'footR', 'crown'];
const cases = [
  ['skin-toned long dress (bk 2), long sleeves', 'a:c9a27e:3a2a1a:2:c8a07c:2:c8a07c:2:2a2420:165:0:9'],
  ['skin-toned trousers (bk 0)', 'a:e2b896:3a2a1a:2:304050:2:e0b694:0:2a2420:165:0:9'],
  ['skin-toned long-sleeved top', 'a:8d5a3c:1a1a1a:2:8f5c3e:2:20202a:2:2a2420:170:0:12'],
];
for (const [what, str] of cases) {
  const L = S.parseLook(str, 'x');
  const c = S.boxColours(L, false);
  const row = {};
  for (let i = 0; i < 16; i++) row[NAMES[i]] = hex(c[i * 4]) + (c[i * 4 + 1] !== c[i * 4] ? '/' + hex(c[i * 4 + 1]) : '') + ' d=' + cd(c[i * 4], L.skin);
  console.log(JSON.stringify({ what, skin: hex(L.skin), top: hex(L.top), bot: hex(L.bot), boxes: row }, null, 1));
}
