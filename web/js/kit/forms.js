// How each people joins wood and stone and metal: the legs, tops, backs, fronts and handles the furniture is put together from
// (docs/kit.md).  A form asks the kit whose it is (k.s) and for what class of house (k.c) and builds accordingly, so one
// description of a sideboard is a Hearthfolk dresser, a magnate's press, a lacquered tansu or a locker with ribs.

// four legs (or whatever holds a thing up here) under a rectangle, from y0 to y1.  o.at: which corners ('nw ne sw se'), o.w: how stout
export function legs(k, x0, z0, x1, z1, y0, y1, o = {}) {
  const at = o.at || 'nw ne sw se', w = o.w || 1, h = y1 - y0;
  if (h <= 0) return;
  const C = [];
  if (at.includes('nw')) C.push([x0, z0, 1, 1]);
  if (at.includes('ne')) C.push([x1, z0, -1, 1]);
  if (at.includes('sw')) C.push([x0, z1, 1, -1]);
  if (at.includes('se')) C.push([x1, z1, -1, -1]);
  const whole = C.length === 4;
  const sq = (x, z, sx, sz, t, a, b, m) => k.box(Math.min(x, x + sx * t), a, Math.min(z, z + sz * t), Math.max(x, x + sx * t), b, Math.max(z, z + sz * t), m);
  switch (k.s) {
    case 'iron': {
      for (const [x, z, sx, sz] of C) {
        const cx = x + sx * 1.1 * w, cz = z + sz * 1.1 * w;
        k.prism(cx, y0, cz, 1.0 * w, 0.8 * w, Math.min(1.4, h * 0.25), k.c >= 2 ? 'trim' : 'wood2', { n: 6 });
        k.prism(cx, y0 + Math.min(1.4, h * 0.25), cz, 0.62 * w, 0.95 * w, h * 0.5, 'wood', { n: 6, nobase: 1, open: 1 });
        sq(x, z, sx, sz, 2.1 * w, y0 + h * 0.68, y1, 'wood');
      }
      if (whole && h > 5) { k.box(x0 + 1, y0 + h * 0.3, (z0 + z1) / 2 - 0.5, x1 - 1, y0 + h * 0.3 + 1, (z0 + z1) / 2 + 0.5, 'wood2'); }
      break;
    }
    case 'sun': {
      for (const [x, z, sx, sz] of C) { sq(x, z, sx, sz, 2.4 * w, y0, y1, 'wood'); if (k.c >= 2) sq(x + sx * -0.15, z + sz * -0.15, sx, sz, 2.7 * w, y0, y0 + 1, 'trim'); }
      if (h >= 3 && !o.bare) { // an arched rail between the posts
        const r = Math.min(2, h * 0.35);
        if (at.includes('nw') && at.includes('ne')) { k.box(x0 + 2, y1 - r, z0 + 0.5, x1 - 2, y1, z0 + 1.5, 'wood'); k.box(x0 + 2, y1 - r * 1.8, z0 + 0.5, x0 + 3.4, y1 - r, z0 + 1.5, 'wood'); k.box(x1 - 3.4, y1 - r * 1.8, z0 + 0.5, x1 - 2, y1 - r, z0 + 1.5, 'wood'); }
        if (at.includes('sw') && at.includes('se')) k.box(x0 + 2, y1 - r, z1 - 1.5, x1 - 2, y1, z1 - 0.5, 'wood');
      }
      break;
    }
    case 'frost':
      for (const [x, z, sx, sz] of C) { sq(x, z, sx, sz, 2.9 * w, y0, y1, 'wood'); if (h > 4 && k.c >= 1) sq(x - sx * 0.2, z - sz * 0.2, sx, sz, 3.3 * w, y0 + 1, y0 + 2, 'metal'); }
      break;
    case 'verdant':
      for (const [x, z, sx, sz] of C) {
        const cx = x + sx * 1.1, cz = z + sz * 1.1;
        k.rod([cx - sx * 0.7, y0, cz - sz * 0.7], [cx, y1, cz], 1.7 * w, 'wood', { ao: 1 });
        if (h > 4) k.prism(cx - sx * 0.35, y0 + h * 0.45, cz - sz * 0.35, 1.05 * w, 1.05 * w, 0.7, 'wood2', { n: 6 });
      }
      if (whole && h > 5) { k.box(x0 + 1, y0 + h * 0.35, z0 + 0.8, x0 + 1.8, y0 + h * 0.35 + 0.8, z1 - 0.8, 'wood2'); k.box(x1 - 1.8, y0 + h * 0.35, z0 + 0.8, x1 - 1, y0 + h * 0.35 + 0.8, z1 - 0.8, 'wood2'); }
      break;
    case 'aurelian':
      for (const [x, z, sx, sz] of C) {
        const cx = x + sx * 1.2, cz = z + sz * 1.2;
        k.rod([cx - sx * 1.1, y0 + 0.4, cz - sz * 0.9], [cx + sx * 0.2, y0 + h * 0.5, cz + sz * 0.1], 1.4 * w, 'wood', { ao: 1 });
        k.rod([cx + sx * 0.2, y0 + h * 0.5, cz + sz * 0.1], [cx, y1, cz], 1.8 * w, 'wood', { ao: 1 });
        if (k.c >= 2) k.box(cx - sx * 1.1 - 0.8, y0, cz - sz * 0.9 - 0.8, cx - sx * 1.1 + 0.8, y0 + 0.8, cz - sz * 0.9 + 0.8, 'trim');
      }
      break;
    case 'meridian': {
      const m = 'metal', t = 0.9 * w;
      if (whole) {
        for (const x of [x0 + 0.4, x1 - 0.4 - t]) { k.box(x, y0, z0 + 0.6, x + t, y0 + t, z1 - 0.6, m); k.box(x, y0, z0 + 0.6, x + t, y1, z0 + 0.6 + t, m); k.box(x, y0, z1 - 0.6 - t, x + t, y1, z1 - 0.6, m); }
      } else for (const [x, z, sx, sz] of C) sq(x + sx * 0.5, z + sz * 0.5, sx, sz, t, y0, y1, m);
      break;
    }
    case 'ashen':
      C.forEach(([x, z, sx, sz], i) => {
        const j = (i + (k.v % 3)) % 4;
        if (j === 0) k.prism(x + sx * 1.3, y0, z + sz * 1.3, 0.9 * w, 0.9 * w, h, 'rust', { n: 6 });
        else if (j === 1) { sq(x, z, sx, sz, 3 * w, y0, y0 + Math.min(4, h), 'stone'); if (h > 4) sq(x, z, sx, sz, 1.8 * w, y0 + 4, y1, 'wood'); }
        else if (j === 2) k.rod([x + sx * 0.6, y0, z + sz * 1.6], [x + sx * 1.6, y1, z + sz * 1.0], 1.8 * w, 'wood', { ao: 1 });
        else sq(x, z, sx, sz, 1.9 * w, y0, y1, 'wood2');
      });
      break;
    case 'stone':
      if (whole) { for (const x of [x0, x1 - 2.4]) { k.box(x, y0, z0 + 0.5, x + 2.4, y1, z1 - 0.5, 'stone'); if (k.c >= 2) k.box(x - 0.15, y1 - 2, z0 + 0.35, x + 2.55, y1 - 1.2, z1 - 0.35, 'trim'); } } else for (const [x, z, sx, sz] of C) { sq(x, z, sx, sz, 3 * w, y0, y1, 'stone'); if (k.c >= 2) sq(x - sx * 0.15, z - sz * 0.15, sx, sz, 3.3 * w, y0, y0 + 1, 'trim'); }
      break;
    case 'neo':
      for (const [x, z, sx, sz] of C) sq(x + sx * 0.3, z + sz * 0.3, sx, sz, 1.1 * w, y0, y1, 'wood2');
      if (whole) { k.box(x0 + 0.3, y0, z0 + 0.3, x0 + 1.2, y0 + 0.8, z1 - 0.3, 'wood2'); k.box(x1 - 1.2, y0, z0 + 0.3, x1 - 0.3, y0 + 0.8, z1 - 0.3, 'wood2'); if (k.c >= 3) k.box(x0 + 1.4, y1 - 0.8, z0 + 0.4, x1 - 1.4, y1 - 0.3, z0 + 0.8, 'glow'); }
      break;
    case 'elder':
      if (whole) {
        const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, r = Math.min(x1 - x0, z1 - z0) / 2;
        k.prism(cx, y0, cz, r * 0.72, r * 0.6, 1, 'stone', { n: 8 }); k.prism(cx, y0 + 1, cz, r * 0.34, r * 0.24, h * 0.45, 'wood', { n: 8 });
        k.prism(cx, y0 + 1 + h * 0.45, cz, r * 0.2, r * 0.2, Math.max(0.4, h * 0.14), 'glow', { n: 8, ghost: 1 }); k.prism(cx, y0 + 1 + h * 0.59, cz, r * 0.26, r * 0.62, Math.max(0.3, h * 0.41 - 1), 'wood', { n: 8 });
      } else for (const [x, z, sx, sz] of C) { sq(x, z, sx, sz, 2.4 * w, y0, y1, 'stone'); sq(x - sx * 0.1, z - sz * 0.1, sx, sz, 2.6 * w, y1 - 2, y1 - 1.4, 'glow'); }
      break;
    case 'works':
      for (const [x, z, sx, sz] of C) {
        const cx = x + sx * 1.4, cz = z + sz * 1.4, n = Math.max(1, Math.round(h / 2.8)), hh = h / n;
        for (let i = 0; i < n; i++) { k.prism(cx, y0 + i * hh, cz, 0.7 * w, 0.7 * w, hh, 'wood2', { n: 4, nobase: 1, open: 1 }); k.prism(cx, y0 + i * hh + hh * 0.2, cz, 1.4 * w, 0.95 * w, hh * 0.6, 'bone', { n: 5, nobase: 1 }); }
      }
      break;
    default: // hearth, plain: square legs with stretchers; the broken one stands on a brick
      C.forEach(([x, z, sx, sz], i) => {
        const short = k.c === 0 && i === 1 && h > 4;
        if (short) { sq(x, z, sx, sz, 2.6 * w, y0, y0 + 2, ['m_brick', '#a05a48']); sq(x, z, sx, sz, 1.8 * w, y0 + 2, y1, 'wood2'); } else { sq(x, z, sx, sz, 1.9 * w, y0, y1, 'wood'); if (k.c >= 3) sq(x - sx * 0.2, z - sz * 0.2, sx, sz, 2.3 * w, y0 + h * 0.6, y0 + h * 0.6 + 0.9, 'wood2'); }
      });
      if (whole && h > 4.5) { const y = y0 + h * 0.32; k.box(x0 + 0.6, y, z0 + 1.6, x0 + 1.5, y + 1, z1 - 1.6, 'wood2'); k.box(x1 - 1.5, y, z0 + 1.6, x1 - 0.6, y + 1, z1 - 1.6, 'wood2'); if (k.c >= 1) k.box(x0 + 1.4, y, (z0 + z1) / 2 - 0.5, x1 - 1.4, y + 1, (z0 + z1) / 2 + 0.5, 'wood2'); }
  }
}

