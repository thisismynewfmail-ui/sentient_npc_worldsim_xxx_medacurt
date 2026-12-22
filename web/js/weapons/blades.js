// What is swung, thrust and cracked: knives, swords, machetes, axes, spears, clubs, maces, batons, whips - and the prod.  Built
// as weapon_concept_images/ builds them (concept_spear_scrap_00, the blades slung under its rifles): bars on their edge for
// handles and poles, ringed and capped; heads and blades as flat plates drawn texel by texel, two tiers of steel, the upper one
// lighter and running on past the lower to the point.
// The fist is at the origin, the business end toward +X, the edge below (-Y): it leads when the blow comes down.
//
// What sort of its kind a weapon is - a Bat or a Plank, a Sabre or a Katana, a Hammer or a Morning Star - is what its maker calls
// it (spec.nn: sentient/items/weapongen.py), so a thing looks like its name.
import { roles, both, emblem, bare } from './fittings.js';

export const BLADES = {};

const T = 1.6;                                      // a texel, in the models' units
const BORE = { faces: { px: 'bore' } };

// which of its kind it is: by the last word of its name, else by its parts (a legend, a named one)
function sort(K, names, list) {
  const n = String(K.spec.nn || K.spec.nm || '').toLowerCase();
  for (const [w, k] of names) if (n.endsWith(w)) return k;
  return list[(K.pt.hd || 0) % list.length];
}

// a flat piece drawn texel by texel, its top left at (x, y): each letter a kind of metal (key: letter -> [ramp, tone, style,
// half-thickness]), '.' nothing; o.t: how big a texel.  Runs alike on neighbouring rows are one box
export function flat(K, x, y, lines, hz, key, { t = T, off, ...o } = {}) {
  // (off: all of it moved, once it is turned: [up, toward the side the art shows])
  let zc = 0;
  if (off && o.rot) { const a = o.rot[0], u = off[0] * Math.cos(a) + off[1] * Math.sin(a), v = -off[0] * Math.sin(a) + off[1] * Math.cos(a); y += u; zc = v; }
  const runs = [];
  let open = new Map();
  lines.forEach((ln, r) => {
    const now = new Map();
    for (let i = 0; i < ln.length;) {
      const c = ln[i];
      let j = i;
      while (j < ln.length && ln[j] === c) j++;
      if (c !== '.' && c !== ' ') {
        const id = c + i + ':' + j;
        let b = open.get(id);
        if (b) b.r1 = r + 1; else runs.push(b = { c, i, j, r0: r, r1: r + 1 });
        now.set(id, b);
      }
      i = j;
    }
    open = now;
  });
  for (const b of runs) {
    const [mat, tone, st, h] = key[b.c] || key.a, z = h || hz;
    K.box(x + b.i * t, y - b.r1 * t, zc - z, x + b.j * t, y - b.r0 * t, zc + z, mat, { st: st || 'metal', tone: tone || 0, name: 'blade', long: 'x', den: 1 / t, ...o });
  }
}
const rep = (c, n) => c.repeat(Math.max(0, Math.round(n)));
// a scrapper's edge, or an old one's: texels gone from its last row
const chipped = (K, ln, p) => [...ln].map((c, i) => (c !== '.' && i > 0 && K.r() < p ? '.' : c)).join('');

// the metals a maker's blade is drawn in: a its back (lit), b its cheek, e its edge, f the groove down it, p the maker's own metal
function steels(K) {
  const f = K.f, m = f === 'scrap' ? bare(K) : f === 'neon' || f === 'relic' ? 's' : 'b';
  const own = f === 'scrap' ? (roles(K).cap === 'p' ? 'p' : K.spec.pk === 'scrap_rust' ? 's' : 'm') : f === 'oldworld' ? 'a' : 'p';
  return { a: [m, 0.7], b: [m, -0.7], c: [m, -1.6], e: f === 'neon' || f === 'hollow' ? ['g', 0, 'glow'] : [m, 1.3], f: ['d', 0.4, 'metal', 0.42], p: [own, 0.2, 'metal', 0.95], d: ['d', 0.6], o: ['d', 0, 'hole'] };
}

// what is in the fist, from x0 to x1: wound pipe, ringed wood, ribbed rubber, banded gold, plates - by its maker
function haft(K, x0, x1, r = 2.3, o = {}) {
  const L = roles(K), f = K.f, v = K.pt.hl || 0, own = L.cap === 'd' ? 'm' : L.cap;
  const ring = (x, w = 1.7, k = 0.6, m = own) => K.dia(x, x + w, 0, r + k, m);
  K.at('grip', 0, 0, 0);
  if (f === 'scrap') {
    if (v === 1) { K.dia(x0, x1, 0, r, 'w', { st: 'grain' }); ring(x0 + 1, 1.7, 0.5, 'd'); } else { K.dia(x0, x1, 0, r - 0.3, 'm'); K.dia(x0 + 1.8, x1 - 1.6, 0, r + 0.25, 'd', { st: 'wrap' }); }
    if (v === 2) K.dia(x0 - 0.4, x0 + 2, 0, r + 0.7, L.frame);
  } else if (f === 'foundry') { K.dia(x0, x1, 0, r, 'w', { st: 'grain' }); ring(x0, 2.2, 0.8, 'p'); ring(x1 - 2.2, 2.2, 0.7, 'p'); if (v) ring((x0 + x1) / 2 - 0.8, 1.6, 0.3, 'p'); } else if (f === 'meridian') { K.dia(x0, x1, 0, r + 0.1, 'd', { st: 'grip' }); ring(x0 - 0.4, 2, 0.5, 'm'); if (v) ring(x1 - 1.8, 1.8, 0.5, 'm'); } else if (f === 'neon') {
    K.dia(x0, x1, 0, r, 'd', { st: 'wrap' }); ring(x0 - 0.6, 2.6, 0.7, 'p'); ring(x0 + 2, 1.2, 0.4, 'a'); if (v !== 1) ring(x1 - 1.4, 1.4, 0.5, 's');
  } else if (f === 'relic') {
    K.dia(x0, x1, 0, r - 0.2, 'p'); for (let x = x0 + 2.4; x < x1 - 2; x += 4.2) ring(x, 1.7, 0.35, v === 1 ? 'd' : 's');
  } else if (f === 'hollow') {
    K.dia(x0, x1, 0, r, 'p', { st: 'chitin' }); for (let x = x0 + 1.6; x < x1 - 1.6; x += 4) ring(x, 1.6, 0.7, 'd');
  } else if (f === 'proto') { K.dia(x0, x1, 0, r + 0.1, 's', { st: 'grain' }); ring(x0 - 0.6, 2.4, 0.7, 'p'); ring(x1 - 1.8, 1.8, 0.7, 'p'); } else {
    // the old makers': walnut, or leather wound on it, or bone
    if (v === 1) K.dia(x0, x1, 0, r + 0.1, 'd', { st: 'wrap' }); else K.dia(x0, x1, 0, r, v === 2 && !o.wood ? 'l' : 'w', { st: v === 2 && !o.wood ? 'metal' : 'grain' });
    ring(x0 - 0.4, 2, 0.7, 'a'); ring(x1 - 1.6, 1.6, 0.4, 'a');
  }
}

