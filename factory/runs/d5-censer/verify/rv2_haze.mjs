// One kind's client gate in Node, on the browser's own code (run.py copies web/js of a tree beside this file's copy and calls
// `node check.mjs <root url> <kind>`): the harness of tests/test_hollow_factory_client.py cut down to one kind, with the numbers
// that suite does not judge for a new kind (its measured draws, triangles, vertices, far share). Prints one JSON line.
const [, , ROOTURL, KINDKEY] = process.argv;
const TA = { n: 0 };
for (const name of ['Float32Array', 'Float64Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array', 'Uint8ClampedArray', 'Int16Array', 'Int8Array']) {
  const Base = globalThis[name];
  globalThis[name] = class extends Base { constructor(...a) { super(...a); TA.n++; } };
}
const CLK = new Float64Array(1);
Object.defineProperty(globalThis, 'performance', { value: { now: () => CLK[0] * 1000 }, configurable: true, writable: true });
const timers = [];
let tid = 1;
globalThis.setTimeout = (fn, ms) => { const id = tid++; timers.push({ id, at: CLK[0] + (ms || 0) / 1000, fn }); return id; };
globalThis.clearTimeout = (id) => { const i = timers.findIndex((t) => t.id === id); if (i >= 0) timers.splice(i, 1); };
const advance = (s) => { CLK[0] += s; for (let i = timers.length - 1; i >= 0; i--) if (timers[i].at <= CLK[0]) { const t = timers.splice(i, 1)[0]; t.fn(); } };
const fs = await import('node:fs');
const THREE = await import(ROOTURL + '/three_counted.mjs'), JS = ROOTURL + '/js';
const { DeviceVisuals, kindMeta, kindDef } = await import(JS + '/hollow/devices.js');
const PO = await import(JS + '/hollow/poses.js');
await import(JS + '/hollow/poses_all.js');
const DATA = JSON.parse(fs.readFileSync(new URL(ROOTURL + '/data.json'), 'utf8'));
const out = { kind: KINDKEY };
const K = kindDef(KINDKEY), M = kindMeta(KINDKEY);
if (!K) { console.log(JSON.stringify({ err: 'no kind ' + KINDKEY + ' in the registry of devices.js: is it in its aggregator?' })); process.exit(0); }

