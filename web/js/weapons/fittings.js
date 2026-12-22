// What a weapon is fitted with, whoever made it (wmodel.js puts them together): barrels, muzzles, magazines, grips, sights,
// what hangs under the barrel, stocks, and a maker's extras - each one of the shapes the concept art builds its guns from
// (weapon_concept_images/): square bars on their edge, capped with a turned plate; ribbed black magazines on a wider foot;
// grips framed in the maker's metal; dark ribbed cheek-pieces on sloping stocks.
// A fitting sits on whatever is there (Kit.top/bottom/side), so any of them goes on any gun.

const S45 = Math.SQRT1_2, TURN = [Math.PI / 4, 0, 0];
const BORE = { faces: { px: 'bore' } };

// which of its palette's ramps a maker uses for what
export function roles(K) {
  const pk = K.spec.pk || '', f = K.f;
  if (K._roles) return K._roles;
  const R = { bar: 'm', cap: 'm', band: 'd', collar: 'd', fore: 'd', panel: 's', gem: 'a', frame: 'p', mag: 'd', foot: 'd' };
  if (f === 'scrap') {
    Object.assign(R, { fore: 'w', gem: 'p' });
    if (pk === 'scrap_copper_plum') Object.assign(R, { bar: 's', cap: 'p', band: 'p', collar: 'p' });
    else if (pk === 'scrap_copper_iron') Object.assign(R, { cap: 'p' });
    else if (pk === 'scrap_rust') Object.assign(R, { cap: 's', band: 's', gem: 's', frame: 'd' });
    else if (pk === 'scrap_bare') Object.assign(R, { cap: 'd', gem: 'a', bar: 'p' });
    else if (pk === 'scrap_molten') Object.assign(R, { cap: 'd', bar: 'p', gem: 'm' });
  } else if (f === 'foundry') {
    const cu = pk !== 'foundry_blued';
    Object.assign(R, { fore: 'w', cap: cu ? 'p' : 'd', band: cu ? 'p' : 'd', gem: cu ? 'p' : 'm' });
  } else if (f === 'meridian') Object.assign(R, { cap: pk === 'meridian_copper' ? 'a' : 'd', fore: pk === 'meridian_service' || pk === 'meridian_copper' ? 'w' : 'p', gem: 'a', band: 'd' });
  else if (f === 'neon') Object.assign(R, { bar: 'p', cap: 'a', band: 'a', collar: 's', fore: 's', gem: 'd', panel: 's', frame: 'p' });
  else if (f === 'relic') Object.assign(R, { bar: 'p', cap: 'm', band: 'm', collar: 's', fore: 's', gem: 'a', frame: 'p' });
  else if (f === 'hollow') Object.assign(R, { bar: 'd', cap: 'p', band: 'a', collar: 'p', fore: 'p', gem: 'a', frame: 'p' });
  else if (f === 'oldworld') Object.assign(R, { cap: pk === 'old_black_brass' ? 'a' : 'm', band: 'a', fore: 'w', gem: 'a', collar: 'm' });
  else if (f === 'proto') Object.assign(R, { bar: 'd', cap: 'p', band: 'a', collar: 's', fore: 'p' });
  return (K._roles = R);
}

// on both sides
export function both(fn) { fn(1); fn(-1); }
// a scrapper's bare steel: the palette's pale accent, where that isn't rust or slag
export const bare = (K) => (K.spec.pk === 'scrap_copper_plum' ? 'a' : 'l');
export function emblem(K, x, y, z, r, mat, st = 'crystal', t = 0.8, o = {}) { both((s) => K.gem(x, y, s > 0 ? z : -z - t, r, t, mat, { st, ...o })); }

// a square tube turned on its edge and opened on all four sides: a rail along each edge, a ring at each end
export function cage(K, x0, x1, y, r, mat = 'd', o = {}) {
  const w = o.rail || 1.6, ring = o.ring || 1.9, q = r * S45 - w / 2, tone = o.tone || 0;
  for (const a of [1, -1]) for (const b of [1, -1]) {
    K.box(x0 + 0.2, y + a * q - w / 2, b * q - w / 2, x1 - 0.2, y + a * q + w / 2, b * q + w / 2, mat, { rot: TURN, piv: [(x0 + x1) / 2, y, 0], long: 'x', tone });
  }
  K.dia(x0, x0 + ring, y, r, mat, { tone }); K.dia(x1 - (o.front || ring), x1, y, r, mat, { tone, ...(o.end || {}) });
  if (o.mid) K.dia((x0 + x1) / 2 - 0.9, (x0 + x1) / 2 + 0.9, y, r, mat);
}

// a hollow one: four walls t thick round a bore you can see down (the front of a scope: concept_rifle_01), its floor at x0 + d
export function hollow(K, x0, x1, y, r, t = 1, mat = 'd', o = {}, d = 1.4) {
  const q = r * S45, R = { rot: TURN, piv: [(x0 + x1) / 2, y, 0], long: 'x', ...o };
  for (const s of [1, -1]) { K.box(x0, y + (s > 0 ? q - t : -q), -q, x1, y + (s > 0 ? q : -q + t), q, mat, R); K.box(x0, y - q + t, s > 0 ? q - t : -q, x1, y + q - t, s > 0 ? q : -q + t, mat, R); }
  K.dia(x0, x0 + d, y, r - t * 1.2, 'd', { ...o, tone: -1, faces: o.floor ? { px: o.floor } : undefined });
}

// ------------------------------------------------------------------------------------------------- barrels
// from x0 (in the receiver) to x1 on an axis at height y, r from its axis to its edge; returns where it ends: {x, y, r}
export function barrel(K, x0, x1, y, r, o = {}) {
  const L = roles(K), bar = K.pt.bar || 'std', m = o.mat || L.bar;
  if (!o.bare) K.dia(x0 - 1.4, x0 + 1.8, y, r + 1.6, L.collar);
  switch (bar) {
    case 'twin': {
      // two side by side, a rib between them, a band round each before its mouth
      const q = r * 0.92, z = q * 0.96;
      both((s) => { K.dia(x0, x1, y, q, m, BORE, s * z); K.dia(x1 - 5, x1 - 2.6, y, q + 0.5, L.band, {}, s * z); });
      K.c(x0, x1 - 1.4, y - 0.6, y + q * 0.62, 0.9, 'd');
      return { x: x1, y, r: q, z };
    }
    case 'pipe':
      // a length of pipe, banded where it was joined
      K.prism('x', x0, x1, [y, 0], r * 0.86, m, { st: 'metal', rust: true, ...BORE });
      for (let x = x0 + 5; x < x1 - 3; x += 9) K.prism('x', x, x + 2, [y, 0], r * 0.86 + 0.8, L.band === 'p' ? 'p' : 'd');
      return { x: x1, y, r };
    case 'coil':
      // wound: rings of copper (or the Hollow's light) close along a dark core
      K.dia(x0, x1, y, r - 0.4, 'd', BORE);
      for (let x = x0 + 2.6, i = 0; x < x1 - 2.6; x += 3.4, i++) K.dia(x, x + 2.3, y, r + 1.7, K.f === 'hollow' ? 'g' : 'c', K.f === 'hollow' ? { st: 'glow' } : {});
      return { x: x1, y, r };
    case 'finned':
      // square plates on it for the heat (concept_rifle_01)
      K.dia(x0, x1, y, r - 0.2, m, BORE);
      for (let x = x0 + 3; x < x1 - 4; x += 5.4) K.dia(x, x + 2.5, y, r + 3, L.collar === 'p' ? 'p' : 'd');
      return { x: x1, y, r };
    case 'vented':
      // a stouter one, slots cut slantwise through it (concept_shotgun_scrap_00)
      K.dia(x0, x1, y, r + 1, m, { st: 'slots', ...BORE });
      return { x: x1, y, r: r + 1 };
    case 'shroud':
      K.dia(x0, x1, y, r - 0.5, 'd', BORE);
      cage(K, x0 + 0.6, x0 + (x1 - x0) * 0.74, y, r + 1.9, m, { mid: x1 - x0 > 16 });
      return { x: x1, y, r: r - 0.5 };
    case 'heavy':
      K.dia(x0, x1, y, r + 1.1, m, BORE);
      K.dia(x0 + (x1 - x0) * 0.6, x0 + (x1 - x0) * 0.6 + 2.6, y, r + 1.9, L.band);
      return { x: x1, y, r: r + 1.1 };
    default:
      K.dia(x0, x1, y, r, m, { ...BORE, tone: o.tone || 0 });
      if (x1 - x0 > 20 && !o.plain) K.dia(x0 + (x1 - x0) * 0.62, x0 + (x1 - x0) * 0.62 + 2.2, y, r + 0.8, L.band);
      return { x: x1, y, r };
  }
}

