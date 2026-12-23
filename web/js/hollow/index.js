// The Hollow in the browser (docs/hollow.md): one hub the game creates, owning every part of the alien faction's look -
// the devices drawn from their `hdev` tiles (devices.js), the crowd of stand-ins and far captives (standins.js), the
// device panel (devpanel.js), the harrow-ship and its beam (ufo.js), tow tethers, feed tubes, crown cables and memory
// filaments on the chain physics (tether.js), and the effects and sounds (fx.js). The true form of an alien and the
// device poses are person.js's (alien.js, poses.js; every kind's own pose module through poses_all.js).
//
// The v2 hives' decks (decks.js: their plans, the deck culling every part honours) and the living hall (conduits.js: the
// plans' veins, the breath and the beat, capsules in transit, sparks, live tanks, growth buds, the doorway plaques,
// pending moves walking) are the hub's too - the four messages of integration P-1/P-2 and audit 2 #5 come here: the
// plan, the levels, a bud's progress and the pending moves.
//
// game.js calls: update(dt, camera) every frame after the people are posed, onDeviceState(m) for 'hdev_state',
// openPanel(m) for 'hdev_open', closePanel(m) for 'hdev_close', rejoin() after a reconnect, onFx(m) for every 'hollow_*'
// fx, onMsg(m) for 'hollow' messages, dispose() on stop; player.js may ask pickDevice(ray, max) for a device's body under
// the crosshair (CLIENT 3.12). map.js reads the plans (decks.plans); entities.js asks hides(x, y, z) (a person on a deck
// the camera does not see is neither drawn nor animated) and riding(nid) (a captive in a capsule in transit).
// entities.js asks: kick routing (kick, kickAt), the device's extras for a hold (holdExtras), where a carried hold's slot
// is (carriedFrame), whether the crowd would draw a hold and a kind's crowd radius (crowdDraws, crowdRadius), where and
// how an alien works at a device (serviceTarget).
// Every part runs in its own try/catch: one failing never stops the frame or the others.
import * as THREE from 'three';
import * as DV from './devices.js';
import { devicePanel } from './devpanel.js';
import { UfoView } from './ufo.js';
import { Tethers } from './tether.js';
import { HollowFx } from './fx.js';
import { Standins, standinSpec, CROWD_R } from './standins.js';
import { KICKS, KICK_S, holdLying } from './poses_all.js';
import { Decks } from './decks.js';
import { Conduits } from './conduits.js';
import { stepSheen, stepTone } from './bmat.js';

const keyOf = (p) => Math.floor(p[0]) + ',' + Math.floor(p[1]) + ',' + Math.floor(p[2]);
const okAt = (a) => Array.isArray(a) && a.length >= 3 && Number.isFinite(+a[0]) && Number.isFinite(+a[1]) && Number.isFinite(+a[2]);
const H = 128;                                               // chunk height (world.js)
// the effects that move the people they reach (integration 3.5's kick column): by the device at `pos` (every slot, or the
// slot named) and those at its further anchors `also` (devices.js fxPlaces: one arc, two galleries round one spire), by a
// person (`nid`), or the hushed within hearing (the Carillon's peal)
const FX_KICK = { hollow_arc: 'jolt', hollow_startle: 'start', hollow_strike: 'stutter', hollow_scream: 'scream' };
const HEAR_BELL = 120;
const TRIP_MIN = 4, TRIP_MAX = 25;                           // a capsule's trip, as the conduits draw it (CLIENT 3.9: dur clamped 4..25 s)
// the shared look of every device surface (bmat.js: the hall's grade uTone, the cheap level uSheen 0), moved only by
// bmat's steppers (at most 0.05 a frame): the factory's grade always; the cheap level while the device manager's frame-time
// fallback has held its smallest step (audit 3.4) for SHEEN_LOW s, back once frames are fast again for SHEEN_BACK s
const TONE = 0.4, SHEEN_LOW = 3, SHEEN_BACK = 5;

