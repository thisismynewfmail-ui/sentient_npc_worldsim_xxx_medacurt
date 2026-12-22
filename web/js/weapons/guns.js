// The guns: how each maker builds each kind, after weapon_concept_images/ (the picture a design follows is named beside it).
// A design lays down the body and says where the barrel, the magazine, the grip, the stock, the sights go; what those are is
// the weapon's own (its parts: fittings.js), so every design comes in every combination of them.
//
// Measured from the pictures in the models' units: a rifle is some 95 long, its receiver 28 by 13, its barrel a square bar on
// its edge 5 or 6 across; a pistol 45 to 60; the fist is at the origin, the muzzle toward +X.
import { roles, both, bare, emblem, cage, barrel, muzzle, rib, magazine, grip, gripFoot, triggerGuard, sight, slabSight, horns, under, stock, extras } from './fittings.js';

export const GUNS = {};

const S45 = Math.SQRT1_2, Q4 = Math.PI / 4, Q8 = Math.PI / 8;
const BORE = { faces: { px: 'bore' } };

// ------------------------------------------------------------------------------------------------- what designs share
// its main metal: split by slag, grown in plates, dappled, or plain
const skin = (K, o = {}) => ({ st: K.pat === 'molten' ? 'molten' : K.f === 'hollow' ? (K.spec.pk === 'hollow_teal' ? 'mottle' : 'chitin') : 'metal', ...o });
// one of several designs, by the weapon's own body (0..3) and its seed
const design = (K, list) => list[((K.pt.bdy || 0) + (K.pt.bdy === 0 ? 0 : Math.floor(K.r() * list.length))) % list.length](K);
// how long the barrel is, by its part
const reach = (K, n) => n * (K.pt.bar === 'long' ? 1.24 : K.pt.bar === 'short' ? 0.72 : 1);

// a block l long and t thick, its lower back corner at (x, y), turned up toward the muzzle by a: the pictures' butts lie at an eighth of
// a half turn (Q8), their grips and wrists at a quarter (Q4), and their texels lie with them
function turned(K, x, y, l, t, hz, a, mat, o = {}) { return K.box(x, y, -hz, x + l, y + t, hz, mat, { long: 'x', ...o, rot: [0, 0, a], piv: [x, y, 0] }); }

// a slot cut in its sides, the bolt's handle standing at its front end
function slot(K, x0, x1, y, hz, o = {}) {
  const h = (o.h || 2.6) / 2, z = Math.min(hz, K.side((x0 + x1) / 2, y, hz)), m = o.mat || (roles(K).cap === 'd' ? 'm' : roles(K).cap);
  both((s) => K.box(x0, y - h, s > 0 ? z - 0.4 : -z - 0.12, x1, y + h, s > 0 ? z + 0.12 : -z + 0.4, 'd', { st: 'hole', long: 'x' }));
  if (o.gem) {
    // (the Neonworks' and the Keepers': a square knob on its corner, on a strut)
    K.box(x1 - 3, y - 0.6, z - 0.2, x1 - 1.6, y + 0.8, z + 1.4, m, { name: 'bolt' }); K.gem(x1 - 2.2, y + 1, z + 1.2, 2.3, 1.3, m, { name: 'bolt' });
  } else if (o.flush) K.box(x1 - 4, y - h + 0.2, z - 0.3, x1 - 0.1, y + h - 0.2, z + 0.3, m, { name: 'bolt', st: 'metal' });
  else K.box(x1 - 3.6, y - 1.1, z - 0.2, x1 - 0.2, y + 1.1, z + 2.1, m, { name: 'bolt' });
  K.at('eject', (x0 + x1) / 2, y, z + 0.6);
}

// a wooden (or steel) hand-guard under the barrel: a dark strip along its top, a dark block at its end (concept_rifle_01)
function foreEnd(K, x0, x1, y0, y1, hz, o = {}) {
  const L = roles(K), m = o.mat || L.fore, w = m === 'w';
  if (o.strip !== false) K.c(x0 - 0.4, x1, y1 - 1.5, y1, hz + 0.3, 'd', { long: 'x' });
  K.c(x0 - 0.4, x1 - 2.6, y0, y1 - 1.4, hz, m, { st: w ? 'grain' : o.st || 'metal', long: 'x', name: o.name });
  if (o.end !== false) K.c(x1 - 3, x1, y0 - 0.6, y1 - 0.3, hz + 0.3, 'd', { name: o.name });
  K.at('fore', (x0 + x1) / 2 - 1, y0 + 1, -hz - 0.4);
}

// no pistol grip: the receiver's foot runs back and down through a narrow wrist - the fist round it, at the origin - and widens
// to the butt, a ribbed pad on its comb (concept_shotgun_scrap_00, concept_blunderbust_00, concept_special_shotgun_00)
function wristStock(K, x, y0, y1, o = {}) {
  const L = roles(K), m = o.mat || 'w', st = m === 'w' ? 'grain' : skin(K).st, l = o.len || 17, hz = o.hz || 2.9, b = -7 - l;
  K.wedge(-7, x + 0.4, [-6.6, 1.8, hz - 0.5], [y0 + 0.8, y1, hz], m, { st });
  K.wedge(b, -7, [-14.4, -1.8, hz + 0.3], [-6.6, 1.8, hz - 0.5], m, { st });
  K.c(b + 0.6, b + 11, -7.4, 0.4, hz + 0.7, o.pad || 'd', { st: 'ribbed', long: 'y' });
  K.c(b - 1.7, b + 0.1, -15, -0.8, hz + 0.6, 'd');
  if (o.gem !== false) emblem(K, b + 5, -10.6, hz + 0.15, 2.2, L.gem);
  K.at('grip', 0, 0, 0); K.rake = -1.15; K.at('stock', b - 1.7, -7.6);
}

// the butt two of the pictures have: one long block turned up toward the breech, its comb level, a ribbed pad on that, an iron strap at the
// end of it, a gem at its toe (concept_shotgun_scrap_00, concept_rifle_01).  (dx, dy): from where the first of those has it
function slantButt(K, dx, dy, o = {}) {
  const w = { st: 'grain', long: 'x', tone: o.tone || 0 }, c = (x0, x1, a, b, hz, m, q) => K.c(x0 + dx, x1 + dx, a + dy, b + dy, hz, m, q);
  turned(K, dx - 27.9, dy - 15.7, 35, 7.1, 2.9, Q8, 'w', w); K.wedge(dx - 36.9, dx - 27.6, [dy - 17.8, dy + 2.4, 3], [dy - 15.7, dy + 2.4, 3], 'w', { ...w, long: 'y' });
  K.wedge(dx - 27.8, dx - 8.7, [dy - 13, dy + 2.4, 2.95], [dy - 6.4, dy + 2.4, 2.95], 'w', w);
  c(-38.7, -36.8, -16.2, 1.2, 3.2, 'd', { long: 'y', tone: 0.6 }); c(-35.2, -19.8, -7.5, 3.1, 3.7, 'd', { st: 'ribbed', long: 'y', tone: 0.4 });
  emblem(K, dx - 32, dy - 11.8, 3, 3.1, roles(K).gem); K.at('stock', dx - 38.7, dy - 7);
}

// the magazine that goes up a grip: its plate showing at the foot, the rest inside, a round at its lips (seen when it is out)
function gripMagazine(K, x, y, rake, len, o = {}) {
  const t = { name: 'mag', rot: [0, 0, rake], piv: [x, y, 0] }, d = o.out || 0, w = Math.min(2.4, (o.w === undefined ? 3 : o.w) - 0.5), z = Math.min(1.9, (o.hz || 2.6) - 0.5);
  K.box(x - 2, y - len - 1.6 - d, -z, x + w, y - 2, z, 'd', { st: 'ribbed', long: 'y', ...t });
  K.box(x - 3.2, y - len - 3.4 - d, -z - 0.6, x + w + 0.7, y - len - 1.7 - d, z + 0.6, 'd', t);
  K.box(x - 1.6, y - 2, -1.1, x + w, y - 0.6, 1.1, 'a', t);
  const [fx, fy] = gripFoot(x, y, rake, len + 1);
  K.at('magwell', fx, fy);
}

// a magazine standing on top of the receiver (concept_weapons_scrap_00), coming off upward
function topMagazine(K, x0, x1, y, h = 13) {
  const t = K.top((x0 + x1) / 2, y);
  K.c(x0 - 0.6, x1 + 0.6, t - 0.3, t + 1.6, 2.7, 'd', { name: 'mag' });
  for (const [a, b, r] of [[0, 0.55, 0], [0.5, 1, -0.16]]) K.box(x0, t + 1 + h * a, -2.3, x1, t + 1 + h * b, 2.3, 'd', { name: 'mag', st: 'ribbed', long: 'y', rot: [0, 0, r], piv: [x0, t + 1 + h * a, 0] });
  K.at('magwell', (x0 + x1) / 2, t); K.at('pan', (x0 + x1) / 2, t);
}

// sights, on what moves with them: a pistol's go back with its slide, as far forward as that goes (a glass on its mount doesn't)
function onSlide(K, fn, end = 1e3) { const n = K.boxes.length; fn(); if ((K.pt.sgt || 'iron') === 'iron') for (let i = n; i < K.boxes.length; i++) if (!K.boxes[i].name && K.boxes[i].a[0] < end) K.boxes[i].name = 'slide'; }

// ------------------------------------------------------------------------------------------------- receivers
// a gun's body from x0 to x1, y0 to y1, hz deep to a side - in the ways the pictures build them.  Each leaves its own top,
// sides and front end for the fittings to find (Kit.top, Kit.side)

// a slab of its maker's metal, windows in its sides, stepped at the back, a dark collar round its front and a dark strip on top
// (concept_rifle_01, concept_shotgun_scrap_00)
function slab(K, x0, x1, y0, y1, hz, o = {}) {
  const L = roles(K);
  K.c(x0 + 3.4, x1, y0, y1, hz, 'p', skin(K, { long: 'x', marks: o.marks, rivets: K.has('rivets') }));
  K.c(x0, x0 + 3.6, y0 + 1, y1 - 2.4, hz - 0.3, 'p', skin(K, { long: 'x' }));
  if (o.collar !== false) K.c(x1 - 0.4, x1 + 3.2, y0 - 0.7, y1 + 0.6, hz + 0.7, L.collar === 'p' ? 'd' : L.collar);
  if (o.strip !== false) K.c(x0 + 5, x1 - 0.4, y1 - 0.2, y1 + 1.2, hz - 1.4, 'd', { long: 'x' });
}
// panels in a frame: its back and front blocks, a strip under and over, a band between two panels (concept_weapons_scrap_00)
function framed(K, x0, x1, y0, y1, hz, o = {}) {
  const L = roles(K), f = L.frame, n = o.bands === undefined ? (x1 - x0 > 24 ? 1 : 0) : o.bands;
  K.c(x0 + 1, x1 - 1, y0 + 1.2, y1 - 0.8, hz - 0.35, L.panel, skin(K, { long: 'x', marks: o.marks }));
  K.c(x0, x0 + 4.4, y0 + 0.1, y1 - 0.6, hz, f, skin(K)); K.c(x1 - 3.2, x1, y0 + 0.1, y1 - 0.2, hz, f, skin(K));
  K.c(x0 + 4, x1 - 3, y0, y0 + 2.2, hz + 0.1, f, skin(K, { long: 'x' })); K.c(x0 + 1.6, x1 - 0.6, y1 - 1.4, y1 + 0.8, hz - 0.4, f, skin(K, { long: 'x' }));
  for (let i = 1; i <= n; i++) { const x = x0 + 4 + (x1 - x0 - 7) * i / (n + 1); K.c(x - 1.6, x + 1.6, y0 + 1, y1 - 0.4, hz + 0.05, f, skin(K)); }
}
// a square tube on its edge, ringed, lying in a frame (concept_weapons_scrap_00: the machine pistols, the pan gun)
function tubed(K, x0, x1, y0, cy, r, hz, o = {}) {
  const L = roles(K);
  K.dia(x0, x1, cy, r, o.mat || L.panel, skin(K));
  K.c(x0 + 2.4, x1 - 0.4, y0, cy - r * 0.32, hz, o.low || L.frame, skin(K, { long: 'x' }));
  for (const t of o.rings || [0.12, 0.62]) { const x = x0 + (x1 - x0) * t; K.dia(x, x + 3, cy, r + 0.6, o.ring || L.frame); }
  K.dia(x0 - 1.8, x0 + 0.2, cy, r * 0.62, L.collar === 'p' ? 'd' : L.collar);
}
// an upper of one metal on a lower of another, its top edge taken off, its back end a point (concept_weapons_hiddencivil_00)
function split(K, x0, x1, y0, ym, y1, hz, up, low, o = {}) {
  const m = o.st ? { st: o.st } : skin(K);
  K.c(x0, x1, ym, y1 - 1.6, hz, up, { ...m, long: 'x', marks: o.marks }); K.c(x0 + 2, x1 - 0.8, y1 - 1.8, y1, hz - 1.1, up, { ...m, long: 'x' });
  K.c(x0 + 0.6, x1 - 0.4, y0, ym + 0.2, hz + 0.35, low, { long: 'x', st: o.lowSt || 'metal' });
  K.dia(x0 - 1.9, x0 + 0.2, (ym + y1) / 2 - 0.8, (y1 - ym) * 0.5, up);
}
// milled out of one piece of gunmetal: stepped at the back, a lip under it, a dark strip along the top (concept_rifle_00,
// concept_tomygun_00)
function milled(K, x0, x1, y0, y1, hz, o = {}) {
  K.c(x0 + 2.2, x1, y0 + 0.8, y1, hz, 'p', skin(K, { long: 'x', marks: o.marks, rivets: K.has('rivets') }));
  K.c(x0, x0 + 2.4, y0 + 1.4, y1 - 2.2, hz - 0.4, 'm', { long: 'y' });
  K.c(x0 + 4, x1 - 1.6, y0 - 0.4, y0 + 1, hz - 0.5, 'd', { long: 'x' });
  K.c(x0 + 3, x1 - 1, y1 - 0.2, y1 + 1.1, hz - 1.4, 'd', { long: 'x' });
  K.c(x1 - 2.6, x1 + 0.6, y0 + 0.4, y1 + 0.3, hz + 0.35, 'm', { long: 'y' });
}

// ------------------------------------------------------------------------------------------------- pistols
// the grip and what goes with it, as every pistol has them
function pistolGrip(K, x, y, o = {}) {
  const len = o.len || 13, rake = grip(K, x, y, o.kind, len, o);
  if (o.guard !== false) triggerGuard(K, o.gx === undefined ? x + 3.6 : o.gx, o.gy === undefined ? y : o.gy, o.guardMat);
  if (o.mag !== false) gripMagazine(K, x, y, rake, len, { w: o.w, hz: o.hz, out: K.pt.mag === 'long' ? 4 : o.flush ? -1.6 : 0 });
  K.at('fore', -1.5, -4, -3.4);
  return rake;
}

// concept_pistol_scrap_00: a square bar on its edge the length of it, rust-red at the breech and gunmetal before it, hung from a rail by dark
// posts; under it a rust frame round a black window, a block of dark wood, the end of a tube - and, silenced, a great pale can between two
// rings of orange
function shroudedPistol(K) {
  const L = roles(K), cy = 12.6, l = reach(K, 23), P = L.panel, x = { long: 'x' };
  K.den = 0.54;
  K.dia(-8, -3.8, 12.5, 3.2, 'm', { tone: -0.4 }); K.c(-5.1, -3, 7.6, 15.75, 3.6, 'd', { long: 'y', tone: 1 });
  K.dia(-3.2, 7, cy, 2.95, P, skin(K, { long: 'x' }));
  // the frame round the window, the bolt in that
  K.c(-3, 24.4, 7.6, 9.45, 3.6, P, skin(K, { long: 'x', tone: -0.7 })); K.c(-3, -1, 9.3, 12.7, 3.55, P, skin(K, { long: 'y' })); K.c(4.6, 12.5, 9.3, 12.7, 3.55, P, skin(K, { long: 'x' })); K.c(-1.2, 4.7, 9.3, 12.8, 3.2, 'd', { ...x, tone: 0.6 });
  both((s) => K.box(2.4, 9.9, s > 0 ? 3.1 : -3.5, 4.4, 12.2, s > 0 ? 3.5 : -3.1, 'm', { name: 'bolt', tone: -0.8 })); K.at('eject', 3, 11, 4);
  const S = K.pt.bar, B = ['std', 'long', 'short', undefined].includes(S) ? { x: 12 + l, y: cy, r: 2.85 } : barrel(K, 12, 12 + l, cy, 2.85, { bare: true, plain: true });
  K.dia(6.8, 12 + (['std', 'long', 'short', undefined].includes(S) ? l : 1), cy, 2.85, 'm', { tone: -0.2 });
  for (const a of [12.4, 22.1]) K.c(a, a + 2.05, 9.3, 15.9, 3, 'd', { long: 'y', tone: 0.8 });
  K.c(-2.3, 23.9, 15.7, 16.65, 1.9, 'd', { ...x, tone: 0.8 });
  // under it
  K.c(12.1, 22.2, 1.8, 7.7, 3.2, 'w', { long: 'x' }); K.c(22, 23.9, 1.6, 7.7, 2.85, 'm', { long: 'y', tone: -0.8 }); K.dia(23.7, 27.4, 5.85, 2.7, 'm', { tone: -0.2 });
  K.c(-2.8, 10.3, 5.8, 7.7, 3.3, 'm', { ...x, tone: -0.4 }); K.c(9.8, 12.2, 1.4, 7.6, 2.6, 'm', { long: 'y', tone: -0.6 }); K.c(2.4, 10.2, -0.9, 0.9, 0.8, 'm', { ...x, tone: -1 }); K.c(9.4, 11, -0.6, 2, 0.8, 'm', { tone: -1.4 }); K.c(3.9, 5.6, 2.4, 6, 0.6, 'd', { name: 'trigger', tone: 0.8 });
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, { ...B, y: cy + 0.1, fat: 2.45, long: 14 });
  pistolGrip(K, 2.18, 6.4, { guard: false, flush: true, edge: 'd', w: 1.45, hz: 2.3, len: 11.8, rake: -0.36 });
  if (K.pt.sgt === 'iron') { K.c(-1.6, 0.8, 16.5, 17.7, 1.2, 'd', { tone: 0.8 }); K.c(B.x + 0.3, B.x + 1.2, cy + 1.8, 18.7, 0.45, 'd', { tone: 0.6 }); K.at('sight', -1, 18.6); } else sight(K, -1, 23.4, 16.65);
  extras(K, -3, 12, 15.4, 7.6, 3.6);
}

// concept_pistol_scrap_01: one dark stepped casting from the hammer to the trigger, a ladder of a rail over a gunmetal barrel, a wooden pad
// under it, a broken ring at the foot of a wood-panelled grip - and, silenced, a pale can between two dark plates
function ladderPistol(K) {
  const cy = 11.3, l = reach(K, 19.5), e = 13.5 + l, ir = (o) => skin(K, { long: 'x', ...o });
  K.den = 0.54;
  K.c(-6.5, 14.7, 8.4, 15.95, 3.7, 'p', ir({ tone: -0.2 })); K.c(-9, -6.3, 11.4, 13.7, 3, 'p', ir({ tone: -0.8 })); K.c(-1.7, 9.5, 6.2, 8.5, 3.4, 'p', ir({ tone: -0.6 })); K.c(9.3, 13.2, 5.7, 8.5, 2.5, 'p', ir({ tone: -0.8 }));
  // (its slide: the strips along the top of it, the sight on them)
  K.c(-4.8, 14.5, 15.85, 17, 2.6, 'p', ir({ tone: -0.6, name: 'slide' })); K.c(-4.2, 14.1, 16.9, 17.95, 1.8, 'p', ir({ tone: -0.2, name: 'slide' })); K.c(-3.1, 0.7, 17.8, 18.4, 1.1, 'p', { name: 'slide' }); K.at('eject', 6, 17, 3.2);
  for (const x of [-2.6, 0.3, 13.3]) K.c(x, x + 1.2, 11.4, 15.9, 3.85, 'p', { long: 'y', tone: 1.4 });
  emblem(K, 7.6, 8.55, 3.65, 1.5, 'd', 'metal', 0.2, { tone: -1 });
  const S = K.pt.bar, B = ['std', 'long', 'short', undefined].includes(S) ? { x: e, y: cy, r: 3.05 } : barrel(K, 13.5, e, cy, 3.05, { bare: true, plain: true });
  if (B.x === e && B.r === 3.05 && ['std', 'long', 'short', undefined].includes(S)) K.dia(13.5, e, cy, 3.05, 'm', { tone: -1.5 });
  // the ladder: a strip on posts, daylight through it
  K.c(13.6, e - 1.8, 16.1, 17.2, 0.9, 'p', ir()); for (let x = 14; x < e - 2.6; x += 3.86) K.c(x, x + 1.9, cy + 2, 16.2, 0.9, 'p', { long: 'y', tone: -0.4 });
  K.c(15.2, 25.3, 7.1, 10.6, 2.5, 'w', { st: 'grain', long: 'x' }); K.c(25.2, 27.2, 6.1, 10.6, 2.6, 'd', { tone: 1.4 });
  K.box(-11.7, 13.6, -1, -10, 17.3, 1, 'd', { name: 'hammer', rot: [0, 0, -0.35], piv: [-11.7, 13.6, 0], tone: 1.2 }); K.c(-11, -8.8, 11.9, 13.4, 0.9, 'd', { name: 'hammer', tone: 0.6 });
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, { ...B, fat: 1.4, long: 16.2 });
  const x = 0.63, y = 6.6, len = 9.4, rake = pistolGrip(K, x, y, { kind: 'wood', edge: 'd', flush: true, guard: false, w: 3.1, len, rake: -0.35, calm: 1.6 }), t = { rot: [0, 0, rake], piv: [x, y, 0], long: 'y', tone: 0.8 }, f = y - len;
  for (const [a, b, c, d] of [[-4.4, -2.4, -7.2, -1.8], [-4.4, 0, -7.9, -5.9], [1, 3.1, -4.6, -1.8]]) K.box(x + a, f + c, -1.6, x + b, f + d, 1.6, 'd', t);
  K.c(2.3, 9.8, 0.2, 2.2, 0.9, 'p', ir({ tone: -0.4 })); K.c(7.8, 9.8, 2, 6, 0.9, 'p', { long: 'y', tone: -0.4 }); K.c(4, 5.7, 3.8, 6.4, 0.6, 'd', { name: 'trigger', tone: 0.8 });
  if (!K.pt.sgt || K.pt.sgt === 'none') { K.c(e - 3.2, e - 1.7, 17.1, 18.2, 0.8, 'p'); K.at('sight', -2, 19); } else onSlide(K, () => sight(K, -3, e - 2, 17.95), 13);
  extras(K, -5, 12, 15.95, 8.4, 3.7);
}