// what is on the end of it (B: what barrel() returned)
export function muzzle(K, B) {
  const L = roles(K), { x, y, r } = B;
  let mz = K.pt.mz || 'none', end = x;
  if (B.z && !['none', 'brake'].includes(mz)) mz = 'brake';                       // (two mouths: a plate over both)
  switch (mz) {
    case 'brake':
      if (B.z) {
        both((s) => { K.dia(x, x + 1.8, y, r * 0.7, 'd', {}, s * B.z); K.dia(x + 1.8, x + 4, y, r + 1.3, L.cap, BORE, s * B.z); });
        end = x + 4;
      } else {
        // a square plate turned on its corner, on a neck (concept_shotgun_scrap_00, concept_rifle_01)
        K.dia(x, x + 2.4, y, r * 0.66, 'd'); K.dia(x + 2.4, x + 4.8, y, r + 2.6, L.cap, BORE);
        end = x + 4.8;
      }
      break;
    case 'flash':
      // two rods out to a small plate
      K.c(x - 0.5, x + 5.4, y + r * 0.3, y + r * 0.3 + 1.2, 0.7, 'd'); K.c(x - 0.5, x + 5.4, y - r * 0.3 - 1.2, y - r * 0.3, 0.7, 'd');
      K.dia(x - 1.6, x + 0.6, y, r + 1, 'd'); K.dia(x + 5, x + 7.2, y, r + 1.4, L.cap, BORE);
      end = x + 7.2;
      break;
    case 'suppressor': {
      const l = B.can || B.long || 12 + Math.floor(K.r() * 4), R2 = r + (B.can ? 2.1 : B.fat || 2), m = K.f === 'scrap' ? bare(K) : 'l';
      if (B.can) {
        // a long can behind a pale plate as tall as itself, its own end the mouth (concept_rifle_00)
        K.dia(x - 3.2, x - 1.2, y, R2, 'm', { tone: 0.6 }); K.dia(x - 1.4, x + 0.1, y, r + 0.6, 'm'); K.dia(x - 0.4, x + 0.8, y, r + 1, 'd'); K.dia(x + 0.6, x + l - 2.4, y, R2, m, { st: 'metal' }); K.dia(x + l - 2.6, x + l, y, R2 + 0.05, m, { tone: 0.8, ...BORE });
        end = x + l;
        break;
      }
      // a fat pale one behind a ring, a clip on its side - and before it a cap, or a dark plate on a neck (concept_pistol_scrap_00, _01)
      const plate = K.spec.pk === 'scrap_bare' || L.cap === 'd', a = plate ? x - 1.5 : x;
      K.dia(a - 0.1, a + 1.6, y, plate ? R2 + 0.05 : R2 * 0.78, L.cap); K.dia(a + 1.5, a + 1.5 + l, y, R2, m, { st: 'metal' });
      const f = a + 1.5 + l;
      if (plate) { K.dia(f - 0.1, f + 2.2, y, R2 * 0.72, 'd', { tone: 0.6 }); K.dia(f + 1.8, f + 4.2, y, R2 + 0.35, L.cap, BORE); } else K.dia(f - 0.1, f + 2.3, y, R2 * 0.735, L.cap, BORE);
      K.box(a + l * 0.6, y - R2 * 1.04, R2 * 0.6, a + l * 0.6 + 2.2, y - R2 * 0.2, R2 * 0.9, m, { long: 'y', tone: -1 });
      end = f + (plate ? 4.2 : 2.3);
      break;
    }
    case 'comp':
      // the open cage of a trench gun (concept_tomygun_00)
      cage(K, x - 2, x + 11.6, y, r + 3, 'd', { ring: 3.8, rail: 2.2 }); K.dia(x + 11.4, x + 15, y, r + 0.7, 'd', BORE);
      K.dia(x - 1, x + 11.6, y, r * 0.45, 'd');
      end = x + 15;
      break;
    case 'flare':
      // the bell of a blunderbuss: a square bar on its edge again, half as thick again (concept_blunderbust_00)
      K.dia(x - 0.6, x + 9.4, y, r + 3, L.cap === 'c' ? 'm' : L.cap, BORE);
      end = x + 9.4;
      break;
    case 'coil_tip':
      // rings of copper one behind another, a light in the last (concept_weapons_futuristic_00)
      K.dia(x - 1, x + 9.6, y, r * 0.6, 'd');
      for (let i = 0; i < 3; i++) K.dia(x + i * 3.1, x + i * 3.1 + 2.2, y, r + 1.9 - i * 0.2, 'c', i === 2 && !K.spec.gl ? BORE : {});
      if (K.spec.gl) K.dia(x + 8.4, x + 10.6, y, r * 0.8, 'g', { st: 'crystal_glow' });
      end = x + 10.6;
      break;
    case 'crystal':
      K.dia(x - 1, x + 1.8, y, r + 1.5, L.band); K.dia(x + 1.8, x + 5.6, y, r + 0.5, 'g', { st: 'crystal_glow' }); K.dia(x + 5.6, x + 7.6, y, r - 1, 'g', { st: 'crystal_glow' });
      end = x + 7.6;
      break;
    case 'prong':
      // brackets of black wire round the discharge
      K.dia(x - 1, x + 1.6, y, r + 1.4, L.cap, BORE);
      both((s) => {
        const Y = (a) => y + s * a;
        K.c(x + 0.2, x + 1.8, Math.min(Y(r + 0.6), Y(r + 3)), Math.max(Y(r + 0.6), Y(r + 3)), 0.6, 'd');
        K.c(x + 1, x + 8.4, Math.min(Y(r + 2.4), Y(r + 3.8)), Math.max(Y(r + 2.4), Y(r + 3.8)), 0.6, 'd');
        K.c(x + 7.6, x + 9.2, Math.min(Y(r + 0.4), Y(r + 2.8)), Math.max(Y(r + 0.4), Y(r + 2.8)), 0.6, 'd');
      });
      K.at('prongA', x + 9, y + r + 0.6); K.at('prongB', x + 9, y - r - 0.6);
      end = x + 9;
      break;
    default:
      // a crown: a hair wider than the barrel
      if (B.z) both((s) => K.dia(x - 1, x + 0.8, y, r + 0.5, L.cap, BORE, s * B.z));
      else K.dia(x - 0.6, x + 1.8, y, r + 0.9, L.cap, BORE);
      end = x + (B.z ? 0.8 : 1.8);
      break;
  }
  K.at('muzzle', end + 0.4, y, B.z ? B.z : 0);
  if (B.z) K.at('muzzle', end + 0.4, y, 0);
  return end;
}

