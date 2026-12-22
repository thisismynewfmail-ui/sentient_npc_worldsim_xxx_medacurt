// A reload, by how the weapon feeds: where the off hand is and what is in it, how far the magazine is out of its well, the
// cylinder swung out and turned, a double gun broken open, the bolt drawn - and the sounds it makes on the way.  One
// account of it for your own hands (viewmodel.js) and for everyone else's (npcweapon.js): each puts its own places to the
// names (rest: where that hand was; belt: the pouch at its owner's side; well: where the rounds go in; mag: on the magazine
// itself; mouth: the muzzle).
//
//   mag       the spent one drawn and let fall, a fresh one up from the belt and home, a slap, the bolt
//   drum, cell, battery, belt    the same, but carried away and put by: a drum, an energy cell, a prod's battery, a belt's box
//   tube      a shell at a time into the port, then the pump
//   cylinder  a revolver: swung out, the empties tipped, a round at a time, swung home and spun
//   break     a double gun: broken open, the empties flung out, a shell for each barrel, snapped shut
//   muzzle    a flintlock, a blunderbuss: stood up on its butt; powder down the barrel, then the ball, then the ramrod
// Plain numbers, no Three.js: f is how far through it is (0..1), n how many rounds go in by hand.

const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const ease = (t) => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
const seg = (f, a, b) => ease(clamp((f - a) / (b - a)));
// up between a and b, back down between c and d
const hold = (f, a, b, c, d) => seg(f, a, b) * (1 - seg(f, c, d));

// how a weapon feeds (its spec; the moving parts its model has)
export function feedOf(spec, parts = {}) {
  const a = spec.a, mag = (spec.pt || {}).mag;
  if (a === 'shockstick') return 'battery';
  if (a === 'blunderbuss' || (a === 'pistol' && spec.f === 'oldworld' && !parts.mag)) return 'muzzle';
  if (a === 'revolver') return 'cylinder';
  if (parts.brk) return 'break';
  if (a === 'shotgun' && !parts.mag) return 'tube';
  if (a === 'smg' && spec.pk === 'foundry_copper') return 'drum';          // (its great canister)
  if (mag === 'belt') return 'belt';
  if (mag === 'cell' || mag === 'canister' || a === 'raygun' || a === 'projector') return 'cell';
  if (mag === 'drum' || mag === 'pan') return 'drum';
  return 'mag';
}

// rounds that go in by hand: between which moments of it
const BY = { tube: [0.12, 0.82], cylinder: [0.2, 0.83], break: [0.24, 0.78] };
// how many of n rounds a hand brings one at a time in that long (s): short of time, they come two and three together
export const inHand = (feed, n, dur) => (BY[feed] ? Math.min(n, Math.max(2, Math.floor(dur * (BY[feed][1] - BY[feed][0]) / 0.27))) : n);
// how many trips the hand makes for n rounds
export function trips(feed, n) { return !BY[feed] ? 0 : Math.max(1, Math.min(feed === 'break' ? 4 : 6, Math.round(n || 1))); }
// how many are in by then
export function loaded(feed, f, n) {
  const by = BY[feed];
  return by ? Math.floor(clamp((f - by[0]) / (by[1] - by[0])) * trips(feed, n) + 0.42) : 0;
}

