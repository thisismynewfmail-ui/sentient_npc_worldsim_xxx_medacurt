import re,math,json
s=open('tools/hollow_devices_gallery.mjs').read()
a=s.index("  G.sheet = async (kind) => {"); b=s.index("  // ---------------------------------------------------------------------------------------------- rows of a batched kind")
ax=(0,0,-4); sc=[]
for x,z in ((0,0),(0,-8),(4,-4),(-4,-4)):
    dx,dz=ax[0]-x,ax[2]-z; sc.append([x,.64,z,round(math.atan2(-dx,-dz),4)])
G=json.dumps({"var":"outer","sp":13,"ax":ax,"sc":sc})
new=r'''
  G.sheet = async (kind) => {
    const M = meta[kind], so = sites[kind].occ, ao = [so.x, so.y, so.z];
    const SP = [so.x + 2.5, so.y, so.z - 1.5], cells = [], info = { kind, cells: [], tier: M.tier, v1: false, budget: M.budget, lod: M.lod, notes: [] };
    const P = (up) => [SP[0], SP[1] + up, SP[2]];
    const add = (c, label) => { cells.push({ c, label }); info.cells.push({ label }); };
    const base = JSON.parse(JSON.stringify(M.demo.st));
    const st = (o, extra) => setTile(ao, Object.assign({ st: Object.assign({}, base, o || {}) }, extra || {}));
    const mode = (m, sg, sa, ex) => { for (const e of people) { if (!e.raw) continue; e.raw.m = m; e.raw.sg = sg; e.raw.sa = sa; if (ex) e.last.expr = ex; } };
    const seat = (k) => { const e = people.filter((e) => e.raw && e.raw.at[0] === so.x)[k]; return [e.pos[0], e.pos[1] + 1.0, e.pos[2]]; };
    const fire = () => { const m = { t: 'fx', kind: 'hollow_arc', pos: [ao[0] + 0.5, ao[1] + 0.5, ao[2] + 0.5] }; if (hub.onFx) hub.onFx(m); else D.onFx(m); for (const e of people) if (e.raw) { e._kick = 'jolt'; e._kickT0 = T; } };
    // whole, day and night, four sides
    setLight(false); step(60);
    add(shot(P(3.2), 12, 0.5, 0.1, 30), 'whole day az .5');
    add(shot(P(3.2), 12, Math.PI + 0.4, 0.1, 30), 'whole day az 3.5 (belt?)');
    add(shot(P(6.5), 17, 1.9, 0.02, 30), 'whole spire day');
    setLight(true);
    add(shot(P(3.2), 12, 0.5, 0.1, 40), 'whole night az .5');
    add(shot(P(3.2), 12, Math.PI + 0.4, 0.1, 30), 'whole night az 3.5');
    add(shot(P(6.5), 17, 1.9, 0.02, 30), 'whole spire night');
    // the strike by night
    st({ ch: 0.9 }); look(P(5.5), 13, 0.5, 0.05); step(90); fire(); let t = 0;
    for (const T1 of [0.1, 0.2, 0.33, 0.5, 0.9, 1.6]) { const n = Math.round((T1 - t) * 60); t = T1; look(P(5.5), 13, 0.5, 0.05); step(n, 1 / 60); renderer.render(scene, cam); add(grab(), 'strike night t=' + T1 + ' s'); }
    // states by night
    st({ ch: 0 }); add(shot(P(2.6), 9, 0.5, 0.12, 120), 'pile 0 night');
    st({ ch: 1 }); add(shot(P(2.6), 9, 0.5, 0.12, 120), 'pile 1 night');
    st({ bs: 0, slip: 1 }); add(shot(P(2.2), 8, Math.PI + 0.5, 0.12, 120), 'slipped night');
    st({ gnd: 15, bleed: 1, ch: 0.5 }); add(shot(P(2.2), 8, 0.5, 0.12, 120), 'all grounded night');
    st({}, { pw: 0 }); add(shot(P(2.6), 9, 0.5, 0.12, 120), 'pw 0 night');
    st({ on: false }, { pw: 0.85 }); add(shot(P(2.6), 9, 0.5, 0.12, 120), 'off night');
    add(shot(P(2.6), 52, 0.5, 0.12, 120), 'off 52 m'); add(shot(P(2.6), 70, 0.5, 0.12, 120), 'off 70 m');
    st({}); add(shot(P(2.6), 70, 0.5, 0.12, 120), 'on 70 m');
    // looks
    setTile(ao, { cfg: { horn: 0 } }); add(shot(P(4), 6, 0.5, 0.05, 120), 'horn 0');
    setTile(ao, { cfg: { horn: 1 } }); add(shot(P(4), 6, 0.5, 0.05, 120), 'horn 1');
    setTile(ao, { cfg: {} });
    // close, day
    setLight(false);
    add(shot(P(3.5), 3.4, 0.3, 0.05, 30), 'crown close day');
    add(shot(P(1.2), 3.4, 1.35, 0.15, 30), 'column foot close day');
    add(shot(P(1.9), 3.6, Math.PI, 0.05, 30), 'belt close day');
    const pc = [SP[0] + 4.4, SP[1] + 0.7, SP[2] + 0.62];
    add(shot(pc, 2.6, 2.4, 0.2, 30), 'crank close day');
    for (const [m, sg, sa, ex] of [['endure', 0, 0.15, ['scared', 0.4]], ['fear', 0.5, 0, ['scared', 0.9]], ['unrest', 1, 0, ['angry', 0.7]], ['despair', 0, 1, ['sad', 0.8]]]) {
      mode(m, sg, sa, ex); step(60);
      for (let k = 0; k < 4; k++) { const c = seat(k), a = Math.atan2(c[0] - SP[0], -(c[2] - SP[2])); add(shot(c, 1.9, a + (k & 1 ? 1.5 : -0.9), 0.15, 20), m + ' slot ' + k); }
    }
    mode('endure', 0, 0.15, ['scared', 0.4]);
    // hands from her own side
    { const c = seat(1), a = Math.atan2(c[0] - SP[0], -(c[2] - SP[2])); add(shot([c[0], c[1] + 0.0, c[2]], 1.5, a + 2.2, 0.35, 30), 'hands, over the globe'); add(shot([c[0], c[1], c[2]], 1.2, a + 1.2, 0.75, 30), 'hands from above'); }
    // both rings
    const oa = [so.x + 2, so.y, so.z + 2], ot = tileOf(kind, 77, true, Object.assign({}, base), { g: __G__ });
    put(oa[0], oa[1], oa[2], 'hdev_' + kind, 0, ot);
    for (const c of chunks.values()) D.onChunk(c);
    addOccupants(kind, oa, ot); step(60);
    if (!devAt(oa)) info.notes.push('no outer');
    add(shot(P(3), 13, 0.5, 0.15, 60), 'both rings day'); add(shot(P(2), 12, 2.2, 0.35, 60), 'both rings day 2');
    setLight(true); add(shot(P(3), 13, 0.5, 0.15, 60), 'both rings night');
    add(shot(P(3), 13, 3.6, 0.1, 60), 'both rings night 2');
    info.people = []; info.pixels = {}; info.standins = {}; info.near = info.far = { draws: 0, tris: 0, gpu: { draws: 0, tris: 0 } };
    info.deviceErrors = [...D._errs.keys()]; info.firstBuild = null; info.mergeMs = 0; info.chore = {};
    const pages = [];
    return { png: sheet(cells, 6), info, cols: 6, rows: Math.ceil(cells.length / 6), cw: W, ch: Hh, labels: cells.map((c) => c.label) };
  };

'''.replace('__G__',G)
s=s[:a]+new+s[b:]
open('tools/_v_gallery.mjs','w').write(s)