// a strip along the top of a barrel, on posts, light through between them (a vented rib)
export function rib(K, x0, x1, y0, y1, mat, hz = 0.8) {
  K.c(x0, x1, y1 - 1.3, y1, hz, mat, { long: 'x' });
  const n = Math.max(2, Math.round((x1 - x0) / 4.2));
  for (let i = 0; i <= n; i++) { const x = x0 + (x1 - x0 - 1.6) * i / n; K.c(x, x + 1.6, Math.min(y0, K.top(x + 0.8, y0)), y1 - 1, hz, mat); }
}

// ------------------------------------------------------------------------------------------------- the feed
// a magazine between x0 and x1 (its well at height y); its parts are named, so they come away (reload.js)
export function magazine(K, x0, x1, y, kind) {
  const L = roles(K), mag = K.pt.mag || kind || 'box', hz = 2.5, cx = (x0 + x1) / 2;
  const o = { name: 'mag', st: 'ribbed', long: 'y' };
  const foot = (b, w = 0.9) => K.c(x0 - w, x1 + w, b - 2, b + 0.4, hz + 0.7, L.foot, { name: 'mag', st: 'metal' });
  K.at('magwell', cx, y);
  switch (mag) {
    case 'long': K.c(x0 + 0.6, x1 - 0.6, y - 16, y + 0.6, hz, L.mag, o); foot(y - 16, 0.3); return y - 18;
    case 'curved': {
      // stepped forward as it goes down, each length turned a little further
      let px = cx, py = y + 0.6;
      const w = (x1 - x0) / 2, l = 5.6;
      for (const a of [0.1, 0.27, 0.44]) {
        K.box(px - w, py - l - 0.7, -hz, px + w, py, hz, L.mag, { ...o, rot: [0, 0, a], piv: [px, py, 0] });
        px += Math.sin(a) * l; py -= Math.cos(a) * l;
      }
      K.box(px - w - 0.5, py - 1.9, -hz - 0.5, px + w + 0.5, py + 0.2, hz + 0.5, L.foot, { name: 'mag', rot: [0, 0, 0.44], piv: [px, py, 0] });
      return py - 2;
    }
    case 'drum': {
      // a drum slung along the gun, its round face forward, between the trigger's guard and the fore-end (concept_tomygun_00)
      const big = K.f === 'foundry' || K.f === 'oldworld', r = big ? 8 : 5.9, l = big ? 12.4 : 10, m = big || K.f === 'meridian' ? 'm' : L.mag;
      const a = cx > 4 ? Math.max(cx - l / 2, 10.4) : cx - l / 2, top = Math.max(y - 4, Math.min(y, K.lowest(a, a + l, y) + 1.4)), cy = top - r + 0.8;
      K.prism('x', a, a + l, [cy, 0], r, m, { name: 'mag', st: 'metal' }); K.prism('x', a + l - 0.1, a + l + 1, [cy, 0], r * 0.42, 'd', { name: 'mag' });
      K.c(a + 1, a + 7, top - 3, y + 0.6, hz + 0.3, 'd', { name: 'mag' });
      K.at('magwell', a + l / 2, y);
      return cy - r;
    }
    case 'pan': {
      // a flat pan of rounds on top of the receiver, turning on its post (the sights are raised over it)
      const t = K.top(cx, y + 11);
      K.c(cx - 1.8, cx + 1.8, t - 0.2, t + 1.4, 1.8, 'm', { name: 'mag' });
      K.prism('y', t + 1.2, t + 4, [cx, 0], 7.6, 'd', { name: 'mag', st: 'metal' });
      K.prism('y', t + 4, t + 5, [cx, 0], 2.8, 'm', { name: 'mag', st: 'metal' });
      K.at('magwell', cx, t); K.at('pan', cx, t);
      return y;
    }
    case 'belt':
      // a box of rounds at its side, the belt feeding up out of it
      K.box(x0 - 2.6, y - 11.6, 2.6, x1 + 2.6, y - 0.6, 8.8, 'd', { name: 'mag', st: 'ribbed', long: 'y' });
      K.box(x0 - 3.1, y - 2.8, 2.2, x1 + 3.1, y - 0.6, 9.2, 'm', { name: 'mag', st: 'metal' });
      for (let i = 0; i < 4; i++) K.box(cx - 2.6, y - 1 + i * 1.5, 7.2 - i * 1.0, cx + 2.8, y + 0.2 + i * 1.5, 8.6 - i * 1.0, 'a', { name: 'mag', st: 'metal' });
      return y - 11.6;
    case 'cell':
      // a block of light under a dark cap (concept_railgun_alien_00)
      K.c(x0 - 0.6, x1 + 0.6, y - 2, y + 0.6, 2.8, 'd', { name: 'mag', st: 'metal' });
      K.c(x0 - 0.3, x1 + 0.3, y - 8.6, y - 2, 3.1, 'g', { name: 'mag', st: 'glow' });
      return y - 8.6;
    case 'canister':
      // a riveted canister slung crosswise under it, its ends capped (concept_steampunk_00)
      K.c(cx - 1.2, cx + 1.2, y - 3, y + 0.6, 1.4, 'd', { name: 'mag' });
      K.prism('x', x0 - 3.4, x1 + 3.4, [y - 5.6, 0], 3.8, 'm', { name: 'mag', st: 'metal' });
      for (const x of [x0 - 5, x1 + 3.4]) K.prism('x', x, x + 1.6, [y - 5.6, 0], 4.5, L.cap, { name: 'mag', st: 'metal' });
      if (K.spec.gl) both((s) => K.box(x0, y - 7, s > 0 ? 3.8 : -4.2, x1, y - 4.4, s > 0 ? 4.2 : -3.8, 'g', { name: 'mag', st: 'glow' }));
      return y - 9.6;
    case 'tube': case 'none': case 'cylinder': return y;
    default: K.c(x0, x1, y - 10.4, y + 0.6, hz, L.mag, o); foot(y - 10.4); return y - 12.4;
  }
}

