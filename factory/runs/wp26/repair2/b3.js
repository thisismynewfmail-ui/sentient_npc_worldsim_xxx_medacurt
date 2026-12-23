const LG=[];
nth=3;G('boundary', () => {
  const R = { kinds: [], cases: 0, worst: 9, worstAt: null, notWatched: [], near: [], guide: [], skipped: 0,
    face: { cases: 0, worked: 0, worst: 9, worstAt: null, inside: [], over: 0, tight: 0, free: 0 }, noRecord: { cases: 0, worst: 9, worstAt: null },
    rows: { kinds: [], cases: 0, worked: 0, watched: 0, through: 0, worst: 9, worstAt: null, near: [], off: [], inHer: [], bad: [], idle: [] } };
  const woman = (h) => ({ sex: 'f', age: 30, h, w: 60, fat: 0.22, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'bob' }, face: {}, outfit: {}, seed: 515, form: 'slim' });
  const devs = new Map();
  const hub = Object.create(HUB.Hollow.prototype);
  Object.assign(hub, { game: {}, _errs: new Set(), devices: { devs, devAt: (x, y, z) => devs.get(x + ',' + y + ',' + z) || null }, _sv: new THREE.Vector3() });
  let TABLE = null;                                                            // (a table put on a kind: [kind, its rows])
  hub.kindDef = (k) => (TABLE && TABLE[0] === k ? Object.assign({}, DV.kindDef(k), { service: TABLE[1] }) : DV.kindDef(k));
  // a job a style, each worked by its caste (the guiding jobs a Keeper's, the lifting a Drone's); everywhere round the
  // device the three that reach farthest or swing widest: a wand's tip, a lift, a hook raised
  const ALL_J = [['put', 'keeper'], ['round', 'keeper'], ['inspect', 'wright'], ['restart', 'wright'], ['crack', 'wright'], ['collect', 'drone'], ['unjam', 'wright'],
    ['skin', 'wright'], ['study', 'cantor'], ['cut', 'wright'], ['water', 'drone'], ['turn', 'wright'], ['free_capsule', 'wright'], ['repair', 'wright'], ['goods', 'drone']];
  const FAR_J = [['inspect', 'wright'], ['collect', 'drone'], ['cut', 'wright']];
  const GUIDE = ['put', 'take', 'round', 'keep', 'meet', 'wake', 'tonic'], CASTE_OF = Object.fromEntries(ALL_J.concat([['take', 'keeper'], ['keep', 'keeper'], ['meet', 'keeper'], ['wake', 'keeper'], ['tonic', 'keeper'], ['haul', 'drone'], ['sort', 'drone'], ['carry', 'drone']]));
  const seg = (p, a, b) => { const ab = V().subVectors(b, a), t = Math.max(0, Math.min(1, V().subVectors(p, a).dot(ab) / Math.max(1e-9, ab.lengthSq())));
    return p.distanceTo(a.clone().addScaledVector(ab, t)); };
  // the device's pick boxes that stand in a unit's band (0-1.5 m up; the device at [0, 40, 0], its frame unturned: its
  // origin the anchor cell's middle) - the near face on the level way from (ux, uz) to the middle, metres short of it
  const BAND = (b) => b[1] < 1.5 && b[4] > 0;
  const faceOf = (M, ux, uz, mx, mz) => {
    const dx = mx - ux, dz = mz - uz, L = Math.hypot(dx, dz);
    let te = Infinity;
    for (const b of M.pick) {
      if (!BAND(b)) continue;
      let t0 = -Infinity, t1 = Infinity, ok = true;
      for (const [p0, d, lo, hi] of [[ux, dx, 0.5 + b[0], 0.5 + b[3]], [uz, dz, 0.5 + b[2], 0.5 + b[5]]]) {
        if (Math.abs(d) < 1e-9) { if (p0 < lo || p0 > hi) ok = false; continue; }
        const ta = (lo - p0) / d, tb = (hi - p0) / d;
        t0 = Math.max(t0, Math.min(ta, tb)); t1 = Math.min(t1, Math.max(ta, tb));
      }
      if (ok && t0 <= t1 && t1 >= 0 && t0 <= 1) te = Math.min(te, Math.max(0, t0));
    }
    return te === Infinity ? 0 : (1 - te) * L;
  };
  // how far a point is over the device's footprint (metres in from its nearest edge; 0 outside it)
  const overDevice = (M, p) => { let d = 0; for (const b of M.pick) { if (!BAND(b)) continue;
    const m = Math.min(p.x - 0.5 - b[0], 0.5 + b[3] - p.x, p.z - 0.5 - b[2], 0.5 + b[5] - p.z); if (m > d) d = m; } return d; };
  // (a unit standing right against one of its boxes has its own hands beside it over it: those are judged by her body alone)
  const clearOf = (M, ux, uz) => { let d = 9; for (const b of M.pick) if (BAND(b)) d = Math.min(d, Math.hypot(Math.max(0.5 + b[0] - ux, 0, ux - 0.5 - b[3]), Math.max(0.5 + b[2] - uz, 0, uz - 0.5 - b[5]))); return d; };
  const units = {};
  const unit = (caste) => units[caste] || (units[caste] = new P.HumanModel(alienApp(caste)));
  // she, held at a seat: her joints in the world, how far a point is from her body, and the part of her nearest the way between two
  // places (its place in the level plane, and how high she reaches there)
  const herAt = (kind, M, dev, si) => {
    const seat = M.seats[si], w = new P.HumanModel(woman(1.67)), hold = { k: M.pose || kind, m: 'endure', sg: 0, sa: 0, ey: 1, at: dev.pos, s: si };
    if (Array.isArray(hold.k)) hold.k = hold.k[si % hold.k.length];
    const root = new THREE.Group(); root.position.set(0.5 + seat[0], 40 + seat[1], 0.5 + seat[2]); root.rotation.y = seat[3] || 0; root.add(w.group);
    for (let i = 0; i < 45; i++) { w.update(1 / 30, { anim: 'idle', pose: 'hold', hold, yaw: 0 }, { worldPos: V() }); w.holdPlace(hold, 1 / 30); }
    root.updateMatrixWorld(true);
    const J = {}; for (const kk of ['hips', 'chest', 'neck', 'head']) J[kk] = w.j[kk].getWorldPosition(V());
    w.dispose();
    const line = [J.hips, J.chest, J.neck, J.head], top = w.j.head.localToWorld(V().set(0, 8, 0)).y;
    const way = (ux, uz, p) => {
      let bd = 9, at = null, bt = 0;
      const dx = p.x - ux, dz = p.z - uz, L2 = Math.max(1e-9, dx * dx + dz * dz);
      for (let q = 0; q < 3; q++) for (let i = 0; i <= 8; i++) { const h = line[q].clone().lerp(line[q + 1], i / 8), t = Math.max(0, Math.min(1, ((h.x - ux) * dx + (h.z - uz) * dz) / L2));
        const d = Math.hypot(h.x - ux - t * dx, h.z - uz - t * dz); if (d < bd - 1e-6) { bd = d; at = h; bt = t; } }
      let high = at.y; for (const h of line) if (Math.hypot(h.x - at.x, h.z - at.z) < 0.35) high = Math.max(high, h.y);
      const o = { d: bd, past: (1 - bt) * Math.sqrt(L2), x: at.x, z: at.z, top: (high > top - 0.6 ? Math.max(top, high) : high) + 0.12 };
      o.near = bd < 0.3 && o.past > 0.03 && p.y < o.top; o.through = o.near && bd < 0.2 && o.past > 0.15;           // (beside the way; right in it)
      return o;
    };
    return { J, body: (p) => Math.min(seg(p, J.hips, J.chest), seg(p, J.chest, J.neck), seg(p, J.neck, J.head)), way };
  };
  const hr = V(), hl = V(), pt = V();
  let nr = 0;
  // mode: 'hub' (serviceTarget as it is), 'face' (... with its near face), 'none' (no device record); her: where she is, told to the
  // unit (T.her)
  const run = (caste, job, kind, dev, M, ux, uz, body, mode, her) => {
    const yaw = Math.atan2(-(dev.mid.x - ux), -(dev.mid.z - uz)), sn = Math.sin(yaw), cs = Math.cos(yaw);          // (facing the device's middle: a model faces -z at yaw 0)
    const wp = new THREE.Vector3(ux, 40, uz), k = again(unit(caste), { anim: 'idle', yaw, speed: 0 }, wp);
    const e = { pos: [ux, 40, uz], obj: { rotation: { y: yaw } } };
    const tend = { k: kind, j: job, at: dev.pos };
    const T = mode === 'none' ? null : hub.serviceTarget(tend, e, {});
    if (T && mode === 'face') T.face = faceOf(M, ux, uz, dev.mid.x, dev.mid.z);
    if (T && her) T.her = { fwd: -(her.x - ux) * sn - (her.z - uz) * cs, side: (her.x - ux) * cs - (her.z - uz) * sn, top: her.top - 40 };
    if (T) pt.set(ux + T.side * cs - T.fwd * sn, 40 + T.up, uz - T.side * sn - T.fwd * cs);                          // (the point, in the world)
    const s = { anim: 'work', tend, tendT: T, yaw, speed: 0 }, idle = { anim: 'idle', yaw, speed: 0 };
    const kr = new THREE.Group(); kr.position.copy(wp); kr.rotation.y = yaw; kr.add(k.group);
    let best = 9, over = 0, goal = 9, style = null, named = false, frames = 30;                                     // (watched: from the first frame)
    for (let i = 0; i < frames; i++) {
      k.update(1 / 30, i < frames - 24 || style === 'watch' ? s : idle, { worldPos: wp });
      if (i === 0) { style = k.chore.style; named = !!k.chore.named; if (style !== 'watch') frames = Math.ceil((1.7 + (CYCLIC.includes(style) ? C.CHORE_CYCLE[style] : 0.9)) * 30) + 24; }
      else if (k.chore && k.chore.style !== style) style += '>' + k.chore.style;                                     // (it never changes its mind half-way)
      kr.updateMatrixWorld(true);
      tipR(k, hr); handL(k, hl);
      best = Math.min(best, body(hr), body(hl));
      over = Math.max(over, overDevice(M, hr), overDevice(M, hl));
      if (mode==='face') { const f=(x)=>[-(x.x-ux)*sn-(x.z-uz)*cs,x.y-40,(x.x-ux)*cs-(x.z-uz)*sn].map(v=>v.toFixed(2)).join(' '); if (i===0) LG.length=0; LG.push([i,overDevice(M,hr).toFixed(3),overDevice(M,hl).toFixed(3),k.toolKey,'R',f(hr),'L',f(hl),'X',k._co.hR[2].toFixed(2),k._co.hL[2].toFixed(2),'k',k._co.k.toFixed(2),'tg',[...k._co.tg].map(v=>v.toFixed(2)).join(' '),'cy',k.cur.chestY.toFixed(2)].join(' ')); if(i===0) LG[0]+=' T '+JSON.stringify([T.fwd,T.up,T.side,T.face]);}
      if (k.chore && k.chore.on) goal = Math.min(goal, hr.distanceTo(pt), hl.distanceTo(pt));
    }
    kr.remove(k.group);
    return { best, over, goal, style, named };
  };
  // a point a row names, worked from (ux, uz): what must hold
  const judge = (at, r, w, q) => {
    const S = R.rows; S.cases++;
    if (r.style === 'watch') { S.watched++; if (q.near) S.through++; } else { S.worked++; if (q.through) S.bad.push(at.concat([r.style, 'through her'])); }
    if (r.style.includes('>')) S.bad.push(at.concat([r.style]));
    if (r.best < S.worst) { S.worst = r.best; S.worstAt = at.concat([r.style]); }
    if (r.style !== 'watch' && r.best < 0.15) S.near.push(at.concat([r.style, +r.best.toFixed(3)]));
    if (r.style !== 'watch' && r.style !== 'carry' && r.goal > 0.6) S.off.push(at.concat([r.style, +r.goal.toFixed(3)]));
    if (r.style === 'guide' && w.body(pt) < 0.15) S.inHer.push(at.concat([+w.body(pt).toFixed(3)]));
  };
  const setDev = (kind, M) => { devs.clear();
    const dev = { key: '0,40,0', kind, pos: [0, 40, 0], f: 0, id: 'dK', mid: new THREE.Vector3(0.5 + M.at[0], 40 + M.at[1], 0.5 + M.at[2]) };
    devs.set(dev.key, dev); return dev; };
  const inBox = (M, ux, uz) => M.pick.some((b) => ux > b[0] + 0.5 - 0.05 && ux < b[3] + 0.5 + 0.05 && uz > b[2] + 0.5 - 0.05 && uz < b[5] + 0.5 + 0.05 && 40 + b[1] < 41.5 && 40 + b[4] > 40);
  const onHer = (J, ux, uz) => ['hips', 'chest', 'head'].some((kk) => Math.hypot(ux - J[kk].x, uz - J[kk].z) < 0.5 && Math.abs(J[kk].y - 40.9) < 1.2);
  // all round the device's middle, every job (in front) or the farthest-reaching (elsewhere)
  const round = (kind, M, dev, seats, name, onlyRows) => {
    for (const si of seats) {
      const w = herAt(kind, M, dev, si), body = w.body;
      let front = true;
      for (const rad of [0.9, 1.3]) for (let a8 = 0; a8 < 8; a8++) {
        const ang = a8 * Math.PI / 4, ux = dev.mid.x - Math.sin(ang) * rad, uz = dev.mid.z - Math.cos(ang) * rad;     // (a8 0: in front, -z)
        if (inBox(M, ux, uz) || onHer(w.J, ux, uz)) { R.skipped++; continue; }
        const jobs = front || onlyRows ? ALL_J : FAR_J;
        front = false;
        for (const [job, caste] of jobs) {
          const at = [name, si, job, +rad.toFixed(1), a8];
          // (1) as the hub gives it
          let r = run(caste, job, kind, dev, M, ux, uz, body, 'hub');
          if (r.named) {
            // (a row's point with her by the way to it: told so, the unit watches when she is in it)
            const q = w.way(ux, uz, pt);
            if (q.near) r = run(caste, job, kind, dev, M, ux, uz, body, 'hub', q);
            judge(at, r, w, q); continue;
          }
          R.cases++;
          if (r.style !== 'watch') R.notWatched.push(at.concat([r.style]));
          if (r.best < R.worst) { R.worst = r.best; R.worstAt = at.concat([r.style]); }
          if (r.best < 0.3) R.near.push(at.concat([r.style, +r.best.toFixed(3)]));
          if (GUIDE.includes(job) && r.style !== 'watch') R.guide.push([name, job, r.style]);
          // (2) with the device's near face given: in front of it, or watched
          const q = run(caste, job, kind, dev, M, ux, uz, body, 'face');
          R.face.cases++;
          if (q.style !== 'watch') R.face.worked++;
          if (q.best < R.face.worst) { R.face.worst = q.best; R.face.worstAt = at.concat([q.style]); }
          if (q.best < 0.3) R.near.push(['(face) ' + name].concat(at.slice(1), [q.style, +q.best.toFixed(3)]));
          // (a hand at the face of a box met slantwise - the gap is kept along the unit's way - may lie a few cm over its
          // edge; a unit watching from close by keeps its hands by it)
          if (clearOf(M, ux, uz) < 0.3) R.face.tight++;
          else { R.face.over = Math.max(R.face.over, q.style !== 'watch' ? q.over : 0); if (q.style !== 'watch') R.face.free++; }
          if (q.over > 0.05 && q.style!=='watch' && clearOf(M, ux, uz) >= 0.3) { console.log('==',at.join('|'),q.style,q.over.toFixed(3)); console.log(LG[0]); LG.filter(x=>Math.max(+x.split(' ')[1],+x.split(' ')[2])>0.04).filter((x,n)=>n%1===0).slice(0,14).forEach(x=>console.log(x)); }
 if (q.over > 0.05 && q.style !== 'watch' && clearOf(M, ux, uz) >= 0.3) R.face.inside.push(at.concat([q.style, +q.over.toFixed(3)]));
          if (GUIDE.includes(job) && q.style !== 'watch') R.guide.push(['(face) ' + name, job, q.style]);
        }
        // (3) no device record: the anchor cell's middle (person.js) and its near face, the farthest-reaching jobs, from near
        if (rad < 1 && !onlyRows) for (const [job, caste] of FAR_J) {
          const r = run(caste, job, kind, dev, M, ux, uz, body, 'none');
          R.noRecord.cases++;
          if (r.best < R.noRecord.worst) { R.noRecord.worst = r.best; R.noRecord.worstAt = [name, si, job, r.style, rad, a8]; }
          if (r.best < 0.3) R.near.push(['(no record) ' + name, si, job, r.style, rad, a8, +r.best.toFixed(3)]);
        }
      }
    }
  };
  // a kind's own rows, each from where a unit can stand at its point: eight sides, two distances, she at the seat nearest it
  const table = (kind, M, dev, svc) => {
    R.rows.kinds.push(kind);
    const hers = {}, seen = new Set();
    for (const job of Object.keys(svc)) {
      const row = svc[job], key = JSON.stringify(row);
      if (!Array.isArray(row) || !Array.isArray(row[1]) || seen.has(key)) continue;
      seen.add(key);
      const T = hub.serviceTarget({ k: kind, j: job, at: dev.pos }, { pos: [0, 40, 0], obj: { rotation: { y: 0 } } }, {}), px = T.side, pz = -T.fwd;
      let si = 0, bd = 1e9; M.seats.forEach((q, i) => { const d = Math.hypot(0.5 + q[0] - px, 0.5 + q[2] - pz); if (d < bd) { bd = d; si = i; } });
      const w = hers[si] || (hers[si] = herAt(kind, M, dev, si)), caste = CASTE_OF[job] || 'wright';
      let worked = 0, places = 0;
      for (const rad of [0.6, 0.95]) for (let a8 = 0; a8 < 8; a8++) {
        const ang = a8 * Math.PI / 4, ux = px - Math.sin(ang) * rad, uz = pz - Math.cos(ang) * rad;
        if (inBox(M, ux, uz) || onHer(w.J, ux, uz)) { R.skipped++; continue; }
        places++;
        pt.set(px, 40 + T.up, pz);
        const q = w.way(ux, uz, pt), r = run(caste, job, kind, dev, M, ux, uz, w.body, 'hub', q.near ? q : null);
        if (r.style !== 'watch') worked++;
        judge([kind, si, job, rad, a8], r, w, q);
      }
      if (!worked && row[0] !== 'watch') R.rows.idle.push([kind, job, row[0], places]);
    }
  };
  const kinds = DV.DEVICE_KINDS.filter((kk) => { const M = DV.kindMeta(kk); return M && M.seats.length && !M.stub; });
  R.kinds = kinds.slice();
  for (const kind of kinds) {
    const M = DV.kindMeta(kind), dev = setDev(kind, M), n = M.seats.length, K = DV.kindDef(kind);
    round(kind, M, dev, n <= 3 ? M.seats.map((q, i) => i) : [0, n >> 1, n - 1], kind, false);
    if (K && K.service && typeof K.service === 'object') table(kind, M, dev, K.service);
  }
  // a kind with a service table, whatever the registry has today: a restraint frame's - a slab beside her, a reading there for every other
  // job; then with a guiding hand's place outside her shoulder and every other job told to watch
  if (kinds.includes('frame')) {
    const M = DV.kindMeta('frame'), dev = setDev('frame', M), w = herAt('frame', M, dev, 0), sh = w.J.chest;
    const g = [+(sh.x - 0.5 + 0.32).toFixed(2), +(w.J.neck.y - 40 - 0.06).toFixed(2), +(sh.z - 0.5).toFixed(2)];           // (outside her shoulder)
    for (const [name, svc] of [['a frame with a slab', { restart: ['tap', [0.7, 1.1, -0.75]], _: ['read', [0.7, 1.3, -0.75]] }],
      ['a frame with a guide', { restart: ['tap', [0.7, 1.1, -0.75]], put: ['guide', g], take: ['guide', g], round: ['guide', g], inspect: ['probe', [-0.7, 1.2, -0.7]], _: ['watch', [0.7, 1.3, -0.75]] }]]) {
      TABLE = ['frame', svc];
      const c0 = R.rows.cases, w0 = R.rows.worked;
      round('frame', M, dev, [0], name, true);
      table('frame', M, dev, svc);
      R.rows[name] = [R.rows.cases - c0, R.rows.worked - w0];
      TABLE = null;
    }
  }
  for (const k in units) units[k].dispose();
  R.worst = +R.worst.toFixed(3); R.face.worst = +R.face.worst.toFixed(3); R.face.over = +R.face.over.toFixed(3); R.noRecord.worst = +R.noRecord.worst.toFixed(3); R.rows.worst = +R.rows.worst.toFixed(3);
  return R;
});

