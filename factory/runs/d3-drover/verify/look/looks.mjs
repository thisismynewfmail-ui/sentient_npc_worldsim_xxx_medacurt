import { THREE, D, dev, game, demo, run, out, sit } from './_device.mjs';
sit(0, 1.67, 'slim'); dev.st = Object.assign({}, demo.st);
const snap = () => { const o = {}; const walk = (x) => { const dv = x.userData && x.userData.dv; if (dv) for (const k in dv) { const u = dv[k]; const v = u && u.isColor ? u.getHexString() : typeof u === 'number' ? +u.toFixed(3) : u && u.value !== undefined ? (u.value && u.value.isColor ? u.value.getHexString() : typeof u.value === 'number' ? +u.value.toFixed(3) : null) : null; if (v !== null && k !== 'uPh') o[(x.material.name || x.material.uuid.slice(0, 4)) + '.' + x.id + '.' + k] = v; } for (const c of x.children) walk(c); }; walk(dev.vis.grp); walk(dev.vis.att); return o; };
const cfgs = { arms: ['#ff0000', '#0000ff'], haze: [0, 1], glow: ['#ff0000', '#0000ff'], intensity: [0, 1], bright: [0, 1], pulse: [0, 2], membrane: [0, 1], memb: [0, 1], vein: ['#ff0000', '#0000ff'], sparks: [0, 1], spark: [0, 1], hazek: [0, 1], translucency: [0, 1] };
out.r = {};
game.scene.updateMatrixWorld(true);
D.U && D.U.uDaylight && (D.U.uDaylight.value = 1.0);
for (const k in cfgs) { const s = cfgs[k].map((v) => { dev.cfg = { [k]: v }; try { D._look && D._look(dev); } catch (e) {} run('walk', 0, 0, 200); return snap(); }); out.r[k] = Object.keys(s[0]).filter((q) => s[0][q] !== s[1][q]).map((q) => q.split('.').slice(1).join('.') + ':' + s[0][q] + '>' + s[1][q]).slice(0, 12); }
console.log(JSON.stringify(out));
