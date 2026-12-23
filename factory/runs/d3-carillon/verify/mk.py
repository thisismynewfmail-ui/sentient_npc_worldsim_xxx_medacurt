import sys
root, V = sys.argv[1], sys.argv[2]
s = open(root + "/tools/hollow_devices_gallery.mjs").read()
new = r'''
  G.vshots = async (cells3d) => {
    const kind = 'carillon', so = sites[kind].occ, ao = [so.x, so.y, so.z], res = {}, bx = so.x + 0.5, by = so.y, bz = so.z + 0.5;
    const d = () => devAt(ao), v = () => d().vis;
    const st0 = { wedge: 0, muf: 0, scr: 0, call: 3, clue: { drum: [[1, 1, 1, 1, 0, 0], [1, 1, 1, 0, 1, 0], [0, 0, 1, 1, 0, 1]] } };
    const from = (p, t, fov = 45) => { cam.fov = fov; cam.updateProjectionMatrix(); cam.position.set(bx + p[0], by + p[1], bz + p[2]); cam.lookAt(bx + t[0], by + t[1], bz + t[2]); cam.updateMatrixWorld(); };
    const pic = () => { renderer.render(scene, cam); return grab(); };
    const peal = (seq) => hub.onFx({ t: 'fx', kind: 'hollow_peal', pos: [bx, by + 6, bz - 0.5], pat: 'work', seq });
    let cells = [];
    const add = (l) => cells.push({ c: pic(), label: l });
    const flush = (n, cols) => { res[n] = sheet(cells, cols); cells = []; };
    setTile(ao, { st: st0 });
    // sheet 1: parts, day
    setLight(false); step(20);
    from([1.9, 6.4, 3.2], [0, 6.2, -0.5]); step(60); add('crown and ring, day');
    from([1.3, 5.3, 1.6], [0, 5.3, -0.5], 40); step(30); add('hub and striker at rest, day');
    from([0, 1.62, 2.0], [0, 1.2, 0]); step(20); add('player eye at the stand, day');
    from([0, 1.62, 2.0], [0, 5.0, -0.5], 75); step(20); add('player eye looking up, day');
    from([2.6, 1.5, -3.2], [0, 1.2, -0.6]); step(20); add('back of the bulb, day');
    from([-2.6, 3.0, 2.4], [-1.2, 2.9, 0]); step(20); add('tube mouths, day');
    flush('v1_parts_day', 3);
    setLight(true); step(60);
    from([1.9, 6.4, 3.2], [0, 6.2, -0.5]); step(60); add('crown, night');
    from([1.3, 5.3, 1.6], [0, 5.3, -0.5], 40); step(30); add('hub, night');
    from([0, 1.62, 2.0], [0, 1.2, 0]); step(20); add('stand, night');
    from([0, 1.62, 2.0], [0, 5.0, -0.5], 75); step(20); add('looking up, night');
    setTile(ao, { pw: 0 }); step(90); add('looking up, night, pw 0');
    from([5, 3, 5.5], [0, 3.9, -0.5]); step(30); add('8 m, night, pw 0');
    setTile(ao, { pw: 0.85 }); step(90); add('8 m, night, pw .85');
    from([14, 4, 14], [0, 3.9, -0.5], 30); step(40); add('20 m, night (tier ' + d().tierN + ')');
    from([42, 6, 42], [0, 3.9, -0.5], 10); step(40); add('60 m zoomed, night (tier ' + d().tierN + ')');
    flush('v2_night', 3);
    // sheet 3: a peal, night then day, by the stroke; numbers
    const log = [];
    from([3.4, 5.0, 4.0], [0, 4.7, -0.5], 50); step(60);
    const seq = [0, 5, 10, 15, 3, 8]; peal(seq);
    const lum = () => 0;
    for (let i = 0; i < 100; i++) {
      step(1); const V0 = v(), M = V0.M[20].elements, s = V0.s;
      log.push({ f: i, k: V0.k, clock: +s.clock.toFixed(3), front: +s.front.toFixed(2), inner: +V0.pull.uInner.toFixed(2), arm: +s.arm.toFixed(3), hand: [M[12], M[13], M[14]].map((x) => +x.toFixed(3)), lit: Array.from(V0.lit).map((x) => +x.toFixed(2)), wedge: s.wedge });
      if ([4, 5, 6, 12, 18, 19, 31, 45, 70].includes(i)) add('peal night frame ' + i + ' k ' + V0.k + ' t ' + s.clock.toFixed(2));
    }
    flush('v3_peal_night', 3); res.log = log;
    setLight(false); step(60);
    // the hammer at a stroke, day
    const tubeOf = (i) => { const a = i / 16 * Math.PI * 2 + 0.1; return [Math.sin(a) * 1.64, 0, -0.5 + Math.cos(a) * 1.64 * 0.76]; };
    peal([0, 1, 2]); step(5);
    from([1.7, 5.5, 1.6], [0.16, 5.25, 0.5], 35); add('stroke on tube 0, day k ' + v().k);
    step(4); add('4 frames later'); step(4); add('8 frames later'); step(60);
    // states
    setTile(ao, { st: Object.assign({}, st0, { on: false, wedge: 1 }) }); step(90);
    from([1.3, 5.6, 1.6], [0, 5.35, -0.5], 35); add('wedged, day, close');
    from([0, 1.62, 2.0], [0, 5.0, -0.5], 75); add('wedged, from the stand');
    setTile(ao, { st: Object.assign({}, st0, { muf: 0b0010100000100101 }) }); step(90);
    from([3.4, 4.2, 4.0], [0, 4.2, -0.5], 50); add('muffled 0,2,5,11,13, day');
    from([0.9, 4.6, 2.0], [0.16, 4.5, 0.4], 45); add('a muffle close, day');
    setTile(ao, { st: st0 }); step(90); from([0.5, 2.1, 1.3], [0, 1.4, 0], 45); add('drum, right');
    setTile(ao, { st: Object.assign({}, st0, { scr: 1 }) }); step(120); add('drum, scrambled');
    flush('v4_states_day', 3);
    setTile(ao, { st: st0 }); step(60);
    // in the hive's own cells
    for (const [nm, cs] of Object.entries(cells3d)) {
      const G3 = new THREE.Group();
      const mat = new THREE.MeshLambertMaterial({ color: 0x3a332c }), rl = new THREE.MeshLambertMaterial({ color: 0x6b5a48 });
      const solid = cs.filter((c) => c[3] !== '462' && c[3] !== '489'), rail = cs.filter((c) => c[3] === '462');
      const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), mat, solid.length), ir = new THREE.InstancedMesh(new THREE.BoxGeometry(0.25, 1, 0.25), rl, rail.length), m4 = new THREE.Matrix4();
      solid.forEach((c, i) => im.setMatrixAt(i, m4.makeTranslation(bx + c[0], by + c[1] + 0.5 - (c[1] < 0 ? 0.01 : 0), bz + c[2])));
      rail.forEach((c, i) => ir.setMatrixAt(i, m4.makeTranslation(bx + c[0], by + c[1] + 0.5, bz + c[2])));
      G3.add(im, ir); scene.add(G3);
      setLight(false); step(20);
      from([0.6, 1.62, 3.9], [0, 2.6, -0.5], 80); add(nm + ' from the floor'); 
      from([2.9, 4.6, 2.9], [0, 4.6, -0.5], 70); step(20); add(nm + ' from the balcony');
      setLight(true); step(40); add(nm + ' balcony, night');
      from([0.6, 1.62, 3.9], [0, 2.6, -0.5], 80); step(20); add(nm + ' floor, night');
      scene.remove(G3);
    }
    flush('v5_place', 2);
    // every vertex near (static and jointed at rest) against the cells
    const hit = {};
    setLight(false); step(30);
    for (const [nm, cs] of Object.entries(cells3d)) {
      const set = new Map(cs.map((c) => [c[0] + ',' + c[1] + ',' + c[2], c[3]])), cnt = {};
      v().grp.updateMatrixWorld(true);
      const V3 = new THREE.Vector3();
      v().grp.traverse((o) => { const p = o.geometry && o.geometry.attributes.position; if (!p || o.isInstancedMesh) return;
        for (let i = 0; i < p.count; i++) { V3.fromBufferAttribute(p, i).applyMatrix4(o.matrixWorld); const x = V3.x - bx, y = V3.y - by, z = V3.z - bz;
          const k = Math.floor(x + 0.5) + ',' + Math.floor(y) + ',' + Math.floor(z + 0.5), b = set.get(k); if (b && b !== '489') { const c = cnt[k + ':' + b] = cnt[k + ':' + b] || [0, 9, 9]; c[0]++; c[1] = Math.min(c[1], Math.abs(x - Math.floor(x + 0.5))); c[2] = Math.min(c[2], Math.abs(z - Math.floor(z + 0.5))); } } });
      hit[nm] = cnt;
    }
    res.hit = hit;
    return res;
  };
'''
s = s.replace("  // ---------------------------------------------------------------------------------------------- one kind's sheet\n", new + "\n  // one kind's sheet\n", 1)
i = s.index("  for (const k of setup.kinds) {\n    if (wantSheet('device'))")
s = s[:i] + r'''  { const all = JSON.parse(fs.readFileSync(process.env.VCELLS, 'utf8')); const sub = { small: all.small_transport, large: all.large_transport };
    const r = await page.evaluate((c) => window.__G.vshots(c), sub);
    for (const k in r) { if (typeof r[k] === 'string') { write(k + '.png', r[k]); console.log(k); } else fs.writeFileSync(path.join(out, k + '.json'), JSON.stringify(r[k])); }
    console.log([...new Set(errors)].slice(0, 5).join('\n')); await browser.close(); srv.close(); return; }
''' + s[i:]
open(root + "/tools/v_shots.mjs", "w").write(s)
