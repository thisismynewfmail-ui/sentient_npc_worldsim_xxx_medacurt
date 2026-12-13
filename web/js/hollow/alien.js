// The true form of an alien and a Mask's tells (docs/hollow.md "Appearance"): what skin.js, face.js and person.js build
// an alien from, and what gives a Mask away.
//
// A true form (app.alien = {form: 'true', caste, rank, hue, seed, variant}) is the person's own skeleton - every
// animation and pose still works - with a caste's proportions (alienBody: longer limbs, a narrow chest, a wasp waist;
// the Cantor tallest, Drones hunched and squat), the pieces skin.js paints for it (alienPieces: an elongated cranium
// swept back, dorsal tubes that sway, finger claws, and the castes' own: the Cantor's crest and mantle of spines, the
// Sentinels' plated shoulders, the Keepers' ribbed apron, the Wrights' fine tendril fingers, the Seekers' long fingers,
// the Pilots' smooth hood, the true Mask's pale ribs, the Drones' hump) and its stance (alienPosture). A Stalker
// (variant 'stalker') is darker, with a faint shimmer at its edges.
//
// A Mask wearing its face (app.mask = {tell: 0..1}) is drawn as the man it looks like; only its eyes give it away
// (MaskTells): long stares, then a slow blink or a flutter of three; and in the dark, now and then, a faint green glint
// that fades in and out slowly - never a flash.
//
// Pure (no three.js, no page): the Node tests run it as it is.
import { clamp, hexToRgb, rng } from '../util.js';

