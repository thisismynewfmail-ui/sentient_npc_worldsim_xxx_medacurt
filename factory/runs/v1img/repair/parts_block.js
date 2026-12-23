  parts(q) {
    const far = q < 1, hero = q >= 0.7;
    const resin = [], chitin = [], bone = [], cart = far ? bone : [], sinew = far ? chitin : [], glow = [];
    // the back-shell: one thick sheet of ribbed resin behind her, a U open at its front, its foot on the floor
    resin.push(cocoonShellGeo(q));
    // ribs of chitin round its back, clasping its lips (the shell's bones, holding the resin): three round the low middle,
    // three round each tower
    const rib = (y, x0, x1, endL, endR) => {
      const pts = [];
      if (endL) pts.push([x0 + 0.03, y + 0.01, coZin(x0 + 0.03, y) - 0.006], [x0 - 0.016, y + 0.006, CO_ZE + 0.03]);
      for (let k = 0; k <= 8; k++) { const x = x0 + (x1 - x0) * k / 8; pts.push(coOn(x, y - 0.012 * Math.sin(k / 8 * Math.PI), 0.012)); }
      if (endR) pts.push([x1 + 0.016, y + 0.006, CO_ZE + 0.03], [x1 - 0.03, y + 0.01, coZin(x1 - 0.03, y) - 0.006]);
      chitin.push(sweep(pts, (t) => 0.034 * (0.78 + 0.22 * Math.sin(Math.PI * t)), { profile: FLAT(0.32), up: [0, 1, 0], radial: hero ? 7 : 4, segs: hero ? 12 : 5, cap: true, q }));
    };
    for (const y of [0.2, 0.42, 0.62]) rib(y, -coHalfW(y), coHalfW(y), true, true);
    for (const y of far ? [1.1, 1.55] : [1.05, 1.35, 1.62]) for (const s of [-1, 1]) { const w = coHalfW(y), x0 = coWallX(y) + 0.012; rib(y, s < 0 ? -w : x0, s < 0 ? -x0 : w, s < 0, s > 0); }
    // the tracks: a knuckled chitin conduit up each lip (the bands' roots in it), running on into the tower's horn; a seam
    // of the hive's light in the groove beside it, on the inner face
    for (const s of [-1, 1]) {
      const pts = [];
      for (let k = 0; k <= 10; k++) { const y = 0.05 + 1.67 * k / 10; pts.push([s * (coHalfW(y) + 0.014), y, CO_TZ]); }
      chitin.push(tube(pts, 0.029, 0.025, { radial: 8, knot: 0.11, cap: true }));
      chitin.push(sweep(coHorn(s), (t) => 0.028 * (1 - 0.82 * Math.pow(t, 0.9)), { radial: hero ? 8 : 5, segs: hero ? 12 : 5, cap: true, q, knot: hero ? 0.09 : 0 }));
      if (!far) glow.push(tube(pts.map((p) => { const x = p[0] - s * 0.026; return [x, p[1], coZin(x, p[1]) - 0.003]; }), 0.0045, 0.0045, { radial: 4, cap: true }));
      // the tower's crest: a knot of bone where the track turns into the horn
      bone.push(boneKnot([s * 0.625, 1.75, 0.25], 0.05, { seed: s > 0 ? 7 : 9, lobes: 5, q: q * 0.6 }));
      // the foot: the low middle's root flaring into the floor behind her
      chitin.push(rootFlare([s * 0.3, 0, 0.53], [0, 1, 0], 0.07, { h: 0.22, spread: 2.4, roots: 0, seg: 12, nv: 6, q }));
      // spines down the tower's outer edge, raking back (the shell's own dorsal row)
      for (let k = 0; k < (far ? 2 : 5); k++) {
        const y = 0.95 + 0.17 * k * (far ? 2 : 1), w = coHalfW(y), z = CO_ZE + 0.07, len = 0.09 + 0.03 * Math.sin(k * 1.7);
        chitin.push(sweep([[s * (w + 0.02), y, z], [s * (w + 0.06), y + 0.02, z + len * 0.6], [s * (w + 0.08), y + 0.035, z + len]], (t) => 0.016 * (1 - 0.85 * t),
          { radial: hero ? 5 : 3, segs: hero ? 4 : 2, cap: true, q }));
      }
    }
    // the spine: a cartilage core in rings, vertebrae of bone along it (their processes raking back, away from her), a
    // ligament of sinew down their backs; where it leaves the low middle at the notch a flat plate of bone welds it to the
    // notch's floor (seen through the open notch it reads as a joint, not a bulb), clamped where it rises free and again
    // higher (the clamps' lugs to its sides)
    cart.push(ribTube(CO_SPINE, (t) => 0.066 * (1 - 0.3 * t), { ribs: 7, ribAmp: 0.16, radial: hero ? 6 : 4, q, cap: true }));
    bone.push(vertebralArch(CO_SPINE, { pitch: 0.25, vert: { r: 0.078 }, scale: (t) => 1.1 - 0.35 * t, back: [0, 0, 1], q: Math.min(q, 0.6) }));
    sinew.push(sweep(CO_SPINE.map((p) => [p[0], p[1], p[2] + 0.11]), 0.012, { radial: 4, segs: hero ? 10 : 4, cap: true, q }));
    bone.push(boneKnot([0, CO_NOTCH + 0.005, 0.53], 0.075, { seed: 13, lobes: 7, sx: 2.0, sy: 0.4, sz: 1.2, q: q * 0.7 }));
    if (!far) bone.push(boneClamp(CO_SPINE, 0.32, 0.06, { q, up: [0, 0, 1] }));
    bone.push(boneClamp(CO_SPINE, 0.62, 0.05, { q, up: [0, 0, 1] }));
    if (hero) sinew.push(tendonWrap(CO_SPINE, 0.06, 0.18, 0.06, { turns: 3, q }));
    // its ribs: out from it to the towers' backs, bowed backward behind her head and hair, knotted where they weld on
    for (const [ys, xt, yt] of CO_COSTAE) for (const s of [-1, 1]) {
      const zs = coSpineZ(ys), zt = coZout(s * xt, yt) + 0.012;
      const pts = [[s * 0.03, ys, zs + 0.02], [s * 0.14, ys - 0.004, zs + 0.004], [s * (0.3 * xt + 0.12), ys - 0.02, zs - 0.03], [s * (xt - 0.07), yt + 0.012, zt + 0.06], [s * xt, yt, zt]];
      bone.push(sweep(pts, (t) => 0.024 * (1 - 0.35 * t), { profile: FLAT(0.45), up: [0, 1, 0], radial: hero ? 6 : 4, segs: hero ? 10 : 4, cap: true, q }));
      if (!far) bone.push(boneKnot([s * xt, yt, zt - 0.004], 0.03, { seed: 40 + Math.round(ys * 10) + (s > 0 ? 1 : 0), lobes: 4, sx: 1.2, sy: 1.4, sz: 0.7, q: q * 0.5 }));
    }
    // the crest: the spine's end splayed into seven chitin spurs fanned above and behind her head, a web of cartilage
    // between their roots, a plate of bone where they meet (flat: no knob)
    bone.push(boneKnot(CO_CROWN, 0.06, { seed: 21, lobes: 6, sx: 1.7, sy: 0.6, sz: 0.7, q: q * 0.7 }));
    const c = CO_CROWN, spur = [];
    CO_SPURS.forEach(([dx, dy, dz], k) => {
      const p = [[c[0] + dx * 0.12, c[1] + dy * 0.12, c[2]], [c[0] + dx * 0.5, c[1] + dy * 0.55, c[2] + 0.04 + dz * 0.5], [c[0] + dx, c[1] + dy, c[2] + 0.06 + dz]];
      spur.push(p);
      chitin.push(sweep(p, (t) => (k === 3 ? 0.04 : 0.036) * (1 - 0.9 * Math.pow(t, 0.8)), { radial: hero ? 6 : 4, segs: hero ? 9 : 4, cap: true, q, aK: k }));
    });
    if (!far) for (let k = 0; k + 1 < spur.length; k++) {
      const a = spur[k], b = spur[k + 1], cut = (p) => [p[0][0], p[0][1], p[0][2]], mid = (p) => [p[0][0] + (p[1][0] - p[0][0]) * 0.9, p[0][1] + (p[1][1] - p[0][1]) * 0.9, p[0][2] + (p[1][2] - p[0][2]) * 0.9];
      cart.push(webbing([cut(a), mid(a)], [cut(b), mid(b)], { nu: 5, nv: 3, sag: 0.025, sagDir: [0, -0.3, 1] }));
    }
    // the floor: tendrils from the low middle's foot gripping the deck round it, behind and beside her (never under her feet
    // or a hem)
    for (let k = 0; k < (far ? 3 : 6); k++) {
      const a = Math.PI * (0.08 + 0.84 * k / ((far ? 3 : 6) - 1)), r0 = 0.3, ca = -Math.cos(a), sa = Math.sin(a);
      const pts = [[ca * r0 * 0.9, 0.05, 0.47 + sa * 0.06], [ca * (r0 + 0.2), 0.03, 0.49 + sa * 0.18], [ca * (r0 + 0.42), 0.012, 0.47 + sa * 0.34], [ca * (r0 + 0.55), 0.004, 0.45 + sa * 0.44]];
      (k % 2 ? sinew : chitin).push(sweep(pts, (t) => 0.034 * (1 - 0.8 * t), { radial: hero ? 6 : 4, segs: hero ? 8 : 4, cap: true, q, up: [0, 1, 0] }));
    }
    return { base: { resin, chitin, bone, cart, sinew, glow } };
  },
