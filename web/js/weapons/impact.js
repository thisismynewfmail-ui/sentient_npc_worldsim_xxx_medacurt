// What a blow looks, sounds and - to you - feels like where it lands, by the kind of harm (index.js onHit).
//
//   a current     jumps from the prongs to the very spot, then runs over the body for as long as it has the muscles (the
//                 lock of reactions.js): arcs hopping along the skin from the contact outward, sparks, the body lit by it
//                 in flashes, a thread of smoke from the two small burns when it lets go
//   bullets       a light one a puff of cloth and a little blood; a heavy one more, and out of the far side what went
//                 through; pellets a scatter of small hits
//   heat          cloth and skin smoking on after, an ember where a bolt of plasma went in; corrosion fumes and drips;
//                 cold a breath of frost and chips of ice; a lash a snap and a fine spray; a board the dust out of a coat
// ... each with its own sound, a bone's crack if one goes, and the cry of whoever it was, in their own voice: a scream torn
// to pieces by the current, a yelp, the grunt of the wind going out of them, a groan through the teeth from someone who
// bears it. An open wound drips for a while.
//
// To you (felt): the view knocked the way the blow went and coming back, shaking for as long as a current runs through
// you; the edge of the screen toward whoever did it in the colour of what they did it with.
import * as THREE from 'three';
import { classOf } from './moves.js';

const rnd = (a = 0, b = 1) => a + Math.random() * (b - a);
const pickOf = (l) => l[Math.floor(Math.random() * l.length)];
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const _n = new THREE.Vector3();

// the parts beside a part, along which a current runs on
export const NEXT = { head: ['neck', 'chest'], neck: ['head', 'chest'], chest: ['neck', 'abdomen', 'l_upper_arm', 'r_upper_arm'], back: ['neck', 'buttocks', 'l_upper_arm', 'r_upper_arm'],
  abdomen: ['chest', 'pelvis'], pelvis: ['abdomen', 'l_thigh', 'r_thigh'], buttocks: ['back', 'l_thigh', 'r_thigh'] };
for (const s of ['l_', 'r_']) Object.assign(NEXT, { [s + 'hand']: [s + 'forearm'], [s + 'forearm']: [s + 'hand', s + 'upper_arm'], [s + 'upper_arm']: [s + 'forearm', 'chest'],
  [s + 'thigh']: [s + 'shin', 'pelvis'], [s + 'shin']: [s + 'thigh', s + 'foot'], [s + 'foot']: [s + 'shin'] });
const FAR = [1, 0, 3, 2];

// a place on their skin, a finger's breadth off it, in the world
function off(M, q, out, by = 0.02) {
  const p = M.skinPoint(q, out, _n);
  return p && p.addScaledVector(_n, by);
}

// something done again and again for a while (hz times a second at first, fading if `fade`)
function every(ars, dur, hz, fn, fade = true) {
  let acc = 1 / hz;
  ars._add({ t: 0, dur, update: (f, dt) => { acc += dt * (fade ? 1 - f * 0.75 : 1); while (acc >= 1 / hz) { acc -= 1 / hz; fn(f); } } });
}

// the current running over a body: from where it went in, along the limb and out over the rest of them
function crawl(ars, M, on, sev, col) {
  const dur = 0.4 + sev * 0.95, n = 2 + Math.round(sev * 2);
  for (let k = 0; k < n; k++) {
    let a = { ...on }, b = null, left = 0;
    const A = new THREE.Vector3(), B = new THREE.Vector3();
    const go = () => {
      // on from where it was, or in again at the contact
      a = b && Math.random() < 0.65 ? b : { ...on, u: clamp(on.u + rnd(-0.2, 0.2)), v: clamp(on.v + rnd(-0.2, 0.2)) };
      const part = Math.random() < 0.55 ? pickOf(NEXT[a.part] || ['chest']) : a.part;
      b = { part, f: part === a.part ? a.f : a.part === 'head' || part === 'head' ? a.f : Math.random() < 0.7 ? a.f : pickOf([0, 1, 2, 3]), u: rnd(0.1, 0.9), v: rnd(0.05, 0.95) };
      left = 1 + Math.floor(Math.random() * 3);
    };
    const at = () => { if (left-- <= 0) go(); return off(M, a, A) && off(M, b, B) ? [A, B] : null; };
    const p = at();
    if (p) ars.arc(p[0], p[1], { color: col, dur: dur * rnd(0.75, 1), n: 1, segs: 6, jag: 0.17, bead: 0.045 + sev * 0.02, glow: 0.14, follow: at });
  }
  // lit by it, in flashes
  if (M.flicker) {
    let hold = 0;
    ars._add({ t: 0, dur, dispose: () => M.flicker(0), update: (f, dt) => { hold -= dt; if (hold > 0) return; hold = rnd(0.02, 0.07); M.flicker(Math.random() < 0.55 ? rnd(0.25, 0.95) * (1 - f * 0.5) * (0.5 + sev * 0.6) : 0); } });
  }
  return dur;
}