// ------------------------------------------------------------------------------------------------- knives
BLADES.knife = (K) => {
  const kind = sort(K, [['dagger', 'dagger'], ['dirk', 'dagger'], ['shank', 'shank'], ['knife', 'clip']], ['clip', 'dagger', 'shank', 'clip']);
  const L = roles(K), S = steels(K), f = K.f, own = S.p[0], n = 12 + (K.pt.hd || 0);
  haft(K, -9.6, 7.4, 2.1);
  // the guard
  if (f === 'relic') { K.c(7, 9.4, -2.6, 2.6, 1.9, 'p'); K.c(8, 10.2, 2.2, 5.2, 1.2, 'p'); K.c(8, 10.2, -5.2, -2.2, 1.2, 'p'); K.c(9.4, 11.4, 4.8, 6.8, 1, 'a'); K.c(9.4, 11.4, -6.8, -4.8, 1, 'a'); emblem(K, 8.2, 0, 1.8, 1.7, 'g', 'crystal_glow', 0.6); K.dia(-12.4, -9.2, 0, 2.9, 'a', { st: 'crystal' }); } else if (f === 'foundry') {
    // a trench knife: a bow of copper round the knuckles, studded
    K.c(6.8, 9.2, -8.6, 3.4, 1.6, 'p'); K.c(-10.6, 8.8, -9.4, -7.4, 1.4, 'p', { long: 'x' }); K.c(-12, -9.4, -9.4, 2.6, 1.6, 'p');
    for (const x of [-8.6, -3.8, 1, 5.8]) K.c(x, x + 1.8, -11.6, -9.2, 0.9, 'm');
  } else if (f === 'neon') { K.c(7, 9, -3.4, 3.4, 1.8, 'p'); K.dia(8.6, 10, 0, 2.8, 'a'); } else if (f === 'scrap') { K.c(6.6, 9.4, -2.8, 2.8, 1.5, L.frame); K.c(8, 9.6, -4.2, -2.6, 1, L.frame); } else {
    K.c(7, 9.4, f === 'oldworld' ? -5.2 : -3.6, 3.6, 1.5, f === 'oldworld' ? 'a' : 'm'); if (f === 'oldworld') K.c(6.6, 9.8, -6.6, -4.8, 1.9, 'a');
  }
  const x = 9.2;
  if (kind === 'dagger' || f === 'relic') {
    const c = f === 'relic' ? 'p' : 'f';
    if (f === 'relic') flat(K, x, 2.5 * T, ['..' + rep('a', n * 0.45), '.' + rep('a', n * 0.8), rep(c, n - 1) + 'aa', '.' + rep('b', n * 0.8), '..' + rep('b', n * 0.45)], 0.6, S);
    else flat(K, x, 1.5 * T, [rep('a', n - 3), rep(c, n - 4) + rep('a', 5), rep('b', n - 3)], 0.6, S);
  } else if (kind === 'shank') {
    // a shard of something, ground to a point
    flat(K, x, 1.6 * T, [chipped(K, rep('a', n - 5), 0.12), rep('b', 4) + rep('a', 3) + rep('b', n - 9), chipped(K, '.' + rep('b', n - 1), 0.28), '....' + rep('e', 2) + '..' + rep('e', n - 7)], 0.55, S);
  } else {
    // a clipped back, the belly swept up to the point; teeth cut in the back of a soldier's
    const teeth = f === 'meridian' ? [...rep('a', n - 5)].map((c, i) => (i > 1 && i < n - 7 && i % 2 ? '.' : c)).join('') : rep('a', n - 5);
    flat(K, x, 1.7 * T, f === 'neon' ? [rep('a', n - 1), rep('b', n), rep('e', n + 1)] : [teeth, rep('b', n + 1), '.' + rep('b', n - 2), '..' + rep('e', n - 5)], 0.55, S);
  }
  if (f === 'scrap' && own !== 'm') for (const q of [11, 15.4]) K.c(q, q + 1.6, -0.6, 1.2, 0.95, own);
  K.at('tip', x + (n + 1) * T, 0);
};

// ------------------------------------------------------------------------------------------------- swords
// a blade that curves up as it goes: lengths of it, each turned a little further; rows(i, last) draws one
function sweep(K, x, y, parts, l, turn, rows, S, hz = 0.6) {
  let px = x, py = y, a = 0;
  for (let i = 0; i < parts; i++) {
    flat(K, px, py, rows(i, i === parts - 1), hz, S, { rot: [0, 0, a], piv: [px, py - T, 0] });
    const nx = px + Math.cos(a) * l * T, ny = py + Math.sin(a) * l * T;
    px = nx; py = ny; a += turn;
  }
  return [px, py];
}

BLADES.sword = (K) => {
  const f = K.f, S = steels(K), hd = K.pt.hd || 0, gd = K.pt.gd || 0;
  const kind = f === 'neon' ? 'katana' : f === 'relic' ? 'keeper' : sort(K, [['sabre', 'sabre'], ['cutlass', 'cutlass'], ['longsword', 'long'], ['sword', 'long'], ['blade', 'broad']], ['long', 'sabre', 'broad', 'cutlass']);
  if (kind === 'katana') {
    haft(K, -17, 8.6, 2.1);
    // a square guard on its corner, a collar of steel; the back dark, the edge a line of light
    K.dia(8.4, 10.4, 0, 6.2, 'a'); K.dia(10, 11, 0, 4.4, 'd'); K.c(10.6, 14, -2.4, 2.4, 1.1, 's');
    const l = 9 + (hd > 1 ? 1 : 0);
    const [x, y] = sweep(K, 13.6, T * 1.5, 4, l, 0.045, (i, last) => (last ? [rep('b', l - 2), rep('a', l), rep('e', l + 1)] : [rep('b', l), rep('a', l), rep('e', l)]), S, 0.62);
    K.at('tip', x, y);
    if (gd) { K.c(-6, -4.6, -4.8, -1.6, 0.8, 'g', { st: 'glow' }); }
    return;
  }
  if (kind === 'keeper') {
    // the Keepers': a gold hilt that turns up like horns, a heart of light, a broad blade with gold let into it
    haft(K, -14, 8, 2.3); K.dia(-18, -13.6, 0, 3.6, 'a', { st: 'crystal' }); K.dia(-14.4, -13, 0, 3, 's');
    K.c(7.6, 11.6, -3.4, 3.4, 2.6, 'p');
    both((s) => { for (const [x0, x1, a, b, m] of [[8.6, 12, 3, 7.2, 'p'], [10.4, 13.6, 6.6, 9.8, 'p'], [12.6, 15.4, 9.2, 12, 'a']]) K.c(x0, x1, Math.min(s * a, s * b), Math.max(s * a, s * b), 1.5, m); });
    emblem(K, 9.6, 0, 2.5, 2.6, 'g', 'crystal_glow', 0.7);
    const n = 32 + hd * 2;
    flat(K, 11.4, 2.5 * T, [rep('a', n - 5), rep('a', n - 2), rep('p', n - 8) + rep('a', 9), rep('b', n - 2), rep('b', n - 5)], 0.7, S);
    K.at('tip', 11.4 + (n + 1) * T, 0);
    return;
  }
  const brass = f === 'oldworld' ? 'a' : 'm';
  haft(K, -13.4, 8, 2.2);
  K.dia(-17, -13.2, 0, 3.4, brass);
  if (kind === 'sabre' || kind === 'cutlass') {
    // the bow round the knuckles, from the guard back to the pommel, in steps
    K.c(7.4, 10.4, -7.4, 3.8, 1.8, brass); for (const [x0, x1, a, b] of [[4.4, 9, -9.4, -7], [-10.4, 5, -10.4, -8.6], [-14.4, -9.6, -9.4, -7.4], [-16, -13.4, -8, -2]]) K.c(x0, x1, a, b, kind === 'cutlass' ? 2.6 : 1.1, brass);
    const l = kind === 'cutlass' ? 6 : 8, w = kind === 'cutlass' ? 1 : 0;
    const [x, y] = sweep(K, 10, T * (1.4 + w * 0.4), 4, l, kind === 'cutlass' ? 0.05 : 0.075, (i, last) => {
      const R = last ? [rep('a', l - 3), rep('b', l), rep('b', l + 1)] : [rep('a', l), rep(i < 3 && hd % 2 ? 'f' : 'b', l), rep('b', l)];
      if (w && i > 0) R.push(last ? rep('c', l - 1) : rep('c', l));
      return R;
    }, S);
    K.at('tip', x, y - T);
    return;
  }
  // a straight cross, its ends squared (or turned toward the point), and a straight blade: grooved, or broad
  K.c(7.6, 10.4, -8.4, 8.4, 1.7, brass); both((s) => K.c(gd === 1 ? 9 : 7.2, gd === 1 ? 13 : 10.8, Math.min(s * 7.8, s * 10.8), Math.max(s * 7.8, s * 10.8), 2.1, brass));
  if (gd === 2) emblem(K, 9, 0, 1.6, 2.4, 'a', 'crystal', 0.6);
  const n = (kind === 'broad' ? 28 : 33) + hd;
  if (kind === 'broad') flat(K, 10, 2 * T, [rep('a', n - 4), rep('a', 3) + rep('f', n - 12) + rep('a', 7), rep('b', n - 1), rep('c', n - 5)], 0.65, S);
  else flat(K, 10, 1.5 * T, [rep('a', n - 3), rep('f', n - 10) + rep('a', 10), rep('b', n - 3)], 0.65, S);
  K.at('tip', 10 + n * T, 0);
};

