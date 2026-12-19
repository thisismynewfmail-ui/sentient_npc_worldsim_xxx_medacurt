// P3: the KIND v2 contract's variant(dev) and atOf(dev, out) (CLIENT 3.1): does the manager use them?
out.p3 = G(() => {
  const K = kindDef('batchy');
  const calls = [];
  const parts0 = K.parts;
  K.parts = function (q, ...rest) { calls.push({ q, rest: rest.map(String) }); return parts0.call(this, q, ...rest); };
  K.variant = (dev) => String((dev.g && dev.g.seg) || 0);
  const L = kindDef('landmark');
  L.atOf = (dev, o) => { o.set(dev.pos[0] + 0.5, dev.pos[1] + 1, dev.pos[2] + 40.5); return o; };
  const g = makeGame(), cam = g.camera;
  const pa = place(g, 'batchy', 8, 8, { empty: true, tile: { g: { seg: 0 } } });
  const pb = place(g, 'batchy', 12, 8, { empty: true, tile: { g: { seg: 0 } } });
  const pc = place(g, 'batchy', 16, 8, { empty: true, tile: { g: { seg: 2 } } });
  const pd = place(g, 'batchy', 20, 8, { empty: true, tile: { g: { seg: 2 } } });
  const pl = place(g, 'landmark', 8, 300, { empty: true });
  const D = new DeviceVisuals(g, null);
  for (const c of g.world.chunks.values()) D.onChunk(c);
  cam.position.set(14, 42, 14); cam.lookAt(14, 40, 8); cam.updateMatrixWorld();
  frames(D, cam, 40);
  const devs = [pa, pb, pc, pd].map((p) => D.devAt(p[0], p[1], p[2]));
  const batches = D._batchList.filter((b) => b.count > 0).map((b) => ({ key: b.key, count: b.count, kv: b.kv, sameGeo: b.meshes.map((m) => { const kg = D._kgeo[b.kv]; return !!kg && m.geometry.attributes.position === kg.base[m.name.split(" ").pop()].attributes.position; }) }));
  const lm = D.devAt(pl[0], pl[1], pl[2]);
  // the camera 2 m from where atOf says the landmark's middle is: its tier should be near (0) if atOf were used
  cam.position.set(pl[0] + 0.5, pl[1] + 1, pl[2] + 42.5); cam.updateMatrixWorld();
  frames(D, cam, 20);
  const res = { partsCalls: calls, bkeys: devs.map((d) => d.bkey), batches, landmark: { mid: lm.mid.toArray().map((x) => +x.toFixed(2)), dist: +lm.dist.toFixed(1), tier: lm.tierN, built: !!lm.vis } };
  D.dispose();
  return res;
});