// concept_weapons_scrap_00, first: a slab-sided thing, plum panels in a copper frame, a black ribbed tube the length of it below
function slabPistol(K) {
  const L = roles(K), yb = 6, y1 = 18.4, x1 = 27 + (K.pt.bar === 'long' ? 6 : K.pt.bar === 'short' ? -6 : 0);
  framed(K, -7, x1, yb, y1, 4, { bands: x1 > 24 ? 2 : 1 });
  K.c(5.6, x1 - 1.4, yb - 4.4, yb + 0.4, 2.9, 'd', { st: 'ribbed', long: 'y' });
  slot(K, -1.6, 7, y1 - 4.6, 4);
  const B = barrel(K, x1 - 3, x1 + 2.4, y1 - 6, 3.4, { bare: true });
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  pistolGrip(K, 1, yb + 0.6, { gy: yb + 0.4 });
  for (const b of K.boxes) if (!b.name && b.a[1] > y1 - 1.6 && !b.dia) b.name = 'slide';
  onSlide(K, () => sight(K, -5, x1 - 2, y1 + 0.8));
  extras(K, -7, x1, y1, yb, 4);
}

// ... its hand-cannon: a square copper breech, a barrel as thick as a wrist, a great square mouth, a spring under it
function fatPistol(K) {
  const L = roles(K), yb = 5.6, cy = 11.6, r = 5.4, l = reach(K, 22), P = L.panel;
  K.c(-6, 9.6, yb + 3, cy + 5.6, 4.2, L.frame, skin(K, { long: 'x' })); K.c(-3.6, 7.6, cy + 5.4, cy + 6.6, 3, L.frame);
  K.c(-8, 21, yb, yb + 4, 3.4, P, skin(K, { long: 'x' }));
  K.dia(9, 9 + l, cy, r, P, { ...skin(K), ...BORE });
  K.dia(7.6, 10.6, cy, r + 0.8, L.frame);
  // the spring that takes the kick
  for (let i = 0; i < 4; i++) K.box(9.4 + i * 3.2, yb - 1.6, -3.7, 11.2 + i * 3.2, yb + 3, 3.7, L.frame, { rot: [0, 0, 0.35], piv: [10 + i * 3.2, yb + 1, 0] });
  slot(K, -4, 6, cy + 1.4, 4.2);
  muzzle(K, { x: 9 + l, y: cy, r: r - (K.pt.mz === 'brake' || K.pt.mz === 'none' ? 0.6 : 1.4) });
  pistolGrip(K, 0.8, yb + 0.6, { gy: yb });
  sight(K, -3, 5 + l, cy + 6.4);
  extras(K, -6, 9, cy + 5.6, yb, 4.2);
}

// ... a long slide on its edge, thick at the breech, over a wooden frame - a pale canister slung under its barrel
function edgePistol(K) {
  const L = roles(K), yb = 5.4, cy = 12.4, l = reach(K, 20), m = L.frame === 'd' ? 'p' : L.frame;
  K.dia(-7, 13, cy, 5.4, m, skin(K, { name: 'slide' })); K.dia(12.6, 13 + l, cy - 0.4, 3.9, m, { ...skin(K), ...BORE });
  K.dia(-9.4, -6.6, cy, 3, 'd', { name: 'slide' });
  K.c(-7, 13, yb - 0.4, cy - 3.2, 2.8, 'w', { st: 'grain', long: 'x' });
  if (K.pt.und === 'none' || !K.pt.und) {
    K.prism('x', 11, 24, [yb + 1.4, 0], 4.2, 'l', { st: 'metal' }); K.prism('x', 23.8, 26.4, [yb + 1.4, 0], 4.2, 'l', { st: 'metal' }, 2.6); K.prism('x', 9.4, 11.2, [yb + 1.4, 0], 2.8, 'd');
  } else K.c(12, 22, yb + 0.6, cy - 2.6, 2.4, 'w', { st: 'grain', long: 'x' });
  slot(K, -4, 7, cy + 1.4, 4);
  muzzle(K, { x: 13 + l, y: cy - 0.4, r: 3.3 });
  pistolGrip(K, 0.8, yb + 0.6, { kind: 'wood', gy: yb });
  onSlide(K, () => sight(K, -4, 4, cy + 4.6));
  K.c(11 + l, 12.4 + l, cy + 2.4, cy + 7, 0.5, m);
  extras(K, -7, 12, cy + 4.6, yb, 3.4);
}

// ... two square barrels one over the other, a diamond let into the breech, the trigger's lever a loop of links
function stackedPistol(K) {
  const L = roles(K), yb = 5, y1 = 15.6, l = reach(K, 21), P = L.panel, ys = [y1 - 2.8, y1 - 8.2];
  K.c(-3, 11, yb + 0.6, y1, 3.8, P, skin(K, { long: 'x' })); K.c(-6, -2.6, yb + 1.4, y1 + 1.2, 3.4, L.frame, skin(K));
  K.c(-1, 9, y1 - 0.2, y1 + 1.1, 1.8, 'd');
  for (const y of ys) {
    K.dia(10, 10 + l, y, 2.8, P, { ...skin(K), ...BORE });
    for (const t of [0.06, 0.5]) K.dia(10 + l * t, 10 + l * t + 4, y, 3.1, L.frame);
    K.dia(9 + l, 12.4 + l, y, 3.3, L.frame, BORE);
  }
  emblem(K, 4.6, (yb + y1) / 2 + 0.4, 3.6, 3.7, L.frame, 'metal', 0.9);
  K.at('muzzle', 13 + l, ys[0]);
  grip(K, -2, yb + 2, 'wood', 13, { rake: -0.62 });
  // the lever: links set corner to corner, down round the fingers and back to the grip
  for (const [x, y] of [[3.4, 3.6], [5.6, 1.6], [7.6, -0.6], [5.6, -2.6], [3.2, -4.4], [1.4, -6.8], [-1, -8.8], [-3.6, -8.2]]) K.gem(x, y, -0.55, 2.25, 1.1, L.frame);
  K.c(4.4, 8.6, yb - 0.6, yb + 1, 0.9, L.frame);
  K.c(1.4, 2.6, yb - 2.8, yb + 0.8, 0.5, 'm', { name: 'trigger' });
  gripMagazine(K, -2, yb + 2, -0.62, 12.6);
  K.box(-8.6, y1 + 0.2, -0.8, -5, y1 + 3.2, 0.8, 'd', { name: 'hammer' }); K.box(-7, y1 - 2, -0.8, -5, y1 + 1, 0.8, 'd', { name: 'hammer' });
  slot(K, -1.4, 8, y1 - 2.4, 3.8);
  sight(K, -1, 9 + l, y1 + 1.1);
  K.at('fore', -1.5, -4, -3.4);
  extras(K, -3, 11, y1, yb + 0.6, 3.8);
}

// ... a machine pistol: a ringed plum tube in a copper saddle, the magazine straight up a grip that stands upright
function uprightPistol(K) {
  const L = roles(K), yb = 6, cy = 12.8, l = reach(K, 9);
  tubed(K, -6, 19, yb, cy, 4.6, 3.4, { low: L.frame });
  K.c(5, 20, yb - 1.4, cy - 2.4, 3.1, L.panel, skin(K, { long: 'x' }));
  K.dia(-10.6, -7, cy, 1.3, L.frame); K.c(12.6, 16.6, cy + 2.6, cy + 5.4, 1.8, L.panel);
  const B = barrel(K, 18.6, 19 + l, cy - 0.6, 3.4, { bare: true, mat: L.panel });
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  pistolGrip(K, 0.6, yb + 1, { rake: -0.06, len: 13.4, gy: yb - 1 });
  slot(K, -2, 8, cy + 0.6, 3.6);
  sight(K, -4, 15, cy + 4.6);
  extras(K, -6, 18, cy + 4, yb, 3.4);
}

// the Consortium's sidearm: a copper box with a dark plate let in, its magazine before the trigger, a stepped barrel ringed twice
function boxPistol(K) {
  const L = roles(K), yb = 6, y1 = 16, cy = 12.4, l = reach(K, 20), P = skin(K);
  slab(K, -7, 16, yb, y1, 3.8, { marks: [[0.55, 0.3, 8, 5]] });
  K.box(-8.4, y1 - 2.6, -0.9, -4.4, y1 + 2.8, 0.9, 'm', { name: 'hammer', rot: [0, 0, 0.3], piv: [-5, y1 - 2, 0] });
  const B = barrel(K, 18.6, 18.6 + l, cy, 2.7);
  K.dia(21, 27, cy, 3.7, 'd'); K.dia(24, 26, cy, 4.4, L.band);
  muzzle(K, B);
  if (K.pt.mag === 'long') magazine(K, 8.4, 15, yb + 0.4, 'long');
  else { K.c(7.6, 16, yb - 5.6, yb + 0.6, 3, 'd', { name: 'mag', st: 'ribbed', long: 'y' }); K.c(6.9, 16.7, yb - 7.2, yb - 5.2, 3.5, L.cap, { name: 'mag' }); K.at('magwell', 11.8, yb); }
  slot(K, -2, 8, y1 - 3.4, 3.8);
  pistolGrip(K, 0.4, yb + 0.8, { mag: false, gy: yb + 0.6, len: 12.4 });
  sight(K, -5, 17 + l, y1 + 1.2);
  extras(K, -7, 16, y1, yb, 3.8);
}

// the Republic's service automatic: a serrated slide over a dark frame, the barrel's square bush at its mouth
function servicePistol(K) {
  const L = roles(K), yb = 6, y1 = 15.6, x1 = 25 + (K.pt.bar === 'long' ? 5 : K.pt.bar === 'short' ? -5 : 0), two = K.pat === 'two_tone' || K.pt.bdy % 2 === 1;
  K.c(-7.4, x1, y1 - 7, y1, 3.6, 'p', skin(K, { name: 'slide', long: 'x', marks: [[0.72, 0.18, 8, 3]] }));
  K.c(-6, x1 - 2, y1 - 0.2, y1 + 0.9, 2.2, 'm', { name: 'slide', long: 'x' });
  for (let i = 0; i < 3; i++) K.c(-6.4 + i * 2.6, -5.2 + i * 2.6, y1 - 6.6, y1 - 1, 3.95, 'd', { name: 'slide' });
  K.c(-4.4, x1 - 1.6, yb - 0.2, y1 - 6.8, 3.2, two ? 's' : 'd', { long: 'x' });
  K.c(9, x1 - 2.6, yb - 2.4, yb + 0.2, 2.5, two ? 's' : 'd', { long: 'x', st: K.pt.und === 'rail' ? 'ribbed' : 'metal' });
  const B = barrel(K, x1 - 4, x1 + (K.pt.bar === 'long' ? 7 : 2.6), y1 - 3.2, 2.9, { bare: true });
  K.dia(x1 - 0.4, x1 + 1.2, y1 - 3.2, 3.5, 'd');
  muzzle(K, B);
  pistolGrip(K, 0.6, yb + 1, { gy: yb, edge: two ? 's' : 'd' });
  K.box(-9, y1 - 4.4, -0.8, -6.4, y1 - 0.6, 0.8, 'm', { name: 'hammer' });
  onSlide(K, () => sight(K, -5.4, x1 - 2, y1 + 0.9));
  if (K.pt.und === 'light') under(K, 9, x1, yb - 2.4);
  K.at('eject', 8, y1 - 2, 3.8);
  extras(K, -5, x1 - 2, y1, yb, 3.6);
}

// concept_weapons_futuristic_00: a khaki body coming to a point behind, a lit screen in a steel surround, a steel rail over it
// that light shows through, copper round the barrel's neck - and a second, slanting pack before the trigger
function lanternPistol(K) {
  const L = roles(K), yb = 6, y1 = 15.6, cy = 11.4, l = reach(K, 9);
  K.c(-3, 19, yb, y1, 3.9, 'p', skin(K, { long: 'x' })); K.dia(-6.4, -2.6, cy - 0.4, 4.6, 'p');
  both((s) => { K.box(-0.6, yb + 1, s > 0 ? 3.7 : -4.5, 12.4, y1 - 1.2, s > 0 ? 4.5 : -3.7, 's'); K.box(1, yb + 2.4, s > 0 ? 4.4 : -4.8, 11, y1 - 2.8, s > 0 ? 4.8 : -4.4, 'g', { st: 'glow', name: s > 0 ? 'mag' : undefined }); });
  K.at('magwell', 6, yb + 4, 5);
  K.c(1, 20, y1 + 2.8, y1 + 4.8, 1.3, 's', { long: 'x' }); K.c(1, 5.6, y1 - 0.2, y1 + 3, 1.3, 's'); K.c(16.6, 21, y1 - 1, y1 + 3, 1.3, 's');
  K.dia(18.6, 19 + l, cy - 1, 3.6, 'p'); K.dia(21, 17.6 + l, cy + 0.4, 3.2, 'a');
  K.dia(17.6 + l, 21 + l, cy - 1, 4.2, 'a');
  const mz = K.pt.mz;
  if (mz === 'prong' || mz === 'suppressor' || mz === 'comp' || mz === 'coil_tip') muzzle(K, { x: 21 + l, y: cy - 1, r: 2.6 });
  else { K.dia(20.8 + l, 22.6 + l, cy - 1, 3.2, 'g', { st: 'crystal_glow' }); K.dia(22.4 + l, 24 + l, cy - 1, 2, 'g', { st: 'crystal_glow' }); K.at('muzzle', 24.4 + l, cy - 1); }
  // the pack: raked, three black claws at its foot
  const t = { rot: [0, 0, -0.24], piv: [13.4, yb, 0], long: 'y' };
  K.box(9.8, yb - 10.6, -2.6, 17, yb + 1, 2.6, 'p', { st: 'metal', ...t });
  for (const x of [10.4, 12.8, 15.2]) K.box(x, yb - 13 + (x === 12.8 ? -0.8 : 0), -0.8, x + 1.4, yb - 10.4, 0.8, 'd', t);
  grip(K, 0.6, yb + 0.8, null, 13); K.c(2.6, 9.6, yb - 7.6, yb - 6.2, 0.6, 'p', { long: 'x' }); K.c(4.2, 5.4, yb - 3.4, yb + 0.2, 0.5, 'd', { name: 'trigger' });
  horns(K, 13.4, y1);
  if (K.pt.sgt === 'holo' || K.pt.sgt === 'dot') sight(K, 5, 20, y1 + 4.8); else K.at('sight', 2, y1 + 6);
  K.at('fore', -1.5, -4, -3.4); K.at('eject', 8, y1 - 2, 4);
  extras(K, -3, 18, y1, yb, 3.9);
}

// ... its four-barrelled box: two rows of two square bores in a khaki jaw, a steel plate on the breech, a copper lug
function quadPistol(K) {
  const yb = 6.4, y1 = 18.4, l = reach(K, 8);
  K.c(-4, 13.4, yb, y1, 4.3, 'p', skin(K, { long: 'x' })); K.c(-6.4, -3.8, yb + 3.4, y1 - 3.4, 3.4, 'p'); K.c(-2, 10, y1 - 0.2, y1 + 1.2, 2.6, 'p');
  both((s) => K.box(3.6, yb + 1.4, s > 0 ? 4.1 : -4.8, 12.8, y1 - 1, s > 0 ? 4.8 : -4.1, 's'));
  both((s) => K.box(0.4, yb + 0.6, s > 0 ? 4.1 : -5.2, 3.8, y1 - 4, s > 0 ? 5.2 : -4.1, 'a'));
  for (const y of [yb + 3.2, y1 - 3]) both((s) => { K.box(12.8, y - 2.7, s > 0 ? 0.2 : -5, 13.4 + l, y + 2.7, s > 0 ? 5 : -0.2, 'p', { st: 'metal', long: 'x', ...BORE }); });
  K.c(13, 14 + l, yb - 0.6, yb + 0.8, 3.6, 's', { long: 'x' }); K.c(6, 12, yb - 2.4, yb + 0.2, 2.4, 'p');
  K.at('muzzle', 14 + l, (yb + y1) / 2);
  K.box(-8.6, y1 - 3.6, -1.2, -5.4, y1 + 1.8, 1.2, 's', { rot: [0, 0, 0.35], piv: [-6, y1 - 3, 0], name: 'hammer' });
  pistolGrip(K, 0.4, yb + 0.8, { gy: yb - 0.6 });
  slot(K, -2.6, 0.2 + 7, y1 - 2.2, 4.3, { gem: true });
  horns(K, 1.6, y1 + 1.2);
  sight(K, -1, 12, y1 + 1.2);
  extras(K, -4, 13, y1, yb, 4.3);
}

// ... its machine pistol: copper windings round the breech, the bolt a steel diamond, brackets of black wire round the mouth
function coilPistol(K) {
  const yb = 6, y1 = 14.6, l = reach(K, 7);
  K.c(-9, 19, yb, y1, 3.8, 'p', skin(K, { long: 'x' })); K.c(-12.6, 14, y1 - 1.6, y1 + 0.8, 2.7, 'p', { long: 'x' }); K.c(-11.4, -8.6, yb + 2.4, y1 - 1.4, 3, 'p');
  for (let i = 0; i < 3; i++) K.c(-7.4 + i * 3.8, -5 + i * 3.8, yb - 0.4, y1 + 0.5, 4.4, 'a', { long: 'y' });
  K.c(12, 20.4, yb - 6, y1 - 4, 3.3, 'p', skin(K)); slot(K, 4.4, 14, yb + 4.4, 3.8, { gem: true, mat: 's' });
  K.dia(18.6, 20.4 + l * 0.4, yb + 5, 4.6, 'a', BORE);
  muzzle(K, { x: 20.4 + l * 0.4, y: yb + 5, r: 2.6 });
  pistolGrip(K, 0.6, yb + 0.8, { rake: -0.04, len: 14, guard: false });
  K.c(3.4, 12.4, yb - 5.4, yb - 3.8, 0.7, 'p', { long: 'x' }); K.c(5, 6.2, yb - 3.2, yb + 0.2, 0.5, 'd', { name: 'trigger' });
  horns(K, 9.4, y1);
  sight(K, -4, 18, y1 + 0.8);
  K.at('fore', 14, yb - 4, -3.6);
  extras(K, -9, 18, y1, yb, 3.8);
}

// concept_weapons_hiddencivil_00: a swollen body of old gold, its foot falling away to the grip, a steel block under a gold
// barrel with slats of steel over it - the magazine raked behind the hand
function keeperPistol(K) {
  const yb = 5.4, y1 = 15.4, cy = 12, l = reach(K, 14);
  K.c(-9, 9, yb + 3, y1, 4, 'p', skin(K, { long: 'x' })); K.c(-7, 8, yb + 0.6, yb + 3.2, 3.6, 'p', skin(K, { long: 'x' })); K.c(-4.6, 6, yb - 1, yb + 0.8, 3.1, 'p'); K.c(-6.4, 7, y1 - 0.2, y1 + 1.2, 2.8, 'p', { long: 'x' });
  K.box(-12, y1 - 5, -1.4, -8.6, y1 + 0.6, 1.4, 's', { rot: [0, 0, 0.3], piv: [-9, y1 - 4, 0], name: 'hammer' });
  slot(K, -7.4, 2.4, y1 - 3.8, 4, { gem: true, mat: 's' });
  const B = barrel(K, 9, 9 + l, cy, 2.9, { bare: true });
  K.c(8.6, 6.6 + l, yb + 1, cy - 1.6, 3.2, 's', { long: 'x' });
  rib(K, 9, 7 + l, cy + 1.6, cy + 4.6, 's', 1.6);
  muzzle(K, B);
  grip(K, 1.6, yb + 0.4, null, 12.6); triggerGuard(K, 5, yb - 0.6);
  // the magazine: raked with the grip, behind it
  const t = { name: 'mag', rot: [0, 0, -0.32], piv: [-5, yb, 0] };
  K.box(-8.4, yb - 12, -2.3, -3, yb + 1.4, 2.3, 'd', { st: 'ribbed', long: 'y', ...t }); K.box(-9.2, yb - 13.8, -2.8, -2.2, yb - 11.8, 2.8, 'd', t);
  K.at('magwell', -5.6, yb);
  horns(K, -2.6, y1 + 1);
  sight(K, -5.6, 8 + l, y1 + 1.2);
  K.at('fore', -1.5, -4, -3.4);
  extras(K, -9, 9, y1, yb, 4);
}

// ... another: a wheel of black and steel plates at the breech, the magazine clamped in steel before the trigger
function wheelPistol(K) {
  const yb = 6, y1 = 16, cy = 12.4, l = reach(K, 12);
  for (let i = 0; i < 4; i++) K.dia(-9 + i * 3.4, -5.6 + i * 3.4, cy - 0.4, i % 2 ? 6 : 5.5, i % 2 ? 's' : 'd');
  K.dia(-10.4, -8.8, cy - 0.4, 3.6, 'd'); K.c(-6, 7, y1 - 0.6, y1 + 1, 2.2, 'p', { long: 'x' });
  K.c(3.6, 10, yb + 0.6, y1, 3.6, 'p', skin(K, { long: 'x' })); K.c(9.4, 20, cy - 4.4, cy - 1.6, 3.4, 's', { long: 'x' });
  const B = barrel(K, 9.4, 10 + l, cy + 0.6, 3, { bare: true });
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  K.c(-3, 6, yb - 0.6, yb + 3, 2.9, 'p', { long: 'x' });
  grip(K, 0.6, yb + 0.8, null, 13); triggerGuard(K, 4.2, yb);
  magazine(K, 12, 18.6, yb + 1.6, K.pt.mag === 'long' ? 'long' : 'box'); K.c(10.6, 20.4, yb - 1.2, yb + 0.8, 3.2, 's', { long: 'x' }); K.c(9.6, 11.4, yb - 1.2, cy - 2, 3.2, 's');
  slot(K, 4, 9.8, y1 - 2.4, 3.6, { gem: true, mat: 's' });
  horns(K, 4, y1);
  sight(K, -5, 8 + l, y1 + 1);
  K.at('fore', -1.5, -4, -3.4);
  extras(K, -4, 10, y1, yb, 3.8);
}