// ------------------------------------------------------------------------------------------------- machetes
BLADES.machete = (K) => {
  const S = steels(K), L = roles(K), f = K.f, hd = K.pt.hd || 0;
  const kind = sort(K, [['cleaver', 'cleaver'], ['hacker', 'hook'], ['machete', 'broad']], ['broad', 'hook', 'cleaver', 'broad']);
  haft(K, -11, 8, 2.3);
  K.c(-13, -10.4, -4.4, 2.4, 1.7, f === 'scrap' ? 'd' : 'm');                    // (a hook at its foot, to keep it in the fist)
  K.c(7.4, 10, -2.9, 2.9, 1.4, f === 'scrap' ? L.frame : 'm');
  const p = f === 'scrap' ? 0.2 : 0;
  let n;
  if (kind === 'cleaver') {
    n = 19;
    flat(K, 9.6, 2 * T, [rep('a', n), rep('b', 2) + rep('a', n - 6) + 'oo' + 'aa', rep('b', n), '.' + rep('b', n - 1), '.' + chipped(K, rep('c', n - 1), p), '..' + chipped(K, rep('e', n - 2), p * 1.4)], 0.65, S);
  } else if (kind === 'hook') {
    n = 25;
    flat(K, 9.6, 1.6 * T, [rep('a', n - 4), rep('b', n - 1), '..' + rep('b', n - 2), rep('.', n - 9) + rep('b', 9), rep('.', n - 6) + rep('c', 6), rep('.', n - 3) + rep('e', 2)], 0.6, S);
  } else {
    n = 26 + (hd & 1);
    flat(K, 9.6, 1.8 * T, [rep('a', n - 4), rep('b', 3) + rep('a', n - 5), '.' + rep('b', n - 1), '......' + chipped(K, rep('b', n - 7), p * 0.5), '..........' + chipped(K, rep('e', n - 13), p)], 0.6, S);
  }
  if (f === 'scrap') {
    // teeth along its back, a strap bolted over the break
    for (let i = 3; i < n - 7; i += 3) K.c(9.6 + i * T, 9.6 + (i + 1) * T, 1.8 * T - 0.4, 2.8 * T, 0.5, S.b[0], { tone: -0.4, name: 'blade' });
    K.c(18, 23.4, -2.6, 2.4, 1, S.p[0]); for (const q of [19, 21.6]) K.c(q, q + 1.2, -0.4, 0.9, 1.3, 'd');
  }
  K.at('tip', 9.6 + n * T, 0);
};

// ------------------------------------------------------------------------------------------------- axes (both hands: grip and fore)
BLADES.axe = (K) => {
  const S = steels(K), L = roles(K), f = K.f, scrap = f === 'scrap';
  const kind = sort(K, [['war axe', 'war'], ['hatchet', 'hatchet'], ['axe', 'axe']], ['axe', 'war', 'hatchet', 'axe']);
  const x1 = kind === 'hatchet' ? 30 : 42, hx = x1 - 11.6;
  // a stick, or a length of pipe; wound where the hands go
  if (scrap && K.pt.hl !== 1) K.dia(-14, x1, 0, 2.1, 'm'); else K.dia(-14, x1, 0, 2.3, 'w', { st: 'grain' });
  K.dia(-15.4, -12.8, 0, 3, scrap ? L.frame : 'a'); K.dia(-6, 6, 0, 2.7, 'd', { st: 'wrap' }); if (kind !== 'hatchet') K.dia(14, 21, 0, 2.7, 'd', { st: 'wrap' });
  K.at('grip', 0, 0, 0); K.at('fore', kind === 'hatchet' ? 12 : 17.5, 0, 0); K.at('foreFP', -12.5, 0, 0);
  const M = { ...S, m: [scrap ? S.p[0] : 'm', 0.3, 'metal', 2], h: [scrap ? S.p[0] : 'm', -0.6, 'metal', 1.3], k: ['d', 0.5, 'metal', 2.6] };
  if (kind === 'war') {
    // a bearded bit below, a spike behind
    flat(K, hx - 1.6, 7.6 * T, ['....h...', '...hh...', '...hh...', '..hhhh..', '..mmmm..', '..mmmm..', '.kkkkkk.', '..mmmm..', '..mmmm..', '..aaaaa.', '.aaaaaa.', '.bbbbbbb', 'bbbbbbbb', scrap ? chipped(K, 'cccccccc', 0.25) : 'cccccccc', '.eeeeeee'], 0.7, M);
  } else if (kind === 'hatchet') flat(K, hx, 4.4 * T, ['..mmmm.', '..mmmm.', '.kkkkkk', '..mmmm.', '..mmmm.', '..aaaaa', '.aaaaaa', '.bbbbbb', scrap ? chipped(K, 'ccccccc', 0.25) : 'ccccccc', '.eeeeee'], 0.7, M);
  else flat(K, hx - 1.6, 5.4 * T, ['..mmmm..', '..mmmm..', '..mmmm..', '.kkkkkk.', '..mmmm..', '..mmmm..', '..aaaaa.', '..aaaaa.', '.bbbbbbb', '.bbbbbbb', scrap ? chipped(K, 'cccccccc', 0.25) : 'cccccccc', '.eeeeeee'], 0.7, M);
  if (scrap) { K.c(hx + 0.6, hx + 2.2, -4.4, 4.4, 2.6, 'd', { st: 'wrap' }); K.c(hx + 6.6, hx + 8.2, -4.4, 4.4, 2.6, 'd', { st: 'wrap' }); }
  K.dia(x1 - 1.4, x1 + 1, 0, 2.9, scrap ? 'd' : 'm');
  K.at('tip', hx + 5, -8.6 * T);
};

