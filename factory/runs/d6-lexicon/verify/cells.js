  { const orig = G.sheet; G.sheet = async (kind) => {
    const r = await orig(kind), so = sites[kind].occ, ao = [so.x, so.y, so.z], id = kind + '_p0', cells = [], notes = [];
    const base = { on: true, it: 'iron_knife', rt: -1, q: 6, salt: 0 };
    const cfg0 = { glow: '#5dff8a', horn: '#ffe2ac', sway: 0.4, glyphs: true };
    const at = (x, y, z) => [so.x + 0.5 + x, so.y + y, so.z + 0.5 + z];
    const vs = () => devAt(ao).vis;
    const set = (st, more = {}) => setTile(ao, Object.assign({ st: Object.assign({}, base, st), pw: 0.85, broken: false, cfg: Object.assign({}, cfg0) }, more));
    let P = people.find((e) => e.id === id);
    const hold = (m, x = {}) => { P.raw = Object.assign({}, P.raw, { m, sg: 0, sa: 0.15, ask: 1 }, x); P.last.hold = P.raw; };
    const swap = (app) => { P.obj.visible = false; people.splice(people.indexOf(P), 1); const raw = P.raw; P = mkPerson(app, id, raw, null); seatPlace(P); };
    const wide = [[0, 1.75, -0.2], 5.2], front = [[0, 1.0, -1.3], 1.9], hand = [[0, 1.1, -0.75], 1.7];
    const c = (label, v, az, el, n = 60) => { cells.push({ c: shot(at(...v[0]), v[1], az, el, n), label }); };
    hold('answer'); setLight(false); set({});
    c('front, day', wide, 0.0, 0.05); c('throats from the front, day', front, 0.0, 0.1);
    setLight(true); c('throats from the front, night', front, 0.0, 0.1);
    set({ rt: 3 }); c('rt 3, 0.6 s in, night', front, 0.1, 0.25, 18);
    set({}); c('running, night', wide, 0.55, 0.1, 90);
    set({}); hold('answer', { ask: 0 }); step(200); notes.push('resting: s.ask ' + vs().s.ask.toFixed(2) + ' ear uI ' + vs().earDv.uI.toFixed(2)); c('RESTING (hold.ask 0), night', wide, 0.55, 0.1); hold('answer');
    set({ on: false }); step(200); notes.push('stopped: ear uI ' + vs().earDv.uI.toFixed(2)); c('stopped (on false), night', wide, 0.55, 0.1);
    set({}, { pw: 0 }); step(200); notes.push('pw0: ear uI ' + vs().earDv.uI.toFixed(2)); c('no power (pw 0), night', wide, 0.55, 0.1);
    set({}, { broken: true }); step(200); c('broken, night', wide, 0.55, 0.1);
    set({ salt: 1 }); c('salted, night', wide, 0.55, 0.1, 200);
    set({ clue: { plaques: [3, 0, 4, 1, 2] } }); { const seen = []; for (let i = 0; i < 24; i++) { step(8); seen.push([...vs().lit].map((x) => x.toFixed(2)).join('/')); } notes.push('clue: plaque strengths over 6 s ' + [...new Set(seen)].join(' ; ')); }
    set({}, { cfg: Object.assign({}, cfg0, { horn: '#3060ff', sway: 1 }) }); c('horn blue, sway 1, night', wide, 0.55, 0.1, 120);
    set({}, { cfg: Object.assign({}, cfg0, { glyphs: false }) }); c('plaques off, night', front, 0.0, 0.1, 120);
    set({ q: 0, it: '' }); setLight(false); c('empty tray and hopper, day', wide, 0.55, 0.1, 60);
    set({ q: 1, it: 'iron_knife' }); step(120); notes.push('q=1, one thing in all: parcels drawn ' + vs().parcels.count + ', on the tray ' + vs().thing.visible);
    // several alike in a row
    for (const [nm, a, b] of [['alike', 'bread', 'bread'], ['different', 'bread', 'iron_knife']]) {
      set({ it: '' , q: 0 }); step(60); set({ it: a, q: 3 }); step(120); const s0 = vs().thing.visible;
      set({ it: a, q: 3, rt: 0 }); step(30); set({ it: b, q: 2, rt: -1 }); step(120); const s1 = vs().thing.visible;
      if (nm === 'alike') { c('second of two breads waiting', hand, 0.5, 0.5, 10); }
      set({ it: b, q: 2, rt: 0 }); step(30); notes.push(nm + ': first shown ' + s0 + ', second shown ' + s1);
    }
    set({}); const A = data.women[1].app, clone = (o) => JSON.parse(JSON.stringify(o));
    const sk = clone(A); sk.h = 1.5; sk.outfit = { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }; sk.hairstyle = { style: 'twin_tails' };
    const br = clone(A); br.h = 1.92; br.fat = 0.6; br.form = 'classic'; br.hairstyle = { style: 'long_straight', length: 'long' };
    const mk = clone(data.women[0].app); mk.h = 1.67;
    const side = [[0, 1.0, -0.35], 2.5];
    for (const [nm, app] of [['1.50 long skirt', sk], ['1.92 broad long hair', br], ['1.67', mk]]) {
      swap(app); hold('answer'); c(nm + ', answer, side', side, 1.5, 0.12); c(nm + ', left', side, -1.2, 0.2);
      hold('struggle', { sg: 1 }); c(nm + ', struggle', hand, 0.6, 0.45, 47);
    }
    for (const [m, x] of [['lie', {}], ['silence', {}], ['hoarse', { sa: 0.8 }], ['despair', { sa: 1 }], ['panic', { sg: 1 }], ['endure', {}]]) { hold(m, x); c('1.67 ' + m, hand, 0.35, 0.15, 50); }
    r.png = sheet(cells, 4); r.info.vnotes = notes; console.log('VNOTES ' + JSON.stringify(notes)); r.cols = 4; r.rows = Math.ceil(cells.length / 4);
    return r;
  }; }