// a table top or shelf board: its edge and its overhang are the people's own.  o.open: sides where it runs on into the next piece
export function board(k, x0, y0, z0, x1, y1, z1, o = {}) {
  const t = y1 - y0, e = (o.over ?? 0);
  const X0 = x0 - (k.L ? 0 : e), X1 = x1 + (k.R ? 0 : e), Z0 = z0 - (k.F ? 0 : e), Z1 = z1 + (k.B ? 0 : e);
  const m = o.m || 'top';
  switch (k.s) {
    case 'iron': k.box(X0, y1 - t * 0.55, Z0, X1, y1, Z1, k.c >= 3 && !o.plain ? 'top' : m); k.box(X0 + (k.L ? 0 : 0.5), y0, Z0 + (k.F ? 0 : 0.5), X1 - (k.R ? 0 : 0.5), y1 - t * 0.55, Z1 - (k.B ? 0 : 0.5), 'wood2'); break;
    case 'sun': k.box(X0, y0, Z0, X1, y1, Z1, m); if (k.c >= 2 && !o.plain) k.over(X0 + (k.L ? 0 : 1.2), Z0 + (k.F ? 0 : 1.2), X1 - (k.R ? 0 : 1.2), Z1 - (k.B ? 0 : 1.2), y1 + 0.02, ['m_mosaic', '#ffffff'], [X0, Z0, X1, Z1]); break;
    case 'frost': k.box(X0, y0 - 0.3, Z0, X1, y1, Z1, m); break;
    case 'verdant': k.box(X0, y0, Z0, X1, y1, Z1, m); if (!k.F && !k.B && !o.plain) { k.roll('x', X0, X1, y0 + t / 2, Z0, t * 0.55, 'wood', { n: 6 }); k.roll('x', X0, X1, y0 + t / 2, Z1, t * 0.55, 'wood', { n: 6 }); } break;
    case 'aurelian': k.box(X0, y0, Z0, X1, y1, Z1, k.c >= 2 && !o.plain ? 'stone' : m); k.box(X0 + (k.L ? 0 : 0.7), y0 - 0.7, Z0 + (k.F ? 0 : 0.7), X1 - (k.R ? 0 : 0.7), y0, Z1 - (k.B ? 0 : 0.7), k.c >= 3 ? 'trim' : 'wood2'); break;
    case 'meridian': k.box(X0, y0 + t * 0.35, Z0, X1, y1, Z1, k.c >= 3 && !o.plain ? 'white' : m); break;
    case 'ashen': { // boards that never belonged together
      const n = 3; for (let i = 0; i < n; i++) { const a = Z0 + ((Z1 - Z0) * i) / n, b = Z0 + ((Z1 - Z0) * (i + 1)) / n; k.box(X0 + (k.L ? 0 : [0, 0.9, 0.3][(i + k.v) % 3]), y0, a + 0.1, X1 - (k.R ? 0 : [0.7, 0, 0.4][(i + k.v) % 3]), y1 - (i === 1 ? 0.25 : 0), b - 0.1, i === k.v % 3 ? 'tin' : i === 1 ? 'wood2' : m); } break; }
    case 'stone': k.box(X0, y0, Z0, X1, y1, Z1, 'stone'); if (k.c >= 1) k.box(X0 - (k.L ? 0 : 0.12), y0 + t * 0.3, Z0 - (k.F ? 0 : 0.12), X1 + (k.R ? 0 : 0.12), y0 + t * 0.65, Z1 + (k.B ? 0 : 0.12), 'trim'); break;
    case 'neo': k.box(X0, y0 + t * 0.25, Z0, X1, y1, Z1, m); if (k.c >= 2 && !k.F) k.box(X0 + 0.3, y0, Z0 + 0.3, X1 - 0.3, y0 + t * 0.25, Z0 + 0.7, k.c >= 3 ? 'glow' : 'trim'); break;
    case 'elder': k.box(X0, y0, Z0, X1, y1, Z1, k.c >= 1 ? 'stone' : m); if (k.c >= 2) k.box(X0 - (k.L ? 0 : 0.1), y0 + t * 0.35, Z0 - (k.F ? 0 : 0.1), X1 + (k.R ? 0 : 0.1), y0 + t * 0.6, Z1 + (k.B ? 0 : 0.1), k.c >= 3 ? 'gold' : 'wood2'); break;
    case 'works': k.box(X0, y0, Z0, X1, y1, Z1, 'chitin'); for (let x = X0 + 1.5; x < X1 - 0.5; x += 3) k.box(x, y0 - 0.5, Z0 - (k.F ? 0 : 0.2), x + 1, y0 + t * 0.5, Z1 + (k.B ? 0 : 0.2), 'bone'); break;
    default: k.box(X0, y0, Z0, X1, y1, Z1, m); if (k.c >= 2 && !o.plain) k.box(X0 + (k.L ? 0 : 0.6), y0 - 0.6, Z0 + (k.F ? 0 : 0.6), X1 - (k.R ? 0 : 0.6), y0, Z1 - (k.B ? 0 : 0.6), 'wood2');
  }
}