// ------------------------------------------------------------------------------------------------- the hands' places
// the pistol grip, raked back from under the receiver at (x, y) down through the fist at the origin: a panel in a frame of
// the maker's metal, a strap down its back, a foot; returns its rake
export function grip(K, x, y, kind, len = 13, o = {}) {
  const L = roles(K), g = K.pt.grp || kind || 'std';
  const rake = o.rake !== undefined ? o.rake : g === 'angled' ? -0.46 : -0.36;
  const steel = K.f === 'neon' || K.f === 'relic';
  const mat = o.mat ? o.mat : g === 'wood' || (g === 'std' && (K.f === 'scrap' || K.f === 'foundry' || K.f === 'oldworld')) ? 'w' : g === 'bone' ? 'a' : g === 'chitin' ? 'p' : steel ? 's' : 'd';
  const st = o.st ? o.st : mat === 'w' ? 'grain' : g === 'wrapped' ? 'wrap' : g === 'chitin' ? 'chitin' : steel ? 'metal' : 'grip';
  const edge = o.edge || ((K.f === 'scrap' && L.cap === 'p') || steel ? 'p' : 'd');
  const t = { rot: [0, 0, rake], piv: [x, y, 0], long: 'y' }, w = o.w === undefined ? 3 : o.w, hz = o.hz || 2.6;
  K.box(x - 3, y - len, -hz, x + w, y + 1, hz, mat, { st, calm: o.calm, ...t });
  K.box(x - 4.4, y - len + 0.4, -hz + 0.3, x - 2.8, y + 0.4, hz - 0.3, edge, t);              // the strap down its back
  K.box(x - 4.5, y - len - 1.9, -hz - 0.15, x + w + 0.12, y - len + 0.4, hz + 0.15, edge, { ...t, long: 'x' });   // its foot
  K.at('grip', 0, 0, 0); K.rake = rake;
  return rake;
}
// where the foot of a raked grip is
export function gripFoot(x, y, rake, len) { return [x + Math.sin(rake) * len, y - Math.cos(rake) * len]; }

// a loop of flat iron round the trigger
export function triggerGuard(K, x, y, mat) {
  const m = mat || ((K.f === 'scrap' && roles(K).collar === 'p') || K.f === 'relic' || K.f === 'neon' ? 'p' : 'd');
  const up = (q) => Math.max(y, K.bottom(q, y)) + 0.4, a = up(x + 6.7), b = up(x + 2.8);        // (up to whatever is over it)
  K.c(x + 6, x + 7.4, y - 4.8, a, 0.55, m);
  K.c(x, x + 7.4, y - 5.8, y - 4.5, 0.55, m, { long: 'x' });
  K.c(x - 1.4, x + 0.2, y - 5, y - 3.4, 0.55, m);
  K.c(x + 2.2, x + 3.4, y - 3.6, b, 0.45, 'm', { name: 'trigger' });
}

// ------------------------------------------------------------------------------------------------- sights
// a slab of a thing off some machine, on a foot, two bolts standing behind it (concept_shotgun_scrap_00): xp where the first of those
// stands, xe the slab's front end, y the top of what it is all on.  (Out of the way of an eye put to it: all of it the 'optic')
export function slabSight(K, xp, xe, y, hz = 2.35) {
  const g = Math.min(8.3, (xe - xp) * 0.22), a = xp + g + 1, o = { name: 'optic', tone: 0.8 }, f = (x) => Math.min(y, K.top(x, y)) - 0.2;
  K.c(xp - 1.8, a + 4.2, f(xp), y + 1.35, 1.7, 'd', { long: 'x', tone: 0.6 }); K.c(a + 4.8, xe - 3.5, f(xe - 6), y + 2.4, 1.9, 'd', { long: 'x', tone: 0.4 });
  for (const q of [xp, xp + g]) { K.c(q, q + 2.5, y + 1.2, y + 5.9, 0.9, 'd', o); K.c(q - 0.9, q + 3.4, y + 5.75, y + 7.2, 1.5, 'd', o); K.c(q - 0.4, q + 2.9, y + 7.1, y + 9, 1.1, 'd', o); }
  K.c(a, xe, y + 2.25, y + 6.45, hz, 'd', { ...o, long: 'x', faces: { nx: 'lens' } });
  K.at('sight', a, y + 4.4);
}
export function sight(K, xr, xf, y) {
  let s = K.pt.sgt || 'iron';
  const L = roles(K), pan = !!K.anchors.pan;
  if (pan && s !== 'eye' && s !== 'none') {
    // (seen over a pan magazine: on a riser)
    K.c(xr, xr + (s === 'iron' ? 2.4 : 7), y - 0.2, y + 5.4, 1.4, 'd', { st: 'metal' });
    y += 5.4;
  }
  switch (s) {
    case 'iron': {
      // two slanting ears behind (concept_rifle_00), a post before them on a foot, ringed on a military gun (concept_tomygun_00)
      const f = Math.min(y, K.top(xf - 0.75, y)), r = Math.min(y, K.top(xr + 1.2, y));
      K.c(xr - 0.6, xr + 3.2, r, y + 0.7, 1.9, 'd');
      both((q) => K.box(xr - 0.4, y + 0.4, q > 0 ? 0.6 : -1.8, xr + 1.4, y + 2.4, q > 0 ? 1.8 : -0.6, 'd', { rot: [0, 0, 0.35], piv: [xr + 0.4, y + 0.4, 0] }));
      const m = L.band === 's' ? 'd' : L.band;
      K.c(xf - 2.2, xf + 1, f, Math.max(f + 0.9, f + (y - f) * 0.5), 1.1, m);
      if (K.f === 'foundry' || K.f === 'meridian') { K.c(xf - 1.4, xf + 0.2, f, y + 0.6, 0.5, 'd'); K.c(xf - 1.4, xf - 0.8, y + 0.4, y + 2.3, 0.5, 'd'); K.c(xf - 0.4, xf + 0.2, y + 0.4, y + 2.3, 0.5, 'd'); K.c(xf - 1.4, xf + 0.2, y + 1.8, y + 2.4, 0.5, 'd'); }
      else K.c(xf - 1.2, xf, f, y + 3, 0.5, m);
      K.at('sight', xr + 1, y + 2.4);
      break;
    }
    case 'dot': {
      const t = K.top(xr + 4, y);
      K.c(xr, xr + 8, Math.min(t, y), y + 1.2, 1.9, 'd'); K.c(xr + 2, xr + 6, y + 1, y + 2.2, 1.2, 'm');
      K.dia(xr + 0.6, xr + 7.4, y + 4, 2.7, 'd', { name: 'optic', faces: { px: 'lens', nx: 'lens' } });
      K.dia(xr + 6.8, xr + 8.2, y + 4, 3.1, 'd', { name: 'optic', faces: { px: 'lens' } });
      K.at('sight', xr + 3, y + 4);
      break;
    }
    case 'scope': {
      const l = 17 + Math.floor(K.r() * 3);
      const t = Math.min(y, K.top(xr + 5, y)), t2 = Math.min(y, K.top(xr + l - 6, y));
      if (K.f === 'scrap' && K.spec.pk !== 'scrap_bare') {
        slabSight(K, xr - 1.6, xr + l + 9, y);
        break;
      }
      // all of it on its edge: an eyepiece ringed at its back, a waist with a turret on it, a bell open in front with a dark bar along
      // its top; one post under the waist, on a rail (concept_rifle_01)
      const cy = y + 5.3, m = K.f === 'foundry' || K.f === 'meridian' ? 'm' : 'd', w = m === 'm' ? 'd' : 'm', O = { name: 'optic', long: 'x' };
      K.dia(xr - 1, xr + 1.2, cy, 3.7, w, { ...O, faces: { nx: 'lens' } }); K.dia(xr + 1, xr + 5.2, cy, 3.5, m, O); K.dia(xr + 5, xr + l - 6.4, cy, 3.1, w, { ...O, tone: 1 });
      hollow(K, xr + l - 6.6, xr + l + 1, cy, 4.35, 0.9, m, { name: 'optic', floor: 'lens' });
      K.c(xr + 6.5, xr + 10.2, cy + 2, cy + 5, 1.1, w, O); K.c(xr + l - 5.8, xr + l + 0.7, cy + 3.2, cy + 4.6, 1, w, O);
      K.c(xr + 4.2, xr + l - 0.4, Math.min(t, t2, y), y + 1, 1.8, 'd', { long: 'x' });
      K.c(xr + 5.1, xr + 9, y, cy - 1.4, 1.4, 'd', { tone: 0.6 }); if (!pan && l > 18) K.c(xr + l - 5, xr + l - 2.4, y, cy - 1.8, 1.3, 'd');
      K.at('sight', xr + 2, cy);
      break;
    }
    case 'holo': {
      const t = Math.min(y, K.top(xr + 4, y));
      K.c(xr, xr + 8, t, y + 1.4, 2.3, L.collar); K.c(xr + 5.6, xr + 7, y + 1.4, y + 6.4, 2.3, L.collar === 'd' ? 'd' : 's', { name: 'optic' });
      K.c(xr + 0.4, xr + 1.8, y + 1.4, y + 4.4, 2.3, L.collar === 'd' ? 'd' : 's', { name: 'optic' });
      K.box(xr + 5, y + 2, -1.7, xr + 5.6, y + 5.8, 1.7, 'g', { st: 'glow', name: 'optic' });
      K.at('sight', xr + 3, y + 3.9);
      break;
    }
    case 'crystal':
      K.c(xr, xr + 7, Math.min(y, K.top(xr + 3.5, y)), y + 1.6, 1.8, L.band); K.dia(xr + 1, xr + 6, y + 3.6, 2.3, 'g', { st: 'crystal_glow', name: 'optic' });
      K.dia(xr + 5.4, xr + 7, y + 3.6, 2.9, L.band, { name: 'optic', faces: { px: 'lens' } });
      K.at('sight', xr + 3, y + 3.6);
      break;
    case 'eye':
      // the alien's lens at the back of the body (concept_pistol_alien_00)
      both((q) => { const z = K.side(xr + 1, y - 3.5, 2.8); K.box(xr - 1.6, y - 6, q > 0 ? z - 0.2 : -z - 0.8, xr + 3.4, y - 1, q > 0 ? z + 0.8 : -z + 0.2, 'g', { st: 'lens' }); });
      K.at('sight', xr + 4, y + 1);
      break;
    default: K.at('sight', xr + 2, y + 1.5); break;
  }
}

