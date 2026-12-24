// every holding kind through the game's own path (entities.js, the hub): a woman of 1.50 / 1.67 / 1.92 m put in from its real stand
// cells, seated in a mode, let go; every solid part of the device against her head box, every drawn frame
globalThis.window = { innerWidth: 800, innerHeight: 600 };
const HUB = await import(JS + '/hollow/index.js');
const { Entities } = await import(JS + '/entities.js');
const RV = DATA.rv || {}, ST = RV.stands || {};
out.live = G(() => {
  const rows = [];
  const KS = Object.keys(DATA.geo).filter((k) => !RV.only || RV.only.includes(k));
  for (const k of KS) for (const tag of ['v1', 'v2']) for (const stand of (ST[k] && ST[k][tag]) || []) for (const mode of RV.modes || ['endure', 'panic']) {
    const g = makeGame(), cam = g.camera; Object.assign(g, { env: { daylight: 1 }, settings: { gameplay: { show_names: false } } });
    const hub = g.hollow = new HUB.Hollow(g), D = hub.devices, E = g.entities = new Entities(g); g.scene.add(E.group);
    const HS = [1.5, 1.67, 1.92], cs = [], said = new Map(), sc = DATA.geo[k]['0'].sc, pose = kindMeta(k).pose || k;
    HS.forEach((h, i) => { const at = place(g, k, 8 + i * 9, 8, { empty: true, tile: { f: 0, occ: sc.map(() => null) } }); cs.push({ h, at, id: 'a' + i }); E.onApps({ ['a' + i]: Object.assign({}, WOMAN, { h }) }); });
    for (const ch of g.world.chunks.values()) { hub._chunkTiles(ch); D.onChunk(ch); }
    const y0 = cs[0].at[1]; cam.position.set(17, y0 + 4, 24); cam.lookAt(17, y0 + 1, 8); cam.updateMatrixWorld();
    const free = (c) => said.set(c.id, { id: c.id, type: 'npc', p: [c.at[0] + 0.5 + stand[0], c.at[1] + stand[1] + 0.01, c.at[2] + 0.5 + stand[2]], yaw: Math.PI, anim: 'idle', name: c.id, v: 0, speed: 0 });
    const held = (c, m) => said.set(c.id, { id: c.id, type: 'npc', p: [c.at[0] + 0.5 + sc[0][0], c.at[1] + sc[0][1], c.at[2] + 0.5 + sc[0][2]], yaw: sc[0][3], anim: 'idle', pose: 'hold', name: c.id, v: 0, expr: ['scared', 0.5],
      hold: { k: pose, m, sg: 0.5, sa: 0.2, ey: 1, at: c.at, f: 0, s: 0 } });
    let ver = 1; const push = (c, id) => hub.onDeviceState({ t: 'hdev_state', pos: c.at, tile: tileFor(k, { f: 0, v: ++ver, occ: sc.map((_, s) => (s ? null : id)) }) });
    let fr = 0, tick = 1000; const M = {};
    const run = (n, ph) => { for (let i = 0; i < n; i++, fr++) { if (fr % 6 === 0) { tick += 2; E.onSnapshot({ t: 'ents', tick, list: [...said.values()] }); } advance(1 / 60); E.update(1 / 60, cam); hub.update(1 / 60, cam); g.scene.updateMatrixWorld(true);
      if (!ph) continue; for (const c of cs) { const d = D.devAt(...c.at), e = E.map.get(c.id); if (!d || !d.vis || !e || !e.model || !e.model.group.visible) continue; const r = M[ph + ' ' + c.h] || (M[ph + ' ' + c.h] = { deep: -9, n: 0, what: '', fr: 0 }); const r1 = { deep: -9, n: 0, what: '' };
        intoHead(D, e, d, solidsOf(D, d), r1); if (r1.n) r.fr++; if (r1.deep > r.deep) { r.deep = r1.deep; r.what = r1.what; } } } };
    for (const c of cs) free(c); run(66);
    for (const c of cs) { held(c, 'enter'); push(c, c.id); } run(18, 'in'); for (const c of cs) held(c, mode); run(48, 'in'); run(30, 'seated');
    for (const c of cs) { free(c); push(c, null); } run(48, 'out');
    rows.push({ k, tag, stand, mode, M: Object.fromEntries(Object.entries(M).map(([p, r]) => [p, [+r.deep.toFixed(2), r.what, r.fr]])), errs: [...D._errs.keys(), ...hub._errs].slice(0, 2) });
    for (const id of [...E.map.keys()]) E.forget(id); hub.dispose();
  }
  return rows;
});
