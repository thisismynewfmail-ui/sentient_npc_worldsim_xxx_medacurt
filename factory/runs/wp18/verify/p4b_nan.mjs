// P4b: which junk input leaves a NaN glow (and does it stay NaN once the state is good again)?
out.p4b = G(() => {
  const kinds = ['berth', 'frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'dynamo', 'maw', 'echo', 'vine', 'skinvat', 'rest', 'nexus'];
  const JUNK = {
    st_str: { st: 'x' }, st_null: { st: null },
    st_pulse: { st: { on: 1, pulse: 'x' } }, st_spin: { st: { spin: NaN } }, st_spin_s: { st: { spin: 'fast' } }, st_gr_inf: { st: { gr: Infinity } },
    st_n: { st: { n: -5 } }, st_cr: { st: { cr: 1e9 } }, st_tray: { st: { tray: 'x' } }, st_jam: { st: { jam: {} } }, st_glyphs: { st: { glyphs: [1, 2] } },
    st_img: { st: { img: 5 } }, st_hum: { st: { hum: 'x' } }, st_fog: { st: { fog: 'x' } }, st_gem: { st: { gem: 'x', gk: 5 } }, st_flow: { st: { flow: 'x' } },
    st_grow: { st: { grow: 'x' } }, st_pods: { st: { pods: 'x' } }, st_brk: { st: { brk: 'x' } }, st_busy: { st: { busy: 'x' } }, st_on: { st: { on: 'x' } },
    cfg_junk: { cfg: { lk_hue: 5, lk_light: NaN, lk_pulse: -9, lk_haze: 'x', lk_membrane: Infinity, lk_vein: '#zzzzzz', lk_sparks: null, lk_hum: 1e9, glow: '#12' } },
    cfg_fog: { cfg: { fog: 'x' } }, pw_s: { pw: 'x' }, pw_inf: { pw: Infinity }, pw_neg: { pw: -5 }, occ_obj: { occ: [{}, 5, null] }, g_junk: { g: { sc: 'x', ax: [NaN, 1, 2] } },
  };
  const isNaNDev = (D, d) => {
    const bad = [];
    if (!d.vis) return bad;
    for (const root of [d.vis.grp, d.vis.att]) root.traverse((o) => {
      const dv = o.userData && o.userData.dv;
      if (dv) for (const key of ['uI', 'uGlowI', 'uInner', 'uAlpha']) if (key in dv && typeof dv[key] === 'number' && !Number.isFinite(dv[key])) bad.push(key);
      if (o.isInstancedMesh) { const a = o.instanceMatrix.array; for (let i = 0; i < Math.min(a.length, o.count * 16); i++) if (!Number.isFinite(a[i])) { bad.push('instanceMatrix'); break; } }
      const e = o.matrix.elements; for (let i = 0; i < 16; i++) if (!Number.isFinite(e[i])) { bad.push('matrix'); break; }
    });
    for (const k of ['uGlowI']) if (!Number.isFinite(d.u[k])) bad.push('u.' + k);
    if (!Number.isFinite(d.glowK)) bad.push('glowK');
    return [...new Set(bad)];
  };
  const res = {};
  for (const [jn, extra] of Object.entries(JUNK)) {
    const g = makeGame(), cam = g.camera, w = g.world, P = {};
    kinds.forEach((k, i) => { P[k] = place(g, k, 6 + (i % 4) * 8, 6 + Math.floor(i / 4) * 8); });
    const D = new DeviceVisuals(g, null);
    for (const c of w.chunks.values()) D.onChunk(c);
    cam.position.set(18, 44, 30); cam.lookAt(18, 40, 18); cam.updateMatrixWorld();
    frames(D, cam, 20);
    const hit = {};
    for (const k of kinds) {
      const [x, y, z] = P[k], d = D.devAt(x, y, z);
      const t0 = tileFor(k);
      D.onState({ pos: [x, y, z], tile: Object.assign({}, t0, { v: 5 }, extra, extra.st && typeof extra.st === 'object' ? { st: Object.assign({}, t0.st, extra.st) } : {}) });
      frames(D, cam, 10);
      const now = isNaNDev(D, d);
      D.onState({ pos: [x, y, z], tile: Object.assign({}, t0, { v: 6 }) });
      frames(D, cam, 60);
      const after = isNaNDev(D, d);
      if (now.length || after.length) hit[k] = { now, after };
    }
    if (Object.keys(hit).length) res[jn] = hit;
    D.dispose();
  }
  return res;
});
