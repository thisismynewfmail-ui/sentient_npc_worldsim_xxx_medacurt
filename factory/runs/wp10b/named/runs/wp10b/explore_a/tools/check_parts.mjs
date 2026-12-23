// quick validity check of every generator (the core of tests/test_hollow_biomech.py)
const B = await import(process.argv[2] + '/js/hollow/biomech.js');
const THREE = await import(process.argv[3]);
const P = (...a) => a;
const S = [[0, 0, 0], [0.5, 0.6, 0.2], [1.0, 0.3, -0.4], [1.6, 1.0, 0.1], [2.2, 0.5, 0.6]];
const gens = {
  sweep: (q) => B.sweep(S, 0.05, { q, cap: true }),
  sweepClosed: (q) => B.sweep(B.pathArc([0, 1, 0], 0.6, 0, Math.PI * 2, 24), 0.05, { closed: true, q, profile: B.RIBBED(6, 0.2) }),
  ribTube: (q) => B.ribTube(S, 0.08, { q }),
  vertebra: (q) => B.vertebra({ q }),
  vertebralArch: (q) => B.vertebralArch([[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]], { q }),
  ribCage: (q) => B.ribCage({ q }),
  ribCageZ: (q) => B.ribCage({ q, axis: 'z' }),
  sac: (q) => B.sac({ q, r: [0.3, 0.5, 0.3], lobes: [[1.2, 0.5, 0.2, 0.4]], pinch: [[0.6, 0.2]] }),
  sacVeins: (q) => B.sac({ q, veins: 6 }).veins,
  pistonBody: (q) => B.piston({ q }).body, pistonRod: (q) => B.piston({ q }).rod, pistonGasket: (q) => B.piston({ q }).gasket,
  bellows: (q) => B.bellowsGeo({ q }),
  vesselGlass: (q) => B.vessel({ q }).glass, vesselFluid: (q) => B.vessel({ q }).fluid, vesselCap: (q) => B.vessel({ q }).cap,
  ringTube: (q) => B.ringTube(1, 0.042, { q }),
  glandBulb: (q) => B.gland({ q }).bulb, glandDuct: (q) => B.gland({ q }).duct,
  tendril: (q) => B.tendril({ q }),
  tendrilBundle: (q) => B.tendrilBundle([0, 0, 0], [[0.5, 1, 0], [-0.4, 0.9, 0.3], [0.1, 1.2, -0.5]], { q }),
  plates: (q) => B.plates(B.pathArc([0, 0.5, 0], 0.62, 0, Math.PI * 2, 36), { q, closed: true, n: 36, curl: 0.6 }),
  spar: (q) => B.spar([0, 0, 0], [0.3, 1.2, 0.1], { q }),
  cable: (q) => B.cable([[0, 0, 0], [1, 0.2, 0], [2, 0, 0.3]], { q }),
  cableSheath: (q) => B.cable([[0, 0, 0], [1, 0.2, 0], [2, 0, 0.3]], { q, sheath: 0.3 }).sheath,
  glyphBand: (q) => B.glyphBand(1.05, 0.3, { q }), glyphFlat: (q) => B.glyphBand(1.05, 0.3, { q, flat: true }),
  lampBulb: (q) => B.lamp({ q }).bulb, lampCore: (q) => B.lamp({ q }).core, lampCage: (q) => B.lamp({ q, stalk: 0.3 }).cage,
  capsuleShell: (q) => B.capsule({ q }).shell, capsuleHatch: (q) => B.capsule({ q }).hatch, capsulePad: (q) => B.capsule({ q }).pad, capsuleRim: (q) => B.capsule({ q }).rim,
  irisBlade: (q) => B.iris({ q }).blade, irisRing: (q) => B.iris({ q }).ring,
  filaments: (q) => B.filaments([[[0, 0, 0], [0.1, 0.3, 0], [0, 0.6, 0.1]], [[0, 0, 0], [-0.1, 0.4, 0.05]]], { q }),
  coral: (q) => B.coral({ q }),
  horn: (q) => B.horn([[0, 0, 0], [0, 0.2, -0.1], [0, 0.3, -0.4]], { q }),
  armSeg: (q) => B.armChain(3, 1.2, { q }).seg,
  ribArch: (q) => B.ribArch(2.2, 2.6, 1.2, { q }),
};
for (const t of Object.keys(B.SEAT_DEFS)) { gens['seat_' + t + '_frame'] = (q) => B.seatGeo(t, { q }).frame; gens['seat_' + t + '_pad'] = (q) => B.seatGeo(t, { q }).pad; }
gens.seat_couch_back = (q) => B.seatGeo('couch', { q }).back;
gens.seatRow = (q) => B.seatRow('stool', 4, 0.7, { q }).frame;
const out = {}, bad = [];
const A = new THREE.Vector3(), Bv = new THREE.Vector3(), C = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), fn = new THREE.Vector3(), vn = new THREE.Vector3();
for (const [name, fnc] of Object.entries(gens)) {
  for (const q of [1, 0.45]) {
    let g;
    try { g = fnc(q); } catch (e) { bad.push(name + '@' + q + ': threw ' + e.stack.split('\n').slice(0, 3).join(' | ')); continue; }
    const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv, idx = g.index;
    const r = { v: p.count, tris: idx ? idx.count / 3 : p.count / 3, attrs: Object.keys(g.attributes).filter((k) => k[0] === 'a').join(',') };
    let fin = true, unit = true, uvf = true, tOk = true, wOk = true, inR = true;
    for (let i = 0; i < p.array.length; i++) if (!Number.isFinite(p.array[i])) fin = false;
    for (let i = 0; i < p.count; i++) { const l = Math.hypot(n.getX(i), n.getY(i), n.getZ(i)); if (Math.abs(l - 1) > 1e-3) unit = false; }
    for (let i = 0; i < uv.array.length; i++) if (!Number.isFinite(uv.array[i])) uvf = false;
    if (g.attributes.aT) for (const v of g.attributes.aT.array) if (!(v >= -1e-6) || (!/cable/.test(name) && v > 1 + 1e-6)) tOk = false;
    if (g.attributes.aW) for (const v of g.attributes.aW.array) if (!(v >= -1e-6 && v <= 1 + 1e-6)) wOk = false;
    if (idx) for (const v of idx.array) if (v >= p.count) inR = false;
    // winding: the share of triangles whose face normal agrees with their vertices' normals
    let agree = 0, tot = 0;
    if (idx) for (let t = 0; t < idx.count; t += 3) {
      const a = idx.array[t], b = idx.array[t + 1], c = idx.array[t + 2];
      A.fromBufferAttribute(p, a); Bv.fromBufferAttribute(p, b); C.fromBufferAttribute(p, c);
      fn.crossVectors(e1.subVectors(Bv, A), e2.subVectors(C, A));
      if (fn.lengthSq() < 1e-14) continue;
      vn.fromBufferAttribute(n, a).add(e1.fromBufferAttribute(n, b)).add(e2.fromBufferAttribute(n, c));
      tot++; if (fn.dot(vn) > 0) agree++;
    }
    r.wind = tot ? +(agree / tot).toFixed(3) : 1;
    if (!fin || !unit || !uvf || !tOk || !wOk || !inR) bad.push(name + '@' + q + ': ' + JSON.stringify({ fin, unit, uvf, tOk, wOk, inR }));
    if (r.wind < 0.97) bad.push(name + '@' + q + ': winding ' + r.wind);
    out[name + '@' + q] = r;
  }
}
for (const [k, r] of Object.entries(out)) console.log(k.padEnd(26), String(r.v).padStart(6), 'v', String(r.tris).padStart(6), 't  wind', r.wind, ' ', r.attrs);
console.log('BAD:', bad.length ? '\n' + bad.join('\n') : 'none');