export const HOLLOW_GREEN = '#5dff8a';
const has = (t, k) => typeof k === 'string' && Object.prototype.hasOwnProperty.call(t, k);
const hexOk = (v) => (typeof v === 'string' && /^#[0-9a-fA-F]{6}$/.test(v) ? v : null);

export function isAlienApp(app) { return !!(app && app.alien && typeof app.alien === 'object' && app.alien.form === 'true'); }
export function isMaskApp(app) { return !!(app && app.mask && typeof app.mask === 'object' && !isAlienApp(app)); }

// caste looks: height (x the man's), arm and leg length, width, hunch (0 upright .. 1 bent double), cranium size, dorsal
// tubes, claw length (skin pixels), fingers, the caste's own pieces, the carapace's colour (near black, each its cast)
export const CASTES = {
  cantor:   { h: 1.2,  arm: 1.2,  leg: 1.16, w: 0.96, hunch: 0.0,  cranium: 1.18, tubes: 4, claw: 2.6, fingers: 'claw', crest: 1, base: [22, 17, 27] },
  pilot:    { h: 1.07, arm: 1.12, leg: 1.1,  w: 0.92, hunch: 0.05, cranium: 0.96, tubes: 2, claw: 1.8, fingers: 'claw', hood: 1, base: [15, 18, 23] },
  seeker:   { h: 1.1,  arm: 1.3,  leg: 1.17, w: 0.82, hunch: 0.15, cranium: 1.0,  tubes: 2, claw: 2.0, fingers: 'long', base: [14, 19, 17] },
  reaper:   { h: 1.12, arm: 1.24, leg: 1.14, w: 0.94, hunch: 0.2,  cranium: 1.05, tubes: 3, claw: 4.4, fingers: 'claw', base: [15, 15, 18] },
  keeper:   { h: 1.06, arm: 1.14, leg: 1.08, w: 1.0,  hunch: 0.1,  cranium: 1.0,  tubes: 2, claw: 2.4, fingers: 'claw', apron: 1, base: [21, 17, 15] },
  wright:   { h: 1.04, arm: 1.16, leg: 1.06, w: 0.9,  hunch: 0.25, cranium: 1.0,  tubes: 2, claw: 1.2, fingers: 'tendril', base: [16, 17, 20] },
  sentinel: { h: 1.12, arm: 1.12, leg: 1.1,  w: 1.12, hunch: 0.05, cranium: 1.0,  tubes: 2, claw: 3.0, fingers: 'claw', plates: 1, base: [18, 20, 23] },
  drone:    { h: 0.93, arm: 1.2,  leg: 0.92, w: 1.14, hunch: 0.55, cranium: 0.84, tubes: 1, claw: 2.0, fingers: 'claw', hump: 1, base: [19, 18, 16] },
  mask:     { h: 1.06, arm: 1.14, leg: 1.1,  w: 0.92, hunch: 0.1,  cranium: 1.0,  tubes: 2, claw: 2.2, fingers: 'claw', pale: 1, base: [23, 22, 24] },
};
export const CASTE_NAMES = Object.keys(CASTES);

// everything a true form is built from, or null (not one): its caste's look with a few percent of its own (from its
// seed), its rank, its glow colour and the Stalker's darker shell
export function alienLook(app) {
  if (!isAlienApp(app)) return null;
  const a = app.alien;
  const caste = has(CASTES, a.caste) ? a.caste : 'drone';
  const c = CASTES[caste];
  const seed = Number.isFinite(a.seed) ? Math.abs(a.seed | 0) : 7;
  const r = rng(seed + 101);
  const own = (v, k = 0.05) => v * (1 + (r() - 0.5) * 2 * k);
  const rank = clamp(Number.isFinite(a.rank) ? a.rank : 1, 1, 5);
  const stalker = a.variant === 'stalker';
  const hue = hexOk(a.hue) || hexOk(app.glow) || HOLLOW_GREEN;
  const base = stalker ? c.base.map((v) => Math.round(v * 0.55)) : c.base.slice();
  return { caste, rank, seed, stalker, hue, rgb: hexToRgb(hue),
    h: c.h, arm: own(c.arm, 0.03), leg: own(c.leg, 0.03), w: own(c.w, 0.04), hunch: c.hunch,
    cranium: c.cranium * (1 + (rank - 2) * 0.025), tubes: c.tubes, claw: own(c.claw, 0.08), fingers: c.fingers,
    crest: !!c.crest, plates: !!c.plates, apron: !!c.apron, hood: !!c.hood, pale: !!c.pale, hump: !!c.hump,
    base, glow: stalker ? 0.5 : 1, shimmer: stalker ? 0.3 : 0 };
}

// A true form's body measures (skin pixels; person.js _measure has made B from the man's): longer limbs, a deep ribcage
// over a wasp waist, slight hips, a short neck of vertebrae and a smaller head (headK: person.js scales the head joint,
// the cranium and the face with it) - on the same joints. B.total counts the neck and the cranium's rise over the head,
// so the whole figure stands as tall as its height says.
export function alienBody(B, look) {
  const w = look.w;
  B.chestW = 6.9 * w; B.chestD = 3.9 * w; B.chestH = 6.6;
  B.waistW = B.chestW * 0.44; B.waistD = B.chestD * 0.7; B.waistH = 2.9;
  B.armW = 2.2 * w; B.armD = 2.4 * w; B.upperArm = 6.4 * look.arm; B.lowerArm = 6.8 * look.arm;
  B.legW = B.legD = 2.6 * w; B.shinW = B.shinD = 2.2 * w;
  B.thighLen = 6.6 * look.leg; B.shinLen = 7.2 * look.leg;
  B.gap = 0.7;
  B.hipsW = Math.max(B.chestW * 0.72, 2 * B.legW + B.gap + 0.2); B.hipsD = B.chestD * 0.86; B.hipsH = 3.2; B.hipsZ = 0.1;
  B.bust = 0; B.fem = 0; B.adultF = 0; B.masc = 1; B.grow = 1; B.child = 1; B.form = 'skinny'; B.slimTex = true;
  B.legX = B.legW / 2 + B.gap / 2;
  B.legLen = B.thighLen + B.shinLen;
  B.torsoH = B.chestH + B.waistH + B.hipsH;
  B.neckH = 1.9;
  B.headK = 0.72;
  B.rise = (look.hood ? 2.4 : 3.6) * look.cranium + (look.crest ? 1.4 : 0);
  B.total = B.legLen + B.torsoH + B.neckH + (B.head + B.rise) * B.headK;
  B.alien = look;
  return B;
}

// ---------------------------------------------------------------------------------------------------- the pieces
// rotate (x, y, z) by Euler angles (order XYZ, as three.js and person.js Geo.box apply them)
function rotXYZ(v, rot) {
  let [x, y, z] = v;
  const [a, b, c] = rot;
  // Rz, then Ry, then Rx (the matrix Rx*Ry*Rz applied to v)
  let t = x * Math.cos(c) - y * Math.sin(c); y = x * Math.sin(c) + y * Math.cos(c); x = t;
  t = x * Math.cos(b) + z * Math.sin(b); z = -x * Math.sin(b) + z * Math.cos(b); x = t;
  t = y * Math.cos(a) - z * Math.sin(a); z = y * Math.sin(a) + z * Math.cos(a); y = t;
  return [x, y, z];
}
const add3 = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];

