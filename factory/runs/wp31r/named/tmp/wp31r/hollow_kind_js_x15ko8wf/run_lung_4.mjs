const DATA = {"three": "file:///tmp/claude-0/s/700943689241/scratchpad/factory/tmp/wp31r/all33/web/lib/three.module.min.js", "halls": {"small": {"f": 3, "g": {"sc": [[-0.166, 0.64, -0.092, 1.0637], [-4.017, 0.64, 2.811, 0.0907], [-8.834, 0.64, -0.092, -1.0637], [-8.834, 0.64, -4.908, -2.0779], [-4.017, 0.64, -7.811, 3.0509], [-0.166, 0.64, -4.908, 2.0779]], "ax": [-4.0, 5, -2.0], "land": 0, "R": 6.1}}, "large": {"f": 3, "g": {"sc": [[-0.167, 0.64, -0.09, 1.0769], [-6.013, 0.64, 3.81, 0.0666], [-12.833, 0.64, -0.09, -1.0769], [-12.833, 0.64, -6.91, -2.0647], [-6.013, 0.64, -10.81, 3.075], [-0.167, 0.64, -6.91, 2.0647]], "ax": [-6.0, 5, -3.0], "land": 0, "R": 7.75}}}};

const THREE = await import(DATA.three), DV = await import('./js/hollow/devices.js'); await import('./js/hollow/poses_all.js');
const { DeviceVisuals, kindDef, kindMeta } = DV, K = kindDef('lung'), H = 192, V3 = (a, b, c) => new THREE.Vector3(a, b, c), out = {};
const idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
function person(h) {                                 // her skeleton as person.js builds it
  const s = h / 32, group = new THREE.Group(), j = {}, J = (p, x, y, z) => { const o = new THREE.Object3D(); o.position.set(x, y, z); p.add(o); return o; }, root = J(group, 0, 0, 0); root.scale.setScalar(s);
  j.hips = J(root, 0, 12, 0); j.spine = J(j.hips, 0, 4, 0); j.chest = J(j.spine, 0, 2, 0); j.neck = J(j.chest, 0, 6, 0); j.head = J(j.neck, 0, 0, 0);
  for (const [q, sx] of [['L', -1], ['R', 1]]) { j['shoulder' + q] = J(j.chest, sx * 5.3, 4.5, 0); j['elbow' + q] = J(j['shoulder' + q], 0, -4.5, 0); j['hip' + q] = J(j.hips, sx * 2.2, 0, 0); j['knee' + q] = J(j['hip' + q], 0, -6, 0); }
  const B = { chestW: 7.6, chestD: 3.8, chestH: 6, waistW: 6.8, waistH: 2, hipsW: 8, hipsH: 4, armW: 3, armD: 4, upperArm: 6, lowerArm: 6, legW: 4, shinW: 3.6, shinD: 3.6, thighLen: 6, shinLen: 6, legX: 2.2, head: 8, legLen: 12, total: 32 };
  return { group, root, j, B, s, dims: { H: h, s, B, legLen: 12 * s }, lightF: 0.1, torchF: 0, t: 0, setLight() {} };
}
for (const [size, { f, g }] of Object.entries(DATA.halls)) {
  const chunks = new Map(), put = (x, y, z, id, meta, tile) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {}, light: new Uint8Array(256 * H).fill(58) }); const c = chunks.get(k), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta; if (tile) c.tiles[i] = tile; };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (a, b) => chunks.get(a + ',' + b), get: (x, y, z) => (at(x, z) ? at(x, z).ids[idx(x, y, z)] : -1), getMeta: (x, y, z) => (at(x, z) ? at(x, z).meta[idx(x, y, z)] : 0), getTile: (x, y, z) => (at(x, z) && at(x, z).tiles[idx(x, y, z)]) || null, lightAt: () => [3, 10] };
  const game = { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600), world, reg: { blocks: [{ name: 'air' }, { name: 'hollow_deck' }, { name: 'hdev_lung' }] }, entities: { map: new Map() }, admin: { cut: Infinity, cutAt() { return Infinity; } }, ui: { find: () => null }, player: { pos: [0, 40, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
  const x = 8, y = 40, z = 8, ids = g.sc.map((_, i) => 'n' + i), st = Object.assign({}, K.demo.st), base = V3(x + 0.5, y, z + 0.5), o = out[size] = {};
  for (let a = -16; a <= 16; a += 8) for (let b = -16; b <= 16; b += 8) put(x + a, 39, z + b, 1, 0);
  put(x, y, z, 2, f, { type: 'hdev', kind: 'lung', dev: 'h1:lung:1', v: 1, f, occ: ids, pw: 1, st, cfg: {}, g });
  const heads = g.sc.map((q, i) => { const m = person([1.5, 1.92, 1.67][i % 3]), ob = new THREE.Group(); ob.add(m.group); ob.position.set(base.x + q[0], y + q[1] - 12 * m.s, base.z + q[2]); ob.rotation.y = q[3]; game.scene.add(ob); ob.updateMatrixWorld(true);
    game.entities.map.set(ids[i], { id: ids[i], model: m, obj: ob, pos: [0, 0, 0], last: { name: 'M', hold: { k: 'lung', m: 'calm', at: [x, y, z], s: i } } }); return m.j.head; });
  const D = new DeviceVisuals(game, null), cam = game.camera; for (const c of chunks.values()) D.onChunk(c);
  const d = D.devAt(x, y, z), look = (n) => { cam.position.set(d.mid.x + 2, d.mid.y - 1, d.mid.z + n); cam.lookAt(d.mid.x, d.mid.y, d.mid.z); cam.updateMatrixWorld(); }, run = (s, each) => { for (let i = 0; i < s * 20; i++) { D.update(1 / 20, cam); if (each) each(); } };
  look(9); run(3);
  const v = d.vis; v.grp.updateMatrixWorld(true);
  o.lay = v.L.k > 1 ? 'L' : 'S'; o.near = D._drawStats(d);
  // the wheel a hand works, against where the service point of this device lies
  const row = d.service.restart, q = row[1], c = Math.cos(d.yaw), s = Math.sin(d.yaw), own = row[3] !== 'a';
  const T = V3((own ? d.ox : base.x) + q[0] * c + q[2] * s, (own ? d.oy : y) + q[1], (own ? d.oz : base.z) - q[0] * s + q[2] * c);
  o.wheel = v.grp.localToWorld(v.wp[0].clone()).distanceTo(T);
  // a look at each throne from its side
  o.throne = g.sc.map((e) => { const t = V3(base.x + e[0], y + 1.15, base.z + e[2]), from = t.clone().add(V3(2.5 * Math.cos(e[3]), 0.4, -2.5 * Math.sin(e[3]))), h = D.pickDevice({ origin: from, direction: t.clone().sub(from).normalize() }, 5); return h ? h.dist : 99; });
  // each mask: on her face, and off it on its hook
  const m4 = new THREE.Matrix4(), gap = () => heads.map((h, i) => { v.masks.getMatrixAt(i, m4); return V3(0, 0, 0).setFromMatrixPosition(m4).distanceTo(h.localToWorld(V3(0, 1.5, -4.05))); });
  o.worn = Math.max(...gap()); d.st = { ...st, mask: 0 }; run(4); o.hung = Math.min(...gap());
  // her chest and the lung, a minute of each: how often and how deep she breathes, how far the lung swings
  const see = (S, pw) => { d.st = S; d.pw = pw; run(15); let n = 0, was = 1, lo = 9, hi = -9, l0 = 9, l1 = -9; run(60, () => { const b = d.hx[1].bp; if (b > 0.5 && was <= 0.5) n++; was = b; lo = Math.min(lo, b); hi = Math.max(hi, b); const w = v.lungs.scale.x; l0 = Math.min(l0, w); l1 = Math.max(l1, w); }); return [n, hi - lo, l1 - l0]; };
  if (size === 'small') { o.breath = { calm: see(st, 1), eased: see({ ...st, ease: 1 }, 1), stilled: see({ ...st, still: 1 }, 1), off: see({ ...st, on: false }, 1), unpowered: see(st, 0), poor: see({ ...st, rh: 0.3 }, 1) }; d.st = { ...st, mask: 0 }; run(1); o.bare = d.hx.map((h) => h.bp === undefined); }
  // the two looks of its own
  d.st = st; d.pw = 1; const tone = (cfg) => { d.cfg = cfg; run(0.5); return [v.mF.uInnerC, v.wayDv.uColor].map((k) => [k.r ?? k.x, k.g ?? k.y, k.b ?? k.z]); };
  o.looks = [tone({}), tone({ membrane: '#ff0000' }), tone({ breath: '#0000ff' }), tone({ membrane: 7, breath: 'junk' })];
  o.far = [60, 75, 90, 110].map((n) => { look(n); run(2); return Object.assign(D._drawStats(d), { tier: d.tierN, n }); });
  o.errs = [...D._errs.entries()].map((e) => String(e).slice(0, 200));
}
console.log(JSON.stringify(out));