// an ember where something hot went in: glows, cools, goes out
function ember(ars, M, on, col, size, dur) {
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: ars.glowTex, color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
  const c0 = new THREE.Color(col), c1 = new THREE.Color(0x601000);
  sp.scale.setScalar(size);
  ars._add({ obj: sp, t: 0, dur, update: (f) => { off(M, on, sp.position, 0.03); sp.material.color.copy(c0).lerp(c1, Math.min(1, f * 1.6)); sp.material.opacity = (1 - f) * (0.8 + Math.random() * 0.2); sp.scale.setScalar(size * (1 - f * 0.4)); } });
}

// ------------------------------------------------------------------------------------------------- where it lands
// ars: the Arsenal; M: their model; on: {part, f, u, v} on their skin; m: the server's word of it; d: how far away it is
export function landed(ars, M, on, m, d) {
  const cls = classOf(m.dt, m.a, m.sev), sev = clamp(m.sev || 0.3), ev = m.ev || [], au = ars.game.audio;
  const at = off(M, on, new THREE.Vector3());
  if (!at) return;
  const out = _n.clone();                                                  // (out of the skin there)
  const P = at.toArray(), dir = [(m.dir || [0, 0])[0], 0.12, (m.dir || [0, 0])[1]];
  const back = [out.x * 0.8 - dir[0] * 0.3, 0.35, out.z * 0.8 - dir[2] * 0.3];
  const hide = M.pelt || null, bleed = (p, q, k) => { if (!hide || hide.blood !== null) ars.blood(p, q, k, hide && hide.blood); };       // (an animal: beasts.js)
  const busy = ars.fx.length > 260;                                         // (a minigun's worth of it at once: the plain part only)
  const has = (k) => ev.some((e) => e === k || e.startsWith(k + ':'));
  const say = (k, o) => (hide && hide.ring ? hide.ring(ars, k, d, sev, o) : ars.sound(k, d, o));       // (a machine rings: android/model.js pelt)
  switch (cls) {
    case 'shock': case 'neural': {
      const neural = cls === 'neural', col = neural ? '#c58cff' : '#cfeeff';
      const tip = () => ars._anchorOf(m.by, 'tip') || ars._anchorOf(m.by, 'prongA');
      const A = tip();
      if (A && A.distanceTo(at) < 4) {
        const a = A.clone(), b = at.clone();
        ars.arc(A, at, { color: col, dur: 0.3 + sev * 0.3, n: 3, jag: 0.14, glow: 0.3, follow: () => { const t = tip(); return t && off(M, on, b) && t.distanceTo(b) < 1.6 ? [a.copy(t), b] : [a.copy(b).addScaledVector(out, 0.12), b]; } });
      }
      ars.sparks(P, back, neural ? 0xd0a0ff : 0xbfe8ff, 10);
      if (busy) break;
      const dur = crawl(ars, M, on, sev, col);
      every(ars, dur, 6, () => { const p = off(M, on, new THREE.Vector3()); if (p) ars.sparks(p.toArray(), back, neural ? 0xd0a0ff : 0xbfe8ff, 3); });
      if (!neural) setTimeout(() => every(ars, 0.9 + sev, 4, () => { const p = off(M, on, new THREE.Vector3()); if (p) ars.smoke(p.toArray(), { n: 1, size: 0.06, life: 0.7, grow: 1.6 }); }), dur * 1000);
      break;
    }
    case 'plasma': case 'burn': {
      const col = cls === 'plasma' ? (m.pc || '#ff7a30') : '#ff9040';
      ars.sparks(P, back, col, 6 + Math.round(sev * 8));
      ember(ars, M, on, col, cls === 'plasma' ? 0.3 + sev * 0.2 : 0.2, 0.7 + sev * 1.2);
      if (busy) break;
      if (cls === 'plasma') ars.flash(P, { color: col, size: 0.4 + sev * 0.4, dur: 0.1 });
      every(ars, 1 + sev * 2.4, 7, () => { const p = off(M, on, new THREE.Vector3()); if (p) ars.smoke(p.toArray(), { n: 1, size: 0.07 + sev * 0.05, life: 0.8, grow: 1.6 }); });
      say('sizzle');
      break;
    }
    case 'cold':
      ars.debris(P, { n: 6 + Math.round(sev * 6), color: 0xcfeaff, size: 0.026, dir: back, push: 0.8, speed: 1.3, life: 0.8, bounce: true });
      every(ars, 0.7 + sev, 9, () => { const p = off(M, on, new THREE.Vector3()); if (p) ars.smoke(p.toArray(), { n: 1, size: 0.09, life: 0.6, grow: 1.8, color: 0xdcefff, rise: -0.22 }); });
      say('frost');
      break;
    case 'acid':
      ars.debris(P, { n: 8, color: 0x9ad030, size: 0.03, dir: back, push: 0.6, speed: 0.9, life: 0.9 });
      if (!busy) every(ars, 1.2 + sev * 2, 6, () => { const p = off(M, on, new THREE.Vector3()); if (p) { ars.smoke(p.toArray(), { n: 1, size: 0.08, life: 0.8, grow: 1.6, color: 0xc8d890 }); if (Math.random() < 0.5) ars.debris(p.toArray(), { n: 1, color: 0x9ad030, size: 0.025, speed: 0.1, life: 0.8 }); } });
      say('sizzle');
      break;
    case 'whip':
      // no gout of blood: the snap of it, a fine spray off the skin, and - struck again on a welt - a little red in it
      ars.flash(P, { color: 0xfff4e0, size: 0.16, dur: 0.05 });
      ars.debris(P, { n: 5, color: 0xf0ece0, size: 0.014, dir: back, push: 1.4, speed: 1.2, life: 0.35 });
      if (sev > 0.55 || has('bleeding')) bleed(P, back, 0.15 + sev * 0.25);
      say('smack');
      break;
    case 'blunt': case 'fist': case 'fall':
      ars.smoke(P, { n: 1 + Math.round(sev * 2), size: 0.1 + sev * 0.1, life: 0.4, grow: 1.6, color: 0xcfc6b4, dir: [dir[0] * 0.1, 0, dir[2] * 0.1] });
      if (sev > 0.35) ars.debris(P, { n: 4, color: 0xd0c8b8, size: 0.018, dir: back, push: 0.8, speed: 1, life: 0.3 });
      if (on.part === 'head' && sev > 0.5) bleed(P, dir, 0.2);
      say(cls === 'fist' ? 'smack' : m.a === 'club' || m.a === 'baton' ? 'thwack' : 'thud');
      break;
    case 'pellet': {
      const n = Math.min(6, Math.max(2, m.n || 3));
      for (let i = 0; i < n; i++) {
        const p = off(M, { ...on, u: clamp(on.u + rnd(-0.5, 0.5)), v: clamp(on.v + rnd(-0.5, 0.5)) }, new THREE.Vector3());
        if (p) bleed(p.toArray(), i % 2 ? back : dir, 0.1 + sev * 0.2);
      }
      ars.smoke(P, { n: 2, size: 0.12, life: 0.4, grow: 1.6, color: 0xcfc6b4 });
      say('flesh');
      break;
    }
    case 'low': case 'high': {
      const hi = cls === 'high';
      bleed(P, back, (hi ? 0.35 : 0.15) + sev * (hi ? 0.5 : 0.3));
      if (!hide) ars.debris(P, { n: hi ? 5 : 3, color: 0xb8b0a0, size: 0.016, dir: back, push: 1, speed: 1.1, life: 0.35 });      // threads of cloth
      // through and through: out of the far side with what it took along
      if (has('exit') || (hi && sev > 0.8)) {
        const p = off(M, { part: on.part, f: FAR[on.f], u: on.f < 2 ? 1 - on.u : on.u, v: on.v }, new THREE.Vector3());
        if (p) { bleed(p.toArray(), dir.map((x) => x * 1.6), 0.6 + sev * 0.9); }
      }
      say('flesh');
      break;
    }
    case 'cut': case 'chop': case 'stab': case 'bite': default:
      bleed(P, cls === 'stab' ? back : [dir[2] * 0.7 + dir[0] * 0.3, 0.3, -dir[0] * 0.7 + dir[2] * 0.3], cls === 'chop' ? 0.4 + sev : cls === 'stab' ? 0.15 + sev * 0.4 : 0.2 + sev * 0.6);
      say(cls === 'chop' ? 'chop' : cls === 'stab' ? 'stab' : cls === 'cut' ? 'slash' : 'flesh');
      if (cls === 'chop') say('thud');
      break;
  }
  if (has('fracture')) say('crack');
  if (hide && hide.sparks && !busy && !/shock|neural|cold|acid/.test(cls)) ars.sparks(P, back, 0xffd070, 2 + Math.round(sev * 9));
  // off an animal: a tuft of its coat, feathers drifting down, chips of shell or bone
  if (hide && !busy && sev > 0.12 && !/shock|neural|cold|acid|burn/.test(cls)) ars.debris(P, { n: Math.round(hide.n * (0.5 + sev)), color: hide.c, size: hide.size, box: hide.box, dir: back, push: 0.7, speed: 1.1, life: hide.life, grav: hide.grav, bounce: true });
  // an open wound drips a while (a person's for as long as it bleeds: bleed.js)
  if (has('bleeding') && !M.setMarks && !busy && ars.gore() && cls !== 'whip' && !(hide && hide.blood === null)) every(ars, 2.5 + sev * 4, 2 + sev * 4, () => { const p = off(M, on, new THREE.Vector3()); if (p) ars.debris(p.toArray(), { n: 1, color: hide && hide.blood ? hide.blood[0] : 0x7a0a0a, size: 0.03, speed: 0.12, life: 1.1 }); });
}

