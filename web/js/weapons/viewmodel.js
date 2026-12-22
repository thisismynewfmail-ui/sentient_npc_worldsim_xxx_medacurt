// The weapon in your hands (first person): the arsenal's voxel model with both arms on it - the right fist round the
// grip, the left hand on the foregrip or the pump or cupped under the firing hand - and its animation:
//   idle sway and breathing, the bob of walking, the weapon swung low and turned while sprinting, held low when
//   holstered (H); aiming down the sights (right mouse) brings the sight onto the line of view and narrows the view by
//   the sight's own zoom; the draw;
//   a shot: the kick (back and up by the weapon's recoil), the slide or the bolt travelling back, the flash at the
//   muzzle, the casing out of the ejection port, a minigun's barrels spinning;
//   the reload, by how the weapon feeds (reload.js): a box magazine (out, a fresh one in, a slap, the charging handle), a
//   drum, a revolver's cylinder (swung out, emptied, loaded round by round), a tube (shells pushed in one by one, the pump),
//   a double gun (broken open, a shell for each barrel), a muzzle-loader (powder, ball and the ramrod), an energy cell, a
//   belt box, a prod's battery;
//   melee: a slash, an overhead chop, a thrust, the crack of a whip (its thong following through, segment by segment);
//   the shock stick: a jab, the current crackling between its prongs (and into whoever it touched).
// Model space -> view space: the weapon's +X (muzzle) is the view's -Z.  Your hands (hands.js) are models of their own, laid on the
// weapon in its frame - a fist closed round the grip, the other under the fore-end - and a forearm runs back from each, out of view.
import * as THREE from 'three';
import { buildWeapon, poseLash } from './wmodel.js';
import { deepOf } from './index.js';
import { buildHand, buildArm, turnFist } from './hands.js';
import { ammoSpec, ammoMesh } from './ammo.js';
import { feedOf, reloadAt, reloadSounds, trips } from './reload.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const ease = (t) => t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;

// how each archetype is held in first person: [its scale (a unit of its model, in the view), where the grip is, and how it is turned
// there: yaw (its muzzle in toward the middle, so that more of its side shows), pitch, roll].  A gun points where the sights do
const HOLD = {
  pistol: [0.0094, V(0.2, -0.205, -0.44), 0.09, 0.05], revolver: [0.0094, V(0.2, -0.205, -0.44), 0.09, 0.05], raygun: [0.0088, V(0.2, -0.2, -0.45), 0.09, 0.03],
  smg: [0.0078, V(0.18, -0.2, -0.38), 0.08, 0.03], rifle: [0.0072, V(0.17, -0.2, -0.34), 0.07, 0.03], sniper: [0.0068, V(0.17, -0.2, -0.33), 0.07, 0.03],
  shotgun: [0.0072, V(0.17, -0.2, -0.34), 0.07, 0.03], blunderbuss: [0.0074, V(0.18, -0.2, -0.36), 0.08, 0.03], minigun: [0.0066, V(0.24, -0.2, -0.38), 0.06, 0.05],
  railgun: [0.0068, V(0.17, -0.2, -0.33), 0.07, 0.03], plasma: [0.0072, V(0.17, -0.2, -0.34), 0.07, 0.03], projector: [0.0066, V(0.2, -0.32, -0.44), 0.05, 0.05],
  knife: [0.0095, V(0.27, -0.24, -0.42), 0.5, 0.5, 0.2], sword: [0.0078, V(0.3, -0.27, -0.44), 0.5, 0.95, 0.2], machete: [0.0085, V(0.3, -0.27, -0.44), 0.5, 0.8, 0.2],
  axe: [0.0078, V(0.28, -0.3, -0.44), 0.5, 0.95, 0.2], spear: [0.0068, V(0.22, -0.24, -0.34), 0.12, 0.06, 0], club: [0.0085, V(0.3, -0.27, -0.44), 0.5, 0.8, 0.2],
  mace: [0.0085, V(0.3, -0.27, -0.44), 0.5, 0.85, 0.2], baton: [0.009, V(0.3, -0.27, -0.44), 0.5, 0.75, 0.2], whip: [0.0095, V(0.27, -0.25, -0.42), 0.2, 0.3, 0],
  shockstick: [0.0078, V(0.22, -0.23, -0.38), 0.14, 0.06, 0],
};
// (its paint is dark - gunmetal, oxblood, plum - and is shown a little lighter than the hands that hold it: wmat.js does the same out in the world)
const LIFT = 1.25;
// the light in the viewmodel's scene - an ambient one and a sun behind your left shoulder - by how light it is where you stand (0.08 .. 1.05):
// at noon what faces the sky shows as it is painted, what faces you a shade darker, what faces away half as light
export function lightView(ambient, sun, lf) { ambient.intensity = 0.2 + lf * 1.5; sun.intensity = lf * 1.65; }