// the lock of a flintlock on its side at (x, y), z out from the middle: a square plate on its corner, a hole at its heart, its edge bright, a
// second behind it; the hammer a straight bar up and back from it, hooked over at the end; the pan before it (concept_blunderbust_00)
function flintLock(K, x, y, z, r = 4.6) {
  const d = 3 / (r * Math.SQRT2);                                                // (three texels to a side of it)
  emblem(K, x + r * 0.79, y + r * 0.16, z - 1.6, r, 'm', 'metal', 1, { tone: -0.4, den: d }); emblem(K, x, y, z - 0.7, r + 0.06, 'l', 'metal', 0.9, { tone: 1, den: d }); emblem(K, x, y, z + 0.1, r, 'm', 'stud', 0.35, { den: d });
  const w = r * 0.2, bx = x - r * 1.98, by = y + r * 1.18, t = { name: 'hammer', st: 'metal', rot: [0, 0, -Q4], piv: [bx, by, 0] };
  for (const s of [1, -1]) for (const [x0, y0, x1, y1] of [[0, -w, r * 1.5, w], [-0.05, w - 0.05, w * 2, w * 4]]) K.box(bx + x0, by + y0, s > 0 ? z - 1.2 : -z, bx + x1, by + y1, s > 0 ? z : -z + 1.2, 'm', { ...t, long: 'x', tone: 0.2 });
  // the pan and its steel, ahead of it
  if (r < 6) { K.box(x + r * 0.5, y + r * 0.7, z - 0.4, x + r * 1.3, y + r * 0.7 + 1.6, z + 1.2, 'm'); K.box(x + r * 1.1, y + r * 0.7 + 1, z - 0.2, x + r * 1.36, y + r * 0.7 + 4, z + 1, 'l'); }
}

// an old maker's pistol: one ball down the muzzle; walnut the length of it, the grip curled down to a brass cap
function flintlock(K) {
  const yb = 4.6, cy = 9.4, l = 25 + Math.floor(K.r() * 6), brass = K.spec.pk === 'old_walnut_iron' ? 'l' : 'a';
  K.wedge(-7, 5, [yb - 5.6, yb + 3.4, 2.6], [yb - 1, yb + 4.4, 2.9], 'w', { st: 'grain' });
  K.c(4.6, 6 + l * 0.72, yb - 1, yb + 3.4, 2.6, 'w', { st: 'grain', long: 'x' });
  K.box(-5.6, yb - 12, -2.5, 0, yb - 1.4, 2.5, 'w', { st: 'grain', long: 'y', rot: [0, 0, -0.42], piv: [-2.6, yb - 2, 0] });
  K.box(-6.6, yb - 14.6, -3.1, 1.2, yb - 11.4, 3.1, brass, { rot: [0, 0, -0.42], piv: [-2.6, yb - 2, 0] });
  K.dia(3, 5 + l, cy, 3, 'l', BORE); K.dia(5 + l, 7 + l, cy, 3.5, brass, BORE);
  for (const t of [0.3, 0.66]) K.c(5 + l * t, 7 + l * t, yb - 1.4, cy + 1.2, 3, brass);
  K.c(1, 4.4, cy + 0.6, cy + 3, 1.3, 'm');
  flintLock(K, 1.4, yb + 2.6, 2.8, 3.8);
  K.c(9, 7 + l * 0.86, yb - 2.2, yb - 1.1, 0.6, 'm', { name: 'rod' });
  K.at('muzzle', 7.4 + l, cy);
  triggerGuard(K, 1.6, yb - 0.6, brass === 'a' ? 'a' : 'm');
  K.at('grip', 0, 0, 0); K.rake = -0.7; K.at('sight', 2, cy + 4.4); K.at('fore', -1.5, -4, -3.4); K.at('eject', 4, cy + 3);
  K.c(3 + l, 4 + l, cy + 2, cy + 4.2, 0.5, brass);
  if (K.has('engraving') || K.has('inlay')) emblem(K, 12, yb + 1.2, 2.5, 1.7, 'a', 'crystal', 0.6);
}

GUNS.pistol = (K) => {
  const pk = K.spec.pk;
  if (K.f === 'oldworld') return flintlock(K);
  if (K.pt.bar === 'twin') return K.f === 'neon' ? quadPistol(K) : stackedPistol(K);
  if (K.f === 'scrap') {
    return design(K, pk === 'scrap_rust' ? [shroudedPistol, slabPistol, shroudedPistol, fatPistol, edgePistol] : pk === 'scrap_bare' ? [ladderPistol, edgePistol, ladderPistol, shroudedPistol, stackedPistol]
      : [slabPistol, fatPistol, edgePistol, stackedPistol, uprightPistol, shroudedPistol]);
  }
  if (K.f === 'foundry') return design(K, [boxPistol, edgePistol, boxPistol, servicePistol]);
  if (K.f === 'neon') return design(K, [lanternPistol, quadPistol, coilPistol]);
  if (K.f === 'relic') return design(K, [keeperPistol, wheelPistol]);
  return servicePistol(K);
};

// ------------------------------------------------------------------------------------------------- revolvers
// concept_weapons_scrap_00: a square frame standing round an eight-sided cylinder, a ladder of a rail over the barrel
GUNS.revolver = (K) => {
  const L = roles(K), old = K.f === 'oldworld', f = L.frame === 'd' ? 'p' : L.frame, yb = 5.4, cy = 11.4, R = 4.6, l = reach(K, old ? 21 : 18);
  const o = skin(K);
  // the frame: behind the cylinder, before it, over it and under it
  K.c(-6.6, -2.4, yb, cy + 6, 3.4, f, o); K.c(8.6, 13, yb, cy + 5.4, 3.4, f, o);
  K.c(-3, 9.4, yb - 0.4, cy - 4.4, 3, f, { ...o, long: 'x' });
  if (!old) K.c(-5, 11, cy + 4.6, cy + 6.6, 2.4, f, { ...o, long: 'x' });
  K.prism('x', -2, 8.2, [cy, 0], R, L.collar === 'p' || old ? 'm' : 'd', { name: 'cyl', st: old ? 'metal' : 'slots' });
  K.prism('x', -2.6, 8.8, [cy, 0], 1.2, 'm', { name: 'cyl' });
  K.at('cylAxis', 3, cy, 0); K.at('magwell', 3, cy, -(R + 5));                    // (it swings out to the left, to the left hand)
  const m = L.bar, by = cy + (old ? 1.8 : 0.6);
  const B = barrel(K, 12.6, 12.6 + l, by, 3, { mat: m, bare: true });
  K.c(12.6, 12.6 + l * 0.7, yb + 0.6, by - 1.8, 1.9, old ? 'm' : K.f === 'scrap' ? 'w' : 'd', { st: K.f === 'scrap' ? 'grain' : 'metal', long: 'x' });
  if (!old && K.pt.bar !== 'short' && (K.f === 'scrap' || K.pt.bdy % 2 === 0)) rib(K, 11, 10.6 + l, by + 2, cy + 6, f, 0.9);
  muzzle(K, B);
  grip(K, 0.2 - 2.4, yb + 1, K.pt.grp || 'wood', 12.6, old ? { rake: -0.46, edge: 'm' } : {});
  triggerGuard(K, 1.8, yb, old ? 'a' : undefined);
  K.box(-8.8, cy + 2.2, -0.9, -5.8, cy + 7.6, 0.9, 'm', { name: 'hammer', rot: [0, 0, 0.35], piv: [-6, cy + 3, 0] });
  sight(K, old ? -5 : -4, 11 + l, old ? cy + 6 : cy + 6.6);
  extras(K, -6, 12, cy + 5.4, yb, 3.4);
  K.at('fore', -1.5, -4, -3.4); K.at('eject', 3, cy + 3, 4);
};

// ------------------------------------------------------------------------------------------------- machine pistols and submachine guns
// concept_tomygun_00: gunmetal and walnut, a pale barrel, an open cage on its end, the drum under the front of the receiver
function trenchGun(K) {
  const yb = 5.1, y1 = 15.6, x0 = 1.8, x1 = 24.3, cy = 12.65, l = 25, mg = K.pt.mag || 'drum', drum = mg === 'drum';
  K.den = 0.44;
  // the receiver: its foot higher behind, a rail along it running on over the barrel's root
  K.c(x0, x1, yb + 1.6, y1, 3.9, 'p', skin(K, { long: 'x', calm: 1.5, rivets: K.has('rivets') })); K.c(x0 + 6.4, x1, yb, yb + 1.8, 3.9, 'p', skin(K, { long: 'x', tone: -0.4 })); K.c(x0 - 0.6, x1 + 1.7, y1 - 0.2, y1 + 1.1, 2.4, 'd', { long: 'x' }); K.c(x1 - 2, x1 + 0.6, yb + 1, y1 + 0.2, 4.2, 'm', { long: 'y', tone: -0.4 });
  slot(K, 5.7, 15.9, y1 - 3.7, 3.9, { h: 2.4, mat: 'm', flush: true });
  const save = K.pt.bar;
  if (!['finned', 'vented', 'heavy', 'shroud'].includes(save)) K.pt.bar = 'std';
  const B = barrel(K, x1, x1 + l, cy, 3.3, { mat: 'l', plain: true, tone: -0.6 });
  K.pt.bar = save;
  K.dia(x1 + l - 1.2, x1 + l + 0.8, cy, 4.75, 'l', { tone: 0.5 });
  if (!K.pt.mz || K.pt.mz === 'none') K.pt.mz = 'comp';
  if (K.pt.mz === 'comp') {
    // its muzzle an open cage of black iron
    const x = x1 + l + 0.8;
    cage(K, x, x + 11, cy, 5.4, 'd', { ring: 3.4, front: 2.1, rail: 2.5, tone: -1.8 }); K.dia(x + 10.8, x + 13, cy, 3.95, 'd', { ...BORE, tone: -1.4 }); K.at('muzzle', x + 13.4, cy);
  } else muzzle(K, B);
  K.c(x1 + (drum ? 2.6 : 0.4), x1 + 12, yb - 2.8, yb + 2.2, 3, 'w', { st: 'grain', long: 'x' }); K.c(x1 + 0.6, x1 + 14, yb + 2, yb + 3.4, 3.2, 'd', { long: 'x' }); K.c(x1 + 11.8, x1 + 14, yb - 2.9, yb + 2.4, 3.2, 'd'); K.at('fore', x1 + 8, yb - 2, -3.6);
  // the gas rod, back from a block under the barrel
  K.dia(x1 + 13.6, x1 + 23, yb + 0.2, 1.5, 'l'); K.c(x1 + 21.9, x1 + 23.7, yb + 1, cy - 1.8, 1.2, 'd', { tone: 1 }); K.dia(x1 + 22.4, x1 + 24.7, yb + 0.2, 2.35, 'd', { tone: 0.8 });
  grip(K, 1, yb + 1.2, 'wood', 17.4, { rake: -0.312, w: 2.6, calm: 1.6 }); triggerGuard(K, 4, yb + 1.4);
  if (mg === 'pan') magazine(K, 8, 16, yb, 'pan'); else if (drum) {
    // the drum: a round of steel plates slung along it, its edges taken off
    const c = -2.1, n = { name: 'mag', st: 'metal', long: 'x' };
    K.prism('x', 11.2, 23.7, [c, 0], 7.6, 'm', { ...n, tone: -1.7 }); K.prism('x', 13, 21.7, [c, 0], 8.1, 'm', { ...n, tone: -1.3 }); K.c(12.6, 18.6, yb - 3, yb + 0.4, 2.8, 'd', { name: 'mag' }); K.at('magwell', 16.2, yb);
  } else magazine(K, 12, 20, yb + 0.6, mg);
  // (the butt a frame of dark wood, a paler board laid across it at a slant)
  if (['fold', 'wire', 'skeletal'].includes(K.pt.stk)) stock(K, x0, y1 - 1.8, K.pt.stk); else { stock(K, x0, y1 - 1.8, 'wood'); turned(K, -26.2, -2.4, 17.4, 5.6, 3.4, Q8, 'w', { st: 'grain', tone: 0.7 }); }
  sight(K, x0 + 3.2, x1 - 3.4, y1 + 1.1);
  if (K.pt.und === 'foregrip' || K.pt.und === 'light') under(K, x1 + 2, x1 + l, yb - 2.8);
  extras(K, x0 + 2, x1, y1, yb + 1.8, 3.9);
}

// square barrels in a cross round a spindle, a copper block clamped on each at every one of `at`, four bored blocks at the mouth
// (concept_minigun_00, concept_steampunk_00).  o: w how long a clamp is, k how far it stands out from its barrel, out how much further apart
// the end blocks are, end their length, sp the spindle's half width, nose how far it comes out in front
function cross(K, x0, x1, cy, R, b, f, m, at, o = {}) {
  const d = o.den ? { den: o.den } : {}, out = o.out || 0, w = o.w || 3.6, k = o.k || 0.95, B = b + k;
  for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
    const y = u * R, z = v * R, blk = (a, c, e, q) => K.box(a, cy + y + u * e - B, z + v * e - B, c, cy + y + u * e + B, z + v * e + B, f, { st: 'metal', even: 0.86, calm: 1.15, tone: 0.5, name: o.name, ...q, ...d });
    K.box(x0, cy + y - b, z - b, x1 - 0.5, cy + y + b, z + b, m, { st: 'metal', long: 'x', name: o.name, tone: o.tone, calm: 1.4, ...d });
    for (const x of at) blk(x, x + w, 0);
    blk(x1 - (o.end || 5.2), x1, out, BORE);
  }
  // the block at their ends is one piece; the spindle runs out of it
  K.c(x1 - (o.end || 5.2) + 0.2, x1 - 0.05, cy - R, cy + R, B - 0.2, f, { st: 'metal', name: o.name, ...d }); K.box(x1 - (o.end || 5.2) + 0.2, cy - B + 0.2, -R, x1 - 0.05, cy + B - 0.2, R, f, { st: 'metal', name: o.name, ...d });
  const sp = o.sp || 2.5, n = o.nose === undefined ? 4.4 : o.nose;
  if (o.edge) K.dia(x0, x1 + n, cy, sp + 0.2, 'd', { st: 'metal', name: o.name, ...d }); else K.c(x0, x1 + n, cy - sp, cy + sp, sp, 'd', { st: 'metal', long: 'x', name: o.name, ...d });
}

// concept_steampunk_00: a copper breech with two square ports, a boiler of black iron ringed in copper, a cross of clamps round the
// muzzle - and slung beneath on its pipes the canister it feeds from
function steamGun(K) {
  const yb = 7.6, cy = 14.4, x1 = 34.4, cu = (o) => ({ st: 'metal', long: 'x', ...o }), ir = { st: 'metal', long: 'x' };
  K.den = 0.56;
  // the breech: a long box of copper, a plate let into its side, black windows; the bar it is all built on
  K.c(-15, 9, yb + 0.4, yb + 12.4, 4.8, 'p', cu({ marks: [[0.2, 0.2, 7, 5]] })); K.c(-12.9, 9, yb + 12.2, yb + 14, 3.6, 'p', cu()); K.c(-2.3, 5.8, yb + 0.6, yb + 11.4, 5.4, 'p', cu({ long: 'y', marks: [[0.55, 0.36, 5, 3.6]] }));
  K.c(-16.8, -11, yb - 1.7, yb + 0.2, 4.6, 'd', ir); K.c(-11.2, 30, yb - 3.3, yb + 0.1, 5.2, 'd', { ...ir, tone: 0.8 });
  // the boiler: two drums and a copper hoop between them, each built round out of three slabs
  const drum = (a, b, R, m, o) => { K.c(a, b, cy - R, cy + R, R * 0.36, m, o); K.c(a + 0.05, b - 0.05, cy - R * 0.8, cy + R * 0.8, R * 0.7, m, o); K.c(a, b, cy - R * 0.37, cy + R * 0.37, R, m, o); };
  drum(8.8, 21.8, 9.6, 'm', ir); drum(21.6, 24.8, 8.8, 'p', cu()); K.c(21.7, 24.7, cy - 6, cy + 6, 8.6, 'p', cu({ long: 'y' })); drum(24.6, 34, 9, 'm', ir); K.c(-1.6, 10.6, cy + 7, cy + 9, 2.4, 'd', ir);
  const l = 26;
  cross(K, 33.4, x1 + l, cy, 5.35, 2.55, 'p', 'm', [x1, x1 + 10.4], { out: 0.95, edge: true });
  K.at('muzzle', x1 + l + 4.8, cy);
  // the canister on its edge between two copper collars, and its pipe-work (it comes away whole)
  const t = { name: 'mag' }, c = -6;
  K.dia(19.4, 37.4, c, 6.2, 'l', { ...t, st: 'metal' }); K.dia(17.6, 19.6, c, 5.05, 'p', t); K.dia(37.2, 39.6, c, 5.05, 'p', t); K.dia(13.6, 17.8, c, 2.7, 'd', t);
  K.c(39.4, 44.4, c - 2.8, c + 3, 3, 'd', { ...t, tone: 0.8 }); K.c(44, 49.2, c - 4, c + 4, 3.5, 'p', { st: 'metal', ...t });
  K.c(14.6, 17.4, c + 1.6, yb - 2, 1.6, 'd'); K.c(15, 24.6, yb - 7, yb - 3, 3, 'm', { ...ir, tone: -0.6 }); K.c(13.2, 15.2, yb - 7.1, yb - 3, 3.2, 'p'); K.c(24.4, 27.4, yb - 7.1, yb - 3, 3.2, 'p');
  K.dia(27, 30.4, 2.9, 2.3, 'd', { tone: 0.8 }); K.dia(30, 45.4, 2.9, 1.35, 'l'); K.dia(45, 48.4, 2.7, 2.3, 'd', { tone: 0.8 }); K.c(45.4, 47.8, c + 3.8, 1.4, 1.2, 'd');
  K.at('magwell', 28, yb - 4); K.at('fore', 21, c - 3.4, -4.4);
  grip(K, 1.8, yb - 3.2, 'wood', 13, { edge: 'd', w: 1.4 }); K.c(5.4, 7.2, yb - 8.3, yb - 3, 0.6, 'm', { name: 'trigger' }); K.c(3.6, 11.6, yb - 11.8, yb - 10, 0.8, 'd', { long: 'x' }); K.c(11.4, 13.2, yb - 11, yb - 3, 1, 'd');
  // the butt: a tall slab of oxblood wood on a copper-ringed brace, a pipe below it
  K.c(-33.6, -26.9, 0, 19.1, 4.44, 'w', { st: 'grain', long: 'y' }); K.c(-32.4, -27.2, -1.7, 0.2, 4, 'w', { st: 'grain', tone: -1 }); K.c(-35, -33.4, 1.1, 18.3, 3.9, 'd');
  K.dia(-27.2, -25.4, 13.1, 4.8, 'p', { tone: 0.4 }); K.dia(-25.6, -18, 13.1, 3.7, 'm'); K.dia(-18.6, -14.6, 13.1, 4.8, 'p', { tone: 0.4 });
  K.c(-27, -25, 1.8, 6, 1.7, 'p'); K.c(-25.1, -18.6, 2.8, 5.2, 1.2, 'd', { tone: 1.4 }); K.c(-19, -13.5, 1.6, 5.5, 1.5, 'p', cu()); K.c(-13.7, -11, 1.6, 4, 1.4, 'p', cu());
  K.at('stock', -35, yb + 2);
  sight(K, -10, x1, yb + 14);
  K.at('eject', -8, yb + 9, 4.8);
  extras(K, -13, 6, yb + 12.4, yb + 1, 4.8);
}

// concept_weapons_scrap_00: the ringed tube again, a plum well before the trigger, a black stick of a magazine
function tubeGun(K) {
  const L = roles(K), yb = 6, cy = 13, x0 = -8, x1 = 18, l = reach(K, 13);
  tubed(K, x0, x1, yb, cy, 4.8, 3.4);
  K.c(6.6, 15.6, yb - 3, cy - 2, 3.2, L.panel, skin(K)); K.c(15, 28, yb + 0.4, cy - 3, 3, L.frame, skin(K, { long: 'x' })); K.c(12.4, 16, cy + 3, cy + 6, 1.8, L.panel);
  const top = K.pt.mag === 'pan' || K.pt.bdy === 3;
  const B = barrel(K, x1 - 0.4, x1 + 6 + l, cy - 0.4, 3.5, { bare: true, mat: L.panel });
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  if (top && K.pt.mag !== 'pan') topMagazine(K, 4, 11, cy + 4.6);
  else if (K.pt.mag === 'pan') magazine(K, 2, 10, yb, 'pan');
  else magazine(K, 7.8, 14.4, yb - 2.4, K.pt.mag);
  grip(K, 0.4, yb + 0.8, null, 13); triggerGuard(K, 3.8, yb + 0.2);
  slot(K, -4, 6, cy + 1, 4, {});
  K.at('fore', 22, yb + 1, -3.4);
  stock(K, x0, cy + 2, K.pt.stk);
  sight(K, x0 + 2, 14.6, cy + 4.8);
  under(K, 16, x1 + 6 + l, yb + 0.4);
  extras(K, x0 + 2, x1, cy + 4, yb, 3.4);
}

// ... a slab of plum on a copper lower, the magazine boxed in its frame, a slot and bolt, wood and copper round the barrel's root
function frameGun(K) {
  const L = roles(K), yb = 6, y1 = 17.6, x0 = -9, x1 = 17, cy = 12.4, l = reach(K, 14), alt = K.pt.bdy % 2 === 1;
  split(K, x0, x1, yb, yb + 3.4, y1, 3.9, L.panel, L.frame);
  slot(K, 2.6, 13, y1 - 6, 3.9);
  // the fore-end: wood between copper bands
  K.c(x1 - 0.6, x1 + 2, yb + 1, y1 - 0.4, 4, L.frame, skin(K)); K.c(x1 + 1.6, x1 + 12, yb + 1.8, y1 - 1.6, 3.5, alt ? L.panel : 'w', alt ? skin(K, { long: 'x' }) : { st: 'grain', long: 'x' });
  K.c(x1 + 11.4, x1 + 14, yb + 1, y1 - 1, 3.9, L.frame, skin(K)); K.c(x1 + 1.6, x1 + 12, cy - 0.7, cy + 0.7, 3.8, alt ? L.frame : 'd', { long: 'x' });
  K.at('fore', x1 + 7, yb + 2, -4);
  const B = barrel(K, x1 + 13.4, x1 + 14 + l, cy, 3.3, { bare: true });
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  if (alt) K.dia(x1 + 13.6, x1 + 22, yb + 1.6, 1.4, L.frame);
  if (K.pt.mag === 'box') {
    // (framed, as the sheet's second has it)
    K.c(7, 9, yb - 5.4, yb + 0.6, 3.3, L.frame); K.c(17.4, 19.8, yb - 5.4, yb + 1.4, 3.3, L.frame); K.c(8.8, 17.6, yb - 7, yb + 0.4, 2.7, 'd', { name: 'mag', st: 'ribbed', long: 'y' }); K.c(8.2, 18.2, yb - 8.6, yb - 6.6, 3.2, 'd', { name: 'mag' }); K.at('magwell', 13, yb);
  } else magazine(K, 8.6, 16.4, yb + 0.4, K.pt.mag);
  grip(K, 0.4, yb + 0.8, null, 13); triggerGuard(K, 3.8, yb + 0.4);
  stock(K, x0, y1 - 2, K.pt.stk);
  sight(K, x0 + 3, x1 + 12.6, y1);
  under(K, x1 + 1, x1 + 14 + l, yb + 1);
  extras(K, x0, x1, y1 - 1.6, yb, 3.9);
}

