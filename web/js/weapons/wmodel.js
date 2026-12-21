// Weapon models: a weapon's generated spec (sentient/items/weapongen.py "w") made into a voxel model of axis-aligned
// boxes - the Blockbench style of weapon_concept_images/ - textured one texel per model unit (wtex.js), with:
//   * part groups that move: mag (out and in for a reload), slide / bolt (back on a shot), pump, cyl (a revolver's
//     cylinder turns), drum (a minigun's barrels spin), prongs (a prod's electrodes), lash (a whip's thong), trigger;
//   * anchors (Object3D markers) the hands and the effects use: grip (the right hand's fist), fore (the left hand), stock
//     (the butt, at the shoulder), muzzle, sight (the eye line), eject, magwell, tip (a blade's point), prongA / prongB;
//   * one atlas and one material per weapon (an emissive map lights its glowing parts: crystals, cells, lenses, slag).
// Model space: +X forward (muzzle), +Y up, +Z the side the concept art shows; the origin is the grip (where the right
// fist closes).  One unit is one texel; WEAPON_TEXELS_PER_SKIN_PX of them make one skin pixel of a person.
import * as THREE from 'three';
import { Ramps, paintFace, packFaces, hrand } from './wtex.js';

export const WEAPON_TEXELS_PER_SKIN_PX = 5;

function rng(seed) {
  let s = (seed >>> 0) || 1;
  return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; };
}

// ------------------------------------------------------------------------------------------------- the kit of boxes
class Kit {
  constructor(spec) {
    this.spec = spec;
    this.boxes = [];
    this.anchors = {};
    this.r = rng((spec.s || 1) ^ 0x5bd1e995);
    this.pt = spec.pt || {};
    this.f = spec.f;
    this.wear = spec.wr || 0;
    this.pat = spec.pat || 'plain';
    this.glow = spec.gl || null;
  }
  // a box from its min and max corners; mat: palette ramp (p s d m w a) or 'g' (light); o: {st, name, faces, mat2, rot, piv, rivets}
  box(x0, y0, z0, x1, y1, z1, mat = 'p', o = {}) {
    if (x1 < x0) [x0, x1] = [x1, x0];
    if (y1 < y0) [y0, y1] = [y1, y0];
    if (z1 < z0) [z0, z1] = [z1, z0];
    if (x1 - x0 < 0.2 || y1 - y0 < 0.2 || z1 - z0 < 0.2) return null;
    const b = { a: [x0, y0, z0], b: [x1, y1, z1], mat, ...o };
    if (mat === 'g') { b.mat = 'a'; b.st = b.st || 'glow'; }
    this.boxes.push(b);
    return b;
  }
  // a box centred on the z axis (the weapon's mid-plane), from x0..x1, y0..y1, half-depth hz
  c(x0, x1, y0, y1, hz, mat = 'p', o = {}) { return this.box(x0, y0, -hz, x1, y1, hz, mat, o); }
  at(name, x, y, z = 0) { this.anchors[name] = [x, y, z]; }
  pick(...a) { return a[Math.floor(this.r() * a.length) % a.length]; }
  get primaryStyle() {
    // the receiver's look: a scrapper's copper frame round a plum panel, a relic's gold over steel, a plain service finish
    if (this.spec.pat === 'molten') return 'molten';
    if (this.f === 'scrap') return 'framed';
    if (this.f === 'neon' || this.f === 'relic') return this.r() < 0.6 ? 'framed' : 'metal';
    if (this.f === 'hollow') return 'chitin';
    if (this.spec.pat === 'molten') return 'molten';
    return this.r() < 0.35 ? 'framed' : 'metal';
  }
}

// ------------------------------------------------------------------------------------------------- shared pieces
function barrel(K, x0, x1, y, r, mat = 'm', o = {}) {
  const bar = K.pt.bar || 'std';
  const st = bar === 'vented' ? 'vent' : bar === 'finned' ? 'slots' : 'metal';
  if (bar === 'twin') {
    K.box(x0, y - r, 0.2, x1, y + r, r * 2 + 0.2, mat, { st, faces: { px: 'bore' }, ...o });
    K.box(x0, y - r, -r * 2 - 0.2, x1, y + r, -0.2, mat, { st, faces: { px: 'bore' }, ...o });
    return [x1, y];
  }
  if (bar === 'pipe') {
    // a length of pipe, a size wider, banded where it was joined
    K.c(x0, x1, y - r - 0.5, y + r + 0.5, r + 0.5, mat, { st: 'metal', faces: { px: 'bore' }, rust: true, ...o });
    for (let x = x0 + 4; x < x1 - 2; x += 9) K.c(x, x + 1.5, y - r - 1, y + r + 1, r + 1, 'd');
    return [x1, y];
  }
  K.c(x0, x1, y - r, y + r, r, mat, { st, faces: { px: 'bore' }, ...o });
  if (bar === 'coil') {
    // copper coils round the barrel (the Neonworks' rings, a railgun's windings)
    for (let x = x0 + 2; x < x1 - 2; x += 4) K.c(x, x + 2.5, y - r - 1.5, y + r + 1.5, r + 1.5, 'a', { st: 'coil', long: 'x' });
  }
  if (bar === 'finned') {
    // cooling fins along the top (rifle_01's barrel): thin plates standing up from it
    for (let x = x0 + 3; x < x1 - 4; x += 3) K.c(x, x + 1.2, y + r, y + r + 3.5, r + 0.6, 'm');
  }
  if (bar === 'heavy') K.c(x0, x1 - 4, y - r - 0.8, y + r + 0.8, r + 0.8, mat, { st: 'metal' });
  if (bar === 'shroud') K.c(x0, x0 + (x1 - x0) * 0.7, y - r - 1.5, y + r + 1.5, r + 1.5, 'p', { st: 'vent', long: 'x' });
  return [x1, y];
}

function muzzle(K, x, y, r) {
  const mz = K.pt.mz || 'none';
  let end = x;
  switch (mz) {
    case 'brake': K.c(x, x + 4, y - r - 1, y + r + 1, r + 1, 'm', { st: 'vent', long: 'y', faces: { px: 'bore' } }); end = x + 4; break;
    case 'flash': K.c(x, x + 3, y - r - 0.5, y + r + 0.5, r + 0.5, 'd', { st: 'slots', long: 'x', faces: { px: 'bore' } }); end = x + 3; break;
    case 'suppressor': {
      const L = 10 + Math.floor(K.r() * 5), R2 = r + 2;
      const pale = K.f === 'scrap' && K.spec.pk === 'scrap_bare';
      K.c(x - 2, x + L, y - R2, y + R2, R2, pale ? 'a' : K.r() < 0.5 ? 'm' : 's', { st: 'metal', faces: { px: 'bore' } });
      end = x + L;
      break;
    }
    case 'comp': {
      // the open box of a trench gun's compensator (concept_tomygun_00): four walls round the barrel's end
      const R2 = r + 2, L = 6;
      K.c(x, x + L, y + R2 - 1, y + R2, R2, 'd');
      K.c(x, x + L, y - R2, y - R2 + 1, R2, 'd');
      K.box(x, y - R2, R2 - 1, x + L, y + R2, R2, 'd');
      K.box(x, y - R2, -R2, x + L, y + R2, -R2 + 1, 'd');
      K.c(x + L - 1, x + L, y - R2, y + R2, R2, 'd', { faces: { px: 'bore' } });
      end = x + L;
      break;
    }
    case 'flare': {
      // the bell of a blunderbuss (concept_blunderbust_00): the bore opens wide
      K.c(x, x + 4, y - r - 1, y + r + 1, r + 1, 'm');
      K.c(x + 4, x + 8, y - r - 2.5, y + r + 2.5, r + 2.5, 'm', { faces: { px: 'bore' } });
      end = x + 8;
      break;
    }
    case 'coil_tip':
      for (let i = 0; i < 3; i++) K.c(x + i * 3, x + i * 3 + 2, y - r - 1.2, y + r + 1.2, r + 1.2, 'a', { st: 'coil', long: 'x' });
      K.c(x + 8, x + 11, y - r + 0.5, y + r - 0.5, Math.max(0.6, r - 0.5), 'g', { st: 'glow' });
      end = x + 11;
      break;
    case 'crystal':
      K.c(x, x + 3, y - r - 1, y + r + 1, r + 1, 'a', { st: 'metal' });
      K.c(x + 3, x + 6, y - r, y + r, r, 'g', { st: 'crystal_glow' });
      end = x + 6;
      break;
    case 'prong':
      K.c(x, x + 6, y + r - 0.5, y + r + 1, 0.6, 'm');
      K.c(x, x + 6, y - r - 1, y - r + 0.5, 0.6, 'm');
      K.at('prongA', x + 6, y + r + 0.3); K.at('prongB', x + 6, y - r - 0.3);
      end = x + 6;
      break;
    default: break;
  }
  K.at('muzzle', end + 0.5, y);
  return end;
}

