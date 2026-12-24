// The Breeder machine in the browser (sentient/sim/breeder.py on the server).  A player-only device: a dark alloy plate
// (the world mesher draws it, its textures in textures.js) with a sealed canister standing on it and a mechanical frame
// in the cell to its right.  The man stands inside the canister (the lid is open while it is empty and seats when he is
// put in); the woman stands in the frame, held by it - legs spread and bent, hips forward, leaning back so her crotch
// faces out - posed by the Display Stand's own pose pipeline (display_pose.js) through the snapshot's disp block, which
// the server fills with the frame's fixed pose (breeder_cfg.py FEMALE_POSE).  The accent light is the machine's colour;
// it breathes while the machine runs, brightens through the act and the birth.
//
// place(e, st, dt), called by entities.js for the woman (the man rides the normal path: he just stands), turns her on
// the server's clock, keeps her feet on the ground (no float - the frame holds her, it does not lift her) and tilts her
// at the hips; display_pose.js poses her.  Everything here is per-machine and in its own try/catch: an error never
// stops the frame.
import * as THREE from 'file:///home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d3-shelfward/web/lib/three.module.min.js';
import { clamp, angleDiff } from './util.mjs';
import * as DP from './display_pose.mjs';
import { WORLD_H as H } from './shapes.mjs';       // chunk height
import * as BP from './breeder_pose.mjs';

const BUILD_R = 64;            // a machine's visuals are built within this many metres of the camera ...
const FREE_R = 80;             // ... and freed after 3 s farther than this
const TAU = Math.PI * 2;
const PLATE_H = 3.0 / 16.0;    // the plate's top above its cell's floor (the man stands on it)
const LID_TRAVEL = 0.55;       // how far the canister lid lifts when it is open
const LID_SPEED = 1.6;         // lid travel per second (a smooth seat, never a snap)

const keyOf = (p) => Math.floor(p[0]) + ',' + Math.floor(p[1]) + ',' + Math.floor(p[2]);
const vOf = (t) => (t && Number.isFinite(Number(t.v)) ? Math.floor(Number(t.v)) : 0);
const wrapA = (a) => a - TAU * Math.floor((a + Math.PI) / TAU);
const ease = (x) => { const t = clamp(x); return t * t * (3 - 2 * t); };

// the machine's own frame: its facing as the server turns it (compass deg; the machine's forward is -z at face 0)
const faceVec = (deg) => { const a = Math.PI * deg / 180; return [-Math.sin(a), -Math.cos(a)]; };
const rightVec = (deg) => { const a = Math.PI * deg / 180; return [Math.cos(a), -Math.sin(a)]; };

export class BreederMachines {
  constructor(game) {
    this.game = game;
    const reg = game.reg && game.reg.blocks;
    this.blockId = reg ? reg.findIndex((b) => b && b.name === 'breeder') : -1;
    this.machines = new Map();         // 'x,y,z' -> the machine as this browser knows it (and its visuals, once built)
    this.tracked = new Set();          // entity ids posed by place(): put back as they were once out of the frame
    this.time = 0;
    this.disposed = false;
    this.group = new THREE.Group();
    this.group.name = 'breeder-machines';
    if (game.scene) game.scene.add(this.group);
    this._makeShared();
    this._onBlock = this._onBlock.bind(this);
    if (game.world && game.world.listeners) game.world.listeners.push(this._onBlock);
    this._offChunk = game.on ? game.on('chunk', (c) => this.onChunk(c)) : null;
    if (game.world && game.world.chunks) for (const c of game.world.chunks.values()) this.onChunk(c);    // (already in)
  }

  _makeShared() {
    const S = this.S = {};
    S.alloy = new THREE.MeshStandardMaterial({ color: 0x232b34, roughness: 0.55, metalness: 0.65 });
    S.dark = new THREE.MeshStandardMaterial({ color: 0x12171d, roughness: 0.7, metalness: 0.4 });
    S.glass = new THREE.MeshStandardMaterial({ color: 0x9fb8c8, roughness: 0.15, metalness: 0.1, transparent: true,
      opacity: 0.16, depthWrite: false, side: THREE.DoubleSide });
    S.ringGeo = new THREE.TorusGeometry(1, 0.035, 8, 40);
    S.ringGeo.rotateX(Math.PI / 2);
    S.tubeGeo = new THREE.CylinderGeometry(1, 1, 1, 28, 1, true);
    S.tubeGeo.translate(0, 0.5, 0);                       // its foot at the floor: scaled (r, h, r)
    S.capGeo = new THREE.CylinderGeometry(1, 1, 0.06, 28);
    S.postGeo = new THREE.BoxGeometry(0.09, 1, 0.09);     // scaled in y
    S.armGeo = new THREE.BoxGeometry(0.05, 0.05, 1);      // scaled in z (a clamp arm reaching to a leg)
    S.bandGeo = new THREE.TorusGeometry(1, 0.03, 8, 32);
    S.bandGeo.rotateX(Math.PI / 2);
  }