// ------------------------------------------------------------------------------------------------- spears (both hands)
BLADES.spear = (K) => {
  const f = K.f, S = steels(K), hd = K.pt.hd || 0;
  K.at('grip', 0, 0, 0); K.at('fore', 22, 0, 0);
  if (f === 'scrap') {
    // concept_spear_scrap_00: a bar on its edge in lengths of different iron, rust at every joint, a dark sleeve where it is held; a capped
    // block for a butt; a head like a boot, a square nose bored through it; and stood off that on stubs, one straight up, two down
    // and out, three sheets of torn plate that run on past the nose, stepping in to a point
    const R = roles(K), rust = R.cap === 'p' ? 'p' : K.spec.pk === 'scrap_rust' ? 's' : 'w', t = 2.07, st = K.spec.pk === 'scrap_rust' || K.spec.pk === 'scrap_bare' ? 'b' : bare(K);
    K.den = 1 / t;
    const ring = (x0, x1, r) => K.dia(x0, x1, 0, r, rust, { tone: rust === 'w' ? 0.8 : -0.6 }), bar = (x0, x1, r) => K.dia(x0, x1, 0, r, 'l', { tone: -1.9, even: 0.3, calm: 1.3 });
    K.c(-61.5, -40.8, 1, 6.4, 4, 'p', { long: 'x', tone: -1.4 }); K.c(-60.8, -41.4, 6.2, 6.8, 3.2, 'p', { long: 'x', tone: 0.6 }); K.c(-56.8, -41.8, -6.6, 1.1, 3, 'p', { long: 'x', tone: -1, marks: [[0.2, 0.5, 2.1, 2.1], [0.75, 0.5, 2.1, 2.1]] });
    ring(-41.9, -37.7, 4.3); bar(-37.8, -17.6, 4.2); ring(-17.8, -14.2, 4.5); bar(-14.4, -11.6, 4);
    K.dia(-11.8, 12.2, 0, 5.55, 'p', { tone: -0.8 }); ring(11.9, 15.2, 4); bar(15, 31.8, 4); ring(31.6, 33.8, 4.2); bar(33.6, 37.6, 3.8);
    // the head
    K.c(37.3, 59.4, 1.5, 6.9, 4.4, 'p', { long: 'x', tone: 0.2 }); K.c(38.2, 58.6, 6.7, 7.1, 4, R.cap === 'p' ? 'p' : 'l', { long: 'x', tone: -2.2 }); K.c(38.4, 58.2, -6.5, -1.4, 4.3, 'p', { long: 'x', tone: -1 });
    K.dia(37.2, 59.6, 0, 5.6, 'p', { tone: 0.6 }); K.dia(59.4, 60.8, 0, 4.4, 'd'); K.dia(60.6, 62, 0, 5.3, 'p', { tone: 0.8, den: 0.41, ...BORE });
    // the sheets: a letter for how light it is - darker behind, palest at the tips, a brown stain here and there
    const key = { a: [st, 0.8], b: [st, 0], c: [st, -1], r: ['l', -1.2] };
    [[0, 0, 0, 0], [0.75, -1.2, -1.5, -2], [-0.75, -1.2, -1.9, 0.6]].forEach(([turn, dx, dy, dz]) => {
      const row = (...runs) => { let q = ''; for (const [i, j] of runs) { q += rep('.', i - q.length); for (let n = i; n < j; n++) { const u = n / 23 + (K.r() - 0.5) * 0.16; q += n > i && K.r() < 0.5 ? q[n - 1] : K.r() < 0.05 ? 'r' : u < 0.34 ? 'c' : u < 0.7 ? 'b' : 'a'; } } return q; };
      flat(K, 42.8 + dx, 14.45, [row([2, 11]), row([0, 16]), row([0, 18]), row([0, 2], [4, 5], [7, 20]), row([7, 10], [15, 23])], 0.24, key, { t, off: [dy, dz], rot: [turn * Math.PI, 0, 0], piv: [60, 0, 0] });
    });
    K.at('tip', 90, 5);
    K.at('fore', 24, 0, 0);
    return;
  }
  if (f === 'relic') {
    // gold and steel by turns; wings of gold swept back from the socket, a long leaf of two tiers, a heart of light
    K.dia(-40, 42, 0, 2.5, 'p'); for (const x of [-34, -20, 12, 30]) { K.dia(x, x + 2, 0, 3.3, 's'); K.dia(x + 3, x + 4.6, 0, 2.9, 'a'); }
    K.dia(-7, 7, 0, 2.9, 'd', { st: 'wrap' }); K.dia(-45, -39.6, 0, 3.4, 's'); K.dia(-48, -44.6, 0, 2.2, 'a', { st: 'crystal' });
    K.dia(40, 50, 0, 4.2, 'p'); K.c(42, 47, -4.8, 4.8, 2.6, 's'); emblem(K, 45, 0, 2.6, 2.8, 'g', 'crystal_glow', 0.8);
    both((s) => { for (const [x0, x1, a, b, m] of [[44, 48, 4.4, 8, 'p'], [41.6, 45, 7.4, 10.6, 'p'], [38.6, 42.4, 10, 12.6, 'a']]) K.c(x0, x1, Math.min(s * a, s * b), Math.max(s * a, s * b), 1.1, m); });
    const n = 23 + hd;
    flat(K, 49.6, 2.5 * T, ['.' + rep('a', n - 11), rep('a', n - 5), rep('p', n - 9) + rep('a', 9), rep('b', n - 5), '.' + rep('b', n - 11)], 0.75, S);
    K.at('tip', 49.6 + n * T, 0);
    return;
  }
  if (f === 'hollow') {
    K.dia(-40, 40, 0, 2.5, 'p', { st: 'chitin' }); for (let x = -36; x < 38; x += 9) K.dia(x, x + 2.2, 0, 3.4, 'd');
    K.dia(-46, -39.6, 0, 3.2, 'd'); K.dia(38, 48, 0, 4.6, 'p', { st: 'chitin' }); K.dia(46.6, 48.8, 0, 5.2, 'a');
    // barbs, and a blade of grown glass
    both((s) => { K.box(36, s > 0 ? 3.4 : -6, -0.8, 48, s > 0 ? 6 : -3.4, 0.8, 'p', { st: 'chitin', name: 'blade', rot: [0, 0, s * -0.45], piv: [47, s * 4, 0] }); });
    flat(K, 48.4, 2.5 * T, ['..' + rep('b', 9), rep('b', 15), rep('e', 14) + rep('b', 8), rep('b', 15), '..' + rep('b', 9)], 0.8, { b: ['b', 0], e: ['g', 0, 'glow', 1.05] });
    K.at('tip', 48.4 + 22 * T, 0);
    return;
  }
  // the old world's: ash, a wound grip, an iron shoe; the head by its name
  const kind = sort(K, [['pike', 'pike'], ['lance', 'lance'], ['glaive', 'glaive'], ['spear', 'leaf']], ['leaf', 'glaive', 'pike', 'winged']);
  K.dia(-42, 46, 0, 2.4, 'w', { st: 'grain' }); K.dia(-7, 7, 0, 2.9, 'd', { st: 'wrap' }); K.dia(17, 27, 0, 2.9, 'd', { st: 'wrap' });
  K.dia(-46.4, -41, 0, 3, 'm'); for (const x of [-26, 12.6, 34]) K.dia(x, x + 1.8, 0, 3, 'a');
  K.dia(38, 47, 0, 3.2, 'm'); both((s) => K.box(26, s > 0 ? 1.7 : -2.7, -0.8, 39, s > 0 ? 2.7 : -1.7, 0.8, 'm'));       // the socket, and its straps down the wood
  if (kind === 'glaive') { const [x, y] = sweep(K, 46, 1.5 * T, 3, 7, 0.08, (i, last) => (last ? [rep('a', 4), rep('b', 7), rep('b', 8)] : i ? [rep('a', 7), rep('b', 7), rep('b', 7), rep('c', 7)] : [rep('a', 7), rep('b', 7), '.' + rep('b', 6)]), S, 0.65); K.at('tip', x, y - T); } else if (kind === 'pike') { flat(K, 46, 1.5 * T, ['..' + rep('a', 9), rep('a', 20) + 'bb', '..' + rep('b', 9)], 0.75, S); K.at('tip', 46 + 22 * T, 0); } else {
    if (kind === 'winged' || kind === 'lance') both((s) => { K.c(42, 45, Math.min(s * 2.4, s * 8.4), Math.max(s * 2.4, s * 8.4), 0.9, 'm'); K.c(43.6, 47.4, Math.min(s * 7.4, s * 9.4), Math.max(s * 7.4, s * 9.4), 0.9, 'm'); });
    flat(K, 46, 2.5 * T, ['..' + rep('a', 7), '.' + rep('a', 12), rep('f', 12) + rep('a', 6), '.' + rep('b', 12), '..' + rep('b', 7)], 0.7, S); K.at('tip', 46 + 18 * T, 0);
  }
};