function magazine(K, x0, x1, y, kind) {
  // hangs below y between x0 and x1 (the magwell); returns the bottom
  const mag = K.pt.mag || kind || 'box';
  const w = x1 - x0, hz = 2.4;
  const o = { name: 'mag', st: 'metal' };
  K.at('magwell', (x0 + x1) / 2, y);
  switch (mag) {
    case 'long': K.c(x0, x1, y - 16, y, hz, 'd', o); return y - 16;
    case 'curved':
      // a curved box magazine: stepped forward as it goes down
      for (let i = 0; i < 4; i++) K.c(x0 + i * 1.6, x1 + i * 1.6, y - (i + 1) * 3.6, y - i * 3.6, hz, 'd', o);
      return y - 14.4;
    case 'drum': {
      // a drum (concept_tomygun_00): a round can under the gun, faceted
      const cx = (x0 + x1) / 2, r = 8;
      K.c(cx - r, cx + r, y - 2 * r + 2, y + 1, 4, 'd', o);
      K.c(cx - r + 2, cx + r - 2, y - 2 * r, y - 2 * r + 2, 4, 'd', o);
      K.box(cx - r + 2, y - 2 * r + 4, 4, cx + r - 2, y - 2, 5, 'm', o);
      return y - 2 * r;
    }
    case 'pan': {
      const cx = (x0 + x1) / 2;
      K.c(cx - 8, cx + 8, y + 9, y + 11, 8, 'd', { name: 'mag', st: 'metal' });
      K.c(cx - 2, cx + 2, y + 6, y + 9, 2, 'm', { name: 'mag' });
      K.at('magwell', cx, y + 9);
      return y;
    }
    case 'belt': {
      // an ammunition box at the side with a belt feeding up
      K.box(x0 - 2, y - 12, 3, x1 + 2, y - 1, 9, 'd', { name: 'mag', st: 'metal', rivets: true });
      K.box(x0 + 1, y - 2, 3.5, x0 + 4, y + 3, 5, 'a', { name: 'mag', st: 'coil', long: 'y' });
      return y - 12;
    }
    case 'cell':
      K.c(x0, x1, y - 7, y, 2.6, 'd', o);
      K.box(x0 + 1, y - 6, 2.6, x1 - 1, y - 1, 3.1, 'g', { name: 'mag', st: 'glow' });
      return y - 7;
    case 'canister':
      K.c(x0 - 1, x1 + 1, y - 9, y, 3.2, 's', { name: 'mag', st: 'metal', rivets: true });
      K.box(x0, y - 8, 3.2, x1, y - 2, 3.7, 'g', { name: 'mag', st: 'lens' });
      return y - 9;
    case 'tube': case 'none': case 'cylinder': return y;
    default: K.c(x0, x1, y - 10, y, hz, 'd', o); return y - 10;
  }
}

function grip(K, x, y, kind, len = 13) {
  // the pistol grip, raked back, from under the receiver at (x, y) down through the fist at the origin
  const g = K.pt.grp || kind || 'std';
  const mat = g === 'wood' ? 'w' : g === 'bone' ? 'a' : g === 'chitin' ? 'p' : 'd';
  const st = g === 'wood' ? 'grain' : g === 'wrapped' ? 'wrap' : g === 'chitin' ? 'chitin' : 'grip';
  const rake = g === 'angled' ? -0.42 : -0.28;
  K.box(x - 3.2, y - len, -2.6, x + 3.2, y + 1, 2.6, mat, { st, long: 'y', rot: [0, 0, rake], piv: [x, y, 0] });
  K.at('grip', 0, 0, 0);
  return rake;
}

function triggerGuard(K, x, y) {
  K.c(x, x + 6, y - 5, y - 4, 0.6, 'd');
  K.c(x + 5, x + 6, y - 5, y, 0.6, 'd');
  K.c(x + 2, x + 3, y - 3.5, y, 0.4, 'm', { name: 'trigger' });
}

function sight(K, xr, xf, y) {
  const s = K.pt.sgt || 'iron';
  switch (s) {
    case 'iron': K.c(xf - 1.5, xf, y, y + 2, 0.6, 'd'); K.c(xr, xr + 2, y, y + 1.6, 1.4, 'd'); K.at('sight', xr + 1, y + 1.4); break;
    case 'dot': {
      K.c(xr, xr + 6, y, y + 4, 2, 'd', { st: 'metal', name: 'optic' });
      K.box(xr + 5.5, y + 1, -1, xr + 6.2, y + 3, 1, 'g', { st: 'lens', name: 'optic' });
      K.at('sight', xr + 3, y + 2.5);
      break;
    }
    case 'scope': {
      const L = 18 + Math.floor(K.r() * 6);
      K.c(xr, xr + L, y + 3, y + 8, 2.5, 'd', { st: 'metal', name: 'optic' });
      K.c(xr - 1, xr + 3, y + 2.5, y + 8.5, 3, 'd', { name: 'optic' });
      K.c(xr + L - 3, xr + L + 1, y + 2.5, y + 8.5, 3, 'd', { faces: { px: 'lens' }, name: 'optic' });
      K.c(xr + 5, xr + 7, y, y + 3, 1.2, 'm');
      K.c(xr + L - 8, xr + L - 6, y, y + 3, 1.2, 'm');
      K.c(xr + L * 0.4, xr + L * 0.4 + 3, y + 8, y + 10, 1.2, 'm');
      K.at('sight', xr + 2, y + 5.5);
      break;
    }
    case 'holo': {
      K.c(xr, xr + 7, y, y + 1.5, 2.2, 'd');
      K.c(xr + 1, xr + 2, y + 1.5, y + 6, 2.2, 'd', { name: 'optic' });
      K.box(xr + 5, y + 1.5, -2, xr + 5.6, y + 5.5, 2, 'g', { st: 'glow', name: 'optic' });
      K.c(xr + 5.6, xr + 6.6, y + 1.5, y + 6, 2.2, 'd', { name: 'optic' });
      K.at('sight', xr + 3, y + 3.5);
      break;
    }
    case 'crystal': {
      K.c(xr, xr + 6, y, y + 2, 1.6, 'a', { st: 'metal' });
      K.c(xr + 1.5, xr + 4.5, y + 2, y + 5, 1.5, 'g', { st: 'crystal_glow', name: 'optic' });
      K.at('sight', xr + 3, y + 3.5);
      break;
    }
    case 'eye': {
      // the alien's green lens at the back of the body (concept_pistol_alien_00)
      K.box(xr - 1, y - 6, 2.8, xr + 3, y - 1, 3.4, 'g', { st: 'lens' });
      K.at('sight', xr + 4, y + 1);
      break;
    }
    default: K.at('sight', xr + 2, y + 1.5); break;
  }
}

function under(K, x0, x1, y) {
  const u = K.pt.und || 'none';
  switch (u) {
    case 'foregrip': K.box(x0 + 2, y - 8, -1.8, x0 + 5.5, y, 1.8, 'd', { st: 'grip', long: 'y' }); K.at('fore', x0 + 3.7, y - 4); break;
    case 'bayonet': {
      // a long blade under the barrel, past the muzzle (concept_rifle_00, concept_rifle_01)
      K.c(x1 - 6, x1 - 2, y - 2, y, 1.2, 'm');
      K.c(x1 - 2, x1 + 22, y - 3.2, y - 0.6, 0.45, 'a', { st: 'metal', name: 'blade' });
      K.c(x1 + 22, x1 + 26, y - 2.6, y - 0.6, 0.45, 'a', { name: 'blade' });
      K.at('tip', x1 + 26, y - 1.6);
      break;
    }
    case 'blade':
      // the alien sniper's teal blade (concept_sniper_alien_00)
      K.c(x1 - 10, x1 + 30, y - 3, y - 0.5, 0.5, 's', { st: 'metal', name: 'blade' });
      K.c(x1 + 30, x1 + 38, y - 2.2, y - 0.5, 0.5, 's', { name: 'blade' });
      K.at('tip', x1 + 38, y - 1.4);
      break;
    case 'light':
      K.c(x0 + 2, x0 + 9, y - 4, y, 1.8, 'd');
      K.box(x0 + 9, y - 3.5, -1.5, x0 + 9.6, y - 0.5, 1.5, 'g', { st: 'lens' });
      break;
    case 'bipod':
      K.c(x1 - 8, x1 - 5, y - 2, y, 1.5, 'd');
      K.box(x1 - 7, y - 14, 1.5, x1 - 6, y - 1, 2.5, 'm', { rot: [0.3, 0, 0], piv: [x1 - 6.5, y - 1, 2] });
      K.box(x1 - 7, y - 14, -2.5, x1 - 6, y - 1, -1.5, 'm', { rot: [-0.3, 0, 0], piv: [x1 - 6.5, y - 1, -2] });
      break;
    case 'canister':
      // the steampunk's canister slung under the barrel (concept_steampunk_00)
      K.c(x0 + 2, x0 + 16, y - 9, y - 2, 3.5, 'm', { st: 'metal' });
      K.c(x0, x0 + 2, y - 9.5, y - 1.5, 4, 'a', { st: 'coil', long: 'x' });
      K.c(x0 + 16, x0 + 18, y - 9.5, y - 1.5, 4, 'a', { st: 'coil', long: 'x' });
      K.c(x0 + 6, x0 + 7, y - 2, y, 0.8, 'd');
      break;
    case 'rail': K.c(x0, x1 - 4, y - 1.2, y, 2, 'd', { st: 'slots', long: 'x' }); break;
    default: break;
  }
}