// the Republic's: milled gunmetal, a dark hand-guard with openings in it, a short barrel, a magazine before the guard (or up
// the grip of the compact)
function patrolGun(K) {
  const L = roles(K), yb = 6, y1 = 16.6, x0 = -8, x1 = 18, cy = 12.4, l = reach(K, 11), compact = K.pt.bdy === 2;
  milled(K, x0, x1, yb, y1, 3.7);
  slot(K, 2, 12, y1 - 3.6, 3.7, { mat: 'm' });
  K.c(x1 + 0.4, x1 + 13, yb + 1.4, y1 - 1.4, 3.3, L.fore === 'w' ? 'w' : 's', { st: L.fore === 'w' ? 'grain' : 'metal', long: 'x', marks: L.fore === 'w' ? null : [[0.12, 0.4, 3, 5], [0.5, 0.4, 3, 5], [0.88, 0.4, 3, 5]] });
  K.c(x1, x1 + 12.4, y1 - 1.6, y1 + 0.2, 2.1, 'd', { st: 'ribbed' }); K.c(x1 + 12.4, x1 + 14.4, yb + 1, y1 - 0.8, 3.6, 'd');
  K.at('fore', x1 + 7, yb + 2, -3.8);
  const B = barrel(K, x1 + 14, x1 + 14 + l, cy, 2.6, { bare: true });
  muzzle(K, B);
  const rake = grip(K, 0.4, yb + 0.8, null, 13); triggerGuard(K, 3.8, yb + 0.4);
  if (compact && ['box', 'long'].includes(K.pt.mag)) gripMagazine(K, 0.4, yb + 0.8, rake, 13, { out: K.pt.mag === 'long' ? 6 : 1.4 });
  else { K.c(8.4, 17, yb - 1.6, yb + 1.2, 3, 'd'); magazine(K, 9.6, 15.8, yb - 1, K.pt.mag); }
  stock(K, x0, y1 - 2.2, K.pt.stk || 'wire');
  sight(K, x0 + 4, x1 + 11.6, y1 + 1.1);
  under(K, x1 + 1, x1 + 14 + l, yb + 1.4);
  extras(K, x0 + 2, x1, y1, yb + 0.8, 3.7);
}

// the Neonworks': windings at the breech, a slanting steel magazine well, a khaki hood, wire round the mouth
// (concept_weapons_futuristic_00)
function neonGun(K) {
  const yb = 6, y1 = 15.6, cy = 11, l = reach(K, 12), x0 = -9;
  K.dia(x0 - 3, x0 + 0.4, cy - 0.4, 4.4, 'p'); K.c(x0, 12, yb, y1, 3.8, 'p', skin(K, { long: 'x' }));
  for (let i = 0; i < 3; i++) K.c(x0 + 1.2 + i * 3.6, x0 + 3.4 + i * 3.6, yb - 0.5, y1 + 0.5, 4.4, 'a', { long: 'y' });
  slot(K, 3, 11.6, cy + 0.8, 3.8, { gem: true, mat: 's' });
  // the hood, a copper plate let into it, its front edge taken off
  K.wedge(11.6, 28, [yb + 1, y1 + 3, 4.2], [yb + 1, y1 + 3, 4.2], 'p', skin(K)); K.wedge(28, 33, [yb + 1, y1 + 3, 4.2], [yb + 1.6, y1 - 1, 3.4], 'p', skin(K));
  both((s) => K.box(14, yb + 4.4, s > 0 ? 4 : -4.6, 25.6, yb + 10, s > 0 ? 4.6 : -4, 'a', { long: 'x' }));
  K.c(9, 37, yb - 2.2, yb + 1.4, 3, 's', { long: 'x' }); K.wedge(16, 27, [yb - 6, yb - 2, 2.6], [yb - 2.6, yb - 2, 2.6], 's');
  K.c(7.4, 17, yb - 6.4, yb + 1, 3.2, 's');
  for (let i = 0; i < 2; i++) K.dia(32.6 + i * 3.6, 35 + i * 3.6, cy - 0.6, 4.4, 'a');
  const B = barrel(K, 31, 38 + l * 0.6, cy - 0.6, 3, { bare: true });
  if (K.pt.mz === 'none') K.pt.mz = 'prong';
  muzzle(K, B);
  K.at('fore', 24, yb - 3, -3.6);
  magazine(K, 8.8, 15.6, yb - 5.8, K.pt.mag === 'cell' ? 'cell' : K.pt.mag || 'long');
  grip(K, 0.2, yb + 0.8, null, 13); triggerGuard(K, 2.8, yb + 0.2);
  if (K.pt.stk && K.pt.stk !== 'none') stock(K, x0 - 2.6, y1 - 1, K.pt.stk);
  else K.at('stock', x0 - 3, cy);
  horns(K, 13, y1 + 3);
  sight(K, x0 + 4, 27, y1 + 0.4);
  extras(K, x0 + 12, 28, y1, yb, 3.8);
}

// the Keepers': a long-backed body of old gold on a steel keel, the keel ribbed under the barrel, a second tube strapped over it
// (concept_weapons_hiddencivil_00)
function keeperGun(K) {
  const yb = 6, y1 = 17.4, x0 = -8.6, x1 = 16, cy = 12.6, l = reach(K, 22), two = K.pt.bdy % 2 === 1;
  split(K, x0, x1, yb, yb + 3.4, y1, 4, 'p', 's'); K.c(x0 + 4, x1 - 6, y1 - 0.2, y1 + 1.2, 2.4, 'p', { long: 'x' });
  K.c(2, 9, y1 - 2.8, y1 - 0.8, 4.2, 's'); slot(K, 1, 9.4, yb + 6.2, 4, { gem: true, mat: 's' });
  K.c(x1 - 0.6, x1 + 18, yb - 0.6, yb + 4.4, 3.6, 's', { st: 'ribbed', long: 'y' }); K.at('fore', x1 + 8, yb + 0.4, -4);
  const B = barrel(K, x1 - 0.4, x1 + l, cy, 2.9, { bare: true });
  if (two) { K.dia(x1, x1 + l * 0.72, cy + 4.6, 2.2, 'p', BORE); K.c(x1 + l * 0.42, x1 + l * 0.42 + 3, cy - 3, cy + 7, 3.2, 's'); } else rib(K, x1, x1 + l - 3, cy + 1.6, cy + 5, 's', 1.4);
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  magazine(K, 6.6, 14.6, yb + 0.4, K.pt.mag);
  grip(K, 0.2, yb + 0.8, null, 13); triggerGuard(K, 3.2, yb + 0.4);
  if (K.pt.stk && K.pt.stk !== 'none') stock(K, x0 - 1, y1 - 1.6, K.pt.stk); else K.at('stock', x0 - 2, cy);
  horns(K, 6, y1); sight(K, x0 + 4, x1 + l - 5, y1 + 1.2);
  if (K.pt.und === 'foregrip' || K.pt.und === 'light') under(K, x1 + 4, x1 + l, yb - 0.6);
  extras(K, x0, x1, y1 - 1.6, yb, 4);
}

GUNS.smg = (K) => {
  if (K.f === 'foundry') return K.spec.pk === 'foundry_copper' ? steamGun(K) : trenchGun(K);
  if (K.f === 'oldworld') return trenchGun(K);
  if (K.f === 'scrap') return design(K, [tubeGun, frameGun, tubeGun, frameGun]);
  if (K.f === 'neon') return neonGun(K);
  if (K.f === 'relic') return keeperGun(K);
  return patrolGun(K);
};

// ------------------------------------------------------------------------------------------------- rifles
// concept_rifle_01: a copper slab in a black collar, a black diamond and two capped plates on its side, a finned barrel out to a
// turned copper plate, wood under the barrel's root
function slabRifle(K) {
  const L = roles(K), yb = 6.4, y1 = 17.9, x0 = -9, x1 = 24, cy = 13.8, l = reach(K, 28);
  K.c(x0 + 5.8, x1, yb, y1, 3.9, 'p', skin(K, { long: 'x', rivets: K.has('rivets') })); K.c(x0, x0 + 6, yb + 1.9, y1 - 1.9, 3.4, 'p', skin(K, { long: 'x' })); K.c(x0 + 2, x0 + 7.4, yb + 5, y1 - 2, 3.95, 'd');
  K.c(x1 - 0.2, x1 + 2.6, yb - 0.4, y1 + 0.2, 4.2, 'd'); K.c(x0 + 6.2, x1 + 1.2, y1 - 0.2, y1 + 1.1, 2.5, 'd', { long: 'x' });
  both((s) => K.gem(3.8, 12.9, s > 0 ? 3.8 : -4.8, 4.5, 1, 'd', { st: 'metal', tone: 1.2 }));
  // two iron plates on its side, a lever cocked over each
  for (const x of [8.4, 14.7]) both((s) => {
    const z = (a, b) => (s > 0 ? [a, b] : [-b, -a]), [a, b] = z(3.7, 5), [c, d] = z(3.8, 4.8);
    K.box(x, yb + 1.9, a, x + 5.3, y1 - 1.2, b, 'd', { long: 'y', tone: 1 }); K.box(x + 1.4, y1 - 1.4, c, x + 3.4, y1 + 0.8, d, 'd');
    if (s > 0) K.box(x + 2.4, y1 + 0.2, c, x + 4.4, y1 + 4.4, d, 'd', { rot: [0, 0, -0.3], piv: [x + 3.4, y1 + 0.2, 0] });
  });
  const save = K.pt.bar;
  let B;
  if (['std', 'long', 'short', 'finned', undefined].includes(save)) {
    // square plates along it for the heat, a pale ring before the last of them and a stud standing on that one
    const n = Math.max(3, Math.round(l / 5.6)), f = (i) => x1 + 3.5 + i * 5.4 + (i === n - 1 ? 0.6 : 0);
    B = { x: f(n - 1) + 2.5, y: cy, r: 3.2 };
    K.dia(x1 + 2, B.x, cy, 3.2, 'm', { tone: -0.8, ...BORE }); for (let i = 0; i < n; i++) K.dia(f(i), f(i) + 2.55, cy, 5.8, 'm', { tone: -1.4 });
    K.dia(f(n - 2) + 2.5, f(n - 1) + 0.1, cy, 3.9, 'm', { tone: 0.3 }); K.c(f(n - 1) + 0.8, f(n - 1) + 1.8, cy + 5.4, cy + 7.1, 0.5, 'd');
  } else B = barrel(K, x1 + 3, x1 + 3 + l, cy, 3);
  if (['none', 'brake', 'flash', undefined].includes(K.pt.mz)) {
    // the last of it an open cage of rails, a small square plate on the end
    const x = B.x;
    cage(K, x - 1, x + 7.2, cy, 3, 'd', { ring: 1.6, rail: 1.3 }); K.dia(x - 1, x + 7.2, cy, 1.1, 'd'); K.dia(x + 7.1, x + 9, cy, 4.3, L.cap, { ...BORE, even: -0.3 }); K.at('muzzle', x + 9.4, cy);
  } else muzzle(K, B);
  // the hand-guard, a dark block at its end; the rod that runs on from it
  const w = L.fore;
  K.c(x1 + 0.6, x1 + 12, yb - 5.8, yb + 0.2, 2.6, w, { st: w === 'w' ? 'grain' : 'metal', long: 'x', tone: -0.6 }); K.c(x1 + 0.4, x1 + 12.2, yb - 0.1, yb + 1.7, 2.7, 'd', { long: 'x' }); K.c(x1 + 11.7, x1 + 13.8, yb - 6.2, yb + 0.8, 2.65, 'd'); K.at('fore', x1 + 6, yb - 5, -3.4);
  K.dia(x1 + 13, x1 + 26.4, yb - 0.9, 1.6, 'd', { tone: 1 }); K.dia(x1 + 16, x1 + 18.6, yb - 0.9, 2.9, 'd', { tone: 1 }); K.c(x1 + 16.6, x1 + 18.7, yb - 0.6, cy - 1.6, 1.3, 'd', { tone: 1.2 }); K.c(x1 + 21.4, x1 + 23.9, yb - 3, cy - 1, 1.3, 'm', { tone: -0.8 });
  const mg = K.pt.mag;
  if (mg === 'box' || mg === 'long') { K.c(10.6, 23.4, yb - 1, yb + 0.6, 3.4, 'd'); K.c(12.7, 22.8, yb - (mg === 'long' ? 16.6 : 10.2), yb + 0.4, 3, 'd', { name: 'mag', st: 'ribbed', long: 'y' }); const b = yb - (mg === 'long' ? 16.6 : 10.2); K.c(12.3, 23.2, b - 2, b + 0.2, 3.4, 'd', { name: 'mag' }); K.at('magwell', 17.6, yb); } else magazine(K, 12.8, 21.8, yb + 0.4, mg);
  grip(K, -0.6, yb, null, 13, { w: 2.6, rake: -0.35 }); triggerGuard(K, 4, yb);
  if ((K.pt.stk || 'wood') === 'wood') slantButt(K, 2.8, y1 - 4.3, { tone: -0.6 }); else stock(K, x0 + 0.2, y1 - 2, K.pt.stk);
  sight(K, x0 + 4, x1 + l * 0.8, y1 + 1.2);
  under(K, x1 + 4, x1 + 4 + l * 0.7, yb - 1, 1, { px: x1 + 23, lo: yb - 0.7, l: 31.8 });
  slot(K, x0 + 15, x0 + 25, y1 - 0.9, 3.9, { h: 1.4, mat: 'd', flush: true });
  K.at('eject', x0 + 18, y1 - 1, 4.6);
  extras(K, x0 + 3, x1, y1, yb, 3.9);
}

// concept_rifle_00: gunmetal, the slot in its side, walnut above the barrel and below it with a steel rod between, square joints on
// the barrel - and silenced, a long can
function serviceRifle(K) {
  const L = roles(K), yb = 6.8, y1 = 17.5, x0 = -9, x1 = 20.4, cy = 13.7, can = K.pt.mz === 'suppressor', l = can ? 12 : reach(K, 25), w = L.fore;
  K.den = 0.48;
  // milled out of one piece: a lug under its back end, its lower half reaching on under the hand-guard, a dark rail in two heights
  K.c(x0, x1, yb, y1, 3.9, 'p', skin(K, { long: 'x', rivets: K.has('rivets') })); K.c(x1 - 0.2, x1 + 2.5, yb, cy - 2, 3.9, 'p', skin(K, { long: 'x' })); K.c(x0 - 0.3, x0 + 4.4, yb - 2, yb + 1, 3.4, 'd');
  K.c(x0 + 1.8, x0 + 12.6, y1 - 0.2, y1 + 1.8, 2, 'd', { long: 'x' }); K.c(x0 + 12.4, x1 - 4.4, y1 - 0.2, y1 + 1, 2, 'd', { long: 'x' });
  slot(K, 2.3, 9.4, 11.9, 3.9, { mat: 'm', h: 1.9, flush: true });
  const g = w === 'w' ? { st: 'grain', long: 'x' } : { st: 'metal', long: 'x', marks: [[0.1, 0.4, 3, 3], [0.36, 0.4, 3, 3], [0.62, 0.4, 3, 3], [0.88, 0.4, 3, 3]] };
  K.c(x1 - 0.6, x1 + 21, cy + 0.4, y1 + 0.3, 3.2, w, g); K.c(x1 + 2.4, x1 + 18.8, yb - 3.4, cy - 2.1, 3.6, w, g);
  K.dia(x1, x1 + 21, cy - 0.9, 1.7, 'm', { tone: 0.5 }); K.c(x1 - 2.6, x1 - 0.6, cy - 1.8, cy + 0.2, 4.7, 'm', { tone: 0.6 }); K.c(x1 + 20, x1 + 25.6, yb - 1.5, cy - 1.7, 2.6, 'd');
  K.at('fore', x1 + 10.6, yb - 2.6, -4);
  const B = barrel(K, x1 + 19.6, x1 + 19.6 + l, cy + 0.3, 2.6, { bare: true, plain: true });
  if (!can) { K.dia(x1 + 28, x1 + 30.2, cy, 4.6, 'm'); K.dia(x1 + 31.6, x1 + 33.4, cy, 4.6, 'm'); }
  if (K.pt.mz === 'none') K.pt.mz = 'flash';
  muzzle(K, can ? { ...B, y: cy, r: 2.85, can: 21 } : B);
  const mg = K.pt.mag;
  if (mg === 'box' || mg === 'long') {
    // a deep steel well, the magazine a little narrower below it, on a broad foot
    const b = yb - (mg === 'long' ? 17.2 : 11.6);
    K.c(9.9, 21.6, yb - 7, yb + 1, 3.3, 'm', { long: 'y', tone: -0.8 }); K.c(10.5, 21, b, yb, 2.7, 'm', { name: 'mag', long: 'y', tone: -0.4 }); K.c(9.9, 21.7, b - 2.1, b + 0.2, 3.3, 'd', { name: 'mag' }); K.at('magwell', 15.8, yb - 5);
  } else { if (mg !== 'pan' && mg !== 'drum') K.c(9.9, 21, yb - 3.6, yb + 1, 3.3, 'm', { long: 'y' }); magazine(K, 11.4, 19.4, mg === 'pan' || mg === 'drum' ? yb + 0.2 : yb - 3, mg); }
  grip(K, 0, yb, w === 'w' ? K.pt.grp || 'wood' : K.pt.grp, 15); triggerGuard(K, 3.4, yb);
  stock(K, x0, y1 - 1.8, K.pt.stk || 'skeletal');
  sight(K, x0 + 4.6, x1 - 1, y1 + (K.pt.sgt === 'iron' ? 1.2 : 1.7));
  under(K, x1 + (can ? 16 : 21), x1 + 19 + (can ? 12 : l), yb + 1, 1, can ? { px: 47.4, lo: 4.1, l: 39.7 } : {});
  extras(K, x0 + 2, x1, y1, yb + 0.8, 3.9);
}

// concept_rifle_scrap_00: black iron, slag running down the cracks of it, an eight-sided drum, a slotted shroud thicker than the
// receiver, a blade hung from its end
function slagRifle(K) {
  const L = roles(K), yb = 6.8, y1 = 15.5, x0 = -8, x1 = 24, cy = 9.8, l = reach(K, 32), o = skin(K, { calm: 2.1 }), mg = K.pt.mag;
  K.den = 0.56;
  // the receiver: low behind, a dark ramp up to its fore part, a chin and a frame under it, a square collar round its front
  K.c(x0, x0 + 8.2, yb + 0.8, y1 - 1.7, 3.9, 'p', { ...o, long: 'x' }); K.c(x0 + 8, x1, yb, y1, 3.9, 'p', { ...o, long: 'x' }); K.wedge(x0 + 3.4, x0 + 8.2, [y1 - 2, y1 - 1.7, 3.9], [y1 - 2, y1, 3.9], 'd', { tone: 1 }); K.wedge(x0 + 1.8, x0 + 5.6, [yb + 0.8, yb + 2, 3.7], [yb - 1, yb + 2, 3.7], 'p', o);
  K.c(10, 21.6, yb - 1.4, yb + 0.2, 3.9, 'd', { long: 'x', tone: 0.8 }); K.c(x1 - 0.6, x1 + 4.6, yb - 1.4, y1 - 0.1, 3.9, 'p', { long: 'y', tone: -0.6 });
  slot(K, 1.5, 10, 11.4, 3.9, { mat: 'p', h: 1.3, flush: true }); both((s) => K.box(14.1, 9.4, s > 0 ? 3.6 : -4.05, 21.1, 12, s > 0 ? 4.05 : -3.6, 'd', { st: 'hole' }));
  // the shroud, slotted; over its root a block, under it a keel the slag has got into; a block round its end
  K.dia(x1 + 4, x1 + l + 6, cy, 4.05, 'p', { st: 'slots', ...BORE }); K.dia(x1 + 1.4, x1 + 4.8, cy, 6, 'd', { tone: 1 }); K.c(x1 + 4, x1 + 16.3, cy + 2, cy + 5.3, 2.6, 'd', { long: 'x', tone: 0.8 });
  K.c(x1 + 4, x1 + l * 0.57, yb - 3.8, yb + 1.3, 3.2, 'p', { ...o, long: 'x', run: [0.3, 1.1] }); K.c(x1 + l * 0.56, x1 + l + 0.6, yb - 3.8, yb - 0.8, 3.2, 'p', { ...o, long: 'x', run: [0.75, -0.1] });
  K.at('fore', x1 + 14, yb - 3, -3.7);
  const e = x1 + l + 5;
  K.c(e - 4.6, e + 4.2, cy - 4, cy + 4, 3.4, 'd', { long: 'y', tone: 0.8 }); K.wedge(e - 3.6, e - 0.6, [cy + 3, cy + 3.8, 2.6], [cy + 3, cy + 5.4, 2.6], 'd', { tone: 0.6 }); K.c(e - 0.8, e + 3.8, cy + 3, cy + 5.4, 2.6, 'd', { tone: 0.8 }); K.c(e + 3.6, e + 6.2, cy + 3, cy + 5, 2, 'd', { tone: 0.4 });
  const B = { x: e + 7.3, y: cy - 0.2, r: 2.6 };
  K.dia(e + 3.8, e + 7.3, cy - 0.2, 2.95, 'd', { tone: 1, ...BORE });
  if (K.pt.mz === 'none') K.at('muzzle', B.x + 0.4, B.y); else muzzle(K, B);
  if (mg === 'drum') {
    // the drum, between an iron post and a stay
    const n = { name: 'mag', long: 'x' }; K.c(10.4, 13.8, yb - 8.2, yb - 1, 2.6, 'd', { tone: -0.4 }); K.c(14.2, 24.4, yb - 8, yb - 1.2, 5.6, 'd', { ...n, st: 'metal' }); K.wedge(14.2, 24.4, [yb - 9.2, yb - 7.8, 4.6], [yb - 11.6, yb - 7.8, 4.6], 'd', n); K.wedge(16, 24.3, [yb - 12, yb - 7.8, 3.8], [yb - 12.2, yb - 7.8, 3.8], 'd', n); K.at('magwell', 19, yb - 1);
    K.c(24.2, x1 + 6.6, yb - 5.9, yb - 4.6, 0.8, 'd', { long: 'x' }); K.c(x1 + 5, x1 + 6.6, yb - 5, yb - 3, 0.8, 'd');
  } else magazine(K, 11, 19.2, yb - 1, mg);
  grip(K, 1.4, yb, K.pt.grp || 'wood', 11.4, { edge: 'd', w: 1.8 }); K.c(1.4, 10.6, yb - 6.8, yb - 5.4, 0.8, 'd', { long: 'x' }); K.c(5.4, 6.6, yb - 3.6, yb + 0.4, 0.5, 'm', { name: 'trigger' }); if (mg !== 'drum') K.c(9.2, 10.6, yb - 6.6, yb - 1, 0.8, 'd');
  if (K.pt.stk === 'wood' || !K.pt.stk) {
    // straight, out of an iron socket: its comb level with the breech, its foot falling away to the butt
    const y = y1 - 1.8;
    K.c(x0 - 6.8, x0 + 0.4, y - 8.4, y, 3.3, 'd', { long: 'y', tone: 1.4 }); K.wedge(x0 - 18.8, x0 - 6.4, [y - 13.8, y + 0.1, 3.3], [y - 8.4, y, 3.1], 'w', { st: 'grain' }); K.wedge(x0 - 23, x0 - 18.6, [y - 14.4, y + 0.1, 3.3], [y - 13.8, y + 0.1, 3.3], 'w', { st: 'grain' });
    K.c(x0 - 24.4, x0 - 22.8, y - 13.4, y - 0.4, 3.4, 'd', { long: 'y' }); emblem(K, x0 - 20.1, y - 10.8, 3.2, 1.9, 'm'); K.at('stock', x0 - 24.4, y - 6);
  } else stock(K, x0, y1 - 1.6, K.pt.stk);
  if ((K.pt.sgt || 'iron') === 'iron') {
    // two low peaks: a plate let in on its corner, front and rear
    for (const [x, y, w] of [[x0 + 7.6, y1 - 0.6, 1.6], [x1 + 7.4, cy + 5, 1.4]]) { K.box(x - 2, y - 2, -w, x + 2, y + 2, w, 'd', { rot: [0, 0, Q4], tone: 1 }); K.c(x - 3.4, x + 3, y, y + 1.2, w + 0.3, 'd', { long: 'x', tone: 0.6 }); }
    K.at('sight', x0 + 8, y1 + 3);
  } else sight(K, x0 + 9, x1 + 7, y1 + 0.2);
  if (K.pt.und === 'bayonet') {
    // hung from the muzzle on a post, its edge broken: four rows of texels, none of them the length of the next
    const bx = e + 3.2, by = yb - 5.3, m = { name: 'blade', long: 'x' };
    K.c(bx - 2.6, bx + 2.7, by - 3.4, cy - 3.6, 2, 'd', { long: 'y', tone: 0.4 }); K.c(bx - 5.6, bx - 2.4, by - 3.7, by + 1.4, 1, 'l', { ...m, tone: -1.6 }); K.c(bx - 6.9, bx - 5.4, by - 2.4, by + 0.1, 1, 'l', { ...m, tone: -1.6 });
    K.c(bx + 2.5, bx + 7.7, by, by + 1.4, 0.6, 'l', { ...m, tone: 0.8 }); K.c(bx + 2.5, bx + 18.6, by - 1.3, by + 0.05, 0.6, 'l', m); K.c(bx + 2.5, bx + 17.2, by - 2.7, by - 1.25, 0.6, 'l', { ...m, tone: -0.8 }); K.c(bx + 2.5, bx + 13.2, by - 3.9, by - 2.65, 0.6, 'l', { ...m, tone: -1.8 });
    K.at('tip', bx + 18.6, by - 0.6);
  } else under(K, x1 + 4, x1 + l, yb - 3.8);
  extras(K, x0 + 9, x1, y1, yb + 0.8, 3.9);
}

