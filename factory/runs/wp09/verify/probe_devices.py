"""Verifier probes for WP-09, the device world (run from the worktree root through hrun): the echo's bench under her
horizontally (hips over it, calves clear of it), the plate and its arm clear of her body over modes, moments and heights;
the Memory Loom's halo against taller women (pre-existing, for the coordinator)."""
import json, os, shutil, sys, tempfile
ROOT = os.getcwd()
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_hollow_people as T   # noqa: E402

SRC = T.DEVICES_JS
head, rest = SRC.split("  const E = place('echo', 8, 8, 1, 0.0625, 'speak', { on: 1 });", 1)
PROBE = head + r"""
  const cases = [];
  const MODES = [['speak', 0, 0], ['panic', 1, 0], ['terror', 1, 0], ['call', 0, 0], ['despair', 0, 1], ['struggle', 1, 0.5], ['silence', 0, 0]];
  const HS = [1.5, 1.67, 1.92];
  let xi = 0;
  for (const h of HS) for (const [md, sg, sa] of MODES) for (const f of [1, 2]) {
    const x = 8 + 6 * (xi % 7), z = 8 + 6 * Math.floor(xi / 7); xi++;
    const e = place('echo', x, z, f, 0.0625, md, { on: 1 }, Object.assign({}, woman, { h }));
    e.last.hold.sg = sg; e.last.hold.sa = sa;
    game.entities.map.delete(e.id); e.id = 'p_echo_' + xi; game.entities.map.set(e.id, e);
    cases.push({ e, x, z, h, md, f });
  }
  const tall = [1.72, 1.75, 1.8, 1.83].map((h, i) => { const e = place('memory', 8 + 6 * i, 50, 2, 0.5, 'relive', { on: 1 }, Object.assign({}, woman, { h }));
    game.entities.map.delete(e.id); e.id = 'p_mem_' + i; game.entities.map.set(e.id, e); return { h, e, x: 8 + 6 * i, z: 50 }; });
  const D = new DeviceVisuals(game, null);
  for (const c of chunks.values()) D.onChunk(c);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500);
  cam.position.set(26, Y + 2, 26); cam.lookAt(26, Y + 1, 20); cam.updateMatrixWorld();
  const step = (n) => {
    for (let i = 0; i < n; i++) {
      for (const e of people) e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: e.last.hold }, { worldPos: e.obj.position, dist: 6 });
      D.update(1 / 30, cam);
    }
    game.scene.updateMatrixWorld(true);
  };
  step(90);
  const solids = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'throat', 'resin'].map((k) => D.S.m[k]));
  const verts = (vis, fn) => {
    const Mx = new THREE.Matrix4(), I = new THREE.Matrix4(), q = new THREE.Vector3();
    for (const root of [vis.grp, vis.att]) root.traverse((o) => {
      if (!o.isMesh || !o.visible || !solids.has(o.material)) return;
      const pos = o.geometry.attributes.position, n = o.isInstancedMesh ? o.count : 1;
      for (let k = 0; k < n; k++) {
        if (o.isInstancedMesh) { o.getMatrixAt(k, I); Mx.multiplyMatrices(o.matrixWorld, I); } else Mx.copy(o.matrixWorld);
        for (let i = 0; i < pos.count; i++) fn(q.fromBufferAttribute(pos, i).applyMatrix4(Mx), o, k);
      }
    });
  };
  const ab = new THREE.Vector3(), ap = new THREE.Vector3();
  const dseg = (q, a, b) => { ab.subVectors(b, a); const t = Math.max(0, Math.min(1, ap.subVectors(q, a).dot(ab) / Math.max(1e-9, ab.lengthSq()))); return ap.copy(a).addScaledVector(ab, t).distanceTo(q); };
  const res = [];
  for (let r = 0; r < 8; r++) {
    if (r) step(7);
    for (const c of cases) {
      const e = c.e, mj = e.model.j, B = e.model.B, S = e.model.s;
      const W = (jn, x = 0, y = 0, z = 0) => mj[jn].localToWorld(new THREE.Vector3(x, y, z));
      const vis = D.devAt(c.x, Y, c.z).vis;
      // the bench's box (all bone vertices of the cistern), in the world; her hips, knees, ankles
      const bb = new THREE.Box3();
      verts(vis, (q, o) => { if (o.material === D.S.m.bone) bb.expandByPoint(q); });
      const hips = W('hips'), kL = W('kneeL'), kR = W('kneeR'), aL = W('ankleL'), aR = W('ankleR');
      // device-forward: her facing (the knees' side of the hips)
      const fwd = new THREE.Vector3().subVectors(kL, hips).setY(0).normalize();
      const inX = (p) => p.x >= bb.min.x && p.x <= bb.max.x, inZ = (p) => p.z >= bb.min.z && p.z <= bb.max.z;
      // where the hips sit along her facing, measured from the bench's middle; how far past its front edge the knees are
      const mid = bb.getCenter(new THREE.Vector3());
      const along = (p) => new THREE.Vector3().subVectors(p, mid).setY(0).dot(fwd);
      const halfDepth = Math.abs(fwd.x) > 0.5 ? (bb.max.x - bb.min.x) / 2 : (bb.max.z - bb.min.z) / 2;
      // the calves: nearest bench vertex to the shin segments; the thighs' underside to the bench top
      let calf = 1e9, armBody = 1e9, armWhat = '';
      const shinR = (B.shinW || 3.6) / 2 * S;
      verts(vis, (q, o) => { if (o.material !== D.S.m.bone) return; calf = Math.min(calf, dseg(q, kL, aL) - shinR, dseg(q, kR, aR) - shinR); });
      // the plate's arm (instanced chitin cylinders in vis.att) against her trunk, shoulders and arms (not the head)
      const segs = [['trunk', W('hips'), W('chest', 0, B.chestH || 6, 0), (B.chestD || 3.8) / 2 * S],
        ['shoulderR-arm', W('shoulderR'), W('elbowR'), (B.armW || 3) / 2 * S], ['shoulderL-arm', W('shoulderL'), W('elbowL'), (B.armW || 3) / 2 * S],
        ['neck', W('neck'), W('head'), 1.6 * S]];
      verts(vis, (q, o) => { if (!(o.isInstancedMesh && o.material === D.S.m.chitin)) return;
        for (const [nm, a, b, rr] of segs) { const d = dseg(q, a, b) - rr; if (d < armBody) { armBody = d; armWhat = nm; } } });
      // the plate's centre against her mouth and throat, and in her head's frame
      const pl = vis.plate.getWorldPosition(new THREE.Vector3());
      const mouth = mj.head.localToWorld(new THREE.Vector3(0, 1.25, -4.1)), throat = mj.head.localToWorld(new THREE.Vector3(0, -0.6, -1.7));
      res.push({ h: c.h, md: c.md, f: c.f, r, hipsIn: inX(hips) && inZ(hips), hipsAlong: along(hips), kneeAlong: Math.min(along(kL), along(kR)), halfDepth,
        calf, thighLow: hips.y - B.legD / 2 * S, top: bb.max.y, armBody, armWhat, toMouth: pl.distanceTo(mouth), toThroat: pl.distanceTo(throat),
        anklesY: Math.max(aL.y, aR.y) - Y - 0.0625 });
    }
  }
  // summarise per case: worst over the moments
  const sum = {};
  for (const x of res) {
    const k = x.h + ' ' + x.md + ' f' + x.f;
    const s = sum[k] || (sum[k] = { hipsInAll: true, hipsAlong: [1e9, -1e9], kneeAlong: 1e9, halfDepth: x.halfDepth, calfMin: 1e9, armBodyMin: 1e9, armWhat: '', toMouthMin: 1e9, toThroatMin: 1e9, seatGap: [1e9, -1e9] });
    s.hipsInAll = s.hipsInAll && x.hipsIn; s.hipsAlong = [Math.min(s.hipsAlong[0], x.hipsAlong), Math.max(s.hipsAlong[1], x.hipsAlong)];
    s.kneeAlong = Math.min(s.kneeAlong, x.kneeAlong); s.calfMin = Math.min(s.calfMin, x.calf);
    if (x.armBody < s.armBodyMin) { s.armBodyMin = x.armBody; s.armWhat = x.armWhat; }
    s.toMouthMin = Math.min(s.toMouthMin, x.toMouth); s.toThroatMin = Math.min(s.toThroatMin, x.toThroat);
    const gap = x.thighLow - x.top; s.seatGap = [Math.min(s.seatGap[0], gap), Math.max(s.seatGap[1], gap)];
  }
  for (const k in sum) for (const f in sum[k]) { const v = sum[k][f]; if (typeof v === 'number') sum[k][f] = Math.round(v * 1000) / 1000; else if (Array.isArray(v)) sum[k][f] = v.map((y) => Math.round(y * 1000) / 1000); }
  out.echo = sum;
  // the Memory Loom's halo and a taller woman's head
  const inHead = (e, vis) => {
    const h = new THREE.Vector3(), hj = e.model.j.head; let n = 0, deep = 0;
    verts(vis, (q) => { h.copy(q); hj.worldToLocal(h); const d = Math.min(4 - Math.abs(h.x), h.y, 8 - h.y, 4 - Math.abs(h.z)); if (d > 0.6) n++; deep = Math.max(deep, d); });
    return [n, deep];
  };
  out.memoryTall = tall.map((t) => { const [n, deep] = inHead(t.e, D.devAt(t.x, Y, t.z).vis); return { h: t.h, inside: n, deep: Math.round(deep * 100) / 100 }; });
  out.errors = [...D._errs.keys()];
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""

def main():
    node = shutil.which("node")
    tmp = tempfile.mkdtemp(prefix="v_wp09d_")
    try:
        T.copy_modules(tmp)
        r = T.node_run(node, tmp, "probe_devices.mjs", PROBE)
        print(json.dumps(r, indent=1))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return 0 if not T.FAILS else 1

if __name__ == "__main__":
    sys.exit(main())
