// P6: the v1 dynamo with the tile g WP-20's server makes for it (fp/wp13 Devices.geometry: sc the three walkers' body_at
// frames, ax their centroid [0, -3, 0]) - where its model is drawn, against the same dynamo without g
out.p6 = G(() => {
  const res = {};
  for (const withG of [false, true]) {
    const g = makeGame(), cam = g.camera;
    const tile = withG ? { g: { sc: [[-0.9, -3.0, 0.0, 0.0], [0.0, -3.0, 0.0, 0.0], [0.9, -3.0, 0.0, 0.0]], ax: [0.0, -3.0, 0.0] } } : {};
    const [x, y, z] = place(g, 'dynamo', 8, 8, { tile });
    const D = new DeviceVisuals(g, null);
    for (const c of g.world.chunks.values()) D.onChunk(c);
    const d = D.devAt(x, y, z);
    look(cam, d.mid, [6, 0, 8]);
    frames(D, cam, 30);
    d.vis.grp.updateMatrixWorld(true);
    const box = new THREE.Box3().setFromObject(d.vis.grp);
    const s0 = new THREE.Vector3(), seatYaw = D.seatOf(d, 1, s0);
    const kseat = D._toWorld(d, new THREE.Vector3(...kindMeta('dynamo').seats[1].slice(0, 3)));
    res[withG ? 'withG' : 'noG'] = { origin: [d.ox, d.oy, d.oz].map((v) => +v.toFixed(2)), mid: d.mid.toArray().map((v) => +v.toFixed(2)),
      boxMinY: +box.min.y.toFixed(2), boxMaxY: +box.max.y.toFixed(2), anchorY: y, seatFromG: s0.toArray().map((v) => +v.toFixed(2)), modelSeat: kseat.toArray().map((v) => +v.toFixed(2)),
      walkerAt: [x + 0.5, y - 3.0, z + 0.5] };
    D.dispose();
  }
  return res;
});
