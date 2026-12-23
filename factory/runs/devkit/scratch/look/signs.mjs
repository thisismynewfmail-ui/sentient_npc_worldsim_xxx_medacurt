const CFG = /*CFG*/{};
class Ctx2D { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new Ctx2D(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import('three');
const P = await import('./person.mjs');
const PO = await import('./hollow/poses.mjs');
const SI = await import('./hollow/standins.mjs');
const woman = { sex: 'f', age: 28, h: 1.67, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bald' }, face: {}, outfit: {}, seed: 909, form: 'slim' };
let SET = {};
PO.registerPose('probe', { breath: false, head: 0, pose(p, o, C) { PO.stand(p); PO.arms(p, 0); p.elL = 0; p.elR = 0; p.knL = 0; p.knR = 0; p.hipLZ = 0; p.hipRZ = 0; p.chestX = 0; for (const k in SET) if (k.startsWith('o.')) o[k.slice(2)] = SET[k]; else p[k] = SET[k]; } });
PO.registerPose('probelie', { breath: false, head: 0, lying: true, pose(p, o, C) { PO.lieBack(p, o); p.chestX = 0; for (const k in SET) p[k] = SET[k]; } });
const pts = { headTop: ['head', 0, 8, 0], face: ['head', 0, 4, -4], neck: ['neck', 0, 0, 0], elbowL: ['elbowL', 0, 0, 0], elbowR: ['elbowR', 0, 0, 0], gripL: ['gripL', 0, 0, 0], gripR: ['gripR', 0, 0, 0], shoulderL: ['shoulderL', 0, 0, 0], kneeL: ['kneeL', 0, 0, 0], ankleL: ['ankleL', 0, 0, 0], toeL: ['ankleL', 0, -1.5, -4], hipL: ['hipL', 0, 0, 0] };
const at = (set, k = 'probe') => { SET = set; const m = new P.HumanModel(woman); for (let i = 0; i < 160; i++) { m.update(1 / 30, { anim: 'idle', pose: 'hold', hold: { k, m: 'zzz' } }, {}); m.holdPlace({ k, m: 'zzz' }, 1 / 30); }
  m.group.updateMatrixWorld(true); const r = {}; for (const n in pts) { const [j, x, y, z] = pts[n]; const v = m.j[j].localToWorld(new THREE.Vector3(x, y, z)); r[n] = [v.x, v.y, v.z]; } return r; };
const rel = at({});
const say = (d) => { const o = []; if (Math.abs(d[0]) > 0.02) o.push(d[0] > 0 ? 'to her RIGHT ' + d[0].toFixed(2) : 'to her LEFT ' + (-d[0]).toFixed(2)); if (Math.abs(d[1]) > 0.02) o.push(d[1] > 0 ? 'UP ' + d[1].toFixed(2) : 'DOWN ' + (-d[1]).toFixed(2)); if (Math.abs(d[2]) > 0.02) o.push(d[2] < 0 ? 'FORWARD ' + (-d[2]).toFixed(2) : 'BACK ' + d[2].toFixed(2)); return o.join(', ') || '-'; };
const tests = [['shLX', 'gripL'], ['shRX', 'gripR'], ['shLZ', 'gripL'], ['shRZ', 'gripR'], ['elL', 'gripL'], ['hipLX', 'kneeL'], ['knL', 'ankleL', { hipLX: 1.5 }], ['knL', 'ankleL'], ['anL', 'toeL'], ['hipLZ', 'ankleL'], ['spineX', 'headTop'], ['chestX', 'headTop'], ['o.lean', 'headTop'],
  ['chestY', 'shoulderL'], ['chestZ', 'headTop'], ['spineZ', 'headTop'], ['pelvisY', 'hipL'], ['pelvisZ', 'headTop'], ['headX', 'face'], ['headY', 'face'], ['headZ', 'headTop'], ['neckX', 'face']];
const out = [];
for (const [k, pt, extra] of tests) { const a = at(Object.assign({}, extra)), b = at(Object.assign({}, extra, { [k]: 0.5 })); out.push([k + ' +0.5' + (extra ? ' with ' + JSON.stringify(extra) : ''), pt, say(b[pt].map((v, i) => v - a[pt][i]))]); }
// shLY / shRY with the elbow bent 1.4
for (const [k, pt, e] of [['shLY', 'gripL', { elL: 1.4 }], ['shRY', 'gripR', { elR: 1.4 }]]) { const a = at(e), b = at(Object.assign({}, e, { [k]: 0.5 })); out.push([k + ' +0.5 with the elbow bent 1.4', pt, say(b[pt].map((v, i) => v - a[pt][i]))]); }
// lying: headX, neckX
{ const a = at({}, 'probelie'); for (const k of ['headX', 'neckX', 'headY']) { const b = at({ [k]: 0.5 }, 'probelie'); out.push(['lying: ' + k + ' +0.5', 'face', b.face.map((v, i) => +(v - a.face[i]).toFixed(3)).join(' ')]); } out.push(['lying: the head from the pivot, z', 'headTop', a.headTop.map((v) => +v.toFixed(2)).join(' ')]); out.push(['lying: feet', 'toeL', a.toeL.map((v) => +v.toFixed(2)).join(' ')]); }
// a speed that reads the model
PO.registerPose('pacem', { pose(p, o, C) { PO.walkLegs(p, C.m, 0.3); PO.arms(p, 0.08); o.follow = true; }, speed: (h, m) => 0.6 + m.s * 0 });
PO.registerPose('pacex', { pose(p, o, C) { PO.walkLegs(p, C.m, 0.3); PO.arms(p, 0.08); o.follow = true; }, speed: 0.6 });
const live = (hold) => { const m = new P.HumanModel(woman); const a = m.phase; for (let i = 0; i < 30; i++) m.update(1 / 30, { anim: 'idle', pose: 'hold', hold }, {}); return +(m.phase - a).toFixed(3); };
const crowd = (hold) => { const F = new SI.Figure(); F.reset(SI.parseLook(null, 'x'), 0); F.stepDt = 1 / 30; const H = Object.assign({ sg: 0, sa: 0, ey: NaN, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 }, hold); for (let i = 0; i < 30; i++) F.poseStep(H); return +F.M.phase.toFixed(3); };
out.push(['speed (hold, m) reading m: phase after 1 s, live / crowd', '', live({ k: 'pacem', m: 'walk' }) + ' / ' + crowd({ k: 'pacem', m: 'walk' })]);
out.push(['speed 0.6 with hold.sp 1.5: live / crowd', '', live({ k: 'pacex', m: 'walk', sp: 1.5 }) + ' / ' + crowd({ k: 'pacex', m: 'walk', sp: 1.5 })]);
// arm reach and shoulder heights
const M = {};
for (const h of [1.5, 1.6, 1.67, 1.75, 1.86, 1.92]) { const m = new P.HumanModel(Object.assign({}, woman, { h })), B = m.B, s = m.s; M[h] = { S: +s.toFixed(4), reach: +((B.upperArm - 1.5 + Math.hypot(B.lowerArm - 1.3, 0.3)) * s).toFixed(3), shoulderSeat: +((0.04 / s + B.legD * 0.3 + B.hipsH + B.waistH + B.chestH - 1.5) * s).toFixed(3), shoulderStand: +((B.legLen + B.hipsH + B.waistH + B.chestH - 1.5) * s).toFixed(3), shoulderX: +((B.chestW + B.armW) / 2 * s).toFixed(3), leg: +(B.legLen * s).toFixed(3), thigh: +(B.thighLen * s).toFixed(3), headTopSeat: +((0.04 / s + B.legD * 0.3 + 12 + 8) * s).toFixed(3), eye: +((B.legLen + 12 + 4.2) * s).toFixed(3) }; }
out.push(['measures', '', JSON.stringify(M)]);
console.log(JSON.stringify(out));
