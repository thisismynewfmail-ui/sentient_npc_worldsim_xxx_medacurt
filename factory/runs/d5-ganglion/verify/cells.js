  G.sheet = async (kind) => {
    const M = meta[kind], so = sites[kind].occ, se = sites[kind].emp, ao = [so.x, so.y, so.z];
    const cells = [], lab = [];
    const add = (c, label) => { cells.push({ c, label }); lab.push(label); };
    const B = (s) => (x, y, z) => [s.x + 0.5 + x, s.y + y, s.z + 0.5 + z];
    const O = B(so), E = B(se);
    const wm = new THREE.MeshLambertMaterial({ color: 0x3a2f2c }), walls = [];
    const W3 = (s, x0, y0, z0, x1, y1, z1) => { const m = boxAt(s.x + 0.5 + (x0 + x1) / 2, s.y + (y0 + y1) / 2, s.z + 0.5 + (z0 + z1) / 2, x1 - x0, y1 - y0, z1 - z0, wm); m.visible = false; walls.push(m); };
    for (const s of [so, se]) { W3(s, -5, 0, 0.5, 5, 6, 0.9); W3(s, 0.5, 0, -0.5, 5, 6, 0.5); W3(s, -5, 0, -0.5, -1.5, 6, 0.5); W3(s, -1.5, 3, -0.5, 0.5, 6, 0.5); }
    const room = (on) => walls.forEach((w) => { w.visible = on; });
    const e = people.find((p) => p.raw && p.raw.at[0] === so.x && p.raw.at[2] === so.z), raw0 = Object.assign({}, e.raw);
    const st = (o, x = {}) => setTile(ao, Object.assign({ pw: 0.85, st: Object.assign({}, M.demo.st, o) }, x));
    const her = (o, ex) => { Object.assign(e.raw, raw0, { fl: 1, nz: 0.2 }, o); e.last.expr = ex || ['neutral', 0.2]; };
    const kick = (k) => { e._kick = k; e._kickT0 = T; };
    const V1 = [O(0, 1.55, 0), 4.6, 0.5, 0.05], CR = [O(-0.1, 2.75, -0.5), 1.7, 0.3, 0.25], PLT = [O(0, 0.8, -0.3), 1.8, 0.7, 0.35];
    const s_ = (a, n = 90) => shot(a[0], a[1], a[2], a[3], n);
    if (opt.set !== 2) {
    setLight(true); room(true); her({}); st({ nv: 0.85, fe: 0 });
    add(s_(V1), 'niche, calm, nv .85');
    her({ m: 'panic', sg: 1 }, ['scared', 0.9]); st({ fe: 1, fid: 0.6 }); add(s_(V1), 'niche, fear (panic sg1)');
    her({ m: 'defiant', sg: 0.6 }, ['angry', 0.9]); st({ fe: 2, fid: 0.4 }); step(60); kick('scream'); hub.onFx({ t: 'fx', kind: 'hollow_scream', deck: 1, pos: O(0, 1.6, 0) }); add(s_(V1, 24), 'niche, anger, the scream @.8s');
    step(120);
    her({ m: 'tap' }, ['happy', 0.5]); st({ fe: 3 }); add(s_(V1), 'niche, hope (tap)');
    her({ fl: 0 }); st({ sh: 1, nv: 0.5, fid: 0 }); add(s_(V1), 'niche, shunted, threads lifted');
    her({}); st({ gnd: 1, nv: 0.5, fid: 0 }); add(s_(V1), 'niche, cap off');
    st({ gnd: 2, nv: 0, fid: 0 }); add(s_(V1), 'niche, rod down');
    st({}, { pw: 0 }); add(s_(V1), 'niche, no power');
    st({ on: false }); add(s_(V1), 'niche, switched off');
    st({ broken: true }); add(s_(V1), 'niche, broken');
    st({ damp: 1, nv: 0.5, fid: 0.5 }); add(s_(V1), 'niche, damp 1');
    st({ nv: 0.05, fid: 0.1 }); her({ m: 'despair', sa: 1 }, ['sad', 0.9]); add(s_(V1), 'niche, nv .05, despair sa1');
    } else {
    room(false); setLight(false); her({}); st({}); step(90);
    add(s_(CR), 'crown, capped'); st({ gnd: 1 }); add(s_(CR), 'crown, cap off'); st({ gnd: 2 }); add(s_(CR), 'crown, rod down');
    st({}); step(90); add(s_(PLT), 'plates and seat, day'); add(shot(O(0, 0.6, 0), 1.9, 3.6, 0.1, 30), 'the seat from behind'); add(shot(O(0, 1.6, 0), 4.2, 3.14, 0.05, 30), 'behind her');
    add(shot(E(0, 0.75, -0.1), 2.0, 0.7, 0.4, 60), 'empty seat, day'); add(shot(O(0, 1.6, 0), 4.2, 1.57, 0.05, 30), 'her side'); add(shot(O(0, 2.0, 0), 4.0, 0.4, 1.2, 30), 'from above');
    setLight(true); st({}, { cfg: { glow: '#ff3020' } }); add(s_(V1), 'look: glow red'); st({}, { cfg: { glow: '#e8f0ff' } }); add(s_(V1), 'look: glow Hive'); st({}, { cfg: { glow: '#b0e0ff' } }); add(s_(V1), 'look: glow Ice');
    }
    room(false);
    return { png: sheet(cells, 3), info: { cells: lab.map((label) => ({ label })) }, cols: 3, rows: Math.ceil(cells.length / 3), cw: W, ch: Hh, labels: lab };
  };

