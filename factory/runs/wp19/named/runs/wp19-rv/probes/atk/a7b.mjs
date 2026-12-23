const [, , R] = process.argv;
const P = await import(R + '/js/hollow/poses.js'), S = await import(R + '/js/hollow/standins.js'); await import(R + '/js/hollow/pose_lung.js');
for (const B of [S.standinB(0), { legLen: 12, thighLen: 6, shinLen: 6, legD: 4 }]) for (const pass of [false, true]) {
  const mo = { B, s: 1.65 / 32, t: 0, dims: { H: 1.65, s: 1.65 / 32, legLen: 12 * 1.65 / 32 }, app: { seed: 7 } };
  const o = P.holdPose(mo, { chestX: 0, headX: 0 }, { expr: ['scared', 0.9] }, { k: 'lung', m: 'panic', sg: 0.8 }, 1 / 60, pass ? P.poseOut() : undefined);
  console.log(Object.keys(B).length, pass, 'broken:', mo.poseBroken, 'expr:', JSON.stringify(o.expr));
}