function stock(K, x, y, kind) {
  // the stock, from the receiver's back end at (x, y) rearward; returns the butt's x
  const s = K.pt.stk || kind || 'wood';
  switch (s) {
    case 'none': K.at('stock', x, y - 3); return x;
    case 'wire': {
      K.c(x - 16, x, y + 1, y + 2.4, 0.8, 'm');
      K.c(x - 16, x - 2, y - 6, y - 4.6, 0.8, 'm');
      K.c(x - 18, x - 16, y - 7, y + 3, 1.6, 'd', { st: 'metal' });
      K.at('stock', x - 18, y - 2);
      return x - 18;
    }
    case 'skeletal': {
      K.c(x - 18, x, y, y + 2, 1.5, 'p');
      K.c(x - 16, x - 4, y - 7, y - 5.5, 1.5, 'p');
      K.c(x - 20, x - 16, y - 8, y + 2.5, 2.2, 'd', { st: 'grip', long: 'y' });
      K.at('stock', x - 20, y - 2.5);
      return x - 20;
    }
    case 'padded': case 'heavy': {
      const L = s === 'heavy' ? 22 : 20;
      K.c(x - L + 3, x, y - 6, y + 1.5, 2.8, K.f === 'meridian' ? 'p' : 'w', { st: K.f === 'meridian' ? 'metal' : 'grain', long: 'x' });
      K.c(x - L, x - L + 3, y - 8, y + 2, 3.2, 'd', { st: 'grip', long: 'y' });
      K.at('stock', x - L, y - 3);
      return x - L;
    }
    case 'fold': {
      K.c(x - 4, x, y - 2, y, 1.2, 'm');
      K.box(x - 4, y - 3, 2.5, x + 14, y - 1.5, 3.4, 'm');
      K.at('stock', x - 2, y - 3);
      return x - 4;
    }
    case 'chitin': {
      // the alien's swept stock (concept_sniper_alien_00): a chunky curve of plates, dropping into a heavy butt
      K.c(x - 10, x, y - 7, y + 2.5, 3.6, 'p', { st: 'chitin' });
      K.c(x - 18, x - 10, y - 10, y + 1, 4, 'p', { st: 'chitin' });
      K.c(x - 24, x - 18, y - 13, y + 1.5, 4.4, 'p', { st: 'chitin' });
      K.c(x - 26, x - 24, y - 13.5, y + 2, 4.6, 's', { st: 'metal' });
      K.at('stock', x - 26, y - 5.5);
      return x - 26;
    }
    default: {
      // wood: a stock that drops toward the butt (concept_rifle_00, concept_shotgun_scrap_00), a darker butt plate
      const L = 24;
      K.c(x - 8, x, y - 6.5, y + 1.5, 2.6, 'w', { st: 'grain', long: 'x' });
      K.c(x - 18, x - 8, y - 8.5, y + 0.5, 2.8, 'w', { st: 'grain', long: 'x' });
      K.c(x - L + 1, x - 18, y - 10, y + 0.5, 3.0, 'w', { st: 'grain', long: 'x' });
      K.c(x - L, x - L + 1, y - 10.5, y + 1, 3.1, 'd');
      if ((K.pt.x || []).includes('inlay') || K.f === 'scrap' || K.r() < 0.3) {
        // a diamond inlay on the stock's side (concept_rifle_01, concept_shotgun_scrap_00)
        K.box(x - L + 5, y - 6, 3.0, x - L + 8, y - 3, 3.4, 'a', { st: 'crystal' });
      }
      K.at('stock', x - L, y - 4.5);
      return x - L;
    }
  }
}

function extras(K, x0, x1, ytop, yb, hz) {
  const xs = K.pt.x || [];
  for (const e of xs) {
    switch (e) {
      case 'horns': case 'crest': {
        // the Prefecture's ears / the Keepers' crest: a pair of spikes standing up off the back of the top
        const big = e === 'crest' ? 1.6 : 1;
        for (const [dz, rz] of [[-1.6, 0.0], [1.6, 0.0]]) {
          K.box(x0 + 3, ytop, dz - 0.9, x0 + 6, ytop + 3 * big, dz + 0.9, 'p', { rot: [0, 0, 0.35], piv: [x0 + 4.5, ytop, dz] });
          K.box(x0 + 4, ytop + 3 * big - 0.5, dz - 0.6, x0 + 5.5, ytop + 6 * big, dz + 0.6, 'p', { rot: [0, 0, 0.5], piv: [x0 + 4.5, ytop, dz] });
          void rz;
        }
        break;
      }
      case 'spikes': for (let x = x0 + 4; x < x1 - 4; x += 6) K.c(x, x + 1.5, ytop, ytop + 2.5, 0.6, 'd'); break;
      case 'coils': for (let x = x0 + 4; x < x0 + 14 && x < x1; x += 3) K.c(x, x + 2, yb - 0.6, ytop + 0.6, hz + 0.6, 'a', { st: 'coil', long: 'x' }); break;
      case 'fins': for (let x = x0 + 6; x < x1 - 6; x += 4) K.box(x, yb + 1, hz, x + 1.4, ytop - 1, hz + 1.5, 'm'); break;
      case 'pipes': K.box(x0 + 2, ytop - 3, hz, x1 + 6, ytop - 1.6, hz + 1.4, 'm', { st: 'metal' }); break;
      case 'hose': K.box(x0, yb - 3, -hz - 1.6, x0 + 10, yb - 1.6, -hz, 'd', { st: 'wrap' }); break;
      case 'tape': K.c(x1 - 8, x1 - 5, yb - 0.6, ytop + 0.6, hz + 0.6, 'd', { st: 'wrap' }); break;
      case 'gauge': {
        K.box(x0 + 6, ytop, -1.6, x0 + 10, ytop + 3, 1.6, 'm');
        K.box(x0 + 6.5, ytop + 0.5, 1.6, x0 + 9.5, ytop + 2.5, 2.0, 'g', { st: 'lens' });
        break;
      }
      case 'tank': K.box(x0 + 2, yb - 5, -hz - 4, x0 + 14, yb + 2, -hz, 's', { st: 'metal', rivets: true }); break;
      case 'antenna': {
        // the alien raygun's rod (concept_pistol_alien_00): tall, thin, a knob at the top
        K.c(x1 - 3, x1 - 2, ytop, ytop + 16, 0.5, 'm');
        K.c(x1 - 3.5, x1 - 1.5, ytop + 16, ytop + 18, 1, 'a', { st: 'crystal' });
        break;
      }
      case 'gem': K.box(x0 + 4, (yb + ytop) / 2 - 2, hz, x0 + 8, (yb + ytop) / 2 + 2, hz + 0.6, 'a', { st: 'crystal' }); break;
      case 'stripes': K.box(x0 + 2, yb + 1, hz, x1 - 2, yb + 2.2, hz + 0.4, 'g', { st: 'glow' }); break;
      case 'ribs': for (let x = x0 + 3; x < x1 - 3; x += 4) K.c(x, x + 1.4, yb - 0.5, ytop + 0.5, hz + 0.5, 'p', { st: 'chitin' }); break;
      case 'veins': K.box(x0 + 2, yb + 2, hz, x1 - 4, yb + 3, hz + 0.3, 'g', { st: 'glow' }); break;
      case 'spines': for (let x = x0 + 3; x < x1 - 2; x += 5) K.c(x, x + 1.4, ytop, ytop + 2.5 + (x % 3), 0.5, 'p', { rot: [0, 0, 0.4], piv: [x, ytop, 0] }); break;
      case 'bands': for (let x = x0 + 6; x < x1; x += 14) K.c(x, x + 1.5, yb - 0.4, ytop + 0.4, hz + 0.4, 'a'); break;
      case 'rivets': break;           // (on the faces themselves: rivets: true)
      case 'plates': K.box(x0 + 3, yb + 1, hz, x0 + 11, ytop - 1, hz + 0.6, 'm', { rivets: true }); break;
      case 'teeth': for (let x = x1 - 10; x < x1; x += 3) K.c(x, x + 1.4, yb - 1.8, yb, 0.7, 'm'); break;
      case 'chain': for (let x = x0; x < x0 + 12; x += 2.4) K.box(x, yb - 4 - (x % 3), hz, x + 1.8, yb - 3 - (x % 3), hz + 0.8, 'm'); break;
      case 'buttons': break;          // (the projector's face)
      case 'vents': K.box(x0 + 4, yb + 1, hz, x0 + 14, ytop - 1, hz + 0.3, 'd', { st: 'vent', long: 'x' }); break;
      case 'panel': K.box(x0 + 3, yb + 1.5, hz, x1 - 6, ytop - 1.5, hz + 0.5, 's', { st: 'framed', mat2: 'p' }); break;
      case 'fins_r': break;
      case 'laser': K.box(x1 - 10, yb - 3, -1, x1 - 4, yb - 0.5, 1, 'd'); K.box(x1 - 4, yb - 2.5, -0.6, x1 - 3.5, yb - 1, 0.6, 'g', { st: 'lens' }); break;
      case 'light': break;
      case 'sling': K.box(x0 - 2, yb - 1, hz + 0.2, x0, yb + 1, hz + 0.8, 'd'); break;
      case 'hammer': break;
      case 'ramrod': K.c(x0 + 10, x1, yb - 2.4, yb - 1.4, 0.5, 'm'); break;
      case 'engraving': case 'inlay': break;
      case 'screen': break;
      default: break;
    }
  }
}

function hasX(K, e) { return (K.pt.x || []).includes(e); }

// ------------------------------------------------------------------------------------------------- the archetypes
const ARCH = {};

ARCH.flintlock = (K) => {
  const yb = 4;
  K.c(-4, 8, yb, yb + 6, 2.6, 'w', { st: 'grain', long: 'x' });
  K.c(-6, 4, yb + 1, yb + 7, 2.8, 'p', { st: 'metal' });                              // the lock plate
  K.c(-5, -2, yb + 7, yb + 11, 0.8, 'm', { name: 'hammer' });
  K.c(-7, -4, yb + 10, yb + 12, 0.8, 'm', { name: 'hammer' });
  K.c(0, 3, yb + 6.5, yb + 8, 1.2, 'm');                                              // the pan and frizzen
  const L = 26 + Math.floor(K.r() * 6);
  K.c(8, 8 + L, yb + 2.5, yb + 6.5, 2, 'm', { st: 'metal', long: 'x', faces: { px: 'bore' } });
  K.c(8 + L * 0.5, 8 + L * 0.5 + 1.2, yb + 2, yb + 7, 2.4, 'a');                     // a brass band
  K.c(8 + L - 1.5, 8 + L, yb + 2, yb + 7, 2.4, 'a');
  K.c(10, 8 + L - 2, yb + 1.2, yb + 2.4, 0.5, 'm');                                   // the ramrod
  K.at('muzzle', 8 + L + 0.5, yb + 4.5);
  // the grip curving down and back to a brass-capped pommel
  K.box(-8, yb - 7, -2.4, -2, yb + 2, 2.4, 'w', { st: 'grain', long: 'y', rot: [0, 0, -0.55], piv: [-4, yb, 0] });
  K.box(-14, yb - 11, -2.8, -8, yb - 6, 2.8, 'a', { st: 'metal', rot: [0, 0, -0.55], piv: [-4, yb, 0] });
  triggerGuard(K, -1, yb);
  K.at('grip', 0, 0, 0);
  K.at('sight', 6, yb + 7);
  K.at('fore', -1.5, -4, -3.4);
};