export class Hollow {
  constructor(game) {
    this.game = game;
    this._errs = new Set();
    this.devices = this._make(() => new DV.DeviceVisuals(game, this));
    // the deck culling: the device manager's hook (D.decks: visible, deckOf, wellOf, deckSeen, update) and the hub's own
    this.decks = this._make(() => new Decks(game, this));
    if (this.devices && this.decks && 'decks' in this.devices) this.devices.decks = this.decks;
    this.standins = this._make(() => new Standins(game, this, { uniforms: this.devices && this.devices.U }));
    this._wireStandins();
    this.conduits = this._make(() => new Conduits(game, this));
    this.ufos = this._make(() => new UfoView(game, this));
    this.tethers = this._make(() => new Tethers(game, this));
    this.fx = this._make(() => new HollowFx(game, this));
    // (the conduits after the device manager: they read its signals and the deck culling it has just updated)
    this.parts = [this.devices, this.conduits, this.standins, this.ufos, this.tethers, this.fx].filter(Boolean);
    this._sheenT = 0; this._sheenLow = false;
    // each device tile's looks and seat frames as the server sent them (lk, g), until the device manager keeps them on its
    // own records (CLIENT 3.2): it rewrites a chunk's tile without them
    this._tiles = new Map();
    this._cf = { p: new THREE.Vector3(), yaw: 0 };
    this._sv = new THREE.Vector3();
    try {
      this._offChunk = game && game.on ? game.on('chunk', (c) => this._chunkTiles(c)) : null;
      if (game && game.world && game.world.chunks) for (const c of game.world.chunks.values()) this._chunkTiles(c);
    } catch (e) { this._fail('tiles', e); }
  }

  _make(fn) {
    try { return fn(); } catch (e) { this._fail('build', e); return null; }
  }

  _fail(where, e) {
    const k = where + ':' + (e && e.message);
    if (this._errs.has(k) || this._errs.size > 40) return;
    this._errs.add(k);
    console.warn('hollow ' + where + ':', e);
  }

  update(dt, camera) {
    // the hub's clock: a capsule's passenger is kicked 'dock' when her trip ends (_fxKicks)
    this._clock = (this._clock || 0) + (dt > 0 ? dt : 0);
    if (this._docks && this._docks.size) { try { this._docks.forEach(this._dockDue); } catch (e) { this._fail('dock', e); } }
    // (the device manager updates the deck culling at the start of its frame; without one, the hub does)
    if (!this.devices && this.decks) {
      try { this.decks.update(camera || (this.game.admin && this.game.admin.camOn ? this.game.admin.camera : this.game.camera)); } catch (e) { this._fail('decks', e); }
    }
    const parts = this.parts;
    for (let i = 0; i < parts.length; i++) {
      const p = parts[i];
      if (!p.update) continue;
      try { p.update(dt, camera); } catch (e) { this._fail('update ' + (p.constructor && p.constructor.name), e); }
    }
    try { this._surfaces(dt); } catch (e) { this._fail('surfaces', e); }
  }

  // the shared grade and the cheap level of every device surface, through bmat's steppers only (WP-10b: a whole change
  // spread over 20 frames, never a switch)
  _surfaces(dt) {
    const D = this.devices, U = D && D.U;
    if (!U) return;
    const low = typeof D.lodScale === 'number' && D.lodScale <= 0.61, fast = typeof D.lodScale === 'number' && D.lodScale >= 0.95;
    if (this._sheenLow ? fast : low) this._sheenT += dt > 0 ? dt : 0; else this._sheenT = 0;
    if (this._sheenT >= (this._sheenLow ? SHEEN_BACK : SHEEN_LOW)) { this._sheenLow = !this._sheenLow; this._sheenT = 0; }
    stepTone(U, TONE);
    stepSheen(U, this._sheenLow ? 0 : 1);
  }