// concept_weapons_scrap_00, last: a long plum barrel on a copper keel, a great ribbed box of rounds, its legs folded down from the front
function keelRifle(K) {
  const L = roles(K), yb = 6, y1 = 17, x0 = -9, x1 = 14, cy = 13, l = reach(K, 32);
  K.c(x0, 27, yb, yb + 4.2, 3.6, L.frame, skin(K, { long: 'x' })); K.c(x0 + 4, x1, yb + 4, y1, 3.8, L.panel, skin(K, { long: 'x' })); K.c(x0 + 1.6, x0 + 4.6, yb + 3.6, y1 + 0.4, 4, L.frame, skin(K)); K.c(x1 - 1.6, x1 + 1.8, yb + 3.4, y1 - 0.4, 4, L.frame, skin(K));
  K.dia(x0 - 2, x0 + 2, y1 - 4.6, 4.4, L.panel); K.c(x0 + 4, x1 - 1, y1 - 0.2, y1 + 1, 2.4, L.frame, { long: 'x' });
  slot(K, 0, 10, y1 - 3.6, 3.8);
  const B = barrel(K, x1 + 1, x1 + l, cy - 0.6, 3.7, { bare: true });
  K.dia(x1 + l * 0.52, x1 + l * 0.52 + 2.4, cy - 0.6, 4.4, L.panel);
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  K.at('fore', 20, yb + 1, -4);
  if (K.pt.mag === 'box' || K.pt.mag === 'long') {
    K.c(8.6, 24, yb - 9.6, yb + 0.4, 3.2, 'd', { name: 'mag', st: 'ribbed', long: 'y' }); K.c(8, 24.6, yb - 11.4, yb - 9.2, 3.7, 'd', { name: 'mag' }); K.at('magwell', 16, yb);
  } else magazine(K, 10, 18, yb + 0.4, K.pt.mag);
  grip(K, 0.2, yb + 0.8, null, 13); triggerGuard(K, 3.4, yb + 0.4);
  stock(K, x0, y1 - 1, K.pt.stk);
  sight(K, x0 + 6, x1 + l - 3, y1 + 1);
  under(K, 20, x1 + l * 0.8, yb);
  extras(K, x0 + 4, x1, y1, yb, 3.8);
}

// a long gun of the old world: walnut from butt to band, an iron barrel laid in it, the bolt turned down, a small box before the guard
function hunterRifle(K) {
  const brass = K.spec.pk === 'old_walnut_iron' ? 'l' : 'a', yb = 5, y1 = 13.4, x1 = 15, cy = 12.4, l = reach(K, 43);
  wristStock(K, 4, yb, y1 - 0.6, { pad: 'm', gem: K.has('inlay') });
  K.c(3.6, x1 + 26, yb, y1 - 2.4, 3, 'w', { st: 'grain', long: 'x' }); K.c(2, x1, y1 - 3.6, y1 + 1.6, 3.2, 'p', skin(K, { long: 'x' })); K.c(4, x1 - 2, y1 + 1.4, y1 + 2.8, 1.8, 'd', { long: 'x' });
  slot(K, 3.4, 12.6, y1 + 0, 3.2, { mat: 'l' }); K.box(9.4, y1 - 3.6, 3, 11.4, y1 + 0.4, 5, 'l', { name: 'bolt' });
  const save = K.pt.bar;
  const B = barrel(K, x1 - 0.6, x1 + l, cy, 2.7, { mat: 'l', bare: true });
  K.pt.bar = save;
  for (const x of [x1 + 9, x1 + 23.4]) K.c(x, x + 2.4, yb - 0.5, cy + 1.6, 3.4, brass);
  K.at('fore', x1 + 12, yb + 1, -3.4);
  if (K.pt.mz === 'none') K.dia(x1 + l - 1.4, x1 + l + 0.6, cy, 3.3, brass, BORE);
  muzzle(K, { ...B, x: B.x + (K.pt.mz === 'none' ? 0.4 : 0) });
  K.dia(x1 + 25.4, x1 + 36, yb + 1.4, 0.9, 'm');
  triggerGuard(K, 5, yb + 0.4, brass === 'a' ? 'a' : 'm');
  magazine(K, 13.4, 20, yb + 0.6, K.pt.mag);
  sight(K, 5, x1 + l - 2.4, y1 + 2.8);
  under(K, x1 + 20, x1 + l, yb);
  extras(K, 3, x1, y1 + 1.6, yb, 3.2);
}

// concept_weapons_futuristic_00: a bullpup - khaki bent round into a hoop for both hands, a steel hood in front, copper windings at
// both ends, two slabs of light in its side, a great black magazine in the butt
function hoopRifle(K) {
  const yb = 6, cy = 13.6, l = reach(K, 10), long = K.pt.mag !== 'cell' && K.pt.mag !== 'pan' && K.pt.mag !== 'drum';
  K.dia(-22, 20, cy, 4.2, 'p', skin(K)); K.c(-19, 21, yb, cy - 2.4, 3.4, 'p', skin(K, { long: 'x' }));
  for (let i = 0; i < 4; i++) K.dia(-19.6 + i * 3.8, -17.2 + i * 3.8, cy, 5.8, 'a');
  K.dia(-24, -21.6, cy, 2.8, 'p');
  both((s) => { for (const x of [4.6, 8.8]) K.box(x, cy - 1.8, s > 0 ? 2.6 : -4.1, x + 2.2, cy + 1.8, s > 0 ? 4.1 : -2.6, 'g', { st: 'glow', rot: [0, 0, -0.35], piv: [x + 1.1, cy, 0] }); });
  // the hood, light showing under it
  K.c(-1, 23, cy + 5.6, cy + 9.4, 2.8, 's', { long: 'x' }); K.c(-1, 1.8, cy + 1.6, cy + 6, 2.4, 's'); K.c(16, 24, yb + 1, cy + 9.4, 4, 's', { long: 'y' });
  for (let i = 0; i < 3; i++) K.dia(24.6 + i * 3.6, 27.2 + i * 3.6, cy - 0.4, 4.9, 'a');
  const B = barrel(K, 22, 33 + l * 0.5, cy - 0.4, 3, { bare: true });
  muzzle(K, B);
  // the hoop: the front strut down to a bar, back to the butt
  const t = { rot: [0, 0, 0.18], piv: [17, yb, 0], long: 'y' };
  K.box(14, yb - 13, -2.4, 19.6, yb + 1, 2.4, 's', { st: 'metal', ...t }); K.c(-14, 19, yb - 15.6, yb - 11.6, 2.8, 'p', skin(K, { long: 'x' })); K.at('fore', 17.4, yb - 6, 0); K.fore = 'y';
  K.c(-20.6, -10, yb - 13, yb + 1, 3.4, 'p', skin(K, { long: 'y' }));
  grip(K, 0.4, yb + 0.8, null, 13); K.c(4.6, 5.8, yb - 3.6, yb + 0.2, 0.5, 'd', { name: 'trigger' });
  if (long) { K.c(-19.8, -10.8, yb - 23, yb - 8, 2.9, 'd', { name: 'mag', st: 'ribbed', long: 'y' }); K.c(-20.6, -10, yb - 25, yb - 22.4, 3.4, 'd', { name: 'mag' }); K.at('magwell', -15.4, yb - 13); } else magazine(K, -19, -11.6, yb - 12.6, K.pt.mag);
  both((s) => K.box(-19, yb - 11, s > 0 ? 3.2 : -3.8, -11.4, yb - 2, s > 0 ? 3.8 : -3.2, 'd', { st: 'ribbed', long: 'y' }));
  slot(K, -3, 3.6, cy - 4.6, 3.4, { gem: true, mat: 's' });
  K.at('stock', -23, cy - 5);
  horns(K, 5, cy + 9);
  sight(K, 0, 21, cy + 9.4);
  extras(K, -4, 16, cy + 3, yb, 3.8);
}

// ... the Keepers' long gun: old gold over a steel keel with teeth cut in it, dark ports down its side, a steel rail over the barrel that
// light shows through (concept_weapons_hiddencivil_00, last)
function keeperRifle(K) {
  const yb = 6, y1 = 17.6, x0 = -8, x1 = 24, cy = 13, l = reach(K, 22), bull = K.pt.bdy === 1 && (K.pt.stk === 'none' || !K.pt.stk);
  split(K, x0, x1, yb, yb + 3.4, y1, 4, 'p', 's', { marks: [[0.3, 0.45, 3, 5], [0.52, 0.45, 3, 5], [0.74, 0.45, 3, 5]] });
  K.c(x0 + 3, x1 - 1, y1 - 0.2, y1 + 1.4, 2.2, 's', { st: 'ribbed', long: 'y' }); K.dia(x0 - 3.2, x0 - 1.4, yb + 5, 2.6, 's');
  slot(K, -4, 5.4, y1 - 4.6, 4, { gem: true, mat: 's' });
  K.c(x1 - 1, x1 + 7, yb + 2.6, y1 + 0.6, 4.3, 'p', skin(K, { long: 'x' })); K.c(x1 + 0.6, x1 + 16, yb - 0.6, yb + 4, 3.5, 's', { long: 'x' }); K.at('fore', x1 + 6, yb + 0.4, -4);
  for (let x = x1 - 8; x < x1 + 6; x += 3.2) K.c(x, x + 1.8, yb - 2.4, yb + 0.2, 3, 's');
  const B = barrel(K, x1 + 6, x1 + 6 + l, cy, 3.2, { bare: true });
  rib(K, x1 + 6.6, x1 + 3 + l, cy + 2, y1 + 0.8, 's', 1.4);
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  magazine(K, 8.6, 16.6, yb + 0.4, K.pt.mag);
  grip(K, 0.2, yb + 0.8, null, 13); triggerGuard(K, 3.2, yb + 0.4);
  if (!bull) stock(K, x0 - 1, y1 - 1.6, K.pt.stk); else K.at('stock', x0 - 3, cy);
  horns(K, x0 + 6, y1 + 0.6);
  sight(K, x0 + 12, x1 + l, y1 + 1.4);
  under(K, x1 + 2, x1 + 6 + l, yb - 0.6);
  extras(K, x0, x1, y1 - 1.6, yb, 4);
}

GUNS.rifle = (K) => {
  if (K.f === 'scrap') return K.spec.pk === 'scrap_molten' ? slagRifle(K) : design(K, [keelRifle, slagRifle, frameGun, keelRifle]);
  if (K.f === 'foundry') return K.spec.pk === 'foundry_blued' ? serviceRifle(K) : slabRifle(K);
  if (K.f === 'neon') return design(K, [hoopRifle, neonGun]);
  if (K.f === 'relic') return keeperRifle(K);
  if (K.f === 'oldworld') return hunterRifle(K);
  return K.spec.pk === 'meridian_copper' ? slabRifle(K) : serviceRifle(K);
};

// ------------------------------------------------------------------------------------------------- long rifles
// concept_sniper_alien_00: a plum body coming to a point behind, an amber stone let into it on a black plate, a slotted black shroud in
// two lengths under a thin tube, a great black magazine, a two-tiered blade of teal hung from the barrel by a bracket
function hollowSniper(K) {
  const g = skin(K), gx = { ...g, long: 'x' }, cy = 9.2, l = reach(K, 24.75), e = 13.6 + l, m = e - 13.3;
  K.den = 0.5;
  // the wrist, a block turned down and back out of the body, and the stock, a longer one turned half as far: its heel black, a ribbed
  // pad on its comb, an iron butt
  K.box(-5.4, -0.9, -2.8, 1.6, 5.5, 2.8, 'p', { ...g, long: 'y', rot: [0, 0, Q4], piv: [1.6, 5.5, 0] }); K.box(-33.2, -4.5, -3.3, -1.6, 4.3, 3.3, 'p', { ...gx, rot: [0, 0, Q8], piv: [-2, 4.3, 0] });
  K.c(-30.2, -26, -8, 2.2, 3.1, 'p', { ...g, tone: -1 }); K.c(-30.3, -26.2, -16.5, -8, 3.5, 'd'); K.c(-32.3, -30.1, -14.7, 2.3, 3.4, 'd'); K.c(-28.4, -10.2, -5.6, 3, 4, 'd', { st: 'ribbed', long: 'y' });
  K.at('grip', 0, 0, 0); K.rake = -0.95; K.at('stock', -32.3, -6);
  // the body, the stone in its side, the black strip on its back
  K.c(-0.5, 18, 4.9, 13.4, 4, 'p', gx); K.wedge(-3.7, -0.4, [8.1, 10.6, 3.2], [4.9, 13.4, 4], 'p', g); K.c(0.3, 16.6, 13.2, 15.5, 2.5, 'd', { long: 'x' }); K.c(4.9, 11.2, 3, 5.1, 3.5, 'd', { long: 'x' });
  emblem(K, 8.6, 9.9, 3.9, 4.5, 'd', 'metal', 0.7); emblem(K, 8.6, 9.9, 4.5, 3, 'a', 'crystal', 0.6, { tone: -1.2 });
  // the shroud, slots cut in the upper half of it; the tube over it on two posts, a bead on its end
  const S = K.pt.bar === 'pipe' || K.pt.bar === 'heavy' ? 'metal' : 'slots';
  K.dia(13.6, m, cy, 5.3, 'm', { st: S }); K.dia(m - 0.2, e, cy, 4.3, 'm', { st: S }); K.dia(e - 0.2, e + 6.2, cy, 2.9, 'm');
  K.dia(1.5, e + 1.9, 14.9, 1.55, 'm', { tone: 0.4 }); for (const x of [e - 7.4, e - 2]) K.c(x, x + 1.9, cy + 2, 14.9, 2.5, 'm', { long: 'y', tone: -0.4 }); if (K.pt.sgt !== 'iron') K.c(e - 0.4, e + 0.7, 16, 17.7, 0.6, 'd');
  if (K.pt.mz === 'none' || K.pt.mz === 'brake' || !K.pt.mz) { K.dia(e + 6, e + 7.8, cy, 4.35, 'm', { tone: 0.5 }); K.dia(e + 7.7, e + 8, cy, 4.3, 'd', BORE); K.at('muzzle', e + 8.4, cy); } else muzzle(K, { x: e + 6, y: cy, r: 2.9 });
  // the fore-end, stepped up to a steel rod
  K.c(12.5, 21, 2.5, 4.8, 3.7, 'p', gx); K.c(12.5, 14.7, 4.6, 6.8, 3.8, 'p', g); K.c(14.6, 20.9, 4.6, 6.9, 3.9, 'd', { long: 'x' });
  K.c(20.7, 37.8, 0.6, 6.8, 3.9, 'p', { ...gx, tone: 0.5 }); K.c(23.4, 33.3, -1.8, 0.8, 3.7, 'p', { ...gx, tone: -0.6 }); K.wedge(33, 40.3, [0.3, 3.2, 3.6], [1.4, 3, 3.3], 'p', g); K.at('fore', 28, -1, -4.2);
  K.dia(39, e + 2.8, 2.7, 1.5, 'd', { tone: 0.8 }); K.c(37.7, 39.7, 1.2, cy - 3, 2.5, 'd'); K.c(e - 1.4, e + 0.5, 3, cy - 2.4, 2.4, 'd', { tone: 0.8 });
  // the magazine, a block over it and a foot under it
  const mg = K.pt.mag;
  K.c(12.8, 22.7, -2, 2.6, 3.3, 'd', { long: 'x' });
  if (mg === 'box' || mg === 'long') { const b = mg === 'long' ? -12 : -7.8; K.c(15.2, 22, b, -1.6, 2.35, 'd', { name: 'mag', long: 'y', tone: 0.5 }); K.c(14.9, 22.7, b - 2.1, b + 0.1, 2.7, 'd', { name: 'mag' }); K.at('magwell', 18.6, -2); } else magazine(K, 14.6, 22.2, -1.8, mg);
  // the trigger, and a guard bent round it, link by link
  K.c(9.3, 11, -0.6, 3.2, 0.6, 'm', { name: 'trigger' });
  [[-0.5, -4.3], [1.6, -4.4], [1.6, -6.4], [3.6, -6.4], [5.6, -8.3], [7.6, -8.4], [9.6, -8.4], [11.6, -6.2], [11.6, -4.1]].forEach(([x, y], i) => K.c(x, x + 2.05, y - 1.05, y + 1.05, 0.9, i % 2 ? 'm' : 'd', { tone: i % 2 ? -0.4 : 1 }));
  slot(K, 4.6, 10.2, 11.9, 4, { h: 1.6, mat: 'm', flush: true });
  if (!K.pt.sgt || K.pt.sgt === 'none') K.at('sight', 6, 17.6); else sight(K, 4, e - 1, 16.4);
  if (K.pt.und === 'none' || !K.pt.und) K.pt.und = 'blade';
  if (K.pt.und === 'blade') {
    const b = { st: 'metal', name: 'blade', long: 'x' };
    K.c(e + 3.1, e + 5.3, 3.4, 8.8, 2.6, 'm', { tone: -0.4 }); K.c(e + 3.3, e + 4.8, -0.9, 3.5, 1.3, 'm', { tone: -0.8 });
    K.c(e + 2.2, e + 37, 1.3, 3.4, 0.55, 'b', { ...b, tone: 0.8 }); K.c(e + 4.4, e + 33.6, -0.8, 1.35, 0.5, 'b', { ...b, tone: -1.6 }); K.at('tip', e + 37, 2.3);
  } else under(K, 24, e + 4, 1.4);
  extras(K, 0, 17, 13.4, 5, 4);
}

// everyone else's: their rifle, drawn out - a longer, stouter barrel, a deeper stock, legs, a glass
GUNS.sniper = (K) => {
  if (!K.pt.sgt || K.pt.sgt === 'iron') K.pt.sgt = 'scope';
  if (K.f === 'hollow') return hollowSniper(K);
  const L = roles(K), yb = 6, y1 = 17.6, x0 = -9, x1 = 18, cy = 13.2, l = reach(K, 46);
  if (K.f === 'oldworld') { if (K.pt.bar === 'short') K.pt.bar = 'std'; return hunterRifle(K); }
  if (K.f === 'relic') { split(K, x0, x1, yb, yb + 3.4, y1, 4, 'p', 's'); K.c(x0 + 3, x1 - 1, y1 - 0.2, y1 + 1.2, 2.2, 's', { st: 'ribbed', long: 'y' }); horns(K, x0 + 4, y1 + 0.6); }
  else if (K.f === 'neon') { K.c(x0, x1, yb, y1, 3.9, 'p', skin(K, { long: 'x' })); K.dia(x0 - 3, x0 + 0.2, cy - 1, 4.4, 'p'); K.c(x0 + 3, x1, y1 - 0.2, y1 + 1.2, 2.2, 's', { long: 'x' }); for (let i = 0; i < 3; i++) K.c(x0 + 1.2 + i * 3.4, x0 + 3.2 + i * 3.4, yb - 0.5, y1 + 0.5, 4.5, 'a', { long: 'y' }); }
  else if (K.f === 'foundry' || K.spec.pk === 'meridian_copper') slab(K, x0, x1, yb, y1, 3.9, { marks: [[0.4, 0.35, 8, 5]] });
  else milled(K, x0, x1, yb, y1, 3.9);
  slot(K, 4, 14, y1 - 4, 3.9, { mat: K.f === 'neon' || K.f === 'relic' ? 's' : 'm', gem: K.f === 'neon' || K.f === 'relic' });
  const fx = x1 + (K.f === 'foundry' || K.spec.pk === 'meridian_copper' ? 2.8 : 0);
  const B = barrel(K, fx, fx + l, cy, 3);
  if (K.f === 'neon') for (const t of [0.42, 0.52, 0.62]) K.dia(fx + l * t, fx + l * t + 2.6, cy, 5, 'a');
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  foreEnd(K, fx + 0.4, fx + 20, yb - 0.6, cy - 1.6, 3.4, { mat: L.fore === 'd' ? 's' : L.fore });
  magazine(K, 9, 17, yb + 0.6, K.pt.mag);
  grip(K, 0.2, yb + 0.8, null, 13.4); triggerGuard(K, 3.4, yb + 0.4);
  stock(K, x0, y1 - 1.6, K.pt.stk);
  sight(K, x0 + 4, fx + l - 3, y1 + 1.2);
  under(K, fx + 2, fx + l * 0.62, yb - 0.6);
  extras(K, x0, x1, y1, yb, 3.9);
};

