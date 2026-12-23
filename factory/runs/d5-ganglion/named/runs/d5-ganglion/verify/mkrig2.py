import sys
V=sys.argv[1]
s=open(V+'/rig.mjs').read()
# niche from the open side, four women, tall
a=s.index("    if (opt.set !== 2) {"); b=s.index("    room(false);\n    return { png")
s=s[:a]+"""    const V2 = [O(0, 1.55, -0.1), 4.4, -0.35, 0.04];
    setLight(true); room(true); her({}); st({ nv: 0.85, fe: 0 }); add(s_(V2), 'niche from the open side, night');
    const L0 = light.now; setLight(false); add(s_(V2), 'the same, bright light'); add(shot(O(0, 1.1, -0.1), 2.6, 0, 0.1, 40), 'front, close, bright');
    for (const [i, sc] of [[1, 1.92], [2, 1.5], [3, 1.67]]) {
      game.entities.map.delete(e.id); e.obj.visible = false;
      const app = Object.assign({}, data.women[i].app); if ('height' in app) app.height = sc; if ('h' in app) app.h = sc;
      const q = mkPerson(app, e.id, Object.assign({}, raw0, { m: 'panic', sg: 1 }), null); seatPlace(q); q.last.expr = ['scared', 0.9];
      people.splice(people.indexOf(e), 1);
      add(shot(O(0.2, 1.1, -0.1), 2.6, -0.3, 0.1, 40), 'woman ' + i + ' at ' + sc + ' m, panic'); room(false); add(shot(O(0, 1.2, 0), 3, 2.3, 0.1, 30), 'her back, woman ' + i); room(true);
      G.notes.push('app keys ' + Object.keys(app).join(' '));
      people.splice(people.indexOf(q), 1); game.entities.map.delete(q.id); q.obj.visible = false; people.push(e);
    }
"""+s[b:]
# every tab of the panel, tall window
s=s.replace("height: 860 }","height: 1900 }").replace("PH = 860","PH = 1900")
c=s.index("      for (const v of ['full', 'failing'"); d=s.index("      await page.evaluate(() => window.__G.panelDone());")
s=s[:c]+"""      await page.evaluate(([kind]) => window.__G.panel(kind, null), [k]);
      for (const t of ['held','machine','hive','tamper','looks']) { await page.evaluate((t) => { window.__P.setTab(t); const w = document.querySelector('#ui > *'); w.style.maxHeight = '1880px'; w.style.height = '1880px'; w.style.top = '10px'; }, t); await new Promise((ok) => setTimeout(ok, 500)); await page.screenshot({ path: path.join(out, 'tab_' + t + '.png'), clip: { x: 830, y: 0, width: 450, height: 1900 } }); }
"""+s[d:]
s=s.replace("    P.el.classList.add('win');","    window.__P = P; P.el.classList.add('win');")
open(V+'/rig2.mjs','w').write(s)