  // ------------------------------------------------------------------------------------------- the decks (decks.js)
  // a person (her feet at x, y, z) on a deck the camera does not see - not drawn, not animated (entities.js)
  hides(x, y, z) {
    if (Array.isArray(x)) { z = x[2]; y = x[1]; x = x[0]; }
    try { return !!(this.decks && this.decks.hides(+x, +y, +z)); } catch (e) { this._fail('hides', e); return false; }
  }
  // the opposite: whether something at (x, y, z) is drawn (effects, ropes: fx.js, tether.js may ask)
  visibleAt(x, y, z) { return !this.hides(x, y, z); }
  // whether a deck's things are drawn (the camera's hive; -1 a thing of no planned hive: always)
  deckSeen(deck) { try { return !this.decks || this.decks.deckSeen(deck) !== false; } catch (e) { return true; } }
  // how many deck boundaries lie between the camera and a point (an effect's sound: -9 dB each)
  deckSteps(x, y, z) { try { return this.decks ? this.decks.deckSteps(+x, +y, +z) : 0; } catch (e) { return 0; } }
  // the plans of the v2 hives this browser knows (hive id -> clean plan: map.js's per-deck layer)
  get plans() { return this.decks ? this.decks.plans : new Map(); }
  // a captive riding a capsule in transit (her own model is hidden meanwhile: entities.js): one whose trip this browser was
  // told of (the conduits' hollow_capsule), or one held in a station that waits for her car (it came in while she rode)
  riding(nid) {
    try {
      if (this.conduits && this.conduits.riding(nid)) return true;
      const E = this.game && this.game.entities, e = E && E.map ? E.map.get(nid) : null, h = e && e.last ? e.last.hold : null;
      return !!(h && h.k === 'throatway' && this.awaited(this.devOf(h)));
    } catch (e) { return false; }
  }
  // whether a device waits for whoever has its place: a station whose car is gone with a passenger in it (the Throatway's
  // tile: dock 0, who 1). Nobody is in it to be seen, live or a stand-in
  awaited(dev) { const st = dev && dev.kind === 'throatway' ? dev.st : null; return !!st && st.who === 1 && st.dock === 0; }

  // ------------------------------------------------------------------------------------------- picking (CLIENT 3.12)
  // the anchor of the nearest built device whose body the ray meets within max metres ({pos, kind, dist}), or null - the
  // device manager's pick boxes (big, high or hanging devices open their panel from their body; the server checks the
  // distance from the anchor)
  pickDevice(ray, max = 7) {
    try { return this.devices && this.devices.pickDevice ? this.devices.pickDevice(ray, max) : null; } catch (e) { this._fail('pick', e); return null; }
  }

  onDeviceState(m) {
    try { if (m && okAt(m.pos)) this._keepTile(keyOf(m.pos), m.gone ? null : m.tile); } catch (e) { this._fail('tile', e); }
    try { if (this.devices && this.devices.onState) this.devices.onState(m); } catch (e) { this._fail('state', e); }
    try {
      const w = this.game.ui.find('hdev');
      if (w && w.obj && w.obj.onState) w.obj.onState(m);
    } catch (e) { this._fail('panel state', e); }
  }

  // game.js (the capsule key): the device at a cell as this browser knows it, or null (the DeviceVisuals' own map)
  deviceAt(x, y, z) {
    try { return this.devices && this.devices.devAt ? this.devices.devAt(x, y, z) : null; }
    catch (e) { this._fail('device at', e); return null; }
  }

  openPanel(m) {
    try {
      const w = this.game.ui.find('hdev');
      if (w && w.obj && w.obj.samePos && w.obj.samePos(m.pos)) w.obj.refresh(m);
      else this.game.openWin(devicePanel(this.game, m), { sticky: true, dim: false });
    } catch (e) { this._fail('panel', e); }
  }

  // the connection came back (game.js joins again): the server takes a device's actions only from the panel it last sent
  // this connection, so an open panel asks for itself again - its actions are offered anew (docs/hollow.md "The safety layer").
  // `reopen`: the server takes it from as far as a panel stays open (9 m, not the 7 m an opening needs) - or, farther, answers
  // hdev_close, and the panel closes (closePanel) rather than stay on screen taking clicks the server refuses
  rejoin() {
    try {
      const w = this.game.ui.find('hdev');
      if (w && w.obj && !w.obj.closed && Array.isArray(w.obj.pos)) this.game.link.send({ t: 'hdev_open', pos: w.obj.pos.slice(), reopen: true });
    } catch (e) { this._fail('rejoin', e); }
  }

