import sys,json
src=open('tools/hollow_devices_gallery.mjs').read()
cells=json.load(open(sys.argv[1]))
blk='''
    { const C0 = %s; const baseW = JSON.stringify(so.tile);
      const occP = people.filter((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z);
      const saved = occP.map((e) => e.model);
      for (const c of C0) {
        setLight(!c.day);
        const patch = { pw: c.pw ?? 0.85, st: Object.assign(JSON.parse(JSON.stringify(M.demo.st)), c.st || {}), cfg: Object.assign({}, c.cfg || {}) };
        if (c.tile) Object.assign(patch, c.tile);
        const E = c.empty || [];
        const t0 = JSON.parse(baseW); patch.occ = t0.occ.map((o, i) => E.includes(i) ? null : o); patch.lk = t0.lk.map((o, i) => E.includes(i) ? null : o);
        occP.forEach((e, i) => { if (E.includes(e.raw.s)) game.entities.map.delete(e.id); else game.entities.map.set(e.id, e); });
        occP.forEach((e, i) => { const w = (c.who || [])[e.raw.s];
          if (w) { const app = Object.assign({}, data.women[w.i || 0].app, w.app || {}); if (e._app !== JSON.stringify(app)) { e.obj.remove(e.model.group); e.model = new PM.HumanModel(app); e.obj.add(e.model.group); e._app = JSON.stringify(app); game.entities.apps.set(e.id, app); } }
          Object.assign(e.raw, { m: 'work', sg: 0, sa: 0.15 }, (c.hold || [])[e.raw.s] || {}); e.last.expr = (c.expr || [])[e.raw.s] || ['scared', 0.45]; });
        setTile(ao, patch);
        step(c.settle || 90);
        if (c.phase !== undefined) { for (let q = 0; q < 400; q++) { const d = dev0(); if (!d || !d.vis || !d.vis.s) break; if (Math.abs(((d.vis.s.ph - c.phase) %% 6.2832 + 6.2832) %% 6.2832) < 0.06) break; step(1); } }
        const T0 = c.tgt || [0, up, 0];
        add(shot([so.x + 0.5 + T0[0], so.y + T0[1], so.z + 0.5 + T0[2]], c.dist || dist, c.az ?? az, c.el ?? el, 1), c.label);
      }
      return { png: sheet(cells, %d), info: Object.assign(info, { deviceErrors: [...D._errs.keys()] }), cols: %d, rows: Math.ceil(cells.length / %d), cw: W, ch: Hh, labels: cells.map((c) => c.label) }; }
''' % ((json.dumps(cells['cells']),)+(cells.get('cols',3),)*3)
k='    const errs0 = D._errs.size;\n'
assert src.count(k)==1
src=src.replace(k,k+blk)
open(sys.argv[2],'w').write(src)
