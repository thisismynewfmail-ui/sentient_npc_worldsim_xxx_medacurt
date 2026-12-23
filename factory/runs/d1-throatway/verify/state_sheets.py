p='tools/hollow_devices_gallery.mjs'
s=open(p).read()
a="    const errs0 = D._errs.size;\n"
blk=r"""
    { const me = people.filter((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z)[0];
      const base = { dock: 2, ir: 0.25, pn: 0.8, lock: 0, bleed: 0, who: 1, clue: { wheels: [2, 0, 1] } };
      const S = (x) => setTile(ao, { st: Object.assign({}, base, x) });
      const mode = (m, sg = 0) => { me.raw.m = m; me.raw.sg = sg; };
      const G2 = @G2@;
      const P0 = [so.x + 0.5, so.y + 1.1, so.z + 0.5], PH_ = [so.x + 0.5 + 0.2 * G2, so.y + 0.95, so.z + 0.5];
      setLight(false); step(30);
      add(shot(P0, 4.3, 0.62 * G2, 0.14, 30), 'day'); add(shot(P0, 4.3, 0, 0.1, 30), 'front day');
      add(shot(PH_, 2.6, 1.25 * G2, 0.12, 30), 'side day'); mode('despair'); add(shot(PH_, 2.2, 1.9 * G2, 0.3, 60), 'back quarter despair');
      mode('watch'); add(shot([so.x+0.5, so.y+2.36, so.z+0.8], 1.3, 0, 0, 60), 'signs level day');
      setLight(true); add(shot([so.x+0.5, so.y+2.36, so.z+0.8], 1.3, 0, 0, 30), 'signs level night');
      add(shot([so.x+0.5, so.y+2.36, so.z+0.8], 2.2, 0, -0.35, 5), 'signs from a player below');
      add(shot(P0, 9, 0.5 * G2, 0.05, 30), '9 m night');
      add(shot(PH_, 2.6, 1.25 * G2, 0.12, 30), 'side night');
      S({ broken: true }); add(shot(P0, 4.3, 0.62 * G2, 0.14, 150), 'broken night'); setLight(false); add(shot(P0, 4.3, 0.62 * G2, 0.14, 10), 'broken day');
      return { png: sheet(cells, 4), info: Object.assign(info, { deviceErrors: [...D._errs.keys()] }), cols: 4, rows: Math.ceil(cells.length / 4), cw: W, ch: Hh, labels: cells.map((c) => c.label) }; }
"""
import sys
assert a in s
s=s.replace(a,a+blk.replace('@G2@',sys.argv[1]),1)
s=s.replace("const app = data.women[s % data.women.length].app;","const app = data.women[%s].app;"%sys.argv[2])
open(p,'w').write(s)
if sys.argv[1]=='-1':
    p='web/js/hollow/kind_throatway.js'; s=open(p).read()
    s=s.replace("variant: (dev) => (dev.g && dev.g.var === 'hub_blood' ? 'm' : '')","variant: (dev) => 'm'"); open(p,'w').write(s)
