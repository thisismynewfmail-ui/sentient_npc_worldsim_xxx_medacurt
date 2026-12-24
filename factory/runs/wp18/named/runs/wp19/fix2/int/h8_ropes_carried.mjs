// H8 (real models, real manager): A. ropes (finding 9) through the crowd and back, quickly and after more than FREE_S;
// B. a carried kind (finding 6) driven by the real manager: stand-ins and live women on a moving slot frame at 10..55 m, through
// every hand-over, with a slot frame that swaps the out's vector, throws now and then, or gives NaN now and then;
// C. a far speaking captive's bubble (finding 12) with the real manager at a berth, 18..27.9 m.
import { setup } from './env.mjs';
const [, , R, three, data] = process.argv;
const { makeGame, DATA, THREE, S, DV, CLK } = await setup(R, three, data);
const hive = DATA.hives.find((h) => h.name + ' r' + h.rot === 'v1 large r0');
const vis = (e) => !!(e && e.model && e.model.group.visible && e.model.group.parent && e.obj.visible !== false);
const goto = (G, c, m) => { G.cam.position.set(c[0] + m * 0.8, c[1] + 1.6, c[2] + m * 0.6); G.cam.lookAt(c[0], c[1] + 1, c[2]); };
// ---------------------------------------------------------------- A
{
  const T0 = {};
  for (const kind of ['frame', 'loom', 'dynamo', 'memory']) {
    const d = hive.devices.find((x) => x.kind === kind);
    const G = makeGame({ devices: [d] }, () => 'live', { noG: true });
    G.mod = (w, s) => { if (kind === 'loom' || kind === 'dynamo') s.crown = [0.9, 0.2]; };
    const T = G.hub.tethers || (G.hub.parts || []).find((p) => p && p.items && p.group && p.group.name === 'hollow-tethers') || Object.values(G.hub).find((p) => p && p.items instanceof Map && p.group && p.group.name === 'hollow-tethers');
    const c = d.live[0][1], RNG = { frame: 40, loom: 40, dynamo: 40, memory: 24 }[kind];
    const tag = { frame: 'feed', loom: 'crown', dynamo: 'crown', memory: 'filaments' }[kind];
    const r = T0[kind] = { shownWithHiddenModel: 0, hiddenWithModelInRange: 0, worstEnd: 0, nan: 0, made: 0, backAfter: [], frames: 0, groupMax: 0, itemsErr: 0 };
    let sinceBack = -1, wasCrowd = false;
    const step = (n) => { for (let i = 0; i < n; i++) {
      G.frame(); r.frames++;
      r.groupMax = Math.max(r.groupMax, T.group.children.length);
      for (const w of G.women) {
        const e = G.E.map.get(w.id); if (!e) continue;
        const it = T.items.get(w.id + ':' + tag);
        let shown = false;
        if (it) for (const o of [...it.chains.map((x) => x.mesh), ...it.objs]) if (o && o.visible) shown = true;
        const mv = vis(e), dist = Math.hypot(e.pos[0] - G.cam.position.x, e.pos[1] - G.cam.position.y, e.pos[2] - G.cam.position.z);
        if (shown && !mv) r.shownWithHiddenModel++;
        if (!shown && mv && dist <= RNG) { r.hiddenWithModelInRange++; }
        if (w === G.women[0]) { if (wasCrowd && !e._crowd) sinceBack = 0; if (sinceBack >= 0) { if (shown) { r.backAfter.push(sinceBack); sinceBack = -1; } else sinceBack++; } wasCrowd = !!e._crowd; }
        if (it && shown) for (const ch of it.chains) { for (const v of ch.p) if (!Number.isFinite(v)) r.nan++; }
        if (it && shown && tag === 'crown') { const p = it.chains[0].p, L = p.length, hd = new THREE.Vector3(); e.model.j.head.getWorldPosition(hd); r.worstEnd = Math.max(r.worstEnd, Math.hypot(p[L - 3] - hd.x, p[L - 2] - hd.y, p[L - 1] - hd.z)); }
      }
    } };
    goto(G, c, 8); step(120);
    goto(G, c, 37); step(30); goto(G, c, 8); step(60);          // out and back quickly (30 frames as the crowd)
    goto(G, c, 37); step(60 * 5); goto(G, c, 8); step(60);      // out for 5 s (past FREE_S), back
    goto(G, c, 37); step(60); goto(G, c, 30); step(60); goto(G, c, 27); step(60);   // back slowly through the hysteresis
    r.items = T.items.size; r.errs = [...T._errs.entries()].map((x) => String(x)).slice(0, 3);
  }
  console.log('A ropes: ' + JSON.stringify(T0));
}
// ---------------------------------------------------------------- B
{
  const K = DV.kindDef('frame');
  const base = { carried: K.carried, slotFrame: K.slotFrame };
  let variant = 'plain', calls = 0;
  const OMEGA = 0.6, RAD = 2.0;                                         // 1.2 m/s
  const at = (dev, slot, t) => { const a = t * OMEGA + slot + (dev.seed % 7); return [dev.pos[0] + 0.5 + RAD * Math.cos(a), dev.pos[1] + 0.4 + 0.2 * Math.sin(a * 2), dev.pos[2] + 0.5 + RAD * Math.sin(a), Math.atan2(Math.sin(-a), Math.cos(-a))]; };
  K.carried = true;
  K.slotFrame = (D, dev, slot, out) => {
    calls++;
    const q = at(dev, slot, CLK.t);
    if (variant === 'throws' && calls % 5 === 0) { out.p.set(1e6, 1e6, 1e6); throw new Error('slot'); }
    if (variant === 'nan' && calls % 5 === 0) { out.p.set(NaN, 0, 0); out.yaw = 0; return out; }
    if (variant === 'swap') out.p = new THREE.Vector3(q[0], q[1], q[2]); else out.p.set(q[0], q[1], q[2]);
    out.yaw = q[3]; return out;
  };
  const devs = hive.devices.filter((x) => x.kind === 'frame').slice(0, 3);
  for (variant of ['plain', 'swap', 'throws', 'nan']) {
    const G = makeGame({ devices: devs }, (d) => (d === devs[0] ? 'live' : 'standin'), { noG: true });
    const drawnAt = new Map(), C = G.C.crowd, orig = C.setBody;
    C.setBody = function (b, F) { orig.call(this, b, F); drawnAt.set(b, [F.world.elements[12], F.world.elements[13], F.world.elements[14]]); };
    const res = {};
    const c = devs[1].live[0][1];
    const go = (m, n, tag) => { goto(G, c, m); for (let i = 0; i < n; i++) {
      G.frame();
      for (const w of G.slots) {
        const s = G.src(w), dev = G.devOf(w); if (!dev || !dev.vis) continue;
        const q = at(dev, w.s, CLK.t);
        const src = s.live && s.crowd ? 'DOUBLE' : s.live ? 'model' : s.crowd ? (s.e ? 'crowd' : 'standin') : 'NOBODY';
        const p = s.live ? [s.e.obj.position.x, s.e.obj.position.y, s.e.obj.position.z] : s.crowd ? drawnAt.get(s.F.block) : null;
        const r = res[tag + ' ' + src] || (res[tag + ' ' + src] = { n: 0, worst: 0 });
        r.n++; if (p) r.worst = Math.max(r.worst, +Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]).toFixed(3));
      }
    } };
    go(8, 90, 'built 8'); go(10, 120, '10 m'); go(30, 120, '30 m'); go(45, 120, '45 m'); go(52, 120, '52 m');
    // the live woman leaves the snapshot (a stand-in rides on), and comes back, near and far
    const w0 = G.women[0]; go(10, 60, 'back 10'); G.live.delete(w0.id); go(10, 90, 'left near'); G.live.add(w0.id); go(10, 90, 'returned near');
    go(52, 60, 'far'); G.live.delete(w0.id); go(52, 90, 'left far'); G.live.add(w0.id); go(52, 90, 'returned far');
    console.log('B carried ' + variant + ': errors ' + G.C.errors + ' ' + JSON.stringify(res));
  }
  K.carried = base.carried; K.slotFrame = base.slotFrame;
}
// ---------------------------------------------------------------- C
{
  const d = hive.devices.find((x) => x.kind === 'berth');
  const G = makeGame({ devices: [d] }, () => 'live', { noG: true });
  const c = d.live[0][1], w = G.women[0], out = [];
  goto(G, c, 8); for (let i = 0; i < 90; i++) G.frame();
  for (const m of [18, 21, 23.9, 24.5, 26, 27.5, 22, 19, 27.8]) {
    goto(G, c, m); for (let i = 0; i < 12; i++) G.frame();
    G.E.say(w.id, 'please, let me out', 'Bo');
    let shown = 0, n = 0; const ys = new Set();
    for (let i = 0; i < 48; i++) { G.frame(); n++; const e = G.E.map.get(w.id); if (e.bubble && e.bubble.style.display !== 'none') { shown++; ys.add(e.bubble.style.top); } }
    const e = G.E.map.get(w.id), s = G.src(w);
    out.push(m + ' m ' + (s.live ? 'model' : s.crowd ? 'crowd' : 'nobody') + ' ' + shown + '/' + n + ' tops ' + ys.size + ' d ' + e.dist.toFixed(1));
  }
  console.log('C bubble: ' + out.join(' | '));
}