// ------------------------------------------------------------------------------------------------- the cry
// their voice as they are hurt - v: {f (the pitch they speak at, Hz), kid}, g: how well they bear it
export function cry(audio, v, m, d) {
  if (!audio || !audio.ctx || !(audio.vol.voices > 0)) return;
  const cls = classOf(m.dt, m.a, m.sev), s = clamp(m.sev || 0.3), g = clamp(m.g || 0), L = clamp(1 - d / 34) * audio.vol.voices;
  if (L <= 0.01) return;
  const f0 = v.f * rnd(0.94, 1.08), hard = s * (1 - g * 0.55);
  const V = (f, dur, k, o) => { audio._voice(f, dur, k * L, { formant: 1000, q: 4, attack: 0.02, ...o }); audio._voice(f * 1.005, dur, k * L * 0.6, { formant: 2300, q: 6, attack: 0.02, ...o, type: 'square' }); };
  if (cls === 'shock' || cls === 'neural') {
    // torn to pieces by it, then what is left of the breath
    const n = Math.round(4 + s * 9), top = f0 * (1.7 + hard * 0.7);
    for (let i = 0; i < n; i++) V(top * rnd(0.92, 1.12), 0.075, 0.1, { attack: 0.01, delay: i * 0.072 });
    V(f0 * 1.5, 0.5 + s * 0.4, 0.08, { slide: 0.55, delay: n * 0.072, vib: 60, vibHz: 9 });
    return;
  }
  const gut = m.part === 'abdomen' || m.part === 'pelvis' || (m.part === 'chest' && (cls === 'blunt' || cls === 'fist'));
  if (gut && (cls === 'blunt' || cls === 'fist' || cls === 'fall')) {
    // the wind going out of them
    audio._burst(700, 0.16, 0.22 * L, 0.8, 'bandpass'); V(f0 * 0.95, 0.17, 0.09, { slide: 0.6, formant: 600 });
    if (hard > 0.5) audio._sweep(500, 1400, 0.5, 0.06 * L, 1.2, 'bandpass', 0.7);
    return;
  }
  if (hard > 0.55) { V(f0 * (1.9 + hard * 0.5), 0.5 + hard * 0.5, 0.12, { slide: 0.72, vib: 35, vibHz: 7 }); V(f0 * 1.2, 0.45, 0.05, { slide: 0.6, delay: 0.75 + hard * 0.4 }); }      // a scream, and a sob after it
  else if (hard > 0.28) V(f0 * (cls === 'whip' ? 2.1 : 1.6), 0.2 + hard * 0.3, 0.1, { slide: cls === 'whip' ? 0.8 : 0.62 });                                                      // a yelp
  else V(f0 * 0.9, 0.22 + s * 0.2, 0.08, { slide: 0.78, formant: 500, q: 3 });                                                                                                      // a grunt through the teeth
}