  // hdev_close from the server: the panel of that device is no longer open there (too far, the device gone, a reopen
  // refused) - nothing in it would be taken, so it closes here too
  closePanel(m) {
    try {
      const w = this.game.ui.find('hdev');
      if (w && w.obj && !w.obj.closed && (!m || !m.pos || (w.obj.samePos && w.obj.samePos(m.pos)))) {
        if (w.obj._close) w.obj._close(); else this.game.ui.close(w);
      }
    } catch (e) { this._fail('panel close', e); }
  }

  onFx(m) {
    for (const p of this.parts) {
      if (!p.onFx) continue;
      try { p.onFx(m); } catch (e) { this._fail('fx', e); }
    }
    try { this._fxKicks(m); } catch (e) { this._fail('fx kick', e); }
  }

  onMsg(m) {
    // {t: 'hollow', kind: 'hives', list: [{id, name, x, z, visited, alive}]}: every hive on the map (sent on join and on any
    // change) - the map, the compass and the parts read game.hives
    if (m && m.kind === 'hives') {
      this.game.hives = Array.isArray(m.list) ? m.list : [];
      try { const w = this.game.ui.find('map'); if (w && w.obj && w.obj.refresh) w.obj.refresh(); } catch (e) { this._fail('hives', e); }
    }
    // a v2 hive's plan (integration 3.3): read by the decks first (the parts that draw from it read the clean plan), the
    // map drawn again (its per-deck layer); the levels, a bud's progress and the pending moves go to the parts below
    if (m && m.kind === 'plan') {
      try { if (this.decks) this.decks.onPlan(m); } catch (e) { this._fail('plan', e); }
      try { const w = this.game.ui && this.game.ui.find ? this.game.ui.find('map') : null; if (w && w.obj && w.obj.draw) w.obj.draw(); } catch (e) { this._fail('plan map', e); }
    }
    for (const p of this.parts) {
      if (!p.onMsg) continue;
      try { p.onMsg(m); } catch (e) { this._fail('msg', e); }
    }
  }

  // the harrow-ship's model for entities.js (an entity of type 'ufo'), built here so entities.js needs no import of it
  ufoModel(snap) {
    return this.ufos && this.ufos.makeModel ? this.ufos.makeModel(snap) : null;
  }

  // the manager v2 drives the crowd from its own frame (its hook: devices.standins = {device, hide, flush}); today's manager
  // has no such hook, and the crowd then looks at its devices itself in its own update
  _wireStandins() {
    const D = this.devices, S = this.standins;
    if (!D || !S || !('standins' in D)) return false;
    D.standins = S;
    S.managed = true;
    return true;
  }