  // ---------------------------------------------------------------------------------------------- where machines are
  _track(pos) {
    const st = { key: keyOf(pos), pos: [Math.floor(pos[0]), Math.floor(pos[1]), Math.floor(pos[2])],
      cfg: Object.assign({}, BP.DEFAULTS), v: -1, male: null, female: null, phase: 'idle', cycles: 0, preg: 0,
      pain: 0, comfort: null, name: null, far: 0, miss: 0, gone: 0, ph: Math.random() * TAU, lid: 0, vis: null };
    this.machines.set(st.key, st);
    return st;
  }

  _fromTile(st, t) {
    st.cfg = BP.cleanCfg(t.cfg).cfg;
    st.v = vOf(t);
    st.male = t.male || null;
    st.female = t.female || null;
  }

  onChunk(c) {
    if (this.disposed || !c || !c.ids || this.blockId < 0) return;
    try {
      for (const k in c.tiles) {
        const t = c.tiles[k];
        if (!t || t.type !== 'breeder') continue;
        const i = +k;
        if (c.ids[i] !== this.blockId) continue;
        const y = i % H, col = (i - y) / H;
        const pos = [c.cx * 16 + (col >> 4), y, c.cz * 16 + (col & 15)];
        const st = this.machines.get(keyOf(pos)) || this._track(pos);
        if (st.v < 0 || vOf(t) >= st.v) this._fromTile(st, t);
        st.miss = st.gone = 0;
      }
    } catch (err) { this._fail('chunk', err); }
  }

  // a world edit: the machine placed (its tile came with it) - or anything else where a machine was
  _onBlock(x, y, z, id) {
    if (this.disposed || (id !== this.blockId && !this.machines.size)) return;
    try {
      const key = x + ',' + y + ',' + z;
      if (id === this.blockId) {
        const t = this.game.world.getTile(x, y, z);
        const st = this.machines.get(key) || this._track([x, y, z]);
        if (t && t.type === 'breeder' && (st.v < 0 || vOf(t) >= st.v)) this._fromTile(st, t);
        st.miss = st.gone = 0;
      } else if (this.machines.has(key)) this._remove(key);
    } catch (err) { this._fail('block', err); }
  }

  // breeder_state: the machine's settings, its occupants, its phase (or it is gone)
  onState(m) {
    if (this.disposed || !m || !Array.isArray(m.pos) || m.pos.length < 3) return;
    const pos = m.pos.map((v) => Math.floor(Number(v)));
    if (!pos.every(Number.isFinite)) return;
    const key = keyOf(pos);
    if (m.gone) { this._remove(key); return; }
    const st = this.machines.get(key) || this._track(pos);
    if (st.v >= 0 && vOf(m) < st.v) return;                   // (an older state, late: what we have is newer)
    this._fromTile(st, m);
    st.phase = typeof m.phase === 'string' ? m.phase : 'idle';
    st.cycles = Number(m.cycles) || 0;
    st.preg = Number.isFinite(m.preg) ? m.preg : 0;
    st.pain = Number.isFinite(m.pain) ? m.pain : 0;
    st.comfort = typeof m.comfort === 'string' ? m.comfort : null;
    st.miss = st.gone = 0;
    const w = this.game.ui && this.game.ui.find('breeder');
    if (w && w.obj && w.obj.samePos(pos)) { try { w.obj.onState(m); } catch (err) { this._fail('panel', err); } }
  }

  // the panel's live change: shown at once (the accent colour, the switch), until the server's echo comes
  preview(pos, patch) {
    const st = pos && this.machines.get(keyOf(pos));
    if (!st || !patch) return;
    st.cfg = BP.cleanCfg(patch, st.cfg).cfg;
  }

  machineAt(x, y, z) { return this.machines.get(x + ',' + y + ',' + z) || null; }

  _remove(key) {
    const st = this.machines.get(key);
    if (!st) return;
    this.machines.delete(key);
    this._freeVis(st);
    const w = this.game.ui && this.game.ui.find('breeder');
    if (w && w.obj && w.obj.samePos(st.pos)) { try { w.obj.onState({ pos: st.pos, gone: true }); } catch (err) { /* closed */ } }
  }