// the reticle seen through an optic (the optic's own boxes are hidden while aimed through: the back of a sight shows
// nothing): a red dot, a holographic ring, a crystal's diamond, the Hollow's eye; a scope fills the view, black past its
// glass, its crosshair ruled with mil dots
const MILS = [-30, -20, -10, 10, 20, 30];
const RETICLE = {
  dot: (c) => `<svg viewBox="-20 -20 40 40" width="40" height="40"><circle r="4.8" fill="${c}" opacity=".22"/><circle r="2.1" fill="${c}"/></svg>`,
  holo: (c) => `<svg viewBox="-30 -30 60 60" width="64" height="64"><circle r="17" fill="none" stroke="${c}" stroke-width="1.5" opacity=".9"/>`
    + `<path d="M0 -17v5M0 17v-5M-17 0h5M17 0h-5" stroke="${c}" stroke-width="1.5"/><circle r="1.7" fill="${c}"/></svg>`,
  crystal: (c) => `<svg viewBox="-30 -30 60 60" width="60" height="60"><path d="M0 -12L8 0L0 12L-8 0Z" fill="none" stroke="${c}" stroke-width="1.4"/>`
    + `<path d="M0 -20v4M0 20v-4" stroke="${c}" stroke-width="1.2" opacity=".7"/><circle r="1.5" fill="${c}"/></svg>`,
  eye: (c) => `<svg viewBox="-30 -30 60 60" width="64" height="64"><ellipse rx="15" ry="7" fill="none" stroke="${c}" stroke-width="1.4"/>`
    + `<ellipse rx="3" ry="5.5" fill="${c}" opacity=".85"/></svg>`,
  scope: (c) => `<div class="scope-glass"><svg viewBox="-100 -100 200 200" preserveAspectRatio="xMidYMid meet">`
    + `<path d="M-100 0H-5M5 0H100M0 -100V-5M0 5V100" stroke="#0b0b0b" stroke-width="0.9"/>`
    + `<path d="M-100 0H-42M42 0H100M0 42V100" stroke="#0b0b0b" stroke-width="3.2"/>`
    + MILS.map((x) => `<circle cx="${x}" cy="0" r="1.15" fill="#0b0b0b"/><circle cx="0" cy="${x}" r="1.15" fill="#0b0b0b"/>`).join('')
    + `<circle r="1.25" fill="${c}"/></svg></div>`,
};
const RETICLE_COL = { dot: '#ff3b2e', holo: '#ff4d3a', crystal: '#7fffd4', eye: '#5dff8a', scope: '#ff3b2e' };

// where a pistol's other hand is: closed over the fingers of the first (its units, from the grip)
const CUP = [2.6, -1.8, -2.4];
// which way each elbow lies from its wrist, out of view: down and out behind you
// (a straight wrist: under the stock, not over it; a handle on top or out to the side, a pole, a haft: the left comes in from beside you)
const ELBOW_R = V(0.2, -0.36, 0.34), ELBOW_STOCK = V(0.07, -0.42, 0.2), ELBOW_L = V(-0.22, -0.36, 0.3), ELBOW_WIDE = V(-0.4, -0.27, 0.2), ELBOW_FEED = V(-0.27, -0.36, 0.13), X_BACK = V(-1, 0, 0), _d = V(0, 0, 0);
// where on a magazine the hand takes it, by feed (else by its size: _grab)
const A_GRAB = { battery: 0, cell: -4 };
const A_MOUTH = new Set(['mouth']);
// a round's nose (its model's +Y) along the barrel (+X)
const Q_NOSE = new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 0, 1), -Math.PI / 2);

export class WeaponViewmodel {
  constructor(root, arsenal) {
    this.root = root;                      // the viewmodel scene's root (player.js vmRoot)
    this.arsenal = arsenal;
    this.holder = new THREE.Group();       // the weapon's frame in view space (moved by every animation)
    this.root.add(this.holder);
    this.w = null;
    this.key = null;
    this.skin = '#d8b090'; this.sleeve = null;     // your colours (setColors)
    this.hands = null;                      // {R, L (fists), U (the left under a fore-end), armR, armL}: hands.js, made for each weapon
    this.t = 0;
    this.kick = 0; this.kickV = 0;
    this.draw = 0;                          // 0 holstered/away .. 1 up
    this.adsF = 0;
    this.sprintF = 0;
    this.anim = null;                       // {kind, t, dur, ...}
    this.fx = [];                           // effects in the viewmodel scene (flashes, arcs, casings)
    this.spin = 0; this.spinV = 0;
    this.bob = 0;
    this.lash = null;                       // a whip's thong: segment angles
    this.visible = false;
  }

  // your hands and forearms, laid on the weapon in hand (its units, its frame) - made again when your colours change
  _hands(on) {
    const H = this.hands;
    if (H) { for (const h of Object.values(H)) h.dispose(); this.hands = null; }
    if (!on || !this.w) return;
    const N = this.hands = { R: buildHand('R', this.skin), L: buildHand('L', this.skin), U: buildHand('U', this.skin), armR: buildArm(this.skin, this.sleeve), armL: buildArm(this.skin, this.sleeve) };
    for (const k of ['R', 'L', 'U']) this.w.group.add(N[k].group);
    for (const k of ['armR', 'armL']) { N[k].group.scale.setScalar(this.scale); this.root.add(N[k].group); }
  }

  setColors(skinCol, sleeveCol, sleeveOn) {
    const skin = '#' + skinCol.getHexString(), sleeve = sleeveOn ? '#' + sleeveCol.getHexString() : null;
    if (skin === this.skin && sleeve === this.sleeve) return;
    this.skin = skin; this.sleeve = sleeve;
    if (this.hands) this._hands(true);
  }