ARCH.pistol = (K) => {
  if (K.f === 'oldworld' && (K.spec.lv ?? 1) < 0.55 || (K.f === 'oldworld' && K.r() < 0.5)) return ARCH.flintlock(K);
  const big = K.f === 'neon' || K.f === 'relic' || K.f === 'hollow';
  const L = 26 + (K.pt.bar === 'long' ? 6 : K.pt.bar === 'short' ? -4 : 0) + (big ? 2 : 0);
  const H = big ? 10 : 8, hz = big ? 3.6 : 3;
  const yb = 4, yt = yb + H;
  const x0 = -8;
  const st = K.primaryStyle;
  // the receiver and slide
  K.c(x0, x0 + L, yb, yt, hz, 'p', { st, mat2: 's', name: 'slide', rivets: K.f === 'scrap' || K.f === 'foundry', long: 'x' });
  if (K.f === 'scrap' && K.r() < 0.6) K.c(x0 + 4, x0 + L - 4, yt, yt + 1.5, hz - 1, 's');            // a rail of plate on top
  const [mx, my] = barrel(K, x0 + L - 2, x0 + L + (K.pt.bar === 'long' ? 6 : 3), yb + H * 0.55, 2.2);
  muzzle(K, mx, my, 2.2);
  grip(K, -2, yb, null, 13);
  triggerGuard(K, 0, yb);
  magazine(K, -6.5, -0.5, yb - 12, 'box');
  sight(K, x0 + 1, x0 + L - 1, yt);
  under(K, x0 + 8, x0 + L, yb);
  if (K.f === 'foundry' || K.f === 'oldworld') K.c(x0 - 2, x0, yt - 3, yt + 1.5, 1, 'm', { name: 'hammer' });
  extras(K, x0, x0 + L, yt, yb, hz);
  K.at('eject', x0 + L * 0.55, yt - 1, hz);
  K.at('fore', -1.5, -4, -3.4);
};

ARCH.raygun = (K) => {
  // the alien raygun (concept_pistol_alien_00): a bulbous body behind, a ringed barrel, a rod standing up from the front,
  // bands of gold; the Neonworks' sidearm is its khaki cousin
  const yb = 3;
  K.c(-10, 4, yb, yb + 13, 5, 'p', { st: K.primaryStyle, mat2: 's' });
  K.c(-12, -10, yb + 2, yb + 11, 4, 'p', { st: K.primaryStyle });
  K.c(4, 9, yb + 2, yb + 11, 4.2, 'p', { st: K.primaryStyle });
  K.c(-6, -2, yb + 13, yb + 15, 3, 'p');
  const L = 22 + Math.floor(K.r() * 6);
  K.c(9, 9 + L, yb + 4.5, yb + 8.5, 2, 'd', { st: K.f === 'hollow' ? 'stripes' : 'metal', long: 'x', faces: { px: 'bore' } });
  for (let x = 12; x < 9 + L - 4; x += 7) K.c(x, x + 2, yb + 3.5, yb + 9.5, 3, 'a', { st: 'coil', long: 'x' });
  K.c(9 + L - 2, 9 + L + 3, yb + 3.5, yb + 9.5, 3, 'p', { faces: { px: 'bore' } });
  K.at('muzzle', 9 + L + 3.5, yb + 6.5);
  muzzle(K, 9 + L + 3, yb + 6.5, 2);
  grip(K, -4, yb, 'std', 14);
  K.c(-1, 3, yb - 3, yb, 2, 'a', { st: 'crystal' });                // the trigger stud
  if (K.pt.sgt === 'eye' || K.f === 'hollow') K.box(-11, yb + 6, 4.6, -7, yb + 10, 5.2, 'g', { st: 'lens' });
  else sight(K, -6, 8, yb + 15);
  if (K.pt.mag === 'cell' || K.pt.mag === 'canister') K.box(-8, yb + 3, 5, 2, yb + 9, 5.8, 'g', { st: 'glow', name: 'mag' });
  K.at('magwell', -3, yb + 6, 5);
  extras(K, -10, 9 + L, yb + 13, yb, 5);
  if (!hasX(K, 'antenna') && K.f === 'hollow') {
    K.c(9 + L - 4, 9 + L - 3, yb + 9.5, yb + 22, 0.5, 'm');
    K.c(9 + L - 4.5, 9 + L - 2.5, yb + 22, yb + 24, 1, 'a', { st: 'crystal' });
  }
  K.at('fore', -2, -4, -3.4);
  K.at('sight', -4, yb + 15);
};

ARCH.revolver = (K) => {
  const yb = 4, H = 8, hz = 3;
  K.c(-8, 6, yb, yb + H, hz, 'p', { st: K.primaryStyle, mat2: 's', rivets: K.f !== 'meridian' });
  // the cylinder, which turns
  K.c(-3, 5, yb + 0.5, yb + H - 0.5, hz + 1.2, 'm', { name: 'cyl', st: 'slots', long: 'x' });
  const L = K.pt.bar === 'long' ? 24 : K.pt.bar === 'short' ? 10 : 17;
  K.c(6, 6 + L, yb + H - 5, yb + H, 2.5, 'm', { st: K.pt.bar === 'vented' ? 'vent' : 'metal', long: 'x', faces: { px: 'bore' } });
  K.c(6, 6 + L - 2, yb + H - 6, yb + H - 4.5, 1.4, 'm');
  muzzle(K, 6 + L, yb + H - 2.2, 1.8);
  K.at('muzzle', 6 + L + 0.5, yb + H - 2.2);
  K.c(-10, -7, yb + H - 2, yb + H + 2, 0.9, 'm', { name: 'hammer' });
  grip(K, -4, yb, K.pt.grp || 'wood', 12);
  triggerGuard(K, -1, yb);
  sight(K, -8, 6 + L - 1, yb + H);
  extras(K, -8, 6 + L, yb + H, yb, hz);
  K.at('fore', -2, -4, -3.4);
  K.at('magwell', 1, yb + H / 2, hz + 1);
};

ARCH.smg = (K) => {
  const yb = 4, H = 9, hz = 3.2;
  const L = 34 + Math.floor(K.r() * 6);
  const x0 = -12;
  K.c(x0, x0 + L, yb, yb + H, hz, 'p', { st: K.primaryStyle, mat2: 's', rivets: K.f === 'scrap' || K.f === 'foundry', long: 'x' });
  if (K.f === 'foundry' || K.f === 'oldworld') {
    // the trench gun (concept_tomygun_00): wood under the receiver, a front grip of wood
    K.c(x0 + L - 14, x0 + L, yb - 4, yb, 2.6, 'w', { st: 'grain', long: 'x' });
    K.box(x0 + L - 8, yb - 12, -2, x0 + L - 4, yb - 4, 2, 'w', { st: 'grain', long: 'y' });
    K.at('fore', x0 + L - 6, yb - 8);
  } else {
    K.at('fore', x0 + L - 8, yb - 2.5, -3.4);
  }
  const bl = 12 + Math.floor(K.r() * 8);
  const [mx, my] = barrel(K, x0 + L, x0 + L + bl, yb + H * 0.6, 2.2);
  muzzle(K, mx, my, 2.2);
  grip(K, -2, yb, null, 12);
  triggerGuard(K, 0, yb);
  magazine(K, 4, 9, yb, K.pt.mag || 'long');
  stock(K, x0, yb + H - 2, K.pt.stk || 'wire');
  sight(K, x0 + 2, x0 + L - 1, yb + H);
  under(K, x0 + L - 14, x0 + L + bl, yb);
  extras(K, x0, x0 + L, yb + H, yb, hz);
  K.at('eject', x0 + L * 0.5, yb + H - 1, hz);
};

ARCH.rifle = (K) => {
  const yb = 5, H = 11, hz = 3.5;
  const L = 40 + Math.floor(K.r() * 6);
  const x0 = -14;
  const st = K.primaryStyle;
  K.c(x0, x0 + L, yb, yb + H, hz, 'p', { st, mat2: 's', rivets: K.f === 'scrap' || K.f === 'foundry', long: 'x' });
  // the handguard over the barrel: wood on the old and the Meridian service rifle, the receiver's own finish otherwise
  const hg = 18 + Math.floor(K.r() * 6);
  const woody = K.f === 'meridian' || K.f === 'oldworld' || (K.f === 'foundry' && K.r() < 0.6);
  K.c(x0 + L, x0 + L + hg, yb + 1, yb + H - 2, hz - 0.4, woody ? 'w' : 's', { st: woody ? 'grain' : K.f === 'meridian' ? 'vent' : 'metal', long: 'x' });
  K.at('fore', x0 + L + hg * 0.5, yb + 1, -3.6);
  const bl = (K.pt.bar === 'long' ? 34 : 26) + Math.floor(K.r() * 6);
  const [mx, my] = barrel(K, x0 + L + hg, x0 + L + bl, yb + H - 3.5, 2.1);
  muzzle(K, mx, my, 2.1);
  grip(K, -2, yb, null, 12);
  triggerGuard(K, 0, yb);
  magazine(K, 6, 12, yb, K.pt.mag || 'curved');
  stock(K, x0, yb + H - 2, null);
  sight(K, x0 + 6, x0 + L + hg - 1, yb + H);
  under(K, x0 + L, mx, yb + 1);
  extras(K, x0, x0 + L, yb + H, yb, hz);
  K.c(x0 + L - 10, x0 + L - 6, yb + H - 4, yb + H - 2, hz + 1.5, 'm', { name: 'bolt' });
  K.at('eject', x0 + L - 8, yb + H - 2, hz);
};

ARCH.plasma = (K) => {
  ARCH.rifle(K);
  // the cell burns in the side: a window of light along the receiver
  K.box(-10, 8, 3.4, 10, 12, 3.9, 'g', { st: 'glow' });
};

