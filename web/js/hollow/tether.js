// Tow tethers, feed tubes, crown cables and memory filaments (docs/hollow.md): every rope the Hollow hang on people,
// simulated on the chain physics (chain.js) and drawn after everyone has been posed, so each one follows the joints it
// is fixed to this very frame.
//
//  * the tow tether (snapshot lead = [holder, length, sling]): a cord of ribbed sinew vertebrae with a faint green line
//    down it, from a hooked grip in the holder's right hand to the clamp at her throat; it knocks and clacks as it swings
//    and snaps taut (its own sound); slung (sling 1) the cord stiffens and a pale grav-field holds her;
//  * feed tubes (hold.k 'frame'): two glistening tubes from the Lumen Gland to her inner forearms, swaying as she
//    struggles, dark red pulses running down one and back up the other (as fast as the frame draws: its tile's flow);
//  * crown cables (crown set, and a socket for her device): from the crown to the socket her device's kind declares
//    (KIND.crown through the hub: a point in the device's frame, the axis along which it follows her - her stall, her
//    bench, her place on an axle - and how many cables), else the v1 sockets (hold.k 'loom': two to the desk's socket,
//    'wheel': one up to the axle); a green pulse running along them when the crown commands or punishes;
//  * memory filaments (hold.k 'memory'): ten fine glass contact filaments from the halo, resting on her hair (audit D4:
//    never a needle, nothing in her head).
//
// Each rope lives in this module's own map (person id + kind; game.js's collar chains are never drawn twice: a person
// with a collar is theirs), is hidden while the crowd draws her (entities.js's e._crowd: her model hidden far off), is
// updated in its own try/catch and is freed when its snapshot field is gone or it has been
// out of range for a few seconds; past half its range it is simulated only every third frame.
import * as THREE from 'three';
import { Chain } from '../chain.js';
import { clamp } from '../util.js';
import { hazeU, hazed, camOf, columnUniforms, columnMats, TAU, ease } from './fx.js';

const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
const RANGE = { lead: 48, feed: 40, crown: 40, filaments: 24 };
// the v1 crown sockets (a kind's own KIND.crown wins): `at` in the device's frame (metres from the anchor cell's floor
// centre, +x its right, -z its facing), `follow` the local axis along which the socket follows her crown, `n` cables
// (side by side, `spread` apart), `slack` the rope's length for its span, `solids` whether the cables lie over her body
const CROWN_V1 = {
  loom: Object.freeze({ at: [0, 0.95, -1.0], follow: null, n: 2, spread: 0.05, slack: 1.2, solids: true }),
  wheel: Object.freeze({ at: [0, 0.5, 0], follow: 'x', n: 1, spread: 0, slack: 1.08, solids: false }),
};
const FREE_S = 3;
const num = (v, d = 0) => (Number.isFinite(v) ? v : d);