// the stag's horns the Keepers and the Neonworks stand on their guns: a stepped horn of plate, and a slender one before it
export function horns(K, x, y) {
  const o = { st: 'metal' }, t = Math.min(y, K.top(x + 1, y));
  K.c(x, x + 3.2, t - 0.2, y + 2, 0.7, 'p', o);
  K.c(x - 1.6, x + 1.6, y + 1.4, y + 4.4, 0.7, 'p', o); K.c(x + 1.6, x + 3, y + 2, y + 5.4, 0.7, 'a', o);
  K.c(x - 3.2, x, y + 4, y + 7.4, 0.7, 'a', o); K.c(x - 4.8, x - 1.6, y + 6.4, y + 11, 0.7, 'p', o);
  const x2 = x + 12, t2 = Math.min(y + 2, K.top(x2 + 0.8, y));
  K.c(x2, x2 + 1.6, t2 - 0.2, y + 8.4, 0.5, 'a', o); K.c(x2 - 1.4, x2, t2 - 0.2, y + 4, 0.5, 'p', o);
}

// ------------------------------------------------------------------------------------------------- under the barrel
export function under(K, x0, x1, y, len = 1, o = {}) {
  const L = roles(K), u = K.pt.und || 'none';
  if (x1 - x0 < 11) x0 = x1 - 11;                                                // (a short barrel: as far back as it needs)
  switch (u) {
    case 'foregrip': {
      // an upright handle on a foot, a little raked
      const at = K.bottom(x0 + 5, y), t = { rot: [0, 0, -0.1], piv: [x0 + 5, at, 0], long: 'y' }, w = L.fore === 'w';
      K.c(x0 + 1.6, x0 + 8.4, at - 1.2, at + 0.2, 2.2, 'd');
      K.box(x0 + 3, at - 10, -1.9, x0 + 7, at - 0.8, 1.9, w ? 'w' : 'd', { st: w ? 'grain' : 'grip', ...t });
      K.box(x0 + 2.4, at - 11.8, -2.3, x0 + 7.6, at - 9.8, 2.3, L.cap === 'c' ? 'd' : L.cap, { ...t, long: 'x' });
      K.at('fore', x0 + 5, at - 5); K.fore = 'y';
      break;
    }
    case 'bayonet': {
      // hung from the barrel by a plate, a ringed rod behind it; a long blade two texels deep, the upper tier running on past the
      // lower (concept_rifle_00, concept_rifle_01)
      const px = o.px === undefined ? x1 - 4 : o.px, at = K.bottom(px, y), lo = o.lo === undefined ? Math.min(at, K.lowest(px + 2, px + 18, at)) - 3.4 : o.lo, m = K.f === 'scrap' ? bare(K) : 'b', st = { st: m === 'b' ? 'blade' : 'metal', name: 'blade', long: 'x' };
      K.c(px - 1.9, px + 1.9, lo - 2.3, at + 0.4, 1.5, 'm', { tone: 0.4 });
      if (K.bottom(px - 9, y) > lo + 1.6) { K.dia(px - 12, px + 4, lo + 0.4, 1.5, 'd'); K.dia(px - 7.6, px - 5.4, lo + 0.4, 2.6, 'd'); }
      const l = o.l || 38 * len;
      K.c(px + 1.4, px + 1.6 + l, lo, lo + 2.2, 0.6, m, { ...st, tone: m === 'b' ? -0.5 : 0 }); K.c(px + 1.4, px - 2.2 + l, lo - 2.2, lo + 0.1, 0.55, m, { ...st, tone: m === 'b' ? -1.6 : -0.9 });
      K.at('tip', px + 1.6 + l, lo + 1);
      break;
    }
    case 'blade': {
      // the alien sniper's teal blade (concept_sniper_alien_00), on a strut from the barrel
      const at = K.bottom(x1 - 5, y), lo = Math.min(at, K.lowest(x1 - 4, x1 + 14, at)) - 2.4;
      K.c(x1 - 6.4, x1 - 2.4, lo - 2.2, at + 0.3, 1.3, 'd');
      K.dia(x1 - 15, x1 - 5, lo + 0.4, 1.4, 'd');
      K.c(x1 - 2.4, x1 + 33, lo - 3, lo + 1, 0.55, 'b', { st: 'blade', name: 'blade', long: 'x' });
      K.c(x1 + 33, x1 + 39, lo - 0.8, lo + 1, 0.5, 'b', { st: 'blade', name: 'blade', long: 'x' });
      K.at('tip', x1 + 39, lo);
      break;
    }
    case 'light': {
      const at = K.bottom(x0 + 5, y);
      K.c(x0 + 3, x0 + 7, at - 1.4, at + 0.2, 1.4, 'd'); K.dia(x0 + 1.4, x0 + 9, at - 3.2, 2.5, 'd'); K.dia(x0 + 8.4, x0 + 10.4, at - 3.2, 3.1, L.cap === 'c' ? 'd' : L.cap, { faces: { px: 'lens' } });
      break;
    }
    case 'bipod': {
      // two legs splayed from a block, each on a foot (concept_weapons_scrap_00)
      const at = K.bottom(x1 - 7.5, y), m = L.cap === 'c' || L.cap === 'd' ? 'm' : L.cap;
      K.c(x1 - 10, x1 - 5, at - 2, at + 0.2, 2.6, m);
      both((s) => {
        const t = { rot: [s * 0.32, 0, 0.12], piv: [x1 - 7.5, at - 1, s * 1.6] };
        K.box(x1 - 8.4, at - 14, s > 0 ? 0.9 : -2.5, x1 - 6.6, at - 0.8, s > 0 ? 2.5 : -0.9, m, { ...t, long: 'y' });
        K.box(x1 - 9.2, at - 15.2, s > 0 ? 0.3 : -3.1, x1 - 5.8, at - 13.8, s > 0 ? 3.1 : -0.3, m, t);
      });
      break;
    }
    case 'canister': {
      const at = Math.min(K.bottom(x0 + 4.7, y), K.bottom(x0 + 14.7, y));
      for (const x of [x0 + 4, x0 + 14]) K.c(x, x + 1.4, at - 3, K.bottom(x + 0.7, y) + 0.2, 0.9, 'd');
      K.prism('x', x0 + 2.6, x0 + 16.6, [at - 5.4, 0], 3.5, 'm', { st: 'metal' });
      for (const x of [x0 + 1, x0 + 16.6]) K.prism('x', x, x + 1.7, [at - 5.4, 0], 4.2, L.cap === 'd' ? 'm' : L.cap);
      K.dia(x0 + 18.3, x0 + 20.6, at - 5.4, 2.2, 'd');
      break;
    }
    case 'rail': { const at = K.bottom((x0 + x1) / 2, y); K.c(x0 + 1, x1 - 5, at - 1.4, at + 0.2, 1.9, 'd', { st: 'ribbed' }); break; }
    default: break;
  }
}