  // ------------------------------------------------------------------------------------------- the people in devices
  // a device kind's KIND v2 entry (seats, pose, standin, lod, carried, slotFrame, hx, crown, service), when the device
  // manager offers it (devices.js kindDef), else null - the 14 v1 kinds' stand-ins have their own table (standins.js)
  kindDef(kind) {
    try { return typeof DV.kindDef === 'function' && typeof kind === 'string' ? DV.kindDef(kind) || null : null; } catch (e) { return null; }
  }
  // the device a hold is in (as the device manager knows it), or null
  devOf(hold) {
    const D = this.devices;
    if (!hold || !okAt(hold.at) || !D) return null;
    if (D.devAt) return D.devAt(Math.floor(hold.at[0]), Math.floor(hold.at[1]), Math.floor(hold.at[2]));
    return D.devs && D.devs.get ? D.devs.get(keyOf(hold.at)) || null : null;
  }
  // whether the crowd would draw this hold if her model were hidden: only a hold in a device the manager knows (its anchor,
  // `at`, a device record) and does not hide (the manager v2 hides a device past its far tier, on a hidden deck or under
  // the cutaway: the crowd draws nobody there) - the crowd draws a device's occupants. A woman slung behind an alien or
  // lifted in a beam has no device (no `at`): her own model draws her at any distance, as before the crowd
  crowdDraws(hold) {
    const S = this.standins;
    if (!S || S.disposed || !hold || !okAt(hold.at)) return false;
    const dev = this.devOf(hold);
    return !!dev && (typeof S.drawsAt !== 'function' || S.drawsAt(typeof dev.key === 'string' ? dev.key : keyOf(hold.at)));
  }
  // where a live occupant changes from her full model to the crowd (her kind's lod.crowd; CLIENT 3.4: 28, rows 20, ...)
  crowdRadius(hold) {
    const dev = this.devOf(hold);
    if (!dev) return CROWD_R;
    const S = this.standins;
    return S && S._spec ? S._spec(dev.kind).crowd : standinSpec(dev.kind, this.kindDef(dev.kind)).crowd;
  }
  // the device's per-slot extras for a hold (hold extras, CLIENT 4.5: filled by its kind's hx in its frame, reused), or null
  holdExtras(hold) {
    const dev = this.devOf(hold);
    const hx = dev && Array.isArray(dev.hx) ? dev.hx[Math.max(0, Math.min(15, +hold.s | 0))] : null;
    return hx && typeof hx === 'object' ? hx : null;
  }
  // a carried hold (the wheel, the boom, the floor, the docked car): its slot's place and yaw this frame, from the kind's
  // slotFrame, when the device is built - outPos (a Vector3 or [x, y, z]) and outRot.y (the yaw); false otherwise (the
  // snapshot's place, as today)
  carriedFrame(hold, outPos, outRot) {
    const dev = this.devOf(hold);
    if (!dev || !dev.vis) return false;
    const K = this.kindDef(dev.kind);
    if (!K || !K.carried || typeof K.slotFrame !== 'function') return false;
    const f = this._cf;
    f.yaw = NaN;
    try { K.slotFrame(this.devices, dev, Math.max(0, Math.min(15, +hold.s | 0)), f); } catch (e) { this._fail('slotFrame ' + dev.kind, e); return false; }
    const p = f.p;
    if (!p || !Number.isFinite(p.x) || !Number.isFinite(p.y) || !Number.isFinite(p.z) || !Number.isFinite(f.yaw)) return false;
    if (Array.isArray(outPos)) { outPos[0] = p.x; outPos[1] = p.y; outPos[2] = p.z; } else if (outPos && outPos.set) outPos.set(p.x, p.y, p.z);
    if (outRot) outRot.y = f.yaw;
    return true;
  }
  // the crown cables' sockets for a crowned hold: the kind's own (KIND.crown), or null (tether.js keeps the v1 ones)
  crownOf(hold) {
    const dev = this.devOf(hold);
    const K = dev ? this.kindDef(dev.kind) : null;
    return K && K.crown && typeof K.crown === 'object' ? K.crown : null;
  }
  // where and how an alien works at a device (CLIENT 7.1): the kind's service row for the job (else its `_`, else the tend
  // style at the device's middle) - [style, [x, y, z], prop, frame] - its point turned into the world by the device's frame,
  // then into the alien's own (out.fwd, out.up from her feet, out.side to her right, metres), with the style, the prop and
  // whether a row named the point (out.row: chores.js reaches for no other); null when the device is unknown. The point is
  // in the model's own frame, as the kind's pick boxes and beacons are - where the layout puts the model (tile.g.ax) -, or
  // with frame 'a' in the anchor cell's (its floor's centre, -z the way the device faces: a console beside the stand). The
  // table is the kind's `service`, or the one its layoutOf gives for this device's layout (devices.js)
  serviceTarget(tend, e, out) {
    if (!tend || typeof tend !== 'object' || !okAt(tend.at) || !e || !e.pos) return null;
    const dev = this.devOf(tend);
    if (!dev) return null;
    const K = this.kindDef(typeof tend.k === 'string' ? tend.k : dev.kind);
    const svc = dev.service && K === dev.K ? dev.service : K && K.service && typeof K.service === 'object' ? K.service : null;
    const row = svc ? (typeof tend.j === 'string' && Object.prototype.hasOwnProperty.call(svc, tend.j) ? svc[tend.j] : svc._) : null;
    const w = this._sv, o = out || {};
    if (Array.isArray(row) && Array.isArray(row[1]) && row[1].length >= 3 && row[1].every(Number.isFinite)) {
      const yaw = -(((+dev.f | 0) % 4) + 4) % 4 * Math.PI / 2, c = Math.cos(yaw), s = Math.sin(yaw), q = row[1];
      const own = row[3] !== 'a' && Number.isFinite(dev.ox) && Number.isFinite(dev.oy) && Number.isFinite(dev.oz);
      const ox = own ? dev.ox : dev.pos[0] + 0.5, oy = own ? dev.oy : dev.pos[1], oz = own ? dev.oz : dev.pos[2] + 0.5;
      w.set(ox + q[0] * c + q[2] * s, oy + q[1], oz - q[0] * s + q[2] * c);
      o.style = typeof row[0] === 'string' ? row[0] : 'tend';
      o.prop = typeof row[2] === 'string' ? row[2] : null;
      o.row = true;
    } else {
      if (dev.mid && Number.isFinite(dev.mid.x)) w.copy(dev.mid); else w.set(dev.pos[0] + 0.5, dev.pos[1] + 1, dev.pos[2] + 0.5);
      o.style = 'tend'; o.prop = null; o.row = false;
    }
    const ay = e.obj && Number.isFinite(e.obj.rotation.y) ? e.obj.rotation.y : 0;
    const dx = w.x - e.pos[0], dy = w.y - e.pos[1], dz = w.z - e.pos[2];
    o.fwd = -dx * Math.sin(ay) - dz * Math.cos(ay);           // (a model faces -z at yaw 0)
    o.side = dx * Math.cos(ay) - dz * Math.sin(ay);
    o.up = dy;
    return o;
  }