// ------------------------------------------------------------------------------------------------- clubs
BLADES.club = (K) => {
  const f = K.f, L = roles(K), scrap = f === 'scrap', own = scrap ? L.frame : f === 'foundry' ? 'p' : 'a';
  const kind = sort(K, [['plank', 'plank'], ['bat', 'bat'], ['pipe', 'pipe'], ['rebar', 'rebar'], ['cudgel', 'cudgel'], ['club', 'cudgel']], ['bat', 'cudgel', 'plank', 'pipe']);
  K.at('grip', 0, 0, 0);
  if (kind === 'pipe') {
    // a length of iron pipe, an elbow and its nut still on the end
    K.prism('x', -12, 40, [0, 0], 2, 'm', { st: 'metal', rust: true }); K.prism('x', -8, 7, [0, 0], 2.4, 'd', { st: 'wrap' }); K.prism('x', -13.6, -11, [0, 0], 2.9, own);
    K.prism('x', 27, 29.4, [0, 0], 2.8, own); K.prism('x', 36, 41, [0, 0], 3.4, own); K.prism('y', -8.4, 3.2, [43.4, 0], 3, 'l', { st: 'metal' }); K.prism('y', -10.4, -7.6, [43.4, 0], 3.8, own);
    K.at('tip', 45, -4);
    return;
  }
  if (kind === 'rebar') {
    // a bar out of a broken wall, the wall still on it
    K.dia(-12, 34, 0, 1.6, 'm', { rust: true }); for (let x = 10; x < 30; x += 4) K.dia(x, x + 1.4, 0, 2.1, 'm', { rust: true }); K.dia(-9, 7, 0, 2.3, 'd', { st: 'wrap' });
    K.c(29, 42, -4.6, 4, 4.2, 'l'); K.c(31, 44.4, -3, 5.6, 3, 'l', { tone: 0.6 }); K.c(38, 46, -5.4, 2, 2.6, 'l', { tone: -0.6 }); K.dia(43, 50, 2.6, 1.2, 'm', { rust: true }, 1.6);
    K.at('tip', 46, 0);
    return;
  }
  if (kind === 'plank') {
    // a board off a fence, split at the end, nails through it
    K.c(-12, 8, -2.4, 2.2, 1.7, 'w', { st: 'grain', long: 'x' }); K.c(-8, 6, -2.8, 2.6, 2, 'd', { st: 'wrap' });
    K.c(7.6, 38, -4, 3.8, 1.7, 'w', { st: 'grain', long: 'x' }); K.c(37.6, 44, -1.6, 3.8, 1.7, 'w', { st: 'grain', long: 'x' }); K.c(37.6, 41, -4, -2, 1.7, 'w', { st: 'grain' }); K.c(43.6, 46.6, 0.8, 3.8, 1.5, 'w', { st: 'grain' });
    for (const [x, y] of [[20, -1.6], [26, 1.4], [31.6, -1.8], [36, 1.8]]) { K.box(x, y - 0.6, -5.4, x + 1.2, y + 0.6, 5.4, 'm'); K.box(x - 0.5, y - 1.1, 1.6, x + 1.7, y + 1.1, 2.5, 'l'); }
    for (const x of [23, 29.4, 34.4]) K.c(x, x + 1.2, -7.4, 4.6, 0.6, 'm');
    if (scrap) K.c(12, 15, -4.4, 4.2, 2.1, own);
    K.at('tip', 45, 0);
    return;
  }
  if (kind === 'cudgel') {
    // a root, thickening, iron round the thick of it
    K.dia(-12, 9, 0, 2.1, 'w', { st: 'grain' }); K.dia(-8, 6, 0, 2.5, 'd', { st: 'wrap' }); K.dia(8, 21, 0, 2.8, 'w', { st: 'grain' }); K.dia(20, 32, -0.4, 4, 'w', { st: 'grain' }); K.dia(31, 43, 0.2, 5.4, 'w', { st: 'grain' }); K.dia(42.6, 45, 0.2, 3.8, 'w', { st: 'grain' });
    for (const x of [30.4, 38.6]) K.dia(x, x + 2.4, 0, x > 34 ? 6 : 5, f === 'oldworld' ? 'm' : own);
    for (const [y, z] of [[3, 3], [-3, 3], [3, -3], [-3, -3]]) K.box(34, y - 1, z - 1, 36.4, y + 1, z + 1, 'm');
    K.dia(-13.6, -11.4, 0, 2.8, f === 'oldworld' ? 'a' : own); K.at('tip', 45, 0);
    return;
  }
  // a bat: a knob, a wound handle, thickening in steps
  K.dia(-14, -11.4, 0, 3.4, 'w', { st: 'grain' }); K.dia(-12, 10, 0, 2, 'w', { st: 'grain' }); K.dia(-9, 7, 0, 2.4, 'd', { st: 'wrap' });
  K.dia(9.6, 18, 0, 2.8, 'w', { st: 'grain' }); K.dia(17.6, 26, 0, 3.7, 'w', { st: 'grain' }); K.dia(25.6, 44, 0, 4.6, 'w', { st: 'grain' }); K.dia(43.6, 46, 0, 3.4, 'w', { st: 'grain' });
  if (scrap) {
    // wire wound round it, nails driven through
    for (const x of [28, 33, 38]) K.dia(x, x + 1.4, 0, 5.1, 'm', { rust: true });
    for (const [x, y, z] of [[31, 1, 0], [36, -1, 0], [41, 1, 0], [30.6, 0, 1], [35.6, 0, -1], [40.6, 0, 1]]) K.box(x, y ? y * 3.4 - 0.5 + (y > 0 ? 0 : -3.6) : -0.5, z ? (z > 0 ? 3.4 : -7) : -0.5, x + 1, y ? y * 3.4 + 0.5 + (y > 0 ? 3.6 : 0) : 0.5, z ? (z > 0 ? 7 : -3.4) : 0.5, 'l');
  } else { K.dia(30, 32, 0, 5.1, own); K.dia(39, 41, 0, 5.1, own); }
  K.at('tip', 46, 0);
};

