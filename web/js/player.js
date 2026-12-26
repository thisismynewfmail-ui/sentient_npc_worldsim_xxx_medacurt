// First-person player: movement, look, targeting, breaking and placing blocks, interaction,
// combat and the viewmodel (arm and held item).
import * as THREE from 'three';
import { moveEntity, collides, hasGround, inLiquid, onClimbable, beltUnder, W_HALF, STAND_H } from './physics.js';
import { T } from './shapes.js';
import { clamp, lerp, hexToRgb } from './util.js';
import { makeItemMesh } from './models.js';
import { WeaponViewmodel } from './weapons/viewmodel.js';
import { weaponSound, shotSoundKind } from './weapons/index.js';

const CROUCH_H = 1.5;
const EYE = 1.62, EYE_CROUCH = 1.27, EYE_CRAWL = 0.5;
const FACE_OFF = [[0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]];
const PLACE_REPEAT = 0.22;   // s between blocks while the use button is held
const ARM_TURN = [0.15, 0.25, 0];          // the way your arm points while it is still (viewmodel)
const PLACE_WAIT = 0.5;      // s a block waits for you to get out of its cell (a jump clears it in 0.17 s)
// blocks the server lets you place where you stand (sentient/sim/session.py place_block)
const NO_BODY_CHECK = new Set(['carpet', 'layer', 'torch', 'sign', 'painting', 'banner', 'door']);
const INTERACTIVE_SHAPES = new Set(['door', 'gate', 'floodgate', 'bed', 'chest', 'chair', 'pew', 'sofa', 'stool', 'bench', 'toilet', 'bathtub', 'sign', 'gravestone', 'painting']);
const HANDS_ON = new Set(['hollow_device', 'android']);
const INTERACTIVE_FURN = new Set(['seat', 'storage', 'wardrobe', 'bed', 'bookshelf', 'lectern', 'water_source', 'sink', 'toilet', 'bath', 'keg', 'terminal', 'vendor', 'register', 'training', 'grave', 'art', 'altar']);
// what in the hand leads someone on a chain: the NPC Collar, and the Hollow's tow tether - which works exactly like it
// (the server's COLLAR_KEYS)
const COLLAR_KEYS = new Set(['npc_collar', 'hollow_tether']);
const isCollar = (it) => !!it && COLLAR_KEYS.has(it.k);

export class Player {
  constructor(game) {
    this.game = game;
    this.pos = [0, 80, 0];
    this.vel = [0, 0, 0];
    this.yaw = 0; this.pitch = 0;
    this.onGround = false;
    this.crouch = false;
    this.sprint = false;
    this.height = STAND_H;
    this.eye = EYE;
    this.fallStart = null;
    this.fallReport = 0;
    this.bobPhase = 0;
    this.sendT = 0;
    this.breaking = null;
    this.target = null;
    this.targetEnt = null;
    this.swing = 0;
    this.cooldown = 0;
    this.sitting = null;
    this.sleeping = null;
    this.dead = false;
    this.noclip = false;
    this.fly = false;
    this.flying = false;          // creative mode: flying (a double-press of Space), colliding with the world
    this.ready = false;
    this.lastJump = 0;
    this.useCool = 0;
    this.placeQ = null;      // a block waiting for you to get out of its cell
    this.placing = false;    // the use button went down on a block placement and is still held
    this.placeRep = 0;
  }

