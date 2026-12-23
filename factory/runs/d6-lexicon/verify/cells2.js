  { const orig2 = G.sheet; G.sheet = async (kind) => {
    const so = sites[kind].occ, ao = [so.x, so.y, so.z], cells = [], notes = [], K = DV.kindDef(kind);
    const at = (x, y, z) => [so.x + 0.5 + x, so.y + y, so.z + 0.5 + z];
    const r = await orig2(kind);
    const st = { on: true, it: 'iron_knife', rt: -1, q: 6, salt: 0 };
    const c = (label, v, d, az, el, n = 90) => { cells.push({ c: shot(at(...v), d, az, el, n), label }); };
    setTile(ao, { st, pw: 0.85 }); setLight(true); c('running, night', [0, 1.75, -0.2], 5.2, 0.55, 0.1);
    setTile(ao, { st: Object.assign({}, st, { broken: true, on: false }) }); c('st.broken, night', [0, 1.75, -0.2], 5.2, 0.55, 0.1, 200);
    setTile(ao, { st: Object.assign({}, st, { jam: true, on: false }) }); c('st.jam, night', [0, 1.75, -0.2], 5.2, 0.55, 0.1, 200);
    setTile(ao, { st }); setLight(false); c('10 m day', [0, 1.75, -0.2], 10, 0.5, 0.1); c('30 m day', [0, 1.75, -0.2], 30, 0.5, 0.12);
    // how far each named point of a unit's hand is from the machine
    const d = devAt(ao), V3 = new THREE.Vector3(), dist = {};
    d.vis.grp.updateMatrixWorld(true);
    for (const [j, row] of Object.entries(K.service)) {
      const p = new THREE.Vector3(...at(...row[1])); let best = 9; const kg = D._kg(d.kv), g0 = kg.base;
      for (const m in g0) { const a = g0[m].attributes.position; for (let i = 0; i < a.count; i++) { V3.fromBufferAttribute(a, i).add(new THREE.Vector3(so.x + 0.5, so.y, so.z + 0.5)); const q = V3.distanceTo(p); if (q < best) best = q; } }
      dist[j] = +best.toFixed(3);
      if (j === 'unjam' || j === 'repair') {
        const wk = mkPerson(data.units.wright, kind + '_w_' + j, null, { anim: 'work', al: 1, cst: 'wright', expr: ['neutral', 0], pose: null, tend: { k: kind, j, at: ao.slice() } }, null);
        workers[kind + j] = wk; wk.pos = [p.x + 0.1, FLOOR, p.z - 0.6]; wk.yaw = Math.PI; wk.obj.position.set(...wk.pos); wk.obj.rotation.y = wk.yaw;
        setLight(false); c('chore ' + j, [0.7, 1.1, -1.5], 2.6, 1.3, 0.2, 60); game.entities.map.delete(wk.id); wk.obj.visible = false;
      }
    }
    notes.push('hand points to nearest static vertex: ' + JSON.stringify(dist));
    r.png = sheet(cells, 4); r.info.vnotes = notes; return r;
  }; }
