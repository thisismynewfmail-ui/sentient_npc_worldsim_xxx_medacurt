s=open('tools/hollow_devices_gallery.mjs').read()
s=s.replace("sites[kind] = { occ: placeDevice(kind, i, x, 8, true), emp: placeDevice(kind, i, x, 8 + SP, false) };","{ const gx = meta[kind].demo && meta[kind].demo.g ? { g: JSON.parse(JSON.stringify(meta[kind].demo.g)) } : {}; sites[kind] = { occ: placeDevice(kind, i, x, 8, true, gx), emp: placeDevice(kind, i, x, 8 + SP, false, gx) }; }")
mine=r'''
    {
      const dv = dev0(), cx = dv.ox !== undefined ? dv.ox : so.x + 0.5, cz = dv.oz !== undefined ? dv.oz : so.z + 0.5, cy = dv.oy !== undefined ? dv.oy : so.y;
      info.notes.push('origin ' + [cx, cy, cz].join(','));
      const P = (x, y, z) => { const p = new THREE.Vector3(x, y, z); D._toWorld(dv, p); return p; };
      const cam2 = (from, to, n) => { for (let q = 0; q < n; q++) { const a = P(...from), b = P(...to); cam.position.copy(a); cam.lookAt(b); cam.updateMatrixWorld(); step(1); } renderer.render(scene, cam); return grab(); };
      const swap = (h, style, bottom, m, sg) => {
        const i = people.findIndex((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z), e = people[i];
        scene.remove(e.obj); people.splice(i, 1);
        const app = JSON.parse(JSON.stringify(data.women[0].app)); app.h = h; app.hairstyle.style = style; app.hairstyle.length = 'long'; app.seed += Math.round(h * 100);
        if (bottom) { delete app.outfit.outer_bottom; app.outfit[bottom[0]] = Object.assign({}, data.women[0].app.outfit.outer_top, { k: bottom[1], slot: bottom[0], col: bottom[2] }); if (bottom[0] === 'dress') delete app.outfit.outer_top; }
        const hold = Object.assign({}, e.raw, { m, sg: sg || 0 });
        const e2 = mkPerson(app, e.id, hold, null); seatPlace(e2); e2.last.expr = m === 'panic' ? ['scared', 0.9] : m === 'despair' ? ['sad', 0.9] : ['neutral', 0];
      };
      const st = (o) => setTile(ao, { st: Object.assign({}, M.demo.st, o) });
      const cyl = new THREE.Mesh(new THREE.CylinderGeometry(4.75, 4.75, 24, 40, 1, true), new THREE.MeshLambertMaterial({ color: 0x6b6358, side: THREE.BackSide }));
      const pc = P(0, 2, 0); cyl.position.copy(pc); scene.add(cyl);
      setLight(true); step(20);
      add(cam2([1.8, 3.65, 6.6], [0, 1.4, 1.2], 30), 'landing eye, night, shaft wall r 4.75');
      add(cam2([4.2, 5.4, 6.4], [0, 1.6, 0], 30), 'landing, side');
      setLight(false);
      add(cam2([0.2, 13, 7.5], [0, 2, 0], 20), 'from above: ends against the wall (r 4.75)');
      add(cam2([0, -3.4, 10], [0, 0, 0], 20), 'below: stays against the wall');
      cyl.visible = false;
      add(cam2([-7, 3, -7.5], [0, 1.5, 0], 20), 'the back, day');
      add(cam2([1.6, 1.1, 4.0], [0, 1.1, 1.3], 20), 'feet and rest, 1.625 m');
      const W3 = [[1.5, 'long_waves', ['outer_bottom', 'cloth:long_skirt', '#7a5a30'], 'panic', 0.8], [1.67, 'long_waves', ['outer_bottom', 'cloth:long_skirt', '#305a7a'], 'despair', 0], [1.92, 'long_waves', ['outer_bottom', 'cloth:long_skirt', '#5a305a'], 'panic', 0.8]];
      for (const w of W3) { swap(...w); step(30);
        add(cam2([0.5, 2.1, 3.6], [0, 1.6, 1.1], 20), w[0] + ' m ' + w[3] + ' front');
        add(cam2([2.0, 1.7, 2.6], [0, 1.6, 1.0], 10), w[0] + ' m ' + w[3] + ' side');
        const hid = []; dv.vis.grp.traverse((o) => { if (o.isMesh && o.geometry === D.S.g.inmost_muscle) { hid.push(o); o.visible = false; } });
        add(cam2([1.7, 2.3, -0.4], [0, 1.6, 1.0], 6), w[0] + ' m behind, muscle hidden');
        add(cam2([2.6, 1.5, 1.2], [0, 1.5, 1.1], 6), w[0] + ' m profile, muscle hidden');
        hid.forEach((o) => { o.visible = true; }); }
      swap(1.67, 'long_waves', null, 'calm', 0);
      setLight(true);
      const vw = [[2.2, 3.7, 9.5], [0, 2.2, 0]];
      st({}); step(200); add(cam2(...vw, 60), 'running');
      st({ stop: 1, fl: 0.1, bpm: 40 }); step(300); add(cam2(...vw, 60), 'stopped');
      st({ ho: 1, fl: 0.25, bpm: 40 }); step(300); add(cam2(...vw, 60), 'handover');
      st({ bleed: 1, fl: 0.3 }); step(300); add(cam2(...vw, 60), 'bled, frothing');
      st({ bpm: 126, fl: 0.45, tp: 1 }); step(300); add(cam2(...vw, 30), 'fear 126 bpm');
      st({ bpm: 62, tp: 1 }); step(300); add(cam2(...vw, 30), 'calm her, temper 1');
      st({}); step(300); add(cam2([0.5 + 2.2, 3.6, 7.2], [0.5, 3.0, 5.3], 10), 'the console'); 
      return { png: sheet(cells, 4), info, cols: 4, rows: Math.ceil(cells.length / 4), cw: W, ch: Hh, labels: cells.map((c) => c.label) };
    }
'''
k="    // 1-3 occupied: day, night, another side at night\n"
assert k in s
s=s.replace(k,mine+k)
open('tools/vgal.mjs','w').write(s)