  init(camera) {
    this.camera = camera;
    camera.rotation.order = 'YXZ';
    // viewmodel scene
    this.vmScene = new THREE.Scene();
    this.vmCam = new THREE.PerspectiveCamera(70, 1, 0.01, 10);
    this.vmScene.add(new THREE.AmbientLight(0xffffff, 0.75));
    const dl = new THREE.DirectionalLight(0xffffff, 0.6); dl.position.set(-1, 2, 1); this.vmScene.add(dl);
    this.vmRoot = new THREE.Group();
    this.vmScene.add(this.vmRoot);
    this.arm = new THREE.Group();
    this.armMesh = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.12, 0.55), new THREE.MeshLambertMaterial({ color: 0xd8b090 }));
    this.armMesh.position.set(0, 0, 0.1);
    this.sleeveMesh = new THREE.Mesh(new THREE.BoxGeometry(0.135, 0.135, 0.32), new THREE.MeshLambertMaterial({ color: 0x5a6a7a }));
    this.sleeveMesh.position.set(0, 0, 0.26);
    this.arm.add(this.armMesh, this.sleeveMesh);
    this.arm.position.set(0.32, -0.32, -0.42);
    this.arm.rotation.set(...ARM_TURN);
    this.vmRoot.add(this.arm);
    this.heldRoot = new THREE.Group();
    this.heldRoot.position.set(0.0, 0.06, -0.24);
    this.arm.add(this.heldRoot);
    this.heldKey = null;
    // the arsenal's weapons are held in both hands by their own viewmodel (weapons/viewmodel.js)
    this.wvm = new WeaponViewmodel(this.vmRoot, this.game.arsenal);
    this.wvm.onSound = (k) => weaponSound(this.game.audio, k, 0);
    this.camKick = 0;          // the shot's kick to the view (pitch, radians), easing back
    this.camKickYaw = 0;
    this.ads = false;
    // block highlight and cracks
    this.outline = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0x101010, transparent: true, opacity: 0.6 }));
    this.outline.visible = false;
    this.game.scene.add(this.outline);
    this.crackTex = [];
    for (let i = 1; i <= 4; i++) this.crackTex.push(this._crackTexture(i));
    this.crack = new THREE.Mesh(new THREE.BoxGeometry(1.004, 1.004, 1.004), new THREE.MeshBasicMaterial({ map: this.crackTex[0], transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 }));
    this.crack.visible = false;
    this.game.scene.add(this.crack);
  }

  _crackTexture(level) {
    const c = document.createElement('canvas'); c.width = c.height = 16;
    const g = c.getContext('2d');
    let s = level * 977;
    const r = () => ((s = (s * 16807) % 2147483647) / 2147483647);
    g.fillStyle = 'rgba(0,0,0,0.75)';
    for (let k = 0; k < level * 3; k++) { let x = Math.floor(r() * 16), y = Math.floor(r() * 16); for (let j = 0; j < 4 + level * 2; j++) { g.fillRect(x, y, 1, 1); x += Math.floor(r() * 3) - 1; y += Math.floor(r() * 3) - 1; } }
    const t = new THREE.CanvasTexture(c); t.magFilter = THREE.NearestFilter; return t;
  }

  setOutfitColor(outfit) {
    const top = outfit && (outfit.jacket || outfit.outer_top || outfit.inner_top);
    this.sleeveMesh.visible = !!top;
    if (top) this.sleeveMesh.material.color.setRGB(...hexToRgb(top.col || '#555').map((v) => v / 255));
  }

  setPos(p) { this.pos = [p[0], p[1], p[2]]; this.vel = [0, 0, 0]; this.fallStart = null; }

  // another browser has the controls (game.js _wheel): one looks on through your eyes, which go where they go there
  follow(m) { this.eyes = m && m.p ? m : null; }
  _follow(dt) {
    const m = this.eyes, k = 1 - Math.exp(-dt * 14);
    if (m && this.ready) {
      if (Math.hypot(m.p[0] - this.pos[0], m.p[1] - this.pos[1], m.p[2] - this.pos[2]) > 6) this.setPos(m.p);           // (a journey, the waypoint: there at once)
      else for (let i = 0; i < 3; i++) { const v = (m.p[i] - this.pos[i]) * k; this.pos[i] += v; this.vel[i] = dt > 0 ? v / dt : 0; }
      let turn = (m.yaw - this.yaw) % (Math.PI * 2);
      if (turn > Math.PI) turn -= Math.PI * 2; else if (turn < -Math.PI) turn += Math.PI * 2;
      this.yaw += turn * k; this.pitch += (m.pitch - this.pitch) * k;
      this.crouch = !!m.crouch;
    }
    this.eye = lerp(this.eye, this.crouch ? EYE_CROUCH : EYE, k);
    this._camera(dt);
    this._target(false);
  }

  // ------------------------------------------------------------------ per frame
  update(dt) {
    const g = this.game, input = g.input, world = g.world, set = g.settings.controls;
    const uiOpen = g.ui.isOpen();
    // look
    const [mx, my] = input.consumeMouse();
    this._lastLook = [mx, my];
    if (g.watching) { this._follow(dt); return; }
    if (input.locked && !uiOpen && !g.admin.active) {
      const sens = 0.0022 * (set.sensitivity || 1) * (this.zoomed ? 0.35 : 1);
      this.yaw -= mx * sens;
      this.pitch -= my * sens * (set.invert_y ? -1 : 1);
      this.pitch = clamp(this.pitch, -1.55, 1.55);
    }
    if (!this.ready) { this._camera(dt); return; }
    const playing = !uiOpen && !g.admin.active && !this.dead && !this.sleeping;
    // hotbar
    if (playing) {
      const wheel = input.consumeWheel();
      if (wheel) g.selectHotbar((g.inv.hotbar + wheel + 9) % 9);
      for (let i = 1; i <= 9; i++) if (input.wasPressed('hotbar' + i)) g.selectHotbar(i - 1);
    } else input.consumeWheel();
    // creative mode: a double-press of Space takes off and lands again; nobody flies out of creative mode
    if (this.flying && (!g.creative || this.dead || this.sleeping || this.sitting)) this.setFlying(false);
    if (playing && g.creative && !this.sitting && input.doublePressed('jump')) this.setFlying(!this.flying);
    if (this.sitting) {
      if (playing && (input.wasPressed('jump') || input.wasPressed('crouch') || input.isDown('forward'))) g.link.send({ t: 'stand' });
      this._camera(dt);
      this._target(playing);
      return;
    }
    if (this.sleeping) { this._camera(dt); return; }
    // ---- movement
    const f = [-Math.sin(this.yaw), -Math.cos(this.yaw)], r = [Math.cos(this.yaw), -Math.sin(this.yaw)];
    let mvx = 0, mvz = 0;
    if (playing) {
      if (input.isDown('forward')) { mvx += f[0]; mvz += f[1]; }
      if (input.isDown('back')) { mvx -= f[0]; mvz -= f[1]; }
      if (input.isDown('right')) { mvx += r[0]; mvz += r[1]; }
      if (input.isDown('left')) { mvx -= r[0]; mvz -= r[1]; }
    }
    const len = Math.hypot(mvx, mvz);
    if (len > 0) { mvx /= len; mvz /= len; }
    const hud = g.hud || {};
    const wantCrouch = playing && (set.toggle_crouch ? this._crouchToggle : input.isDown('crouch'));
    if (playing && set.toggle_crouch && input.wasPressed('crouch')) this._crouchToggle = !this._crouchToggle;
    // what your legs still do (life/anatomy.py, life/body.py legs): 1 all of it, 0 nothing - on your arms along the ground
    const legs = this.flying || this.fly || this.noclip || hud.gait === undefined ? 1 : clamp(hud.gait), crawl = legs < 0.06;
    this.crawl = crawl;
    // stand up only if there is room
    if (crawl) this.crouch = true;
    else if (!wantCrouch && this.crouch && collides(world, this.pos[0], this.pos[1], this.pos[2], W_HALF, STAND_H)) this.crouch = true;
    else this.crouch = wantCrouch;
    const wantSprint = playing && (set.toggle_sprint ? this._sprintToggle : input.isDown('sprint'));
    if (playing && set.toggle_sprint && input.wasPressed('sprint')) this._sprintToggle = !this._sprintToggle;
    this.sprint = wantSprint && !this.crouch && legs > 0.6 && len > 0 && (hud.stamina === undefined || hud.stamina > 0.05) && input.isDown('forward');
    const liquid = inLiquid(world, this.pos[0], this.pos[1] + 0.4, this.pos[2]);
    const eyeLiquid = inLiquid(world, this.pos[0], this.pos[1] + this.eye, this.pos[2]);
    g.underwater = !!eyeLiquid;
    let speed = crawl ? 0.55 : (this.crouch ? 1.5 : this.sprint ? 6.4 : 4.3) * (0.25 + 0.75 * legs);
    if (liquid) speed *= 0.55;
    // (a fence with hands has hold of you: sim/made.py.  Every wrench gets one of them off)
    if (this.gripT > 0) { this.gripT -= dt * (len > 0 ? 1.5 : 1); if (playing && input.wasPressed('jump')) { this.gripT -= 0.45; this.camKick = (this.camKick || 0) + 0.03; } speed *= 0.07; if (this.vel[1] > 0) this.vel[1] = 0; }
    if (hud.health !== undefined && hud.health < 0.3) speed *= 0.75;
    if (hud.bac > 0.08) { const sway = Math.sin(performance.now() / 700) * hud.bac * 3; mvx += r[0] * sway; mvz += r[1] * sway; }
    const h = this.crouch ? CROUCH_H : STAND_H;
    this.height = h;
    if (this.noclip || this.fly) {
      const vs = 12 * (this.sprint ? 2.5 : 1);
      const up = (playing && input.isDown('jump') ? 1 : 0) - (playing && input.isDown('crouch') ? 1 : 0);
      this.pos[0] += mvx * vs * dt; this.pos[2] += mvz * vs * dt; this.pos[1] += up * vs * dt;
      this.vel = [0, 0, 0];
      this.onGround = false;
    } else if (this.flying) {
      this._flyStep(dt, mvx, mvz, playing);
    } else if (world.loadedAt(Math.floor(this.pos[0]), Math.floor(this.pos[2])) && world.readyAround(this.pos[0], this.pos[2], 0)) {
      const accel = this.onGround ? 14 : liquid ? 5 : 3;
      const k = 1 - Math.exp(-accel * dt);
      this.vel[0] = lerp(this.vel[0], mvx * speed, k);
      this.vel[2] = lerp(this.vel[2], mvz * speed, k);
      const climb = onClimbable(world, this.pos[0], this.pos[1], this.pos[2]), haul = climb && world.reg && world.reg.blocks[climb] && world.reg.blocks[climb].kit === 'sinew_hoist';      // (a Sinew Hoist: whoever has hold of it is pulled)
      if (haul && Math.abs(this.vel[1]) > 3 && (this.haulT = (this.haulT || 0) - dt) <= 0) { this.haulT = 0.7; if (this.game.androids && this.game.androids.noise) this.game.androids.noise('winch', 0.3); }
      if (playing && input.isDown('jump')) {
        if (liquid) this.vel[1] = Math.min(this.vel[1] + 18 * dt, 3.2);
        else if (climb) this.vel[1] = haul ? 6.4 : 2.6;
        else if (this.onGround && legs > 0.3 && !(this.gripT > 0) && performance.now() - this.lastJump > 250) { this.vel[1] = 8.1; this.lastJump = performance.now(); }
      }
      if (climb && haul && !this.onGround) this._hauled(world, dt, mvx, mvz, len, input, playing);
      else if (climb && !this.onGround) {
        if (len > 0 && input.isDown('forward')) this.vel[1] = Math.max(this.vel[1], 2.6);
        else if (this.crouch) this.vel[1] = 0;
        else this.vel[1] = Math.max(this.vel[1], -1.8);
      }
      if (liquid) { this.vel[1] = Math.max(this.vel[1], -2.2); this.vel[1] *= Math.exp(-1.5 * dt); }
      let gmul = liquid ? 0.22 : climb ? 0 : 1;
      // sneaking keeps you from walking off edges
      let nx = this.vel[0], nz = this.vel[2];
      if (this.crouch && this.onGround && !liquid) {
        if (!hasGround(world, this.pos[0] + nx * dt * 1.5, this.pos[1], this.pos[2])) nx = 0;
        if (!hasGround(world, this.pos[0], this.pos[1], this.pos[2] + nz * dt * 1.5)) nz = 0;
      }
      // on the collar chain: past its length every step away drags the person on the other end - slower the harder
      // they pull back - and at the end of the slack the chain holds
      const lk = g.leashPull && g.leashPull(this.pos);
      if (lk) {
        const out = nx * lk.ux + nz * lk.uz;
        if (out > 0) { nx -= lk.ux * out * lk.k; nz -= lk.uz * out * lk.k; this.vel[0] = nx; this.vel[2] = nz; }
      }
      const belt = this.onGround ? beltUnder(world, this.pos) || (g.androids && g.androids.carry ? g.androids.carry(this.pos) : null) : null;      // (a conveyor carries whoever stands on it)
      if (belt) { nx += belt[0]; nz += belt[1]; }
      // sub-steps keep fast movement from tunnelling
      const steps = Math.max(1, Math.ceil(Math.hypot(nx, this.vel[1], nz) * dt / 0.3));
      let res = null;
      let vel = [nx, this.vel[1], nz];
      let pos = this.pos;
      for (let i = 0; i < steps; i++) {
        res = moveEntity(world, pos, vel, dt / steps, W_HALF, h, 0.6, !climb || !this.onGround ? true : true, gmul);
        pos = res.pos; vel = res.vel;
      }
      const wasGround = this.onGround;
      this.pos = res.pos;
      this.vel = res.vel;
      if (belt) { if (this.vel[0]) this.vel[0] -= belt[0]; if (this.vel[2]) this.vel[2] -= belt[1]; }
      this.onGround = res.onGround;
      // falling distance for damage
      if (!this.onGround && !liquid && !climb) {
        if (this.fallStart === null || this.pos[1] > this.fallStart) this.fallStart = Math.max(this.fallStart ?? this.pos[1], this.pos[1]);
      } else {
        if (this.fallStart !== null && this.onGround && !wasGround) {
          const fall = this.fallStart - this.pos[1];
          if (fall > 3.4) this.fallReport = fall;
          if (fall > 1.2) g.audio && g.audio.step(this._groundMat(), 1.4);
        }
        this.fallStart = null;
      }
      if (liquid || climb) this.fallStart = null;
      // footsteps
      if (this.onGround && len > 0) {
        this.bobPhase += dt * speed * 1.9;
        const stepNow = Math.floor(this.bobPhase / Math.PI);
        if (stepNow !== this._lastStep) { this._lastStep = stepNow; g.audio && g.audio.step(this._groundMat(), this.crouch ? 0.3 : this.sprint ? 1 : 0.7); }
      }
    }
    this.eye = lerp(this.eye, this.crawl ? EYE_CRAWL : this.crouch ? EYE_CROUCH : EYE, 1 - Math.exp(-dt * (this.crawl ? 7 : 14)));
    // zoom
    this.zoomed = playing && input.isDown('zoom');
    // ---- targeting and actions
    this._target(playing);
    this._actions(dt, playing);
    this._camera(dt);
    // ---- network
    this._moving = len > 0;
    this._submerged = !!eyeLiquid;
    this.sendT -= dt;
    if (this.sendT <= 0) this._sendInput();
  }

  // where you are, for the server (every 50 ms, and right before a block is placed: it checks the block against
  // your body where it is now, not where it was up to 50 ms ago)
  _sendInput() {
    this.sendT = 0.05;
    this.game.link.send({ t: 'input', p: this.pos.map((v) => Math.round(v * 1000) / 1000), yaw: Math.round(this.yaw * 1000) / 1000,
      pitch: Math.round(this.pitch * 1000) / 1000, crouch: this.crouch, sprint: this.sprint, ground: this.onGround, moving: !!this._moving,
      fall: this.fallReport || 0, submerged: !!this._submerged, noclip: this.noclip || this.fly || undefined,
      fly: this.flying || undefined });
    this.fallReport = 0;
  }

  _groundMat() {
    const w = this.game.world;
    const id = w.get(Math.floor(this.pos[0]), Math.floor(this.pos[1] - 0.05), Math.floor(this.pos[2]));
    const b = id > 0 ? this.game.reg.blocks[id] : null;
    return b ? b.mat : 'stone';
  }

  // creative mode: take off or land (a double-press of Space; leaving creative mode, sitting down, a respawn or a
  // journey's end land you too). A fall is counted from where a flight ends - and in creative mode it never hurts.
  setFlying(on) {
    on = !!on;
    if (on === this.flying) return;
    this.flying = on;
    this.fallStart = null;
    if (on) { this.vel[1] = Math.max(this.vel[1], 2.5); this.onGround = false; } else this.vel[1] = Math.min(this.vel[1], 0);
    const ui = this.game.ui;
    if (ui && ui.setFlying) ui.setFlying(on);              // (the creative badge: CREATIVE · FLYING)
  }

  // creative flight: Space rises, crouch sinks, sprint flies faster - colliding with the world as walking does; coming
  // down onto the ground lands (the flight ends there)
  // On a Sinew Hoist (sentient/sim/made.py): it pulls whoever has hold of it the way they are looking, or up for the jump key and down for crouching; and it
  // is not let go of over nothing - only where there is a floor to step off to
  _hauled(world, dt, mvx, mvz, len, input, playing) {
    const p = this.pos, up = playing && input.isDown('jump'), fwd = playing && len > 0; let off = false;
    if (fwd) { const n = Math.hypot(mvx, mvz) || 1, x = Math.floor(p[0] + (mvx / n) * 0.95), z = Math.floor(p[2] + (mvz / n) * 0.95), y = Math.floor(p[1] + 0.05), solid = (yy) => { const id = world.get(x, yy, z); return id > 0 && T.solid[id]; }; off = (x + 0.5 !== onClimbable.x || z + 0.5 !== onClimbable.z) && !solid(y + 1) && (solid(y - 1) || solid(y) && !solid(y + 2) || solid(y - 2)); }
    if (off) { this.vel[1] = up ? 6.4 : Math.max(0, Math.min(this.vel[1], 2.2)); if (world.get(Math.floor(p[0] + (mvx / (Math.hypot(mvx, mvz) || 1)) * 0.95), Math.floor(p[1] + 0.05), Math.floor(p[2] + (mvz / (Math.hypot(mvx, mvz) || 1)) * 0.95)) > 0) this.vel[1] = Math.max(this.vel[1], 2.4); return; }
    const k = 1 - Math.exp(-9 * dt); this.vel[0] += ((onClimbable.x - p[0]) * 5 - this.vel[0]) * k; this.vel[2] += ((onClimbable.z - p[2]) * 5 - this.vel[2]) * k;
    const want = up ? 6.4 : this.crouch ? -5.2 : fwd && input.isDown('forward') ? (this.pitch < -0.45 ? -5.2 : 6.4) : 0; this.vel[1] += (want - this.vel[1]) * (1 - Math.exp(-7 * dt));
  }
  _flyStep(dt, mvx, mvz, playing) {
    const g = this.game, input = g.input, world = g.world;
    this.crouch = false;                          // (crouch is "down" in the air, not sneaking)
    this.height = STAND_H;
    const fast = playing && input.isDown('sprint');
    const sp = fast ? 21.6 : 10.9;
    const up = (playing && input.isDown('jump') ? 1 : 0) - (playing && input.isDown('crouch') ? 1 : 0);
    const k = 1 - Math.exp(-9 * dt);
    this.vel[0] = lerp(this.vel[0], mvx * sp, k);
    this.vel[2] = lerp(this.vel[2], mvz * sp, k);
    this.vel[1] = lerp(this.vel[1], up * (fast ? 12 : 7.5), k);
    if (!world.loadedAt(Math.floor(this.pos[0]), Math.floor(this.pos[2]))) this.vel = [0, 0, 0];   // (wait for the land to load)
    const steps = Math.max(1, Math.ceil(Math.hypot(this.vel[0], this.vel[1], this.vel[2]) * dt / 0.3));
    let pos = this.pos, vel = [this.vel[0], this.vel[1], this.vel[2]], res = null, landed = false;
    for (let i = 0; i < steps; i++) {
      res = moveEntity(world, pos, vel, dt / steps, W_HALF, STAND_H, 0.6, false, 0);
      pos = res.pos; vel = res.vel;
      if (res.onGround) landed = true;
    }
    this.pos = res.pos;
    this.vel = res.vel;
    this.onGround = false;
    this.fallStart = null;
    if (landed && up <= 0) { this.setFlying(false); this.onGround = true; }
  }

  _target(playing) {
    const g = this.game;
    const origin = this.camera.position.clone();
    const dir = new THREE.Vector3(0, 0, -1).applyQuaternion(this.camera.quaternion);
    const reach = g.admin.active ? 60 : 5.5;
    const hit = g.world.raycast(origin, dir, reach);
    const ent = g.entities.pick(origin, dir, Math.min(hit ? hit.t : reach, 8));
    this.targetEnt = ent && (!hit || ent.t < hit.t) ? ent.e : null;
    this.target = this.targetEnt ? null : hit;
    this.ray = { origin, dir };
    // outline the targeted block - but not what one can use: that has the HUD's corner marks round it (game.js _targetText)
    this.marked = !!this.target && playing && this._interactive(this.target);
    if (this.target && playing && !this.marked) {
      const t = this.target;
      const boxes = g.world.shapeBoxes(t.x, t.y, t.z, t.id, t.meta);
      const pts = [];
      for (const b of boxes) {
        const x0 = t.x + b[0] - 0.002, y0 = t.y + b[1] - 0.002, z0 = t.z + b[2] - 0.002, x1 = t.x + b[3] + 0.002, y1 = t.y + b[4] + 0.002, z1 = t.z + b[5] + 0.002;
        const c = [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]];
        for (const [a, bb] of [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]]) pts.push(...c[a], ...c[bb]);
      }
      this.outline.geometry.dispose();
      this.outline.geometry = new THREE.BufferGeometry();
      this.outline.geometry.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
      this.outline.visible = true;
    } else this.outline.visible = false;
  }

  heldItem() { const s = this.game.inv.slots; return s ? s[this.game.inv.hotbar] : null; }

  _actions(dt, playing) {
    const g = this.game, input = g.input;
    this.cooldown = Math.max(0, this.cooldown - dt);
    this.useCool = Math.max(0, this.useCool - dt);
    this.swing = Math.max(0, this.swing - dt * 3.5);
    if (!playing) { this._stopBreak(); this.placeQ = null; this.placing = false; return; }
    const held = this.heldItem();
    const hd = held ? g.reg.items[held.k] : null;
    // ---- placing blocks: holding the use button keeps placing (one every PLACE_REPEAT s, like holding attack keeps
    // breaking), and a block whose cell your own body is still in waits a moment and goes down as soon as your feet
    // clear it - look down, jump, and it is under you
    if (!input.isDown('use')) this.placing = false;
    else if (this.placing && !input.wasPressed('use')) {
      this.placeRep -= dt;
      if (this.placeRep <= 0) {
        this.placeRep = PLACE_REPEAT;
        const t = this.target;
        // (only blocks that take up their cell repeat: a torch, sign or carpet held a moment too long must not put a
        // second one against the side of the first - in the cell you stand in)
        const full = hd && hd.block && T.solid[hd.block] && !NO_BODY_CHECK.has(T.shape[hd.block]);
        if (held && full && t && !this.targetEnt && (this.crouch || !this._interactive(t)) && !(g.hookOn && g.hookOn(t.x, t.y, t.z))) this._requestPlace(t, hd);
      }
    }
    this._flushPlace(dt);
    // ---- the arsenal (a weapon with its own spec): its own rules for firing, aiming, reloading and striking
    if (held && held.w && held.w.st) {
      if (this.wId !== held.w.id) { this.wId = held.w.id; this.drawn = true; }      // (taken in hand: it is out - H puts it away)
      const used = this._arsenalInput(dt, held, input);
      this._tellWeapon();
      if (used) return;
    } else {
      this.ads = false;
      if (this.wId) { this.wId = null; this._tellWeapon(); }
    }
    const weapon = hd && hd.weapon;
    const ranged = weapon && (weapon.skill === 'firearm' || weapon.skill === 'bow');
    // ---- the collar chain in hand: the attack button yanks it (instead of a punch or breaking a block)
    if (isCollar(held) && g.leash && input.wasPressed('attack')) {
      if (this.cooldown <= 0) {
        this.cooldown = 0.9;
        this.swing = 0.8;
        g.link.send({ t: 'collar_tug' });
        const c = g.chains && g.chains.get(g.leash.id);
        if (c && c.tug) c.tug();
        g.audio && g.audio.chain && g.audio.chain(1.0, true);
      }
      this._stopBreak();
      return;
    }
    if (isCollar(held) && g.leash && input.isDown('attack')) { this._stopBreak(); return; }
    // ---- attack / break
    if (input.isDown('attack')) {
      if (this.targetEnt && this.targetEnt.last.type !== 'item') {
        if (this.cooldown <= 0) {
          const e = this.targetEnt;
          this.swing = 1;
          this.cooldown = ranged ? 0.6 : 0.5;
          g.link.send({ t: 'attack', id: e.id, aim: [e.pos[0], e.pos[1] + 1.2, e.pos[2]] });
          g.audio && g.audio.swing(!!ranged);
        }
        this._stopBreak();
      } else if (ranged && this.cooldown <= 0 && input.wasPressed('attack')) {
        this.swing = 1; this.cooldown = 0.6;
        const o = this.ray.origin, d = this.ray.dir;
        g.link.send({ t: 'attack', id: null, aim: [o.x + d.x * 40, o.y + d.y * 40, o.z + d.z * 40] });
        g.audio && g.audio.swing(true);
      } else if (this.target) {
        this._breakStep(dt, held, hd);
      } else {
        this._stopBreak();
        if (input.wasPressed('attack')) this.swing = 1;
      }
    } else this._stopBreak();
    // ---- right mouse / E: context interaction
    const rmb = input.wasPressed('use') && input.keys.use && input.keys.use.includes('Mouse2');
    const pressedInteract = input.wasPressed('interact');
    const pressedUse = input.wasPressed('use');
    if ((pressedInteract || pressedUse) && this.useCool <= 0) {
      this.useCool = 0.18;
      const onlyInteract = pressedInteract && !pressedUse;
      if (this.targetEnt) {
        const e = this.targetEnt;
        if (e.last.type === 'npc' && pressedUse && !onlyInteract && isCollar(held)) {
          // the NPC Collar (or a tow tether): on them (and the chain in your hand), or off again
          if (Math.hypot(e.pos[0] - this.pos[0], e.pos[2] - this.pos[2]) < 3.6) g.link.send({ t: 'collar', id: e.id });
          else g.ui.notify('info', 'Get closer.');
          this.swing = 0.5;
          return;
        }
        if (e.last.type === 'npc' && e.t !== undefined ? true : e.last.type === 'npc') {
          if (Math.hypot(e.pos[0] - this.pos[0], e.pos[2] - this.pos[2]) < 5.5) g.link.send({ t: 'npc_interact', id: e.id });
        } else if (e.last.type === 'creature') {
          if (held && held.k === 'animal_feed') g.link.send({ t: 'use', id: e.id });
          else g.ui.creatureMenu(e);
        }
        this.swing = 0.6;
        return;
      }
      const t = this.target;
      const sneaking = this.crouch;
      if (t) {
        // the collar chain: right-click (or E) the block a chain is hooked to to take it back; with the chain in hand,
        // right-click a block to fix it to a hook there
        const hooked = g.hookOn && g.hookOn(t.x, t.y, t.z);
        if (hooked) { g.link.send({ t: 'collar_unhook', id: hooked }); this.swing = 0.4; return; }
        if (pressedUse && !onlyInteract && isCollar(held) && g.leash) {
          g.link.send({ t: 'collar_hook', x: t.x, y: t.y, z: t.z, face: t.face });
          this.swing = 0.5;
          return;
        }
      }
      if (t && sneaking && pressedUse && !onlyInteract && !(hd && hd.block)) {
        // crouch + use on a door: lock or unlock it (a locked door is a wall to anyone without the key)
        const tb = g.reg.blocks[t.id];
        if (tb && tb.shape === 'door') {
          g.link.send({ t: 'use_block', x: t.x, y: t.y, z: t.z, face: t.face, lock: true });
          this.swing = 0.4;
          return;
        }
      }
      // a head in your hands: set down where you point (into the machine you point at) - or, at nothing, its window
      if (!onlyInteract && g.androids && g.androids.useHeld(this, held, t)) { this.swing = 0.5; return; }
      if (t && (!sneaking || onlyInteract) && this._interactive(t)) {
        g.link.send({ t: 'use_block', x: t.x, y: t.y, z: t.z, face: t.face, hit: t.point, sneak: sneaking });
        this.swing = 0.5;
        return;
      }
      if (onlyInteract) return;
      if (held && hd && hd.block && t) {
        this._requestPlace(t, hd);
        this.placing = true;                  // held down, it goes on placing
        this.placeRep = PLACE_REPEAT;
        return;
      }
      if (held) {
        const m = { t: 'use', sneak: sneaking };
        if (t) Object.assign(m, { x: t.x, y: t.y, z: t.z, face: t.face });
        g.link.send(m);
        this.swing = 0.5;
      }
    }
    if (input.wasPressed('drop') && held) {
      const n = input.isDown('sprint') ? held.n : 1;
      g.link.send({ t: 'inv', op: 'drop', a: g.inv.hotbar, n });
      // it leaves the hand at once (drawn flying until the server's item takes over: entities.js predictDrop)
      if (g.entities && g.entities.predictDrop) g.entities.predictDrop(held, n);
    }
    if (input.wasPressed('holster')) {
      this.drawn = this.drawn === false;
      this.wTold = this.drawn ? 1 : 0;
      g.link.send({ t: 'weapon', drawn: this.drawn, ads: false });
      g.ui.notify('combat', this.drawn ? 'Weapon drawn' : 'Weapon holstered');
    }
    if (input.wasPressed('sit') && this.target && this._interactive(this.target)) g.link.send({ t: 'use_block', x: this.target.x, y: this.target.y, z: this.target.z });
  }

  // What people can see of the weapon in hand: out or put away, and sighted (they take a gun aimed at them for what it is:
  // sentient/ai/gunpoint.py).  Told only when it changes.
  _tellWeapon() {
    const k = (this.drawn !== false ? 1 : 0) | (this.ads ? 2 : 0);
    if (k === this.wTold) return;
    this.wTold = k;
    this.game.link.send({ t: 'weapon', drawn: !!(k & 1), ads: !!(k & 2) });
  }

  // The arsenal's controls (returns true when the frame's input is used up): left mouse fires (held down: automatic
  // weapons keep firing at their rate) or strikes; right mouse aims down the sights (E still talks and opens); R reloads
  // (the thoughts key otherwise); H holsters.  A shot is a ray (each of a shotgun's pellets its own) through the weapon's
  // spread cone from the eye: what it meets - which body part of whom, or the block - goes to the server.
  _arsenalInput(dt, held, input) {
    const g = this.game, w = held.w, st = w.st;
    const ranged = !!st.rng;
    const rmb = input.down.has('Mouse2');
    this.ads = ranged && rmb && !this.sprint;
    if (this.ads) this.drawn = true;
    // (with a gun in hand the right mouse button aims: it neither talks nor uses - E still does)
    if (ranged) input.pressed.delete('Mouse2');
    const now = performance.now() / 1000;
    const wantFire = st.auto ? input.isDown('attack') : input.wasPressed('attack');
    if (this.reloadUntil && now < this.reloadUntil) return false;
    if (!wantFire || this.cooldown > 0) return false;
    this._stopBreak();
    this.drawn = true;
    const e = this.targetEnt;
    if (ranged) {
      if ((held.ld || 0) <= 0) {
        // dry: the click, and a reload asked for
        weaponSound(g.audio, 'dry', 0);
        this.cooldown = 0.35;
        g.link.send({ t: 'reload', auto: true });
        return true;
      }
      held.ld = (held.ld || 0) - 1;            // (the server's count comes back: 'ammo')
      const res = this._fireRays(st);
      const msg = { t: 'attack', id: res.id, aim: res.aim, ads: this.ads };
      if (res.hits.length) { msg.part = res.hits[0][0]; msg.face = res.hits[0][1]; msg.u = res.hits[0][2]; msg.v = res.hits[0][3]; msg.hits = res.hits; }
      g.link.send(msg);
      this.cooldown = 1 / Math.max(0.2, st.rof || 1);
      // the kick, the flash, the casing, the report
      this.wvm.fire({ rec: st.rec, energy: st.skill === 'energy', beam: st.beam, casing: this._casingKind(w) });
      this.camKick += Math.min(0.08, (st.rec || 3) * 0.006) * (this.ads ? 0.6 : 1) * (this.crouch ? 0.75 : 1);
      this.camKickYaw += (Math.random() - 0.5) * (st.rec || 3) * 0.002;
      weaponSound(g.audio, shotSoundKind(w.a, st.dt, st.beam), 0);
      if (g.arsenal) g.arsenal.localShot(this, w, res);
      return true;
    }
    // melee: the swing (or the prod's jab), and the blow if someone is in reach
    const reach = (st.reach || 2.5) + 0.3;
    const inReach = e && e.last && e.last.type !== 'item' && Math.hypot(e.pos[0] - this.pos[0], e.pos[2] - this.pos[2]) <= reach + 0.4;
    this.cooldown = 1 / Math.max(0.3, st.spd || 1);
    if (w.a === 'shockstick') {
      const charged = (held.ld || 0) > 0;
      this.wvm.prod(inReach && charged);
      if (charged) weaponSound(g.audio, inReach ? 'shock_hit' : 'shock', 0); else weaponSound(g.audio, 'dry', 0);
    } else {
      this.wvm.swing();
      weaponSound(g.audio, w.a === 'whip' ? 'whip' : 'swing', 0);
    }
    if (inReach) {
      const part = this._partOnTarget(e, this.ray.origin, this.ray.dir);
      const msg = { t: 'attack', id: e.id, aim: [e.pos[0], e.pos[1] + 1.2, e.pos[2]] };
      if (part) Object.assign(msg, { part: part.part, face: part.face, u: part.u, v: part.v });
      g.link.send(msg);
    }
    return true;
  }

  _casingKind(w) {
    const a = w.a, st = w.st;
    if (st.skill === 'energy' || a === 'blunderbuss' || a === 'railgun' || a === 'projector') return null;
    if (a === 'revolver') return null;
    if (a === 'shotgun') return w.pt && w.pt.bar === 'twin' ? null : 'shell';
    if (w.f === 'oldworld' && a === 'pistol') return null;
    return 'brass';
  }

  // the rays of a shot through the spread cone: which entity, which of its parts (one entry per projectile that meets
  // them), or where in the world it ends
  _fireRays(st) {
    const g = this.game;
    const n = Math.max(1, st.pel || 1);
    const spr = (this.ads ? (st.ads || st.spr) : st.spr) * (this.crouch ? 0.8 : 1) * (Math.hypot(this.vel[0], this.vel[2]) > 1 ? 1.35 : 1);
    const o = this.camera.position.clone();
    const fwd = new THREE.Vector3(0, 0, -1).applyQuaternion(this.camera.quaternion);
    const right = new THREE.Vector3(1, 0, 0).applyQuaternion(this.camera.quaternion);
    const up = new THREE.Vector3(0, 1, 0).applyQuaternion(this.camera.quaternion);
    const range = Math.min(240, (st.rng || 40) * 1.8);
    const hits = [];
    let id = null, aim = null;
    const ends = [];
    for (let i = 0; i < n; i++) {
      const r = Math.sqrt(Math.random()) * Math.tan((spr * Math.PI / 180) * 0.5 * (n > 1 ? 1.0 : 0.65));
      const a = Math.random() * Math.PI * 2;
      const d = fwd.clone().addScaledVector(right, Math.cos(a) * r).addScaledVector(up, Math.sin(a) * r).normalize();
      const block = g.world.raycast(o, d, range, { skip: (id) => T.pane[id] });      // (window glass stops nobody's shot: weapons/index.js _panes)
      const ent = g.entities.pick(o, d, Math.min(block ? block.t : range, range));
      if (ent && (!block || ent.t < block.t) && ent.e.last && ent.e.last.type !== 'item') {
        const part = this._partOnTarget(ent.e, o, d);
        if (part || ent.e.last.type === 'creature') {
          if (id === null || id === ent.e.id) {
            id = ent.e.id;
            hits.push(part ? [part.part, part.face, part.u, part.v] : ['chest', 0, 0.5, 0.5]);
          }
          ends.push({ p: o.clone().addScaledVector(d, ent.t), flesh: true, dir: d });
          continue;
        }
      }
      const t = block ? block.t : range;
      ends.push({ p: o.clone().addScaledVector(d, t), block: !!block, dir: d });
    }
    const e0 = ends[0] ? ends[0].p : o.clone().addScaledVector(fwd, range);
    aim = [e0.x, e0.y, e0.z];
    return { id, hits, aim, ends };
  }

  // the body part of a person under a ray (their model measures it), or null
  _partOnTarget(e, o, d) {
    const m = e && e.model;
    if (!m || !m.partAt) return null;
    try { return m.partAt(o, d); } catch (err) { return null; }
  }

  // the cell a block would go into, aimed at t: against the face looked at (or into a replaceable block there)
  _requestPlace(t, hd) {
    const w = this.game.world;
    const off = FACE_OFF[t.face] || FACE_OFF[1];
    let x = t.x + off[0], y = t.y + off[1], z = t.z + off[2];
    const cur = w.get(t.x, t.y, t.z);
    if (cur > 0 && T.replaceable[cur]) { x = t.x; y = t.y; z = t.z; }
    const there = w.get(x, y, z);
    if (there < 0 || (there > 0 && !T.replaceable[there])) return;       // taken (or not loaded)
    this.placeQ = { x, y, z, face: t.face, hit: t.point, bid: hd.block, ttl: PLACE_WAIT };
    this._flushPlace(0);
  }

  // would a block in this cell be inside you? (the same test the server makes: solid blocks only)
  _inTheWay(q) {
    if (!T.solid[q.bid] || NO_BODY_CHECK.has(T.shape[q.bid])) return false;
    const p = this.pos, w = W_HALF, h = this.height;
    return p[0] + w > q.x && p[0] - w < q.x + 1 && p[2] + w > q.z && p[2] - w < q.z + 1 && p[1] < q.y + 1 && p[1] + h > q.y;
  }

  // send the waiting place request once nothing of you is in its cell; give up after PLACE_WAIT s
  _flushPlace(dt) {
    const q = this.placeQ;
    if (!q) return;
    q.ttl -= dt;
    const g = this.game, there = g.world.get(q.x, q.y, q.z);
    if (q.ttl < 0 || there < 0 || (there > 0 && !T.replaceable[there])) { this.placeQ = null; return; }   // too late, or filled meanwhile
    if (this._inTheWay(q)) return;
    this.placeQ = null;
    const held = this.heldItem(), hd = held ? g.reg.items[held.k] : null;
    if (!hd || hd.block !== q.bid) return;    // the hand changed while it waited: that block is no longer meant
    this._sendInput();                        // where you are now: the server tests the block against this
    g.link.send({ t: 'place', x: q.x, y: q.y, z: q.z, face: q.face, hit: q.hit, pos: this.pos.map((v) => Math.round(v * 1000) / 1000) });
    this._predictPlace(q);
    this.swing = 0.6;
    const b = g.reg.blocks[q.bid];
    g.audio && g.audio.place(b ? b.mat : 'stone');
  }

  // a plain block is drawn at once, so you land on it even if the server's word is a moment late (it confirms it,
  // or sends back what is really there); blocks that turn to face you or carry contents wait for the server
  _predictPlace(q) {
    const g = this.game, b = g.reg.blocks[q.bid];
    if (!b || b.station || b.container || b.furniture != null) return;
    // the server's own rules for the way they lie (session.place_block): a log along the face looked at, a slab in the
    // upper half when placed against the upper half of a side or under a ceiling
    let meta = 0;
    if (/^log_/.test(b.name)) meta = (q.face === 0 || q.face === 1) ? 0 : (q.face === 4 || q.face === 5) ? 1 : 2;
    else if (b.shape === 'slab') meta = ((q.hit && q.hit[1] - q.y > 0.5 && q.face !== 1) || q.face === 0) ? 1 : 0;
    else if (b.shape !== 'cube') return;
    for (const e of g.entities.map.values()) {
      // someone standing there: the server will say no (people's bodies get a margin)
      if (e.pos && e.last && e.last.type === 'npc' && Math.abs(e.pos[0] - (q.x + 0.5)) < 1 && Math.abs(e.pos[2] - (q.z + 0.5)) < 1 &&
        e.pos[1] - 0.2 < q.y + 1 && e.pos[1] + 1.9 > q.y) return;
    }
    g.world.set(q.x, q.y, q.z, q.bid, meta);
  }

  _interactive(t) {
    const b = this.game.reg.blocks[t.id];
    if (!b) return false;
    if (b.station || b.container || b.use) return true;            // (use: a furnishing of the kit, sentient/sim/kituse.py)
    if (INTERACTIVE_SHAPES.has(b.shape)) return true;
    if (b.furniture && INTERACTIVE_FURN.has(b.furniture)) return true;
    if (b.shape === 'crop' && (t.meta & 7) >= 7) return true;
    if (b.name === 'statue' || b.name === 'well' || b.name === 'fountain') return true;
    if (b.name === 'display_stand') return true;        // the NPC Display Stand: its settings panel (displaymenu.js)
    if (b.name === 'breeder') return true;              // the Breeder machine: its control panel (breedermenu.js)
    // a works' own machines, belts and red buttons (android/plant) - by name: their tag, "plant", is that of whatever grows as well
    if (String(b.name).startsWith('plant_')) return true;
    // a device of the Hollow: its panel (hollow/devpanel.js);  whatever androids are put into, whatever shape it has
    return !!b.tags && b.tags.some((k) => HANDS_ON.has(k));
  }

  _breakTime(b, hd) {
    if (!b || b.hardness < 0) return Infinity;
    if (b.hardness === 0) return 0.05;
    const tool = hd && hd.tool;
    let t = b.hardness * 1.5;
    if (b.tool) {
      if (tool && tool.kind === b.tool) t = t / ((tool.speed || 1) * (1.2 + (tool.tier || 0) * 0.55));
      else if (b.tool === 'pickaxe') t *= 3.3;
    } else if (tool) t /= 1.25;
    if (this.game.hud && this.game.hud.god) t *= 0.2;
    if (!this.onGround) t *= 2.5;
    return Math.max(0.05, t);
  }

  _breakStep(dt, held, hd) {
    const t = this.target;
    const key = t.x + ',' + t.y + ',' + t.z;
    const b = this.game.reg.blocks[t.id];
    if (!this.breaking || this.breaking.key !== key) this.breaking = { key, t: 0, need: this._breakTime(b, hd), x: t.x, y: t.y, z: t.z };
    this.breaking.t += dt;
    this.swing = Math.max(this.swing, 0.4 + Math.abs(Math.sin(this.breaking.t * 9)) * 0.6);
    if (Math.floor(this.breaking.t * 4) !== this._hitSound) { this._hitSound = Math.floor(this.breaking.t * 4); this.game.audio && this.game.audio.hit(b ? b.mat : 'stone'); }
    const frac = this.breaking.t / this.breaking.need;
    this.game.ui.breakProgress(frac);
    this.crack.visible = frac > 0.05;
    this.crack.position.set(t.x + 0.5, t.y + 0.5, t.z + 0.5);
    this.crack.material.map = this.crackTex[Math.min(3, Math.floor(frac * 4))];
    if (frac >= 1) {
      this.game.link.send({ t: 'dig', x: t.x, y: t.y, z: t.z });
      this.game.audio && this.game.audio.breakBlock(b ? b.mat : 'stone');
      this.game.world.set(t.x, t.y, t.z, 0, 0);      // predict; the server confirms or corrects
      this._stopBreak();
    }
  }

  _stopBreak() {
    if (this.breaking) { this.breaking = null; this.game.ui.breakProgress(0); }
    this.crack.visible = false;
  }

  _camera(dt) {
    const cam = this.camera;
    const set = this.game.settings.controls;
    let ex = this.pos[0], ey = this.pos[1] + this.eye, ez = this.pos[2];
    let yaw = this.yaw, pitch = this.pitch, roll = 0;
    if (this.sitting) { ey = this.pos[1] + 1.12; }
    if (this.sleeping) {
      const s = this.sleeping;
      ex = s.head[0] + 0.5; ey = s.head[1] + 0.75; ez = s.head[2] + 0.5;
      pitch = 1.2;
    }
    if (this.dead) { ey = this.pos[1] + 0.25; roll = 1.2; }
    // head bob
    if (set.head_bob !== false && this.onGround && !this.sitting && !this.sleeping) {
      const sp = Math.hypot(this.vel[0], this.vel[2]);
      const amt = clamp(sp / 6, 0, 1);
      ey += Math.sin(this.bobPhase * 2) * 0.045 * amt;
      roll += Math.sin(this.bobPhase) * 0.006 * amt;
    }
    // talking with somebody (panels.js NPCMenu): the eyes go to their face, which is framed above the window for as long as it is open
    let near = 0;
    if (this.focus && !this.sleeping && !this.dead) {
      const e = this.game.entities.map.get(this.focus), S = e && e.model && e.model.sight ? e.model.sight() : null;
      if (S) {
        const H = clamp(S.at.y - e.obj.position.y, 0.45, 2.4), dx = S.at.x - ex, dy = S.at.y - 0.46 * H - ey, dz = S.at.z - ez, d = Math.hypot(dx, dz), k = 1 - Math.exp(-dt * 7);
        if (d > 0.3) { this.yaw += (((Math.atan2(-dx, -dz) - this.yaw) % (2 * Math.PI)) + 3 * Math.PI) % (2 * Math.PI) * k - Math.PI * k; this.pitch += (clamp(Math.atan2(dy, d), -1.2, 1.2) - this.pitch) * k; yaw = this.yaw; pitch = this.pitch; near = 2 * Math.atan((0.84 * H) / Math.hypot(d, dy)) * 180 / Math.PI; }
      }
    }
    const hud = this.game.hud || {};
    if (hud.bac > 0.05) { roll += Math.sin(performance.now() / 900) * hud.bac * 0.6; pitch += Math.sin(performance.now() / 1300) * hud.bac * 0.3; }
    cam.position.set(ex, ey, ez);
    // a shot's kick to the view, easing back
    this.camKick = (this.camKick || 0) * Math.exp(-dt * 9);
    this.camKickYaw = (this.camKickYaw || 0) * Math.exp(-dt * 9);
    // a blow: the view knocked the way it went and coming back; a current shakes it for as long as it runs (weapons/impact.js)
    const jl = this.jolt, jo = jl && jl.step(dt) ? jl.o : null;
    if (jo) { pitch += jo[0]; yaw += jo[1]; roll += jo[2]; }
    cam.rotation.set(pitch + this.camKick, yaw + this.camKickYaw, roll, 'YXZ');
    if (jo || this._vmJolt) {
      this._vmJolt = !!jo;
      if (jo) { this.vmRoot.position.set(jo[1] * 0.5, jo[0] * 0.55, Math.abs(jo[0]) * 0.2); this.vmRoot.rotation.set(jo[0] * 0.5, jo[1] * 0.4, jo[2] * 0.8); } else { this.vmRoot.position.set(0, 0, 0); this.vmRoot.rotation.set(0, 0, 0); }
    }
    let fov = set.fov || 90;
    if (this.sprint) fov *= 1.08;
    if (this.zoomed) fov /= 3;
    // aiming down the sights: the sight's own zoom (a scope much more than iron sights)
    const hw = this.heldItem();
    const adsZoom = hw && hw.w && hw.w.st ? (hw.w.st.zoom || 1.25) : 1;
    if (this.wvm && this.wvm.adsF > 0.01) fov /= 1 + (adsZoom - 1) * this.wvm.adsF;
    if (near) fov = clamp(near, 14, fov);
    this.fovCur = lerp(this.fovCur || fov, fov, 1 - Math.exp(-dt * (near ? 6 : 10)));
    if (Math.abs(cam.fov - this.fovCur) > 0.01) { cam.fov = this.fovCur; cam.updateProjectionMatrix(); }
    // viewmodel
    const held = this.heldItem();
    const arsenal = !!(held && held.w && held.w.st);
    this.wvm.set(arsenal ? held : null);
    this.arm.visible = !arsenal;
    if (arsenal) {
      this.wvm.setColors(this.armMesh.material.color, this.sleeveMesh.material.color, this.sleeveMesh.visible);
      const ld = this._lastLook || [0, 0];
      this.wvm.update({ dt, moving: Math.hypot(this.vel[0], this.vel[2]) > 0.5 && this.onGround, sprint: this.sprint, crouch: this.crouch,
        ads: this.ads, drawn: this.drawn !== false, lookDX: ld[0], lookDY: ld[1], bobPhase: this.bobPhase, pitch: this.pitch });
    }
    const key = held && !arsenal ? held.k + (held.col || '') + (held.v || '') + (held.look ? held.look + (held.body || '') + (held.rig || '') : '') : null;
    if (key !== this.heldKey) {
      this.heldKey = key;
      if (this.heldOwn) { this.heldOwn.dispose(); this.heldOwn = null; }
      for (const ch of [...this.heldRoot.children]) { this.heldRoot.remove(ch); if (ch.userData.free) ch.userData.free(); else ch.traverse((o) => { if (o.geometry) o.geometry.dispose(); }); }
      const own = held && this.game.androids && this.game.androids.lookOf(held) ? this.game.androids.inHand(held) : null;      // (a head, a limb: the very one - android/held.js)
      if (own) { this.heldOwn = own; this.heldRoot.add(own.group); }
      else if (held) {
        const m = makeItemMesh(held, 0.22);
        this._inHand(m, held);
        this.heldRoot.add(m);
      }
    }
    const t = performance.now() / 1000;
    const moving = Math.hypot(this.vel[0], this.vel[2]) > 0.5 && this.onGround;
    const bx = moving ? Math.sin(this.bobPhase) * 0.02 : Math.sin(t * 1.3) * 0.004;
    const by = moving ? Math.abs(Math.cos(this.bobPhase)) * 0.02 : Math.sin(t * 1.7) * 0.004;
    const sw = this.swing;
    this.arm.position.set(0.3 + bx, -0.32 - by - (this.sprint ? 0.05 : 0), -0.42 + sw * 0.1);
    this.arm.rotation.set(ARM_TURN[0] - Math.sin(sw * Math.PI) * 0.9, ARM_TURN[1] + Math.sin(sw * Math.PI) * 0.3, Math.sin(sw * Math.PI) * 0.2);
    // (the F6 view: the arm drops away as the camera flies out of your eyes, and comes back up as it flies in)
    const adm = this.game.admin;
    const drop = adm && adm.armDrop ? adm.armDrop() : (adm && adm.active ? 1 : 0);
    if (drop > 0) { this.arm.position.y -= drop * 0.55; this.arm.rotation.x += drop * 0.6; }
    this.vmRoot.visible = !this.sleeping && !this.dead && drop < 0.999 && !this.sitting;
    const L = this.game.world.lightAt(this.pos[0], this.pos[1] + 1.2, this.pos[2]);
    const day = this.game.env ? this.game.env.daylight : 1, ga = this.game.androids;
    const sb = [Math.pow(L[0] / 15, 1.6) * (0.15 + day), Math.pow(L[1] / 15, 1.5)], lf = clamp(Math.max(...(ga && ga.glow ? ga.glow(this.pos[0], this.pos[1] + 1.2, this.pos[2], ...sb) : sb)), 0.08, 1.05);
    if (this.heldOwn && !arsenal) this.heldOwn.step(dt, lf); const thing = this.heldRoot.children[0]; if (thing && thing.userData.light) thing.userData.light(lf, lf > Math.pow(L[0] / 15, 1.6) * (0.15 + day) + 0.02 ? 0.7 : 0.1);
    this.vmScene.children[0].intensity = 0.25 + lf * 0.6;
    this.vmScene.children[1].intensity = lf * 0.6;
  }

  // how a thing is held: turned so that one sees what it is
  _inHand(m, held) {
    const d = this.game.reg.items[held.k], block = d && d.block && d.sprite && d.sprite.t === 'block';
    if (m.userData.light) { m.scale.setScalar(1.5); m.rotation.set(0.2, Math.PI + 0.62, 0); m.position.set(0.02, 0.1, -0.08); }      // (a machine somebody is put into)
    else if (m.userData.block) {
      // (a block: straight up and down in the view, whatever way the arm points - the arm's own turn taken out again -, its front
      // and a side toward you, and as it is held below your eyes one sees its top)
      m.scale.setScalar(0.9);
      m.quaternion.setFromEuler(new THREE.Euler(...ARM_TURN)).invert().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.PI + 0.72, 0)));
      m.position.set(0, 0.035, -0.04);
    }
    else if (block && m.userData.free) { m.scale.setScalar(0.95); m.rotation.set(0.22, Math.PI + 0.6, 0); m.position.set(0, 0.05, -0.05); }      // (a furnishing: its front toward you)
    else if (block) { m.scale.setScalar(0.75); m.rotation.set(0.3, 0.7, 0); m.position.set(0, 0.02, -0.04); }
    else { m.rotation.set(-0.1, -1.35, -0.55); m.position.set(0.0, 0.07, -0.06); }
  }

  renderViewmodel(renderer) {
    if (!this.vmRoot.visible) return;
    this.vmCam.aspect = this.camera.aspect;
    this.vmCam.fov = 70;
    this.vmCam.updateProjectionMatrix();
    renderer.autoClear = false;
    renderer.clearDepth();
    renderer.render(this.vmScene, this.vmCam);
    renderer.autoClear = true;
  }
}