ARCH.sniper = (K) => {
  if (!K.pt.sgt || K.pt.sgt === 'iron') K.pt.sgt = 'scope';
  const yb = 5, H = K.f === 'hollow' ? 13 : 11, hz = K.f === 'hollow' ? 4.2 : 3.4;
  const L = 42;
  const x0 = -14;
  K.c(x0, x0 + L, yb, yb + H, hz, 'p', { st: K.primaryStyle, mat2: 's', long: 'x' });
  if (K.f === 'hollow') {
    // the alien sniper (concept_sniper_alien_00): a slotted grey receiver, an amber gem at its back
    K.c(x0, x0 + L, yb + H, yb + H + 3, hz - 0.5, 's', { st: 'vent', long: 'x' });
    K.box(x0 - 2, yb + 3, hz, x0 + 3, yb + 8, hz + 0.8, 'a', { st: 'crystal' });
  }
  const bl = 40 + Math.floor(K.r() * 10);
  const [mx, my] = barrel(K, x0 + L, x0 + L + bl, yb + H - 3.5, 2.3);
  muzzle(K, mx, my, 2.3);
  K.c(x0 + L, x0 + L + 16, yb, yb + H - 2, hz - 0.6, K.f === 'meridian' || K.f === 'oldworld' ? 'w' : 's', { st: 'grain', long: 'x' });
  K.at('fore', x0 + L + 8, yb, -3.6);
  grip(K, -2, yb, null, 12);
  triggerGuard(K, 0, yb);
  magazine(K, 5, 11, yb, K.pt.mag || 'box');
  stock(K, x0, yb + H - 2, K.pt.stk || (K.f === 'hollow' ? 'chitin' : 'wood'));
  sight(K, x0 + 4, mx - 1, yb + H + (K.f === 'hollow' ? 3 : 0));
  under(K, x0 + L, mx, yb + 1);
  K.c(x0 + 18, x0 + 21, yb + H - 2, yb + H, hz + 3, 'm', { name: 'bolt' });
  extras(K, x0, x0 + L, yb + H, yb, hz);
  K.at('eject', x0 + 20, yb + H - 1, hz);
};

ARCH.shotgun = (K) => {
  const yb = 5, H = 11, hz = 3.6;
  const x0 = -12;
  const L = 26;
  K.c(x0, x0 + L, yb, yb + H, hz, 'p', { st: K.primaryStyle, mat2: 's', rivets: K.f === 'scrap', long: 'x' });
  const bl = (K.pt.bar === 'long' ? 44 : K.pt.bar === 'short' ? 26 : 36) + Math.floor(K.r() * 6);
  const twin = K.pt.bar === 'twin' || K.f === 'oldworld';
  if (twin && K.pt.bar !== 'twin') K.pt.bar = 'twin';
  if (K.f === 'scrap' && K.pt.bar !== 'twin') {
    // concept_shotgun_scrap_00: a fat dark barrel wrapped in slots, a copper muzzle ring
    K.c(x0 + L, x0 + L + bl, yb + 2, yb + H - 1, 3.4, 'd', { st: 'slots', long: 'x' });
    K.c(x0 + L + bl, x0 + L + bl + 2, yb + 1, yb + H, 4, 'p', { faces: { px: 'bore' } });
    K.at('muzzle', x0 + L + bl + 2.5, yb + 6);
  } else {
    const [mx, my] = barrel(K, x0 + L, x0 + L + bl, yb + H - 3.2, 2.8);
    muzzle(K, mx, my, 2.8);
  }
  const tube = (K.pt.mag || 'tube') === 'tube';
  if (tube && !twin) {
    K.c(x0 + L, x0 + L + bl - 6, yb + 1.5, yb + 4.5, 1.8, 'm');
    K.c(x0 + L + 4, x0 + L + 16, yb + 0.5, yb + 5.5, 2.8, 'w', { st: 'grain', long: 'x', name: 'pump' });
    K.at('fore', x0 + L + 10, yb + 2, -3.4);
  } else {
    K.c(x0 + L, x0 + L + 16, yb + 1, yb + 5, 2.8, 'w', { st: 'grain', long: 'x' });
    K.at('fore', x0 + L + 8, yb + 2, -3.4);
    if (!tube && K.pt.mag !== 'none') magazine(K, 4, 10, yb, K.pt.mag);
  }
  grip(K, -2, yb, null, 12);
  triggerGuard(K, 0, yb);
  stock(K, x0, yb + H - 2, K.pt.stk || 'wood');
  sight(K, x0 + 3, x0 + L + bl - 2, yb + H);
  under(K, x0 + L, x0 + L + bl, yb + 1);
  if (K.f === 'scrap' && K.r() < 0.7) { K.c(x0 + 2, x0 + 5, yb + H, yb + H + 4, 0.7, 'd'); K.c(x0 + 8, x0 + 11, yb + H, yb + H + 4, 0.7, 'd'); }
  if (K.f === 'oldworld') K.c(x0 + L - 1, x0 + L + 2, yb + H - 1, yb + H + 2.5, 0.8, 'a', { st: 'metal', name: 'hammer' });
  extras(K, x0, x0 + L, yb + H, yb, hz);
  K.at('eject', x0 + 14, yb + H - 2, hz);
};

ARCH.blunderbuss = (K) => {
  // concept_blunderbust_00: a walnut stock, an iron lock with a curled hammer, a gunmetal barrel that flares into a bell
  const yb = 5;
  K.c(-10, 12, yb, yb + 8, 3.2, 'p', { st: 'metal', long: 'x' });
  K.c(-10, 4, yb - 2, yb + 8, 3.4, 'w', { st: 'grain', long: 'x' });
  const bl = 34 + Math.floor(K.r() * 6);
  K.c(12, 12 + bl, yb + 2, yb + 8, 3, 'm', { st: 'metal', long: 'x' });
  K.c(12 + bl * 0.45, 12 + bl * 0.45 + 1.4, yb + 1.5, yb + 8.5, 3.4, 'd');
  K.pt.mz = 'flare';
  muzzle(K, 12 + bl, yb + 5, 3);
  K.c(-4, 0, yb + 8, yb + 12, 0.8, 'm', { name: 'hammer' });
  K.c(-6, -3, yb + 11, yb + 13, 0.8, 'm', { name: 'hammer' });
  K.c(-1, 4, yb + 7, yb + 9.5, 1, 'm');
  grip(K, -2, yb, 'wood', 11);
  triggerGuard(K, 0, yb);
  stock(K, -10, yb + 6, 'wood');
  K.c(14, 12 + bl - 2, yb + 0.5, yb + 1.5, 0.5, 'm');      // the ramrod
  K.at('fore', 18, yb + 1, -3.6);
  K.at('sight', 0, yb + 9);
  extras(K, -10, 12 + bl, yb + 8, yb, 3.2);
};

ARCH.minigun = (K) => {
  // concept_minigun_00: a rotary cannon - a cluster of barrels in copper clamps, a rear housing, a carry handle of wood
  const yb = 2, hz = 5.5;
  K.c(-14, 6, yb, yb + 16, hz, 'p', { st: K.primaryStyle, mat2: 's', rivets: true, long: 'x' });
  K.c(-16, -14, yb + 2, yb + 14, hz - 1, 'd');
  const L = 36 + Math.floor(K.r() * 6);
  const cy = yb + 8;
  for (let i = 0; i < 6; i++) {
    const a = i / 6 * Math.PI * 2;
    const y = cy + Math.sin(a) * 3.6, z = Math.cos(a) * 3.6;
    K.box(6, y - 1.3, z - 1.3, 6 + L, y + 1.3, z + 1.3, 'd', { name: 'drum', faces: { px: 'bore' } });
  }
  for (const x of [8, 6 + L * 0.5, 6 + L - 5]) K.c(x, x + 3.5, cy - 6, cy + 6, 6, 'p', { name: 'drum', st: 'metal', rivets: true });
  K.c(6 + L, 6 + L + 2, cy - 2, cy + 2, 2, 'p', { name: 'drum' });
  K.at('drumAxis', 6, cy);
  K.at('muzzle', 6 + L + 2.5, cy);
  // the carry handle
  K.c(-10, -8, yb + 16, yb + 22, 0.8, 'm');
  K.c(2, 4, yb + 16, yb + 22, 0.8, 'm');
  K.c(-10, 4, yb + 21, yb + 24, 1.6, 'w', { st: 'grain', long: 'x' });
  grip(K, -4, yb, 'std', 11);
  magazine(K, -8, 2, yb, K.pt.mag || 'drum');
  K.at('fore', -9, yb + 22.5, 0);
  K.at('stock', -16, yb + 8);
  K.at('sight', -4, yb + 17);
  extras(K, -14, 6, yb + 16, yb, hz);
};

ARCH.railgun = (K) => {
  // concept_railgun_alien_00: two long rails and an open lattice between them, glowing cells hung underneath
  const yb = 4, hz = 3.6;
  const L = 70 + Math.floor(K.r() * 14);
  const x0 = -16;
  K.c(x0, x0 + 26, yb, yb + 12, hz, 'p', { st: K.primaryStyle, mat2: 's', long: 'x' });
  K.c(x0 + 26, x0 + L, yb + 9, yb + 13, hz, 'p', { st: 'metal', long: 'x' });              // the top rail
  K.c(x0 + 26, x0 + L - 6, yb, yb + 3, hz, 'p', { st: 'metal', long: 'x' });              // the bottom rail
  for (let x = x0 + 30; x < x0 + L - 8; x += 6) K.c(x, x + 2, yb + 3, yb + 9, hz - 1, 's'); // the lattice
  K.c(x0 + L - 6, x0 + L, yb, yb + 13, hz + 0.5, 'p', { faces: { px: 'bore' } });
  K.at('muzzle', x0 + L + 0.5, yb + 6.5);
  // the cells
  const nC = 3;
  for (let i = 0; i < nC; i++) {
    const x = x0 + 34 + i * 10;
    K.c(x, x + 6, yb - 5, yb, hz - 0.4, 'g', { st: 'glow', name: i === 0 ? 'mag' : undefined });
  }
  K.box(x0 + 8, yb + 4, hz, x0 + 13, yb + 9, hz + 0.6, 'a', { st: 'crystal' });          // the diamond emblem
  grip(K, -2, yb, null, 12);
  triggerGuard(K, 0, yb);
  stock(K, x0, yb + 9, K.pt.stk || 'skeletal');
  if (K.pt.sgt && K.pt.sgt !== 'none') sight(K, x0 + 6, x0 + 30, yb + 13);
  else K.at('sight', x0 + 8, yb + 14);
  K.at('fore', x0 + 30, yb + 1, -3.8);
  if (K.pt.bar === 'coil') for (let x = x0 + 28; x < x0 + L - 10; x += 8) K.c(x, x + 2.5, yb + 8, yb + 14, hz + 1, 'a', { st: 'coil', long: 'x' });
  extras(K, x0, x0 + 26, yb + 12, yb, hz);
};