// ---------------------------------------------------------------- the stand-in world, camera, people and audio
const H = 128, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
const reg = { blocks: [null, { name: 'hollow_deck' }, { name: 'hdev_' + KINDKEY }] };
function makeGame() {
  const chunks = new Map(), handlers = {};
  const ensure = (x, z) => { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(256 * H), meta: new Uint8Array(256 * H), tiles: {}, light: new Uint8Array(256 * H).fill((3 << 4) | 10) }); return chunks.get(k); };
  const at = (x, z) => chunks.get((x >> 4) + ',' + (z >> 4));
  const world = { chunks, listeners: [], chunk: (cx, cz) => chunks.get(cx + ',' + cz), get(x, y, z) { const c = at(x, z); return c ? c.ids[idx(x, y, z)] : -1; }, getMeta(x, y, z) { const c = at(x, z); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = at(x, z); return c ? c.tiles[String(idx(x, y, z))] || null : null; }, lightAt: () => [3, 10],
    put(x, y, z, id, meta, tile) { const c = ensure(x, z), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta || 0; if (tile) c.tiles[String(i)] = tile; } };
  return { scene: new THREE.Scene(), camera: new THREE.PerspectiveCamera(60, 1.5, 0.05, 600), world, reg, entities: { map: new Map() }, admin: { cut: Infinity, cutAt() { return this.cut; } }, ui: { find: () => null },
    player: { pos: [0, 40, 0], dead: false }, link: { send() {} }, audio: null, on(ev, fn) { (handlers[ev] = handlers[ev] || []).push(fn); return () => {}; } };
}
function personModel(h) {
  const B = { chestW: 7.6, chestD: 3.8, chestH: 6, waistW: 6.8, waistH: 2, hipsW: 8, hipsH: 4, armW: 3, armD: 4, upperArm: 6, lowerArm: 6, legW: 4, legD: 4, shinW: 3.6, shinD: 3.6, thighLen: 6, shinLen: 6, legX: 2.2, head: 8, legLen: 12, total: 32 };
  const s = h / 32, group = new THREE.Group(), J = (parent, x = 0, y = 0, z = 0) => { const o = new THREE.Object3D(); o.position.set(x, y, z); parent.add(o); return o; };
  const root = J(group); root.scale.setScalar(s);
  const j = {}; j.hips = J(root, 0, 12, 0); j.spine = J(j.hips, 0, 4, 0); j.chest = J(j.spine, 0, 2, 0); j.neck = J(j.chest, 0, 6, 0); j.head = J(j.neck);
  for (const [sd, sx] of [['L', -1], ['R', 1]]) { j['shoulder' + sd] = J(j.chest, sx * 5.3, 4.5, 0); j['elbow' + sd] = J(j['shoulder' + sd], 0, -4.5, 0); j['hip' + sd] = J(j.hips, sx * 2.2, 0, 0); j['knee' + sd] = J(j['hip' + sd], 0, -6, 0); }
  return { group, root, j, B, s, dims: { H: h, s, B, legLen: 12 * s }, lightF: 0.1, torchF: 0, t: 0, setLight(f, t) { this.lightF = f; this.torchF = t; } };
}
const Y = M.low < -1 ? 50 : 40, tileOf = (extra) => Object.assign({ type: 'hdev', kind: KINDKEY, dev: 'h1:' + KINDKEY + ':1', v: 1, f: 0, occ: [], pw: 0.9, st: M.demo.st || {}, cfg: { glow: '#5dff8a' }, g: M.demo.g }, extra);
function place(game, x, z, empty = false, deck = 0) {
  const w = game.world;
  for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) w.put(x + dx, Y - 1, z + dz, 1);
  const ids = empty ? [null] : M.seats.map((_, s) => 'n' + x + '_' + z + '_' + s);
  w.put(x, Y, z, 2, 0, tileOf({ occ: ids, dev: 'h1:' + KINDKEY + ':' + x }));
  if (!empty) M.seats.forEach((st, s) => {
    const model = personModel(1.7), obj = new THREE.Group();
    obj.add(model.group); obj.position.set(x + 0.5 + st[0], Y + st[1], z + 0.5 + st[2]); game.scene.add(obj);
    game.entities.map.set(ids[s], { id: ids[s], model, obj, pos: [0, 0, 0], last: { name: 'Mara', hold: { k: Array.isArray(M.pose) ? M.pose[s] : M.pose || KINDKEY, m: 'work', at: [x, Y, z], s } } });
  });
  return [x, Y, z];
}
const G = (fn) => { try { return fn(); } catch (e) { return { err: String(e.stack || e).slice(0, 1500) }; } };
const look = (cam, p, d) => { cam.position.set(p.x + d[0], p.y + d[1], p.z + d[2]); cam.lookAt(p.x, p.y, p.z); cam.updateMatrixWorld(); };
const steps = (D, cam, n, each) => { for (let i = 0; i < n; i++) { advance(1 / 60); D.update(1 / 60, cam); if (each) each(i); } };
const trisOf = (g) => Math.round((g.index ? g.index.count : g.attributes.position.count) / 3);

// ---------------------------------------------------------------- the glows the light rule watches (uI, uGlowI, uInner, instance colours, batch, beacons)
function watcher(D) {
  const list = [];
  for (const d of D.devs.values()) {
    if (d.vis) for (const root of [d.vis.grp, d.vis.att]) root.traverse((o) => {
      const dv = o.userData && o.userData.dv;
      if (dv) for (const key of ['uI', 'uGlowI', 'uInner']) if (typeof dv[key] === 'number') list.push({ name: key + ' of ' + (o.material && o.material.userData.variantOf || Object.keys(D.S.m).find((k) => D.S.m[k] === o.material)), get: () => dv[key] });
      if (o.isInstancedMesh && o.instanceColor && o.material.blending === THREE.AdditiveBlending) for (let i = 0; i < o.instanceColor.array.length; i++) list.push({ name: 'an instance colour', get: () => o.instanceColor.array[i] });
    });
    list.push({ name: 'the batch glow', get: () => (d.bat ? d.bat.glowA.array[d.brow * 4 + 3] : null) });
    for (let b = 0; b < d.bk.length; b++) list.push({ name: 'beacon ' + b, get: () => d.bk[b] });
  }
  for (let i = 0; i < 6; i++) list.push({ name: 'lamp', get: () => D.U.uLamps.value[i].w });
  const prev = list.map((w) => w.get());
  let max = 0, worst = '', bad = '';
  return { n: list.length, sample() { list.forEach((w, i) => { const v = w.get(); if (v !== null && !Number.isFinite(v)) bad = w.name; if (v !== null && prev[i] !== null && Math.abs(v - prev[i]) > max) { max = Math.abs(v - prev[i]); worst = w.name; } prev[i] = v; }); }, res: () => ({ max: +max.toFixed(4), worst, watched: list.length, bad }) };
}
// states to run through: the shown one, the second one, every key at its ends, the generic ones, junk
const st0 = M.demo.st || {}, states = [st0, M.demo.st2 || st0];
for (const k of M.reads) {
  const v = st0[k];
  if (typeof v === 'number') states.push({ ...st0, [k]: 0 }, { ...st0, [k]: 1 });
  else if (typeof v === 'boolean') states.push({ ...st0, [k]: !v });
}
const junk = [];
for (const bad of [null, 'x', NaN, 1e9, -5, [], {}]) junk.push(Object.fromEntries([...M.reads, 'gr', 'clue'].map((k) => [k, bad])));
const generic = [{ ...st0, fault: 1 }, { ...st0, broken: 1 }, { ...st0, dorm: 1 }, { ...st0, gr: 0.5 }];

