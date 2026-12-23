p='tools/hollow_devices_gallery.mjs'
s=open(p).read()
a="    const errs0 = D._errs.size;\n"
blk=r"""
    { const me = people.filter((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z)[0];
      const base = { dock: 2, ir: 0.25, pn: 0.8, lock: 0, bleed: 0, who: 1, clue: { wheels: [2, 0, 1] } };
      const S = (x) => setTile(ao, { st: Object.assign({}, base, x) });
      const mode = (m, sg = 0) => { me.raw.m = m; me.raw.sg = sg; };
      const G2 = globalThis.__MX || 1;
      const P0 = [so.x + 0.5, so.y + 1.1, so.z + 0.5], PH_ = [so.x + 0.5 + 0.2 * G2, so.y + 0.95, so.z + 0.5];
      const side = (n) => shot(PH_, 2.6, 1.25 * G2, 0.12, n);
      setLight(false); step(30);
      add(shot(P0, 4.3, 0, 0.1, 30), 'front day');
      add(shot([so.x + 0.5, so.y + 2.2, so.z + 0.5], 1.5, 0, 0.0, 60), 'brow day');
      add(shot([so.x + 0.5 + 0.7 * G2, so.y + 1.3, so.z + 0.6], 1.5, 0.3 * G2, 0.05, 10), 'board + wheels day');
      add(shot(P0, 4.5, 2.9, 0.35, 10), 'behind day'); add(shot(P0, 4.5, 0.9, 1.1, 10), 'above day'); add(shot(P0, 4.3, -1.3 * G2, 0.15, 10), 'far side day');
      for (const [m, sg] of [['watch', 0], ['listen', 0], ['endure', 0], ['resist', 0.8], ['panic', 1], ['despair', 0]]) { mode(m, sg); add(side(50), 'mode ' + m); }
      mode('resist', 0.8); side(20); S({ dock: 1 });
      add(side(6), 'dock 2>1 +0.2 s'); add(side(12), '+0.6 s'); add(side(15), '+1.1 s'); add(side(60), '+3 s');
      S({ dock: 1, bleed: 1 }); add(shot(P0, 4.3, 0.62 * G2, 0.14, 60), 'vented day');
      setLight(true); add(shot(P0, 4.3, 0.62 * G2, 0.14, 30), 'vented night'); 
      S({ dock: 1, pn: 0, ir: 0.25 }); add(shot(P0, 4.3, 0.62 * G2, 0.14, 60), 'pn 0 night');
      S({ dock: 1, lock: 1 }); add(shot(P0, 4.3, 0, 0.1, 60), 'locked night front'); S({ dock: 1 }); add(shot(P0, 4.3, 0, 0.1, 60), 'unlocked night front');
      setLight(false); hideAll(true);
      S({ dock: 0, who: 0 }); const lv = (n) => shot(P0, 4.3, 0.62 * G2, 0.14, n);
      add(lv(8), 'launch +0.3'); add(lv(12), '+0.7'); add(lv(12), '+1.1'); add(lv(45), '+2.6 bare'); setLight(true); add(lv(10), 'bare night'); setLight(false);
      add(shot(P0, 4.3, 0, 0.1, 5), 'bare front');
      S({ dock: 0, who: 1, ir: 1 }); add(lv(15), 'arrive +0.5'); add(lv(20), '+1.2'); add(lv(40), '+2.5');
      S({ dock: 2, who: 2 }); add(side(90), 'goods'); add(lv(10), 'goods view');
      S({ dock: 0, who: 0, ir: 0.5 }); add(lv(120), 'jam empty day');
      S({ dock: 0, who: 0, on: false }); setLight(true); add(lv(90), 'off night'); setTile(ao, { pw: 0 }); S({ dock: 0, who: 0 }); add(lv(150), 'pw 0 night'); setTile(ao, { pw: 0.85 });
      setTile(ao, { broken: true }); setLight(false); add(lv(90), 'broken day'); setLight(true); add(lv(60), 'broken night'); setTile(ao, { broken: false });
      setTile(ao, { cfg: { glow: '#ffd890' } }); S({ dock: 2 }); hideAll(false); mode('watch'); add(lv(90), 'amber night'); add(side(20), 'amber night side'); 
      return { png: sheet(cells, 5), info: Object.assign(info, { deviceErrors: [...D._errs.keys()] }), cols: 5, rows: Math.ceil(cells.length / 5), cw: W, ch: Hh, labels: cells.map((c) => c.label) }; }
"""
assert a in s
s=s.replace(a,a+blk,1)
s=s.replace("for (const v of ['full', 'failing', 'empty', 'seq', 'lock', 'hold'])","for (const v of ['full','machine','hive','looks'])")
s=s.replace("      if (variant === 'seq') {","      if (['machine','hive','looks'].includes(variant)) { P.setTab(variant); } else if (variant === 'seq') {",1)
open(p,'w').write(s)