// a handle on a front (at z, standing out toward -z)
export function handle(k, x, y, z, wide = 2) {
  switch (k.s) {
    case 'meridian': k.box(x - wide / 2, y - 0.3, z - 0.8, x + wide / 2, y + 0.3, z - 0.3, 'metal', { ghost: 1 }); break;
    case 'neo': k.box(x - wide / 2, y - 0.25, z - 0.35, x + wide / 2, y + 0.25, z, 'trim', { ghost: 1 }); break;
    case 'frost': case 'stone': k.box(x - 0.8, y - 0.9, z - 0.6, x + 0.8, y + 0.7, z, 'metal', { ghost: 1 }); break;
    case 'verdant': k.box(x - wide / 2, y - 0.4, z - 0.7, x + wide / 2, y + 0.4, z, 'wood2', { ghost: 1 }); break;
    case 'works': k.box(x - 0.6, y - 1.2, z - 0.8, x + 0.6, y + 1.2, z, 'bone', { ghost: 1 }); break;
    case 'elder': k.box(x - 0.7, y - 0.7, z - 0.5, x + 0.7, y + 0.7, z, k.c >= 2 ? 'glow' : 'trim', { ghost: 1 }); break;
    case 'ashen': if (k.v % 2) k.box(x - 1, y - 0.4, z - 0.5, x + 1, y + 0.4, z, 'cable', { ghost: 1 }); else k.box(x - 0.5, y - 0.5, z - 0.7, x + 0.5, y + 0.5, z, 'rust', { ghost: 1 }); break;
    default: k.box(x - 0.6, y - 0.6, z - 0.8, x + 0.6, y + 0.6, z, 'trim', { ghost: 1 });
  }
}

