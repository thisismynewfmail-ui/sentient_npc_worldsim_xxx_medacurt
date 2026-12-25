import re
s=open('tools/vgal.mjs').read()
inj=r"""
  G.probe = async (cells, cols) => {
    const kind = 'palate', so = sites[kind].occ, se = sites[kind].emp, res = [], info = [];
    let id = 0;
    for (const c of cells) {
      const site = c.empty ? se : so, at = [site.x, site.y, site.z];
      const e = people.find((q) => q.raw && q.raw.at && q.raw.at[0] === so.x && q.raw.at[2] === so.z);
      let ee = e;
      if (c.app) {
        if (e) { people.splice(people.indexOf(e), 1); e.obj.visible = false; }
        ee = mkPerson(c.app, e.id, Object.assign({}, e.raw), null, null); people.push(ee); ee.tmp = 1;
      }
      if (ee) { Object.assign(ee.raw, { m: 'endure', sg: 0, sa: 0.15 }, c.hold || {}); }
      const base = JSON.parse(JSON.stringify(meta[kind].demo.st));
      setLight(!!c.night);
      setTile(at, Object.assign({ pw: 0.85, f: 0, st: Object.assign(base, c.st || {}), cfg: Object.assign({ glow: '#5dff8a' }, c.cfg || {}) }, c.tile || {}));
      look([at[0] + 0.5 + (c.t ? c.t[0] : 0), at[1] + (c.t ? c.t[1] : 1.4), at[2] + 0.5 + (c.t ? c.t[2] : 0.3)], c.d || 5.4, c.az === undefined ? 0.35 : c.az, c.el === undefined ? 0.1 : c.el);
      step(c.n || 150);
      const dev = devAt(at), v = dev.vis;
      // the arm against the person's meshes: points of the skinned bones inside a closed mesh box (own joint frame)
      if (c.noweb) dev.vis.grp.traverse((o) => { if (o.userData.dv === v.web) o.visible = false; });
      if (c.webfirst) dev.vis.grp.traverse((o) => { if (o.userData.dv === v.web) o.renderOrder = -1; });
      const row = { label: c.label, kv: dev.kv, ui: glows(dev).map(([o, k]) => +(+o[k]).toFixed(3)), glowK: +dev.glowK.toFixed(3) };
      if (ee && !c.empty && v && v.wrist) {
        const pts = [], a = [0.98, 1.3, -0.24], seg = (p, q, r, nm) => { for (let i = 0; i <= 20; i++) pts.push([nm, p.x + (q.x - p.x) * i / 20, p.y + (q.y - p.y) * i / 20, p.z + (q.z - p.z) * i / 20, r]); };
        const sh = new THREE.Vector3(...a); seg(sh, v.elbow, 0.036, 'L1'); seg(v.elbow, v.wrist, 0.027, 'L2'); seg(v.wrist, v.tip, 0.01, 'cup');
        ee.model.group.updateMatrixWorld(true); dev.vis.grp.updateMatrixWorld(true);
        const P = new THREE.Vector3(), hits = {}; let best = 9;
        const W0 = new THREE.Vector3(); ee.model.j.head.localToWorld(W0.set(0, 1, -5.6)); const Lp = new THREE.Vector3(); D._toLocal(dev, W0, Lp);
        row.lips = [Lp.x, Lp.y, Lp.z].map((q) => +q.toFixed(3)); row.tip = [v.tip.x, v.tip.y, v.tip.z].map((q) => +q.toFixed(3)); row.gap = +(v.tip.distanceTo(Lp)).toFixed(3); row.near = +v.s.near.toFixed(2);
        row.wrist = v.wrist.toArray().map((q) => +q.toFixed(3)); row.elbow = v.elbow.toArray().map((q) => +q.toFixed(3));
        const M = new THREE.Matrix4(), rc = new THREE.Raycaster(), Q = new THREE.Vector3();
        const toW = (x, y, z) => { P.set(x, y, z).applyMatrix4(dev.vis.grp.matrixWorld); return P; };
        const meshes = []; ee.model.group.traverse((o) => { if (o.isMesh && o.visible && o.geometry && o.geometry.attributes.position) meshes.push(o); });
        row.meshes = meshes.map((m) => m.type + ':' + m.geometry.attributes.position.count); for (const m of meshes) { const p = m.geometry.attributes.position, o = new Float32Array(p.count * 3), t = new THREE.Vector3(); if (m.skeleton) m.skeleton.update(); for (let i = 0; i < p.count; i++) { m.getVertexPosition(i, t); o[i * 3] = t.x; o[i * 3 + 1] = t.y; o[i * 3 + 2] = t.z; } m._cv = o; }
        for (const [nm, x, y, z, r] of pts) {
          toW(x, y, z); let inside = false;
          for (const m of meshes) {
            M.copy(m.matrixWorld).invert(); Q.copy(P).applyMatrix4(M);
            // odd crossings along two directions
            let ok = 0;
            for (const dir of [[0.31, 0.9, 0.29], [-0.6, 0.2, 0.77], [0.7, -0.5, -0.5]]) {
              const o = Q, g = m.geometry, p = g.attributes.position, ix = g.index, n = ix ? ix.count : p.count; let cnt = 0;
              const ray = new THREE.Ray(o.clone(), new THREE.Vector3(...dir).normalize()), A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3(), H2 = new THREE.Vector3();
              for (let i = 0; i < n; i += 3) { const cv = m._cv; const f = (k) => (ix ? ix.getX(i + k) : i + k); A.fromArray(cv, f(0) * 3); B.fromArray(cv, f(1) * 3); C.fromArray(cv, f(2) * 3); if (ray.intersectTriangle(A, B, C, false, H2)) cnt++; }
              if (cnt % 2) ok++;
            }
            if (ok >= 3) { inside = true; hits[nm + ':' + (m.name || (m.parent && m.parent.name) || meshes.indexOf(m))] = (hits[nm + ':' + (m.name || (m.parent && m.parent.name) || meshes.indexOf(m))] || 0) + 1; }
          }
        }
        row.hits = hits;
      }
      info.push(row);
      renderer.render(scene, cam); res.push({ c: grab(), label: c.label });
      if (c.app) { ee.obj.visible = false; scene.remove(ee.obj); people.splice(people.indexOf(ee), 1); game.entities.map.set(e.id, e); game.entities.apps.set(e.id, data.women[0].app); people.push(e); e.obj.visible = true; }
    }
    return { png: sheet(res, cols), info };
  };
"""
mark="  // ---------------------------------------------------------------------------------------------- one kind's sheet"
assert s.count(mark)==1
s=s.replace(mark,inj+mark)
drv="""  if (args.probe) {
    for (const f of String(args.probe).split(',')) {
      const spec = JSON.parse(fs.readFileSync(f, 'utf8'));
      const r = await page.evaluate(([c, n]) => window.__G.probe(c, n), [spec.cells, spec.cols || 3]);
      write(path.basename(f, '.json') + '.png', r.png);
      for (const i of r.info) console.log(JSON.stringify(i));
    }
    console.log('errors ' + JSON.stringify(errors.slice(0, 10)));
    await browser.close(); srv.close(); process.exit(0);
  }
"""
m2="  for (const k of setup.kinds) {\n    if (wantSheet('device')) {"
assert s.count(m2)==1
s=s.replace(m2,drv+m2)
open('tools/vprobe.mjs','w').write(s)
