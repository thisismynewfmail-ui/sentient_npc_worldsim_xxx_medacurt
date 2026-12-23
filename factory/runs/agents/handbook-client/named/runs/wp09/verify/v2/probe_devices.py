"""Verifier probe (WP-09, round 1): devices.js's echo round women of 1.50, 1.67 and 1.92 m in the echo's server modes
(speak, silence, struggle = rage, despair, limp) and two facings: the plate and its arm against her head box and her
body (trunk, upper arms, neck), the bench's slab under her hips (in her own frame), her shins clear of it; the Maw's
tray and the Memory Loom for taller women (1.72..1.85 m, a note for the halo). Run from the worktree root."""
import json, os, shutil, sys, tempfile
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_hollow_people as T   # noqa: E402

SRC = T.DEVICES_JS
CUT = "  const E = place('echo', 8, 8, 1, 0.0625, 'speak', { on: 1 });"
assert SRC.count(CUT) == 1
head = SRC.split(CUT)[0]
PROBE = head + r"""
  const cases = [];
  const MODES = [['speak', 0.1, 0.1], ['silence', 0.3, 0.05], ['struggle', 1, 0], ['despair', 0.1, 0.6], ['limp', 0, 1]];
  let xi = 0;
  for (const h of [1.5, 1.67, 1.92]) for (const [md, sg, sa] of MODES) for (const f of [1, 2]) {
    const x = 8 + 6 * (xi % 10), z = 8 + 6 * Math.floor(xi / 10); xi++;
    const e = place('echo', x, z, f, 0.0625, md, { on: 1 }, Object.assign({}, woman, { h }));
    e.last.hold.sg = sg; e.last.hold.sa = sa;
    game.entities.map.delete(e.id); e.id = 'p_echo_' + xi; e.last.hold.at = [x, Y, z]; game.entities.map.set(e.id, e);
    // the device tile names its occupant by id
    const c = chunkOf(x, z); c.tiles[String(idx(x, Y, z))].occ = [e.id];
    cases.push({ e, x, z, h, md, f });
  }
  const mems = [1.5, 1.6, 1.67, 1.72, 1.75, 1.8, 1.85, 1.92].map((h, i) => { const x = 8 + 6 * i, z = 60; const e = place('memory', x, z, 2, 0.5, 'relive', { on: 1 }, Object.assign({}, woman, { h }));
    game.entities.map.delete(e.id); e.id = 'p_mem_' + i; game.entities.map.set(e.id, e); const c = chunkOf(x, z); c.tiles[String(idx(x, Y, z))].occ = [e.id]; return { h, e, x, z }; });
  const D = new DeviceVisuals(game, null);
  for (const c of chunks.values()) D.onChunk(c);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  const step = (n, cx, cz) => {
    for (let i = 0; i < n; i++) {
      for (const e of people) e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: e.last.hold }, { worldPos: e.obj.position, dist: 6 });
      D.update(1 / 30, cam);
    }
    game.scene.updateMatrixWorld(true);
  };
  const solids = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'throat', 'resin'].map((k) => D.S.m[k]));
  const verts = (roots, fn, only) => {
    const Mx = new THREE.Matrix4(), I = new THREE.Matrix4(), q = new THREE.Vector3();
    for (const root of roots) root.traverse((o) => {
      if (!o.isMesh || !o.visible || !solids.has(o.material)) return;
      if (only && !only(o)) return;
      const pos = o.geometry.attributes.position, n = o.isInstancedMesh ? o.count : 1;
      for (let k = 0; k < n; k++) {
        if (o.isInstancedMesh) { o.getMatrixAt(k, I); Mx.multiplyMatrices(o.matrixWorld, I); } else Mx.copy(o.matrixWorld);
        for (let i = 0; i < pos.count; i++) fn(q.fromBufferAttribute(pos, i).applyMatrix4(Mx), o);
      }
    });
  };
  const ab = new THREE.Vector3(), ap = new THREE.Vector3();
  const dseg = (q, a, b) => { ab.subVectors(b, a); const t = Math.max(0, Math.min(1, ap.subVectors(q, a).dot(ab) / Math.max(1e-9, ab.lengthSq()))); return ap.copy(a).addScaledVector(ab, t).distanceTo(q); };
  const res = [];
  const R = { echo: [], mem: [] };
  for (let r = 0; r < 8; r++) {
    // the camera near each echo in turn (LOD: f.full needs the camera close)
    for (const c of cases) {
      cam.position.set(c.x + 0.5, Y + 1.6, c.z + 3); cam.lookAt(c.x + 0.5, Y + 1, c.z + 0.5); cam.updateMatrixWorld();
      step(r ? 3 : 40);
      const vis = D.devAt(c.x, Y, c.z).vis, j = c.e.model.j, mm = c.e.model, B = mm.B;
      const w = (jn, x = 0, y = 0, z = 0) => j[jn].localToWorld(new THREE.Vector3(x, y, z));
      const trunk = [[w('hips'), w('chest')], [w('chest'), w('neck')], [w('neck'), w('head')]];
      const arms = [[w('shoulderL'), w('elbowL')], [w('shoulderR'), w('elbowR')], [w('elbowL'), w('elbowL', 0, -B.lowerArm, 0)], [w('elbowR'), w('elbowR', 0, -B.lowerArm, 0)]];
      let inHead = 0, deepHead = 0, nearTrunk = 1e9, nearArm = 1e9, n = 0, toMouth = 1e9, toThroat = 1e9, toFace = 1e9;
      const mouthP = j.head.localToWorld(new THREE.Vector3(0, 1.25, -4.1)), throatP = j.head.localToWorld(new THREE.Vector3(0, -0.6, -1.7));
      const hl = new THREE.Vector3();
      verts([vis.att], (q) => {
        n++;
        hl.copy(q); j.head.worldToLocal(hl);
        const d = Math.min(4 - Math.abs(hl.x), hl.y, 8 - hl.y, 4 - Math.abs(hl.z));
        if (d > 0.3) inHead++; deepHead = Math.max(deepHead, d);
        toMouth = Math.min(toMouth, q.distanceTo(mouthP)); toThroat = Math.min(toThroat, q.distanceTo(throatP));
        if (hl.z < -4 && Math.abs(hl.x) < 4 && hl.y > 0 && hl.y < 8) toFace = Math.min(toFace, (-4 - hl.z) * mm.s);
        for (const [a, b] of trunk) nearTrunk = Math.min(nearTrunk, dseg(q, a, b));
        for (const [a, b] of arms) nearArm = Math.min(nearArm, dseg(q, a, b));
      }, (o) => o.material === D.S.m.chitin);
      // the bench (bone, static base): its top slab's extent in her own frame (the obj group: facing f)
      let bx0 = 1e9, bx1 = -1e9, bz0 = 1e9, bz1 = -1e9, top = -1e9;
      const ql = new THREE.Vector3();
      verts([vis.grp], (q) => { if (q.y - Y > 0.2) { ql.copy(q); c.e.obj.worldToLocal(ql); bx0 = Math.min(bx0, ql.x); bx1 = Math.max(bx1, ql.x); bz0 = Math.min(bz0, ql.z); bz1 = Math.max(bz1, ql.z); top = Math.max(top, q.y - Y); } },
        (o) => o.material === D.S.m.bone);
      const loc = (p) => c.e.obj.worldToLocal(p.clone());
      const hips = loc(w('hips')), kL = loc(w('kneeL')), aL = loc(w('ankleL')), kR = loc(w('kneeR')), aR = loc(w('ankleR'));
      const shinIn = [[kL, aL], [kR, aR]].some(([k, a]) => [0, 0.25, 0.5, 0.75, 1].some((t) => { const px2 = k.x + (a.x - k.x) * t, pz = k.z + (a.z - k.z) * t, py = k.y + (a.y - k.y) * t;
        return px2 > bx0 && px2 < bx1 && pz > bz0 && pz < bz1 && py < top - 0.0625 && py > top - 0.0625 - 0.05; }));
      const hipsOver = hips.x > bx0 && hips.x < bx1 && hips.z > bz0 && hips.z < bz1;
      if (r === 7 || r === 0) R.echo.push({ h: c.h, md: c.md, f: c.f, r, n, inHead, deepHead: +deepHead.toFixed(2), nearTrunk: +nearTrunk.toFixed(3), nearArm: +nearArm.toFixed(3), toMouth: +toMouth.toFixed(3), toThroat: +toThroat.toFixed(3), toFace: +toFace.toFixed(3),
        slab: [bx0, bx1, bz0, bz1].map((v) => +v.toFixed(2)), top: +top.toFixed(3), hips: [hips.x, hips.y, hips.z].map((v) => +v.toFixed(2)), knees: [kL.z, kR.z].map((v) => +v.toFixed(2)), hipsOver, shinIn });
    }
  }
  for (const me of mems) {
    cam.position.set(me.x + 0.5, Y + 1.6, me.z + 3); cam.lookAt(me.x + 0.5, Y + 1, me.z + 0.5); cam.updateMatrixWorld();
    step(40);
    const vis = D.devAt(me.x, Y, me.z).vis, hj = me.e.model.j.head, h = new THREE.Vector3();
    let deep = 0, n2 = 0, deepLow = 0, nLow = 0; const gl = new THREE.Vector3();
    verts([vis.grp, vis.att], (q) => { h.copy(q); hj.worldToLocal(h); const d = Math.min(4 - Math.abs(h.x), h.y, 8 - h.y, 4 - Math.abs(h.z)); if (d > 0.6) n2++; deep = Math.max(deep, d);
      gl.copy(q); vis.grp.worldToLocal(gl); if (gl.y < 1.5) { if (d > 0.6) nLow++; deepLow = Math.max(deepLow, d); } });
    R.mem.push({ h: me.h, deep: +deep.toFixed(2), n: n2, belowHaloDeep: +deepLow.toFixed(2), belowHaloN: nLow });
  }
  out.R = R;
  out.errors = [...D._errs.keys()];
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""

def main():
    node = shutil.which("node")
    tmp = tempfile.mkdtemp(prefix="v2_dev_")
    try:
        T.copy_modules(tmp)
        res = T.node_run(node, tmp, "dev.mjs", PROBE)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if not res or res.get("error"):
        print("ERROR", res and res.get("error")); return 1
    E = res["R"]["echo"]
    print("echo cases:", len(E), "errors:", res["errors"])
    for e in E:
        print(json.dumps(e))
    print("worst inHead", max(e["inHead"] for e in E), "deepest", max(e["deepHead"] for e in E))
    print("nearest trunk", min(e["nearTrunk"] for e in E), "nearest arm", min(e["nearArm"] for e in E))
    print("nearest vertex of the plate or its arm to her mouth", min(e["toMouth"] for e in E), "to her throat", min(e["toThroat"] for e in E), "in front of her face (depth)", min(e["toFace"] for e in E))
    print("hips over the slab:", all(e["hipsOver"] for e in E), " a shin through the slab:", any(e["shinIn"] for e in E))
    print("memory, taller women:", res["R"]["mem"])
    return 0

sys.exit(main())