ARCH.projector = (K) => {
  // concept_experiment_00: a boxy emitter of instrument steel with a grid of red buttons on its face, a leather pack
  // behind with a brass plate, a monitor on an arm
  const yb = 0;
  K.c(-2, 26, yb, yb + 22, 9, 'p', { st: 'metal', rivets: true, faces: { px: 'buttons' } });
  K.box(4, yb + 6, 9, 20, yb + 14, 9.6, 'd', { st: 'vent', long: 'x' });
  K.c(-16, -2, yb - 2, yb + 22, 8, 's', { st: 'grain', long: 'y' });
  K.box(-14, yb + 9, 8, -9, yb + 14, 8.5, 'a', { st: 'metal' });
  K.c(2, 6, yb + 22, yb + 30, 1.2, 'm');
  K.box(-2, yb + 28, -4, 10, yb + 35, 4, 'd', { st: 'metal', rot: [0, 0, -0.25], piv: [4, yb + 30, 0] });
  K.box(-1, yb + 29, 4, 9, yb + 34, 4.5, 'd', { st: 'screen', rot: [0, 0, -0.25], piv: [4, yb + 30, 0] });
  K.c(8, 18, yb + 22, yb + 25, 2, 's');
  K.at('muzzle', 26.5, yb + 11);
  K.at('grip', 0, 0, 0);
  K.box(-3.5, yb - 12, -2.4, 2.5, yb + 1, 2.4, 'd', { st: 'grip', long: 'y', rot: [0, 0, -0.2], piv: [0, yb, 0] });
  K.at('fore', 10, yb + 27, 0);
  K.at('stock', -16, yb + 10);
  K.at('sight', 4, yb + 24);
  K.at('magwell', -9, yb + 10, 8);
};

// ---- melee: the handle along +X from the fist at the origin, the business end forward
// a blade from x0, length L, height h at the base, thickness t: steps narrowing toward the point, the edge below, the spine
// above (curve: how far the tip rises, for a sabre or a katana); returns the tip
function blade(K, x0, L, h, t = 0.5, curve = 0, mat = 'b') {
  const n = Math.max(3, Math.round(L / 6));
  for (let i = 0; i < n; i++) {
    const f0 = i / n, f1 = (i + 1) / n;
    const hh = h * (i < n - 2 ? 1 - f0 * 0.25 : i === n - 2 ? 0.6 : 0.32);
    const lift = curve * f0 * f0;
    const y0 = -h / 2 + lift + (i >= n - 2 ? h * (i === n - 2 ? 0.25 : 0.5) : 0);
    K.box(x0 + L * f0, y0, -t, x0 + L * f1 + 0.3, y0 + hh, t, mat === 'b' ? 'm' : mat, { st: 'blade', name: 'blade' });
  }
  const tipY = -h / 2 + curve + h * 0.66;
  K.at('tip', x0 + L + 0.5, tipY);
  return [x0 + L, tipY];
}
function handle(K, x0, x1, r, mat = 'w', st = 'grain') {
  K.c(x0, x1, -r, r, r, mat, { st, long: 'x' });
  K.at('grip', 0, 0, 0);
}

ARCH.knife = (K) => {
  const hd = K.pt.hd || 0;
  handle(K, -7, 5, 1.6, K.f === 'scrap' ? 'd' : 'w', K.f === 'scrap' ? 'wrap' : 'grain');
  K.c(-8, -7, -1.9, 1.9, 1.9, 'm');
  K.c(5, 6.5, -2.6, 2.6, 1.4, 'm');
  const L = 14 + hd * 2;
  blade(K, 6.5, L, 4.2, 0.55, 0);
  if (K.f === 'scrap') for (let x = 8; x < 6.5 + L * 0.6; x += 2) K.c(x, x + 1, 2.1, 2.9, 0.4, 'm');
};

ARCH.sword = (K) => {
  const katana = K.f === 'neon';
  handle(K, -10, 6, 1.7, katana ? 'd' : K.f === 'relic' ? 'a' : 'w', katana ? 'wrap' : 'grain');
  K.c(-12, -10, -2.2, 2.2, 2.2, K.f === 'relic' ? 'a' : 'm', { st: K.f === 'relic' ? 'crystal' : 'metal' });
  if (katana) K.c(6, 7.5, -3.6, 3.6, 3.6, 'm');
  else K.c(6, 8, -6, 6, 1.6, K.f === 'relic' ? 'a' : 'm');
  const L = 46 + (K.pt.hd || 0) * 3;
  blade(K, 8, L, katana ? 4.2 : 5.0, 0.6, katana ? 3.0 : 0);
  if (K.f === 'relic') K.c(6.5, 7.5, -1, 1, 2.2, 'g', { st: 'crystal_glow' });
};

ARCH.machete = (K) => {
  handle(K, -8, 5, 1.6, K.f === 'scrap' ? 'd' : 'w', K.f === 'scrap' ? 'wrap' : 'grain');
  const L = 32;
  // a machete widens toward the tip before it ends
  K.box(5, -2.6, -0.55, 5 + L * 0.55, 2.4, 0.55, 'm', { st: 'blade', name: 'blade' });
  K.box(5 + L * 0.55, -3.6, -0.55, 5 + L * 0.9, 2.6, 0.55, 'm', { st: 'blade', name: 'blade' });
  K.box(5 + L * 0.9, -2.6, -0.55, 5 + L, 2.0, 0.55, 'm', { st: 'blade', name: 'blade' });
  K.box(5 + L, -1.2, -0.5, 5 + L + 2, 1.4, 0.5, 'm', { st: 'blade', name: 'blade' });
  if (K.f === 'scrap') for (let x = 7; x < 5 + L * 0.85; x += 3) K.c(x, x + 1.4, 2.4, 3.6, 0.45, 'm', { rust: true });
  K.at('tip', 5 + L + 2, 0);
};

ARCH.axe = (K) => {
  handle(K, -12, 30, 1.6, 'w', 'grain');
  K.c(26, 32, -2, 2, 2, 'm', { st: 'metal' });
  K.box(27, 2, -1, 31, 10, 1, 'm', { st: 'blade', name: 'blade' });
  K.box(26, 9, -0.8, 32.5, 13.5, 0.8, 'm', { st: 'blade', name: 'blade' });
  K.c(28, 31, -6, -2, 1.2, 'm');
  K.at('tip', 30, 12);
};

ARCH.spear = (K) => {
  // concept_spear_scrap_00: a long dark pole bound with rust bands, a blade that sweeps back
  const L = 90 + Math.floor(K.r() * 14);
  handle(K, -24, L - 22, 1.5, K.f === 'scrap' ? 'm' : 'w', K.f === 'scrap' ? 'metal' : 'grain');
  for (let x = -18; x < L - 24; x += 16) K.c(x, x + 4, -2, 2, 2, K.f === 'scrap' ? 'd' : 'a', { rust: true });
  K.c(L - 24, L - 18, -2.6, 2.6, 2.6, 'm', { st: 'metal' });
  K.box(L - 18, -2.8, -0.6, L - 6, 2.8, 0.6, 'm', { st: 'blade', name: 'blade' });
  K.box(L - 6, -1.6, -0.5, L - 1, 1.6, 0.5, 'm', { st: 'blade', name: 'blade' });
  K.box(L - 1, -0.7, -0.4, L + 2, 0.7, 0.4, 'm', { st: 'blade', name: 'blade' });
  if (K.f === 'scrap') {
    K.box(L - 22, 2.6, -0.5, L - 8, 9, 0.5, 'a', { name: 'blade', rot: [0, 0, 0.35], piv: [L - 15, 3, 0] });
    K.box(L - 26, -9, -0.5, L - 10, -2.6, 0.5, 'a', { name: 'blade', rot: [0, 0, -0.3], piv: [L - 18, -3, 0] });
  }
  if (K.f === 'relic') { K.c(L - 22, L - 20, -4, 4, 1, 'a', { st: 'crystal' }); }
  K.at('tip', L + 2, 0);
  K.at('fore', 18, 0, 0);
};

ARCH.club = (K) => {
  const kind = K.pick('bat', 'pipe', 'plank', 'bat');
  if (kind === 'pipe' || K.f === 'meridian') {
    handle(K, -8, 34, 1.6, 'm', 'metal');
    K.c(-8, 2, -2, 2, 2, 'd', { st: 'wrap' });
    K.c(32, 36, -2.2, 2.2, 2.2, 'm');
  } else if (kind === 'plank') {
    // a board with nails through it
    handle(K, -8, 2, 1.6, 'w', 'grain');
    K.c(2, 36, -2.2, 4, 1.4, 'w', { st: 'grain', long: 'x' });
    for (let x = 18; x < 36; x += 5) K.c(x, x + 0.8, 4, 6.5, 0.4, 'm');
  } else {
    handle(K, -8, 8, 1.5, 'w', 'grain');
    K.c(8, 22, -2.2, 2.2, 2.2, 'w', { st: 'grain', long: 'x' });
    K.c(22, 36, -3, 3, 3, 'w', { st: 'grain', long: 'x' });
    K.c(-10, -8, -2.2, 2.2, 2.2, 'w');
  }
  K.at('tip', 36, 0);
};

