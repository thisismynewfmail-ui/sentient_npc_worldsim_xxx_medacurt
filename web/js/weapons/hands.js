// Your own hands on a weapon (first person: viewmodel.js), as voxel models in its own units and its own paint, so that a fist fits
// the grip it is closed round: the heel of the hand behind it, three fingers come round its front to lie along its far side, the
// first finger on toward the trigger, the thumb over the top; a hand under a fore-end, its thumb up along the side of it; and the
// forearms they belong to, in a sleeve or bare.
//
// A fist is built closed round a bar standing upright (+Y, its top the thumb's end) through the origin, the weapon's muzzle away along
// +X, its palm toward +Z - the right hand; the left is that seen in a mirror.  turnFist() lays it along whatever bar it holds.
import * as THREE from 'three';
import { buildWeapon, defineModel } from './wmodel.js';

const SKIN = { st: 'metal', calm: 0.42, even: 0.55 };

function fist(K, s) {
  const b = (x0, y0, z0, x1, y1, z1, o) => K.box(x0, y0, s > 0 ? z0 : -z1, x1, y1, s > 0 ? z1 : -z0, 'm', { ...SKIN, ...o });
  K.den = 0.42;
  // the back of the hand and its heel, round the back of the grip and along its near side
  b(-8.2, -8.4, -3.4, -3.8, 3.4, 6.9, { long: 'y' }); b(-4.4, -8.2, 2.9, 5.2, 2.4, 7.3, { long: 'y', tone: -0.3 }); b(-7.4, 3.2, -2.6, -2.6, 4.9, 5.4, { tone: 0.3 });
  // three fingers round the front of it, their ends along its far side
  for (let i = 0; i < 3; i++) {
    const y = -8.6 + i * 3.6, f = [0, 0.7, 0.4][i];
    b(1.9, y, -4.2, 6 + f, y + 3.3, 7, { long: 'z', tone: -0.2 }); b(-2.3 + [1.2, 0.2, 0.6][i], y + 0.1, -7 - f * 0.4, 5.8 + f, y + 3.2, -3.3, { long: 'x' });
    b(-2.8 + [1.2, 0.2, 0.6][i], y + 0.7, -7.1 - f * 0.4, -1.7 + [1.2, 0.2, 0.6][i], y + 2.7, -4.2, { tone: 1.2 });     // (its nail)
  }
  // the first finger, along the near side to the trigger; the thumb over the top and down the far side
  b(1, 2.1, 3.1, 9.6, 5.2, 6.5, { long: 'x' }); b(7.6, 2.2, -1.2, 10.4, 5, 5.4, { long: 'z', tone: -0.2 });
  b(-8, 1.6, -6.4, -1.8, 5.4, -2.6, { long: 'x' }); b(-2.6, 2.1, -6.9, 4.4, 5.2, -3.2, { long: 'x', tone: 0.2, rot: [0, 0, -0.14], piv: [-2.4, 3.6, 0] });
  K.at('grip', 0, 0, 0); K.at('wrist', -6.4, -4.4, s * 2.2);
}
// the left hand under a fore-end: the place it is given is at the foot of that, on the side nearest you (guns.js 'fore')
function under(K) {
  const b = (x0, y0, z0, x1, y1, z1, o) => K.box(x0, y0, z0, x1, y1, z1, 'm', { ...SKIN, ...o });
  K.den = 0.42;
  b(-7, -5.4, -1.4, 6.6, -0.2, 9.4, { long: 'x', tone: -0.3 }); b(-7.2, -5.6, -4.8, 5, 2, -0.6, { long: 'x' });      // the palm; the ball of the thumb
  b(-2.4, 1.2, -4.9, 6.8, 4.5, -1.1, { long: 'x', tone: 0.3, rot: [0, 0, 0.16], piv: [-2, 2.6, 0] });                      // the thumb, up along the side
  for (let i = 0; i < 4; i++) b(-6.6 + i * 3.4, -4.6, 8.6, -3.5 + i * 3.4, 3 + [0, 0.8, 0.9, 0.3][i], 11.6, { long: 'y' });   // the fingers, up the far side
  K.at('grip', 0, 0, 0); K.at('wrist', -5.6, -4.2, -0.4);
}
defineModel('hand:R', (K) => fist(K, 1));
defineModel('hand:L', (K) => fist(K, -1));
defineModel('hand:U', under);
// a forearm: from the wrist at the origin back along -X; bare to the elbow, or in a sleeve with its cuff turned
defineModel('arm', (K) => {
  K.den = 0.42;
  K.c(-120, 2.5, -5.6, 5.6, 5.4, 'm', { ...SKIN, long: 'x' });
  if (K.has('sleeve')) { K.c(-120, -15, -6.9, 6.9, 6.7, 's', { st: 'metal', long: 'x', calm: 0.8, even: 0.4 }); K.c(-19.5, -14.4, -7.4, 7.4, 7.2, 's', { st: 'metal', long: 'y', calm: 0.6, tone: -1, even: 0.4 }); }
});

// seven steps of a colour, dark to light (hex)
const ramp = (hex) => {
  const n = parseInt(hex.slice(1), 16), q = [n >> 16 & 255, n >> 8 & 255, n & 255];
  return [0.62, 0.71, 0.8, 0.88, 0.95, 1, 1.05].map((k) => '#' + q.map((v) => Math.min(255, Math.round(v * k)).toString(16).padStart(2, '0')).join(''));
};

// 'R' | 'L' (fists), 'U' (the left, under a fore-end) in a skin's colour ('#rrggbb')
export function buildHand(which, skin) { return buildWeapon({ id: `hand:${which}:${skin}`, a: 'hand:' + which, s: 11, pal: { plain: true, p: ramp(skin), m: ramp(skin) }, pt: {}, pat: 'plain', wr: 0, sz: 1 }); }
export function buildArm(skin, sleeve) { return buildWeapon({ id: `arm:${skin}:${sleeve || ''}`, a: 'arm', s: 12, pal: { plain: true, p: ramp(skin), m: ramp(skin), s: ramp(sleeve || skin) }, pt: { x: sleeve ? ['sleeve'] : [] }, pat: 'plain', wr: 0, sz: 1 }); }

// lay a fist along the bar it holds, in the weapon's frame.  'y': a grip standing up, raked by `a` (its foot behind it); 'x': a haft that
// runs on out past the thumb; 'z': a bar across the weapon, the knuckles up
const E = new THREE.Euler();
export function turnFist(q, along, a = 0, left = false) {
  if (along === 'x') return q.setFromEuler(E.set(0, 0, -Math.PI / 2 + a));
  if (along === 'z') return q.setFromEuler(E.set(left ? Math.PI / 2 : -Math.PI / 2, 0, a));
  return q.setFromEuler(E.set(0, 0, a));
}