// The 3D pieces of a true form (skin.js paints and adds them): {name, joint, size, pos, rot?, hinge?, sway?, drift?,
// mat, glow, share?} in skin pixels in the joint's space. mat: 'chitin' (ribbed across its length), 'smooth' (the
// Pilot's hood and cranium), 'tube' (ringed, glowing at the tip), 'claw' (dark, a pale hooked tip), 'bone' (the crest,
// spines), 'tendril' (fine, wet, a glowing tip), 'apron' (overlapping plates). glow: 'seam' (a line along the top),
// 'tip', 'edge' or none. Pieces with the same share key are painted once.
export function alienPieces(B, look) {
  const out = [];
  const cr = look.cranium, pale = look.pale;
  const skull = look.hood ? 'smooth' : 'chitin';
  // the cranium: a dome over the skull from the brow, swept up and back, tapering into a lobe behind (head pixels: the
  // head joint is scaled by B.headK)
  out.push({ name: 'cranium', joint: 'head', size: [7.0 * cr, 4.2 * cr, 9.0 * cr], pos: [0, 6.9 + 0.5 * cr, 0.4 + 0.8 * cr], rot: [-0.35, 0, 0], mat: skull, glow: 'seam', pale });
  out.push({ name: 'occiput', joint: 'head', size: [4.6 * cr, 3.4 * cr, 6.0 * cr], pos: [0, 8.6 + 1.2 * cr, 5.2 + 2.4 * cr], rot: [-0.6, 0, 0], mat: skull, glow: 'seam', pale });
  // a heavy brow over the eyes (the slit eyes glow from under it), and the neck: a column of vertebrae
  out.push({ name: 'brow', joint: 'head', size: [8.6, 1.0, 1.4], pos: [0, 5.55, -4.25], mat: skull, pale });
  out.push({ name: 'neck', joint: 'neck', size: [2.8, (B.neckH || 1.9) + 1.0, 2.8], pos: [0, (B.neckH || 1.9) / 2, 0.2], mat: 'chitin', glow: 'seam', pale });
  if (look.hood) {
    // the Pilot's hood: smooth and close over the skull and the nape, open in front
    out.push({ name: 'hood', joint: 'head', size: [8.8, 7.2, 8.9], pos: [0, 4.9, 0.4], mat: 'hood', glow: 'seam' });
  }
  if (look.crest) {
    // the Cantor's crest along the cranium, and a mantle of spines round the base of the neck
    out.push({ name: 'crest', joint: 'head', size: [0.8, 3.0 * cr, 11.0 * cr], pos: [0, 9.6 + 1.0 * cr, 2.4 + 1.6 * cr], rot: [-0.45, 0, 0], mat: 'bone', glow: 'edge' });
    const n = 6;
    for (let i = 0; i < n; i++) {
      const a = Math.PI * (0.18 + 0.64 * i / (n - 1));          // across the back and the shoulders
      const x = Math.cos(a) * (B.chestW / 2 + 0.4), z = Math.sin(a) * (B.chestD / 2 + 0.3);
      out.push({ name: 'mantle' + i, joint: 'chest', size: [0.6, 3.0, 0.6], pos: [x * 0.92, B.chestH + 1.0, z + 0.6], rot: [0.55, 0, -x * 0.12], mat: 'bone', glow: 'tip', share: 'mantle' });
    }
  }
  // dorsal tubes: rising up and back from between the shoulder blades, swaying a little
  const n = look.tubes;
  for (let i = 0; i < n; i++) {
    const x = n === 1 ? 0 : (i - (n - 1) / 2) * (n > 3 ? 1.5 : 1.9);
    const L = (look.hump ? 5.0 : 7.6) - Math.abs(x) * 0.5;
    const rot = [0.55 + Math.abs(x) * 0.06, 0, -x * 0.1];
    const hinge = [x, B.chestH - 0.6, B.chestD / 2 - 0.2];
    out.push({ name: 'tube' + i, joint: 'chest', size: [1.4, L, 1.4], pos: add3(hinge, rotXYZ([0, L / 2 - 0.4, 0], rot)), rot, hinge, sway: 0.35, drift: 0.05,
      mat: 'tube', glow: 'tip', share: 'tube' + L.toFixed(1) });
  }
  if (look.hump) {
    // the Drone's hump of plates over the shoulders
    out.push({ name: 'hump', joint: 'chest', size: [B.chestW * 0.84, 3.2, 2.0], pos: [0, B.chestH - 1.6, B.chestD / 2 + 0.7], rot: [0.25, 0, 0], mat: 'chitin', glow: 'seam', pale });
  }
  if (look.plates) {
    // the Sentinel's plated shoulders: two layered plates sloping off each shoulder, a spur on top
    for (const [side, sx] of [['L', -1], ['R', 1]]) {
      out.push({ name: 'plate' + side, joint: 'shoulder' + side, size: [B.armW + 2.2, 1.3, B.armD + 2.2], pos: [sx * 0.3, 2.1, 0], rot: [0, 0, -sx * 0.32], mat: 'chitin', glow: 'edge', share: 'plate' });
      out.push({ name: 'plate2' + side, joint: 'shoulder' + side, size: [B.armW + 1.6, 1.1, B.armD + 1.6], pos: [sx * 0.55, 0.8, 0], rot: [0, 0, -sx * 0.4], mat: 'chitin', share: 'plate2' });
      out.push({ name: 'spur' + side, joint: 'shoulder' + side, size: [0.6, 2.4, 0.6], pos: [sx * 0.2, 3.4, 0.4], rot: [0.3, 0, -sx * 0.35], mat: 'bone', glow: 'tip', share: 'spur' });
    }
  }
  if (look.apron) {
    // the Keeper's apron of overlapping ribbed plates, hanging from the hips (the legs push it as they walk)
    const w = B.hipsW + 0.8, h = B.thighLen + 1.8;
    const hinge = [0, B.hipsH - 0.4, -B.hipsD / 2 - 0.45];
    out.push({ name: 'apron', joint: 'hips', size: [w, h, 0.7], pos: add3(hinge, [0, -h / 2, 0]), hinge, sway: 0.7, mat: 'apron', glow: 'edge' });
  }
  // hands: claws, long fingers or fine tendrils, hooked forward
  for (const side of ['L', 'R']) {
    const y0 = -B.lowerArm - 0.05;
    if (look.fingers === 'tendril') {
      for (let k = 0; k < 5; k++) {
        const x = (k - 2) * 0.45, len = 3.2 + (k === 2 ? 0.8 : k % 2 ? 0.4 : 0);
        const rot = [0.28 + (k % 2) * 0.12, 0, x * 0.16];
        out.push({ name: 'tendril' + side + k, joint: 'elbow' + side, size: [0.28, len, 0.28], pos: add3([x, y0 + 0.4, -0.3], rotXYZ([0, -len / 2, 0], rot)), rot, mat: 'tendril', glow: 'tip', share: 'tendril' + len.toFixed(1) });
      }
      // and two longer ones from the wrist, curling forward
      for (const k of [0, 1]) {
        const x = (k ? 0.6 : -0.6), len = 4.6, rot = [0.55, 0, x * 0.3];
        out.push({ name: 'feeler' + side + k, joint: 'elbow' + side, size: [0.24, len, 0.24], pos: add3([x, y0 + 1.6, -B.armD / 2], rotXYZ([0, -len / 2, 0], rot)), rot, mat: 'tendril', glow: 'tip', share: 'feeler' });
      }
      continue;
    }
    const long = look.fingers === 'long';
    const len = long ? look.claw + 1.6 : look.claw, thick = long ? 0.38 : look.claw > 4 ? 0.62 : 0.5;
    for (let k = 0; k < 3; k++) {
      const x = (k - 1) * (B.armW * 0.34);
      const rot = [long ? 0.22 : 0.42, 0, x * 0.1];
      out.push({ name: 'claw' + side + k, joint: 'elbow' + side, size: [thick, len, thick], pos: add3([x, y0 + 0.5, -0.35], rotXYZ([0, -len / 2, 0], rot)), rot, mat: 'claw', share: 'claw' });
    }
    // a thumb claw on the inner side
    const tx = side === 'L' ? B.armW / 2 : -B.armW / 2, trot = [0.5, 0, side === 'L' ? -0.5 : 0.5];
    out.push({ name: 'thumb' + side, joint: 'elbow' + side, size: [thick, len * 0.6, thick], pos: add3([tx, y0 + 1.3, -0.4], rotXYZ([0, -len * 0.3, 0], trot)), rot: trot, mat: 'claw', share: 'thumb' });
  }
  return out;
}