// the front of a cupboard or chest at z: rows of drawers and pairs of doors.  spec: list of [y0, y1, 'drawer' | 'doors' | 'open' | 'glass', n]
export function fronts(k, x0, x1, z, spec) {
  for (const [y0, y1, kind, n = 1] of spec) {
    const w = (x1 - x0) / n, g = 0.35;
    for (let i = 0; i < n; i++) {
      const a = x0 + i * w + g, b = x0 + (i + 1) * w - g, hung = k.c === 0 && i === 0 && (k.v + Math.floor(y0)) % 3 === 0;
      if (kind === 'open') { k.front(a, y0 + g, b, y1 - g, z + 0.6, ['m_wood', '#241a14'], [0, 0, b - a, y1 - y0], { ao: 0 }); continue; }
      if (kind === 'glass') { k.box(a, y0 + g, z - 0.3, b, y0 + g + 0.8, z, 'wood'); k.box(a, y1 - g - 0.8, z - 0.3, b, y1 - g, z, 'wood'); k.box(a, y0 + g, z - 0.3, a + 0.8, y1 - g, z, 'wood'); k.box(b - 0.8, y0 + g, z - 0.3, b, y1 - g, z, 'wood'); k.front(a + 0.8, y0 + g + 0.8, b - 0.8, y1 - g - 0.8, z - 0.12, 'glass'); continue; }
      const m = k.s === 'neo' && k.c <= 1 && kind === 'doors' ? 'paper' : k.s === 'sun' && k.c >= 1 ? 'carved' : 'panel';
      const draw = () => k.box(a, y0 + g, z - 0.55, b, y1 - g, z, m, { uv: 'fit', skip: 's' });
      if (hung) k.turned('z', 5, [a, y1, z], draw); else draw();
      if (kind === 'drawer') { if (w > 9 && k.c >= 1) { handle(k, a + (b - a) * 0.27, (y0 + y1) / 2, z - 0.55); handle(k, a + (b - a) * 0.73, (y0 + y1) / 2, z - 0.55); } else handle(k, (a + b) / 2, (y0 + y1) / 2, z - 0.55); }
      else handle(k, i % 2 === 0 && n > 1 ? b - 1.2 : a + 1.2, y0 + (y1 - y0) * 0.55, z - 0.55, 0.6);
    }
  }
}