// ------------------------------------------------------------------------------------------------- shotguns
// concept_shotgun_scrap_00: a gold-bright slab, red at its foot, a port at its rear and a long one before it with a bright lip; a black
// slotted barrel as thick as the receiver is deep, a small square plate on its end; an iron tray let in beneath and the wood pumped along it;
// some machine's slab for a sight, two bolts standing behind it; a butt that falls straight away from the breech
function slottedShotgun(K, W) {
  // (without that butt: all of it further back and higher, over a grip)
  const L = roles(K), S = K.pt.bar, X = W ? 0 : -9.8, Y = W ? 0 : 4.6, l = reach(K, 34.2), e = 43.8 + X + l, cy = 8.15 + Y, r = 6.05, top = 14.25 + Y, hz = 4.4, w = { st: 'grain', long: 'x' };
  const tube = (K.pt.mag || 'tube') === 'tube' || K.pt.mag === 'none', c = (x0, x1, y0, y1, z, m, o) => K.c(x0 + X, x1 + X, y0 + Y, y1 + Y, z, m, o), P = (o) => skin(K, { long: 'x', ...o });
  // (a plate on either side of it, z out)
  const pane = (x0, x1, y0, y1, z, m, o, t = 0.12) => both((s) => K.box(x0 + X, y0 + Y, s > 0 ? z - 0.3 : -z - t, x1 + X, y1 + Y, s > 0 ? z + t : -z + 0.3, m, o));
  K.den = 0.5;
  // the receiver, its ports, the step behind it
  c(11.6, 36.8, 1.9, 14.25, hz, 'p', P({ rivets: K.has('rivets'), tone: -0.7 })); c(1.8, 11.7, 4.2, 14.25, hz, 'p', P({ tone: -0.7 })); c(6.1, 11.8, 0, 4.4, hz - 0.05, 'p', P({ tone: -1.6 })); c(-6.6, 2, 4.3, 12.2, 3.9, 'p', P({ tone: -0.4 })); c(-2.2, 2, 12, 14.5, 3, 'd', { tone: 0.8 });
  pane(-5, -1.5, 8, 11.9, 3.9, 'd', { tone: 1 }); pane(9.1, 16.7, 8.2, 12.2, hz, 'd', { long: 'x', tone: 1.4 }); pane(22.2, 24.1, 10.2, 14.2, hz, 'd', { long: 'y', tone: 1.6 }); pane(33.4, 35.5, 10.2, 14.2, hz, 'd', { long: 'y', tone: 1 });
  c(20.6, 35.6, 4.4, 10.2, hz + 0.35, 'p', P({ tone: -0.4 })); pane(21.3, 34.6, 4.5, 10.1, hz + 0.3, 'd', { long: 'x', tone: 1.2 }); pane(23.4, 32.6, 8.2, 9.95, hz + 0.45, 'p', { long: 'x', tone: 1.2 });
  // the iron at its front, the lip under that, the barrel
  c(36.7, 39.6, 1.4, 14.3, 4.9, 'm', { long: 'y', tone: 0.6 }); K.dia(39.4 + X, 44 + X, cy, r + 0.1, 'm', { tone: 0.8 }); c(33, 39.7, 0, 2, 5, 'p', P({ tone: -0.8 }));
  K.dia(43.8 + X, e, cy, r, 'm', { st: S === 'pipe' || S === 'heavy' ? 'metal' : 'slotted', even: 0.3 });
  if (S === 'heavy' || S === 'pipe') for (const t of [0.24, 0.6]) K.dia(43.8 + X + l * t, 46.6 + X + l * t, cy, r + 0.7, 'd');
  if (S === 'finned') for (const t of [0.14, 0.36, 0.58, 0.8]) K.dia(43.8 + X + l * t, 45.8 + X + l * t, cy, r + 1.8, 'd');
  if (['none', 'brake', undefined].includes(K.pt.mz)) { K.dia(e - 0.2, e + 2.1, cy, 3.1, 'm'); K.dia(e + 2, e + 3.9, cy, r - 0.1, L.cap === 'd' ? 'm' : L.cap, { ...BORE, tone: 0.5, even: -0.45 }); K.at('muzzle', e + 4.4, cy); } else muzzle(K, { x: e, y: cy, r: r - 1.4 });
  // the tray, and the wood on it (the pump of a tube-fed one)
  c(11.3, 33, 0, 2.1, 3.6, 'd', { long: 'x', tone: 0.6 });
  const f = W ? 14.6 : 20.4;
  if (tube) {
    c(f, f + 17.5, -4.2, -0.1, 3, 'w', { ...w, name: 'pump' }); c(f + 17.4, f + 19.6, -4.9, 0.1, 3.1, 'd', { name: 'pump', tone: 0.8 }); c(f - 1.9, f + 0.1, -5.2, 0.1, 3.05, 'd', { name: 'pump', tone: 0.6 });
    K.at('fore', f + 9 + X, -3 + Y, -3.4); K.at('magwell', f + 1 + X, 2 + Y, -5); K.at('eject', 13 + X, 10.4 + Y, 5);
  } else {
    magazine(K, 13.4 + X, 21.4 + X, 0.4 + Y, K.pt.mag); slot(K, 9 + X, 17 + X, 10.2 + Y, hz + 0.1, { h: 3.6, mat: 'd', flush: true });
    K.c(39 + X, 54 + X, cy - r - 1.2, cy - r + 2.6, 2.7, 'w', w); K.at('fore', 47 + X, cy - 5.4, -4);
  }
  if (W) {
    slantButt(K, 0, 0); K.c(-13, -8.6, -6.6, 1.6, 3.1, 'w', { st: 'grain', long: 'y', tone: -1 }); K.c(-13.2, -8.5, 0.2, 2.5, 3.15, 'd', { tone: 1.4 });
    K.c(-3.4, 5.4, 1.2, 4.5, 2.95, 'd', { tone: 0.6 }); K.at('grip', 0, 0, 0); K.rake = -1.15;
    K.c(2.4, 8.1, -3.3, -1.1, 0.9, 'd', { long: 'x', tone: 0.8 }); K.c(1.4, 2.9, -2, 1.6, 0.8, 'd', { long: 'y' }); K.c(4.8, 5.9, -1.3, 1.6, 0.6, 'm', { name: 'trigger' });
  } else { grip(K, 0.4, 5.4, null, 13); triggerGuard(K, 3.8, 4.8); stock(K, -6.4 + X, 11.6 + Y, K.pt.stk); }
  if (K.pt.sgt === 'scope') {
    slabSight(K, 5.9 + X, 44.9 + X, top, 2.35);
    K.c(e - 7.1, e - 1.9, cy + 4.6, cy + 6.45, 1.4, 'd', { long: 'x' }); K.c(e - 3.7, e - 1.3, cy + 6.2, cy + 9.8, 1.3, 'd'); K.c(e - 3.5, e - 1.6, cy + 9.6, cy + 15, 1, 'd');
  } else sight(K, 4 + X, e - 4, top);
  if (K.pt.und && K.pt.und !== 'none') under(K, 45 + X, e, cy - r + 0.7);
  extras(K, 2 + X, 36 + X, top, 2 + Y, hz);
}

// concept_weapons_scrap_00: two barrels side by side under a copper strap, dark wood beneath, cut down to a wooden grip
function sawnShotgun(K) {
  const L = roles(K), yb = 5.4, y1 = 15.6, x0 = -7, l = reach(K, 33), P = L.panel;
  K.c(x0, 9, yb + 3, y1, 4.4, P, skin(K, { long: 'x' })); K.c(5, 10.6, yb + 2, y1 + 1.4, 4.8, L.frame, skin(K)); K.c(x0 + 3, 8, y1 - 0.2, y1 + 1.4, 2.8, L.frame, { long: 'x' });
  both((s) => { K.dia(10, 10 + l, y1 - 3, 3.9, P, { ...skin(K), ...BORE }, s * 3.6); K.dia(8.6 + l, 10.6 + l, y1 - 3, 4.1, 'd', BORE, s * 3.6); });
  K.c(10, 9 + l, y1 - 6, y1 - 1.4, 1, 'd', { long: 'x' });
  K.c(x0 + 1, 6, yb - 0.4, yb + 3.4, 3.2, 'w', { st: 'grain', long: 'x' }); K.c(5.8, 2 + l, yb + 0.4, y1 - 5.6, 3.6, 'w', { st: 'grain', long: 'x' }); K.dia(1.6 + l, 6 + l, yb + 3.6, 2.7, L.frame);
  K.at('fore', 20, yb + 1, -4); K.at('magwell', 9.4, y1 - 2, -5.4); K.at('muzzle', 11 + l, y1 - 3);
  if (K.pt.stk === 'none' || !K.pt.stk || K.pt.stk === 'fold') { grip(K, 0.4, yb + 1, 'wood', 13, { rake: -0.66 }); K.at('stock', x0, yb + 6); } else { grip(K, 0.4, yb + 1, null, 13); stock(K, x0, y1 - 2, K.pt.stk); }
  triggerGuard(K, 3.4, yb + 0.2);
  both((s) => K.box(x0 - 2, y1 - 1.6, s > 0 ? 0.8 : -2.2, x0 + 1.6, y1 + 2.4, s > 0 ? 2.2 : -0.8, 'd', { name: 'hammer' }));
  sight(K, x0 + 4, 8 + l, y1 + 1.4);
  K.at('eject', 7, y1, 4);
  extras(K, x0, 9, y1, yb, 4.4);
  breech(K, 10.6, yb + 1, y1 - 3);
}

// ... a pump gun of copper: slab breech, a barrel on its edge over a tube, a wooden pump in a copper frame, a pale clamp
function pumpShotgun(K) {
  const L = roles(K), f = L.frame === 'd' ? 'p' : L.frame, yb = 6, y1 = 17, x0 = -8, x1 = 15, cy = 13.4, l = reach(K, 36), box = K.pt.mag !== 'tube' && K.pt.mag !== 'none' && K.pt.mag;
  K.c(x0, x1, yb, y1, 4, f, skin(K, { long: 'x', marks: [[0.5, 0.5, 9.5, 1.5]] })); K.c(x0 + 1.4, x1 - 0.6, y1 - 0.2, y1 + 1.2, 2.6, f, { long: 'x' });
  slot(K, 2, 12, y1 - 3.8, 4, { mat: 'm' });
  const B = barrel(K, x1 - 0.6, x1 + l, cy, 3.6, { mat: K.f === 'meridian' || K.f === 'foundry' ? 'm' : f });
  if (K.pt.mz === 'none' && K.f !== 'meridian') K.pt.mz = 'brake';
  muzzle(K, B);
  K.dia(x1 - 0.6, x1 + l * 0.86, yb + 3, 2.3, K.f === 'scrap' ? f : 'm');
  const wood = L.fore === 'w' ? 'w' : 'd';
  K.c(x1 + 6, x1 + 20, yb - 0.4, yb + 6, 3.4, f === 'p' && K.f === 'meridian' ? 'd' : f, { name: 'pump', long: 'x' });
  both((s) => K.box(x1 + 8.4, yb + 0.6, s > 0 ? 3.3 : -3.8, x1 + 17.6, yb + 5, s > 0 ? 3.8 : -3.3, wood, { st: wood === 'w' ? 'grain' : 'ribbed', long: 'x', name: 'pump' }));
  K.at('fore', x1 + 13, yb + 0.6, -3.8);
  K.prism('x', x1 + l * 0.7, x1 + l * 0.7 + 7, [yb + 3.2, 0], 3.4, 'l', { st: 'metal' }); K.c(x1 + l * 0.7 + 1.6, x1 + l * 0.7 + 5, yb + 5, cy - 1, 2.2, 'l');
  if (box) magazine(K, 7.4, 14.6, yb + 0.6, K.pt.mag); else K.at('magwell', 8, yb + 2, -5);
  grip(K, 0.4, yb + 0.8, K.f === 'scrap' || K.f === 'foundry' ? 'wood' : null, 13); triggerGuard(K, 3.8, yb + 0.4);
  stock(K, x0, y1 - 1.6, K.pt.stk);
  sight(K, x0 + 3, x1 + l - 3, y1 + 1.2);
  if (K.pt.und === 'bayonet' && K.f === 'scrap') {
    // a stepped slab of plum steel edged in copper
    const bx = x1 + l * 0.9, by = yb - 1;
    K.c(bx - 3, bx + 1.4, by - 4, yb + 3, 1.6, f); K.c(bx + 1, bx + 24, by - 1.6, by + 1.6, 0.7, 's', { name: 'blade', long: 'x' }); K.c(bx + 1, bx + 21, by - 4.4, by - 1.5, 0.7, f, { name: 'blade', long: 'x' });
    K.c(bx + 24, bx + 27, by - 0.6, by + 1.6, 0.6, f, { name: 'blade' }); K.c(bx + 21, bx + 24, by - 3.2, by - 1.5, 0.6, f, { name: 'blade' }); K.at('tip', bx + 27, by);
  } else under(K, x1 + 20, x1 + l, yb);
  extras(K, x0, x1, y1, yb, 4);
}

// concept_special_shotgun_00: four black barrels in two bars, leaning together like a roof, a plate of worked brass over each pair of
// mouths; rust-red wood let in along the ridge, walnut beneath and away through a wrist to the butt; a brass guard, a brass seat for the hammer
function greatDouble(K, W) {
  const h = W ? 0 : 7, x1 = 15, l = reach(K, 39), e = x1 + l, hy = h + 3.65, w = { st: 'grain', long: 'x' };
  K.den = 0.55;
  // the breech: a black block, a deeper one before it, brass behind them
  K.c(4.5, 6.6, h - 1.4, h + 8.4, 4.2, 'p', { long: 'y' }); K.c(6.4, 14.6, h - 0.8, h + 8.3, 4, 'p', skin(K, { long: 'x' })); K.c(7.7, x1, h - 1.5, h + 7.3, 5.4, 'p', skin(K, { long: 'y', tone: 0.4 })); K.c(3.1, 4.7, h + 0.1, h + 5.4, 3.4, 'a', { long: 'y', tone: -1 });
  K.c(5.1, 8.6, h + 8.2, h + 8.9, 1.7, 'a', { name: 'hammer' }); K.c(4.4, 6.7, h + 8.7, h + 10, 0.9, 'd', { name: 'hammer', tone: 1.6 });
  // the bars, each with two mouths in its plate, along its long side
  both((s) => {
    const t = (a, b, u, v, m, o) => K.box(a, hy - v, s * 4.31 - u, b, hy + v, s * 4.31 + u, m, { st: 'metal', long: 'x', ...o, rot: [s * Q4, 0, 0], piv: [a, hy, s * 4.31] });
    t(x1 - 0.1, e + 0.2, 3.7, 2.1, 'p', { faces: { nx: 'pair' } }); t(e, e + 2.3, 4.4, 2.8, 'a', { faces: { px: 'pair' } });
  });
  K.c(x1 - 0.1, e - 0.4, hy - 2, h + 6.2, 2.4, 'p', { long: 'x', tone: -0.6 }); K.at('muzzle', e + 2.8, hy);
  // along the ridge: wood, then an iron block with a bead on it
  const rib = K.spec.pal && K.spec.pal.c ? 'c' : 'w';
  K.c(11.4, x1, h + 4, h + 7.75, 2.7, rib, { ...w, tone: 1.4 }); K.c(x1 - 0.1, 29, h + 4, h + 7.7, 2.7, rib, { ...w, tone: 1.4 }); K.c(30, 33.9, h + 5, h + 8.5, 2.2, 'd', { tone: 1.6 }); K.c(31.8, 32.7, h + 8.4, h + 9.9, 0.45, 'd', { tone: 1.6 });
  // walnut beneath, in two lengths, iron between them and round the end of it
  K.c(13.4, x1, h - 5.9, h - 1.3, 2.5, 'w', w); K.c(x1 - 0.1, 24.4, h - 5.9, h + 1, 2.5, 'w', w); K.c(24.2, 28.6, h - 4.6, h + 0.6, 2, 'd', { tone: 0.8 }); K.c(28.5, 39.3, h - 4.2, h + 0.6, 2.2, 'w', w); K.c(32.8, 34.6, h - 4.35, h + 0.4, 2.35, 'd', { tone: 0.8 }); K.at('fore', 22, h - 5, -3); K.at('magwell', x1 - 1, hy + 1, -8.6); K.at('eject', x1 - 2, h + 8, 3);
  if (W) {
    // the wrist and the butt, one straight block turned up toward the breech; an iron pad on its comb
    turned(K, -24.7, -12.9, 33, 6.3, 2.9, Q8, 'w', w); K.c(-27.4, -24.2, -12.8, 0.2, 2.9, 'w', { st: 'grain', long: 'y' }); K.c(-29.2, -27.3, -11.8, -1, 3.1, 'd', { tone: 1 });
    K.c(-26.3, -13.6, -6.5, 0.6, 3.7, 'm', { st: 'ribbed', long: 'y', tone: 0.4 }); if (K.has('inlay')) emblem(K, -22, -9.4, 2.9, 2, 'a'); K.at('grip', 0, 0, 0); K.rake = -1.15; K.at('stock', -29.2, -6);
    K.c(4.6, 6.4, -4.6, -1.2, 0.8, 'a', { tone: -1.6 }); K.c(6.4, 11.6, -6.5, -4.7, 0.8, 'a', { long: 'x', tone: -0.6 }); K.c(11.5, 13.3, -6.2, -1.3, 0.8, 'a', { long: 'y', tone: -0.6 }); K.c(8, 9.3, -4, -1.2, 0.5, 'd', { name: 'trigger', tone: 2 });
  } else { grip(K, 0.4, h - 0.2, null, 13); triggerGuard(K, 3.6, h - 0.8, 'a'); stock(K, 4.6, h + 6.4, K.pt.stk); }
  if (K.pt.sgt === 'dot' || K.pt.sgt === 'scope') sight(K, 9, 30, h + 8.4); else K.at('sight', 6, h + 11);
  if (K.pt.und && K.pt.und !== 'none') under(K, 38, e, h - 2);
  extras(K, 4.5, x1, h + 8.3, h - 1.4, 5);
  breech(K, x1, h - 0.4, hy);
}

// two barrels side by side on their edge, a band round each before its mouth; walnut under them and away to the butt
function doubleShotgun(K, W) {
  if (K.spec.pk === 'old_black_brass') return greatDouble(K, W);
  K.den = 0.5;
  const yb = W ? -0.6 : 6, x0 = W ? 3 : -8, x1 = x0 + 11, y1 = yb + 11, cy = yb + 7.4, l = reach(K, 42);
  const r = 3.8, zz = r * 0.98, m = K.spec.pk === 'old_walnut_iron' || K.f === 'foundry' ? 'l' : 'm', brass = K.f !== 'oldworld' ? 'a' : 'l';
  K.c(x0, x1, yb + 1, y1, 4.2, 'p', skin(K, { long: 'x' })); K.c(x0 - 1, x0 + 1, yb + 0.6, y1 - 1, 3.6, brass); K.c(x0 + 1.6, x1 - 0.6, y1 - 0.2, y1 + 1.4, 2.6, 'd', { long: 'x' });
  both((s) => {
    K.dia(x1 - 0.2, x1 + l, cy, r, m, { ...skin(K), ...BORE }, s * zz);
    K.dia(x1 + l - 0.4, x1 + l + 2.4, cy, r + 0.7, brass, BORE, s * zz); K.dia(x1 + l * 0.5, x1 + l * 0.5 + 2, cy, r + 0.4, brass, {}, s * zz);
  });
  K.c(x1 - 5, x1 + 14, cy + r * 0.5, cy + r * 0.92, 2, 'w', { st: 'grain', long: 'x', tone: 1.2 }); K.c(x1, x1 + l - 1, cy - r + 0.8, cy + r * 0.52, 0.9, 'd', { long: 'x' });
  K.c(x1 - 0.4, x1 + 17, yb - 2.6, cy - r * 0.45, 3.7, 'w', { st: 'grain', long: 'x' }); K.c(x1 + 16.6, x1 + 18.6, yb - 2, cy - r * 0.5, 3.4, 'd');
  K.at('fore', x1 + 8, yb - 1.4, -4); K.at('magwell', x1 - 1, cy + 1, -r - 3.6); K.at('muzzle', x1 + l + 2.8, cy); K.at('eject', x1 - 2, y1, 3);
  K.c(x1 + 2, x1 + 4, cy + r * 0.6, cy + r + 2.6, 0.7, 'd'); K.c(x1 + l - 4, x1 + l - 3, cy + r * 0.4, cy + r + 1.6, 0.5, 'd');
  if (W) { wristStock(K, x0 + 0.4, yb, y1 - 2.4, { pad: 'd', gem: K.has('inlay') }); triggerGuard(K, x0 + 1.4, yb + 1.2, 'm'); } else { grip(K, 0.4, yb + 1.6, null, 13); triggerGuard(K, 3.6, yb + 1.2); stock(K, x0 - 0.6, y1 - 1.4, K.pt.stk); }
  both((s) => { K.box(x0 + 1, y1 - 1, s > 0 ? 2 : -3.4, x0 + 3.4, y1 + 2.2, s > 0 ? 3.4 : -2, 'm', { name: 'hammer' }); });
  if (K.pt.sgt === 'dot' || K.pt.sgt === 'scope') sight(K, x0 + 3, x1 + 14, y1 + 1.4); else K.at('sight', x0 + 4, y1 + 3.4);
  if (K.pt.und && K.pt.und !== 'none') under(K, x1 + 18, x1 + l, yb - 1);
  extras(K, x0, x1, y1, yb + 1, 4.2);
  breech(K, x1, yb + 1.4, cy);
}

// a gun that breaks at the breech to load: everything ahead of x swings down on a hinge there (reload.js 'break'), the mouths of its
// chambers in its back end - unless it takes a magazine
function breech(K, x, y, cy) {
  if (K.pt.mag !== 'tube' && K.pt.mag !== 'none' && K.pt.mag) return;
  for (const b of K.boxes) {
    if (['hammer', 'trigger', 'bolt'].includes(b.name)) continue;
    if (b.a[0] < x - 0.7) { if (b.b[0] > x && !b.rot && !b.ends) b.b[0] = x; continue; }        // (a pipe that ran on past the breech stops at it)
    b.name = 'brk';
    if (b.dia && Math.abs(b.piv[1] - cy) < 0.5 && b.a[0] < x + 0.7) b.faces = { ...(b.faces || {}), nx: 'bore' };
  }
  K.at('hinge', x, y);
}

