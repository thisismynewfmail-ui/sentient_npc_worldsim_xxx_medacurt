"""Finding 3: the Memory Loom waits for her to be drawn in it; its halo rests over the tallest head standing on the chair, comes
down onto hers and never through it; the lens and its arm only once it is on her; the arch raised with it."""
import sys
W = sys.argv[1]
def edit(path, reps):
    s = open(path, encoding="utf-8").read()
    for old, new in reps:
        assert s.count(old) == 1, (s.count(old), old[:140])
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)

edit(W + "/web/js/hollow/devices.js", [
("""// her crown, round enough to clear the head and the hair of any woman 1.50-1.92 m at any turn of the head; nobody held, it
// rests over the empty chair ABOVE every seated head and wider than any, so that when she is put in it comes down onto her
// head - never through it. The stalk climbs behind her head and arches high over it to the knuckle the halo's arms hang
// from, clear of the tallest (seated, any mode, in the device's frame: a 1.92 m woman's head and hair reach y 1.89 m, z
// -0.12..0.66 m; a 1.50 m woman's y 1.59 m). D.haloOf(at) tells tether.js where the halo is.
""", """// her crown, round enough to clear the head and the hair of any woman 1.50-1.92 m at any turn of the head. Nobody held, it
// rests over the empty chair ABOVE every head and wider than any: also a head still on its way in, when she is set down
// standing on the chair and only then sits (a 1.92 m woman's top 2.15 m up then; seated 1.89 m). It comes down onto her head
// - never through it: not before she is drawn in the chair, and over every corner of her head until it is on her; the lens and
// its arm, which reach down before her face, unfold only then. The stalk climbs behind her head and arches high over it to the
// knuckle the halo's arms hang from, clear of the tallest (seated, any mode, in the device's frame: a 1.92 m woman's head and
// hair reach y 1.89 m, z -0.12..0.66 m; a 1.50 m woman's y 1.59 m) and of the halo itself, at rest and all the way down.
// D.haloOf(at) tells tether.js where the halo is, and whether it is on her.
"""),
("""const HALO_REST = [0, 2.04, 0.4];   // its place over the empty chair (local metres): its lowest point 0.1 m over the tallest head
""", """const HALO_REST = [0, 2.26, 0.36];  // its place over the empty chair (local metres): its lowest point 5 cm over the tallest head on its way in
"""),
("""const MEM_KN = [0, 2.27, 0.36];     // the knuckle its arms hang from, over her head's middle
""", """const MEM_KN = [0, 2.5, 0.36];      // the knuckle its arms hang from, over her head's middle
"""),
("""const MEM_CLOUD = [0, 2.66, 0.22];  // the cloud of light and memories, over the knuckle
""", """const MEM_CLOUD = [0, 2.88, 0.22];  // the cloud of light and memories, over the knuckle
"""),
("""  pick: [[-0.52, 0, -0.55, 0.52, 2.36, 0.96]],
""", """  pick: [[-0.52, 0, -0.55, 0.52, 2.62, 0.99]],
"""),
("""    bone.push(tube([[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.86], [0, 2.08, 0.81], [0, 2.32, 0.6], [MEM_KN[0], MEM_KN[1], MEM_KN[2]]], 0.065, 0.04,
      { knot: 0.2, radial: 8 }));
""", """    bone.push(tube([[0, 0.12, 0.56], [0, 0.9, 0.72], [0, 1.6, 0.88], [0, 2.05, 0.94], [0, 2.42, 0.86], [0, 2.58, 0.6], [MEM_KN[0], MEM_KN[1], MEM_KN[2]]],
      0.065, 0.04, { knot: 0.2, radial: 8 }));
"""),
("""    v.arms = D._flex(4, 8, 5, S.m.chitin, dev.u, v.grp);
    v.armsSet = false;
    const near = D._nearGroup(v, v.grp);
    // the cloud: a turning swarm of soft lights, a haze, and the panes of what is being read
""", """    v.arms = D._flex(4, 8, 5, S.m.chitin, dev.u, v.grp);
    v.armsSet = false;
    v.worn = false;                                                        // (it has come down onto her: her lens is before her eyes)
    v.lensK = 0;                                                           // (how far the lens's arm has unfolded)
    const near = D._nearGroup(v, v.grp);
    // the cloud: a turning swarm of soft lights, a haze, and the panes of what is being read
"""),
("""    // the halo: over her crown, fitted to her head (in her head's frame: the ring round it, just above the hair), or at
    // rest over the empty chair (above every head, wider than any ring: put in, she has it come down onto her head, and
    // narrow to it, never pass through it); eased (0.4 s), never a jump
    const m = D._model(e);
    const wantP = D._v[8], wantQ = D._q2;
    let wantR = HALO_R0;
    if (m && f.full) {
      const hsc = m.j.head.scale, kh = hsc && Number.isFinite(hsc.x) && hsc.x > 0 ? hsc.x : 1;   // (a true form's smaller head)
      m.j.head.localToWorld(wantP.set(0, HALO_UP, 0));
      D._toLocal(dev, wantP, wantP);
      D._worldQuat(m.j.head, wantQ);
      wantQ.premultiply(dev.qInv);                                          // (into the device's frame)
      wantR = HALO_PX * m.s * kh;
""", """    // the halo: over her crown, fitted to her head (in her head's frame: the ring round it, just above the hair), or at
    // rest over the empty chair (above every head, wider than any ring: put in, she has it come down onto her head, and
    // narrow to it, never pass through it); eased (0.4 s; up again from the last one's head in half that: the next may be on
    // her way in), never a jump
    const m = D._modelIn(e);
    const wantP = D._v[8], wantQ = D._q2;
    let wantR = HALO_R0, px = 0;
    if (m && f.full) {
      const hsc = m.j.head.scale, kh = hsc && Number.isFinite(hsc.x) && hsc.x > 0 ? hsc.x : 1;   // (a true form's smaller head)
      m.j.head.localToWorld(wantP.set(0, HALO_UP, 0));
      D._toLocal(dev, wantP, wantP);
      D._worldQuat(m.j.head, wantQ);
      wantQ.premultiply(dev.qInv);                                          // (into the device's frame)
      px = m.s * kh;
      wantR = HALO_PX * px;
"""),
("""    const ea = v.armsSet ? 1 - Math.exp(-f.dt * 6) : 1;
""", """    const ea = v.armsSet ? 1 - Math.exp(-f.dt * (m ? 6 : 12)) : 1;
"""),
("""    hq.x = qx * iq; hq.y = qy * iq; hq.z = qz * iq; hq.w = qw * iq;
    v.haloR += (wantR - v.haloR) * ea;
""", """    hq.x = qx * iq; hq.y = qy * iq; hq.z = qz * iq; hq.w = qw * iq;
    v.haloR += (wantR - v.haloR) * ea;
    // on its way down its plane stays over every corner of her head (4 px to a side: 5.66 to a corner), however she rises under
    // it and however its turn lags behind hers: her head carries it. On her (within 6 cm of its place) it only follows her
    if (!m || !f.full) v.worn = false;
    else if (!v.worn) {
      const nx = 2 * (hq.x * hq.y - hq.w * hq.z), ny = 1 - 2 * (hq.x * hq.x + hq.z * hq.z), nz = 2 * (hq.y * hq.z + hq.w * hq.x);   // (the ring's axis)
      const c = Math.min(1, nx * 2 * (bx * by - bw * bz) + ny * (1 - 2 * (bx * bx + bz * bz)) + nz * 2 * (by * bz + bw * bx));       // (along her head's)
      let dx = hp.x - wantP.x, dy = hp.y - wantP.y, dz = hp.z - wantP.z;
      const lift = px * ((HALO_UP - 8) * (1 - c) + 5.66 * Math.sqrt(1 - c * c)) - (dx * nx + dy * ny + dz * nz);
      if (lift > 0) { dx += nx * lift; dy += ny * lift; dz += nz * lift; hp.x = wantP.x + dx; hp.y = wantP.y + dy; hp.z = wantP.z + dz; }
      v.worn = dx * dx + dy * dy + dz * dz < 0.0036;
    }
    v.lensK = v.worn ? v.lensK + (1 - v.lensK) * ea : 0;
"""),
("""    if (!f.full || !m) v.arms.hide(3);
    v.armsSet = true;
""", """    if (!v.worn) v.arms.hide(3);
    v.armsSet = true;
"""),
("""    const mm = f.full && m;
    v.lens.visible = v.lensGlass.visible = v.lensGlow.visible = !!mm;
    if (!mm) { v.arms.commit(); return; }
    const q = D._q;
    D._worldQuat(m.j.head, q);
    m.j.head.localToWorld(D._v[0].set(0, 3.3, -5.1));
    const ls = m.s / 0.053;
""", """    if (m && f.full) D._raise(m, 0.25 + 0.3 * sm.on * dev.pwK);
    // the lens before her eyes: opened with its arm once the halo is on her
    v.lens.visible = v.lensGlass.visible = v.lensGlow.visible = v.worn;
    if (!v.worn) { v.lensGlowDv.uI = 0; v.arms.commit(); return; }
    const q = D._q;
    D._worldQuat(m.j.head, q);
    m.j.head.localToWorld(D._v[0].set(0, 3.3, -5.1));
    const ls = m.s / 0.053 * v.lensK;
"""),
("""    const front = D._v[2].set(0, 0, -1).applyQuaternion(v.haloQ).multiplyScalar(v.haloR).add(v.haloP);
    v.arms.set(3, front, top, 0.01, 0.008);
    v.arms.commit();
    D._raise(m, 0.25 + 0.3 * sm.on * dev.pwK);
  },
""", """    const front = D._v[2].set(0, 0, -1).applyQuaternion(v.haloQ).multiplyScalar(v.haloR).add(v.haloP);
    top.x = front.x + (top.x - front.x) * v.lensK; top.y = front.y + (top.y - front.y) * v.lensK; top.z = front.z + (top.z - front.z) * v.lensK;
    v.arms.set(3, front, top, 0.01, 0.008);
    v.arms.commit();
  },
"""),
("""    this._halo = { c: null, r: 0, up: null };
""", """    this._halo = { c: null, r: 0, up: null, on: false };
"""),
("""  // where the Memory Loom's halo is now (tether.js hangs the filaments from it): {c: world centre, r: radius, up: its axis}
  // (a reused object), or null - the device at `at` is not a built Memory Loom
""", """  // where the Memory Loom's halo is now (tether.js hangs the filaments from it): {c: world centre, r: radius, up: its axis,
  // on: it has come down onto the head of the woman in the chair} (a reused object), or null - the device at `at` is not a
  // built Memory Loom
"""),
("""    this._halo.c = v.haloW; this._halo.r = v.haloR; this._halo.up = v.haloUp;
""", """    this._halo.c = v.haloW; this._halo.r = v.haloR; this._halo.up = v.haloUp; this._halo.on = v.worn;
"""),
("""  // metres per skin pixel of her head (a true form's smaller head: its joint's own scale)
  _headScale(m) {""", """  // ... of a captive once she is drawn IN her device: the newest snapshot (e.last, by which she is its occupant) runs up to
  // 0.15 s ahead of the render clock, and entities.js draws her on her way to it meanwhile (e.holdM: the model it has placed in
  // a hold). A figure without snapshots (a gallery's, a test's) is where it stands
  _modelIn(e) { const m = this._model(e); return m && (!e.snaps || e.holdM === m) ? m : null; }
  // metres per skin pixel of her head (a true form's smaller head: its joint's own scale)
  _headScale(m) {"""),
])
