P='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon/tests/kinds/lexicon.py'
s=open(P,encoding='utf-8').read()
s=s.rstrip('\n')+'''


# the real device in Node (devices.js itself: a small world with one Well in it), driven through states one after another
SCENE = r"""
class C2 { constructor(c) { this.c = c; } getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} }
class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Proxy(new C2(this), { get: (t, k) => (k in t ? t[k] : () => {}) })); } }
globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
globalThis.document = { createElement: () => new Canvas() };
const THREE = await import('three');
const { DeviceVisuals } = await import('./js/hollow/devices.js');
const H = 128, Y = 40, X = 8, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y, chunks = new Map();
const chunk = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {} }); return chunks.get(k); };
const world = { chunks, listeners: [], chunk: (a, b) => chunks.get(a + ',' + b), get: (x, y, z) => (chunks.get((x >> 4) + ',' + (z >> 4)) || { ids: {} }).ids[idx(x, y, z)] ?? -1, getMeta: () => 0, getTile: () => null, lightAt: () => [15, 8] };
const game = { scene: new THREE.Scene(), world, reg: { blocks: ['air', 'hollow_deck', 'hdev_lexicon'].map((name, id) => ({ id, name, solid: name === 'hollow_deck', shape: 'carpet' })) },
  entities: { map: new Map() }, admin: { cutAt: () => Infinity }, ui: { find: () => null }, player: { pos: [0, Y, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
for (let a = -7; a <= 7; a++) for (let b = -7; b <= 7; b++) chunk(X + a, X + b).ids[idx(X + a, Y - 1, X + b)] = 1;
{ const c = chunk(X, X), i = idx(X, Y, X); c.ids[i] = 2; c.tiles[String(i)] = { type: 'hdev', kind: 'lexicon', dev: 'h1:lexicon:1', v: 1, f: 0, occ: ['w0'], pw: 0.9, st: { on: 1, it: 'bread', rt: -1, q: 1, salt: 0 }, cfg: {} }; }
const D = new DeviceVisuals(game, null), cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
for (const c of chunks.values()) D.onChunk(c);
const dev = D.devAt(X, Y, X);
cam.position.set(dev.mid.x + 2.5, dev.mid.y + 1, dev.mid.z - 3); cam.lookAt(dev.mid); cam.updateMatrixWorld();
const hold = { k: 'lexicon', m: 'answer', ask: 1 };
game.entities.map.set('w0', { id: 'w0', model: null, obj: new THREE.Group(), pos: [X, Y, X], em: ['calm', 0.2], last: { name: 'Mara', hold } });
let v = null;
const run = (s, st, each) => { if (st) Object.assign(dev.st, st); for (let i = 0; i < Math.round(s * 30); i++) { D.update(1 / 30, cam); v = dev.vis; if (each) each(); } };
const onTray = () => (v.has && v.s.slide < 1 ? 1 : 0), parcels = () => v.parcels.count - (onTray() && !v.pic.mat ? 1 : 0);
const face = () => new THREE.Vector3().setFromMatrixColumn(v.bones[13], 0);
"""


def _seen(ctx):
    """What the machine shows (kind_lexicon.js on the real devices.js): each thing the server says, one state after another."""
    r = ctx.node(SCENE + r"""
const out = {};
run(3); out.first = onTray(); out.one = parcels();
run(3, { rt: 0 }); out.gone = onTray();
run(3, { rt: -1 }); out.again = onTray();                                   // (bread again: the same key)
run(3, { rt: 0 }); run(1, { it: '', rt: -1, q: 0 });
run(0.7, { it: 'bread', q: 7 }); const y0 = []; { const m = new THREE.Matrix4(); for (let i = 0; i < 6; i++) { v.parcels.getMatrixAt(i, m); y0.push(m.elements[13]); } }
out.falling = y0.filter((y) => y > 2.9).length; out.shook = v.s.hold > 0.05; run(4); out.waiting = parcels();
{ const m = new THREE.Matrix4(); out.high = 0; for (let i = 0; i < 6; i++) { v.parcels.getMatrixAt(i, m); if (m.elements[13] > 2.8) out.high++; } }
// jam
run(3, { jam: true, on: false }); out.jam = [v.s.tip, v.s.stuck, onTray()]; run(3, { jam: false, on: 1 }); out.free = v.s.tip;
// the clue
const lit = []; run(12, { clue: { plaques: [3, 4, 1, 2, 0] } }, () => { let k = -1; for (let i = 0; i < 5; i++) if (v.lit[i] > 0.9) k = k < 0 ? i : 9; if (k !== lit[lit.length - 1]) lit.push(k); });
out.lit = lit.filter((k) => k >= 0).slice(0, 12); run(1, { clue: null });
// the swap
const tok = () => Array.from({ length: 5 }, (_, i) => Math.round(v.plaques.instanceColor.array[i * 3] * 255 * 100));
out.tok0 = tok(); run(2, { swap: 1 }); out.tok1 = tok(); run(2, { swap: 0 }); out.tok2 = tok();
// she is let rest
run(3); out.ask1 = [v.s.ask, v.earDv.uI]; const f1 = face(); hold.ask = 0; run(5); out.ask0 = [v.s.ask, v.earDv.uI]; out.turn = Math.acos(Math.min(1, f1.dot(face()))); hold.ask = 1; run(3);
// off
out.lamps1 = [v.threadDv.uI, v.earDv.uI, v.plaqueDv.uI]; run(4, { on: false }); out.lamps0 = [v.threadDv.uI, v.earDv.uI, v.plaqueDv.uI];
out.errs = [...(D._errs ? D._errs.keys() : [])];
console.log(JSON.stringify(out));
""")
    if r is None:
        print("     (no Node here: what the machine shows was not tried)")
        return
    ctx.check(not r["errs"], "the machine runs through every state (%s)" % r["errs"])
    ctx.check(r["first"] == 1 and r["gone"] == 0 and r["again"] == 1, "a second loaf after the first lies on the tray too (first %s, gone %s, second %s)" % (r["first"], r["gone"], r["again"]))
    ctx.check(r["one"] == 0 and r["waiting"] == 6, "the thing on the tray is no parcel in the hopper (1 -> %s, 7 -> %s)" % (r["one"], r["waiting"]))
    ctx.check(0 < r["falling"] < 6 and r["high"] == 0 and r["shook"], "a load drops down the throat one by one, and the hopper shudders (%s still falling after 0.7 s, %s after 5)" % (r["falling"], r["high"]))
    ctx.check(abs(r["jam"][0] - 0.5) < 0.03 and r["jam"][1] > 0.9 and r["jam"][2] == 1 and r["free"] < 0.05, "wedged, the tray stands halfway with the thing askew on it; freed, it lies level (%s, %.2f)" % (r["jam"], r["free"]))
    ctx.check(r["lit"][:10] == [3, 4, 1, 2, 0, 3, 4, 1, 2, 0], "the plaques light in the lock's order, one at a time (%s)" % r["lit"])
    ctx.check(all(a != b for a, b in zip(r["tok0"], r["tok1"])) and sorted(r["tok0"]) == sorted(r["tok1"]) and r["tok2"] == r["tok0"],
              "swapped, every plaque wears another's glyph; then its own again (%s, %s)" % (r["tok0"], r["tok1"]))
    ctx.check(r["ask1"][0] > 0.8 and r["ask0"][0] < 0.05 and r["ask0"][1] < 0.1 < r["ask1"][1] and r["turn"] > 0.8, "her voice rested, the ear goes dark and turns away (asks %s -> %s, %.2f rad)" % (r["ask1"], r["ask0"], r["turn"]))
    ctx.check(min(r["lamps1"]) > 0.2 and max(r["lamps0"]) < 0.05, "stopped, no light of its own burns on (%s -> %s)" % (r["lamps1"], r["lamps0"]))
'''
i=s.index("def checks(ctx):"); j=s.index("_her_best(ctx)",i); s=s[:j]+"_her_best(ctx)\n    _seen(ctx)"+s[j+len("_her_best(ctx)"):]
open(P,'w',encoding='utf-8').write(s)