GUNS.shotgun = (K) => {
  const stk = K.pt.stk || 'wood', W = ['wood', 'heavy'].includes(stk) && K.f !== 'meridian' && K.f !== 'foundry';
  const twin = K.pt.bar === 'twin';
  if (K.f === 'oldworld') { K.pt.bar = 'twin'; return doubleShotgun(K, W || stk === 'padded'); }
  if (K.f === 'neon' || K.f === 'relic') {
    if (twin) return doubleShotgun(K, false);
    return K.f === 'neon' ? neonShotgun(K) : keeperShotgun(K);
  }
  if (twin) return K.f === 'scrap' ? sawnShotgun(K) : doubleShotgun(K, W);
  if (K.f === 'scrap') return W || K.pt.bdy !== 1 ? slottedShotgun(K, W) : pumpShotgun(K);
  return pumpShotgun(K);
};

// concept_weapons_futuristic_00, the box with four mouths, carried to the shoulder
function neonShotgun(K) {
  const yb = 6, y1 = 18, x0 = -8, x1 = 18, l = reach(K, 24), cy = 12, box = K.pt.mag !== 'tube' && K.pt.mag !== 'none' && K.pt.mag;
  K.c(x0, x1, yb, y1, 4.2, 'p', skin(K, { long: 'x' })); K.dia(x0 - 3, x0 + 0.2, cy, 4.6, 'p'); K.c(x0 + 3, x1 - 2, y1 - 0.2, y1 + 1.2, 2.6, 'p', { long: 'x' });
  both((s) => { K.box(8, yb + 1.4, s > 0 ? 4 : -4.7, x1 - 1, y1 - 1.2, s > 0 ? 4.7 : -4, 's'); });
  for (let i = 0; i < 2; i++) K.c(x0 + 1.2 + i * 3.6, x0 + 3.4 + i * 3.6, yb - 0.5, y1 + 0.5, 4.8, 'a', { long: 'y' });
  for (const y of [yb + 3.4, y1 - 3.2]) both((s) => K.box(x1 - 0.6, y - 2.6, s > 0 ? 0.2 : -4.8, x1 + l, y + 2.6, s > 0 ? 4.8 : -0.2, 'p', { st: 'metal', long: 'x', ...BORE }));
  K.c(x1 + l - 6, x1 + l - 3, yb - 0.4, y1 + 0.4, 5.3, 'a', { long: 'y' }); K.c(x1 + 4, x1 + 6.4, yb - 0.4, y1 + 0.4, 5.3, 's', { long: 'y' });
  K.at('muzzle', x1 + l + 0.6, cy);
  K.c(x1 + 1, x1 + 14, yb - 3, yb + 0.6, 3.4, 's', { long: 'x', name: 'pump' }); K.at('fore', x1 + 8, yb - 2, -3.8);
  if (box) magazine(K, 8, 15.4, yb + 0.6, K.pt.mag); else K.at('magwell', 9, yb + 2, -5.4);
  slot(K, 0, 7.6, y1 - 3.4, 4.2, { gem: true, mat: 's' });
  grip(K, 0.4, yb + 0.8, null, 13); triggerGuard(K, 3.6, yb + 0.4);
  if (K.pt.stk && K.pt.stk !== 'none') stock(K, x0 - 2.6, y1 - 2, K.pt.stk); else K.at('stock', x0 - 3, cy);
  horns(K, 3, y1 + 1); sight(K, x0 + 8, x1 + l - 8, y1 + 1.2);
  if (K.pt.und && K.pt.und !== 'none' && K.pt.und !== 'bayonet') under(K, x1 + 14, x1 + l, yb);
  extras(K, x0 + 8, x1, y1, yb, 4.2);
}

// concept_weapons_hiddencivil_00: gold and steel, the barrel under a toothed strip of steel, a deep butt that drops to a heel
function keeperShotgun(K) {
  const yb = 6, y1 = 16.6, x0 = -20, x1 = 9, cy = 12.8, l = reach(K, 32), box = K.pt.mag !== 'tube' && K.pt.mag !== 'none' && K.pt.mag;
  K.c(x0 + 1, x1, yb + 1.4, y1 - 2.4, 3.9, 'p', skin(K, { long: 'x' })); K.c(x0, x1, y1 - 2.6, y1 + 0.6, 3.4, 's', { long: 'x' }); K.c(x0, x0 + 10, yb - 6.6, yb + 2, 3.7, 'p', skin(K, { long: 'y' })); K.c(x0 - 1.8, x0 + 0.2, yb - 5, y1 - 1, 3.6, 's');
  K.c(x1 - 0.6, x1 + 3, yb - 0.6, y1 + 2, 4.4, 's', { long: 'y' });
  const B = barrel(K, x1 + 2, x1 + l, cy, 3.4, { bare: true });
  rib(K, x1 + 3, x1 + l - 2, cy + 2, y1 + 2, 's', 1.7);
  if (K.pt.mz === 'none') K.pt.mz = 'brake';
  muzzle(K, B);
  K.c(x1 + 2.6, x1 + 19, yb + 0.4, cy - 1.8, 3.3, 's', { long: 'x', name: 'pump' }); K.c(x1 + 13, x1 + 15.4, yb, cy - 1.6, 3.7, 's', { name: 'pump' }); K.at('fore', x1 + 11, yb + 1.4, -3.7);
  if (box) magazine(K, -12, -4.6, yb + 1.8, K.pt.mag); else K.at('magwell', 2, yb + 3, -5);
  slot(K, -8, 2, yb + 6, 3.9, { gem: true, mat: 's' });
  grip(K, 0.6, yb + 1.8, null, 13.4); triggerGuard(K, 4, yb + 1.4);
  K.at('stock', x0 - 1.8, yb + 2);
  horns(K, -8, y1); sight(K, -2, x1 + l - 3, y1 + 0.6);
  if (K.pt.und && K.pt.und !== 'none' && K.pt.und !== 'bayonet') under(K, x1 + 18, x1 + l, yb + 1);
  extras(K, -16, x1, y1, yb + 1.4, 3.9);
}

// concept_blunderbust_00: walnut and pale iron; a barrel on its edge, a dark band round it, opening straight to a square bell; the flint in
// its hooked hammer on a plate with a hole in it, stood on its corner; the grip a block of walnut turned down and back out of the lock, shod
// in iron
GUNS.blunderbuss = (K) => {
  const cy = 7.6, l = 26 + (K.pt.bar === 'long' ? 7 : K.pt.bar === 'short' ? -6 : 0), x1 = 18, e = x1 + l, bb = K.spec.pk === 'old_black_brass', m = bb ? 'p' : 'l', cap = bb ? 'a' : m, w = { st: 'grain', long: 'x' };
  K.den = 0.4;
  // the butt: turned up toward the lock, its comb level; an iron strip behind, a ribbed pad on it
  turned(K, -23.9, -12.7, 23, 7, 2.9, Q8, 'w', w); K.c(-26.7, -4.4, -6, 2.2, 3, 'w', w); K.c(-26.7, -23.4, -12.9, -5.6, 2.8, 'w', w); K.c(-28, -26.6, -12.4, 1.2, 3.2, 'm', { tone: 0.6 });
  K.c(-24.4, -9.4, -5.7, 3.3, 3.6, bb ? 'd' : 'm', { st: 'ribbed', long: 'y', tone: bb ? 1 : -0.6 }); K.at('stock', -28, -6);
  // the grip, an iron foot on it and a strap down its front
  turned(K, -4, -8.2, 4.3, 6.8, 3.4, Q4, 'm', { tone: -0.4, den: 0.44 }); turned(K, -1, -5.2, 13, 6.8, 3, Q4, 'w', { st: 'grain' }); turned(K, -1.05, -5.45, 8, 0.5, 1, Q4, 'm', { tone: 1 }); K.at('grip', 0, 0, 0); K.rake = -0.8;
  // the breech: walnut under an iron strap, the sight on that; the iron under the lock
  K.c(4.7, x1 + 0.4, 1, 10.9, 3, 'w', w); K.c(4.7, x1 - 1, 10.8, 12.1, 2, 'm', { long: 'x' }); K.c(6.8, 10.7, 12, 13, 1.6, 'm', { tone: -0.4 }); K.c(6.6, 20, -0.7, 1.4, 3.1, 'm', { long: 'x', tone: -0.6 }); K.c(11, 15.2, -2.4, -0.5, 2.4, 'd');
  // the barrel and its band; the bell half as thick again
  K.dia(x1 - 0.2, e, cy, 5.9, m); K.dia(x1 + l * 0.65, x1 + l * 0.65 + 2.4, cy, 5.95, 'm', { tone: -1.2 });
  if (K.pt.mz === 'flare' || !K.pt.mz || K.pt.mz === 'none') { K.dia(e - 0.2, e + 9.2, cy, 7.7, cap, BORE); K.at('muzzle', e + 9.8, cy); } else muzzle(K, { x: e, y: cy, r: 5.6 });
  // walnut under it, in two lengths, a black clamp between them that holds the rod
  const c = x1 + l * 0.65 + 0.5;
  K.c(x1 - 0.9, c, -2, 5.1, 3.3, 'w', w); K.c(c - 0.2, c + 2.1, 1.4, 5, 3.45, 'd', { tone: 0.4 }); K.c(c + 2, c + 6.4, 1.3, 5.1, 3.3, 'w', w); K.c(c, c + 2.2, -2, 1.5, 2.7, 'd', { tone: -0.6 }); K.at('fore', x1 + 8, -1, -3.7);
  K.dia(20.8, c + 0.2, -1.9, 1.5, 'm', { name: 'rod', tone: -0.8 }); K.dia(c + 2, c + 10.2, -1.9, 1.9, m, { name: 'rod' });
  flintLock(K, 11.7, 5.7, 4.6, 6.2);
  // the trigger, and a guard of square links
  K.c(6.4, 8.3, -2.6, -0.5, 0.6, 'm', { name: 'trigger' }); K.c(8.3, 10.3, -4.9, -2.8, 0.9, 'm'); K.c(10.2, 16.6, -7.2, -5, 0.9, 'm', { long: 'x' }); K.c(16.5, 18.6, -5.1, -1.9, 0.9, 'm', { long: 'y' });
  K.at('sight', 6, 14); K.at('eject', 12, 11, 3);
  if (K.pt.sgt === 'iron') sight(K, 6.8, e - 1, 12.1);
  if (K.pt.und === 'bayonet') under(K, x1 + 20, e, -1);
  extras(K, 5, x1, 11, 1, 3);
};

// ------------------------------------------------------------------------------------------------- the heavy ones
// concept_minigun_00: held from above.  A copper housing with a slit in it on a wider box with a dark plate let in, a plate leaning on its
// back; a copper bulkhead, an iron one before it, square black barrels in a cross clamped in copper, four bored blocks round a black spindle
// at the front; the drum beneath.  A post of oxblood wood and iron behind (the right hand's), a bar of it slung across two irons (the left's)
GUNS.minigun = (K) => {
  // (the picture's places, from the middle of the post)
  const X = 15, Y = -29, L = roles(K), f = L.frame === 'd' ? 'p' : L.frame, l = reach(K, 35.9), b = K.pt.bar === 'heavy' ? 2.05 : 1.7, cy = 12.5 + Y, x1 = 15 + X, e = x1 + l, D = { name: 'drum' };
  const c = (x0, x1, y0, y1, hz, m, o) => K.c(x0 + X, x1 + X, y0 + Y, y1 + Y, hz, m, o), bx = (x0, y0, z0, x1, y1, z1, m, o = {}) => K.box(x0 + X, y0 + Y, z0, x1 + X, y1 + Y, z1, m, o.piv ? { ...o, piv: [o.piv[0] + X, o.piv[1] + Y, o.piv[2]] } : o), P = (o) => skin(K, { long: 'x', ...o });
  K.den = 0.54;
  // the housing, its slit; the box it sits on
  c(-14.1, -0.4, 6, 20.4, 3.6, f, P()); c(-0.6, 8.4, 6, 17.1, 3.6, f, P()); c(-0.6, 6.6, 17, 19.7, 3, 'm', { long: 'x', tone: 1 }); c(6.4, 8.4, 16.8, 20.6, 4.3, f, P());
  c(-5.8, 6.4, 6, 13.4, 7.2, f, P({ tone: -0.6 })); both((s) => { bx(-4.3, 7.4, s > 0 ? 7 : -7.5, 5.6, 13.2, s > 0 ? 7.5 : -7, 'm', { long: 'x', tone: 0.4 }); bx(-7.4, 14.3, s > 0 ? 3.4 : -3.72, -0.7, 15.7, s > 0 ? 3.72 : -3.4, 'd', { st: 'hole', long: 'x' }); });
  bx(-11.9, 7, -6, -8.9, 18.4, 6, f, { ...P({ long: 'y', tone: -1.4 }), rot: [0, 0, 0.36], piv: [-10.4, 12.7, 0] });
  // the bulkheads, and what turns before them
  c(8.2, 11.7, 4.5, 19.7, 7.45, f, P({ long: 'y' })); c(6.2, 8.3, 4.4, 14, 7.45, f, P({ long: 'y', tone: -0.6 })); c(11.6, 15, 5.7, 19, 6.75, 'm', { long: 'y', tone: 0.2 });
  cross(K, x1 - 0.1, e, cy, 4.2, b, f, 'd', [x1 - 0.1, x1 + l * 0.273, x1 + l * 0.635], { ...D, tone: 0.5, w: 3.2, k: 2.45 - b, out: 0.85, end: 3.2, sp: 1.65, nose: 1.2 });
  K.at('drumAxis', x1, cy); K.at('muzzle', e + 1.8, cy);
  if (K.pt.mz === 'comp' || K.pt.mz === 'flash') for (const [u, v] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) K.box(e - 0.1, cy + u * 5.05 - 1.5, v * 5.05 - 1.5, e + (K.pt.mz === 'comp' ? 3.6 : 2.2), cy + u * 5.05 + 1.5, v * 5.05 + 1.5, 'd', { ...D, ...BORE });
  // the bar across, its ends iron, on two irons leaning back
  const g = K.pt.grp === 'wrapped' ? { m: 'd', o: { st: 'wrap' } } : { m: 'w', o: { st: 'grain' } }, ir = { tone: -0.2 };
  K.box(2.4 + X, 25.8 + Y, -4.4, 5.5 + X, 28.9 + Y, 6.6, g.m, { ...g.o, long: 'z', tone: 1 });
  both((s) => { bx(2.2, 25.6, s > 0 ? 6.4 : -7.4, 5.7, 29.1, s > 0 ? 9.9 : -4.2, 'l', { ...ir, tone: -0.8, long: 'z' }); bx(3.6, 14, s > 0 ? 6 : -5.9, 5.3, 29.9, s > 0 ? 7.7 : -4.2, 'l', { ...ir, long: 'y', rot: [0, 0, 0.185], piv: [3.6, 25.5, 0] }); });
  // the post, leaning back with them: an iron foot, wood, an iron band and a cap; the trigger before it
  const q = { rot: [0, 0, 0.31], piv: [-11.9, 21, 0] };
  bx(-13.7, 19.4, -3, -10.1, 21.8, 3, 'l', { ...q, tone: -1 }); bx(-13.7, 21.6, -2.9, -10.1, 28.6, 2.9, g.m, { ...g.o, long: 'y', ...q, tone: 1 }); bx(-13.75, 28.4, -2.95, -10.05, 30, 2.95, 'l', { ...q, tone: -0.4 }); bx(-14, 29.8, -3.2, -9.8, 32, 3.2, 'l', { ...q, tone: -0.8 });
  bx(-10, 24, -0.6, -8.9, 27.2, 0.6, 'd', { ...q, name: 'trigger' });
  K.at('grip', 0, 0, 0); K.rake = 0.31; K.at('fore', 4 + X, 27.4 + Y, -4); K.at('foreFP', 4 + X, 27.4 + Y, 1.1); K.fore = 'z'; K.at('stock', -14 + X, 12 + Y); K.at('eject', 4 + X, 15 + Y, 7.6); K.at('sight', 0, 6);
  if (K.pt.sgt === 'iron') { c(9, 11, 19.5, 21, 1.6, 'd'); c(9.6, 10.6, 20.8, 25, 0.5, 'd'); }
  // what it eats: a drum hung along it under the bulkheads, clear of the barrels as they turn
  const mg = K.pt.mag || 'drum';
  if (mg === 'drum') { K.prism('x', 4.9 + X, 14.7 + X, [4.6 + Y, 0], 7.3, 'm', { name: 'mag', st: 'metal', calm: 1.4 }); K.at('magwell', 10 + X, 5 + Y); } else magazine(K, 5 + X, 12 + X, 5.4 + Y, mg);
  if (K.pt.und === 'canister') under(K, x1 + 2, e, cy - 7);
  extras(K, -13 + X, -1 + X, 20.4 + Y, 6 + Y, 3.6);
};

// concept_railgun_alien_00: a slab dappled teal and pale green, a plate with a hole in it stood on its corner in its side; two rails and
// the posts between them, daylight through; a great square muzzle on a neck; three blocks of cold light hung beneath over a lower rail; two
// bars back to a butt of dark teal
function hollowRailgun(K) {
  const o = skin(K), ox = { ...o, long: 'x' }, oy = { ...o, long: 'y' }, teal = K.spec.pk === 'hollow_teal', bar = teal ? 'l' : 'm', pale = { st: teal ? 'mottle' : 'metal' }, dk = { st: 'metal' };
  const n = K.pt.bar === 'long' ? 9 : K.pt.bar === 'short' ? 5 : 7, X = 28.4, e = X + n * 4.04 - 2;
  K.den = 0.5;
  // the body, its corners cut away behind and below; a plate along its back, a crest at the rear end of that
  K.c(-0.7, 8.2, 5.2, 15.8, 4.4, 'p', { ...dk, long: 'x', tone: -1.4 }); K.c(8, 28.4, 5.2, 10.6, 4.4, 'p', ox); K.c(8, 28.4, 10.4, 15.8, 4.4, 's', { ...pale, long: 'x' }); K.wedge(-3.5, -0.6, [7.2, 15.6, 4.1], [4.6, 15.8, 4.4], 'p', { ...dk, tone: -1.6 }); K.c(-4.5, -3.3, 11.2, 15.6, 4, 'p', { ...dk, tone: -1 }); K.c(16, 26, 2.8, 5.4, 4.2, 'p', { ...dk, long: 'x' }); K.wedge(25.9, 28.5, [2.8, 5.4, 4.2], [3.5, 5.4, 4.2], 'p', dk);
  K.c(-2.4, 2.8, 15.6, 17.3, 1.4, 'p', dk); K.c(4.8, 44, 15.4, 16.6, 1.6, 'm', { long: 'x' });
  emblem(K, 20.9, 7.9, 4.2, 4.3, 's', 'stud', 0.7);
  // the rails, the posts
  K.c(9, e + 2.6, 13.1, 15.5, 4.5, 's', { ...pale, long: 'x' }); K.c(X - 0.2, e, 7, 9.1, 4.5, 'p', ox); K.c(X - 0.2, e, 4.7, 7.1, 4.4, 'p', { ...dk, long: 'x', tone: 0.6 });
  for (let i = 0; i < n; i++) both((s) => K.box(X + i * 4.04, 8.9, s > 0 ? 3.7 : -4.45, X + i * 4.04 + 2, 13.3, s > 0 ? 4.45 : -3.7, 's', { ...dk, long: 'y', tone: -0.3 }));
  if (K.pt.bar === 'coil') for (let i = 1; i < n; i += 2) K.c(X + i * 4.04 - 0.2, X + i * 4.04 + 2.2, 4.4, 15.8, 4.8, 'g', { st: 'glow', long: 'y' });
  // the neck, the muzzle
  K.c(e - 0.2, e + 4.4, 4.9, 13, 4, 'p', { ...o, long: 'y' }); K.dia(e + 1.8, e + 4.4, 9.1, 5.4, 'p', o); K.dia(e + 4.2, e + 8.3, 9.2, 5.9, 'p', { ...pale, tone: 1.4 }); K.dia(e + 8.2, e + 8.6, 9.2, 5.85, 'p', { ...dk, tone: 0.8, ...BORE });
  if (K.pt.mz === 'crystal' || K.pt.mz === 'coil_tip') { K.dia(e + 8.2, e + 11, 9.2, 3.2, 'g', { st: 'crystal_glow' }); K.at('muzzle', e + 11.6, 9.2); } else K.at('muzzle', e + 9, 9.2);
  // the cells, each hung by a dark cap; the first of them comes away
  for (let i = 0; i < Math.max(3, n - 5); i++) {
    const x = 30.7 + i * 9.6, mg = i === 0 ? 'mag' : undefined, t = { name: mg, rot: [0, Q4, 0], piv: [x, 0, 0], long: 'y' };
    K.c(x - 2, x + 2, 2.4, 5, 2, 'p', { ...dk, tone: -0.6, ...t }); K.c(x - 3.05, x + 3.05, -3.7, 2.6, 3.05, 'g', { st: 'glow', ...t });
  }
  K.at('magwell', 31.7, 3.6);
  // the lower rail on its struts
  K.c(3, e + 0.8, -5.7, -3.5, 2.25, 'p', ox); for (const x of [17.4, 21.4, 25.4]) K.c(x, x + 2, -3.6, 3, 1.5, 's', { ...dk, long: 'y', tone: -0.8 }); K.at('fore', 23, 3.6, -4.6);
  grip(K, 3.37, 4.55, K.pt.grp || 'chitin', 14, { rake: -0.272, w: 1.07, edge: 'p', mat: 's', ...pale }); K.box(4.2, -3.4, -2.2, 6.8, 5.2, 2.2, 's', { ...pale, long: 'y', rot: [0, 0, -0.272], piv: [3.37, 4.55, 0] }); K.c(7.8, 9.8, 2.2, 5.4, 0.6, 'd', { name: 'trigger' });
  if (K.pt.stk === 'none') K.at('stock', -4.5, 9);
  else {
    // two bars, the lower one cranked down to the grip, out of a thin slab of a butt
    K.dia(-20.4, -3.4, 9.7, 2.35, bar); K.dia(-20.4, -13.4, 1.6, 2.3, bar); K.box(-14.6, -0.1, -1.7, -2.2, 3.2, 1.7, bar, { long: 'x', rot: [0, 0, -0.44], piv: [-13.8, 1.6, 0] });
    K.c(-23.2, -20, -1.5, 15, 2.9, 'p', { ...dk, long: 'y', tone: 0.3 }); K.at('stock', -23.2, 7);
  }
  const s = K.pt.sgt;
  if (s && s !== 'none') sight(K, 6, e - 3, 16.4); else { K.c(41.2, 42.5, 16.4, 17.4, 1.2, 'p', dk); K.at('sight', 6, 18); }
  extras(K, 0, 28, 15.4, 5.2, 4.4);
}

