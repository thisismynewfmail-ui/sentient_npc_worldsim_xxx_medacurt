// P2: the Memory Loom's halo while it eases to a woman put in after the loom was built (and when built with her in it).
// Her figure seated: the harness's skeleton lowered so that her hips are on the seat (an upright torso).
out.p2 = G(() => {
  const res = [];
  for (const h of [1.5, 1.6, 1.67, 1.72, 1.8, 1.85, 1.92]) {
    for (const when of ['after', 'before']) {
      const g = makeGame(), cam = g.camera;
      const [x, y, z] = place(g, 'memory', 8, 8, { empty: true });
      const D = new DeviceVisuals(g, null);
      for (const c of g.world.chunks.values()) D.onChunk(c);
      const d = D.devAt(x, y, z);
      look(cam, d.mid, [2.5, 0.8, 3]);
      const st = kindMeta('memory').seats[0];
      const put = () => {
        const e = addPerson(g, 'n1', [x, y, z], 0, [x + 0.5 + st[0], y + st[1], z + 0.5 + st[2]], 'memory', h);
        e.obj.position.y -= e.model.B.legLen * e.model.s;            // (seated: hips on the seat)
        d.occ = ['n1'];
        return e;
      };
      let e = null;
      if (when === 'before') e = put();
      frames(D, cam, 30);
      if (when === 'after') e = put();
      let clipFrames = 0, worst = -9, firstClear = -1;
      const q = new THREE.Vector3();
      for (let i = 0; i < 90; i++) {
        frames(D, cam, 1);
        const v = d.vis;
        v.grp.updateMatrixWorld(true); e.obj.updateMatrixWorld(true);
        const head = e.model.j.head, hinv = new THREE.Matrix4().copy(head.matrixWorld).invert();
        const pos = v.halo.geometry.attributes.position, M = new THREE.Matrix4().multiplyMatrices(hinv, v.halo.matrixWorld);
        let inside = 0, deep = -9;
        for (let k = 0; k < pos.count; k++) {
          q.fromBufferAttribute(pos, k).applyMatrix4(M);
          const dd = Math.min(4.3 - Math.abs(q.x), q.y, 8.3 - q.y, 4.3 - Math.abs(q.z));
          if (dd > 0) inside++;
          deep = Math.max(deep, dd);
        }
        if (inside) clipFrames++; else if (firstClear < 0) firstClear = i;
        worst = Math.max(worst, deep);
      }
      res.push({ h, when, clipFrames, worstDeepPx: +worst.toFixed(2), tier: d.tierN, r: +d.vis.haloR.toFixed(3) });
      D.dispose();
    }
  }
  return res;
});