  // ---------------------------------------------------------------------------------------------- the held body
  // entities.js: the woman in the frame - turned on the server's clock, feet on the ground (no float), tilted at the
  // hips; display_pose.js poses her from the snapshot's disp block (the frame's fixed pose)
  place(e, st, dt) {
    const s = st && st.s, d = s && s.disp;
    if (!d || !Array.isArray(d.at) || d.at.length < 3) return;
    const at = d.at;
    const machine = this.machines.get(this._machineKeyOf(at)) || this._machineAtStand(at);
    const cfg = machine ? (machine.poseCfg || BP.FEMALE_POSE) : BP.FEMALE_POSE;
    // the turn on the server's clock (the frame never spins: w is 0, so this is simply her facing)
    let yaw = Number.isFinite(st.yaw) ? st.yaw : 0;
    const sn = e.snaps, last = sn && sn.length ? sn[sn.length - 1] : null;
    if (last && last.s && last.s.disp && this.game.entities && Number.isFinite(this.game.entities.rt)) yaw = DP.yawAt(last.s.yaw, last.s.disp.w, last.t, this.game.entities.rt);
    if (!Number.isFinite(e.dispYaw)) e.dispYaw = yaw;
    else e.dispYaw = wrapA(e.dispYaw + angleDiff(e.dispYaw, yaw) * Math.min(1, Math.max(0, dt) * 20));
    st.yaw = e.dispYaw;
    st.speed = 0;
    if (e.dispPh === undefined) e.dispPh = DP.idPhase(e.id);
    // her feet: the server pins her at the frame's spot - the cell centre plus 1.35 along the machine's right
    // (breeder.py _spot, FRAME offset) - and the snapshot's own pos IS that pin, so trust it; the frame cell centre
    // (1.0 out) is only the fallback for a snapshot that lost it
    const sp = Array.isArray(st.pos) && st.pos.length >= 3 && st.pos.every(Number.isFinite) ? st.pos : null;
    st.pos = sp ? [sp[0], sp[1], sp[2]] : [at[0] + 0.5, at[1] + 0.01, at[2] + 0.5];
    this.tracked.add(e.id);
    const m = e.model;
    if (!m || !m.group) return;                               // (a look still on its way)
    m.dispCfg = cfg;
    m.dispPreview = null;
    // the tilt: + reclines back (the model faces -z: a positive x rotation moves the top toward +z), about the hips
    const tilt = (m.dispCur ? DP.envelope(m.dispCur).tilt : clamp(cfg.tilt, -DP.TILT_MAX, DP.TILT_MAX)) * Math.PI / 180;
    const pv = (m.dims && Number.isFinite(m.dims.legLen) && m.dims.legLen) || 0.9;
    m.group.rotation.x = tilt;
    m.group.position.set(0, pv - pv * Math.cos(tilt), -pv * Math.sin(tilt));
  }

  // the woman's disp.at is her standing cell (the frame cell); find the machine that owns it
  _machineKeyOf(at) {
    for (const st of this.machines.values()) {
      if (st.female === undefined) continue;
      const f = this._frameCell(st);
      if (f[0] === Math.floor(at[0]) && f[1] === Math.floor(at[1]) && f[2] === Math.floor(at[2])) return st.key;
    }
    return null;
  }
  _machineAtStand(at) { return null; }

  // the frame's cell: one cell to the machine's right (the server's _stand_cell, same rounding)
  _frameCell(st) {
    const [x, y, z] = st.pos;
    const [rx, rz] = rightVec(st.cfg.face);
    return [x + Math.round(rx), y, z + Math.round(rz)];
  }

  // people who were held and no longer are (released, gone): their model put back as it was
  _untrack() {
    const ents = this.game.entities;
    for (const id of [...this.tracked]) {
      const e = ents && ents.map.get(id);
      if (e && e.last && e.last.disp) continue;
      this.tracked.delete(id);
      if (!e) continue;
      e.dispYaw = undefined;
      const m = e.model;
      if (m) {
        if (m.group) { m.group.rotation.x = 0; m.group.position.set(0, 0, 0); }
        m.dispCur = null; m.dispCfg = null; m.dispPreview = null;
      }
    }
  }

  // ---------------------------------------------------------------------------------------------- every frame
  update(dt) {
    if (this.disposed) return;
    const g = this.game;
    this.time += dt;
    try { this._untrack(); } catch (err) { this._fail('untrack', err); }
    const cam = g.admin && g.admin.camOn ? g.admin.camera : g.camera;     // (the overseer's while it is drawn)
    if (!cam) return;
    this._valT = (this._valT || 0) - dt;
    if (this._valT <= 0) { this._valT = 0.5; try { this._validate(); } catch (err) { this._fail('validate', err); } }
    for (const st of [...this.machines.values()]) {
      try { this._updateMachine(st, dt, cam); } catch (err) { this._fail('machine', err); }
    }
    try { const w = g.ui && g.ui.find('breeder'); if (w && w.obj && w.obj.tick) w.obj.tick(dt); } catch (err) { this._fail('panel', err); }
  }