  // ------------------------------------------------------------------------------------------- kicks
  // poses.js's answers for entities.js, which imports nothing from hollow/ (so the Node harnesses that load it with the
  // top-level modules alone keep running): the kick names, how long a kick lasts, whether a hold lies
  get KICKS() { return KICKS; }
  get KICK_S() { return KICK_S; }
  holdLying(hold) { return holdLying(hold); }
  // a short imposed motion for a person (her id): entities.js puts it into her hold for KICK_S seconds (poses.js KICKS)
  kick(id, name) {
    if (!KICKS.includes(name)) return false;
    const E = this.game && this.game.entities;
    return !!(E && E.kick && E.kick(id, name));
  }
  // a kick for the occupants of the device at pos (one slot, or every slot when slot is null): the live ones and the
  // stand-ins alike
  kickAt(pos, slot, name) {
    if (!KICKS.includes(name) || !okAt(pos)) return 0;
    const key = keyOf(pos), E = this.game && this.game.entities;
    let n = 0;
    if (E && E.map) {
      for (const e of E.map.values()) {
        const h = e && e.last && e.last.hold;
        if (!h || !okAt(h.at) || keyOf(h.at) !== key) continue;
        if (slot !== null && slot !== undefined && (+h.s | 0) !== (slot | 0)) continue;
        if (E.kick && E.kick(e.id, name)) n++;
      }
    }
    if (this.standins) n += this.standins.kickAt(key, slot, name);
    return n;
  }
  _fxKicks(m) {
    if (!m || typeof m.kind !== 'string') return;
    if (Object.prototype.hasOwnProperty.call(FX_KICK, m.kind) && okAt(m.pos)) {
      const slot = m.kind === 'hollow_startle' && Number.isFinite(+m.slot) ? +m.slot : null;
      for (const p of DV.fxPlaces(m)) this.kickAt(p, slot, FX_KICK[m.kind]);
    } else if (m.kind === 'hollow_heart' && m.what === 'shock' && okAt(m.pos)) this.kickAt(m.pos, null, 'beat');
    else if (m.kind === 'hollow_capsule' && m.nid !== undefined && m.nid !== null) {
      // a capsule with her in it (integration 3.5: `launch`, `dock`): 'launch' as it leaves its station - a reroute re-sends
      // the trip with from: null (G-17) and launches nothing - and 'dock' when it arrives, dur seconds on (the conduits'
      // 4..25 s); one arrival a trip (its id), a reroute moving it. A trip whose length is not a number docks nobody.
      if (m.from !== null && m.from !== undefined) this.kick(m.nid, 'launch');
      const dur = typeof m.dur === 'number' ? m.dur : typeof m.dur === 'string' && m.dur.trim() ? Number(m.dur) : NaN;
      const trip = m.id !== undefined && m.id !== null ? 'id:' + String(m.id) : 'nid:' + String(m.nid);
      if (Number.isFinite(dur)) {
        const D = this._docks || (this._docks = new Map());
        if (!this._dockDue) this._dockDue = (v, k) => { if (this._clock >= v.at) { this._docks.delete(k); this.kick(v.nid, 'dock'); } };
        D.set(trip, { nid: m.nid, at: (this._clock || 0) + Math.min(TRIP_MAX, Math.max(TRIP_MIN, dur)) });
      } else if (this._docks) this._docks.delete(trip);
    }
    else if (m.kind === 'hollow_peal' && okAt(m.pos)) {
      // the hushed within hearing turn toward the bells (a Carillon call: her snapshot's `called`)
      const E = this.game && this.game.entities;
      if (!E || !E.map) return;
      for (const e of E.map.values()) {
        const s = e && e.last;
        if (!s || !s.called || !e.pos) continue;
        if (Math.hypot(e.pos[0] - m.pos[0], e.pos[1] - m.pos[1], e.pos[2] - m.pos[2]) <= HEAR_BELL && E.kick) E.kick(e.id, 'bell');
      }
    }
  }