// a railgun of men: their own receiver, two rails with copper round them, a cell in a cradle beneath
GUNS.railgun = (K) => {
  if (K.f === 'hollow') return hollowRailgun(K);
  const yb = 6, y1 = 18, x0 = -9, x1 = 18, l = reach(K, 40), cy = 12.4, neon = K.f === 'neon', relic = K.f === 'relic', low = neon || relic ? 's' : 'd';
  if (relic) split(K, x0, x1, yb, yb + 3.4, y1, 4.2, 'p', 's', { marks: [[0.6, 0.4, 6.5, 5]] });
  else { K.c(x0, x1, yb, y1, 4.2, 'p', skin(K, { long: 'x', marks: neon ? null : [[0.3, 0.3, 3, 6.5], [0.5, 0.3, 3, 6.5]] })); K.dia(x0 - 2.6, x0 + 0.2, cy, 4.8, 'p'); K.c(x0 + 3, x1 - 1, y1 - 0.2, y1 + 1.2, 2.4, low, { long: 'x' }); }
  if (neon) both((s) => { K.box(4, yb + 2.4, s > 0 ? 4 : -4.8, 14, y1 - 2.4, s > 0 ? 4.8 : -4, 's'); K.box(5.4, yb + 3.8, s > 0 ? 4.6 : -5.1, 12.6, y1 - 3.8, s > 0 ? 5.1 : -4.6, 'g', { st: 'glow' }); });
  // the rails
  K.c(x1 - 0.4, x1 + l, y1 - 4, y1 - 0.2, 3, 'p', skin(K, { long: 'x' })); K.c(x1 - 0.4, x1 + l, yb + 0.8, yb + 4.6, 3, low, { long: 'x' }); K.c(x1 - 0.4, x1 + l - 3, cy - 1, cy + 1, 1, 'g', { st: 'glow' });
  const n = K.pt.bar === 'coil' ? 5 : 3;
  for (let i = 0; i < n; i++) { const x = x1 + 3 + i * (l - 8) / n; K.c(x, x + 3, yb + 0.2, y1 + 0.4, 3.8, 'c', { long: 'y' }); }
  K.c(x1 + l - 3.4, x1 + l + 1.6, yb, y1 + 0.6, 4, low); K.c(x1 + l + 1.4, x1 + l + 2, cy - 2.4, cy + 2.4, 2.4, 'd', { st: 'hole' });
  if (K.pt.mz !== 'none') muzzle(K, { x: x1 + l + 1.4, y: cy, r: 2.8 }); else K.at('muzzle', x1 + l + 2.4, cy);
  // the cell in its cradle
  K.c(8, 20, yb - 2, yb + 0.6, 3.4, low, { long: 'x' }); K.c(9, 19, yb - 9.4, yb - 1.8, 3, 'g', { name: 'mag', st: 'glow' }); K.c(8.4, 19.6, yb - 11.4, yb - 9.2, 3.5, 'd', { name: 'mag' }); K.at('magwell', 14, yb - 1.6);
  K.c(x1 + 1, x1 + 16, yb - 2, yb + 1.2, 3.2, low, { long: 'x' }); K.at('fore', x1 + 8, yb - 1, -3.6);
  grip(K, 0.4, yb + 0.8, null, 13); triggerGuard(K, 3.6, yb + 0.4);
  if (K.pt.stk && K.pt.stk !== 'none') stock(K, x0 - 2, y1 - 2, K.pt.stk); else K.at('stock', x0 - 2.6, cy);
  if (neon || relic) horns(K, x0 + 6, y1 + 1);
  slot(K, -3, 3.6, y1 - 3.6, 4.2, { gem: neon || relic, mat: neon || relic ? 's' : 'm' });
  sight(K, x0 + 4, x1 + l - 3, y1 + 1.2);
  if (K.pt.und === 'rail' || K.pt.und === 'canister') under(K, x1 + 16, x1 + l, yb + 0.8);
  extras(K, x0, x1, y1, yb, 4.2);
};

// concept_pistol_alien_00: a crimson plate of a head stood on its corner, an eye of green, gold and white let into it, three hoops of thin
// gold fanned out behind; its back sloping down to a body banded in cyan and black, a thin black rod ringed in gold, a crimson block at the
// mouth with a gold ring standing on it, a stepped crest over the rod; a pod beneath with a stud of gold, links of chain down to the grip
GUNS.raygun = (K) => {
  const o = skin(K), ox = (q) => ({ ...o, long: 'x', ...q }), l = reach(K, 15.6), hx = -1, cy = 14.85, r = 8.1, h = r * S45, by = 12.6, ry = 12.3;
  K.den = 0.46;
  // the head: a thick square plate stood on its corner, the eye let into either side of it; behind the plate its back slopes down to the body
  K.box(hx - h, cy - h, -4.5, hx + h, cy + h, 4.5, 'p', { ...o, rot: [0, 0, -Q4], piv: [hx, cy, 0], faces: { pz: 'eye', nz: 'eye' } });
  K.wedge(hx, 11.9, [13.6, 22.7, 4.3], [13.6, 18.3, 4.3], 'p', ox({ tone: 0.6 })); K.c(11.8, 14.9, 13.6, 18.3, 2.6, 'p', o);
  K.c(0.5, 13.6, 11.2, 13.8, 3.9, 'p', ox({ tone: -1.6 })); K.c(0.8, 14.7, 8.9, 11.4, 4.2, 'd', { long: 'x', tone: 0.4 }); K.c(-1, 13.3, 6.7, 9, 4.3, 'p', ox({ tone: -0.8 }));
  // the hoops: flat, each a square of gold wire with its corners off
  for (const a of [1.05, 0, -1.05]) {
    const t = { rot: [0, 0, -a], piv: [-8.5, 14.9, 0], st: 'metal', tone: a > 0 ? 0.4 : a < 0 ? -0.6 : 0.8 }, x = -10.3, q = 2.04, b = (u0, u1, v0, v1) => K.box(x - u1 * q, 14.7, v0 * q, x - u0 * q, 15.1, v1 * q, 'a', t);
    b(0, 1, -1.5, 1.5); b(3, 4, -1.5, 1.5); b(1, 3, 1.5, 2.5); b(1, 3, -2.5, -1.5);
  }
  // banded, ringed, down to the rod
  K.dia(12.9, 23, by, 4.3, 'd', { st: K.pt.bar === 'vented' ? 'slots' : 'metal', tone: 0.8 });
  if (K.pt.bar !== 'vented') for (const x of [15, 18.9]) K.dia(x, x + 1.95, by, 4.36, 'g', { st: 'glow', tone: -0.9 });
  K.dia(22.9, 25.1, by, 4.5, 'p', o); K.dia(25, 27.4, by - 0.4, 3.8, 'p', o);
  const x0 = 27.3, e = x0 + l;
  K.dia(x0 - 0.2, e, ry, 1.75, 'd', { tone: 1.6 }); for (const t of [0.15, 0.58]) K.dia(x0 + l * t, x0 + l * t + 2.25, ry, 1.85, 'a', { tone: -1.4 });
  if (K.pt.bar === 'coil') for (const t of [0.38, 0.8]) K.dia(x0 + l * t, x0 + l * t + 1.5, ry, 2.8, 'g', { st: 'glow' });
  K.dia(e - 0.1, e + 4.5, ry - 0.15, 4.1, 'p', o); K.dia(e + 4.4, e + 4.8, ry - 0.15, 4, 'd', { tone: 0.4, ...BORE });
  if (K.pt.mz === 'crystal' || K.pt.mz === 'coil_tip') { K.dia(e + 4.6, e + 7, ry - 0.15, 2.3, 'g', { st: 'crystal_glow' }); K.at('muzzle', e + 7.4, ry); } else if (K.pt.mz === 'prong') muzzle(K, { x: e + 4.6, y: ry - 0.15, r: 1.9 }); else K.at('muzzle', e + 5.2, ry);
  // the mast on it: a ring on a rod, facing forward; the crest over the rod, a texel thick
  const m = (z0, z1, y0, y1, tone) => K.box(e + 1.3, ry + y0, z0, e + 1.8, ry + y1, z1, 'a', { long: 'y', tone });
  m(-0.85, 0.85, 3.2, 7.6, -2); m(-0.85, 0.85, 7.4, 11.9, -1); m(0.8, 2.45, 11.8, 14.5, -0.4); m(-2.45, -0.8, 11.8, 14.5, -0.4); m(-0.85, 0.85, 14.4, 18.6, 0.6);
  K.c(x0 + 0.2, x0 + 4.4, 18.5, 20.9, 0.35, 'p', ox()); K.c(x0 + 2.1, x0 + 6.4, 16.2, 18.6, 0.35, 'p', ox({ tone: -0.8 })); K.c(x0 + 2.1, x0 + 8.4, 13.6, 16.3, 0.35, 'p', ox({ tone: -1.2 }));
  // the pod under it, its stud
  K.c(13.6, 19.6, 3.6, 9.4, 3.6, 'p', o); K.c(19.4, 21.5, 4.6, 9, 2.6, 'p', o); emblem(K, 17.5, 6.6, 3.5, 1.6, 'a', 'crystal', 0.9, { tone: -1.4 });
  // links from the pod down to the foot of the grip
  for (const [a, b, c, d] of [[14.5, 16.8, 0.4, 3.7], [12.2, 14.6, -4, 0.5], [7.5, 12.2, -6.3, -4], [1.8, 7.5, -8.6, -5.6]]) K.c(a, b, c, d, 0.5, 'd', { tone: 0.8 });
  K.c(5.1, 7.2, 2.8, 6.8, 0.6, 'd', { name: 'trigger', tone: 0.8 });
  const gr = K.pt.grp;
  grip(K, 2.72, 6.4, gr === 'chitin' || gr === 'bone' ? gr : 'std', 14.3, { edge: 'd', w: 1.9, rake: gr === 'angled' ? -0.44 : -0.345 });
  if (K.pt.mag === 'cell' || K.pt.mag === 'canister') { K.box(2.4, 9.2, -4.6, 9.8, 11.2, 4.6, 'g', { st: 'glow', name: 'mag' }); K.at('magwell', 6, 10, -5); } else K.at('magwell', -2, 13, -6);
  K.at('fore', -1.5, -4, -3.4); K.at('sight', -1, 24.4); K.at('eject', 0, 15, 5.6);
  if (K.pt.sgt === 'crystal' || K.pt.sgt === 'holo') sight(K, -2, 8, 22);
  const x = K.pt.x; K.pt.x = (x || []).filter((v) => !['antenna', 'stripes', 'gem'].includes(v));
  extras(K, 0, 14, 17.8, 6.7, 4.3);
  K.pt.x = x;
};

// a caster of burning light: its maker's rifle with the charge in plain sight along its side
GUNS.plasma = (K) => {
  if (K.f === 'hollow') return hollowCaster(K);
  if (K.f === 'proto') return protoCaster(K);
  if (K.pt.mag !== 'cell') K.pt.mag = 'cell';
  neonGun(K);
  both((s) => K.box(14.6, 10.6, s > 0 ? 4.5 : -5, 25, 15.4, s > 0 ? 5 : -4.5, 'g', { st: 'glow' }));
};
// the Hollow's: a swollen plated body with light in its ribs, the shroud and stock of its long rifle
function hollowCaster(K) {
  const yb = 5, cy = 12.6, l = reach(K, 22), o = skin(K);
  K.wedge(-8, 8, [yb, cy + 4, 3.8], [yb, cy + 6.4, 4.6], 'p', o); K.wedge(8, 20, [yb, cy + 6.4, 4.6], [yb + 1.6, cy + 3.6, 3.8], 'p', o);
  both((s) => { for (let i = 0; i < 4; i++) K.box(-1 + i * 4, yb + 2.6, s > 0 ? 4 : -5, 1.4 + i * 4, cy + 2.8, s > 0 ? 5 : -4, i % 2 ? 'd' : 'g', { st: i % 2 ? 'metal' : 'glow' }); });
  K.dia(19, 19 + l, cy, 4.4, 'd', { st: 'slots', ...BORE }); for (const t of [0.2, 0.62]) K.dia(19 + l * t, 21.4 + l * t, cy, 5.2, K.pt.bar === 'coil' ? 'g' : 'p', K.pt.bar === 'coil' ? { st: 'glow' } : o);
  K.dia(18 + l, 22 + l, cy, 5.4, 'p', { ...o, ...BORE });
  if (K.pt.mz !== 'none') muzzle(K, { x: 22 + l, y: cy, r: 3 }); else K.at('muzzle', 22.4 + l, cy);
  K.c(18, 32, yb + 0.6, cy - 2.6, 3.3, 'p', { ...o, long: 'x' }); K.at('fore', 25, yb + 1.4, -3.8);
  K.c(9, 17, yb - 7.6, yb + 0.6, 3, 'g', { name: 'mag', st: 'glow' }); K.c(8.4, 17.6, yb - 9.6, yb - 7.4, 3.5, 'd', { name: 'mag' }); K.at('magwell', 13, yb);
  grip(K, 0.2, yb + 0.8, K.pt.grp || 'chitin', 13, { edge: 'd' }); triggerGuard(K, 3.4, yb + 0.4);
  if (K.pt.stk && K.pt.stk !== 'none') stock(K, -8, cy + 2.6, K.pt.stk); else { K.dia(-11, -7.6, cy - 2, 4.4, 'p', o); K.at('stock', -11, cy - 2); }
  sight(K, -4, 17 + l, cy + 5.4);
  if (K.pt.und && K.pt.und !== 'none') under(K, 30, 19 + l, yb + 1);
  extras(K, -6, 18, cy + 4, yb, 4);
}
// the laboratory's: the projector's box drawn out into a carbine
function protoCaster(K) {
  const yb = 6, y1 = 18, l = reach(K, 18), cy = 12.4;
  K.c(-9, 20, yb, y1, 5, 'p', { long: 'x', st: 'metal', rivets: true, marks: [[0.42, 0.35, 1.5, 6.5], [0.54, 0.35, 1.5, 6.5], [0.66, 0.35, 1.5, 6.5]] }); K.c(-6, 17, y1 - 0.2, y1 + 1.4, 3.4, 'p', { long: 'x' }); K.c(-12, -8.8, yb + 1, y1 - 1.4, 4.2, 's', { st: 'grain', long: 'y' });
  K.c(20, 23, yb - 0.4, y1 + 0.4, 5.4, 'p', { long: 'y' });
  K.dia(22.6, 23 + l, cy, 3.4, 'd', BORE); for (const t of [0.12, 0.42, 0.72]) K.dia(23 + l * t, 25.6 + l * t, cy, 5, 'c');
  if (K.pt.mz !== 'none') muzzle(K, { x: 23 + l, y: cy, r: 3 }); else K.at('muzzle', 23.6 + l, cy);
  K.c(9, 18, yb - 8.4, yb + 0.6, 3.2, 'g', { name: 'mag', st: 'glow' }); K.c(8.2, 18.8, yb - 10.6, yb - 8.2, 3.8, 'd', { name: 'mag' }); K.at('magwell', 13.4, yb);
  K.c(20, 35, yb - 1.4, yb + 2.4, 3, 's', { st: 'grain', long: 'x' }); K.at('fore', 28, yb - 0.4, -3.4);
  grip(K, 0.2, yb + 0.8, null, 13); triggerGuard(K, 3.4, yb + 0.4);
  if (K.pt.stk && K.pt.stk !== 'none') stock(K, -11.6, y1 - 2, K.pt.stk); else K.at('stock', -12, cy);
  sight(K, -5, 19, y1 + 1.4);
  if (K.pt.und && K.pt.und !== 'none') under(K, 32, 23 + l, yb);
  extras(K, -8, 19, y1, yb, 5);
}

// concept_experiment_00: a box of instrument steel, three slots in its side, a framed plate on its face with nine red studs on black; a neck
// behind it, a screen cocked on an arm over that, a leather satchel slung at its right with a brass ring on the flap - and out to the left the
// handle: a grey block with two keys, a roll of leather, a steel cheek.  One hand under the neck, the other on the roll
GUNS.projector = (K) => {
  const X = -7, Y = 6, hz = 8.6, w = (o) => ({ st: 'grain', long: 'x', ...o });
  const c = (x0, x1, y0, y1, z, m, o) => K.c(x0 + X, x1 + X, y0 + Y, y1 + Y, z, m, o), bx = (x0, y0, z0, x1, y1, z1, m, o = {}) => K.box(x0 + X, y0 + Y, z0, x1 + X, y1 + Y, z1, m, o.piv ? { ...o, piv: [o.piv[0] + X, o.piv[1] + Y, o.piv[2]] } : o);
  K.den = 0.58; K.calm = 0.7;
  // the box: its foot dark, dark plates let into its corners and its top
  c(10.5, 35.9, 5.2, 19.4, hz, 'p', { long: 'x', st: 'metal', marks: [[0.23, 0.3, 3.2, 5], [0.46, 0.3, 3.2, 5], [0.69, 0.3, 3.2, 5]] }); c(10.5, 35.9, 0.5, 5.3, hz, 'd', { long: 'x', tone: 1.8 });
  both((s) => { bx(31.2, 14.7, s > 0 ? hz - 0.3 : -hz - 0.1, 34.4, 19.3, s > 0 ? hz + 0.1 : -hz + 0.3, 'd', { tone: 0.4 }); bx(31.2, 0.6, s > 0 ? hz - 0.3 : -hz - 0.1, 34.4, 5.2, s > 0 ? hz + 0.1 : -hz + 0.3, 'd', { tone: 0.2 }); });
  for (const [a, b, z0, z1] of [[12, 17.6, 3.4, 6.6], [15.4, 24, -7.6, -4.4], [31, 34.4, 5, 8.6], [29.6, 34.6, -8.4, -4]]) bx(a, 19.2, z0, b, 19.46, z1, 'd', { tone: 0.6 });
  bx(29.2, 19.2, -1.5, 31.2, 21, 1.5, 'd', { tone: 1.2 });
  // its face: a gap, a plate, a black pad on that with the studs in threes
  c(35.8, 37.9, 2, 18.2, 6.6, 'd', { tone: 1 }); c(37.7, 39.4, 1.9, 19.6, hz, 'p', { long: 'y', faces: { px: 'pad' } }); both((s) => bx(37.7, 2, s > 0 ? hz - 0.2 : -hz - 0.1, 39.3, 19.4, s > 0 ? hz + 0.1 : -hz + 0.2, 'd', { long: 'y', tone: 1.4 }));
  for (const y of [6.85, 10.75, 14.65]) for (const z of [-3.75, 0, 3.75]) bx(39.3, y - 1, z - 0.96, 40.4, y + 1, z + 0.96, 'a', { st: 'metal', tone: y > 14 ? 0.8 : 0 });
  K.at('muzzle', 41.4 + X, 11 + Y);
  // the neck: a column with a dark foot, a pale top behind it, a link and dark works between it and the box
  c(0.4, 4.2, 4.4, 19.1, 7.6, 'p', { long: 'y', st: 'metal' }); c(0.4, 4.2, -0.3, 4.6, 7.6, 'd', { long: 'y', tone: 1.8 }); c(-8, 0.6, 1, 18.4, 4.2, 'd', { long: 'y', tone: 1 }); bx(-8.5, 18.2, -7.6, 0.6, 19.15, 4.6, 'l'); bx(0.4, 18.9, -7.5, 1.7, 19.2, 7.5, 'l', { long: 'z' }); c(4, 10.7, 1.8, 17.6, 5.6, 'd', { long: 'y', tone: 0.4 });
  both((s) => bx(4.8, 8.6, s > 0 ? 5 : -7.8, 8.6, 11.1, s > 0 ? 7.8 : -5, 'd', { tone: 0.8 }));
  // the satchel: a bag, a flap over it that stands out all round and slopes up to the neck; the ring
  bx(-20.6, -1.8, 4.6, -3.9, 9.8, 14.3, 's', { st: 'metal', long: 'y' }); bx(-21.1, 9.4, 4.5, -3.9, 17.1, 15.9, 's', { long: 'x' }); bx(-21.1, 12.4, 6.2, -3.9, 17.1, 15.9, 's', { long: 'x', tone: 0.6, rot: [0.45, 0, 0], piv: [0, 17.1, 15.9] });
  for (const [x0, y0, x1, y1] of [[-15.1, 14.2, -8.5, 15.6], [-15.1, 11.1, -8.5, 12.5], [-15.1, 12.4, -13.4, 14.3], [-10.1, 12.4, -8.5, 14.3]]) bx(x0, y0, 15.7, x1, y1, 16.4, 'c', { tone: -1.4 });
  // the screen on its arm
  const t = { rot: [0, 0, -0.38], piv: [-23.6, 28, 0] };
  bx(-9.6, 18, -1.8, -6, 25, 1.8, 'd', { rot: [0, 0, 0.42], piv: [-7.8, 18.9, 0], long: 'y', tone: 2 }); bx(-23.6, 25, -6.6, -10.8, 27.9, 6.6, 'd', { ...t, tone: 2.4 }); bx(-23.6, 27.7, -6.6, -10.8, 28.1, 6.6, 'd', { ...t, tone: 2.4, faces: { py: 'screen' } });
  // the handle out to the left, its two keys
  bx(-3, 18.8, -10.4, 1, 22.4, -2.8, 'm', { long: 'z', tone: -0.6 }); for (const z of [-4.8, -8.6]) bx(-1.8, 22.2, z, 0.4, 23.5, z + 2, 'm', { name: 'trigger', tone: 1.2 });
  bx(-3, 18.6, -19.9, 1.6, 23.3, -10.3, K.pt.grp === 'wrapped' ? 'd' : 's', { st: K.pt.grp === 'wrapped' ? 'wrap' : 'grain', long: 'z', tone: 0.6 }); bx(-3.2, 18.6, -22.6, 1.9, 23.6, -19.8, 'm', { tone: -0.2 });
  // what it burns, let in under the box between two steel ends
  c(12.2, 14.3, -2, 0.7, 5.2, 'p', { st: 'metal' }); c(30.6, 33.1, -2, 0.7, 5.2, 'p', { st: 'metal' });
  if (K.pt.mag === 'canister') c(14.2, 30.7, -2.3, 0.7, 5, 's', w({ name: 'mag' })); else { c(14.4, 30.5, -2.6, 0.7, 4.8, 'g', { name: 'mag', st: 'glow', long: 'x' }); for (const x of [16.6, 26.4]) c(x, x + 2, -2.9, 0.7, 5.1, 'd', { name: 'mag', tone: 1 }); }
  K.at('magwell', 22.4 + X, -0.8 + Y); K.at('grip', 0, 0, 0); K.rake = 0; K.at('fore', -0.7 + X, 21 + Y, -15); K.fore = 'z'; K.at('stock', -21 + X, 8 + Y); K.at('sight', -8 + X, 30 + Y); K.at('eject', 6 + X, 18 + Y, 7);
  if (K.pt.sgt === 'holo') sight(K, 14 + X, 23 + X, 19.4 + Y);
  extras(K, 13 + X, 34 + X, 19.4 + Y, 5 + Y, hz);
};