const res=[];
function scene(name, script, secs, dist=[6,1,8]) {
  const g=makeGame(),D=new DeviceVisuals(g,null),cam=g.camera,p=place(g,8,8);
  for(const c of g.world.chunks.values())D.onChunk(c);
  const d=D.devAt(...p); const st={dq:.5,hz:0,ch:.75,cap:0,crack:0,br:2}; d.st={...st}; look(cam,d.mid,dist); steps(D,cam,30);
  const v=d.vis,N=v.age.length; const S={b0:null,hz:0,purge:false};
  const breathe=()=>{S.b0=0;S.purge=false;st.br++;D.onFx({t:'fx',kind:'hollow_haze',pos:[d.mid.x,d.mid.y,d.mid.z],on:1});};
  const end=()=>{if(S.b0!==null){S.b0=null;D.onFx({t:'fx',kind:'hollow_haze',pos:[d.mid.x,d.mid.y,d.mid.z],on:0});}};
  let prev=Array.from(v.age),births=[],jumps=0,maxj=0,vis=0,firstVis=null; const M0=v.puffs.instanceMatrix.array,C=v.puffs.instanceColor.array; let P=Array.from(M0),snap=[];
  for(let i=0;i<secs*30;i++){const t=i/30;
    for(const [at,what] of script) if(Math.abs(at-t)<1/60){ if(what==='breathe')breathe(); if(what==='end')end(); if(what==='purge'){end();S.purge=true;} if(what==='cap'){end();st.cap=1;st.on=0;} if(what==='uncap'){st.cap=0;st.on=1;} if(what==='dark'){end();d.pw=0;} if(what==='light')d.pw=.9;}
    if(S.b0!==null){S.b0+=1/30;if(S.b0>=120)end();}
    S.hz+=((S.b0!==null?1:0)-S.hz)*(1-Math.exp(-1/30/(S.b0!==null?8:S.purge?5:45)));
    if(i%30===0)st.hz=Math.round(S.hz*1000)/1000; d.st={...st};
    advance(1/30);D.update(1/30,cam);
    let lit=0; for(let k=0;k<N;k++){const o=k*16,b=C[k*3]+C[k*3+1]+C[k*3+2]; const x=M0[o+12]-v.from.x,y=M0[o+13]-v.from.y,z=M0[o+14]-v.from.z;
      if(v.age[k]<prev[k]) births.push([+t.toFixed(1),+Math.hypot(x,z).toFixed(2),+y.toFixed(2)]);
      const dd=Math.hypot(M0[o+12]-P[o+12],M0[o+13]-P[o+13],M0[o+14]-P[o+14]); if(b>.05&&P[o+15]&&dd>.4){jumps++;maxj=Math.max(maxj,dd);}
      if(b>.05)lit++; }
    if(i%(30*10)===0){let far=0,yy=0,nn=0;for(let k=0;k<N;k++){const o=k*16,b=C[k*3]+C[k*3+1]+C[k*3+2];if(b>.05){nn++;yy+=M0[o+13]-v.from.y;far=Math.max(far,Math.hypot(M0[o+12]-v.from.x,M0[o+14]-v.from.z));}} snap.push([t,st.hz,nn,+(yy/(nn||1)).toFixed(1),+far.toFixed(1),v.puffs.visible]);}
    prev=Array.from(v.age);P=Array.from(M0);}
  const by={};births.forEach(b=>{const k=Math.floor(b[0]/10)*10;by[k]=(by[k]||0)+1;});
  res.push({name,births:births.length,maxR:Math.max(0,...births.map(b=>b[1])),by,jumps,maxj:+maxj.toFixed(2),snap,errs:[...D._errs.keys()]});
  D.dispose();
}
try{
scene('three breaths, 180 s apart',[[5,'breathe'],[185,'breathe'],[365,'breathe']],560);
scene('purged at 60 s, next at 125',[[5,'breathe'],[60,'purge'],[185,'breathe']],260);
scene('capped at 60, open at 90, breath 125',[[5,'breathe'],[60,'cap'],[90,'uncap'],[125,'breathe']],200);
scene('dark at 60, light at 160, breath 192',[[5,'breathe'],[60,'dark'],[160,'light'],[192,'breathe']],230);
}catch(e){res.push(String(e.stack));}
fs.writeFileSync(process.env.HZOUT,res.map(r=>JSON.stringify(r)).join('\n'));
console.log('{}');process.exit(0);