// the state of it at f.  part: the weapon has a magazine that comes out (else the hand carries the ammunition itself).
//   a, b, u: the hand, u of the way from place a to place b
//   has: what it carries - null, 'round' (one of them), 'powder', 'load' (the ammunition as an item), 'rod', 'mag' (the
//        magazine itself: it goes where the hand goes)
//   lift: how far beyond the muzzle that hand is (texels); pour: tipping powder
//   drop: the magazine's way out of its well (texels); gone: there is none to be seen
//   tip: the weapon turned to show its feed; up: stood on its butt; open: broken open; out, turn: the cylinder; rack: the
//   bolt, slide or pump drawn back
export function reloadAt(feed, f, n = 5, part = true, R = {}) {
  R.a = R.b = 'rest'; R.u = 0; R.has = null; R.lift = 0; R.pour = 0; R.drop = 0; R.gone = false;
  R.tip = R.up = R.open = R.out = R.turn = R.rack = 0;
  const go = (a, b, t0, t1) => { R.a = a; R.b = b; R.u = seg(f, t0, t1); };
  const by = BY[feed];
  if (by) {
    const [t0, t1] = by, N = trips(feed, n);
    R.tip = hold(f, 0, 0.1, 0.86, 0.98);
    if (f < t0) go('rest', 'belt', 0, t0 * 0.8);
    else if (f >= t1) go('well', 'rest', t1, Math.min(1, t1 + 0.14));
    else {
      const u = (f - t0) / (t1 - t0) * N, i = Math.floor(u), c = u - i;
      if (c < 0.52) { R.a = 'belt'; R.b = 'well'; R.u = ease(c / 0.52); }
      else if (c < 0.62 || i === N - 1) { R.a = R.b = 'well'; }
      else { R.a = 'well'; R.b = 'belt'; R.u = ease((c - 0.62) / 0.38); }
      if (c < 0.6) R.has = 'round';
    }
    if (feed === 'cylinder') {
      R.out = hold(f, 0.03, 0.11, 0.85, 0.91);
      // (a chamber on for each round; spun as it goes home)
      R.turn = loaded(feed, f, n) * Math.PI / 3 + seg(f, 0.88, 1) * Math.PI * 4;
    } else if (feed === 'break') R.open = hold(f, 0.03, 0.15, 0.82, 0.88);
    else R.rack = Math.sin(clamp((f - 0.88) / 0.12) * Math.PI);
    return R;
  }
  if (feed === 'muzzle') {
    R.up = hold(f, 0, 0.1, 0.87, 0.99);
    if (f < 0.1) go('rest', 'belt', 0, 0.1);
    else if (f < 0.36) { go('belt', 'mouth', 0.1, 0.22); R.has = 'powder'; R.pour = hold(f, 0.21, 0.25, 0.33, 0.36); R.lift = 13; }
    else if (f < 0.43) go('mouth', 'belt', 0.36, 0.43);
    else if (f < 0.58) { go('belt', 'mouth', 0.43, 0.54); R.has = f < 0.57 ? 'load' : null; R.lift = 10; }
    // the rod: three strokes, each a little harder
    else if (f < 0.86) { R.a = R.b = 'mouth'; R.has = 'rod'; const c = (f - 0.58) / 0.28 * 3; R.lift = 3 + 15 * Math.pow(Math.cos((c - Math.floor(c)) * Math.PI * 0.5), 2) * (c < 0.02 ? 0.5 : 1); }
    else go('mouth', 'rest', 0.86, 0.97);
    return R;
  }
  // a magazine, a drum, a cell, a battery, a belt's box
  R.tip = hold(f, 0, 0.14, 0.78, 0.94);
  R.rack = feed === 'mag' || feed === 'drum' || feed === 'belt' ? Math.sin(clamp((f - 0.82) / 0.14) * Math.PI) : 0;
  const falls = feed === 'mag' && part;
  if (f < 0.08) go('rest', 'mag', 0, 0.08);
  else if (f < 0.22) { R.a = R.b = 'mag'; R.drop = seg(f, 0.09, 0.22) * 14; }
  else if (f < 0.36) {
    go('mag', 'belt', 0.22, 0.36);
    if (falls) { const k = (f - 0.22) / 0.1; R.drop = 14 + k * k * 70; R.gone = f > 0.33; } else { R.drop = 14; R.has = part ? 'mag' : null; }
  } else if (f < 0.42) { R.a = R.b = 'belt'; R.gone = true; }
  else if (f < 0.62) { go('belt', 'mag', 0.42, 0.62); R.drop = 14; R.has = part ? 'mag' : 'load'; }
  else if (f < 0.8) {
    // home - and a slap to seat it
    R.a = R.b = 'mag'; R.drop = (1 - seg(f, 0.62, 0.73)) * 14; R.has = part || f > 0.72 ? null : 'load';
    R.lift = f > 0.74 ? -Math.sin((f - 0.74) / 0.06 * Math.PI) * 2.5 : 0;
  } else go('mag', 'rest', 0.8, 0.95);
  return R;
}

// the sounds of it between two moments (f0 < t <= f1), by name (index.js weaponSound); 'empties' also flings the spent cases
const AT = {
  mag: [[0.1, 'mag_out'], [0.73, 'mag_in'], [0.84, 'bolt']], drum: [[0.1, 'mag_out'], [0.73, 'mag_in'], [0.84, 'bolt']],
  belt: [[0.1, 'mag_out'], [0.72, 'mag_in'], [0.77, 'snap'], [0.84, 'bolt']], cell: [[0.1, 'mag_out'], [0.72, 'battery']],
  battery: [[0.1, 'mag_out'], [0.72, 'battery'], [0.86, 'test']], tube: [[0.9, 'pump']],
  cylinder: [[0.05, 'mag_out'], [0.13, 'empties'], [0.9, 'snap']], break: [[0.05, 'bolt'], [0.16, 'empties'], [0.87, 'snap']],
  muzzle: [[0.24, 'powder'], [0.57, 'shell_in'], [0.67, 'rod'], [0.763, 'rod'], [0.855, 'rod'], [0.96, 'bolt']],
};
export function reloadSounds(feed, f0, f1, n = 5) {
  const out = [];
  for (const [t, k] of AT[feed] || AT.mag) if (f0 < t && t <= f1) out.push(k);
  for (let i = loaded(feed, f0, n); i < loaded(feed, f1, n); i++) out.push('shell_in');
  return out;
}