// ------------------------------------------------------------------------------------------------- to you
// the view on springs: pitch, yaw, roll; and shaken while a current runs
export class Jolt {
  constructor() { this.x = [0, 0, 0]; this.v = [0, 0, 0]; this.t = 0; this.shT = 0; this.shD = 1; this.sh = 0; this.o = [0, 0, 0]; }
  kick(p, y, r) { this.v[0] += p * 26; this.v[1] += y * 26; this.v[2] += r * 26; }
  shake(k, dur) { this.sh = Math.max(this.shT > 0 ? this.sh : 0, k); this.shT = this.shD = Math.max(this.shT, dur); }
  // (true while there is any of it left)
  step(dt) {
    this.t += dt;
    let e = 0;
    for (let left = Math.min(dt, 0.1); left > 1e-5; left -= 1 / 120) {
      const h = Math.min(left, 1 / 120);
      for (let i = 0; i < 3; i++) { this.v[i] += (-this.x[i] * 150 - this.v[i] * 11) * h; this.x[i] = clamp(this.x[i] + this.v[i] * h, -0.5, 0.5); }
    }
    this.shT = Math.max(0, this.shT - dt);
    const k = this.shT > 0 ? this.sh * Math.min(1, this.shT / this.shD * 1.6) : 0, t = this.t;
    for (let i = 0; i < 3; i++) { this.o[i] = this.x[i] + k * (Math.sin(t * (71 + i * 13) + i) + Math.sin(t * (47 + i * 7) + i * 2)) * 0.5; e += Math.abs(this.x[i]) + Math.abs(this.v[i]) * 0.02; }
    return e > 0.0008 || k > 0;
  }
}