// ------------------------------------------------------------------------------------------------- maces, hammers, morning stars
BLADES.mace = (K) => {
  const f = K.f, L = roles(K), scrap = f === 'scrap', relic = f === 'relic', own = scrap ? L.frame : f === 'oldworld' ? 'a' : 'p', iron = relic ? 's' : 'm';
  const kind = sort(K, [['morning star', 'star'], ['hammer', 'hammer'], ['mace', 'mace']], ['mace', 'hammer', 'star', 'mace']);
  K.dia(8, 34, 0, 2, scrap || relic ? iron : 'w', scrap || relic ? {} : { st: 'grain' }); haft(K, -12, 9, 2.2); K.dia(-15, -11.6, 0, 3.2, own); K.dia(14, 15.8, 0, 2.7, own);
  if (kind === 'hammer') {
    // a block of iron on its way through a collar, a face on one end, a beak on the other
    K.c(31, 41, -4.4, 4.4, 4, iron); K.c(30, 42, -11.6, -4.2, 4.8, own); K.c(30.8, 41.2, -13.2, -11.4, 4.2, 'l'); K.c(32, 40, 4.2, 7, 3, own);
    if (relic) emblem(K, 36, 0, 4, 3, 'g', 'crystal_glow', 0.8); else { emblem(K, 36, -8, 4.8, 2.6, 'd', 'metal'); }
    K.c(33, 39, 6.8, 9.4, 2, iron); K.c(34.4, 38, 9.2, 12, 1.3, iron); K.c(35.4, 37.4, 11.8, 14, 0.7, iron); K.dia(40.6, 44, 0, 2.8, own);
    K.at('tip', 36, -13);
    return;
  }
  if (kind === 'star') {
    // a ball of iron, a spike every way it can turn
    K.prism('x', 31, 45, [0, 0], 6.4, iron, { st: 'metal' }); K.dia(29.4, 32, 0, 4.4, own); K.prism('x', 33.6, 42.4, [0, 0], 7.4, relic ? 'p' : iron, { st: 'metal' });
    const m = relic ? 'a' : 'l';
    K.dia(44.6, 50, 0, 1.7, m); K.dia(49.6, 53, 0, 0.9, m);
    for (const [y, z] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const a = (v, r0, r1) => (v ? [Math.min(v * r0, v * r1), Math.max(v * r0, v * r1)] : null); for (const [r0, r1, w] of [[7, 10.6, 1.5], [10.4, 13.2, 0.8]]) { const Y = a(y, r0, r1) || [-w, w], Z = a(z, r0, r1) || [-w, w]; K.box(38 - w, Y[0], Z[0], 38 + w, Y[1], Z[1], m); } }
    K.at('tip', 48, 0);
    return;
  }
  // flanged: plates standing round a core (a scrapper's: a cog off some machine)
  K.dia(29.6, 32, 0, 4, own); K.dia(31.6, 46, 0, 3.6, iron); K.dia(45.6, 48.4, 0, 2.6, own);
  if (scrap) { K.prism('x', 33, 43, [0, 0], 6, iron, { st: 'metal', rust: true }); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4; K.box(34.4, 5.2, -1.6, 41.6, 9.6, 1.6, i % 2 ? iron : own, { rot: [a, 0, 0], piv: [38, 0, 0] }); } } else {
    for (let i = 0; i < 8; i++) {
      const a = i * Math.PI / 4, o = { rot: [a, 0, 0], piv: [39, 0, 0] };
      K.box(32.6, 2.6, -0.8, 45.4, 5.8, 0.8, iron, { ...o, long: 'x' }); K.box(34.6, 5.6, -0.8, 43.4, 8, 0.8, relic ? 'p' : iron, { ...o, tone: 0.4, long: 'x' }); K.box(37, 7.8, -0.8, 41, 9.8, 0.8, relic ? 'a' : iron, { ...o, tone: 0.8 });
    }
    if (relic) K.dia(48, 51, 0, 2, 'g', { st: 'crystal_glow' });
  }
  K.at('tip', 47, 0);
};

// ------------------------------------------------------------------------------------------------- batons
BLADES.baton = (K) => {
  const f = K.f, v = K.pt.hd || 0, kind = sort(K, [['nightstick', 'side'], ['truncheon', 'turned'], ['baton', 'straight']], ['straight', 'side', 'turned', 'straight']);
  K.at('grip', 0, 0, 0); K.at('tip', 42, 0);
  if (f === 'neon') {
    // a tube of light in a khaki cage
    haft(K, -11, 8.6, 2.3); K.dia(8, 11, 0, 3.9, 'a'); K.dia(10.6, 13, 0, 3.2, 'p'); K.dia(12.6, 38, 0, 1.9, 'g', { st: 'glow' }); K.dia(37.6, 41, 0, 3.3, 'p'); K.dia(40.6, 42.4, 0, 2.4, 's');
    for (const s of [1, -1]) { K.box(12, s > 0 ? 1.9 : -3.1, -0.7, 38.4, s > 0 ? 3.1 : -1.9, 0.7, 'p', { long: 'x' }); K.box(12, -0.7, s > 0 ? 1.9 : -3.1, 38.4, 0.7, s > 0 ? 3.1 : -1.9, 'p', { long: 'x' }); }
    for (const x of [20, 29]) K.dia(x, x + 1.8, 0, 3.3, 'a');
    return;
  }
  if (f === 'meridian') {
    haft(K, -11, 9, 2.4);
    if (kind === 'straight' && v % 2 === 1) { K.dia(8.6, 24, 0, 2.1, 'm'); K.dia(23.4, 34, 0, 1.6, 'l'); K.dia(33.6, 41, 0, 1.2, 'l'); K.dia(40, 43, 0, 2.2, 'm'); for (const x of [22, 32.6]) K.dia(x, x + 1.8, 0, 2.5, 'd'); K.dia(8, 10.4, 0, 3, 'm'); return; }           // (one that is flicked out)
    K.dia(8.6, 41, 0, 2.5, 'd'); K.dia(8.4, 10.6, 0, 3.1, 'm'); K.dia(40.4, 43, 0, 2.9, 'm'); K.dia(28, 30, 0, 2.9, 'm');
  } else if (f === 'foundry') {
    haft(K, -11, 9, 2.3); K.dia(8.6, 40, 0, 2.6, 'w', { st: 'grain' }); for (const x of [9, 22, 33]) K.dia(x, x + 2.2, 0, 3.2, 'p'); K.dia(39, 43, 0, 3.4, 'p'); K.dia(42.6, 44, 0, 2.2, 'd');
  } else {
    // turned wood, a crown painted on it
    haft(K, -11, 9, 2.2, { wood: true }); K.dia(8.6, 13, 0, 2.2, 'w', { st: 'grain' }); K.dia(12.6, 38, 0, 3.2, 'w', { st: 'grain' }); K.dia(37.6, 41, 0, 2.6, 'w', { st: 'grain' }); K.dia(40.6, 43, 0, 3, 'a'); K.dia(16, 17.8, 0, 3.6, 'a'); emblem(K, 26, 0, 2.1, 2.4, 'a', 'crystal', 1);
  }
  if (kind === 'side' && f !== 'oldworld') { K.c(9.6, 13, -5, 0, 1.7, 'm'); K.c(9.2, 13.4, -14, -4.6, 2, 'd', { st: 'grip', long: 'y' }); K.c(8.8, 13.8, -15.6, -13.6, 2.4, 'm'); }
};