  // every half second: machines whose block is gone are forgotten (a chunk not loaded only after a while)
  _validate() {
    const w = this.game.world, p = this.game.player;
    if (!w) return;
    for (const st of [...this.machines.values()]) {
      const [x, y, z] = st.pos;
      const id = w.get(x, y, z);
      if (id === -1) {
        st.miss += 0.5;
        const far = p && p.pos ? Math.hypot(x - p.pos[0], z - p.pos[2]) > 200 : false;
        if (st.miss > 30 || far) this._remove(st.key);
        continue;
      }
      st.miss = 0;
      if (id !== this.blockId) { st.gone += 0.5; if (st.gone > 1.5) this._remove(st.key); continue; }
      st.gone = 0;
    }
  }

  _updateMachine(st, dt, cam) {
    const [x, y, z] = st.pos;
    const dist = Math.hypot(x + 0.5 - cam.position.x, y + 1.0 - cam.position.y, z + 0.5 - cam.position.z);
    if (dist > FREE_R) { st.far += dt; if (st.far > 3 && st.vis) this._freeVis(st); } else st.far = 0;
    if (!st.vis) {
      if (dist > BUILD_R || this.game.world.get(x, y, z) !== this.blockId) return;
      this._buildVis(st);
    }
    const v = st.vis;
    if (!v) return;
    v.grp.visible = dist <= BUILD_R + 16;
    if (!v.grp.visible) return;
    // the lid: open while the canister is empty, seated when the man is in (a smooth travel, never a snap)
    const want = st.male ? 1 : 0;
    const step = Math.min(Math.abs(want - st.lid), LID_SPEED * dt);
    if (step > 0) st.lid += (want > st.lid ? step : -step);
    v.lid.position.y = v.lidY + LID_TRAVEL * (1 - ease(st.lid));
    v.glass.visible = st.lid > 0.02;                          // (the tube is the seal: it is only there when shut)
    // the accent: the machine's colour, breathing while it runs, brightening through the act and the birth
    st.ph += TAU * dt * (st.phase === 'idle' ? 0.25 : 1.1);
    const run = st.cfg.running && st.male && st.female;
    const hot = st.phase === 'impregnate' || st.phase === 'birth';
    const pulse = run ? 0.55 + 0.45 * (0.5 + 0.5 * Math.sin(st.ph)) : 0.28;
    const glow = (hot ? Math.min(1, pulse + 0.35) : pulse) * (run ? 1 : 0.55);
    for (const mat of v.accents) { mat.emissiveIntensity = glow * 2.2; }
    for (const mat of v.frameAccents) { mat.emissiveIntensity = (st.phase === 'birth' ? Math.min(1, glow + 0.3) : glow * 0.8) * 2.2; }
  }

