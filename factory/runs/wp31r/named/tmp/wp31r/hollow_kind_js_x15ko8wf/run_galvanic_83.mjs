const DATA = {"three": "file:///tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp31r/all33/web/lib/three.module.min.js", "run": {"on": 1, "cur": 0.6, "cells": 255, "br": 0, "open": 0, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}, "states": [["running", {"st": {"on": 1, "cur": 0.6, "cells": 255, "br": 0, "open": 0, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}}], ["broken", {"st": {"on": 1, "cur": 0.6, "cells": 255, "br": 0, "open": 0, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9], "broken": 1}}], ["again", {"st": {"on": 1, "cur": 0.6, "cells": 255, "br": 0, "open": 0, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}}], ["nobody", {"st": {"on": 1, "cur": 0, "cells": 0, "br": 255, "open": 0, "pile": 0, "q": [0, 0, 0, 0, 0, 0, 0, 0]}}], ["back", {"st": {"on": 1, "cur": 0.6, "cells": 255, "br": 0, "open": 0, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}}], ["switch", {"st": {"on": 0, "cur": 0, "cells": 255, "br": 0, "open": 1, "pile": 0, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}}], ["fifth", {"st": {"on": 1, "cur": 0, "cells": 239, "br": 0, "open": 1, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}}], ["red", {"st": {"on": 1, "cur": 0.6, "cells": 255, "br": 0, "open": 0, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}, "cfg": {"cable": "#ff4030", "arc": "#4060ff"}}], ["hue", {"st": {"on": 1, "cur": 0.6, "cells": 255, "br": 0, "open": 0, "pile": 0.7, "q": [0.8, 0.9, 0.4, 0.7, 0.9, 0.8, 0.7, 0.9]}, "cfg": {"lk_hue": "#c08040"}}]]};

class Ctx { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return this.getImageData(0, 0, w, h); } putImageData() {} }
class Canvas { constructor() { this.width = this.height = 1; } getContext() { return this.g || (this.g = new Proxy(new Ctx(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import(DATA.three);
const { DeviceVisuals, kindDef } = await import('./js/hollow/devices.js');
await import('./js/hollow/poses_all.js');
const H = 192, Y = 40, X = 8, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y, chunks = new Map(), K = kindDef('galvanic');
const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
for (const [a, b] of [[0, 0], [-1, 0], [0, -1], [-1, -1]]) chunks.set(a + ',' + b, { cx: a, cz: b, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} });
const reg = { blocks: ['air', 'hollow_deck', 'hdev_galvanic'].map((name, id) => ({ id, name, solid: id === 1, shape: 'carpet' })) };
const world = { chunks, listeners: [], chunk: (a, b) => chunks.get(a + ',' + b), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: () => 0,
  getTile: (x, y, z) => (at(x, z) ? at(x, z).tiles[String(idx(x, y, z))] || null : null), lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg, entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false },
  link: { send() {} }, audio: null, on() { return () => {}; } };
const c = at(X, X), i = idx(X, Y, X);
const put = (o) => { c.tiles[String(i)] = Object.assign({ type: 'hdev', kind: 'galvanic', dev: 'h1:galvanic:1', f: 0, occ: new Array(8).fill(null), pw: 0.9, cfg: {} }, o, { v: ++put.v }); D.onChunk(c); };
put.v = 0; c.ids[i] = 2;
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
put({ st: DATA.run });
const dev = D.devAt(X, Y, X); cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
const out = { shown: {} }, go = (n) => { for (let k = 0; k < n; k++) D.update(0.05, cam); };
let was = null, step = 0;
for (const [name, o] of DATA.states) {
  put(o);
  for (let k = 0; k < 160; k++) { go(1); const v = dev.vis, u = v.lights.userData.dv.uI, now = Array.from(v.lv, (x) => x * u); if (was) for (let j = 0; j < now.length; j++) step = Math.max(step, Math.abs(now[j] - was[j])); was = now; }
  const v = dev.vis, u = v.lights.userData.dv.uI, best = {}; v.plan.forEach((r, j) => { best[r[9]] = Math.max(best[r[9]] || 0, v.lv[j] * u); });
  out.shown[name] = { cord: best[0], shell: best[1], plate: best[2], column: best[3], pile: best[4], web: v.webDv.uInner, col: v.lights.userData.dv.uColor.getHexString(THREE.LinearSRGBColorSpace), arc: v.arcDv.uColor.getHexString(THREE.LinearSRGBColorSpace) };
}
out.step = step; out.errors = [...D._errs.keys()];
const row = (s) => Array.from({ length: 8 }, (_, k) => [s * (2 * k - 7), 0, 0, 0]);
out.ends = [1, -1].map((s) => { const L = K.layoutOf({ g: { sc: row(s) }, cos: 1, sin: 0 }, (q) => q); return [L.beacons.map((b) => b[0]), L.pick.map((b) => [b[0], b[3]])]; });
const hx = (st, s, side, n) => { const o = {}; K.hx(D, { st: Object.assign({}, DATA.run) }, { side }, s, o, { dt: 0.05 }); const f = []; for (let k = 0; k < n; k++) { K.hx(D, { st }, { side }, s, o, { dt: 0.05 }); f.push(o.off); } return { off: f[n - 1], first: f[0], nb: o.nb }; };
out.open = hx(Object.assign({}, DATA.run, { open: 1, cur: 0, cells: 251 }), 2, 1, 60); out.other = hx(Object.assign({}, DATA.run, { open: 1, cur: 0, cells: 251 }), 3, 1, 60);
out.nb = [hx(DATA.run, 1, 1, 90).nb, hx(DATA.run, 3, 1, 90).nb, hx(DATA.run, 3, -1, 90).nb];
console.log(JSON.stringify(out));