  // the weapon in hand (an inventory instance with its spec "w"), or null for none
  set(inst) {
    const key = inst && inst.w ? inst.w.id : null;
    if (key === this.key) return;
    this.key = key;
    this._hands(false);
    if (this.w) { this.w.dispose(); this.w = null; }
    for (const f of this.fx) { if (f.obj.parent) f.obj.parent.remove(f.obj); }
    this.fx = [];
    this.anim = null;
    this.lash = null;
    this._prop(null);
    this._reticle(null);
    if (!key) { this.visible = false; this.holder.visible = false; return; }
    const spec = inst.w;
    this.spec = spec;
    this.arch = spec.a;
    const hold = HOLD[spec.a] || HOLD.pistol;
    this.scale = hold[0];
    this.gripAt = hold[1];
    this.turn = [hold[2] || 0, hold[3] || 0, hold[4] || 0];
    this.w = buildWeapon(spec);
    this.w.material.color.setScalar(LIFT);
    this.w.group.scale.setScalar(this.scale);
    // model +X -> view -Z
    this.w.group.rotation.set(0, Math.PI / 2, 0);
    this.holder.add(this.w.group);
    this._hands(true);
    this.holder.visible = true;
    this.visible = true;
    this.draw = 0;
    this.melee = !spec.st.rng;
    this.twoHand = ['rifle', 'sniper', 'shotgun', 'blunderbuss', 'minigun', 'railgun', 'plasma', 'projector', 'smg', 'spear', 'axe'].includes(spec.a);
    this.lash = this.w.lash || null;
    this.magWay = this.w.anchors.pan ? 1 : -1;       // (a pan sits on top and lifts off; the rest drop out below)
    this.R = {};
    // an optic (its own part): the reticle it shows, in its glow where it has one
    this.optic = this.w.parts.optic || null;
    this.sightKind = (this.w.asset.pt && this.w.asset.pt.sgt) || 'iron';
    const glowy = spec.gl && ['neon', 'relic', 'hollow', 'proto'].includes(spec.f);
    this.retCol = glowy ? spec.gl : (RETICLE_COL[this.sightKind] || '#ff3b2e');
    this.anim = { kind: 'draw', t: 0, dur: 0.35 };
  }

  // the reticle overlay (a DOM layer beside the crosshair, which it stands in for while shown)
  _reticle(kind) {
    let el = this.retEl;
    if (!kind && !el) return;
    if (typeof document === 'undefined') return;
    const ch = document.getElementById('crosshair');
    if (!el) {
      el = this.retEl = document.createElement('div');
      el.id = 'ads-reticle';
      ((ch && ch.parentNode) || document.body).appendChild(el);
    }
    if (ch) ch.style.visibility = kind ? 'hidden' : '';
    if (!kind) { el.style.display = 'none'; return; }
    const key = kind + this.retCol;
    if (el.dataset.k !== key) {
      el.dataset.k = key;
      el.className = 'ads-' + kind;
      el.style.color = this.retCol;
      el.innerHTML = RETICLE[kind](this.retCol);
    }
    el.style.display = 'block';
  }

  // the muzzle (or the prod's tip) in view space
  anchorView(name, out = new THREE.Vector3()) {
    if (!this.w || !this.w.anchors[name]) return null;
    this.root.updateMatrixWorld(true);
    return this.w.anchors[name].getWorldPosition(out);
  }

  // ------------------------------------------------------------------------------------------- events
  fire(st = {}) {
    const rec = clamp((st.rec || 3) / 8, 0.15, 1.3);
    this.kickV += rec * 9;
    this.lastShot = this.t;
    if (this.w && this.w.parts.slide) this.slideT = 0;
    if (this.w && this.w.parts.bolt) this.slideT = 0;
    if (this.arch === 'minigun') this.spinV = Math.min(40, this.spinV + 8);
    // the flash, in the viewmodel's own scene so it sits on the muzzle
    const mz = this.w && this.w.anchors.muzzle;
    if (mz && this.arsenal && !st.beam) {
      const col = st.el ? null : 0xffd890;
      this._vmFlash(mz, st.energy ? (this.spec.pc || '#9a5cff') : col, st.energy ? 0.09 : 0.11 + rec * 0.05);
    }
    if (st.casing && this.w && this.w.anchors.eject) this._vmCasing(st.casing);
  }

  // time: how long it takes; n: how many rounds go in (those loaded by hand)
  reload(time, kind, n) {
    if (!this.w) return;
    this._prop(null);
    this._settle();
    this.slideT = undefined;
    this.anim = { kind: 'reload', feed: kind || feedOf(this.spec, this.w.parts), n: n || this.spec.st.mag || 5, t: 0, dur: Math.max(0.4, time || 2) };
  }

  jam() { this.anim = { kind: 'jam', t: 0, dur: 1.2 }; }

  swing(kind) {
    const k = kind || this._swingKind();
    this.anim = { kind: 'swing', style: k, t: 0, dur: k === 'thrust' ? 0.32 : k === 'whip' ? 0.55 : k === 'chop' ? 0.5 : 0.4 };
  }

  prod(hit, targetView) {
    this.anim = { kind: 'swing', style: 'jab', t: 0, dur: 0.42 };
    this.zap = { t: 0, dur: hit ? 0.55 : 0.32, hit, target: targetView || null };
  }

  _swingKind() {
    const a = this.arch;
    if (a === 'knife' || a === 'spear') return 'thrust';
    if (a === 'axe' || a === 'mace' || a === 'club') return 'chop';
    if (a === 'whip') return 'whip';
    return Math.random() < 0.5 ? 'slash' : 'slash2';
  }

