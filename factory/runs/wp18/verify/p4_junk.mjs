// P4: junk through the public surface (tiles, states, Looks, the API the hub and tools call) - nothing may throw out of
// the manager, nothing may leave a NaN in a transform or a glow
out.p4 = G(() => {
  const g = makeGame(), cam = g.camera, w = g.world;
  const kinds = ['berth', 'frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'dynamo', 'maw', 'echo', 'vine', 'skinvat', 'rest', 'nexus', 'batchy', 'carousel'];
  const P = {};
  kinds.forEach((k, i) => { P[k] = place(g, k, 6 + (i % 4) * 8, 6 + Math.floor(i / 4) * 8); });
  const D = new DeviceVisuals(g, null);
  for (const c of w.chunks.values()) D.onChunk(c);
  cam.position.set(18, 44, 30); cam.lookAt(18, 40, 18); cam.updateMatrixWorld();
  frames(D, cam, 30);
  const thrown = [];
  const T = (what, fn) => { try { fn(); } catch (e) { thrown.push(what + ': ' + String(e && e.message).slice(0, 120)); } };
  const JUNK_TILES = [
    { g: 5 }, { g: { sc: 'x', ax: [NaN, 1, 2] } }, { g: { sc: [[1, 2]], ax: [1e9, 0, 0] } }, { g: { ax: ['1', 2, 3] } }, { g: [] }, { g: null },
    { occ: 'abc' }, { occ: new Array(40).fill('n') }, { occ: [{}, 5, null] }, { lk: 'x' }, { lk: [5, {}, null] },
    { st: 'x' }, { st: null }, { st: { on: 'yes', pulse: 'x', img: 5, spin: NaN, gr: Infinity, n: -5, cr: 1e9, tray: 'x', jam: {}, glyphs: [1, 2] } },
    { st: { gr: -1, fault: 'x', broken: 0, dorm: [] } },
    { cfg: 'x' }, { cfg: null }, { cfg: { lk_hue: 5, lk_light: NaN, lk_pulse: -9, lk_haze: 'x', lk_membrane: Infinity, lk_vein: '#zzzzzz', lk_sparks: null, lk_hum: 1e9, glow: '#12' } },
    { cfg: { lk_hue: '#ABCDEF', lk_vein: '#00ff00', glow: 'red', fog: 'x' } }, { f: 'x' }, { f: NaN }, { f: -7 }, { f: 1e12 }, { pw: 'x' }, { pw: -5 }, { pw: Infinity }, { v: 'x' }, { v: NaN },
  ];
  let ver = 10;
  for (const k of kinds) {
    const [x, y, z] = P[k];
    for (const extra of JUNK_TILES) {
      ver++;
      T('onState ' + k + ' ' + JSON.stringify(extra).slice(0, 60), () => D.onState({ pos: [x, y, z], tile: Object.assign({}, tileFor(k), { v: ver }, extra) }));
      T('frames ' + k, () => frames(D, cam, 2));
    }
    T('preview junk', () => { D.preview([x, y, z], { lk_light: 'x', lk_hue: 7 }); D.preview('x', null); D.preview([x, y, z], 5); });
    T('onState restore', () => D.onState({ pos: [x, y, z], tile: Object.assign({}, tileFor(k), { v: ++ver }) }));
  }
  frames(D, cam, 30);
  // the API: junk arguments
  T('haloOf', () => { D.haloOf(null); D.haloOf('x'); D.haloOf([1]); D.haloOf([NaN, NaN, NaN]); D.haloOf(P.memory); });
  T('seatOf', () => { const d = D.devAt(...P.memory); D.seatOf(d, 99, new THREE.Vector3()); D.seatOf(d, -1, new THREE.Vector3()); D.seatOf(d, 'x', new THREE.Vector3()); });
  T('carriedFrame', () => { D.carriedFrame(null, null); D.carriedFrame({ at: P.carousel, s: 'x' }, { p: new THREE.Vector3() }); D.carriedFrame({ at: P.memory, s: 0 }, {}); });
  T('holdExtras', () => { D.holdExtras(null); D.holdExtras({ at: P.memory, s: 'x' }); D.holdExtras({ at: 5 }); });
  T('pickDevice', () => { D.pickDevice(null); D.pickDevice({}); D.pickDevice({ origin: new THREE.Vector3(NaN, 0, 0), direction: new THREE.Vector3(0, 0, 0) }); D.pickDevice({ origin: new THREE.Vector3(...P.cradle), direction: new THREE.Vector3(0, -1, 0) }, 'x'); });
  T('kindMeta', () => { kindMeta(null); kindMeta('__proto__'); kindMeta('constructor'); kindMeta('toString'); kindDef('__proto__'); kindDef('hasOwnProperty'); });
  T('powerNear', () => { D.powerNear(NaN, 0, 0); D.powerNear('x'); });
  T('onFx proto', () => { D.onFx({ kind: 'hollow_gem', pos: P.frame, __proto__: { x: 1 } }); });
  T('update junk dt', () => { D.update(NaN, cam); D.update(-5, cam); D.update(1e9, cam); D.update(1 / 60, null); D.update(1 / 60, cam); });
  frames(D, cam, 10);
  // NaN anywhere in the scene graph's transforms or a watched glow
  const nan = [];
  D.group.traverse((o) => {
    const e = o.matrixWorld.elements;
    for (let i = 0; i < 16; i++) if (!Number.isFinite(e[i])) { nan.push('matrix ' + o.name); break; }
    const dv = o.userData && o.userData.dv;
    if (dv) for (const key of ['uI', 'uGlowI', 'uInner', 'uAlpha']) if (key in dv && typeof dv[key] === 'number' && !Number.isFinite(dv[key])) nan.push(key + ' ' + (o.name || o.parent && o.parent.name));
  });
  const devNaN = [...D.devs.values()].filter((d) => !Number.isFinite(d.ox) || !Number.isFinite(d.oy) || !Number.isFinite(d.oz) || !Number.isFinite(d.yaw) || !Number.isFinite(d.glowK) || !Number.isFinite(d.dist)).map((d) => d.kind);
  const kmProto = [kindMeta('__proto__'), kindMeta('constructor'), kindDef('hasOwnProperty')];
  const res = { thrown: thrown.slice(0, 12), nThrown: thrown.length, nan: [...new Set(nan)].slice(0, 12), devNaN, errs: [...D._errs.keys()].slice(0, 20), nErrs: D._errs.size, kmProto: kmProto.map((x) => x === null) };
  D.dispose();
  return res;
});
