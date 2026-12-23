// The real hub (index.js) with the real device manager v2 (devices.js), crowd (standins.js) and people (entities.js) on
// real server devices and tiles: shared set-up of the integrated probes.
export async function setup(R, threeUrl, dataPath) {
  const fs = await import('node:fs');
  const CLK = { t: 100, cost: 0 };                       // (cost: seconds each performance.now() call takes - slow builds)
  Object.defineProperty(globalThis, 'performance', { value: { now: () => { CLK.t += CLK.cost; return CLK.t * 1000; } }, configurable: true, writable: true });
  class Node_ {} globalThis.Node = Node_;
  const img = (w, h) => ({ data: new Uint8ClampedArray(Math.max(1, w * h * 4)), width: w, height: h });
  const CTX = { getImageData: (x, y, w, h) => img(w, h), createImageData: (w, h) => img(w, h), measureText: () => ({ width: 10 }), createLinearGradient: () => ({ addColorStop() {} }), createRadialGradient: () => ({ addColorStop() {} }), createPattern: () => ({}) };
  const NOOP = () => {};
  const Ctx2D = function (c) { return new Proxy({ canvas: c }, { get: (t, k) => (k in CTX ? CTX[k] : k in t ? t[k] : NOOP), set: (t, k, v) => { t[k] = v; return true; } }); };
  globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
  class El extends Node_ {
    getContext() { return this._g || (this._g = new Ctx2D(this)); }
    constructor(t) { super(); this.tagName = t; this.childNodes = []; this.style = {}; this.className = ''; }
    appendChild(c) { this.childNodes.push(c); return c; } removeChild(c) { return c; } replaceChildren() { this.childNodes = []; } remove() {}
    set innerHTML(v) { this.childNodes = []; } get textContent() { return ''; } set textContent(v) {} setAttribute() {} addEventListener() {} }
  globalThis.document = { createElement: (t) => new El(t), createTextNode: () => new El('t'), getElementById: () => new El('div'), querySelectorAll: () => [] };
  globalThis.window = { innerWidth: 800, innerHeight: 600, addEventListener() {} };
  const THREE = await import(threeUrl);
  const S = await import(R + '/js/hollow/standins.js');
  const { Entities } = await import(R + '/js/entities.js');
  const HUB = await import(R + '/js/hollow/index.js');
  const DV = await import(R + '/js/hollow/devices.js');
  const DATA = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
  const H = 128, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
  const idOf = (n) => DATA.blocks.findIndex((b) => b && b.name === n);
  function makeWorld() {
    const chunks = new Map();
    const w = {
      chunks, listeners: [],
      chunk(cx, cz) { return chunks.get(cx + ',' + cz); },
      ensure(x, z) {
        const k = (x >> 4) + ',' + (z >> 4);
        if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {}, light: new Uint8Array(16 * 16 * H).fill((3 << 4) | 10) });
        return chunks.get(k);
      },
      get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.ids[idx(x, y, z)] : -1; },
      getMeta(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.meta[idx(x, y, z)] : 0; },
      getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
      lightAt() { return [3, 10]; },
      put(x, y, z, id, meta = 0, tile = null) { const c = w.ensure(x, z), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile; return c; },
    };
    return w;
  }
  const woman = (seed, h = 1.67) => ({ sex: 'f', age: 29, h, fat: 0.2, build: 0, skin: '#e2b896', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed, form: 'slim' });
  // a game in a hive: devices placed with their tiles; occ: which places are held (fn(row, slot) -> 'live' | 'standin' | null)
  function makeGame(hive, who, opts = {}) {
    const handlers = {};
    const game = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(70, 800 / 600, 0.05, 1200), world: makeWorld(), reg: { blocks: DATA.blocks, clothes: {} },
      link: { send() {} }, env: { daylight: 1 }, settings: { gameplay: { show_names: true } }, admin: { active: false, cut: Infinity, cutAt() { return this.cut; } },
      ui: { find: () => null }, player: { pos: [0, 40, 0], dead: false }, audio: null, hives: [],
      on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; } };
    const women = [], slots = [];
    for (const d of hive.devices) {
      const id = idOf('hdev_' + d.kind);
      if (id < 0) continue;
      const occ = [], lk = [];
      for (let s = 0; s < d.slots; s++) {
        const w = who ? who(d, s) : 'live';
        const nid = w ? 'n:' + d.a.join(',') + ':' + s : null;
        occ.push(nid);
        lk.push(w ? 'a:c9a27e:3a2a1a:2:6b6458:2:4a4038:2:2a2420:170:0:' + (1000 + women.length) : null);
        const row = { id: nid, d, s, key: d.a.join(','), w, hi: opts.hi === undefined ? 1 : opts.hi };
        slots.push(row);
        if (w === 'live') women.push(row);
      }
      const tile = { type: 'hdev', kind: d.kind, dev: d.id, v: 1, f: d.f, occ, pw: 0.9, st: { on: 1 }, cfg: {}, lk, g: opts.noG ? undefined : d.g };
      game.world.put(d.a[0], d.a[1], d.a[2], id, d.f, tile);
    }
    const E = new Entities(game);
    E.labels = new El('div');
    game.entities = E;
    const hub = new HUB.Hollow(game);
    game.hollow = hub;
    const apps = {};
    for (const w of women) apps[w.id] = woman(1 + (w.key.length * 31 + w.s) % 977, [1.5, 1.7, 1.92][w.hi]);
    E.onApps(apps);
    let tick = 100, n = 0;
    const snapOf = (w) => { const b = w.d.live[w.s][w.hi];
      return { id: w.id, type: 'npc', p: [b[0], b[1], b[2]], yaw: b[3], anim: 'idle', pose: 'hold', name: w.id,
        hold: Object.assign({ k: w.d.pose[w.s], m: 'endure', sg: 0, sa: 0, ey: 1, at: w.d.a.slice(), f: w.d.f, s: w.s }, w.d.kind === 'dynamo' ? { sp: 1.1 } : {}) }; };
    const cam = game.camera;
    const G = { game, hub, E, cam, women, slots, D: hub.devices, C: hub.standins, live: new Set(women.map((w) => w.id)), dt: 1 / 60, hold: {} };
    G.snap = () => { tick += 2; const list = []; for (const w of women) if (G.live.has(w.id)) { const s = snapOf(w); if (G.mod) G.mod(w, s); list.push(s); } E.onSnapshot({ t: 'ents', tick, list }); };
    G.frame = () => { if (n % 6 === 0) G.snap(); n++; CLK.t += G.dt; game.player.pos = [cam.position.x, cam.position.y, cam.position.z]; cam.updateMatrixWorld(); E.update(G.dt, cam); hub.update(G.dt, cam); };
    const blockOn = (b) => { if (!(b >= 0)) return false; const a = G.C.crowd.mesh.instanceMatrix.array; for (let i = b * S.BOXES * 16; i < (b + 1) * S.BOXES * 16; i++) if (a[i] !== 0) return true; return false; };
    G.src = (w) => {
      const e = w.id ? E.map.get(w.id) : null;
      const live = !!(e && e.model && e.model.group.visible && e.model.group.parent && e.obj.visible !== false);
      const F = G.C.figureAt(w.key, w.s);
      const crowd = !!(F && F.block >= 0 && blockOn(F.block));
      return { live, crowd, F, e };
    };
    G.devOf = (w) => G.D.devs.get(w.key);
    G.dist = (w) => { const b = w.d.live[w.s][w.hi]; return Math.hypot(b[0] - cam.position.x, b[1] - cam.position.y, b[2] - cam.position.z); };
    return G;
  }
  return { THREE, S, HUB, DV, DATA, CLK, makeGame, El };
}