ARCH.mace = (K) => {
  handle(K, -8, 26, 1.5, 'w', 'grain');
  K.c(26, 36, -4, 4, 4, 'm', { st: 'metal', rivets: true });
  for (const [y, z] of [[5, 0], [-5, 0], [0, 5], [0, -5]]) K.box(28 + 1, y - 1, z - 1, 28 + 7, y + 1, z + 1, 'm');
  K.at('tip', 36, 0);
};

ARCH.baton = (K) => {
  handle(K, -8, 30, 1.4, 'd', 'grip');
  K.c(-8, 6, -1.7, 1.7, 1.7, 'd', { st: 'grip', long: 'x' });
  if (K.f === 'neon') K.box(10, -0.6, 1.4, 28, 0.6, 1.7, 'g', { st: 'glow' });
  if ((K.pt.hd || 0) % 2 === 1) K.box(4, -8, -1, 6, -1.4, 1, 'd');      // a tonfa's side handle
  K.at('tip', 30, 0);
};

ARCH.whip = (K) => {
  // the handle, braided; the thong a chain of segments (named lash) that hangs and cracks
  handle(K, -8, 8, 1.5, 'w', 'wrap');
  K.c(-10, -8, -1.8, 1.8, 1.8, 'a');
  // (a thong about a metre long, tapering from a thumb's thickness to the fall; at rest it lies coiled)
  const segs = 16;
  let x = 8, y = 0, a = -0.2;
  for (let i = 0; i < segs; i++) {
    const r = Math.max(0.55, 1.7 - i * 0.075);
    const L = 6;
    const nx = x + Math.cos(a) * L, ny = y + Math.sin(a) * L;
    K.at('l' + i, x, y);
    K.box(Math.min(x, nx) - 0.2, Math.min(y, ny) - r, -r, Math.max(x, nx) + 0.2, Math.max(y, ny) + r, r, 'w', { name: 'lash' + i, st: 'wrap' });
    x = nx; y = ny;
    a -= 0.42 + i * 0.012;                      // coiling down and back under itself, a little tighter toward the fall
  }
  K.at('tip', x, y);
};

ARCH.shockstick = (K) => {
  // the prod: a pistol handle with the trigger and a hazard band, the battery housing (its magazine), a long insulated
  // shaft, a copper coil near the tip, and two steel prongs - the electrodes the current jumps between
  const L = 50 + Math.floor(K.r() * 8);
  const scrap = K.f === 'scrap', baton = K.f === 'meridian' && K.r() < 0.6;
  K.c(-6, 8, -1.8, 4.2, 2.6, 'p', { st: 'hazard' });                          // the handle's body, hazard-banded
  K.box(-4, -10, -2.2, 2, 1, 2.2, 'd', { st: 'grip', long: 'y', rot: [0, 0, -0.18], piv: [-1, 0, 0] });
  K.c(2, 4, -3.5, -1.5, 0.6, 'm', { name: 'trigger' });
  K.c(-14, -6, -1.6, 4.0, 2.4, 'd', { name: 'mag', st: 'metal', rivets: true });     // the battery housing
  K.box(-12, 0, 2.4, -8, 3, 2.8, 'g', { st: 'lens', name: 'mag' });                   // its charge light
  K.at('magwell', -10, 1, 2.4);
  if ((K.pt.x || []).includes('gauge')) { K.box(-2, 4.2, -1.4, 3, 7, 1.4, 'm'); K.box(-1.5, 4.7, 1.4, 2.5, 6.5, 1.8, 'g', { st: 'lens' }); }
  K.c(8, 8 + L, -0.6, 2.8, 1.7, baton ? 'd' : 's', { st: baton ? 'grip' : 'metal', long: 'x' });   // the shaft
  K.c(8, 12, -1.4, 3.6, 2.4, 'd', { st: 'grip', long: 'x' });                                     // the collar
  for (let x = 8 + L - 12; x < 8 + L - 3; x += 3) K.c(x, x + 2, -1.6, 3.8, 2.6, 'a', { st: 'coil', long: 'x' });
  K.c(8 + L - 3, 8 + L, -2.0, 4.2, 2.8, 'm');
  // the electrodes
  K.box(8 + L, 2.2, -1.6, 8 + L + 5, 3.2, -0.6, 'm', { name: 'prongs' });
  K.box(8 + L, 2.2, 0.6, 8 + L + 5, 3.2, 1.6, 'm', { name: 'prongs' });
  K.box(8 + L + 4, 2.0, -1.8, 8 + L + 5.6, 3.4, -0.4, 'a', { name: 'prongs' });
  K.box(8 + L + 4, 2.0, 0.4, 8 + L + 5.6, 3.4, 1.8, 'a', { name: 'prongs' });
  K.at('prongA', 8 + L + 5.6, 2.7, -1.1);
  K.at('prongB', 8 + L + 5.6, 2.7, 1.1);
  K.at('tip', 8 + L + 5.6, 2.7, 0);
  if (scrap) { K.box(-14, -2, 2.4, 4, -0.8, 3, 'd', { st: 'wrap' }); K.box(8, 2.2, 1.2, 30, 3, 1.8, 'a'); }
  K.at('grip', 0, 0, 0);
};

// ------------------------------------------------------------------------------------------------- the mesh
const FACE_DEF = {
  // name: [axis, sign, u axis, v axis (downward), size u, size v]
  px: [0, 1, 2, 1], nx: [0, -1, 2, 1], py: [1, 1, 0, 2], ny: [1, -1, 0, 2], pz: [2, 1, 0, 1], nz: [2, -1, 0, 1],
};

function boxFacesOf(b) {
  const sz = [b.b[0] - b.a[0], b.b[1] - b.a[1], b.b[2] - b.a[2]];
  const out = [];
  for (const [name, [ax, sign, ua, va]] of Object.entries(FACE_DEF)) {
    const w = Math.max(1, Math.round(sz[ua])), h = Math.max(1, Math.round(sz[va]));
    out.push({ box: b, name, ax, sign, ua, va, w, h });
  }
  return out;
}

const _assets = new Map();

// the built asset of a weapon (its geometry per part group, its material, anchors and extent), shared by every model of it
export function weaponAsset(spec) {
  const key = (spec && spec.id) || 'anon';
  let A = _assets.get(key);
  if (A) { A.refs++; return A; }
  const K = new Kit(spec || { s: 1, pal: {}, pt: {} });
  const fn = ARCH[spec.a] || ARCH.pistol;
  try { fn(K); } catch (e) { console.warn('weapon model', spec.a, e); ARCH.pistol(K); }
  const sc = Number.isFinite(spec.sz) ? spec.sz : 1;
  if (!K.anchors.grip) K.at('grip', 0, 0, 0);
  // the faces, packed and painted
  const faces = [];
  for (const b of K.boxes) for (const f of boxFacesOf(b)) faces.push(f);
  const size = packFaces(faces);
  const R = new Ramps(spec.pal || {});
  const D = new Uint8ClampedArray(size * size * 4);
  const G = new Uint8ClampedArray(size * size * 4);
  let anyGlow = false;
  faces.forEach((f, i) => {
    const b = f.box;
    const st = (b.faces && b.faces[f.name]) || b.st || 'metal';
    if (st.includes('glow') || st === 'lens' || st === 'stripes' || st === 'molten' || st === 'buttons' || st === 'screen' || st === 'veins') anyGlow = true;
    const long = f.ua === 0 ? 'x' : f.va === 1 && f.ua !== 0 ? 'y' : 'x';
    paintFace(D, size, f.ox, f.oy, { mat: b.mat, mat2: b.mat2, st, w: f.w, h: f.h, face: f.name, seed: (spec.s | 0) + i * 31,
      long: b.long ? (b.long === 'x' ? (f.ua === 0 ? 'x' : 'y') : (f.va === 1 ? 'y' : 'x')) : long, wear: K.wear, pat: K.pat,
      rivets: b.rivets && (f.name === 'pz' || f.name === 'nz'), rust: b.rust, glow: spec.gl }, R, G);
  });
  const cv = document.createElement('canvas');
  cv.width = cv.height = size;
  cv.getContext('2d').putImageData(new ImageData(D, size, size), 0, 0);
  const tex = new THREE.CanvasTexture(cv);
  tex.magFilter = THREE.NearestFilter; tex.minFilter = THREE.NearestFilter; tex.generateMipmaps = false;
  tex.colorSpace = THREE.SRGBColorSpace;
  let gtex = null;
  if (anyGlow) {
    const gv = document.createElement('canvas');
    gv.width = gv.height = size;
    gv.getContext('2d').putImageData(new ImageData(G, size, size), 0, 0);
    gtex = new THREE.CanvasTexture(gv);
    gtex.magFilter = THREE.NearestFilter; gtex.minFilter = THREE.NearestFilter; gtex.generateMipmaps = false;
    gtex.colorSpace = THREE.SRGBColorSpace;
  }
  // geometry per part group
  const groups = {};
  const tmp = new THREE.Vector3(), q = new THREE.Quaternion(), e = new THREE.Euler();
  for (const f of faces) {
    const b = f.box;
    const g = b.name ? (b.name.startsWith('lash') ? b.name : b.name) : 'body';
    const G2 = groups[g] || (groups[g] = { pos: [], nor: [], uv: [], idx: [] });
    const a = b.a, c = b.b;
    // the face's four corners (u right, v down as painted)
    const ax = f.ax, sign = f.sign, ua = f.ua, va = f.va;
    const fixed = sign > 0 ? c[ax] : a[ax];
    const corners = [];
    // u runs from min to max along ua (flipped on the faces seen from the other side so the texture reads right)
    const flipU = (f.name === 'nx' || f.name === 'pz' ? false : f.name === 'px' || f.name === 'nz') ;
    for (const [uu, vv] of [[0, 0], [1, 0], [1, 1], [0, 1]]) {
      const p = [0, 0, 0];
      p[ax] = fixed;
      const ut = flipU ? 1 - uu : uu;
      p[ua] = a[ua] + (c[ua] - a[ua]) * ut;
      p[va] = f.name === 'py' || f.name === 'ny' ? a[va] + (c[va] - a[va]) * vv : c[va] - (c[va] - a[va]) * vv;
      corners.push(p);
    }
    const base = G2.pos.length / 3;
    const nrm = [0, 0, 0]; nrm[ax] = sign;
    const n3 = new THREE.Vector3(...nrm);
    if (b.rot) {
      e.set(b.rot[0] || 0, b.rot[1] || 0, b.rot[2] || 0);
      q.setFromEuler(e);
      n3.applyQuaternion(q);
    }
    f.P = [];
    for (const p of corners) {
      tmp.set(p[0], p[1], p[2]);
      if (b.rot) {
        const pv = b.piv || [(a[0] + c[0]) / 2, (a[1] + c[1]) / 2, (a[2] + c[2]) / 2];
        tmp.sub(new THREE.Vector3(...pv)).applyQuaternion(q).add(new THREE.Vector3(...pv));
      }
      G2.pos.push(tmp.x * sc, tmp.y * sc, tmp.z * sc);
      G2.nor.push(n3.x, n3.y, n3.z);
      f.P.push([tmp.x * sc, tmp.y * sc, tmp.z * sc]);
    }
    f.N = [n3.x, n3.y, n3.z];
    const u0 = f.ox / size, v0 = 1 - f.oy / size, u1 = (f.ox + f.w) / size, v1 = 1 - (f.oy + f.h) / size;
    G2.uv.push(u0, v0, u1, v0, u1, v1, u0, v1);
    // winding: front-facing toward the normal
    const p0 = new THREE.Vector3(...corners[0]), p1 = new THREE.Vector3(...corners[1]), p2 = new THREE.Vector3(...corners[2]);
    const cr = p1.clone().sub(p0).cross(p2.clone().sub(p0));
    if (cr.dot(new THREE.Vector3(...nrm)) >= 0) G2.idx.push(base, base + 1, base + 2, base, base + 2, base + 3);
    else G2.idx.push(base, base + 2, base + 1, base, base + 3, base + 2);
  }
  const geos = {};
  for (const [name, G2] of Object.entries(groups)) {
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(G2.pos, 3));
    geo.setAttribute('normal', new THREE.Float32BufferAttribute(G2.nor, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(G2.uv, 2));
    geo.setIndex(G2.idx);
    geo.computeBoundingBox();
    geos[name] = geo;
  }
  const bbox = new THREE.Box3();
  for (const g of Object.values(geos)) bbox.union(g.boundingBox);
  const anchors = {};
  for (const [k, v] of Object.entries(K.anchors)) anchors[k] = [v[0] * sc, v[1] * sc, (v[2] || 0) * sc];
  A = { key, spec, tex, gtex, geos, anchors, bbox, refs: 1, canvas: cv, boxes: K.boxes, sc, faces, atlas: size };
  _assets.set(key, A);
  if (_assets.size > 160) {
    for (const [k, a] of _assets) {
      if (_assets.size <= 120) break;
      if (a.refs <= 0) { disposeAsset(a); _assets.delete(k); }
    }
  }
  return A;
}

