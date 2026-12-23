// Probe 5: a registered pose that writes finite values and then throws: is she left "standing still"?
const R = process.argv[2];
const PO = await import(R + '/js/hollow/poses.js');
PO.registerPose('zz_bend_throw', { pose(p, o, C) { p.spineX = -1.2; p.chestX = -0.4; p.headX = 0.9; p.headY = 1.0; p.neckX = 0.5; o.lie = 1; throw new Error('late'); } });
PO.registerPose('zz_bend_nan', { pose(p, o, C) { p.spineX = -1.2; p.chestX = -0.4; p.headX = 0.9; o.hipsY = NaN; } });
const B = { legLen: 12, legD: 4.2, thighLen: 6, shinLen: 6, hipsD: 4.3, hipsZ: 0.2 };
for (const k of ['zz_bend_throw', 'zz_bend_nan']) {
  const m = { B, s: 0.052, t: 1 };
  const p = { chestX: 0.01, spineX: 0, spineZ: 0, chestY: 0, chestZ: 0, shLX: 0.03, shLZ: -0.08, shRX: 0.03, shRZ: 0.08, elL: 0.22, elR: 0.22, hipLX: 0, hipRX: 0,
    knL: 0, knR: 0, anL: 0, anR: 0, hipLZ: 0, hipRZ: 0, headZ: 0, pelvisY: 0, pelvisZ: 0 };
  const o = PO.holdPose(m, p, null, { k, m: 'endure' }, 1 / 30);
  console.log(k, JSON.stringify({ spineX: p.spineX, chestX: p.chestX, sumBend: +(p.spineX + p.chestX + o.lean).toFixed(3), headX: p.headX, headY: p.headY, neckX: p.neckX, lie: o.lie, follow: o.follow }));
}