// ------------------------------------------------------------------------------------------------- stocks
// from the receiver's back end (x, y its top) rearward; returns the butt's x
export function stock(K, x, y, kind) {
  const L = roles(K), s = K.pt.stk || kind || 'wood', k = K.f === 'hollow' ? 'p' : K.f === 'neon' || K.f === 'relic' || K.f === 'proto' ? 'p' : 'w';
  const plate = (px, a, b, hz = 3.4) => K.c(px - 1.6, px, a, b, hz, 'd');
  switch (s) {
    case 'none':
      // a cap over the receiver's back end, turned on its corner (concept_weapons_scrap_00: they end in a point)
      K.dia(x - 2, x + 0.4, y - 4.6, 4.4, L.frame === 'd' ? 'm' : L.frame);
      K.at('stock', x - 2, y - 4);
      return x - 2;
    case 'wire': {
      // two bent rods to a pad
      K.dia(x - 19, x + 1.6, y - 1.4, 1.2, 'm'); K.dia(x - 14, x + 1.6, y - 8, 1.2, 'm');
      K.box(x - 19, y - 12.6, -0.85, x - 13.2, y - 11, 0.85, 'm', { rot: [0, 0, -0.62], piv: [x - 13.6, y - 8, 0] });
      K.c(x - 21, x - 18.6, y - 13, y + 1, 2, 'd', { st: 'ribbed' }); K.dia(x - 1.4, x + 0.6, y - 1.4, 2, 'd'); K.dia(x - 1.4, x + 0.6, y - 8, 2, 'd');
      K.at('stock', x - 21, y - 5);
      return x - 21;
    }
    case 'skeletal': {
      // a block of a butt held off the receiver by two joints, a dark comb and a ribbed pad on it (concept_rifle_00)
      const m = k === 'p' ? 'p' : K.f === 'meridian' && K.spec.pk !== 'meridian_service' && K.spec.pk !== 'meridian_copper' ? 'p' : 'w', st = { st: m === 'w' ? 'grain' : 'metal' };
      K.wedge(x - 22.4, x - 13.9, [y - 18.6, y - 0.6, 3.1], [y - 17.4, y - 0.6, 3.1], m, st); K.wedge(x - 14, x - 5.6, [y - 17.5, y - 0.6, 3.1], [y - 13.2, y - 0.6, 2.9], m, st);
      K.c(x - 20.6, x - 1, y - 0.9, y + 1.1, 2.2, 'd', { long: 'x' }); K.c(x - 21.4, x - 10.2, y - 7, y + 0.9, 3.6, 'd', { st: 'ribbed', long: 'y' });
      K.c(x - 24, x - 22.2, y - 18.6, y - 0.8, 3.4, 'd');
      for (const q of [y - 3, y - 9.2]) { K.dia(x - 7.2, x - 4.6, q, 2.6, 'm', { tone: 0.6 }); K.dia(x - 4.8, x + 0.4, q, 1.6, 'd'); K.dia(x - 1.6, x + 0.6, q, 2.3, 'm', { tone: 0.6 }); }
      K.at('stock', x - 24, y - 8);
      return x - 24;
    }
    case 'padded': case 'heavy': {
      // a deep straight stock, a pad on its comb, a rubber butt
      const l = s === 'heavy' ? 24 : 21, m = K.f === 'meridian' || k === 'p' ? 'p' : 'w';
      K.wedge(x - l, x + 0.2, [y - 12.6, y + 0.4, 3.1], [y - 7.4, y + 0.4, 2.9], m, { st: m === 'w' ? 'grain' : 'metal', marks: m === 'p' ? [[0.45, 0.35, 8, 3]] : null });
      K.c(x - l + 1, x - l + 11, y - 3, y + 1.8, 3.5, 'd', { st: 'ribbed', long: 'y' });
      K.c(x - l - 2.4, x - l + 0.2, y - 13.4, y + 1.2, 3.4, 'd');
      if (s === 'heavy') emblem(K, x - l + 6, y - 8, 3, 2.1, L.gem);
      K.at('stock', x - l - 2.4, y - 5);
      return x - l - 2.4;
    }
    case 'fold': {
      // folded forward along its side
      K.c(x - 3, x + 0.4, y - 6.4, y - 1.6, 1.8, 'd');
      K.box(x - 3, y - 5.6, -5.6, x - 1, y - 2.4, -1.6, 'd');
      K.box(x - 2, y - 5.2, -6.2, x + 14, y - 3.8, -4.8, 'm', { long: 'x' }); K.box(x + 12.4, y - 9.6, -6.4, x + 14.4, y - 2.2, -4.4, 'd', { st: 'ribbed' });
      K.at('stock', x - 3, y - 3);
      return x - 3;
    }
    case 'chitin': {
      // the alien's swept stock (concept_sniper_alien_00): plates down a sloping neck into a heavy butt, a dark comb on it
      K.wedge(x - 9, x + 0.4, [y - 11, y - 1.6, 3.2], [y - 9.5, y + 1.4, 3.6], 'p', { st: 'chitin' });
      K.wedge(x - 25, x - 9, [y - 18, y - 2, 3.6], [y - 11, y - 1.6, 3.2], 'p', { st: 'chitin' });
      K.c(x - 24.6, x - 11, y - 8.4, y + 0.4, 3.9, 'd', { st: 'ribbed', long: 'y' });
      plate(x - 25, y - 18.6, y - 0.6, 3.8);
      K.at('stock', x - 26.6, y - 8);
      return x - 26.6;
    }
    default: {
      if (K.f === 'meridian' || K.f === 'foundry') {
        // straight: its top level with the receiver, its foot falling away to the butt (concept_rifle_01, concept_tomygun_00)
        const w = { st: 'grain' };
        if (K.spec.pk === 'foundry_blued') {
          // out of a block of wood over the grip, an iron band round its neck
          K.wedge(x - 5.4, x + 0.4, [y - 8, y - 0.6, 3], [y - 8, y + 1.7, 3.4], 'w', w); K.c(x - 8.8, x - 5.2, y - 8.6, y - 0.7, 2.8, 'w', w); K.c(x - 11.4, x - 8.6, y - 9, y - 0.6, 3.1, 'd');
          K.wedge(x - 25.8, x - 11.2, [y - 16.4, y - 0.9, 3.2], [y - 9.9, y - 0.8, 2.9], 'w', w); K.wedge(x - 34.4, x - 25.6, [y - 17.8, y - 1.2, 3.3], [y - 16.5, y - 0.9, 3.2], 'w', w);
          K.c(x - 35.4, x - 34.2, y - 15, y - 2, 3.4, 'd'); K.at('stock', x - 35.4, y - 7);
          return x - 35.4;
        }
        K.wedge(x - 6.6, x + 0.4, [y - 10.4, y - 0.2, 2.8], [y - 8, y - 0.2, 2.7], 'w', w); K.wedge(x - 17, x - 6.4, [y - 18.4, y - 0.2, 3.2], [y - 10.5, y - 0.2, 2.8], 'w', w); K.wedge(x - 25.2, x - 16.8, [y - 20.2, y - 0.4, 3.2], [y - 18.5, y - 0.2, 3.2], 'w', w);
        K.c(x - 27.2, x - 25, y - 19.6, y - 1, 3.5, 'd');
        K.c(x - 25, x - 6.6, y - 9, y + 0.7, 3.7, 'd', { st: 'ribbed', long: 'y' }); emblem(K, x - 19.6, y - 13.7, 3.2, 2.9, L.gem);
        K.at('stock', x - 27.2, y - 8);
        return x - 27.2;
      }
      // dropped: down through a narrow wrist, then up to the comb (concept_shotgun_scrap_00, concept_blunderbust_00)
      K.wedge(x - 9, x + 0.4, [y - 11.4, y - 4.6, 2.5], [y - 8.6, y + 0.2, 2.8], 'w', { st: 'grain' });
      K.wedge(x - 23.6, x - 9, [y - 18, y - 4.8, 3.1], [y - 11.4, y - 4.6, 2.5], 'w', { st: 'grain' });
      K.c(x - 23.2, x - 12, y - 11, y - 3.4, 3.5, K.f === 'oldworld' ? 'm' : 'd', { st: 'ribbed', long: 'y' });
      plate(x - 23.6, y - 18.6, y - 4.2, 3.4);
      if (K.has('inlay') || K.f === 'scrap' || K.r() < 0.4) emblem(K, x - 19.6, y - 14, 3, 2.1, L.gem);
      K.at('stock', x - 25.2, y - 11);
      return x - 25.2;
    }
  }
}