function disposeAsset(A) {
  for (const g of Object.values(A.geos)) g.dispose();
  A.tex.dispose();
  if (A.gtex) A.gtex.dispose();
}

export function releaseAsset(A) { if (A) A.refs = Math.max(0, A.refs - 1); }

// A model of a weapon: a Group of its part meshes (sharing the asset's geometry) with its anchors as Object3Ds.
// opts.material(asset) -> a material (default: lit, its glow map emissive).  Returns {group, parts, anchors, asset,
// material, length, dispose()}.  The group is in model units (texels): scale it to the world (WEAPON_TEXELS_PER_SKIN_PX).
export function buildWeapon(spec, opts = {}) {
  const A = weaponAsset(spec);
  const mat = opts.material ? opts.material(A) : new THREE.MeshLambertMaterial({ map: A.tex, emissiveMap: A.gtex || null,
    emissive: A.gtex ? new THREE.Color(1, 1, 1) : new THREE.Color(0, 0, 0), emissiveIntensity: A.gtex ? 1.0 : 0 });
  const group = new THREE.Group();
  group.name = 'weapon:' + A.key;
  const parts = {};
  const pivots = { mag: A.anchors.magwell, drum: A.anchors.drumAxis, cyl: A.anchors.magwell, prongs: A.anchors.tip, hammer: null };
  for (const [name, geo] of Object.entries(A.geos)) {
    const m = new THREE.Mesh(geo, mat);
    m.name = name;
    if (name === 'body') { group.add(m); continue; }
    // each moving part on its own pivot (so a drum spins about its axis, a magazine drops from its well)
    const piv = new THREE.Group();
    piv.name = 'part:' + name;
    const pv = pivots[name] || [0, 0, 0];
    piv.position.set(pv[0], pv[1], pv[2] || 0);
    m.position.set(-pv[0], -pv[1], -(pv[2] || 0));
    piv.add(m);
    piv.userData.home = piv.position.clone();
    group.add(piv);
    parts[name] = piv;
  }
  // a whip's thong: a chain, each segment turning about its own start and carrying the rest of the thong with it
  let lash = null;
  if (A.anchors.l0) {
    lash = [];
    let prev = null, prevAt = [0, 0, 0];
    for (let i = 0; parts['lash' + i] && A.anchors['l' + i]; i++) {
      const piv = parts['lash' + i];
      const at = A.anchors['l' + i];
      const next = A.anchors['l' + (i + 1)] || A.anchors.tip;
      piv.children[0].position.set(-at[0], -at[1], -(at[2] || 0));
      if (prev) { group.remove(piv); prev.add(piv); }
      piv.position.set(at[0] - prevAt[0], at[1] - prevAt[1], (at[2] || 0) - (prevAt[2] || 0));
      piv.userData.home = piv.position.clone();
      piv.userData.dir = new THREE.Vector3(next[0] - at[0], next[1] - at[1], (next[2] || 0) - (at[2] || 0)).normalize();
      lash.push(piv);
      prev = piv; prevAt = at;
    }
  }
  const anchors = {};
  for (const [k, v] of Object.entries(A.anchors)) {
    if (lash && /^l\d+$/.test(k)) continue;
    const o = new THREE.Object3D();
    o.name = 'anchor:' + k;
    o.position.set(v[0], v[1], v[2]);
    // the tip of a whip rides on the end of its thong
    if (k === 'tip' && lash) { const L = A.anchors['l' + (lash.length - 1)]; o.position.set(v[0] - L[0], v[1] - L[1], (v[2] || 0) - (L[2] || 0)); lash[lash.length - 1].add(o); }
    else group.add(o);
    anchors[k] = o;
  }
  const length = A.bbox.max.x - A.bbox.min.x;
  return {
    group, parts, anchors, asset: A, material: mat, length, spec, lash,
    dispose() {
      if (group.parent) group.parent.remove(group);
      mat.dispose();
      releaseAsset(A);
    },
  };
}

// Pose a whip's thong (buildWeapon's .lash): each segment hangs from the one before it, falling toward `down` (the
// world's down, in the frame the weapon's scene is drawn in) - limp leather, turning down within a hand's breadth of the
// handle - and swaying a little. Through a crack (crack 0..1, or -1; `fwd` the way the blow goes): the thong trails back
// over the shoulder on the wind-up, then a loop rolls out along it from the handle to the tip, laying each segment out
// ahead in turn - the tip last, fastest (the crack) - and then it falls.
const _lq = new THREE.Quaternion(), _ld = new THREE.Vector3(), _lp = new THREE.Vector3(), _lx = new THREE.Vector3();
const _lf = new THREE.Vector3(), _lb = new THREE.Vector3(), _ls = new THREE.Vector3(), _ll = new THREE.Vector3();
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export function poseLash(w, t, crack = -1, down = null, fwd = null) {
  const L = w && w.lash;
  if (!L || !L.length) return;
  const dn = down ? _lx.copy(down).normalize() : _lx.set(0, -1, 0);
  const g0 = w.group;
  g0.updateWorldMatrix(true, false);
  // the handle's direction (the weapon's +X)
  g0.getWorldQuaternion(_lq);
  const prev = _lp.set(1, 0, 0).applyQuaternion(_lq).normalize();
  let back = null, strike = null;
  if (crack >= 0) {
    const fw = _lf.copy(fwd || prev).normalize();
    back = _lb.copy(fw).multiplyScalar(-0.7).addScaledVector(dn, -0.75).normalize();
    strike = _ls.copy(fw).addScaledVector(dn, 0.12).normalize();
  }
  const n = L.length;
  for (let i = 0; i < n; i++) {
    const piv = L[i];
    const k = (i + 1) / n;
    const d = _ld.copy(prev).lerp(dn, 0.38 + 0.3 * k).normalize();
    d.x += Math.sin(t * 2.1 + i * 0.55) * 0.07 * k;
    d.z += Math.cos(t * 1.7 + i * 0.45) * 0.07 * k;
    d.normalize();
    if (crack >= 0) {
      const wind = crack < 0.38 ? Math.sin(clamp(crack / 0.3) * Math.PI / 2) : 1;
      const roll = clamp((crack - 0.34) * 4.2 - k * 0.9);
      const fall = clamp((crack - 0.82) / 0.18);
      d.lerp(back, wind * (1 - roll) * (1 - fall) * (0.5 + 0.5 * k)).normalize();
      d.lerp(strike, roll * (1 - fall)).normalize();
    }
    d.lerp(prev, 0.25).normalize();
    // into the frame of the segment's parent, then the turn from its rest direction onto it
    piv.parent.updateWorldMatrix(true, false);
    piv.parent.getWorldQuaternion(_lq);
    const local = _ll.copy(d).applyQuaternion(_lq.invert());
    piv.quaternion.setFromUnitVectors(piv.userData.dir, local);
    prev.copy(d);
  }
}

// the faces of a built weapon as flat records (the icon painter projects them: wicon.js)
export function weaponFaces(spec) {
  const A = weaponAsset(spec);
  releaseAsset(A);
  return A;
}

export const ARCHETYPES = Object.keys(ARCH);
void hrand;