const TINT = { shock: '120,200,255', neural: '190,110,255', plasma: '255,120,30', burn: '255,110,20', cold: '170,220,255', acid: '150,200,40' };
export function felt(ars, m) {
  const g = ars.game, p = g.player, cls = classOf(m.dt, m.a, m.sev), s = clamp(m.sev || 0.3), d = m.dir || [0, 0], yaw = p.yaw || 0;
  const r = d[0] * Math.cos(yaw) - d[1] * Math.sin(yaw), f = -d[0] * Math.sin(yaw) - d[1] * Math.cos(yaw);         // the way it went, to them: right, forward
  const J = p.jolt || (p.jolt = new Jolt());
  const k = { high: 1.3, pellet: 1.2, blunt: 1.1, chop: 1, fall: 1, fist: 0.8, plasma: 0.9, whip: 0.65, low: 0.6, shock: 0.5, stab: 0.5, cut: 0.5, bite: 0.6 }[cls] ?? 0.4;
  const head = m.part === 'head' || m.part === 'neck' ? 1.9 : 1, low = /thigh|shin|foot/.test(m.part || '') ? 0.6 : 1, a = k * (0.3 + s) * 0.11 * head * low;
  // (struck from in front the head goes back; in the belly it comes down over it)
  const gut = m.part === 'abdomen' || m.part === 'pelvis';
  J.kick(-f * a * (gut ? -1.1 : 1), -r * a * 0.9 + rnd(-0.2, 0.2) * a, -r * a * 0.9 + rnd(-0.25, 0.25) * a);
  if (cls === 'shock' || cls === 'neural') J.shake(0.02 + s * 0.05, 0.35 + s * 1.1);
  else if (cls === 'high' || cls === 'pellet' || cls === 'blunt') J.shake(0.008 + s * 0.012, 0.25);
  // the edge of the sight, toward where it came from
  const v = document.getElementById('hurt-flash');
  if (v) {
    const c = TINT[cls] || '160,0,0', x = 50 + r * 38, y = 50 - f * 30;
    v.style.background = `radial-gradient(circle at ${x.toFixed(0)}% ${y.toFixed(0)}%, transparent ${Math.round(46 - s * 14)}%, rgba(${c},0.6))`;
    const show = (o) => { v.style.opacity = String(o); };
    show(Math.min(0.8, 0.3 + s * 0.6));
    if (cls === 'shock' || cls === 'neural') { const n = Math.round(3 + s * 7); for (let i = 1; i <= n; i++) setTimeout(() => show(i === n ? 0 : i % 2 ? 0.1 : rnd(0.35, 0.75)), i * 90); }
    else setTimeout(() => show(0), 140 + s * 260);
  }
  if (g.audio && g.audio.hurt) g.audio.hurt();
}