  // ---------------------------------------------------------------------------------------------- the visuals
  _buildVis(st) {
    const [x, y, z] = st.pos;
    const face = st.cfg.face;
    this._faceNow = face;                                   // (the frame cell is worked out from it, below)
    const grp = new THREE.Group();
    grp.position.set(x + 0.5, y, z + 0.5);
    grp.rotation.y = -Math.PI * face / 180;                   // the machine's own frame: forward is -z at face 0
    this.group.add(grp);
    const accent = new THREE.MeshStandardMaterial({ color: 0x101418, roughness: 0.4, metalness: 0.3,
      emissive: new THREE.Color(st.cfg.color), emissiveIntensity: 0.6 });
    const frameAccent = new THREE.MeshStandardMaterial({ color: 0x101418, roughness: 0.4, metalness: 0.3,
      emissive: new THREE.Color(st.cfg.color), emissiveIntensity: 0.5 });
    st.accentMat = accent; st.frameAccentMat = frameAccent;
    st.colorKey = st.cfg.color;
    // the canister on the plate: base ring, the tube (only when shut), the lid (lifts when open)
    const base = new THREE.Mesh(this.S.ringGeo, this.S.alloy);
    base.scale.set(0.44, 1, 0.44); base.position.y = PLATE_H + 0.02; grp.add(base);
    const ring = new THREE.Mesh(this.S.ringGeo, accent);
    ring.scale.set(0.40, 1, 0.40); ring.position.y = PLATE_H + 0.05; grp.add(ring);
    const glass = new THREE.Mesh(this.S.tubeGeo, this.S.glass);
    glass.scale.set(0.40, 1.95, 0.40); glass.position.y = PLATE_H + 0.06; grp.add(glass);
    const lid = new THREE.Mesh(this.S.capGeo, this.S.alloy);
    lid.scale.set(0.46, 1, 0.46); const lidY = PLATE_H + 2.01; lid.position.y = lidY; grp.add(lid);
    const lidRing = new THREE.Mesh(this.S.ringGeo, accent);
    lidRing.scale.set(0.42, 1, 0.42); lidRing.position.y = 0.04; lid.add(lidRing);
    // the frame in the cell to the right: base ring, two posts, a crossbar, clamp arms at her legs, a hip band
    const f = new THREE.Group();
    const fc = this._frameCellLocal();                        // the frame cell, in the machine's own frame (x = right at face 0)
    f.position.set(fc[0], 0, fc[1]); grp.add(f);
    const fring = new THREE.Mesh(this.S.ringGeo, this.S.alloy);
    fring.scale.set(0.46, 1, 0.46); fring.position.y = 0.02; f.add(fring);
    const fring2 = new THREE.Mesh(this.S.ringGeo, frameAccent);
    fring2.scale.set(0.42, 1, 0.42); fring2.position.y = 0.05; f.add(fring2);
    for (const side of [-1, 1]) {
      const post = new THREE.Mesh(this.S.postGeo, this.S.alloy);
      post.scale.set(1, 1.95, 1); post.position.set(side * 0.34, 0.975, 0); f.add(post);
      for (const hy of [0.42, 0.95]) {                       // clamp arms reaching inward toward her legs
        const arm = new THREE.Mesh(this.S.armGeo, frameAccent);
        arm.scale.set(0.34, 1, 1); arm.position.set(side * 0.17, hy, 0); f.add(arm);
      }
    }
    const bar = new THREE.Mesh(this.S.armGeo, this.S.alloy);
    bar.scale.set(7.6, 1, 1); bar.rotation.y = Math.PI / 2; bar.position.set(0, 1.95, 0); f.add(bar);
    const band = new THREE.Mesh(this.S.bandGeo, frameAccent);
    band.scale.set(0.30, 1, 0.30); band.position.y = 1.05; f.add(band);
    st.vis = { grp, lid, lidY, glass, accents: [accent], frameAccents: [frameAccent] };
    this._updateMachineColors(st);
  }

  // the frame cell in the machine's own frame (the group is already turned to the facing, so this is the server's
  // right-offset UNROTATED back into local space: 1.35 * (cos 2*face, -sin 2*face)).  The frame stands exactly where
  // the server pins the woman (breeder.py _spot with the FRAME offset)
  _frameCellLocal() {
    const a = 2 * Math.PI * this._faceNow / 180;
    return [1.35 * Math.cos(a), -1.35 * Math.sin(a)];
  }

  // the accent materials follow the machine's colour (the panel changes it live)
  _updateMachineColors(st) {
    if (!st.vis || !st.accentMat) return;
    if (st.colorKey !== st.cfg.color) {
      st.colorKey = st.cfg.color;
      st.accentMat.emissive.set(st.cfg.color);
      st.frameAccentMat.emissive.set(st.cfg.color);
    }
  }

  _freeVis(st) {
    const v = st.vis;
    st.vis = null;
    if (!v) return;
    this.group.remove(v.grp);
    v.grp.traverse((o) => { if (o.material && o.material !== this.S.alloy && o.material !== this.S.dark &&
      o.material !== this.S.glass) o.material.dispose(); });
  }

  _fail(what, err) {
    if (!this._errs) this._errs = new Map();
    const n = (this._errs.get(what) || 0) + 1;
    this._errs.set(what, n);
    if (n <= 3 || n % 100 === 0) console.error('breeder ' + what + ':', err);
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    for (const st of this.machines.values()) this._freeVis(st);
    this.machines.clear();
    this.tracked.clear();
    for (const k in this.S) { const s = this.S[k]; if (s && s.dispose) { try { s.dispose(); } catch (e) { /* shared */ } } }
    for (const k in this.S) { const s = this.S[k]; if (s && s.isMaterial) { try { s.dispose(); } catch (e) { /* shared */ } } }
    if (this.group.parent) this.group.parent.remove(this.group);
    if (this._offChunk) { try { this._offChunk(); } catch (e) { /* gone */ } }
    if (this.game.world && this.game.world.listeners) {
      const i = this.game.world.listeners.indexOf(this._onBlock);
      if (i >= 0) this.game.world.listeners.splice(i, 1);
    }
  }
}