// ------------------------------------------------------------------------------------------------- a maker's extras
// over the receiver x0..x1, its top at ytop, its foot at yb, hz deep to a side
export function extras(K, x0, x1, ytop, yb, hz) {
  const L = roles(K);
  const top = (x) => Math.min(ytop, K.top(x, ytop)), low = (x) => K.bottom(x, yb);
  const near = (x, y = (yb + ytop) / 2) => Math.min(hz, K.side(x, y, hz));             // its near side there
  const sides = (x, ya, xb, y, t, mat, o, zz) => both((s) => { const z = zz === undefined ? near((x + xb) / 2, (ya + y) / 2) : zz; K.box(x, ya, s > 0 ? z - 0.1 : -z - t, xb, y, s > 0 ? z + t : -z + 0.1, mat, o); });
  for (const e of K.pt.x || []) {
    switch (e) {
      case 'horns': case 'crest': horns(K, x0 + 5, ytop); break;
      case 'spikes': for (let x = x0 + 4; x < x1 - 4; x += 6) { const y = top(x + 0.75); K.c(x, x + 1.6, y - 0.1, y + 2.4, 0.7, L.band); } break;
      case 'coils': {
        // copper rings round it (concept_weapons_futuristic_00)
        const h = (ytop - yb) / 2, cy = (ytop + yb) / 2;
        for (let i = 0; i < 3; i++) K.c(x0 + 2 + i * 3.6, x0 + 4 + i * 3.6, cy - h - 0.5, cy + h + 0.5, hz + 0.6, 'c');
        break;
      }
      case 'fins': for (let x = x0 + 6; x < x1 - 6; x += 4) { const z = near(x + 0.7, ytop - 2); both((s) => K.box(x, yb + 1.4, s > 0 ? z - 0.2 : -z - 1.3, x + 1.6, ytop - 1.4, s > 0 ? z + 1.3 : -z + 0.2, 'm')); } break;
      case 'pipes': both((s) => { if (s > 0) { const z = near(x0 + 4, ytop - 2.4); K.dia(x0 + 1.4, x1 + 5, ytop - 2.4, 1.1, 'm', {}, z + 0.7); K.box(x0 + 2, ytop - 3.6, z - 0.2, x0 + 3.8, ytop - 1.2, z + 1.8, 'd'); K.box(x1 - 4, ytop - 3.6, near(x1 - 3, ytop - 2.4) - 0.2, x1 - 2.2, ytop - 1.2, z + 1.8, 'd'); } }); break;
      case 'hose': {
        // out of the side by one coupling, slung under, and back in by another
        const z = -Math.min(hz, K.side(x0 + 2, yb + 3, hz), K.side(x0 + 11, yb + 3, hz));
        for (const x of [x0 + 1, x0 + 10]) { K.box(x - 0.4, yb + 1.6, z - 2, x + 2, yb + 3.8, z, L.band === 'd' ? 'm' : L.band); K.box(x, yb - 2.4, z - 1.7, x + 1.6, yb + 1.6, z - 0.1, 'd', { st: 'wrap', long: 'y' }); }
        K.box(x0 + 1, yb - 3.8, z - 1.7, x0 + 11.6, yb - 2.2, z - 0.1, 'd', { st: 'wrap', long: 'x' });
        break;
      }
      case 'tape': K.c(x1 - 7, x1 - 3, yb - 0.4, ytop + 0.4, hz + 0.4, 'd', { st: 'wrap' }); break;
      case 'gauge': {
        // a steam gauge on a stalk
        const y = top(x0 + 8);
        K.c(x0 + 7, x0 + 9, y - 0.1, y + 1.6, 0.9, 'm'); K.prism('z', -1.6, 1.6, [x0 + 8, y + 3.8], 2.7, L.band === 'd' ? 'm' : L.band);
        K.prism('z', 1.6, 2.1, [x0 + 8, y + 3.8], 1.9, 'a', { faces: { pz: 'screen' } });
        break;
      }
      case 'tank': {
        // a bottle of something along its far side, its valve behind, held by two straps
        const z = -near(x0 + 8, yb + 2) - 2.4, l = Math.min(12, x1 - x0 - 3);
        K.prism('x', x0 + 2.4, x0 + 2.4 + l, [yb + 1, z], 2.5, 's', { st: 'metal' }); K.dia(x0, x0 + 2.6, yb + 1, 1.5, 'm', {}, z);
        for (const x of [x0 + 4, x0 + 1.4 + l * 0.7]) K.box(x, yb - 0.6, z - 2.7, x + 1.6, yb + 2.6, z + 3, 'd');
        break;
      }
      case 'antenna': {
        const y = top(x1 - 2.5);
        K.c(x1 - 3, x1 - 2, y - 0.2, ytop + 9, 0.5, 'a'); K.c(x1 - 4, x1 - 1, ytop + 9, ytop + 10.4, 0.5, 'a'); K.c(x1 - 4, x1 - 3, ytop + 10, ytop + 12.4, 0.5, 'a'); K.c(x1 - 2, x1 - 1, ytop + 10, ytop + 12.4, 0.5, 'a');
        K.c(x1 - 4, x1 - 1, ytop + 12, ytop + 13.4, 0.5, 'a'); K.c(x1 - 3, x1 - 2, ytop + 13, ytop + 18, 0.5, 'a');
        break;
      }
      case 'gem': emblem(K, x0 + 7, (yb + ytop) / 2, near(x0 + 7) - 0.1, 3.4, 'a'); break;
      case 'stripes': sides(x0 + 3, yb + 2, x0 + 5, ytop - 1, 0.4, 'g', { st: 'glow' }); sides(x0 + 6.4, yb + 2, x0 + 8.4, ytop - 1, 0.4, 'g', { st: 'glow' }); break;
      case 'ribs': for (let x = x0 + 3; x < x1 - 3; x += 4) { const y = top(x + 0.7), b = low(x + 0.7); K.c(x, x + 1.5, b - 0.5, y + 0.5, near(x + 0.7) + 0.5, 'd'); } break;
      case 'veins': sides(x0 + 2, yb + 2, x1 - 4, yb + 3, 0.3, 'g', { st: 'glow' }); break;
      case 'spines': for (let x = x0 + 3; x < x1 - 2; x += 5) { const y = top(x + 0.7); K.c(x, x + 1.4, y - 0.4, y + 2.5 + ((x % 3) + 3) % 3, 0.5, 'a', { rot: [0, 0, 0.4], piv: [x, y, 0] }); } break;
      case 'bands': for (let x = x0 + 6; x < x1 - 1; x += 13) K.c(x, x + 1.8, yb - 0.4, ytop + 0.4, hz + 0.4, L.band === 'd' ? 'a' : L.band); break;
      case 'plates': sides(x0 + 3, yb + 1.4, x0 + 10, Math.min(ytop, K.top(x0 + 7, ytop)) - 1.4, 0.7, 'd', { rivets: true }); break;
      case 'teeth': for (let x = x1 - 10; x < x1; x += 3) { const y = low(x + 0.7); K.c(x, x + 1.4, y - 1.8, y + 0.1, 0.7, L.band); } break;
      case 'chain': {
        // a chain slung from two rings on its side: links flat and edge-on by turns, hanging in a curve
        const n = 9, xa = x0 + 1, w = 1.5, sag = (t) => yb + 1.6 - 4.6 * 4 * t * (1 - t);
        const z = Math.min(hz, K.side(xa + 0.5, yb + 2, hz), K.side(xa + n * w - 1, yb + 2, hz));
        for (const x of [xa - 0.4, xa + (n - 1) * w - 0.2]) K.box(x, yb + 0.8, z, x + 1.8, yb + 2.8, z + 0.9, 'd');
        for (let i = 0; i < n; i++) {
          const a = sag(i / n), b = sag((i + 1) / n), flat = i % 2 === 0;
          K.box(xa + i * w, Math.min(a, b) - 0.45, z + (flat ? 0.35 : 0.05), xa + (i + 1) * w + 0.2, Math.max(a, b) + 0.45, z + (flat ? 0.75 : 1.05), 'm');
        }
        break;
      }
      case 'vents': sides(x0 + 4, yb + 2, x0 + 14, ytop - 2, 0.3, 'd', { st: 'vent', long: 'x' }); break;
      case 'panel': sides(x0 + 3, yb + 2, Math.min(x1 - 5, x0 + 16), ytop - 2, 0.4, 's'); break;
      case 'laser': { const y = low(x1 - 7); K.dia(x1 - 11, x1 - 3.6, y - 1.7, 1.9, 'd'); K.dia(x1 - 3.8, x1 - 3, y - 1.7, 1.1, 'g', { st: 'glow' }); K.c(x1 - 9, x1 - 5.6, y - 1, y + 0.2, 1, 'd'); break; }
      case 'sling': { const z = near(x0 + 1, yb + 1); both((s) => { if (s > 0) { K.box(x0 - 1.4, yb - 1, z - 0.2, x0 + 1.4, yb + 1.4, z + 0.8, 'd'); K.box(x0 - 1.6, yb - 7, z, x0 + 0.4, yb - 0.6, z + 0.5, 'd', { st: 'wrap' }); } }); break; }
      case 'ramrod': { const y = low(x1 - 2); K.c(x0 + 10, x1, y - 1.1, y + 0.1, 0.55, 'm'); break; }
      default: break;                    // (painted on: rivets, engraving, inlay; or built in: hammer, light, buttons, screen)
    }
  }
}