// ------------------------------------------------------------------------------------------------- whips
BLADES.whip = (K) => {
  // a braided handle, ringed; the thong a chain of pieces that hangs and cracks (buildWeapon's lash).  The Hollow's is a spine:
  // plates and light by turns, a sting at the end
  const f = K.f, hollow = f === 'hollow', scrap = f === 'scrap', own = scrap ? roles(K).frame : 'a';
  haft(K, -11, 9, 2.1); K.dia(-14.4, -10.6, 0, 3.1, own); K.dia(8, 10, 0, 2.8, own); K.dia(9.8, 13, 0, 2, hollow ? 'p' : 'd', { st: hollow ? 'chitin' : 'wrap' });
  const segs = 16, L = 6;
  let x = 12.4, y = 0, a = -0.2;
  for (let i = 0; i < segs; i++) {
    const r = Math.max(0.55, 1.75 - i * 0.078), nx = x + Math.cos(a) * L, ny = y + Math.sin(a) * L, t = { rot: [0, 0, a], piv: [x, y, 0], long: 'x' };
    K.at('l' + i, x, y);
    if (hollow) {
      K.box(x - 0.3, y - r, -r, x + L + 0.4, y + r, r, i % 2 ? 'g' : 'p', { st: i % 2 ? 'glow' : 'chitin', name: 'lash' + i, ...t });
      if (i % 2 === 0) K.box(x + 1.4, y + r - 0.2, -0.4, x + 3, y + r + 1.4, 0.4, 'a', { name: 'lash' + i, ...t });
    } else {
      K.box(x - 0.3, y - r, -r, x + L + 0.4, y + r, r, scrap ? 'd' : 'w', { st: 'wrap', name: 'lash' + i, ...t });
      if (scrap && i % 3 === 2) K.box(x + 2, y - r - 0.8, -r - 0.8, x + 3.6, y + r + 0.8, r + 0.8, 'm', { name: 'lash' + i, ...t });       // (wire twisted through it)
    }
    x = nx; y = ny;
    a -= 0.42 + i * 0.012;                      // coiling down and back under itself, a little tighter toward the fall
  }
  const la = a + 0.42 + (segs - 1) * 0.012;
  K.box(x - 0.4, y - 0.9, -0.5, x + 3.4, y + 0.9, 0.5, hollow ? 'g' : scrap ? 'm' : 'd', { name: 'lash' + (segs - 1), rot: [0, 0, la], piv: [x, y, 0], st: hollow ? 'glow' : 'metal' });
  K.at('tip', x, y);
};

// ------------------------------------------------------------------------------------------------- prods
// the business end of every one of them, from x on an axis at height y: windings between two plates, a square head, and two horns of
// steel bent toward each other at the tips - one up and near, one down and far - for the current to jump between
function prodHead(K, x, y, o = {}) {
  const n = o.rings || 4, m = o.wire || 'c', end = o.cap || 'm', glow = o.glow;
  K.dia(x - 1, x + n * 3.1 + 2, y, 2.4, 'd'); K.dia(x, x + 1.8, y, 5, 'd');
  for (let i = 0; i < n; i++) K.dia(x + 2.2 + i * 3.1, x + 4.3 + i * 3.1, y, 4.5, glow ? 'g' : m, glow ? { st: 'glow' } : {});
  const h = x + 2.2 + n * 3.1;
  K.dia(h, h + 2, y, 5, 'd'); K.dia(h + 1.8, h + 6, y, 4.3, end, BORE); K.dia(h + 5.8, h + 7, y, 1.7, 'a');
  const L = o.reach || 9;
  for (const s of [1, -1]) {
    const Y = y + s * 3.3, Z = -s * 2.3, box = (a, b, y0, y1, t, mat) => K.box(a, Math.min(Y + s * y0, Y + s * y1), Z - t, b, Math.max(Y + s * y0, Y + s * y1), Z + t, mat, { name: 'prongs' });
    box(h + 2.6, h + 5.4, -1.4, 1.9, 1.3, 'd'); box(h + 5, h + 6 + L, 0.1, 1.7, 0.8, 'l');
    box(h + 4.4 + L, h + 6 + L, -1.5, 1.7, 0.8, 'l'); box(h + 3.8 + L, h + 6.8 + L, -2.5, -1.1, 1.1, 'a');
    K.at(s > 0 ? 'prongA' : 'prongB', h + 5.4 + L, Y - s * 2.6, Z);
  }
  K.at('tip', h + 6 + L, y, 0);
  return h + 6 + L;
}

