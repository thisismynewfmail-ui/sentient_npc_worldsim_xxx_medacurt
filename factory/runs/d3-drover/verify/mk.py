import sys, re
src, dst, which = sys.argv[1:4]
s = open(src, encoding="utf-8").read()
# no anchor cube (kitc hides it in the game)
s = s.replace("const anchorMesh = (kind, x, y, z) => {", "const anchorMesh = (kind, x, y, z) => { if (kind === 'drover') return;")
# six women: three heights, outfits, hair
s = s.replace('out["women"] = women\n', '''
import copy
base = women[0]["app"]
def w(h, **x):
    a = copy.deepcopy(base); a["h"] = h
    for k, v in x.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict): a[k] = dict(a[k], **v) if k == "face" else v
        else: a[k] = v
    return {"app": a, "look": D.look_of_app(a), "name": "v"}
sk = {"outer_bottom": {"k": "clothes:long_skirt", "col": "#5a3a48"}, "inner_top": {"k": "clothes:blouse", "col": "#d8d0c0"}}
dr = {"outer_top": {"k": "clothes:work_dress", "col": "#4a5a3a"}}
L = {"style": "long_straight"}
women = [w(1.5, outfit=sk, hairstyle=L), w(1.67, outfit=dr, hairstyle={"style": "twin_tails"}), w(1.92, outfit=sk, hairstyle=L, fat=0.6, face={"hips": 1.8, "waist": 0}),
         w(1.5, hairstyle=L), w(1.67, hairstyle=L, outfit=sk), w(1.92, hairstyle=L)]
out["women"] = women
''')
cells = {
"walk": """
  setTile(ao, { st: B({ w: .22, sup: 0 }) }); step(60);
  for (const s of [0,1,2,3,4,5]) add(fol(s, 2.6, 0.7, 0.12, 25), 'walk front ' + lab(s));
  for (const s of [0,2,5]) add(fol(s, 2.6, 2.2, 0.12, 25), 'walk behind ' + lab(s));
  for (const s of [0,2,4]) { mode(s, 'panic', 1, 0); add(fol(s, 2.6, 0.5, 0.12, 40), 'panic ' + lab(s)); mode(s, 'walk', 0, .15); }
""",
"bar": """
  setTile(ao, { st: B({ w: .17, sup: 63 }) }); step(90);
  for (const s of [0,1,2,3,4,5]) add(fol(s, 2.3, 1.2, 0.1, 25), 'bar side ' + lab(s));
  for (const s of [0,1,2]) add(fol(s, 2.3, 0.35, 0.2, 25), 'bar front ' + lab(s));
  for (const s of [0,2,4]) { mode(s, s === 4 ? 'panic' : 'despair', s === 4 ? 1 : 0, s === 4 ? 0 : 1); add(fol(s, 2.3, 1.2, 0.1, 40), (s === 4 ? 'panic ' : 'despair ') + lab(s)); mode(s, 'walk', 0, .15); }
""",
"sit": """
  setTile(ao, { st: B({ w: 0, sat: 21, sup: 0, a: 0.35, rest: [0.35, null, 0.35 + 2 * T6, null, 0.35 + 4 * T6, null] }) }); for (const s of [0,2,4]) mode(s, 'resist', 0, .15); step(90);
  for (const s of [0,2,4]) { add(fol(s, 2.3, 1.3, 0.1, 10), 'sit side ' + lab(s)); add(fol(s, 2.4, 0.3, 0.3, 10), 'sit front ' + lab(s)); }
  for (const s of [0,2,4]) { mode(s, 'despair', 0, 1); add(fol(s, 2.3, 2.4, 0.25, 40), 'sit despair, behind ' + lab(s)); }
  setTile(ao, { st: B({ w: 0, on: false, sat: 63, sup: 0, a: 0.35, rest: [0,1,2,3,4,5].map((i) => (0.35 + i * T6) % 6.283) }) }); for (const s of [1,3,5]) mode(s, 'resist', 0, .15); step(120);
  for (const s of [1,3,5]) add(fol(s, 2.3, 1.3, 0.1, 10), 'sit side ' + lab(s));
""",
"mach": """
  setTile(ao, { st: B({ w: .2, sup: 4 }) }); step(60);
  add(at([0, 7.1, 0], 3.2, .6, -.05, 10), 'hub, day'); add(at([0, 6.2, 0], 5.5, .6, -.75, 10), 'hub from the track (player looks up)');
  add(at([0, 9.6, 0], 5, .3, .3, 10), 'spine feet, webs, from above'); add(at([0, 0.2, 0], 5.5, .4, .55, 10), 'floor, kerb, boss');
  add(at([-0.4, 1.2, 6.3], 2.6, Math.PI + .25, .15, 10), 'console'); add(at([0.6, 1.2, 6.0], 3.2, 2.1, .1, 10), 'console from the side');
  add(cuff(1, 0.95, 20), 'cuff, walking'); add(cuff(2, 1.2, 20), 'cuff at the bar');
  add(tip(1, 1.8, 10), 'a tip and the folded feeler'); add(tip(2, 3.6, 10), 'the bar arm let down');
  add(at([2.6, 8.0, 0], 2.6, 1.2, .1, 5), 'a knee?'); add(at([0, 4.0, 0], 13, .5, .55, 10), 'whole, from above');
""",
"extra": """
  setLight(true); setTile(ao, { st: B({ w: .2, sup: 0 }), cfg: { arms: '#ff5040', haze: 0 } }); step(200); add(at([0, 3.8, 0], 12, .5, .02, 20), 'night, arms red'); add(at([-0.4, 1.2, 6.3], 2.6, Math.PI + .25, .15, 40), 'night console, arms red');
  setTile(ao, { cfg: { arms: '#4060ff', haze: 0 } }); step(200); add(at([0, 3.8, 0], 12, .5, .02, 20), 'night, arms blue');
  setTile(ao, { cfg: {} }); setLight(false); scene.background = new THREE.Color(0.02, 0.022, 0.022); scene.fog = null; step(90);
  add(at([0, 3.8, 0], 12, .5, .02, 20), 'day in a dark hall 12 m, haze default'); setTile(ao, { cfg: { haze: 1 } }); step(90); add(at([0, 3.8, 0], 12, .5, .02, 20), 'dark hall, haze 1'); setTile(ao, { cfg: { haze: 0 } }); step(90); add(at([0, 1.6, 0], 8, .5, 0, 20), 'dark hall, haze 0, eye level');
  setTile(ao, { cfg: {}, st: B({ w: .2, sup: 0, slip: 5 }) }); step(1); setTile(ao, { st: B({ w: 0, sup: 0, slip: 6 }) }); step(4); add(at([0, 3.8, 0], 12, .5, .02, 1), 'slip');
  setTile(ao, { st: B({ w: 0, sup: 0, on: false }) }); step(90); add(at([0, 3.8, 0], 12, .5, .02, 1), 'ratchet locked, dark hall');
  setTile(ao, { st: B({ w: 0 }), broken: true }); step(90); add(at([0, 3.8, 0], 12, .5, .02, 1), 'broken'); setTile(ao, { broken: false, st: B({ w: .2, sup: 4, sat: 2, rest: [null, 0.2, null, null, null, null] }) }); step(60);
  hideAll(true); const el = [...game.entities.map.keys()].length; step(60); add(at([0, 1.6, 0], 9, .5, .1, 20), 'stand-ins, one sits, one at the bar'); add(at([3.0 * Math.sin(.2), 1.0, -3.0 * Math.cos(.2)], 3.2, 1.2, .1, 5), 'stand-in sitting'); hideAll(false);
  setTile(ae, { st: B({ w: 0, sup: 0 }) }); step(30); add(shot([se.x + .5, se.y + 3.8, se.z + .5], 12, .5, .02, 30), 'empty');
""",
"legs": """
  setLight(true);
  for (const [c, n] of [['#ff5040', 'red'], ['#4060ff', 'blue'], ['#9fe8b0', 'hive green']]) { setTile(ao, { st: B({ w: .2, sup: 0 }), cfg: { arms: c, haze: .4 } }); step(260); add(at([2.4, 7.4, 0], 3.2, .5, .0, 5), 'night, legs, arms ' + n); }
  for (const s of [0, 2]) { setTile(ao, { st: B({ w: .1, sup: 63 }), cfg: {} }); mode(s, 'slump', 0, .6); step(60); add(fol(s, 1.9, 0.5, 0.15, 60), 'slump at the bar ' + lab(s)); setTile(ao, { st: B({ w: .2, sup: 0 }) }); step(90); add(fol(s, 1.9, 0.9, 0.15, 60), 'slump walking ' + lab(s)); mode(s, 'walk', 0, .15); }
  setLight(false); step(60); add(tip(1, 1.0, 5), 'the end of a leg'); add(at([-0.5, 1.3, 6.2], 1.6, Math.PI + .6, .1, 20), 'the console ring from the right'); add(at([0, 0.3, -3.0], 1.8, .2, .5, 5), 'the kerb and the ends of the ribs'); add(at([-0.5, .9, 6.5], 3.0, Math.PI / 2, .05, 5), 'console from the side'); add(at([0, 1.0, 6.5], 2.8, 0.1, .1, 5), 'console from the track');
""",
"night": """
  setLight(true); setTile(ao, { st: B({ w: .2, sup: 4 }) }); step(60);
  add(at([0, 1.6, 0], 7.6, .5, 0.0, 10), 'night, eye level at the track'); add(at([0, 7, 0], 4, .5, -.4, 10), 'night, hub from below');
  add(at([0, 3.8, 0], 12, .5, .02, 10), 'night 12 m'); add(at([0, 3.8, 0], 30, .5, .02, 40), 'night 30 m'); add(at([-0.4, 1.2, 6.3], 2.6, Math.PI + .25, .15, 40), 'night console'); add(fol(1, 2.6, .7, .1, 10), 'night woman');
  setTile(ao, { st: B({ w: 0, on: false, jam: 1 }) }); step(120); add(at([0, 3.8, 0], 12, .5, .02, 20), 'night jammed 12 m'); add(at([0, 6.4, 0], 4, .5, -.4, 10), 'night jammed hub');
  setTile(ao, { st: B({ w: 0 }), pw: 0 }); step(120); add(at([0, 3.8, 0], 12, .5, .02, 20), 'night no power 12 m');
  setTile(ao, { st: B({ w: .2 }), pw: .85 }); setLight(false); step(60); setLight(false);
  add(at([0, 3.8, 0], 30, .5, .02, 40), 'day 30 m');
  setTile(ao, { st: B({ w: .2 }), cfg: { arms: '#ff5040', haze: 0 } }); step(120); add(at([0, 3.8, 0], 12, .5, .02, 20), 'looks: arms red, haze 0');
  setTile(ao, { cfg: { arms: '#4060ff', haze: 1 } }); step(120); add(at([0, 3.8, 0], 12, .5, .02, 20), 'looks: arms blue, haze 1');
"""}
body = """
    if (kind === 'drover') {
      const T6 = Math.PI / 3, B = (x) => Object.assign(JSON.parse(JSON.stringify(M.demo.st)), x);
      const P6 = (s) => people.find((e) => e.raw && e.raw.s === s && e.raw.at[0] === so.x && e.raw.at[2] === so.z), hs = [1.5, 1.67, 1.92, 1.5, 1.67, 1.92];
      const lab = (s) => 'slot ' + s + ' h ' + hs[s];
      const mode = (s, m, sg, sa) => Object.assign(P6(s).raw, { m, sg, sa });
      const rend = () => { renderer.render(scene, cam); return grab(); };
      const fol = (s, d, azRel, el, n) => { const e = P6(s); for (let i = 0; i < n; i++) { look([e.pos[0], e.pos[1] + 1.0, e.pos[2]], d, -(e.yaw || 0) + azRel, el); step(1); } look([e.pos[0], e.pos[1] + 1.0, e.pos[2]], d, -(e.yaw || 0) + azRel, el); return rend(); };
      const at = (p, d, az, el, n) => shot([so.x + .5 + p[0], so.y + p[1], so.z + .5 + p[2]], d, az, el, n);
      const wv = new THREE.Vector3();
      const cuff = (s, d, n) => { const e = P6(s); step(n); e.obj.updateMatrixWorld(true); e.model.j.elbowR.localToWorld(wv.set(0, -4, 0)); look([wv.x, wv.y, wv.z], d, -(e.yaw || 0) + 1.0, .15); return rend(); };
      const tip = (s, d, n) => { step(n); const H = dev0().vis.B[s * 3 + 2].elements; look([so.x + .5 + H[12], so.y + H[13] - (d > 3 ? 1.7 : 0.3), so.z + .5 + H[14]], d, 1.4, .05); return rend(); };
      setLight(false);
      %s
      return { png: sheet(cells, 3), info, cols: 3, rows: Math.ceil(cells.length / 3), cw: W, ch: Hh, labels: cells.map((c) => c.label) };
    }
""" % cells[which]
mark = "    const errs0 = D._errs.size;\n"
assert s.count(mark) == 1
s = s.replace(mark, mark + body)
open(dst, "w", encoding="utf-8").write(s)
