const GEO = JSON.parse(fs.readFileSync(new URL(ROOTURL + '/geom.json'), 'utf8')), KJ = kindDef('lung');
const { HollowClient, HollowHub } = {};
for (const size of ['small', 'large']) out[size] = G(() => {
  const { spec, g } = GEO[size], r = {}, game = makeGame(), [x, y, z] = spec.a, w = game.world;
  const ids = spec.sc.map((_, i) => 'n' + i);
  for (let a = -16; a <= 16; a += 8) for (let b = -16; b <= 16; b += 8) w.put(x + a, 60 + y - 1, z + b, 1);
  const Yy = 60 + y;
  w.put(x, Yy, z, 2, spec.f, tileOf({ occ: ids, f: spec.f, g }));
  g.sc.forEach((q, s) => { const model = personModel([1.5, 1.92, 1.67, 1.5, 1.92, 1.67][s]), obj = new THREE.Group(); obj.add(model.group); obj.position.set(x + .5 + q[0], Yy + q[1] - 12 * model.s, z + .5 + q[2]); obj.rotation.y = q[3]; obj.updateMatrixWorld(true); game.scene.add(obj);
    game.entities.map.set(ids[s], { id: ids[s], model, obj, pos: [0, 0, 0], last: { name: 'M', hold: { k: 'lung', m: 'calm', at: [x, Yy, z], s } } }); });
  const D = new DeviceVisuals(game, null), cam = game.camera; for (const c of w.chunks.values()) D.onChunk(c);
  const d = D.devAt(x, Yy, z); look(cam, d.mid, [2, -1, 9]); steps(D, cam, 90);
  r.variant = d.kv; r.origin = [d.ox - (x + .5), d.oy - Yy, d.oz - (z + .5)].map((q) => +q.toFixed(3)); r.f = spec.f;
  // the wheels, world, relative to the anchor's floor centre
  const v = d.vis, m4 = new THREE.Matrix4(), rel = (p) => [p.x - x - .5, p.y - Yy, p.z - z - .5].map((q) => +q.toFixed(2));
  v.grp.updateMatrixWorld(true);
  r.wheels = v.wp.map((p) => rel(v.grp.localToWorld(p.clone())));
  const svc = (d.service || KJ.service).restart, q = svc[1], own = svc[3] !== 'a', yaw = d.yaw, c = Math.cos(yaw), s = Math.sin(yaw);
  const T = new THREE.Vector3((own ? d.ox : x + .5) + q[0] * c + q[2] * s, (own ? d.oy : Yy) + q[1], (own ? d.oz : z + .5) - q[0] * s + q[2] * c);
  r.service = { row: svc, at: rel(T), stand: spec.stand.map((e, i) => e - spec.a[i]), offWheel0: +Math.min(...v.wp.map((p) => v.grp.localToWorld(p.clone()).distanceTo(T))).toFixed(2) };
  // picking: from 3 m in front of each throne at eye height, straight at her chest; from below at each lung's flank
  const V3 = (a, b, c) => new THREE.Vector3(a, b, c), hits = [];
  const ctr = V3(d.ox, 0, d.oz);
  g.sc.forEach((e, i) => { const t = V3(x + .5 + e[0], Yy + 1.15, z + .5 + e[2]), dir = V3(ctr.x - t.x, 0, ctr.z - t.z).normalize(), side = V3(-dir.z, 0, dir.x); const o = t.clone().addScaledVector(side, 2.5).addScaledVector(dir, .3); o.y = Yy + 1.6; const di = t.clone().sub(o).normalize(); const h = D.pickDevice({ origin: o, direction: di }, 5); hits.push(h ? +h.dist.toFixed(2) : null); });
  r.pickThrones = hits;
  // the outer flank of a lung: a horizontal ray tangent at 0.9 of its real half width
  v.lungs.updateMatrixWorld(true); const F = v.lungs.children.find((o) => o.renderOrder === 9), bx = new THREE.Box3().setFromObject(F); const hw = (bx.max.x - bx.min.x) / 2, hz = (bx.max.z - bx.min.z) / 2;
  r.lungHalf = [hw, hz].map((q) => +q.toFixed(2)); r.pickBox = d.pick[0];
  // masks against heads
  const p = V3(), q0 = new THREE.Quaternion(), sc = V3(); r.masks = [];
  for (let i = 0; i < 6; i++) { v.masks.getMatrixAt(i, m4); m4.decompose(p, q0, sc); const h = game.entities.map.get(ids[i]).model.j.head.localToWorld(V3(0, 1.5, -4.05)); r.masks.push(+(p.distanceTo(h) * 1000).toFixed(1)); }
  r.near = D._drawStats(d); r.nearTier = d.tierN;
  r.tiers = [20, 40, 60, 75, 100, 125, 140, 170].map((n) => { look(cam, d.mid, [n, 1, 0]); steps(D, cam, 30); const q = D._drawStats(d); return [n, d.tierN, q.draws, q.tris, Array.from(d.bk).map((b) => +b.toFixed(2))]; });
  // without power, off, still: does it move, does it shine
  look(cam, d.mid, [2, -1, 9]);
  const st = Object.assign({}, KJ.demo.st);
  const see = (S, pw) => { d.st = S; d.pw = pw; steps(D, cam, 900); const A = [v.s.ph, v.lungs.scale.x, v.mF.uInner, v.coreDv.uI, v.air.uBT, d.pwK, d.glowK]; let lo = 9, hi = -9, l1 = 9, l2 = -9; steps(D, cam, 720, () => { lo = Math.min(lo, v.lungs.scale.x); hi = Math.max(hi, v.lungs.scale.x); l1 = Math.min(l1, v.coreDv.uI); l2 = Math.max(l2, v.coreDv.uI); }); return { phMoved: +(v.s.ph - A[0]).toFixed(3), swing: +(hi - lo).toFixed(3), light: [+l1.toFixed(2), +l2.toFixed(2)], pwK: +d.pwK.toFixed(2), glowK: +d.glowK.toFixed(2) }; };
  r.states = { run: see(st, 1), pw0: see(st, 0), pw01: see(st, .1), off: see({ ...st, on: false }, 1), still: see({ ...st, still: 1 }, 1), stutterNoPower: see({ ...st, rh: .3 }, 1), rh1: see({ ...st, rh: 1 }, 1) };
  // looks
  d.st = st; d.pw = 1; const snap = () => JSON.stringify([d.u.uGlowC.getHex ? d.u.uGlowC.getHex() : d.u.uGlowC, v.mF.uTint, v.mF.uVeinC, v.mF.uInnerC, v.coreDv.uColor, d.look]);
  r.looks = {}; const base = d.cfg; for (const [k, val] of [['membrane', '#ff0000'], ['breath', '#ff0000'], ['lk_hue', '#ff0000'], ['lk_light', 0.2], ['lk_membrane', 1]]) { d.cfg = base; D._looks(d); steps(D, cam, 200); const a = snap(); d.cfg = { ...base, [k]: val }; D._looks(d); steps(D, cam, 200); r.looks[k] = a !== snap(); }
  r.errs = [...D._errs.entries()].map((e) => String(e).slice(0, 200));
  return r;
});
console.log(JSON.stringify(out, null, 1));