// a prod that is held like a pistol: its works above the fist, the battery behind them over the wrist, the long shaft before
function pistolProd(K) {
  const f = K.f, L = roles(K), yb = 6, cy = 10.6, y1 = 15.2, hz = 3.7;
  const scrap = f === 'scrap', proto = f === 'proto', hollow = f === 'hollow', neon = f === 'neon', starter = K.pat === 'hazard' || (f === 'foundry' && K.pt.bdy === 0);
  const own = scrap ? L.frame : 'p', st = hollow ? { st: 'chitin' } : {};
  // the grip, its guard and trigger
  const g = { rot: [0, 0, -0.26], piv: [0.8, yb, 0], long: 'y' };
  K.box(-2.4, yb - 13, -2.7, 4, yb + 1, 2.7, scrap ? 'w' : hollow ? 'p' : proto ? 's' : 'd', { st: scrap || proto ? 'grain' : hollow ? 'chitin' : 'grip', ...g });
  K.box(-3.8, yb - 12.6, -2.2, -2.2, yb + 0.4, 2.2, own, g); K.box(-4, yb - 15, -3, 4.6, yb - 12.6, 3, own, { ...g, long: 'x' });
  K.at('grip', 0, 0, 0);
  K.c(4.4, 12, yb - 5.6, yb - 4.3, 0.6, 'd', { long: 'x' }); K.c(10.6, 12, yb - 4.6, yb + 0.4, 0.6, 'd'); K.c(5.8, 7.2, yb - 3.6, yb + 0.4, 0.55, 'm', { name: 'trigger' });
  // the works
  K.c(-7, 14, yb, y1, hz, own, { ...st, long: 'x', rivets: f === 'foundry' || proto }); K.c(-5, 12, y1 - 0.2, y1 + 1.4, 2.3, 'd', { long: 'x' });
  if (starter) { K.c(-1.4, 9, yb - 0.5, y1 + 0.5, hz + 0.5, 'a', { st: 'hazard' }); K.c(-2.6, -1.2, yb - 0.7, y1 + 0.7, hz + 0.7, 'd'); K.c(8.8, 10.2, yb - 0.7, y1 + 0.7, hz + 0.7, 'd'); } else if (proto) { both((s) => { for (let i = 0; i < 3; i++) K.box(-1.4 + i * 3.8, yb + 2, s > 0 ? hz - 0.2 : -hz - 0.15, 0.6 + i * 3.8, y1 - 2, s > 0 ? hz + 0.15 : -hz + 0.2, 'd', { st: 'hole' }); }); for (const x of [0, 3.4, 6.8]) K.c(x, x + 1.8, y1 + 1.2, y1 + 2.4, 0.9, 'a'); } else if (hollow) { both((s) => K.box(-3, yb + 3.4, s > 0 ? hz - 0.1 : -hz - 0.5, 10, yb + 5, s > 0 ? hz + 0.5 : -hz + 0.1, 'g', { st: 'glow' })); for (const x of [-4, 1, 6]) K.c(x, x + 1.6, y1 + 1, y1 + 4, 0.6, 'a'); } else if (scrap) { K.c(0, 7, yb - 0.4, y1 + 0.4, hz + 0.4, L.panel); K.c(8.6, 10.6, yb - 0.6, y1 + 0.6, hz + 0.6, 'd', { st: 'wrap' }); } else emblem(K, 4, cy, hz, 3, L.gem, 'metal');
  // the battery: out of the back, over the wrist; two studs of copper at the end that goes in, a light on its side to say it is full
  K.c(-22, -6.8, yb - 0.6, y1 - 0.6, hz + 0.3, 'd', { name: 'mag', long: 'x', rivets: true }); K.c(-24, -21.4, yb + 0.4, y1 - 1.8, hz - 0.5, 'm', { name: 'mag' }); K.c(-19.4, -16.8, yb - 1, y1 - 0.1, hz + 0.7, own, { name: 'mag' });
  both((s) => { K.box(-14.6, cy - 1.6, s > 0 ? hz : -hz - 0.9, -8.6, cy + 1.6, s > 0 ? hz + 0.9 : -hz, 'g', { st: 'lens', name: 'mag' }); K.box(-7.4, cy - 3.6 + (s > 0 ? 0 : 5), -1, -5.4, cy - 1.6 + (s > 0 ? 0 : 5), 1, 'c', { name: 'mag' }); });
  K.at('magwell', -15, cy, -hz - 1);
  if (K.has('gauge')) { K.c(0.6, 2.8, y1 + 1.2, y1 + 3, 1, 'm'); K.prism('z', -1.7, 1.7, [1.7, y1 + 5.4], 3.1, own); K.prism('z', 1.6, 2.2, [1.7, y1 + 5.4], 2.3, 'a', { faces: { pz: 'screen' } }); K.prism('z', -2.2, -1.6, [1.7, y1 + 5.4], 2.3, 'a', { faces: { nz: 'screen' } }); }
  // the collar, the shaft: rubber near the hand, bare beyond, ringed - and the wire that feeds the windings clipped along beneath
  const x0 = 14, l = 34 + Math.floor(K.r() * 6), x1 = x0 + l;
  K.dia(x0 - 0.6, x0 + 3, cy, 5.6, 'd'); K.dia(x0 + 2.6, x0 + 5, cy, 4.6, own); K.dia(x0 + 4, x1, cy, 2.6, hollow || neon ? 'p' : scrap ? 'm' : 's', st); K.dia(x0 + 4.6, x0 + 15, cy, 3.2, 'd', { st: 'ribbed' });
  for (const t of [0.46, 0.72]) K.dia(x0 + l * t, x0 + l * t + 1.9, cy, 3.4, starter ? 'a' : own);
  K.c(x0, x1 + 1, cy - 5.6, cy - 4.4, 0.6, hollow ? 'g' : 'c', { long: 'x', st: hollow ? 'glow' : 'metal' }); for (const t of [0.05, 0.4, 0.66, 0.92]) K.c(x0 + l * t, x0 + l * t + 1.6, cy - 6, cy - 2, 0.9, 'd');
  K.c(10, x0 + 1.4, cy - 5.8, cy - 4.2, 1, 'd');
  prodHead(K, x1, cy, { rings: K.has('coils') ? 5 : 4, glow: hollow, cap: neon ? 'a' : scrap ? own : 'm' });
  if (scrap) { K.c(-16, -12, yb - 1.4, y1 + 0.4, hz + 0.9, 'l', { st: 'wrap', name: 'mag' }); K.dia(x1 - 10, x1 - 5, cy, 3.3, 'd', { st: 'wrap' }); }
}

// a stun baton: straight through the fist, a loop of guard, its battery the pommel
function batonProd(K) {
  const f = K.f, neon = f === 'neon', own = neon ? 'p' : 'm';
  K.dia(-11, 11, 0, 3, 'd', { st: 'grip' }); K.dia(-1, 1.2, 0, 3.4, own); K.c(2.4, 7, 1.8, 3.4, 1.1, 'a', { name: 'trigger' });
  K.at('grip', 0, 0, 0);
  // the pommel, its light, its cap
  K.dia(-23, -10.6, 0, 4.4, 'd', { name: 'mag' }); K.dia(-25, -22.6, 0, 3.4, own, { name: 'mag' }); K.dia(-14.4, -12, 0, 4.9, own, { name: 'mag' }); K.dia(-20.4, -16.6, 0, 4.7, 'g', { st: 'glow', name: 'mag' }); K.at('magwell', -17, 0, -4);
  K.dia(10.6, 13.4, 0, 5.4, own); K.c(9, 12, -10, -3, 1, own); K.c(-10, 11, -11.4, -9.4, 1, own, { long: 'x' }); K.c(-11.6, -9.2, -10.6, -2, 1, own);
  const l = 24 + Math.floor(K.r() * 6);
  K.dia(13, 13 + l, 0, 3, neon ? 'p' : 'd', neon ? {} : { st: 'ribbed' }); for (const t of [0.3, 0.66]) K.dia(13 + l * t, 15 + l * t, 0, 3.7, neon ? 'a' : 'm');
  both((s) => K.box(15, -0.7, s > 0 ? 1.9 : -2.6, 12 + l, 0.7, s > 0 ? 2.6 : -1.9, 'g', { st: 'glow' }));
  prodHead(K, 13 + l, 0, { rings: 3, cap: neon ? 'a' : 'm', reach: 7 });
}

BLADES.shockstick = (K) => {
  return sort(K, [['stun baton', 'baton']], ['prod']) === 'baton' ? batonProd(K) : pistolProd(K);
};
