// (runs in the page) the world, the environment, the hub, the shots
window.__setup = async (opt) => {
  const G = (window.__g = { opt });
  const t0 = performance.now(), lap = (n) => { G.t = G.t || {}; G.t[n] = Math.round(performance.now() - t0); };
  const THREE = await import('three');
  const { World } = await import('/js/world.js');
  const { setup: setupShapes } = await import('/js/shapes.js');
  const { buildBlockTextures } = await import('/js/textures.js');
  const { Environment } = await import('/js/env.js');
  const { setReg } = await import('/js/reg.js');
  const HUB = await import('/js/hollow/index.js');
  const data = await (await fetch('/__data.json')).json();
  G.data = data; G.THREE = THREE;
  setReg({ clothes: data.clothes || {}, items: data.items || {}, blocks: data.blocks });
  // (only the hive's and the land's textures are painted: the rest share the missing one)
  const keep = /^hollow|^hdev|^stone|^dirt|^grass|^air|display|chain|glass$/;
  for (const b of data.blocks) if (!keep.test(b.name)) for (const k in b.tex || {}) b.tex[k] = 'missing';
  setupShapes(data.blocks);
  const tex = buildBlockTextures(data.blocks, []);
  lap('textures');
  const canvas = document.getElementById('g');
  const gl = canvas.getContext('webgl2', { antialias: false, preserveDrawingBuffer: true });
  const R = new THREE.WebGLRenderer({ canvas, context: gl, antialias: false, preserveDrawingBuffer: true });
  R.outputColorSpace = THREE.SRGBColorSpace; R.setPixelRatio(1); R.setSize(opt.w, opt.h, false); R.setClearColor(0, 1);
  R.info.autoReset = false;
  G.errors = [];
  R.debug.onShaderError = (g, p, vs, fs) => { const s = (g.getProgramInfoLog(p) || '') + ' ' + (g.getShaderInfoLog(vs) || '') + ' ' + (g.getShaderInfoLog(fs) || ''); G.errors.push(s.slice(0, 500)); console.error('shader: ' + s.slice(0, 700)); };
  const scene = new THREE.Scene();
  const cam = new THREE.PerspectiveCamera(90, opt.w / opt.h, 0.05, 1200);
  const handlers = {};
  const game = { scene, camera: cam, renderer: R, reg: { blocks: data.blocks, items: data.items, clothes: data.clothes }, tex,
    entities: { map: new Map(), apps: new Map(), rt: 0, kick() { return false; } },
    admin: { cutAt: () => Infinity, camOn: false, active: false }, ui: { find: () => null, close() {}, notify() {}, isOpen: () => false, top: () => null },
    player: { pos: [192, 54, 192], dead: false, id: 'me' }, link: { send() {} }, audio: null,
    settings: { graphics: { view_distance: 7, clouds: false, shadows: false, weather_particles: false, glow: true, quality: opt.quality }, gameplay: {}, controls: { keys: {} } }, hives: [],
    on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; }, emit(ev, x) { for (const f of handlers[ev] || []) f(x); }, openWin() { return null; } };
  game.world = new World(game);
  if (!opt.crowd) for (const k in data.tiles) { /* (none here) */ }
  game.world.viewDist = 7;
  G.game = game; G.cam = cam; G.scene = scene; G.R = R;
  game.world.init(game.reg, tex, scene);
  game.env = new Environment(game);
  game.env.init(scene, cam);
  game.env.setClock({ tod: 0.5, scale: 1, paused: true, season: 'summer', season_p: 0.5, t: 1000 });
  lap('env');
  // the mesher's results kept between runs (the hive's blocks do not change)
  const w = game.world;
  let cache = null;
  try { const r = await fetch('/__mesh.bin'); if (r.ok) cache = await r.arrayBuffer(); } catch (e) { /* none */ }
  if (cache) {
    const hl = new DataView(cache).getUint32(0, true), head = JSON.parse(new TextDecoder().decode(new Uint8Array(cache, 4, hl)));
    const TA = { Uint8Array, Int8Array, Uint16Array, Int16Array, Uint32Array, Int32Array, Float32Array, Uint8ClampedArray };
    const un = (o) => { if (o && o.__ta) return new TA[o.__ta](cache.slice(head.base + o.o, head.base + o.o + o.n * TA[o.__ta].BYTES_PER_ELEMENT)); if (o && typeof o === 'object') { const q = Array.isArray(o) ? [] : {}; for (const k in o) q[k] = un(o[k]); return q; } return o; };
    const msgs = new Map(head.msgs.map((m) => [m.key, m]));
    const disp = w._dispatch.bind(w);
    w._dispatch = (wk, c) => {
      const m = msgs.get(c.cx + ',' + c.cz);
      if (!m) return disp(wk, c);
      c.meshing = true; c.dirty = false; c.urgent = false; wk.idle = false; wk.job = { c, t0: performance.now() };
      const mm = un(m); mm.version = c.changeCounter;
      setTimeout(() => w._onWorker(wk, mm), 0);
    };
    G.cached = msgs.size;
  } else {
    G.msgs = new Map();
    const on = w._onWorker.bind(w);
    w._onWorker = (wk, m) => { if (m.type !== 'ready' && m.type !== 'error' && m.key) G.msgs.set(m.key, m); return on(wk, m); };
  }
  const E = data.hive.extent, C = [data.hive.x, data.hive.z];
  w.viewDist = opt.view || 6; w.maxConcurrent = 12;
  w.setCenter(C[0], C[1]);
  let hubErr = null;
  try { G.hub = game.hollow = new HUB.Hollow(game); } catch (e) { hubErr = String(e); console.error('hub ' + e.stack); }
  const need = () => { let n = 0, d = 0; for (let cx = E[0] >> 4; cx <= E[2] >> 4; cx++) for (let cz = E[1] >> 4; cz <= E[3] >> 4; cz++) { n++; const c = w.chunk(cx, cz); if (c && c.light && !c.dirty && !c.meshing) d++; } return n - d; };
  const tl = performance.now();
  while (need() > 0 && performance.now() - tl < 400000) { w.update(); await new Promise((r) => setTimeout(r, 15)); }
  lap('meshed');
  if (!cache) {
    // (keep only the hive's own chunks and their neighbours)
    const parts = [], msgs = [];
    let o = 0;
    const pk = (v) => { if (ArrayBuffer.isView(v)) { const b = new Uint8Array(v.buffer, v.byteOffset, v.byteLength), pad = (4 - (b.length & 3)) & 3; const d = { __ta: v.constructor.name, o, n: v.length }; parts.push(b); o += b.length; if (pad) { parts.push(new Uint8Array(pad)); o += pad; } return d; } if (v && typeof v === 'object') { const q = Array.isArray(v) ? [] : {}; for (const k in v) q[k] = pk(v[k]); return q; } return v; };
    for (const m of G.msgs.values()) msgs.push(pk(m));
    let head = new TextEncoder().encode(JSON.stringify({ base: 0, msgs }));
    let base = 4 + head.length + 40; base += (8 - (base & 7)) & 7;
    head = new TextEncoder().encode(JSON.stringify({ base, msgs }));
    const hb = new Uint8Array(base); new DataView(hb.buffer).setUint32(0, head.length, true); hb.set(head, 4);
    await fetch('/__mesh.bin', { method: 'POST', body: new Blob([hb, ...parts]) });
    G.msgs.clear();
  }
  G.EYE = 1.62;
  // the hive's plan and levels, as the server sends them
  const msg = { t: 'hollow', ...data.plan };
  if (G.hub) { G.hub.onMsg(msg); const lv = { t: 'hollow', kind: 'levels', hive: 'h1', pw: [0.95, 0.95, 0.95], haem: 0.6, ichor: 0.5, sap: 0.6, resin: 0.5, tq: 0.6, rh: 1, bpm: 62 }; try { G.hub.onMsg(lv); } catch (e) { console.warn('levels ' + e); } }
  G.net = G.hub && G.hub.conduits && [...G.hub.conduits.nets.values()][0];
  const o = data.L2W.o, vx = data.L2W.x.map((v, i) => v - o[i]), vz = data.L2W.z.map((v, i) => v - o[i]);
  // local cell coordinates (a point at x, y, z of the layout's frame) to the world
  G.L = (p) => { const cx = p[0] - 0.5, cz = p[2] - 0.5; return [o[0] + 0.5 + vx[0] * cx + vz[0] * cz, o[1] + p[1], o[2] + 0.5 + vx[2] * cx + vz[2] * cz]; };
  G.step = (n, dt = 1 / 30) => { for (let i = 0; i < n; i++) { game.env.time = (game.env.time || 0); game.env.update(dt, cam.position); if (G.hub) { if (G.hub.update) G.hub.update(dt, cam); } } };
  G.halls = () => (G.hub && G.hub.halls) || null;
  if (opt.set && G.halls()) for (const kv of opt.set.split(',')) { const [k, v] = kv.split('='); G.halls().tune && (G.halls().tune[k] = isNaN(+v) ? v : +v); }
  cam.position.set(C[0] + 0.5, data.hive.y - 12, C[1] + 0.5); cam.updateMatrixWorld();
  if (G.net && G.net.buildNow) { try { G.net.buildNow(); } catch (e) { console.warn('conduits build ' + e); } }
  else if (G.hub && G.hub.conduits && G.hub.conduits.buildNow) { try { G.hub.conduits.buildNow(); } catch (e) { console.warn('conduits build ' + e); } }
  const H = G.halls();
  let hb = null;
  if (H) { H.on = opt.halls; const t = performance.now(); if (H.buildNow) hb = H.buildNow(); G.buildMs = Math.round(performance.now() - t); }
  G.step(4);
  lap('hub');
  return { t: G.t, cached: G.cached || 0, faces: w.stats.faces, hubErr, halls: H && H.stats ? H.stats() : null, buildMs: G.buildMs, hb };
};
// the draws and triangles of a group in the camera's view
window.__count = (root, cam) => {
  const { THREE } = window.__g, F = new THREE.Frustum(), M = new THREE.Matrix4();
  M.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); F.setFromProjectionMatrix(M);
  let d = 0, t = 0, v = 0;
  const go = (o, vis) => { vis = vis && o.visible; if (!vis) return; if ((o.isMesh || o.isPoints) && o.geometry && (o.count === undefined || o.count > 0)) { if (!o.frustumCulled || F.intersectsObject(o)) { const g = o.geometry, n = (g.index ? g.index.count : g.attributes.position.count) / 3 * (o.isInstancedMesh ? o.count : 1); d++; t += n; v += g.attributes.position.count; } } for (const c of o.children) go(c, vis); };
  if (root) go(root, true);
  return { draws: d, tris: Math.round(t), verts: v };
};
window.__luma = (ctx, w, h) => { const d = ctx.getImageData(0, 0, w, h).data; let s = 0, b = 0, hi = 0; const n = w * h; for (let i = 0; i < d.length; i += 4) { const l = (0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]) / 255; s += l; if (l < 0.03) b++; if (l > 0.6) hi++; } return { mean: +(s / n).toFixed(3), black: +(b / n).toFixed(2), bright: +(hi / n).toFixed(3) }; };
window.__shot = async (s) => {
  const G = window.__g, { game, cam, scene, R, THREE } = G;
  const p = G.L(s.p), t = G.L(s.t);
  if (window.__mood) { if (s.mood) window.__mood.value.set(s.mood[0], s.mood[1], s.mood[2], 1); else window.__mood.value.w = 0; }
  cam.fov = s.fov || 90; cam.aspect = G.opt.w / G.opt.h; cam.near = 0.05; cam.updateProjectionMatrix();
  cam.position.set(p[0], p[1], p[2]); cam.up.set(0, 1, 0);
  cam.lookAt(t[0], t[1], t[2]);
  cam.updateMatrixWorld(); cam.matrixWorldInverse.copy(cam.matrixWorld).invert();
  game.player.pos = [p[0], p[1] - G.EYE, p[2]];
  game.env.setClock({ tod: s.tod === undefined ? 0.5 : s.tod, scale: 1, paused: true, season: 'summer', season_p: 0.5, t: 1000 });
  if (s.pw !== undefined && G.hub) G.hub.onMsg({ t: 'hollow', kind: 'levels', hive: 'h1', pw: [s.pw, s.pw, s.pw], haem: 0.6, ichor: 0.5, sap: 0.6, resin: 0.5, tq: 0.6, rh: 1, bpm: 62 });
  const tu = performance.now();
  G.step(s.n || 40);
  const ms = (performance.now() - tu) / (s.n || 40);
  // (the hub's halls' own script a frame)
  const H = G.halls();
  let hms = null;
  if (H && H.update) { const t1 = performance.now(); for (let i = 0; i < 60; i++) H.update(1 / 60, cam); hms = +((performance.now() - t1) / 60).toFixed(3); }
  const skyKeep = scene.children.filter((o) => o === game.env.stars);
  R.info.reset();
  const tr = performance.now();
  R.render(scene, cam);
  const c = document.createElement('canvas'); c.width = G.opt.w; c.height = G.opt.h;
  const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(R.domElement, 0, 0);
  const rms = Math.round(performance.now() - tr);
  const lum = window.__luma(x, c.width, c.height);
  return { jpg: c.toDataURL('image/jpeg', 0.92), lum, calls: R.info.render.calls, tris: R.info.render.triangles, halls: H ? window.__count(H.group, cam) : null, cond: G.hub && G.hub.conduits ? window.__count(G.hub.conduits.group, cam) : null, programs: R.info.programs.length, stepMs: +ms.toFixed(2), hallMs: hms, renderMs: rms };
};
window.__final = () => { const G = window.__g; const H = G.halls(); return { programs: G.R.info.programs.length, names: G.R.info.programs.map((p) => p.name).join(' '), geos: G.R.info.memory.geometries, errors: G.errors.slice(0, 5), stats: H && H.stats ? H.stats() : null }; };
