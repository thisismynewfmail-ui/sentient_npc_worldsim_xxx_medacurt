import fs from 'fs';
// the real poses.js context: C.m is the figure's model (poses.js: "C.m = m"); call the module's pose() with the model and each mode
const src = fs.readFileSync(process.argv[2] + '/web/js/hollow/pose_somnarium.js', 'utf8').replace(/import \{[^}]*\} from '.\/poses.js';/, `
const TAU = Math.PI * 2; const lieBack = (p, o) => { o.lie = 1; p.headY = 0; p.neckX = 0; }; const kickEnv = () => 0; const flinch = () => {};
let DEF; const registerPose = (n, d) => { DEF = d; };`) + '\nexport { DEF };';
const M = await import('data:text/javascript,' + encodeURIComponent(src));
for (const asModel of [true, false]) {
  console.log(asModel ? 'C.m = the model (as poses.js does)' : 'C.m = the mode name (as the module assumes)');
  for (const mode of ['doze', 'dream', 'watch', 'calm', 'drift', 'talk']) {
    const p = {}, o = { lids: 1 };
    M.DEF.pose(p, o, { m: asModel ? { t: 5 } : mode, hold: { m: mode }, md: { talk: mode === 'talk' ? 1 : 0 }, t: 5, ph: 0.7, side: 1 });
    console.log(mode.padEnd(6), JSON.stringify({ lids: o.lids, headY: +p.headY.toFixed(3), neckX: p.neckX, shLX: p.shLX, elR: p.elR }));
  }
}