// The stance of a true form, over whatever it is doing (person.js, before the smoothing): the torso bent forward by its
// caste's hunch with the head raised again to look ahead, the arms a little bent and held off the body, the knees soft.
export function alienPosture(p, look, t) {
  const k = look.hunch;
  p.spineX -= 0.12 + k * 0.32;
  p.chestX -= 0.06 + k * 0.28;
  p.headX = (p.headX || 0) - (0.1 + k * 0.45);
  p.elL = Math.max(p.elL, 0.28 + k * 0.2); p.elR = Math.max(p.elR, 0.28 + k * 0.2);
  p.shLZ -= 0.08; p.shRZ += 0.08;
  p.shLX += 0.06 + k * 0.2; p.shRX += 0.06 + k * 0.2;
  p.knL -= 0.08 + k * 0.25; p.knR -= 0.08 + k * 0.25;
  p.hipLX += 0.04 + k * 0.2; p.hipRX += 0.04 + k * 0.2;
  // never quite still: a slow searching turn of the head
  p.headY = (p.headY || 0) + Math.sin(t * 0.31) * 0.12;
}

// ---------------------------------------------------------------------------------------------------- a Mask's tells
// how dark it is where they stand, as the glint sees it: 0 in daylight or a lit room, 1 at night or in the dark
// (person.js lightF: 0.06 pitch dark .. 1.15 noon)
export function darkness(lightF) {
  const t = clamp((0.5 - (Number.isFinite(lightF) ? lightF : 1)) / 0.32);
  return t * t * (3 - 2 * t);
}