// the frame's light on the ropes: lit like the people (the sun's direction, the day), shaded by hand in the shaders
const TUBE_VERT = /* glsl */`
out vec3 vN;
out vec3 vW;
out vec2 vUv;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vW = w.xyz;
  vN = normalize(mat3(modelMatrix) * normal);
  vUv = uv;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
// a glistening feed tube: a dark wall, blood in it, boluses running along it (uv.y: 0 at the rope's first end)
const FEED_FRAG = /* glsl */`
precision highp float;
uniform float uTime, uFlow, uLight, uHzHaze;
uniform vec3 uSunDir, uHzColor;
in vec3 vN;
in vec3 vW;
in vec2 vUv;
out vec4 fragColor;
void main() {
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW);
  float ph = fract(vUv.y * 2.6 - uTime * 0.55);
  float bolus = smoothstep(0.0, 0.22, ph) * smoothstep(0.75, 0.35, ph);
  vec3 wall = vec3(0.16, 0.06, 0.07);
  vec3 blood = vec3(0.46, 0.02, 0.05);
  vec3 col = mix(wall, blood, clamp(0.2 * uFlow + bolus * 0.8 * uFlow, 0.0, 1.0));
  float diff = 0.4 + 0.6 * max(0.0, dot(N, uSunDir));
  vec3 H = normalize(uSunDir + V);
  float wet = pow(max(0.0, dot(N, H)), 40.0) * 0.7 + pow(1.0 - abs(dot(N, V)), 3.0) * 0.18;
  col = col * diff * uLight + vec3(0.9, 0.85, 0.85) * wet * (0.35 + 0.65 * uLight);
  float hz = (1.0 - exp(-length(vW - cameraPosition) * uHzHaze)) * 0.88;
  fragColor = vec4(mix(col, uHzColor, hz), 1.0);
}`;
// a crown cable: black, a fine green line along it, a pulse of light running from the crown (uv.y 1) to the socket
const CABLE_FRAG = /* glsl */`
precision highp float;
uniform float uTime, uGlow, uPulse, uLight, uHzHaze;
uniform vec3 uSunDir, uHzColor;
in vec3 vN;
in vec3 vW;
in vec2 vUv;
out vec4 fragColor;
void main() {
  vec3 N = normalize(vN), V = normalize(cameraPosition - vW);
  float diff = 0.35 + 0.65 * max(0.0, dot(N, uSunDir));
  vec3 H = normalize(uSunDir + V);
  vec3 col = vec3(0.05, 0.055, 0.06) * diff * uLight + vec3(0.5) * pow(max(0.0, dot(N, H)), 30.0) * uLight;
  float line = smoothstep(0.09, 0.0, abs(vUv.x - 0.5));
  float run = exp(-pow((fract(vUv.y + uTime * 0.7) - 0.5) * 6.0, 2.0));
  vec3 glow = vec3(0.36, 1.0, 0.54) * (line * (0.25 + 0.4 * uGlow) + (0.4 * line + 0.25) * run * uPulse);
  float hz = (1.0 - exp(-length(vW - cameraPosition) * uHzHaze)) * 0.88;
  fragColor = vec4(mix(col, uHzColor, hz) + glow * (1.0 - hz), 1.0);
}`;

// a vertebra of the tow tether's cord: a ribbed bead one unit long (stretched to each segment by the chain)
function vertebra() {
  const P = [[0.011, -0.5], [0.021, -0.44], [0.031, -0.3], [0.024, -0.16], [0.03, -0.06], [0.036, 0], [0.03, 0.06], [0.024, 0.16], [0.031, 0.3], [0.021, 0.44], [0.011, 0.5]];
  return new THREE.LatheGeometry(P.map(([r, y]) => new THREE.Vector2(r, y)), 7);
}
// the dark sinew, glossy, with a faint green line down one side (its uv.x), in the land's haze
function sinewMaterial(U, glow) {
  const m = hazed(new THREE.MeshPhongMaterial({ color: 0x241d21, specular: 0x6a5a62, shininess: 46 }), U);
  const base = m.onBeforeCompile;
  m.defines = { USE_UV: '' };
  m.onBeforeCompile = (sh) => {
    base(sh);
    sh.uniforms.uLineGlow = glow;
    sh.fragmentShader = 'uniform float uLineGlow;\n' + sh.fragmentShader.replace('#include <emissivemap_fragment>',
      '#include <emissivemap_fragment>\n\ttotalEmissiveRadiance += vec3(0.36, 1.0, 0.54) * smoothstep(0.12, 0.0, abs(fract(vUv.x * 2.0) - 0.5)) * uLineGlow;');
  };
  m.customProgramCacheKey = () => 'hollow-sinew-1';
  return m;
}

export class Tethers {
  constructor(game, hub) {
    this.game = game;
    this.hub = hub;
    this.items = new Map();          // 'id:kind' -> a rope (or ropes) and what it is drawn with
    this.S = null;
    this.time = 0;
    this._errs = new Map();
    this.disposed = false;
    this.group = new THREE.Group();
    this.group.name = 'hollow-tethers';
    if (game && game.scene) game.scene.add(this.group);
    this._v = Array.from({ length: 8 }, () => new THREE.Vector3());
  }

  _shared() {
    if (this.S) return this.S;
    const U = hazeU(this.game);
    const S = this.S = { U };
    S.lineGlow = { value: 0.5 };
    S.sinewGeo = vertebra();
    S.sinewMat = sinewMaterial(U, S.lineGlow);
    // the hooked grip in the holder's claw
    const parts = [new THREE.BoxGeometry(0.05, 0.16, 0.05), new THREE.BoxGeometry(0.04, 0.04, 0.1), new THREE.BoxGeometry(0.035, 0.07, 0.035)];
    parts[0].translate(0, 0.03, 0); parts[1].translate(0, 0.11, 0.04); parts[2].translate(0, 0.08, 0.085);
    S.gripGeo = mergeBoxes(parts);
    S.gripMat = hazed(new THREE.MeshPhongMaterial({ color: 0x4a463e, specular: 0x5c5a50, shininess: 24 }), U);
    // the memory loom's contact filaments: hair-fine glass, catching the light
    S.filGeo = new THREE.CylinderGeometry(0.0045, 0.0045, 1, 5, 1);
    S.filMat = hazed(new THREE.MeshBasicMaterial({ color: 0xc8ecff, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false,
      toneMapped: false, fog: false }), U, null, true);
    S.fieldGeo = new THREE.SphereGeometry(1, 20, 12);
    S.sun = { value: new THREE.Vector3(0.4, 0.8, 0.3).normalize() };
    S.light = { value: 1 };
    return S;
  }

  // ------------------------------------------------------------------------------------- every frame
  update(dt, camera) {
    if (this.disposed) return;
    const g = this.game, E = g.entities;
    if (!E || !E.map) return;
    this.time += dt;
    const cam = camera || camOf(g);
    this._shared();
    this._light();
    const want = new Set();
    for (const e of E.map.values()) {
      const s = e && e.last;
      if (!s || s.type !== 'npc' || s.dead) continue;
      const h = s.hold && typeof s.hold === 'object' ? s.hold : null;
      const kinds = [];
      if (Array.isArray(s.lead) && s.lead.length >= 1 && !s.collar) kinds.push('lead');       // (a collar's chain is game.js's)
      if (h && h.k === 'frame') kinds.push('feed');
      if (h && s.crown && this._crownSpec(h)) kinds.push('crown');
      if (h && h.k === 'memory') kinds.push('filaments');
      const d = cam && e.pos ? Math.hypot(e.pos[0] - cam.position.x, e.pos[1] - cam.position.y, e.pos[2] - cam.position.z) : num(e.dist, 0);
      for (const kind of kinds) {
        const key = e.id + ':' + kind;
        let it = this.items.get(key);
        if (!it && !(d <= RANGE[kind])) continue;                // (nothing is built for someone out of range)
        want.add(key);
        if (!it) { it = { key, kind, id: e.id, far: 0, chains: [], mats: [], objs: [], flash: 0 }; this.items.set(key, it); }
        try { this._item(it, e, dt, d); } catch (err) { this._fail(kind, err); this._hide(it); }
      }
    }
    for (const [key, it] of this.items) {
      if (!want.has(key) || it.far > FREE_S) this._free(it);
    }
  }

  // the day's light on the shaded ropes (people are lit by the same sun)
  _light() {
    const S = this.S, env = this.game.env;
    const day = env && Number.isFinite(env.daylight) ? clamp(env.daylight) : 1;
    S.light.value = 0.3 + 0.75 * day;
    S.lineGlow.value = 0.7 + 0.12 * Math.sin(this.time * TAU * 0.25);
    const sh = this.game.world && this.game.world.materials && this.game.world.materials.shared;
    if (sh && sh.uSunDir) S.sun.value.copy(sh.uSunDir.value);
  }

  _item(it, e, dt, d) {
    const m = e.model;
    const adm = this.game.admin;
    const cut = !!(adm && adm.cutAt && e.pos && e.pos[1] >= adm.cutAt() + 0.5);
    // (her ropes hang on her model's joints: while the crowd draws her far off - e._crowd, her model hidden and posed only
    // now and then - they are hidden with it, as out of range)
    if (d > RANGE[it.kind] || !m || !m.j || !m.B || (e.obj && e.obj.visible === false) || cut || e._crowd) {
      it.far += dt;
      this._hide(it);
      return;
    }
    it.far = 0;
    e.obj && e.obj.updateMatrixWorld(true);
    const slow = d > RANGE[it.kind] * 0.5 ? 3 : 1;
    if (it.slow !== slow) { it.slow = slow; for (const c of it.chains) c.stepEvery = slow; }
    it.flash = Math.max(0, it.flash - dt * 1.4);
    if (it.kind === 'lead') this._lead(it, e, m, dt, d);
    else if (it.kind === 'feed') this._feed(it, e, m, dt);
    else if (it.kind === 'crown') this._crown(it, e, m, dt);
    else this._filaments(it, e, m, dt);
  }

  // ------------------------------------------------------------------------------------- the tow tether
  _lead(it, e, m, dt, d) {
    const S = this.S, v = this._v, lead = e.last.lead;
    const len = clamp(num(lead[1], 3) - 0.35, 0.8, 8);
    const sling = lead[2] ? 1 : 0;
    if (!it.chains.length) {
      // its knocks and clacks, as loud as it is near (Chain calls chain(loud, taut))
      const snd = { chain: (l, t) => { const au = this.game.audio; if (au && au.ctx && au.hollowClink && it.near > 0) au.hollowClink(l * it.near, t); } };
      const c = new Chain(this.group, this.game.world, len, 24, snd, { look: 'segments', geo: S.sinewGeo, mat: S.sinewMat, name: 'tow-tether', radius: 0.03, bend: 0.25 });
      it.chains.push(c);
      it.grip = new THREE.Mesh(S.gripGeo, S.gripMat);
      it.grip.frustumCulled = false;
      this.group.add(it.grip);
      it.objs.push(it.grip);
      it.sling = sling;
    }
    const c = it.chains[0];
    it.near = clamp(1 - d / 24);
    c.mesh.visible = true;
    c.setLength(len);
    // slung: the cord stiffens - hardly any sag, as if the field held it up too
    it.sling = it.sling + (sling - it.sling) * Math.min(1, dt * 2.5);
    c.gravity = 9.81 - 8.6 * it.sling;
    c.bend = 0.25 + 0.65 * it.sling;
    c.drag = 0.9 - 0.35 * it.sling;
    const b = this._clamp(e, m, v[1]);
    const a = this._holderHand(lead[0], e, v[0]);
    c.update(dt, a, b);
    // the grip, in the hand, along the cord's first vertebra
    it.grip.visible = !!a;
    if (a) {
      const p = c.p;
      const dir = v[2].set(p[3] - p[0], p[4] - p[1], p[5] - p[2]);
      if (dir.lengthSq() < 1e-8) dir.set(0, -1, 0);
      it.grip.position.copy(a);
      it.grip.quaternion.setFromUnitVectors(_Yn, dir.normalize());
    }
    this._field(it, e, m, dt);
  }

  // the clamp at her throat: her model's (person.js) or, failing that, the front of her neck
  _clamp(e, m, out) {
    if (m.collarPoint) { try { if (m.collarPoint(out)) return out; } catch (err) { /* below */ } }
    return m.j.head.localToWorld(out.set(0, -0.6, -2.8));
  }
  // the holder's right hand: an NPC's (gripPoint, or the grip joint), the player's own (as game.js holds a collar's chain),
  // or nobody's (the cord trails from her)
  _holderHand(id, e, out) {
    const g = this.game, E = g.entities;
    const h = E && E.map ? E.map.get(id) : null;
    const hm = h && h.model;
    if (hm && hm.j) {
      if (hm.gripPoint) { try { if (hm.gripPoint(out)) return out; } catch (err) { /* below */ } }
      if (hm.j.gripR) { h.obj && h.obj.updateMatrixWorld(true); return hm.j.gripR.getWorldPosition(out); }
    }
    const p = g.player;
    const mine = id != null && p && (id === g.playerId || id === p.id || id === 'player');
    if (mine && p.pos && !p.dead) {
      if (g.admin && g.admin.camOn) return out.set(p.pos[0] - Math.sin(p.yaw) * 0.35 + Math.cos(p.yaw) * 0.25, p.pos[1] + 1.05, p.pos[2] - Math.cos(p.yaw) * 0.35 - Math.sin(p.yaw) * 0.25);
      if (g.camera) { g.camera.updateMatrixWorld(); return g.camera.localToWorld(out.set(0.27, -0.3, -0.5)); }
    }
    return null;
  }

  // the pale grav-field round someone slung: a shell along her body from her feet to above her head, fading in and out
  _field(it, e, m, dt) {
    const S = this.S, v = this._v;
    const k = it.sling;
    if (k < 0.02) { if (it.field) it.field.visible = false; return; }
    if (!it.field) {
      it.fu = columnUniforms(S.U, 0xdcfff0);
      it.fu.uFadeTop.value = 0.2; it.fu.uFadeBot.value = 0.2; it.fu.uDrift.value = 0.35;
      it.field = new THREE.Group();
      for (const [i, mt] of columnMats(it.fu).entries()) { it.mats.push(mt); const o = new THREE.Mesh(S.fieldGeo, mt); o.renderOrder = 14 + i; o.frustumCulled = false; it.field.add(o); }
      this.group.add(it.field);
      it.objs.push(it.field);
    }
    const head = m.j.head.localToWorld(v[3].set(0, 8.5, 0));
    const feet = v[4].set(0, 0, 0);
    for (const n of ['ankleL', 'ankleR']) feet.add(m.j[n] ? m.j[n].getWorldPosition(v[5]) : v[5].set(e.pos[0], e.pos[1], e.pos[2]));
    feet.multiplyScalar(0.5);
    const axis = v[6].subVectors(head, feet);
    const L = Math.max(0.6, axis.length());
    it.field.visible = true;
    it.field.position.addVectors(head, feet).multiplyScalar(0.5);
    it.field.quaternion.setFromUnitVectors(_Yn, axis.multiplyScalar(1 / L));
    it.field.scale.set(0.5, L * 0.5 + 0.3, 0.5);
    it.fu.uTime.value = this.time;
    it.fu.uIntensity.value = 0.42 * ease(k) * (0.85 + 0.15 * Math.sin(this.time * TAU * 0.3));
    it.fu.uHeight.value = L;
  }

  // ------------------------------------------------------------------------------------- the frame's feed tubes
  _feed(it, e, m, dt) {
    const v = this._v, h = e.last.hold;
    const dev = this._dev(h);
    if (!dev) { this._hide(it); return; }
    const { c, d, side } = dev;
    const gland = v[0].set(c.x - d[0] * 0.1, c.y + 2.55, c.z - d[1] * 0.1);
    // (her left arm is on the gland's -side: she faces d)
    const outL = v[1].set(gland.x - side[0] * 0.18, c.y + 2.4, gland.z - side[1] * 0.18);
    const outR = v[2].set(gland.x + side[0] * 0.18, c.y + 2.4, gland.z + side[1] * 0.18);
    const B = m.B;
    const armL = m.j.elbowL.localToWorld(v[3].set(0, -B.lowerArm * 0.55, -(B.armD / 2 + 0.15)));
    const armR = m.j.elbowR.localToWorld(v[4].set(0, -B.lowerArm * 0.55, -(B.armD / 2 + 0.15)));
    // the shoulders' tops, a little forward and out (in her own frame: she may lean, sag or struggle): each tube lies over
    // the front of her shoulder on its way to her arm, not down behind her
    const fw = m.j.chest.localToWorld(v[5].set(0, 0, -1)).sub(m.j.chest.getWorldPosition(v[6])).normalize();
    const ra = (Math.max(B.armW, B.armD) / 2) * (m.s || 0.056);
    const via = it.via || (it.via = [new THREE.Vector3(), new THREE.Vector3()]);
    for (let i = 0; i < 2; i++) {
      const sh = i ? m.j.shoulderR : m.j.shoulderL, out = i ? 1 : -1;
      sh.localToWorld(via[i].set(out * 0.4, 1.0, 0)).addScaledVector(fw, ra * 0.8);
      via[i].y += ra + 0.025;
    }
    // down one (gland to her arm), back up the other (her arm to the gland): the pulses run from each tube's first end
    const ends = [[outL, armL, via[0]], [armR, outR, via[1]]];
    if (!it.chains.length) {
      it.fu = { uTime: { value: 0 }, uFlow: { value: 0.6 }, uLight: this.S.light, uSunDir: this.S.sun, uHzHaze: this.S.U.uHaze, uHzColor: this.S.U.uFogColor };
      const mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: TUBE_VERT, fragmentShader: FEED_FRAG, uniforms: it.fu, toneMapped: false, fog: false });
      it.mats.push(mat);
      for (const [a, b, w] of ends) {
        const ch = new Chain(this.group, this.game.world, 1, 16, null, { look: 'tube', thick: 0.026, sides: 7, mat, name: 'feed-tube', collide: false, bend: 0.7, drag: 0.7 });
        ch.pull = { x: d[0] * 1.5, y: 0, z: d[1] * 1.5 };
        ch.via = { i: 8, at: w, k: 0.3 };
        it.chains.push(ch);
      }
      it.flowT = 0;
    }
    // the flow: the frame's own (its tile, looked at now and then), stopped when it is halted, broken or asleep; the boluses'
    // way so far summed up (a changed flow times the clock would throw them about), 0.55 of a tube's length for each second of it
    it.flowT -= dt;
    if (it.flowT <= 0) {
      it.flowT = 0.5;
      const t = this._tile(dev.A);
      const st = t && t.st;
      it.flow = st ? (st.on === false || st.on === 0 || st.broken || st.dorm ? 0 : clamp(num(st.flow, 0.6))) : 0.6;
    }
    it.fu.uFlow.value += ((it.flow ?? 0.6) - it.fu.uFlow.value) * Math.min(1, dt * 2);
    it.fu.uTime.value = (it.fu.uTime.value + dt * (0.35 + 0.9 * it.fu.uFlow.value)) % (1000 / 0.55);
    const solids = this._body(it, m, 'tubes');
    it.chains.forEach((ch, i) => {
      const [a, b, w] = ends[i];
      // long enough to run over the shoulder with a little slack, the shoulder at its share of the way along
      const la = a.distanceTo(w), lb = w.distanceTo(b), want = (la + lb) * 1.06 + 0.04;
      if (Math.abs(want - ch.L) > 0.03) ch.setLength(ch.ready ? Math.max(want, ch.L * 0.995) : want);
      ch.via.i = Math.round((ch.n * la) / Math.max(1e-3, la + lb));
      ch.mesh.visible = true;
      ch.solids = solids;
      ch.update(dt, a, b);
    });
  }

  // her head, torso and arms as round solids (this frame, in the world) for her tubes and cables to lie on and slide
  // round - never through her
  _body(it, m, arms) {
    const B = m.B, s = m.s || 0.056, j = m.j;
    if (!it.body) {
      const V = () => new THREE.Vector3();
      const c = () => ({ a: V(), b: V(), r: 0.1 });
      it.body = { head: { a: V(), b: null, r: 0.24 }, tL: c(), tR: c(), uL: c(), uR: c(), fL: c(), fR: c() };
      it.bodyList = arms === 'tubes' ? [it.body.head, it.body.uL, it.body.uR, it.body.fL, it.body.fR] : arms ? Object.values(it.body) : [it.body.head, it.body.tL, it.body.tR];
    }
    const o = it.body;
    j.head.localToWorld(o.head.a.set(0, 4, 0));
    o.head.r = 4.25 * s;
    // the torso as two capsules side by side (it is wider than it is deep), meeting the arms: no gap to slip through
    const half = Math.max(0, B.chestW / 2 - B.chestD / 2);
    j.spine.localToWorld(o.tL.a.set(-half, 0, 0)); j.chest.localToWorld(o.tL.b.set(-half, B.chestH, 0));
    j.spine.localToWorld(o.tR.a.set(half, 0, 0)); j.chest.localToWorld(o.tR.b.set(half, B.chestH, 0));
    o.tL.r = o.tR.r = (B.chestD / 2) * s + 0.02;
    if (arms) {
      const ra = (Math.max(B.armW, B.armD) / 2) * s;
      for (const [u, f, sh, el, wr] of [[o.uL, o.fL, j.shoulderL, j.elbowL, j.wristL], [o.uR, o.fR, j.shoulderR, j.elbowR, j.wristR]]) {
        sh.getWorldPosition(u.a); el.getWorldPosition(u.b); u.r = ra + 0.02;
        el.getWorldPosition(f.a); (wr || el).getWorldPosition(f.b); f.r = ra - 0.005;
      }
    }
    return it.bodyList;
  }

  // ------------------------------------------------------------------------------------- crown cables
  // the sockets her crown's cables run to: her device kind's (KIND.crown, through the hub), else the v1 ones; null for a
  // hold no crown cable reaches
  _crownSpec(h) {
    let spec = null;
    try { spec = this.hub && this.hub.crownOf ? this.hub.crownOf(h) : null; } catch (err) { spec = null; }
    if (spec && Array.isArray(spec.at) && spec.at.length >= 3 && spec.at.every(Number.isFinite)) return spec;
    return h && typeof h.k === 'string' && Object.prototype.hasOwnProperty.call(CROWN_V1, h.k) ? CROWN_V1[h.k] : null;
  }
  _crown(it, e, m, dt) {
    const v = this._v, h = e.last.hold, S = this.S;
    const dev = this._dev(h), spec = this._crownSpec(h);
    if (!dev || !spec) { this._hide(it); return; }
    const { c, d, side } = dev;
    const crown = this._crownPt(m, v[0]);
    // the socket in the device's frame (local x along `side`, local -z along the facing d, y up); a following axis takes
    // her crown's own coordinate along it (her stall along the rail, her bench along the keel, her place on the axle)
    let lx = num(spec.at[0]), ly = num(spec.at[1]), lz = num(spec.at[2]);
    const rx = crown.x - c.x, rz = crown.z - c.z;
    if (spec.follow === 'x') lx = rx * side[0] + rz * side[1];
    else if (spec.follow === 'z') lz = -(rx * d[0] + rz * d[1]);
    const sock = v[3].set(c.x + side[0] * lx - d[0] * lz, c.y + ly, c.z + side[1] * lx - d[1] * lz);
    const n = spec.n === 2 ? 2 : 1;
    const pairs = it.pairs || (it.pairs = [[new THREE.Vector3(), new THREE.Vector3()], [new THREE.Vector3(), new THREE.Vector3()]]);
    if (n === 2) {
      // two cables side by side: apart at the socket, at either side of the crown
      const hs = m.j.head.localToWorld(v[1].set(1, 0, 0)).sub(m.j.head.getWorldPosition(v[2])).normalize().multiplyScalar(0.06);
      const sp = num(spec.spread, 0.05);
      pairs[0][0].set(sock.x + side[0] * sp, sock.y, sock.z + side[1] * sp); pairs[0][1].copy(crown).add(hs);
      pairs[1][0].set(sock.x - side[0] * sp, sock.y, sock.z - side[1] * sp); pairs[1][1].copy(crown).sub(hs);
    } else { pairs[0][0].copy(sock); pairs[0][1].copy(crown); }
    if (!it.chains.length || it.chains.length !== n) {
      this._dropRopes(it);
      it.cu = { uTime: { value: 0 }, uGlow: { value: 0 }, uPulse: { value: 0 }, uLight: S.light, uSunDir: S.sun, uHzHaze: S.U.uHaze, uHzColor: S.U.uFogColor };
      const mat = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: TUBE_VERT, fragmentShader: CABLE_FRAG, uniforms: it.cu, toneMapped: false, fog: false });
      it.mats.push(mat);
      const slack = Math.max(1.02, Math.min(1.6, num(spec.slack, 1.1)));
      for (let i = 0; i < n; i++) {
        const L = pairs[i][0].distanceTo(pairs[i][1]) * slack + 0.1;
        it.chains.push(new Chain(this.group, this.game.world, L, 12, null, { look: 'tube', thick: 0.013, sides: 5, mat, name: 'crown-cable', collide: false, bend: 0.6, drag: 0.7 }));
      }
    }
    // the crown's own pulse (it commands, it punishes) and the fx's
    const cr = Array.isArray(e.last.crown) ? e.last.crown : [1, 0];
    const pulse = Math.max(clamp(num(cr[1])), it.flash);
    it.cu.uTime.value = this.time;
    it.cu.uGlow.value = clamp(num(cr[0], 1));
    it.cu.uPulse.value += (pulse - it.cu.uPulse.value) * Math.min(1, dt * 4);
    const solids = spec.solids ? this._body(it, m, true) : null;
    it.sock = sock.toArray(it.sock || []);
    for (let i = 0; i < n; i++) {
      const ch = it.chains[i], a = pairs[i][0], b = pairs[i][1];
      const span = a.distanceTo(b);
      if (span * 1.04 > ch.L) ch.setLength(span * 1.04);
      ch.mesh.visible = true;
      if (solids) ch.solids = solids;
      ch.update(dt, a, b);
    }
  }
  _crownPt(m, out) {
    if (m.crownPoint) { try { if (m.crownPoint(out)) return out; } catch (err) { /* below */ } }
    return m.j.head.localToWorld(out.set(0, 8.6, 0.4));
  }
  // a crown punishing (fx.js's hollow_pulse): the light runs down its cables
  pulse(id) {
    for (const it of this.items.values()) if (it.id === id && it.kind === 'crown') it.flash = 1;
  }
  // the effects that move a rope: a crown's pulse runs down its cables; a lash (hollow_stun) jerks her tether
  onFx(m) {
    if (this.disposed || !m) return;
    if (m.kind === 'hollow_pulse') this.pulse(m.id);
    else if (m.kind === 'hollow_stun') {
      const it = this.items.get(m.id + ':lead');
      if (it && it.chains[0]) it.chains[0].tug();
    }
  }

  // ------------------------------------------------------------------------------------- memory filaments
  // ten fine contact filaments from the halo resting on her hair: each from its place on the ring straight above its
  // point on her scalp's crown (the top of her head: never into it)
  _filaments(it, e, m, dt) {
    const S = this.S, v = this._v, h = e.last.hold;
    const dev = this._dev(h);
    if (!dev) { this._hide(it); return; }
    const { c, d } = dev;
    const ctr = v[0].set(c.x - d[0] * 0.05, c.y + 1.62, c.z - d[1] * 0.05);
    const N = 10;
    if (!it.chains.length) {
      for (let i = 0; i < N; i++) {
        it.chains.push(new Chain(this.group, this.game.world, 0.5, 7, null, { look: 'segments', geo: S.filGeo, mat: S.filMat, name: 'memory-filament',
          collide: false, gravity: 0.6, drag: 0.5, bend: 0.95, iters: 8, sleep: true }));
      }
    }
    for (let i = 0; i < N; i++) {
      const a = (i / N) * TAU;
      const scalp = m.j.head.localToWorld(v[1].set(4 * Math.cos(a), 8, 4 * Math.sin(a)));
      // its place on the halo: straight above its point on the scalp (round the ring's centre)
      let ox = scalp.x - ctr.x, oz = scalp.z - ctr.z;
      const l = Math.hypot(ox, oz);
      if (l < 0.02) { ox = Math.cos(a); oz = Math.sin(a); } else { ox /= l; oz /= l; }
      const top = v[2].set(ctr.x + ox * 0.3, ctr.y, ctr.z + oz * 0.3);
      const ch = it.chains[i];
      const span = top.distanceTo(scalp);
      if (Math.abs(ch.L - span * 1.03) > 0.02) ch.setLength(Math.max(0.05, span * 1.03));
      ch.mesh.visible = true;
      ch.update(dt, top, scalp);
    }
  }

  // ------------------------------------------------------------------------------------- helpers
  // the device a hold is in: its anchor cell A, its centre c (the anchor's floor), its facing d and the side across it
  _dev(h) {
    const A = h && Array.isArray(h.at) && h.at.length >= 3 && h.at.every(Number.isFinite) ? h.at : null;
    if (!A) return null;
    const f = ((Math.floor(num(h.f)) % 4) + 4) % 4;
    const d = DIRS[f];
    return { A, c: new THREE.Vector3(Math.floor(A[0]) + 0.5, Math.floor(A[1]), Math.floor(A[2]) + 0.5), d, side: [-d[1], d[0]] };
  }
  _tile(A) {
    const w = this.game.world;
    try { return w && w.getTile ? w.getTile(Math.floor(A[0]), Math.floor(A[1]), Math.floor(A[2])) : null; } catch (err) { return null; }
  }
  _hide(it) {
    for (const c of it.chains) c.mesh.visible = false;
    for (const o of it.objs) o.visible = false;
  }
  _dropRopes(it) {
    for (const c of it.chains) c.dispose();
    it.chains = [];
    for (const m of it.mats) m.dispose();
    it.mats = [];
  }
  _free(it) {
    this.items.delete(it.key);
    this._dropRopes(it);
    for (const o of it.objs) this.group.remove(o);
    it.objs = [];
    it.field = null;
  }

  _fail(where, err) {
    const key = where + ' ' + (err && err.message);
    const n = (this._errs.get(key) || 0) + 1;
    this._errs.set(key, n);
    if (n === 1 && this._errs.size <= 40) console.warn('hollow tethers: ' + where + ' failed', err);
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    for (const it of [...this.items.values()]) this._free(it);
    if (this.group.parent) this.group.parent.remove(this.group);
    this.group.clear();
    const S = this.S;
    this.S = null;
    if (!S) return;
    for (const g of [S.sinewGeo, S.gripGeo, S.filGeo, S.fieldGeo]) g.dispose();
    for (const m of [S.sinewMat, S.gripMat, S.filMat]) m.dispose();
  }
}

const _Yn = new THREE.Vector3(0, 1, 0);
// a few boxes as one geometry
function mergeBoxes(list) {
  let n = 0;
  const parts = list.map((g) => { const ng = g.toNonIndexed(); g.dispose(); n += ng.attributes.position.count; return ng; });
  const pos = new Float32Array(n * 3), nor = new Float32Array(n * 3);
  let o = 0;
  for (const g of parts) { pos.set(g.attributes.position.array, o * 3); nor.set(g.attributes.normal.array, o * 3); o += g.attributes.position.count; g.dispose(); }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
  return out;
}