// a case: its body, what it stands on and what crowns it.  Returns the z of its front
export function carcass(k, x0, y0, z0, x1, y1, z1, o = {}) {
  const f = o.feet ?? 1.5, L = k.L, R = k.R;
  const m = o.m || 'wood';
  if (f > 0) {
    if (k.s === 'meridian') { for (const x of [x0 + 0.6, x1 - 1.4]) { k.box(x, y0, z0 + 0.6, x + 0.8, y0 + f, z0 + 1.4, 'metal'); k.box(x, y0, z1 - 1.4, x + 0.8, y0 + f, z1 - 0.6, 'metal'); } }
    else if (k.s === 'iron' || k.s === 'aurelian') { for (const x of [x0 + 1.2, x1 - 1.2]) for (const z of [z0 + 1.2, z1 - 1.2]) k.prism(x, y0, z, 0.9, 1.3, f, k.c >= 2 ? 'trim' : 'wood2', { n: 6 }); }
    else if (k.s === 'ashen') { k.box(x0 + 0.5, y0, z0 + 1, x0 + 4, y0 + f, z1 - 1, 'stone'); k.box(x1 - 4, y0, z0 + 1, x1 - 0.5, y0 + f, z1 - 1, 'wood2'); }
    else k.box(x0 + (L ? 0 : 0.6), y0, z0 + 0.7, x1 - (R ? 0 : 0.6), y0 + f, z1, 'wood2');
  }
  const crown = o.crown ?? 1.2, yb = y0 + f, yt = y1 - crown;
  k.box(x0, yb, z0, x1, yt, z1, m, { tex: k.s === 'works' ? undefined : undefined });
  if (crown > 0) {
    const e = 0.5;
    switch (k.s) {
      case 'aurelian': k.box(x0 - (L ? 0 : e), yt, z0 - e, x1 + (R ? 0 : e), y1, z1, k.c >= 2 ? 'stone' : 'wood2'); if (o.tall && k.c >= 1 && !L && !R) for (let i = 0; i < 3; i++) k.box(x0 + 1 + i * 2.2, y1 + i * 0.8, z0 - 0.2, x1 - 1 - i * 2.2, y1 + (i + 1) * 0.8, z0 + 1.2, k.c >= 3 ? 'trim' : 'wood'); break;
      case 'iron': k.box(x0 - (L ? 0 : e), yt, z0 - e, x1 + (R ? 0 : e), yt + crown * 0.5, z1, 'wood2'); k.box(x0 - (L ? 0 : e * 1.7), yt + crown * 0.5, z0 - e * 1.7, x1 + (R ? 0 : e * 1.7), y1, z1, 'wood'); break;
      case 'meridian': case 'neo': k.box(x0, yt, z0, x1, y1, z1, k.s === 'neo' ? 'wood2' : 'top'); if (k.s === 'neo' && k.c >= 3) k.box(x0 + 0.4, yt - 0.1, z0 - 0.25, x1 - 0.4, yt + 0.3, z0, 'glow', { ghost: 1 }); break;
      case 'frost': k.box(x0 - (L ? 0 : 0.7), yt, z0 - 0.7, x1 + (R ? 0 : 0.7), y1, z1, 'wood'); if (o.tall && k.c >= 2 && !L && !R) { k.turned('z', 28, [x0, y1, z0], () => k.box(x0 - 0.6, y1 - 0.4, z0 - 0.5, x0 + 9.3, y1 + 0.9, z0 + 0.8, 'wood2')); k.turned('z', -28, [x1, y1, z0], () => k.box(x1 - 9.3, y1 - 0.4, z0 - 0.5, x1 + 0.6, y1 + 0.9, z0 + 0.8, 'wood2')); } break;
      case 'stone': k.box(x0 - (L ? 0 : 0.6), yt, z0 - 0.6, x1 + (R ? 0 : 0.6), y1, z1, 'stone'); if (k.c >= 2) k.box(x0 - (L ? 0 : 0.7), yt - 0.7, z0 - 0.7, x1 + (R ? 0 : 0.7), yt, z1, 'trim'); break;
      case 'sun': k.box(x0 - (L ? 0 : e), yt, z0 - e, x1 + (R ? 0 : e), y1, z1, 'wood2'); if (o.tall && !L && !R) { k.box(x0 + 1.5, y1, z0, x1 - 1.5, y1 + 1, z1 - 2, 'wood'); k.box(x0 + 4, y1 + 1, z0 + 0.5, x1 - 4, y1 + 2, z1 - 3, k.c >= 2 ? 'trim' : 'wood'); } break;
      case 'verdant': k.box(x0 - (L ? 0 : e), yt, z0 - e, x1 + (R ? 0 : e), y1, z1, 'wood2'); if (o.tall && k.c >= 1) k.cross((x0 + x1) / 2 + 2, (z0 + z1) / 2, 9, y1, y1 + 6, 'fern'); break;
      case 'ashen': k.box(x0 - 0.4, yt, z0 - 0.4, x1 + 0.2, y1, z1, 'tin'); break;
      case 'elder': k.box(x0 - (L ? 0 : e), yt, z0 - e, x1 + (R ? 0 : e), y1, z1, 'stone'); if (k.c >= 2) k.box(x0 - (L ? 0 : 0.6), yt + 0.2, z0 - 0.6, x1 + (R ? 0 : 0.6), yt + 0.6, z0 - 0.4, 'glow', { ghost: 1 }); break;
      case 'works': k.box(x0 - (L ? 0 : e), yt, z0 - e, x1 + (R ? 0 : e), y1, z1, 'chitin'); for (let x = x0 + 1; x < x1; x += 3.2) k.turned('x', -24, [x, y1, z0], () => k.box(x, y1 - 0.5, z0 - 0.6, x + 1, y1 + 2.6, z0 + 0.5, 'bone')); break;
      default: k.box(x0 - (L ? 0 : e), yt, z0 - e, x1 + (R ? 0 : e), y1, z1, 'wood2');
    }
  }
  return z0;
}

