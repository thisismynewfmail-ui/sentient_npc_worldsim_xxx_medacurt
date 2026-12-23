// Explorer C's stand-in for halls.js' hub part: builds the GREAT table's halls with halls_core.js and hangs their meshes in the scene (B's Halls class replaces it at the merge).
export async function makeDriver(C, web, opt = {}) {
  const { THREE, game, world } = C;
  const u = (p) => 'file://' + web + '/js/' + p;
  const K = await import(u('hollow/halls_core.js')), G = await import(u('hollow/halls_great.js')), BM = await import(u('hollow/bmat.js')), DV = await import(u('hollow/devices.js')), DK = await import(u('hollow/decks.js'));
  const hub = game.hollow, P = [...hub.plans.values()][0];
  const frame = K.hiveFrame(P), table = K.classTable(game.reg.blocks), S = hub.devices.S.m;
  const root = new THREE.Group(); root.name = 'hollow-halls'; frame.place(root); game.scene.add(root); root.updateMatrixWorld(true);
  const kindOf = (id) => { const n = game.reg.blocks[id] && game.reg.blocks[id].name; return n && n.startsWith('hdev_') ? n.slice(5) : null; };
  const find = (id) => { if (G.GREAT[id]) return G.GREAT[id]; for (const k in G.GREAT) if (k.endsWith('*') && id.startsWith(k.slice(0, -1))) return G.GREAT[k]; return null; };
  const plaques = DK.junctions ? DK.junctions(P) : [];
  const D = { root, P, frame, halls: new Map(), errs: [], K, G };
  const T1 = (geo, mat, dv, name, places, n) => {
    // (an InstancedMesh: of one with plain per-vertex iA/iC, or of a module's places / a kit's copies)
    const m = new THREE.InstancedMesh(geo, mat, n);
    if (Array.isArray(places)) places.forEach((q, i) => m.setMatrixAt(i, q)); else if (places) m.instanceMatrix.array.set(places); else m.setMatrixAt(0, new THREE.Matrix4());
    m.instanceMatrix.needsUpdate = true;
    m.userData.dv = dv; m.onBeforeRender = BM.APPLY; m.name = name; m.matrixAutoUpdate = false; m.updateMatrix();
    m.computeBoundingSphere(); m.frustumCulled = true;
    return m;
  };
  const LITS = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'resin', 'cart']);
  D.time = 0;
  D.build = (ids, q = 1) => {
    const t0 = Date.now();
    for (const id of ids) {
      const rec = P.halls.find((h) => h.id === id), fn = find(id);
      if (!rec || !fn) { D.errs.push('no ' + id); continue; }
      const old = D.halls.get(id); if (old) { for (const m of old.meshes) { root.remove(m); m.geometry.dispose(); } }
      const t1 = performance.now(), T0 = process.hrtime.bigint();
      const box = frame.box(rec.box), cells = new K.Cells(world, table, frame, box, opt.pad || 3);
      for (const _ of cells.read()); /* eslint-disable-line */
      const h = K.shapeHall(rec, cells, box), mask = new K.Mask(cells);
      Object.assign(h, { id, kind: rec.kind, deck: rec.deck, P, frame, cells, mask, seed: K.hashKey(id), q, low: q < 0.7 });
      h.rnd = K.seeded(h.seed);
      // walked cells: from every open floor cell of the hall's own box at its feet
      const seeds = []; for (let x = box[0]; x <= box[3]; x++) for (let z = box[2]; z <= box[5]; z++) for (const y of new Set([h.feet, ...(opt.feet || [])])) seeds.push([x, y, z]);
      for (const _ of mask.walk(h.feet, seeds)); /* eslint-disable-line */
      for (const [x, y, z, bid, meta] of cells.dev) { mask.box(x, y, z, x + 1, y + 1, z + 1, K.WHY.DEVICE); const k = kindOf(bid); if (k && DV.kindMeta) { try { const M = DV.kindMeta(k), f = ((meta & 3) - P.rot + 4) & 3; if (M && M.pick) K.maskBody(mask, [x, y, z], f, M.pick.map((b) => b.slice(0, 6))); } catch (e) { /* a kind this browser does not draw */ } } }
      for (const r of P.runs) { const pts = r.pts.map((p) => frame.toLocal(p)), R = r.type === 'trachea' ? 1.0 + 0.05 : Math.max(0.16, (r.r || 0.2) + 0.05); for (let i = 0; i + 1 < pts.length; i++) mask.rod(pts[i], pts[i + 1], R, K.WHY.RUN); }
      for (const j of plaques) { const at = j.at && frame.toLocal(j.at); if (at) mask.box(at[0] - 0.85, at[1] - 0.45, at[2] - 0.85, at[0] + 0.85, at[1] + 0.35, at[2] + 0.85, K.WHY.PLAQUE); }
      for (const t of P.tanks || []) { const b = frame.box(t.box); mask.box(b[0], b[1], b[2], b[3] + 1, b[4] + 1, b[5] + 1, K.WHY.TANK); }
      for (const b of P.buds || []) { const a = frame.toLocal([b.a[0] + 0.5, b.a[1], b.a[2] + 0.5]); mask.box(a[0] - 0.9, a[1], a[2] - 0.9, a[0] + 0.9, a[1] + 1.4, a[2] + 0.9, K.WHY.BUD); }
      const B = new K.Builder(h, cells, mask, { q });
      let n = 0;
      try { for (const _ of fn(B, h)) n++; } catch (e) { D.errs.push(id + ': ' + (e.stack || e)); console.log('BUILD ERROR', id, e.stack); }
      const meshes = [];
      const mk = (name, geo, places, cnt, key) => {
        const base = name.split(':')[0], lit = LITS.has(base);
        let m;
        const dv = lit ? { uLL: new THREE.Vector3(0, 0.6, 1), uGlowC: new THREE.Color(0.3, 1, 0.5), uGlowI: 0, uFloorY: -1e4 } : { uColor: new THREE.Color(1, 1, 1), uI: 1 };
        const mat = lit ? S.mv(base, 'BATCH') : base === 'glow' ? S.mv('glow', 'BATCH') : S.mv(base, 'BATCH');
        m = T1(geo, mat, dv, id + ':' + (key || name), places, cnt);
        m.userData.hall = id;
        root.add(m); meshes.push(m); m.updateMatrixWorld(true);
        return m;
      };
      for (const _ of B.finish(mk)) n++;
      const ms = Number(process.hrtime.bigint() - T0) / 1e6;
      D.halls.set(id, { meshes, meter: B.meter, h });
      console.log('hall', id, JSON.stringify(Object.assign({}, B.meter, { ms: Math.round(ms), steps: n, dirty: undefined })), 'why', JSON.stringify(B.meter.why));
    }
    D.buildMs = Date.now() - t0;
    return D;
  };
  // the draws and triangles in the camera's view
  D.count = (cam) => {
    const F = new THREE.Frustum().setFromProjectionMatrix(new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorld.clone().invert()));
    let d = 0, t = 0; const by = {};
    root.traverse((o) => { if (!o.isMesh || !o.visible || !F.intersectsObject(o)) return; const n = (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3 * o.count; d++; t += n; const k = o.userData.hall; by[k] = (by[k] || 0) + n; });
    return { draws: d, tris: Math.round(t), by };
  };
  return D;
}
