// movers.mjs: stand-ins for the other ways of transport, in any hall (rough shapes, only to judge its light on them: the real ones are ways4's): along one long wall a raised belt on bone brackets with
// cassettes and spools (2.7 m), along the other a bucket rope over pylons (4.3 m); at the far end an endless hoist from the floor to the vault, a screw in a ribbed glass tube, a hopper on legs with its chute
//   addMovers(C, B, hall {box [x0, y0, z0, x1, y1, z1]}, floor, {only: 'belt,rope,hoist,screw,hopper'}); every surface takes the light of its own place, as the real ones will
import * as THREE from 'three';
export function addMovers(C, { bio, bm }, hall, floor, o = {}) {
  const S = C.game.hollow.devices.S.m, G = new THREE.Group(), w = C.world, { box, cyl, tube, torus, merge } = bio, { APPLY, FLUIDS } = bm, raw = bio.rawCol, only = o.only ? o.only.split(',') : null;
  const ll = (x, y, z) => { const L = w.lightAt(x, y, z); return new THREE.Vector3(L[0] / 15, L[1] / 15, 1); };
  const mesh = (g, m, dv, M) => { const q = new THREE.Mesh(g, m); q.userData.dv = dv; q.onBeforeRender = APPLY; q.matrixAutoUpdate = false; q.matrix.copy(M); G.add(q); };
  const lit = (L, g = 0) => ({ uLL: L, uGlowC: raw(0.75, 0.95, 0.8), uGlowI: g, uFloorY: -1e4 });
  const b = hall.box, X = b[3] - b[0] + 1, Z = b[5] - b[2] + 1, alongX = X >= Z, L = Math.max(X, Z), W = Math.min(X, Z), y0 = floor;
  // (u: along the hall 0..L, v: across it 0..W)
  const at = (u, v) => (alongX ? [b[0] + u, b[2] + v] : [b[0] + v, b[2] + u]), yaw = alongX ? 0 : -Math.PI / 2;
  const M = (u, v, y) => { const [x, z] = at(u, v); return new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z); };
  const open = (x, y, z) => { const i = w.get(Math.floor(x), Math.floor(y), Math.floor(z)); return i === 0 || !(C.T && C.T.opaque[i]); };
  const vault = (u, v) => { const [x, z] = at(u, v); let y = y0 + 2; while (y < y0 + 20 && open(x, y, z)) y++; return y; };
  const want = (k) => !only || only.includes(k), hang = [];
  if (want('belt')) for (let u = 1; u + 2 <= L - 1; u += 2) {
    const v = 1.1, y = y0 + 2.7, [x, z] = at(u + 1, v), l = ll(x, y + 0.3, z), m = M(u + 1, v, y);
    mesh(merge([box(2, 0.05, 0.72, [0, 0.0, 0])]), S.tread || S.metal, { uLL: l, uGlowC: raw(0.4, 1, 0.6), uGlowI: 0.5, uScroll: 0.2 }, m);
    mesh(merge([-1, 1].flatMap((s) => [tube([[-1, 0.05, s * 0.42], [1, 0.05, s * 0.42]], 0.05, 0.05, { radial: 6, segs: 4 })]).concat([tube([[0, -0.05, 0.42], [0, -0.35, 0.1], [0, -1.0, -0.55], [0, -1.5, -0.95]], 0.07, 0.1, { radial: 7, segs: 8 })])), S.bone, lit(l), m);
    mesh(merge([-0.75, -0.25, 0.25, 0.75].map((q) => { const g = cyl(0.07, 0.07, 0.8, 8, [0, 0, 0]); g.rotateX(Math.PI / 2); g.translate(q, -0.1, 0); return g; })), S.metal, lit(l), m);
    const k = (u / 2 | 0) % 3; if (k === 0) mesh(box(0.7, 0.36, 0.5, [0, 0.21, 0]), S.chitin, lit(l), m); else if (k === 1) mesh(merge([cyl(0.14, 0.14, 0.34, 10, [-0.3, 0.2, 0]), cyl(0.14, 0.14, 0.34, 10, [0.25, 0.2, 0.05])]), S.bone, lit(l), m); else mesh(merge([box(0.4, 0.06, 0.5, [0, 0.06, 0]), box(0.4, 0.06, 0.5, [0.02, 0.14, 0]), box(0.4, 0.06, 0.5, [-0.03, 0.22, 0])]), S.metal, lit(l), m);
  }
  if (want('rope')) { const v = W - 1.6, step = 7, y = y0 + Math.min(4.9, vault(L / 2, v) - y0 - 1.2); for (let u = 1; u + step <= L; u += step) {
    const [x, z] = at(u + step / 2, v), l = ll(x, y - 0.6, z), m = M(u + step / 2, v, y), sag = (q) => -0.55 * (1 - (2 * q / step) ** 2);
    mesh(merge([tube([-3.5, -2, 0, 2, 3.5].map((q) => [q, sag(q), 0]), 0.035, 0.035, { radial: 5, segs: 14 })]), S.sinew, lit(l), m);
    mesh(merge([tube([[-3.5, -(y - y0), 0.6], [-3.5, -2, 0.25], [-3.5, 0.15, 0]], 0.13, 0.08, { radial: 7, segs: 10 }), torus(0.2, 0.045, [-3.5, 0.02, 0], [0, 0, 0], 6, 14)]), S.bone, lit(l), m);
    for (const q of [-2.3, 0, 2.3]) { const mq = M(u + step / 2 + q, v, y + sag(q)); mesh(merge([cyl(0.34, 0.2, 0.42, 9, [0, -0.72, 0]), torus(0.34, 0.03, [0, -0.51, 0], [Math.PI / 2, 0, 0], 5, 14)]), S.metal, lit(l), mq);
      mesh(merge([-1, 1].map((s) => tube([[0, 0, 0], [0, -0.2, s * 0.2], [0, -0.52, s * 0.34]], 0.025, 0.02, { radial: 5, segs: 5 }))), S.sinew, lit(l), mq);
      const g = new THREE.OctahedronGeometry(0.26, 0); g.setIndex([...Array(g.attributes.position.count).keys()]); g.scale(1, 0.45, 1); g.translate(0, -0.5, 0); mesh(g, S.cryst, { uLL: l, uColor: q === 0 ? raw(0.95, 0.6, 0.2) : raw(0.85, 0.88, 0.9), uI: 0.15 }, mq); }
  } }
  if (want('hoist')) { const u = L - 2.6, v = W * 0.5, H = vault(u, v) - y0, [x, z] = at(u, v), l = ll(x, y0 + H * 0.45, z), m = M(u, v, y0), links = [];
    for (let s = -1; s <= 1; s += 2) for (let y = 0.9, i = 0; y < H - 0.9; y += 0.3, i++) links.push(torus(0.12, 0.04, [0, y, s * 0.55], [0, i % 2 ? Math.PI / 2 : 0, 0], 5, 9));
    const wheel = (y) => { const g = [torus(0.55, 0.09, [0, y, 0], [0, Math.PI / 2, 0], 7, 22), cyl(0.12, 0.12, 0.5, 8, [0, 0, 0])]; g[1].rotateZ(Math.PI / 2); g[1].translate(0, y, 0); for (let i = 0; i < 10; i++) { const a = i / 10 * Math.PI * 2; g.push(box(0.12, 0.12, 0.12, [0, y + Math.sin(a) * 0.62, Math.cos(a) * 0.62])); } return merge(g); };
    mesh(merge(links), S.metal, lit(l), m); mesh(wheel(0.9), S.bone, lit(ll(x, y0 + 1.2, z)), m); mesh(wheel(H - 0.9), S.bone, lit(ll(x, y0 + H - 1.3, z)), m);
    for (let y = 2, i = 0; y < H - 1.6; y += 1.9, i++) for (const s of [-1, 1]) { const mq = M(u, v + s * 0.55, y0 + y), lq = ll(x, y0 + y, z), a = s * 0.42; mesh(merge([box(0.9, 0.06, 0.6, [0, -0.35, a]), box(0.9, 0.05, 0.6, [0, 0.35, a]), ...[-0.42, -0.14, 0.14, 0.42].map((q) => tube([[q, 0.35, a + 0.28], [q, 0, a + 0.36], [q, -0.35, a + 0.28]], 0.025, 0.025, { radial: 5, segs: 5 }))]), S.bone, lit(lq), mq); if (s > 0 || i % 2) mesh(box(0.66, 0.42, 0.42, [0, -0.1, a]), S.chitin, lit(lq), mq); } }
  if (want('screw')) { const u = L - 5.2, v = 2.2, H = Math.min(5.2, vault(u, v) - y0 - 0.4), [x, z] = at(u, v), l = ll(x, y0 + 2.2, z), m = M(u, v, y0), blade = [];
    for (let i = 0; i < 90; i++) { const a = i * 0.42, y = 0.4 + i * (H - 0.8) / 90; blade.push(box(0.34, 0.03, 0.17, [0.17, 0, 0]).rotateZ(0.12).rotateY(-a).translate(0, y, 0)); }
    mesh(merge(blade.concat([cyl(0.05, 0.05, H - 0.5, 8, [0, H / 2, 0])])), S.bone, lit(l), m);
    mesh(merge(Array.from({ length: Math.floor(H / 0.45) }, (_, i) => torus(0.42, 0.035, [0, 0.4 + i * 0.45, 0], [Math.PI / 2, 0, 0], 5, 18)).concat([0, 1, 2, 3].map((i) => tube([[0.42 * Math.cos(i * 1.57), 0.1, 0.42 * Math.sin(i * 1.57)], [0.42 * Math.cos(i * 1.57), H - 0.2, 0.42 * Math.sin(i * 1.57)]], 0.03, 0.03, { radial: 5, segs: 4 })))), S.metal, lit(l), m);
    if (S.glassF) mesh(cyl(0.4, 0.4, H - 0.3, 20, [0, H / 2, 0]), S.glassF, { uLL: l, uTint: raw(0.5, 0.7, 0.65), uAlpha: 0.25, uMist: 0 }, m); }
  if (want('hopper')) { const u = L - 6.5, v = W - 3.2, [x, z] = at(u, v), l = ll(x, y0 + 3, z), m = M(u, v, y0);
    const cone = merge([cyl(1.05, 0.25, 1.3, 12, [0, 3.4, 0]), cyl(1.05, 1.05, 0.35, 12, [0, 4.2, 0]), tube([[0, 2.75, 0], [0.1, 2.2, 0], [0.7, 1.4, 0], [1.1, 1.0, 0]], 0.2, 0.17, { radial: 9, segs: 9 })]);
    mesh(cone, S.metal, lit(l), m); mesh(merge([0, 1, 2, 3].map((i) => { const a = 0.78 + i * 1.57, c = Math.cos(a), s = Math.sin(a); return tube([[c * 1.0, 3.9, s * 1.0], [c * 1.15, 2, s * 1.15], [c * 1.25, 0, s * 1.25]], 0.075, 0.11, { radial: 7, segs: 7 }); }).concat([torus(1.07, 0.06, [0, 4.35, 0], [Math.PI / 2, 0, 0], 6, 24), torus(1.07, 0.05, [0, 4.02, 0], [Math.PI / 2, 0, 0], 6, 24)])), S.bone, lit(l), m);
    const g = new THREE.OctahedronGeometry(0.9, 1); g.setIndex([...Array(g.attributes.position.count).keys()]); g.scale(1, 0.35, 1); g.translate(0, 4.35, 0); mesh(g, S.cryst, { uLL: l, uColor: raw(0.9, 0.55, 0.15), uI: 0.15 }, m); }
  C.scene.add(G);
  return G;
}
