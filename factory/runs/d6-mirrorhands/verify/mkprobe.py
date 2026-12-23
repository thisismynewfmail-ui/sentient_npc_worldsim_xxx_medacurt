"""Scratch gallery: G.sheet of the scratch tree replaced by a list of probe cells (women, modes, states, cameras)."""
import sys, json
T = sys.argv[1]
p = T + "/tools/hollow_devices_gallery.mjs"
s = open(p, encoding="utf-8").read()
# no anchor block (as kitc's coming repair leaves it)
s = s.replace("const anchorMesh = (kind, x, y, z) => {", "const anchorMesh = (kind, x, y, z) => { if (kind === 'mirrorhands' && !opt.anchor) return;", 1)
probe = r'''
    if (opt.probe) {
      const base = data.women[0].app, id0 = so.tile.occ[0];
      const LK = {
        slim: { hairstyle: { style: 'braid' }, form: 'slim', fat: .2 },
        broad: { fat: .6, form: 'classic', hairstyle: { style: 'long_straight' } },
        skirt: { outfit: { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }, hairstyle: { style: 'twin_tails' } },
        dress: { outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }, hairstyle: { style: 'high_ponytail' } } };
      let i = people.findIndex((e) => e.id === id0);
      const raw0 = people[i].raw;
      for (const q of opt.probe) {
        const old = people.splice(people.findIndex((e) => e.id === id0), 1)[0];
        scene.remove(old.obj); old.obj.visible = false;
        const app = Object.assign({}, base, { h: q.h || 1.67 }, q.look ? LK[q.look] : {});
        const e = mkPerson(app, id0, Object.assign({}, raw0, { m: q.m || 'work', sg: q.sg || 0, sa: q.sa === undefined ? .15 : q.sa, fd: q.fd === undefined ? 1 : q.fd, sp: q.sp || 0, wk: q.wk === undefined ? 1 : q.wk }));
        if (q.expr) e.last.expr = q.expr;
        seatPlace(e);
        setTile(ao, { pw: q.pw === undefined ? .85 : q.pw, st: Object.assign({ sk: 0, rec: .62, scr: 0, rest: 0 }, q.st || {}), cfg: Object.assign({ glow: '#5dff8a' }, q.cfg || {}) });
        if (q.empty) game.entities.map.delete(id0); else game.entities.map.set(id0, e);
        if (q.empty) setTile(ao, { occ: [null], lk: [null] }); else setTile(ao, { occ: [id0], lk: so.tile.lk });
        setLight(!!q.night);
        const c = q.c || [0, .95, -.45, 3.2, .75, .2];
        add(shot([so.x + .5 + c[0], so.y + c[1], so.z + .5 + c[2]], c[3], c[4], c[5], q.n || 90), q.t);
      }
      info.deviceErrors = [...D._errs.keys()].slice(errs0);
      return { png: sheet(cells, opt.cols || 3), info, cols: opt.cols || 3, rows: Math.ceil(cells.length / (opt.cols || 3)), cw: W, ch: Hh, labels: cells.map((c) => c.label) };
    }
'''
a = "    const errs0 = D._errs.size;\n    // 1-3 occupied"
assert a in s
s = s.replace(a, "    const errs0 = D._errs.size;\n" + probe + "    // 1-3 occupied", 1)
i = s.index("opt: {")
print(s[i-200:i+200])
s = s[:i] + "opt: { probe: process.env.PROBE ? JSON.parse(fs.readFileSync(process.env.PROBE, 'utf8')) : null, cols: +(process.env.PCOLS || 3)," + s[i+6:]
open(p, "w", encoding="utf-8").write(s)
