  { const orig = G.sheet; G.sheet = async (kind) => {
    const r = await orig(kind), so = sites[kind].occ, ao = [so.x, so.y, so.z], id = kind + '_p0', cells = [], notes = [], K = DV.kindDef(kind);
    const base = { on: true, it: 'iron_knife', rt: -1, q: 6, salt: 0, swap: 0, jam: false };
    const cfg0 = { glow: '#5dff8a', horn: '#ffe2ac', sway: 0.4, glyphs: true };
    const at = (x, y, z) => [so.x + 0.5 + x, so.y + y, so.z + 0.5 + z];
    const vs = () => devAt(ao).vis;
    const set = (st, more = {}) => setTile(ao, Object.assign({ st: Object.assign({}, base, st), pw: 0.85, cfg: Object.assign({}, cfg0) }, more));
    let P = people.find((e) => e.id === id);
    const hold = (m, x = {}) => { P.raw = Object.assign({}, P.raw, { m, sg: 0, sa: 0.15, ask: 1 }, x); P.last.hold = P.raw; };
    const swap = (app) => { P.obj.visible = false; people.splice(people.indexOf(P), 1); const raw = P.raw; P = mkPerson(app, id, raw, null); seatPlace(P); };
    const wide = [[0, 1.75, -0.2], 5.2];
    const c = (label, v, az, el, n = 60) => { cells.push({ c: shot(at(...v[0]), v[1], az, el, n), label }); };
    const u3 = () => [vs().earDv.uI, vs().threadDv.uI, vs().plaqueDv.uI, vs().threadDv.uColor.r, vs().threadDv.uColor.g].map((x) => x.toFixed(2)).join(',');
    hold('answer'); setLight(true); set({}); step(60); notes.push('run ' + u3()); set({ broken: true }); step(200); notes.push('st.broken ' + u3()); c('st.broken, night', wide, 0.55, 0.1); set({ broken: true, on: false }); step(200); c('st.broken, on false, night', wide, 0.55, 0.1); notes.push('st.broken on false ' + u3());
    setLight(false); set({}); step(120);
    for (const [n, az, el] of [['cuff R close, front-side', 0.5, 0.35], ['cuff R from her side', 1.5, 0.1], ['cuff R from above', 0.2, 1.1]]) c(n, [[0.335, 1.02, -0.62], 0.75], az, el, 20);
    c('cuff L close', [[-0.335, 1.02, -0.62], 0.75], -0.5, 0.35, 20);
    c('seat from the side', [[0, 0.5, -0.1], 1.6], 1.5, 0.05, 20); c('seat from behind low', [[0, 0.5, -0.1], 1.6], 2.6, 0.1, 20); c('seat from front low', [[0, 0.45, -0.3], 1.7], 0.2, 0.0, 20);
    const obj = P.obj; obj.visible = false; const occ = P.last.hold; 
    c('seat without her, side', [[0, 0.5, -0.1], 1.5], 1.3, 0.3, 5); c('seat without her, behind', [[0, 0.5, -0.1], 1.5], 2.7, 0.3, 5); c('seat without her, front above', [[0, 0.5, -0.2], 1.5], 0.4, 0.7, 5); obj.visible = true;
    c('back scutes', [[0, 1.3, 0.2], 2.0], 2.2, 0.1, 5); c('ear, 3/4', [[-0.7, 1.4, -0.3], 1.6], -0.9, 0.1, 5);
    // the ear's rest: up close, asking against resting, by day and by night
    const earv = [[-0.7, 1.5, -0.6], 1.9];
    for (const L of [false, true]) { setLight(L); hold('answer'); step(120); c('asking', earv, 0.0, 0.1, 10); hold('answer', { ask: 0 }); step(200); c('resting', earv, 0.0, 0.1, 10); }
    hold('answer'); setLight(false);
    // two alike, as the server steps: 1 s turns, 5 s a thing; what is on the tray in each second
    set({ it: '', q: 0 }); step(120);
    const seq = []; for (let t = 0; t < 20; t++) { const a = t % 5; set({ it: 'bread', q: 6, rt: a === 4 ? 0 : -1 }); step(60); seq.push((vs().thing.visible ? 'T' : '-') + (vs().rt >= 0 ? 'r' : '.')); }
    notes.push('alike at the server\'s pace: ' + seq.join(' '));
    set({}); step(60); set({ it: 'bread', rt: 0 }); step(4); set({ it: 'bread', rt: -1 }); step(200); notes.push('rt gone after 4 frames: tray ' + vs().thing.visible + ' slide ' + vs().s.slide.toFixed(2));
    set({ clue: { plaques: [3, 0, 4, 1, 2] }, swap: 1, rt: -1 }); step(120); notes.push('clue + swap lit ' + [...vs().lit].map((x) => x.toFixed(2)).join('/')); set({ clue: { plaques: 'junk' } }); step(60); set({ clue: { plaques: [9, -1, null] } }); step(200); set({ clue: 7 }); step(30); notes.push('junk clue: no throw');
    const A = data.women[1].app, clone = (o) => JSON.parse(JSON.stringify(o)); const sk = clone(A); sk.h = 1.92; sk.outfit = { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }; sk.hairstyle = { style: 'twin_tails' };
    set({}); swap(sk); hold('answer'); c('1.92 long skirt, side', [[0, 0.8, -0.35], 2.2], 1.5, 0.05); c('1.92 long skirt, 3/4 behind', [[0, 0.8, -0.1], 2.2], 2.3, 0.15); c('1.92 long skirt, front', [[0, 0.8, -0.6], 2.0], 0.3, 0.2);
    r.png = sheet(cells, 4); r.info.vnotes = notes; r.cols = 4; r.rows = Math.ceil(cells.length / 4); return r;
  }; }