  // ------------------------------------------------------------------------------------------- tile looks and seats
  _keepTile(key, t) {
    if (!t || typeof t !== 'object') { this._tiles.delete(key); return; }
    const v = Number.isFinite(Number(t.v)) ? Math.floor(Number(t.v)) : 0, was = this._tiles.get(key);
    if (was && was.v > v) return;
    const lk = Array.isArray(t.lk) ? t.lk.slice(0, 16) : null, g = t.g && typeof t.g === 'object' ? t.g : null;
    if (!lk && !g) { if (was) was.v = v; return; }
    this._tiles.set(key, { v, lk: lk || (was && was.lk) || null, g: g || (was && was.g) || null });
  }
  _chunkTiles(c) {
    if (!c || !c.tiles || !Number.isFinite(c.cx) || !Number.isFinite(c.cz)) return;
    for (const k in c.tiles) {
      const t = c.tiles[k];
      if (!t || t.type !== 'hdev' || (!t.lk && !t.g)) continue;
      const i = +k, y = i % H, col = (i - y) / H;
      this._keepTile((c.cx * 16 + (col >> 4)) + ',' + y + ',' + (c.cz * 16 + (col & 15)), t);
    }
  }
  tileLooks(key) { const t = this._tiles.get(key); return t ? t.lk : null; }
  tileGeom(key) { const t = this._tiles.get(key); return t ? t.g : null; }

  dispose() {
    for (const p of this.parts) {
      try { if (p.dispose) p.dispose(); } catch (e) { this._fail('dispose', e); }
    }
    this.parts = [];
    try { if (this.decks) this.decks.dispose(); } catch (e) { this._fail('dispose decks', e); }
    try { if (this._offChunk) this._offChunk(); } catch (e) { this._fail('dispose tiles', e); }
    this._tiles.clear();
    if (this._docks) this._docks.clear();
  }
}