const SLOW = [[0, 1], [0.3, 0], [0.48, 0], [0.95, 1]];                                   // a slow blink (s, how open)
const FLUTTER = [[0, 1], [0.05, 0], [0.13, 0], [0.18, 1], [0.27, 1], [0.32, 0], [0.4, 0], [0.45, 1], [0.54, 1], [0.59, 0], [0.67, 0], [0.72, 1]];
function along(keys, u) {
  for (let i = 1; i < keys.length; i++) {
    if (u <= keys[i][0]) { const [t0, a] = keys[i - 1], [t1, b] = keys[i]; return a + (b - a) * ((u - t0) / Math.max(1e-6, t1 - t0)); }
  }
  return keys[keys.length - 1][1];
}

// A Mask's eyes: long stares (7-18 s, shorter gaps between them the stronger the tell), then a slow blink or a flutter of
// three; and, while it is dark, now and then (every 8-22 s) a green glint fading in and out over about 2.6 s (a smooth
// bell - a few percent a frame at most, never a flash). A true form's eyes stare the same way, but only ever blink slowly
// (opts.flutter false: its eyes glow, and three blinks in under a second would be a flicker of light).
export class MaskTells {
  constructor(seed, tell = 0.5, opts = {}) {
    this.r = rng((Math.abs(seed | 0) || 1) * 7 + 13);
    this.tell = clamp(Number.isFinite(tell) ? tell : 0.5);
    this.flutter = opts.flutter !== false;
    this.t = 0;
    this.nextBlink = 2 + this.r() * 5;
    this.blinkAt = null; this.seq = SLOW;
    this.nextGlint = 3 + this.r() * 8;
    this.glintAt = null;
    this.open = 1; this.env = 0;
  }
  setTell(v) { if (Number.isFinite(v)) this.tell = clamp(v); }
  // advance dt seconds: {open 0..1 (the lids), glint 0..1 (the glint's envelope, before the darkness and the tell)}
  step(dt) {
    dt = Math.max(0, Math.min(0.5, Number.isFinite(dt) ? dt : 0));
    this.t += dt;
    const r = this.r, tl = this.tell;
    if (this.blinkAt === null && this.t >= this.nextBlink) { this.blinkAt = this.t; this.seq = r() < 0.62 || !this.flutter ? SLOW : FLUTTER; }
    if (this.blinkAt !== null) {
      const u = this.t - this.blinkAt, end = this.seq[this.seq.length - 1][0];
      this.open = along(this.seq, u);
      if (u >= end) { this.blinkAt = null; this.open = 1; this.nextBlink = this.t + (7 + r() * 11) * (1 - 0.3 * tl); }
    }
    if (this.glintAt === null && this.t >= this.nextGlint) this.glintAt = this.t;
    if (this.glintAt !== null) {
      const u = (this.t - this.glintAt) / 2.6;
      this.env = u >= 1 ? 0 : Math.pow(Math.sin(Math.PI * u), 2);
      if (u >= 1) { this.glintAt = null; this.nextGlint = this.t + (8 + r() * 14) * (1.2 - 0.5 * tl); }
    } else this.env = 0;
    return { open: this.open, glint: this.env };
  }
}
