"""Finding 6: the two untested behaviours - a horizontal origin at every facing, and a batched device's row that goes with it."""
import sys
W = sys.argv[1]
def edit(path, reps):
    s = open(path, encoding="utf-8").read()
    for old, new in reps:
        assert s.count(old) == 1, (s.count(old), old[:140])
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)

edit(W + "/tests/test_hollow_factory_client.py", [
("""kinds - variant
    (geometry, batch and warm-up per kind:variant), atOf, sig (the hub signals), hx, sound.fn;
""", """kinds - variant
    (geometry, batch and warm-up per kind:variant), origin (off to the model's side: on its tile's g.ax at every facing, alone
    and in its batch's row, which goes with the device when a push moves or turns it), atOf, sig (the hub signals), hx,
    sound.fn;
"""),
("""// variant (the static body, its batch and its warm-up per kind:variant, from tile.g), atOf (the middle from tile.g), sig
// (the hub signals), hx (per-slot extras for her pose) and sound.fn (another kind's sound) - on the synthetic kinds
""", """// variant (the static body, its batch and its warm-up per kind:variant, from tile.g), origin (the model's point that stands
// on tile.g.ax), atOf (the middle from tile.g), sig (the hub signals), hx (per-slot extras for her pose) and sound.fn (another
// kind's sound) - on the synthetic kinds
"""),
("""  {
    const g = makeGame(), cam = g.camera;
    const p = place(g, 'landmark', 8, 8, { empty: true, tile: { g: { h: [0, 1, 40] } } });
""", """  {
    // origin: a point well off to the model's side, so that a model turned about any other point shows (the dynamo's own, 3 m
    // under its axle, looks the same turned). It must stand at the anchor's floor centre + g.ax whichever way the device
    // faces: in the batch's rows of four devices, one a facing, and in a lone device's own meshes, turned through the four by
    // pushes. Then a push gives one of the four another place and facing: its row goes there, the other three's stay
    const K = kindDef('batchy'), org0 = K.origin, org = new THREE.Vector3(1.5, 0.25, -0.75), v = new THREE.Vector3(), m = new THREE.Matrix4();
    const FRONT = [[0, -1], [1, 0], [0, 1], [-1, 0]];
    // how far a drawn matrix puts the model's origin from where it belongs, and its front (-z) from the facing's
    const off = (M, p, f, ax) => {
      v.copy(org).applyMatrix4(M);
      const d = Math.max(Math.abs(v.x - p[0] - 0.5 - ax[0]), Math.abs(v.y - p[1] - ax[1]), Math.abs(v.z - p[2] - 0.5 - ax[2]));
      v.set(0, 0, -1).transformDirection(M);
      return +Math.max(d, Math.abs(v.x - FRONT[f][0]), Math.abs(v.y), Math.abs(v.z - FRONT[f][1])).toFixed(4);
    };
    const row = (d) => { const M = d.bat.meshes[0]; M.getMatrixAt(d.brow, m); return m.premultiply(M.matrixWorld); };
    const own = (d) => { d.vis.grp.updateMatrixWorld(true); return d.vis.statics.find((s) => s.part === 'base' && s.mesh.visible).mesh.matrixWorld; };
    const midOff = (d, M) => +v.set(K.at[0], K.at[1], K.at[2]).applyMatrix4(M).distanceTo(d.mid).toFixed(4);
    const push = (D, p, ver, f, ax) => D.onState({ t: 'hdev_state', pos: p, tile: tileFor('batchy', { occ: [null], v: ver, f, g: { ax } }) });
    K.origin = org.toArray();
    try {
      const r = res.origin = { rows: [], own: [], mid: 0 };
      {
        const g = makeGame(), cam = g.camera, D = new DeviceVisuals(g, null), ax = [2, 1, -3];
        const at = [0, 1, 2, 3].map((f) => place(g, 'batchy', 8 + f * 6, 8, { empty: true, tile: { f, g: { ax } } }));
        for (const c of g.world.chunks.values()) D.onChunk(c);
        cam.position.set(18, 50, 24); cam.lookAt(18, 41, 6); cam.updateMatrixWorld();
        frames(D, cam, 40);
        const dv = at.map((p) => D.devAt(p[0], p[1], p[2]));
        r.batched = dv.filter((d) => d.bat && d.bat === dv[0].bat).length;
        dv.forEach((d, f) => { r.rows.push(off(row(d), at[f], f, ax)); r.mid = Math.max(r.mid, midOff(d, row(d))); });
        const others = () => [0, 2, 3].map((i) => row(dv[i]).elements.map((x) => +x.toFixed(4)).join()).join('|'), was = others();
        push(D, at[1], 5, 1, [-1, 0.5, 2]); frames(D, cam, 3);
        r.moved = off(row(dv[1]), at[1], 1, [-1, 0.5, 2]);
        push(D, at[1], 6, 3, [-1, 0.5, 2]); frames(D, cam, 3);
        r.turned = off(row(dv[1]), at[1], 3, [-1, 0.5, 2]);
        r.others = was === others() && dv.every((d) => d.bat && d.bat.count === 4);
        r.errs = [...D._errs.keys()];
        D.dispose();
      }
      const g = makeGame(), cam = g.camera, D = new DeviceVisuals(g, null), ax = [-2, 0.5, 1], p = place(g, 'batchy', 8, 8, { empty: true, tile: { g: { ax } } });
      for (const c of g.world.chunks.values()) D.onChunk(c);
      const d = D.devAt(p[0], p[1], p[2]);
      look(cam, d.mid); frames(D, cam, 20);
      for (const f of [0, 1, 2, 3]) { push(D, p, 5 + f, f, ax); frames(D, cam, 3); r.own.push(d.bat ? null : off(own(d), p, f, ax)); r.mid = Math.max(r.mid, midOff(d, own(d))); }
      r.errs.push(...D._errs.keys());
      D.dispose();
    } finally { K.origin = org0; }
  }
  {
    const g = makeGame(), cam = g.camera;
    const p = place(g, 'landmark', 8, 8, { empty: true, tile: { g: { h: [0, 1, 40] } } });
"""),
("""        T = Cn["atOf"]
""", """        Og = Cn["origin"]
        check(Og["batched"] == 4 and all(x is not None and x < 1e-3 for x in Og["rows"] + Og["own"]) and Og["mid"] < 1e-3 and not Og["errs"],
              "origin: a model's point off to its side stands on its tile's g.ax at every facing - in the batch's rows %s, in a lone device's own meshes %s (m), its "
              "middle with it (%s; %s)" % (Og["rows"], Og["own"], Og["mid"], Og["errs"][:3]))
        check(Og["moved"] < 1e-3 and Og["turned"] < 1e-3 and Og["others"], "... a batched device whose tile's g or facing changes: its row goes with it (%s, %s m "
              "off), the others' stay (%s)" % (Og["moved"], Og["turned"], Og["others"]))
        T = Cn["atOf"]
"""),
])