// a cushion or a bare seat
export function pad(k, x0, y0, z0, x1, y1, z1, o = {}) {
  const m = o.m || 'seat';
  if (k.c === 0 && !o.keep) { k.box(x0 + 0.4, y0, z0 + 0.3, x1 - 0.9, y0 + (y1 - y0) * 0.7, z1 - 0.2, m); if (k.v % 2) k.box(x0 + 2, y0 + (y1 - y0) * 0.7, z0 + 2, x0 + 6, y0 + (y1 - y0) * 0.85, z0 + 5.5, 'cloth2'); return; }
  k.box(x0, y0, z0, x1, y1 - 0.5, z1, m);
  k.box(x0 + 0.6, y1 - 0.5, z0 + 0.6, x1 - 0.6, y1, z1 - 0.6, m);
  if (k.c >= 3 && !o.nopipe) { k.box(x0 - 0.12, y0 + (y1 - y0) * 0.35, z0 - 0.12, x1 + 0.12, y0 + (y1 - y0) * 0.5, z1 + 0.12, 'trim', { ghost: 1 }); }
}

// the back of a seat between x0 and x1, from y0 up to y1, about z (thickness t): slats, a shield, a wheel, a curtain of ribs
export function backrest(k, x0, x1, y0, y1, z, t = 1.4, o = {}) {
  const w = x1 - x0, h = y1 - y0, lean = o.lean ?? 5, mid = (x0 + x1) / 2;
  k.turned('x', lean, [mid, y0, z], () => {
    switch (k.s) {
      case 'iron': k.box(x0, y0, z, x0 + 1.4, y1 - 1, z + t, 'wood'); k.box(x1 - 1.4, y0, z, x1, y1 - 1, z + t, 'wood'); k.box(x0 + 1.4, y0 + h * 0.22, z + 0.1, x1 - 1.4, y1 - 1.6, z + t - 0.1, k.c >= 1 ? 'seat' : 'wood2'); k.box(x0 - 0.3, y1 - 1.6, z - 0.1, x1 + 0.3, y1 - 0.4, z + t + 0.1, 'wood'); k.box(mid - 2, y1 - 0.4, z, mid + 2, y1 + 0.7, z + t, k.c >= 3 ? 'trim' : 'wood'); break;
      case 'sun': k.box(x0, y0, z, x0 + 1.6, y1 - h * 0.25, z + t, 'wood'); k.box(x1 - 1.6, y0, z, x1, y1 - h * 0.25, z + t, 'wood'); k.box(x0 + 1, y1 - h * 0.35, z, x1 - 1, y1 - h * 0.12, z + t, 'wood'); k.box(x0 + 2.6, y1 - h * 0.12, z, x1 - 2.6, y1, z + t, 'wood'); k.box(x0 + 1.6, y0 + 1, z + 0.4, x1 - 1.6, y1 - h * 0.35, z + t - 0.4, k.c >= 1 ? ['m_lattice', '#a9763f'] : 'wood2'); break;
      case 'frost': k.box(x0, y0, z - 0.2, x0 + 2.2, y1, z + t + 0.2, 'wood'); k.box(x1 - 2.2, y0, z - 0.2, x1, y1, z + t + 0.2, 'wood'); k.box(x0 + 2.2, y0 + h * 0.45, z, x1 - 2.2, y1 - 1, z + t, 'wood2'); k.box(x0 + 2.2, y0 + 1, z + 0.2, x1 - 2.2, y0 + h * 0.38, z + t - 0.2, 'wood2'); if (k.c >= 2) for (const x of [x0, x1 - 2.2]) k.box(x + 0.3, y1, z, x + 1.9, y1 + 1.6, z + t, 'wood2'); break;
      case 'verdant': for (let x = x0; x < x1 - 0.5; x += 2.1) k.box(x, y0, z, x + 1.4, y1 - Math.abs(x + 0.7 - mid) * 0.28, z + t, 'wood'); k.box(x0 - 0.2, y0 + h * 0.5, z - 0.2, x1 + 0.2, y0 + h * 0.5 + 0.8, z + t + 0.1, 'wood2'); break;
      case 'aurelian': k.box(x0, y0, z, x0 + 1.3, y1 - 2.4, z + t, 'wood'); k.box(x1 - 1.3, y0, z, x1, y1 - 2.4, z + t, 'wood'); k.box(x0 - 0.6, y1 - 3, z - 0.3, x1 + 0.6, y1, z + t, k.c >= 2 ? 'carved' : 'wood'); if (k.c >= 3) k.box(x0 - 0.8, y1 - 0.5, z - 0.4, x1 + 0.8, y1 + 0.2, z + t + 0.1, 'trim'); k.box(mid - 1, y0, z + 0.2, mid + 1, y1 - 3, z + t - 0.2, 'wood2'); break;
      case 'meridian': k.box(x0 + 0.5, y0 - 1, z + 0.3, x0 + 1.3, y1 - 1, z + 1.1, 'metal'); k.box(x1 - 1.3, y0 - 1, z + 0.3, x1 - 0.5, y1 - 1, z + 1.1, 'metal'); k.box(x0, y0 + h * 0.4, z - 0.4, x1, y1, z + 0.5, k.c >= 1 ? 'seat' : 'white'); break;
      case 'ashen': k.box(x0 + 0.2, y0, z, x0 + 1.5, y1 - 0.8, z + t, 'rust'); k.box(x1 - 1.9, y0, z, x1, y1, z + t, 'wood2'); k.turned('z', 4, [mid, y0, z], () => { k.box(x0, y0 + h * 0.55, z - 0.4, x1, y1 - 0.6, z + 0.4, k.v % 2 ? 'tin' : 'wood'); k.box(x0 + 0.5, y0 + h * 0.18, z - 0.4, x1 - 0.5, y0 + h * 0.42, z + 0.4, 'wood'); }); break;
      case 'stone': k.box(x0, y0, z - 0.2, x1, y1 - 1.6, z + t + 0.4, 'stone'); k.box(x0 + 1.6, y1 - 1.6, z - 0.2, x1 - 1.6, y1, z + t + 0.4, 'stone'); if (k.c >= 1) { k.front(x0 + 2, y0 + 1, x1 - 2, y1 - 2, z - 0.24, k.c >= 2 ? 'trim' : 'seat', [0, 0, 16, 16]); } break;
      case 'neo': k.box(x0, y0, z, x0 + 0.9, y1, z + 0.9, 'wood2'); k.box(x1 - 0.9, y0, z, x1, y1, z + 0.9, 'wood2'); k.box(x0 - 0.4, y1 - 0.9, z - 0.1, x1 + 0.4, y1, z + 1, 'wood2'); k.box(x0 + 0.9, y0 + 1, z + 0.2, x1 - 0.9, y1 - 1.6, z + 0.7, k.c >= 1 ? 'seat' : 'paper'); if (k.c >= 3) k.box(x0 + 0.9, y1 - 1.5, z, x1 - 0.9, y1 - 1.1, z + 0.4, 'glow', { ghost: 1 }); break;
      case 'elder': for (let i = 0; i < 3; i++) k.box(x0 + 0.8 + i, y0 + (h * i) / 3, z, x1 - 0.8 - i, y0 + (h * (i + 1)) / 3 - 0.3, z + t, i === 1 && k.c >= 1 ? 'cloth' : 'wood'); if (k.c >= 2) k.prism(mid, y1 - 0.2, z + t / 2, 1, 0.1, 1.6, 'glow', { n: 6, ghost: 1 }); break;
      case 'works': k.box(mid - 0.8, y0, z + 0.3, mid + 0.8, y1, z + t + 0.4, 'chitin'); for (let i = 0; i < 4; i++) { const y = y0 + 0.8 + (h - 2) * (i / 3.4), r = w / 2 - (i === 3 ? 1.6 : i * 0.25); k.box(mid - r, y, z, mid - 0.8, y + 0.9, z + 0.9, 'bone'); k.box(mid + 0.8, y, z, mid + r, y + 0.9, z + 0.9, 'bone'); k.box(mid - r - 0.3, y - 0.8, z - 0.6, mid - r + 0.6, y + 0.9, z + 0.3, 'bone'); k.box(mid + r - 0.6, y - 0.8, z - 0.6, mid + r + 0.3, y + 0.9, z + 0.3, 'bone'); } break;
      default: k.box(x0, y0, z, x0 + 1.6, y1, z + t, 'wood'); k.box(x1 - 1.6, y0, z, x1, y1, z + t, 'wood');
        for (let i = 0; i < 3; i++) { const y = y0 + 1.2 + i * (h - 2) / 3; if (k.c === 0 && i === 1) continue; k.box(x0 + 1.6, y, z + 0.3, x1 - 1.6, y + (h - 2) / 3 * 0.55, z + t - 0.3, 'wood2'); }
        if (k.c >= 2) for (const x of [x0 + 0.8, x1 - 0.8]) k.prism(x, y1, z + t / 2, 0.8, 0.5, 1, 'wood2', { n: 6 });
    }
  });
}

export function arms(k, x0, x1, y0, y1, z0, z1, o = {}) { // the arms of a seat, inside x0..x1
  const w = o.w || 1.7;
  for (const [a, b, sgn] of [[x0, x0 + w, 1], [x1 - w, x1, -1]]) {
    if ((sgn === 1 && k.L) || (sgn === -1 && k.R)) continue;
    if (o.solid) { k.box(a, y0, z0 + 0.5, b, y1 - 1, z1, o.m || 'seat'); k.roll('z', z0, z1, y1 - 1, (a + b) / 2, w * 0.62, k.c >= 3 && k.s !== 'meridian' ? o.m || 'seat' : o.m || 'seat', { n: 8, near: k.c >= 2 ? 'trim' : undefined }); } else { k.box(a + 0.2, y0, z0 + 0.6, b - 0.2, y1 - 1, z0 + 1.9, 'wood'); k.box(a, y1 - 1, z0, b, y1, z1, 'wood'); }
  }
}