  _vmFlash(anchor, col, size) {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.arsenal.starTex, color: new THREE.Color(col || 0xffd890),
      blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true }));
    sp.scale.setScalar(size / this.scale);
    sp.material.rotation = Math.random() * Math.PI;
    sp.position.set(2, 0, 0);
    // its colour painted under the light (index.js deepOf: light added to a bright scene is only white)
    const under = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.arsenal.starTex, color: deepOf(col || 0xffd890), depthWrite: false, depthTest: false,
      transparent: true, opacity: 0.9 }));
    under.scale.setScalar(1.45);
    under.material.rotation = sp.material.rotation + 0.4;
    under.renderOrder = 8; sp.renderOrder = 9;
    sp.add(under);
    anchor.add(sp);
    this.fx.push({ obj: sp, t: 0, dur: 0.055, update: (f) => { sp.material.opacity = 1 - f; under.material.opacity = 0.9 * (1 - f * 0.6); } });
  }

  _vmCasing(kind, from = 'eject', vel = null) {
    const e = this.w.anchors[from] || this.w.anchors.eject || this.w.anchors.grip;
    const p = new THREE.Vector3();
    e.getWorldPosition(p);
    const col = kind === 'shell' ? 0xb02a20 : 0xd0a848;
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.012, 0.012, kind === 'shell' ? 0.05 : 0.03), new THREE.MeshLambertMaterial({ color: col }));
    m.position.copy(p);
    this.root.add(m);
    const v = vel || V(0.9 + Math.random() * 0.4, 0.9 + Math.random() * 0.5, 0.15 + Math.random() * 0.2);
    const spin = V(Math.random() * 20, Math.random() * 20, 0);
    this.fx.push({ obj: m, t: 0, dur: 0.6, update: (f, dt) => { v.y -= 6 * dt; m.position.addScaledVector(v, dt); m.rotation.x += spin.x * dt; m.rotation.y += spin.y * dt; } });
  }

  _zapArcs(dt) {
    const z = this.zap;
    if (!z || !this.w) return;
    z.t += dt;
    if (z.t > z.dur) {
      this.zap = null;
      if (this._arcObj) { this.root.remove(this._arcObj); this._arcObj.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); this._arcObj = null; }
      return;
    }
    const A = this.anchorView('prongA', V()), B = this.anchorView('prongB', V());
    if (!A || !B) return;
    if (!this._arcObj) {
      this._arcObj = new THREE.Group();
      this._arcMat = new THREE.LineBasicMaterial({ color: 0xbfe8ff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false });
      this._arcMat2 = new THREE.LineBasicMaterial({ color: 0xffffff, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false });
      // (two between the prongs, the bolt that leaps ahead, two forks off it)
      for (let i = 0; i < 5; i++) {
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(10 * 3), 3));
        const l = new THREE.Line(geo, i === 0 ? this._arcMat2 : this._arcMat);
        l.frustumCulled = false;
        l.renderOrder = 10;
        this._arcObj.add(l);
      }
      this._glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.arsenal.glowTex, color: 0x9ad8ff, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false, transparent: true }));
      this._glow.scale.setScalar(0.09);
      this._arcObj.add(this._glow);
      // the arcs' bodies: glowing beads along each (a line is only a pixel wide) - the crackle between the prongs small,
      // the bolt that leaps into them bigger - over an aura of deep blue, so the current reads on bright sand and sky
      // as well as in the dark (light added to a bright wall is only white)
      const layer = (n, size, col, blending, order) => {
        const bg = new THREE.BufferGeometry();
        bg.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
        const pts = new THREE.Points(bg, new THREE.PointsMaterial({ map: this.arsenal.glowTex, color: col, size, sizeAttenuation: true,
          transparent: true, blending, depthWrite: false, depthTest: false }));
        pts.frustumCulled = false;
        pts.renderOrder = order;
        this._arcObj.add(pts);
        return pts;
      };
      this._beads = [
        { aura: layer(56, 0.026, 0x1d6bff, THREE.NormalBlending, 8), core: layer(56, 0.012, 0xcfeeff, THREE.AdditiveBlending, 11), arcs: [0, 1], per: 3 },
        { aura: layer(109, 0.07, 0x1d6bff, THREE.NormalBlending, 8), core: layer(109, 0.03, 0xcfeeff, THREE.AdditiveBlending, 11), arcs: [2], per: 12 },
        { aura: layer(74, 0.04, 0x1d6bff, THREE.NormalBlending, 8), core: layer(74, 0.015, 0xcfeeff, THREE.AdditiveBlending, 11), arcs: [3, 4], per: 4 },
      ];
      this.root.add(this._arcObj);
    }
    const mid = A.clone().add(B).multiplyScalar(0.5);
    const lines = this._arcObj.children.filter((c) => c.isLine);
    lines.forEach((l, i) => {
      // two arcs dance between the prongs; with a hit, the third leaps ahead into the target
      const P = l.geometry.attributes.position.array;
      // (what it touched is under the crosshair, a little beyond the prongs)
      const leap = i === 2 && z.hit, fork = i > 2 && z.hit;
      let from = A, to = B;
      if (leap) { from = mid; to = z.target || V((Math.random() - 0.5) * 0.05, -0.03 + (Math.random() - 0.5) * 0.05, Math.min(-1.05, mid.z - 0.25)); }
      if (fork) {
        // off the bolt somewhere along its middle, a hand's breadth out to one side and on
        const Q = lines[2].geometry.attributes.position.array, q = 2 + Math.floor(Math.random() * 5);
        from = V(Q[q * 3], Q[q * 3 + 1], Q[q * 3 + 2]);
        const a = Math.random() * Math.PI * 2, r = 0.05 + Math.random() * 0.07;
        to = from.clone().add(V(Math.cos(a) * r, Math.sin(a) * r, -0.06));
      }
      const jag = leap ? 0.06 : 0.03;
      for (let k = 0; k < 10; k++) {
        const f = k / 9, env = Math.sin(f * Math.PI);
        P[k * 3] = lerp(from.x, to.x, f) + (Math.random() - 0.5) * jag * env;
        P[k * 3 + 1] = lerp(from.y, to.y, f) + (Math.random() - 0.5) * jag * env;
        P[k * 3 + 2] = lerp(from.z, to.z, f) + (Math.random() - 0.5) * 0.03 * env;
      }
      l.geometry.attributes.position.needsUpdate = true;
    });
    this._glow.position.copy(mid);
    this._glow.scale.setScalar(0.06 + Math.random() * 0.05);
    const k = 1 - z.t / z.dur;
    // the beads: three to a segment along each arc
    for (const L of this._beads) {
      const CA = L.core.geometry.attributes.position.array, AA = L.aura.geometry.attributes.position.array;
      let bi = 0;
      for (const li of L.arcs) {
        const P = lines[li].geometry.attributes.position.array;
        for (let j = 0; j <= 9 * L.per; j++, bi++) {
          const u = j / L.per, i0 = Math.min(9, Math.floor(u)), i1 = Math.min(9, i0 + 1), t = u - i0;
          for (let c = 0; c < 3; c++) CA[bi * 3 + c] = AA[bi * 3 + c] = P[i0 * 3 + c] * (1 - t) + P[i1 * 3 + c] * t;
        }
      }
      L.core.geometry.attributes.position.needsUpdate = L.aura.geometry.attributes.position.needsUpdate = true;
      const flick = 0.75 + Math.random() * 0.25;
      L.core.material.opacity = flick * (0.4 + 0.6 * k);
      L.aura.material.opacity = 0.5 * flick * (0.3 + 0.7 * k);
      // (the bolt is there only while it touches someone)
      L.core.visible = L.aura.visible = L.arcs[0] < 2 || !!z.hit;
    }
    lines.forEach((l, i) => { l.visible = i < 2 || !!z.hit; });
    this._arcMat.opacity = 0.9 * (0.5 + 0.5 * k);
    this._arcMat2.opacity = 1 * (0.5 + 0.5 * k);
  }

  // ------------------------------------------------------------------------------------------- per frame
  // s: {dt, moving, speed01, sprint, crouch, ads, drawn, lookDX, lookDY, bobPhase}
  update(s) {
    if (!this.w) return;
    const dt = s.dt;
    this.t += dt;
    // springs and envelopes
    this.kickV -= this.kick * 160 * dt; this.kickV *= Math.exp(-dt * 16); this.kick += this.kickV * dt;
    this.adsF = lerp(this.adsF, s.ads && !this.melee ? 1 : 0, 1 - Math.exp(-dt * 12));
    this.sprintF = lerp(this.sprintF, s.sprint && !s.ads ? 1 : 0, 1 - Math.exp(-dt * 8));
    const low = s.drawn ? 0 : 1;
    this.lowF = lerp(this.lowF ?? low, low, 1 - Math.exp(-dt * 6));
    this.spinV *= Math.exp(-dt * 1.2);
    this.spin += this.spinV * dt;
    if (this.w.parts.drum) this.w.parts.drum.rotation.x = this.spin;
    // the base hold
    const g = this.gripAt;
    const pos = g.clone();
    const up = 1 - this.adsF, rot = new THREE.Euler(this.turn[1] * up, this.turn[0] * up, this.turn[2] * up, 'YXZ');
    // aim down the sights: the sight anchor onto the axis of view
    if (this.adsF > 0.001 && this.w.anchors.sight) {
      const sp = this.w.anchors.sight.position;
      // the sight's place relative to the grip, in view space (model +X -> -Z, +Y -> +Y, +Z -> +X)
      const off = V(sp.z * this.scale, sp.y * this.scale, -sp.x * this.scale);
      const want = V(0, -0.012, -0.28).sub(off);
      pos.lerp(want, this.adsF);
    }
    // sway with the look, the bob of the walk, breathing
    const sway = this.lastSway || (this.lastSway = V());
    sway.x = lerp(sway.x, clamp(-(s.lookDX || 0) * 0.0006, -0.04, 0.04), 1 - Math.exp(-dt * 8));
    sway.y = lerp(sway.y, clamp((s.lookDY || 0) * 0.0006, -0.04, 0.04), 1 - Math.exp(-dt * 8));
    const adsK = 1 - this.adsF * 0.85;
    pos.x += sway.x * adsK; pos.y += sway.y * adsK;
    if (s.moving) { pos.x += Math.sin(s.bobPhase) * 0.012 * adsK; pos.y -= Math.abs(Math.cos(s.bobPhase)) * 0.012 * adsK; }
    pos.y += Math.sin(this.t * 1.6) * 0.003 * adsK;
    rot.z += Math.sin(this.t * 1.1) * 0.006 * adsK;
    // sprinting: swung low and turned in
    if (this.sprintF > 0.001) { pos.x -= 0.05 * this.sprintF; pos.y -= 0.08 * this.sprintF; rot.y += 0.55 * this.sprintF; rot.x -= 0.25 * this.sprintF * (this.melee ? 0 : 1); }
    // holstered: held low
    if (this.lowF > 0.001) { pos.y -= 0.12 * this.lowF; rot.x -= (this.melee ? 0.5 : 0.55) * this.lowF; rot.y += 0.2 * this.lowF; }
    // the kick
    pos.z += this.kick * 0.055 * (1 - this.adsF * 0.5);
    rot.x += this.kick * 0.09;
    // the current animation
    const A = this.anim;
    if (A) {
      A.t += dt;
      const f = clamp(A.t / A.dur);
      this._animate(A, f, pos, rot, dt);
      if (A.t >= A.dur) { if (A.kind === 'reload') this._settle(); this.anim = null; }
    }
    // the slide / bolt travelling back on a shot
    if (this.slideT !== undefined) {
      this.slideT += dt;
      const k = clamp(this.slideT / 0.09);
      const back = k < 0.5 ? k * 2 : (1 - k) * 2;
      const part = this.w.parts.slide || this.w.parts.bolt;
      if (part) part.position.x = part.userData.home.x - back * (this.w.parts.slide ? 4 : 6);
      if (k >= 1) this.slideT = undefined;
    }
    this.holder.position.copy(pos);
    this.holder.rotation.copy(rot);
    // the draw: up from below
    if (A && A.kind === 'draw') { this.holder.position.y -= (1 - ease(clamp(A.t / A.dur))) * 0.35; this.holder.rotation.x -= (1 - ease(clamp(A.t / A.dur))) * 0.8; }
    this.w.group.position.set(0, 0, 0);
    this._arms();
    // aimed through an optic: the optic out of the way and its reticle drawn; through a scope the scope is all there is
    const thru = !!this.optic && this.adsF > 0.72 && !(A && (A.kind === 'reload' || A.kind === 'jam'));
    if (this.optic) this.optic.visible = !thru;
    const scoped = thru && this.sightKind === 'scope';
    this.holder.visible = this.visible && !scoped;
    if (scoped && this.hands) this.hands.armR.group.visible = this.hands.armL.group.visible = false;
    this._reticle(thru && RETICLE[this.sightKind] ? this.sightKind : null);
    // a whip's thong hangs from the handle under its own weight (the world's down, seen from where they look), sways,
    // and follows through a crack
    if (this.lash) {
      const crack = A && A.kind === 'swing' && A.style === 'whip' ? clamp(A.t / A.dur) : -1;
      const p = s.pitch || 0;
      poseLash(this.w, this.t, crack, V(0, -Math.cos(p), Math.sin(p)), V(0, -0.05, -1));
    }
    // effects
    for (let i = this.fx.length - 1; i >= 0; i--) {
      const e = this.fx[i];
      e.t += dt;
      if (e.t >= e.dur) { if (e.obj.parent) e.obj.parent.remove(e.obj); if (e.obj.geometry) e.obj.geometry.dispose(); this.fx.splice(i, 1); continue; }
      e.update(e.t / e.dur, dt);
    }
    this._zapArcs(dt);
  }

  _animate(A, f, pos, rot, dt) {
    const w = this.w;
    if (A.kind === 'swing') {
      const st = A.style;
      if (st === 'slash' || st === 'slash2') {
        // wound up to the right and high, swept across and down to the left
        const dir = st === 'slash' ? 1 : -1;
        const k = f < 0.3 ? -ease(f / 0.3) : -1 + ease((f - 0.3) / 0.7) * 2;
        pos.x += 0.12 * k * dir; pos.y += 0.06 * (1 - Math.abs(k));
        rot.y += -0.9 * k * dir; rot.z += 0.6 * k * dir; rot.x += 0.2;
      } else if (st === 'chop') {
        // up overhead, then down hard
        const k = f < 0.35 ? ease(f / 0.35) : 1 - ease(clamp((f - 0.35) / 0.4));
        pos.y += 0.16 * k; pos.z += 0.05 * k;
        rot.x += 1.1 * k - (f > 0.35 && f < 0.75 ? 0.5 * Math.sin((f - 0.35) / 0.4 * Math.PI) : 0);
      } else if (st === 'thrust' || st === 'jab') {
        // drawn back a little, then driven forward
        const k = f < 0.25 ? -ease(f / 0.25) * 0.4 : f < 0.5 ? -0.4 + ease((f - 0.25) / 0.25) * 1.4 : 1 - ease((f - 0.5) / 0.5);
        pos.z -= 0.16 * k; pos.y += 0.02 * k;
        rot.x -= 0.1 * k;
      } else if (st === 'whip') {
        // the arm comes up and back, then snaps forward and down
        // (snapping down a little past where it started, and back)
        const k = f < 0.35 ? ease(f / 0.35) : f < 0.6 ? 1 - 1.3 * ease((f - 0.35) / 0.25) : -0.3 * (1 - ease((f - 0.6) / 0.4));
        pos.y += 0.12 * k; pos.z += 0.06 * k;
        rot.x += 0.9 * k;
      }
      return;
    }
    if (A.kind === 'jam') {
      // a look at it, a slap, the slide worked
      const k = Math.sin(f * Math.PI);
      rot.z += 0.6 * k; rot.y += 0.25 * k; pos.y += 0.03 * k;
      if (w.parts.slide && f > 0.55 && f < 0.8) w.parts.slide.position.x = w.parts.slide.userData.home.x - Math.sin((f - 0.55) / 0.25 * Math.PI) * 4;
      return;
    }
    if (A.kind !== 'reload') return;
    // the reload (what happens when is reload.js's): the weapon turned to show its feed; the other hand does the work (_arms)
    const feed = A.feed;
    const R = reloadAt(feed, f, A.n, !!w.parts.mag, this.R);
    for (const k of reloadSounds(feed, A.f0 ?? -1, f, A.n)) {
      if (k === 'test') { this.zap = { t: 0, dur: 0.24, hit: false, target: null }; if (this.onSound) this.onSound('shock'); continue; }   // (the trigger touched, to see the prongs crackle)
      if (this.onSound) this.onSound(k);
      if (k === 'empties') for (let i = 0; i < trips(feed, A.n); i++) this._vmCasing(feed === 'break' ? 'shell' : 'brass', feed === 'break' ? 'magwell' : 'cylAxis', feed === 'break' ? V(0.25 + Math.random() * 0.3, 1.1 + Math.random() * 0.4, 0.9 + Math.random() * 0.3) : V(-0.35 + Math.random() * 0.3, 0.1, 0.1));
    }
    A.f0 = f;
    const t = R.tip, pist = feed === 'mag' && !this.twoHand;
    if (feed === 'battery') {
      // a prod's battery is in its butt, by the hand: the prod turned across you, butt to the other hand
      rot.y -= 1.05 * t; rot.x += 0.18 * t; rot.z += 0.12 * t;
      pos.x -= 0.05 * t; pos.y += 0.09 * t; pos.z -= 0.07 * t;
    } else if (feed === 'break') {
      // the stock tucked under the arm, the barrels dropped, the open chambers looking up at you
      rot.x += 0.24 * t; rot.z -= 0.16 * t;
      pos.x -= 0.07 * t; pos.y += 0.02 * t; pos.z -= 0.04 * t;
    } else {
      // rolled toward the other hand, as one does, so the well is open to it and in view (a pistol, whose magazine goes in at
      // the foot of its grip, held up as well)
      rot.z += (feed === 'cylinder' ? -0.45 : pist ? -0.6 : -0.42) * t;
      rot.x += (pist ? 0.5 : 0.25) * t;
      pos.y += (pist ? 0.15 : feed === 'cylinder' ? 0.07 : 0.05) * t;
      pos.x -= (pist ? 0.07 : 0.04) * t;
    }
    // stood on its butt to load at the muzzle: the mouth of it before you
    if (R.up) { rot.x += 1.12 * R.up; pos.x -= 0.12 * R.up; pos.y -= (this.twoHand ? 0.2 : 0.06) * R.up; pos.z -= 0.1 * R.up; }
    const P = w.parts;
    if (P.mag) {
      const home = P.mag.userData.home;
      P.mag.visible = !R.gone;
      if (R.has !== 'mag') P.mag.position.set(home.x, home.y + this.magWay * R.drop, home.z);       // (in the hand: _arms puts it there)
    }
    if (P.cyl) { P.cyl.position.z = P.cyl.userData.home.z - R.out * 6.5; P.cyl.rotation.x = R.turn; }
    if (P.brk) P.brk.rotation.z = -0.62 * R.open;
    if (P.rod) P.rod.visible = R.has !== 'rod';
    const act = feed === 'tube' ? P.pump : P.bolt || P.slide;
    if (act) act.position.x = act.userData.home.x - R.rack * (feed === 'tube' ? 6 : 5);
    void dt;
  }

  // every moving part back where it belongs (a reload done, or cut short)
  _settle() {
    if (!this.w) return;
    for (const p of Object.values(this.w.parts)) {
      if (!p.userData.home || (this.w.lash && this.w.lash.includes(p))) continue;
      p.position.copy(p.userData.home); p.visible = true;
      if (p !== this.w.parts.drum) p.rotation.set(0, 0, 0);
    }
  }

  // the hands on the weapon and the arms behind them: the right on the grip; the left on the fore-end, cupped round the other on a
  // pistol, at the feed and away out of view while it reloads
  _arms() {
    const w = this.w, H = this.hands, A = this.anim, G = w.group;
    if (!H) return;
    this.root.updateMatrixWorld(true);
    const two = this.twoHand, busy = A && A.kind === 'reload', rl = busy ? this.R : null;
    // where the left is when it is at rest (or nowhere: a one-handed blade's is down at your side)
    const fa = w.anchors.foreFP || w.anchors.fore;
    let fore = two && fa ? fa.getWorldPosition(new THREE.Vector3()) : !this.melee ? G.localToWorld(V(...CUP)) : busy ? V(-0.3, -0.62, -0.18) : null, at = 'rest';
    if (rl) {
      const a = this._place(rl.a, rl, fore), b = rl.b === rl.a ? a : this._place(rl.b, rl, fore);
      fore = a.clone().lerp(b, rl.u);
      at = rl.u < 0.5 ? rl.a : rl.b;
      // the magazine in the hand goes where the hand goes
      const mag = w.parts.mag;
      if (rl.has === 'mag' && mag) { mag.position.copy(G.worldToLocal(fore.clone())); mag.position.y -= this._grab(); }
    }
    const rake = w.asset.rake ?? -0.36, on = this.visible;
    H.R.group.position.copy(w.anchors.grip.position); turnFist(H.R.group.quaternion, this.melee ? 'x' : 'y', this.melee ? 0 : rake);
    this._forearm(H.armR, H.R, on, two && !this.melee && rake < -0.6 ? ELBOW_STOCK : ELBOW_R);
    // the left: under the fore-end at rest, a fist about anything else
    const rest = at === 'rest' || at === undefined, lies = rest && two && !this.melee && !w.asset.fore, h = lies ? H.U : H.L;
    H.U.group.visible = H.L.group.visible = false;
    H.armL.group.visible = false;
    if (fore) {
      h.group.visible = on;
      h.group.position.copy(G.worldToLocal(fore.clone()));
      if (lies) h.group.quaternion.identity();
      else if (rest) turnFist(h.group.quaternion, this.melee ? 'x' : two ? w.asset.fore : 'y', two ? 0 : rake, true);
      else turnFist(h.group.quaternion, rl && (rl.has === 'rod' || rl.has === 'round') ? 'x' : 'y', 0, true);
      // (busy at a feed, the forearm comes in from the side and below, not from beside the eye: the work stays in view)
      this._forearm(H.armL, h, on, busy ? ELBOW_FEED : two && (this.melee || w.asset.fore === 'z') ? ELBOW_WIDE : ELBOW_L);
    }
    // what that hand is bringing: the round, the powder, the ball, the ramrod, the cell
    const has = rl && fore ? rl.has : null;
    this._prop(has === 'round' ? (A.feed === 'cylinder' ? 'one:round' : 'one:shell') : has === 'powder' || has === 'rod' ? 'one:' + has
      : has === 'load' ? this.spec.st.ammo : null, fore, has, rl);
  }

  // a forearm from a hand's wrist back toward where its elbow is
  _forearm(arm, hand, on, elbow) {
    arm.group.visible = on;
    if (!on) return;
    hand.group.updateWorldMatrix(true, true);
    hand.anchors.wrist.getWorldPosition(arm.group.position);
    arm.group.quaternion.setFromUnitVectors(X_BACK, _d.copy(elbow).normalize());
  }

  // where the other hand goes, by reload.js's names for the places, in view space
  _place(name, R, rest) {
    const w = this.w, A = w.anchors, G = w.group;
    const well = () => (A.magwell || A.fore || A.grip).getWorldPosition(new THREE.Vector3());
    if (name === 'belt') return V(-0.12, -0.42, -0.2);
    if (name === 'well') return well();
    if (name === 'mouth') {
      // (what is poured in is held beside the muzzle; the rod right over it)
      const m = (A.muzzle || A.tip || A.grip).position;
      return G.localToWorld(V(m.x + R.lift, m.y, m.z)).add(R.has === 'rod' ? V(0, 0, 0) : V(-0.07, 0, 0));
    }
    if (name === 'mag') {
      const mag = w.parts.mag;
      if (!mag) return well();
      const h = mag.userData.home;
      return G.localToWorld(V(h.x, h.y + this.magWay * (Math.min(14, R.drop) - Math.min(0, R.lift)) + this._grab(), h.z));
    }
    return rest ? rest.clone() : this.melee ? V(-0.3, -0.62, -0.18) : well();
  }

  // where on the magazine it is held (texels up or down from the well)
  _grab() { return A_GRAB[this.anim && this.anim.feed] ?? (this.magWay * (this.twoHand ? 7 : 1.5)); }

  // the ammunition in the left hand (ammo.js), at `at` in view space - or none.  A round and the ramrod point the way the
  // barrel does; the powder horn is tipped over the muzzle to pour
  _prop(k, at, has, R) {
    if (k && !ammoSpec(k)) k = null;
    if (this.propKey !== k) {
      if (this.propObj) { this.root.remove(this.propObj); this.propObj.userData.free(); this.propObj = null; }
      this.propKey = k;
      if (k) {
        this.propObj = ammoMesh(k, { 'one:shell': 0.062, 'one:round': 0.046, 'one:rod': 47 * this.scale, 'one:powder': 0.12, lead_shot: 0.08 }[k] || 0.1);
        this.root.add(this.propObj);
      }
    }
    const o = this.propObj;
    if (!o || !at) return;
    o.position.copy(at);
    if (has === 'round' || has === 'rod') {
      this.w.group.getWorldQuaternion(o.quaternion).multiply(Q_NOSE);
      if (has === 'round') o.position.add(V(0.02, 0.045, -0.01));
    } else if (has === 'powder') { o.position.add(V(0.03, 0.035, 0.03)); o.rotation.set(0, 0.4, 0.25 - 2.3 * R.pour); }
    else if (A_MOUTH.has(R.a) || A_MOUTH.has(R.b)) { o.position.add(V(0.03, 0.03, 0.03)); o.rotation.set(0.5, 0.5, -0.9 * (R.b === 'mouth' ? R.u : 0)); }       // (the shot pouch, tipped over the muzzle)
    else { o.position.add(V(0.03, 0.055, 0.01)); o.rotation.set(0.35, 0.5, 0.2); }
  }

  dispose() {
    this._hands(false);
    if (this.w) this.w.dispose();
    this.w = null;
  }
}
