"""Finding 3, the suite: the Memory Loom through the game's own path (entities.js, the hub), and the lens's glow let down softly."""
import sys
W = sys.argv[1]
def edit(path, reps):
    s = open(path, encoding="utf-8").read()
    for old, new in reps:
        assert s.count(old) == 1, (s.count(old), old[:140])
        s = s.replace(old, new)
    open(path, "w", encoding="utf-8").write(s)

edit(W + "/web/js/hollow/devices.js", [
("""    if (!v.worn) { v.lensGlowDv.uI = 0; v.arms.commit(); return; }
""", """    if (!v.worn) { v.lensGlowDv.uI += glowStep(-v.lensGlowDv.uI); v.arms.commit(); return; }
"""),
])
edit(W + "/tests/test_hollow_factory_client.py", [
("""    test_hollow_people.py poses it - the Memory Loom with women of 1.50-1.92 m put into looms already built (nothing of
    it in her head, entering or settled), the Hush Cradle with women of 1.50-1.92 m laid in it (the bed under her at rest
    and while she is laid on it, the canopy's rim 0.2 m over her, nothing of her through it).
""", """    test_hollow_people.py poses it - the Memory Loom with women of 1.50-1.92 m put into looms already built (nothing of
    it in her head, entering or settled), and the same through the game's own path (entities.js between two snapshots, the
    hub's tile pushes: on her way in from either stand cell, seated, let go, the next one put into the same chair); the Hush
    Cradle with women of 1.50-1.92 m laid in it (the bed under her at rest and while she is laid on it, the canopy's rim
    0.2 m over her, nothing of her through it).
"""),
("""  // the Hush Cradle: women of 1.50-1.92 m curled in the cradle pose (drift, doze, struggle, wake), laid down by holdPlace as
""", """  // the Memory Loom through the game's own path: entities.js draws people by its render clock, a little behind the snapshot
  // that says she is held - on her way from the stand cell to the chair, set down on it standing, then sitting - and the hub
  // takes the tile's push, which comes before, with or after that snapshot. Women of 1.50-1.92 m put into looms built and
  // running, from the cell beside the chair and from the one before it (hive v1's and v2's stand cells); let go; and another
  // put into the chair at once or a fifth of a second later. In every drawn frame: nothing solid of the loom in a head
  const { Hollow } = await import(JS + '/hollow/index.js'), { Entities } = await import(JS + '/entities.js');
  globalThis.window = { innerWidth: 800, innerHeight: 600 };
  out.memoryLive = G(() => {
    const g = makeGame(), cam = g.camera, cases = [], later = [], said = new Map();   // (the pushes to come; what the server says of each woman now)
    Object.assign(g, { env: { daylight: 1 }, settings: { gameplay: { show_names: false } } });
    const hub = g.hollow = new Hollow(g), D = hub.devices, E = g.entities = new Entities(g);
    g.scene.add(E.group);
    const MODES = ['relive', 'panic', 'despair', 'plead', 'shield', 'drift', 'terror'];
    for (let n = 0; n < 2 * HEIGHTS.length; n++) {
      const i = n >> 1, beside = n % 2 === 0, f = n % 4, yaw = -f * Math.PI / 2, x = 8 + (n % 5) * 5, z = 8 + Math.floor(n / 5) * 5;
      const [sx, sz] = beside ? [-1, 0] : [0, -1], dx = Math.cos(yaw) * sx + Math.sin(yaw) * sz, dz = Math.cos(yaw) * sz - Math.sin(yaw) * sx;
      const at = place(g, 'memory', x, z, { empty: true, tile: { f } }), h = HEIGHTS[i], h2 = HEIGHTS[HEIGHTS.length - 1 - i];
      cases.push({ h, h2, from: beside ? 'beside' : 'before', mode: MODES[(i + 3 * (n % 2)) % MODES.length], race: [0, -5, 5][n % 3], gap: beside ? 12 : 0,
        at, f, yaw, ver: 1, a: 'a' + n, b: 'b' + n, off: (m) => [x + 0.5 + dx * m, at[1] + 0.01, z + 0.5 + dz * m], M: {} });
      E.onApps({ ['a' + n]: Object.assign({}, WOMAN, { h }), ['b' + n]: Object.assign({}, WOMAN, { h: h2, seed: 911 }) });
    }
    const free = (c, id, m) => said.set(id, { id, type: 'npc', p: c.off(m), yaw: c.yaw + Math.PI, anim: 'idle', name: id, v: 0, speed: 0 });
    const held = (c, id, m) => said.set(id, { id, type: 'npc', p: [c.at[0] + 0.5, c.at[1] + 0.5, c.at[2] + 0.5], yaw: c.yaw, anim: 'idle', pose: 'hold', name: id, v: 0,
      expr: ['scared', 0.5], hold: { k: 'memory', m, sg: 0.5, sa: 0.2, ey: 1, at: c.at, f: c.f, s: 0 } });
    const push = (c, id) => hub.onDeviceState({ t: 'hdev_state', pos: c.at, tile: tileFor('memory', { f: c.f, v: ++c.ver, occ: [id] }) });
    let fr = 0, tick = 1000;
    const run = (n, each) => {
      for (let i = 0; i < n; i++, fr++) {
        for (const l of later) if (l.at === fr) l.fn();
        if (fr % 6 === 0) { tick += 2; E.onSnapshot({ t: 'ents', tick, list: [...said.values()] }); }     // (ten a second)
        advance(1 / 60); E.update(1 / 60, cam); hub.update(1 / 60, cam); g.scene.updateMatrixWorld(true);
        if (each) each(i);
      }
    };
    const measure = (phase, who) => {
      for (const c of cases) {
        const e = E.map.get(c[who]), r = c.M[phase] || (c.M[phase] = { n: 0, deep: -9, what: '', frames: 0 });
        if (c.built && e && e.model && e.model.group.visible) { r.frames++; intoHead(D, e, c.dev, c.meshes, r); }
      }
    };
    const worn = (c) => { const H = D.haloOf(c.at); return !!H && H.on && c.dev.vis.lens.visible && c.dev.vis.lensK > 0.9; };
    for (const ch of g.world.chunks.values()) { hub._chunkTiles(ch); D.onChunk(ch); }
    cam.position.set(18.5, 58, 20); cam.lookAt(18.5, 41, 13.5); cam.updateMatrixWorld();
    for (const c of cases) { free(c, c.a, 1); free(c, c.b, 2.2); }
    run(66);                                                                // (everybody's model built; the looms running, nobody in them)
    for (const c of cases) { c.dev = D.devAt(c.at[0], c.at[1], c.at[2]); c.built = !!(c.dev && c.dev.vis); c.meshes = c.built ? solidsOf(D, c.dev) : []; }
    // put in (frame 72 is a snapshot's), the tile's push up to 5 frames before or after it
    for (const c of cases) later.push({ at: 72 + c.race, fn: () => push(c, c.a) }, { at: 72, fn: () => held(c, c.a, 'enter') }, { at: 90, fn: () => held(c, c.a, c.mode) });
    run(6);
    run(54, () => measure('in', 'a'));
    run(48, (i) => { if (i % 3 === 0) measure('seated', 'a'); });
    for (const c of cases) c.on = worn(c);
    // let go, and the next one put into the same chair
    for (const c of cases) later.push({ at: 174, fn: () => { free(c, c.a, 1.6); push(c, null); } }, { at: 174 + c.gap, fn: () => { held(c, c.b, c.mode); push(c, c.b); } });
    run(78, () => { measure('out', 'a'); measure('next', 'b'); });
    for (const c of cases) c.on2 = worn(c);
    const res = cases.map((c) => ({ h: c.h, h2: c.h2, from: c.from, mode: c.mode, race: c.race, gap: c.gap, built: c.built, tier: c.built ? c.dev.tierN : null, on: c.on, on2: c.on2,
      M: Object.fromEntries(Object.entries(c.M).map(([k, r]) => [k, [r.n, +r.deep.toFixed(2), r.what, r.frames]])) }));
    const errs = [...D._errs.keys(), ...hub._errs];
    for (const id of [...E.map.keys()]) E.forget(id);
    hub.dispose();
    return { cases: res, errs };
  });
  // the Hush Cradle: women of 1.50-1.92 m curled in the cradle pose (drift, doze, struggle, wake), laid down by holdPlace as
"""),
("""    R = (res.get("people") or {}).get("cradleReal")
""", """    L = (res.get("people") or {}).get("memoryLive")
    if L is None:
        check(False, "the Memory Loom through entities.js ran (nothing came back)")
    elif not bad("the Memory Loom through entities.js", L):
        cs, PH = L["cases"], {"in": "on her way in", "seated": "seated", "out": "let go", "next": "the next one"}
        off = [c for c in cs if not c["built"] or c["tier"] != 0 or not c["on"] or not c["on2"] or any(c["M"].get(p, [0] * 4)[3] < 15 for p in PH)]
        check(len(cs) == 14 and not off and not L["errs"], "the Memory Loom through the game's own path (entities.js between two snapshots, the hub's pushes): women of "
              "1.50-1.92 m put in from the cell beside the chair and from the one before it, let go, the next one put into it at once - the halo comes down onto "
              "each of them and the lens opens before her eyes (%s; %s)" % (off[:1], L["errs"][:3]))
        all_ = [(c["M"][p][1], c["h2"] if p == "next" else c["h"], PH[p], c["mode"], "from " + c["from"], c["M"][p][2], c["M"][p][0]) for c in cs for p in PH if p in c["M"]]
        ins = sorted((a for a in all_ if a[6]), reverse=True)
        check(all_ and not ins, "... nothing solid of it in a head in any drawn frame, on her way in, seated, let go or put in next (%d of %d deeper than 0.6 px: %s; "
              "the nearest %s)" % (len(ins), len(all_), ins[:4], max(all_) if all_ else None))
    R = (res.get("people") or {}).get("cradleReal")
"""),
])
