// People as blocky, skin-textured figures in the style of Minecraft player models.
//
// The body is built from boxes on a joint hierarchy: head, chest, waist and hips (the torso is split so
// it can bend and so adult women get a waist and hips), upper and lower arms and legs (so elbows and knees
// bend), and an outer-layer box over every part. Three body forms: classic (4 px arms), slim (3 px arms,
// the "thin" skin model) and skinny (thinner arms and legs); the Skinnier display option steps everyone
// down one form. Adult women get a narrower waist, wider hips, a modest bust box and a small thigh gap;
// children keep child proportions (a large head, short limbs, no adult shaping).
//
// 3D pieces come from the skin painter: hair (curtains, locks, tails, buns, braids), hats, glasses,
// shoes, puffed sleeves, hoods and skirts. Skirts, dresses, coat tails and aprons are tapered tubes whose
// hems the legs push forward when walking and that drape over the lap when sitting.
//
// Animation: gaits (a softer, swaying walk for women), work, poses, idle variety, dances, crouching,
// ducking under low openings, sitting, sleeping, falling; look-at with neck limits and eyes that follow
// the target; blinking, expressions and talking on the face; feet planted on steps; hair that sways.
//
// The Hollow (docs/hollow.md): one of them in its true form (app.alien: hollow/alien.js) keeps this skeleton with its
// caste's proportions, a carapace painted by skin.js with a glow map (glowShadedMaterial), the face of face.js
// AlienFace, its stance, and a cloak (snapshot cloak); a Mask wearing its face (app.mask) stares and blinks oddly and its
// eyes catch a green glint in the dark (MaskTells, the glint quads). A captive held in one of their devices (snapshot
// pose 'hold' and hold: hollow/poses.js) is posed by the device; the Thrall Crown (snapshot crown), the hive mark (mark)
// and the tow tether's throat clamp (lead) are drawn on her (setCrown, setMark, setClamp; crownPoint, collarPoint and
// gripPoint give tether.js its ends).
//
// The Hollow at work (CLIENT 7, hollow/chores.js): a unit whose snapshot says it tends a device (tend {k, j, at}, anim
// 'work') is posed by its chore - the hub's service target (s.tendT, entities.js: where on the device and how) or, for a
// place no device answers for (a gullet, a vault), a point at the chore's anchor - in the job's own style, with its prop
// (an item, or one of the hive's tools: setTool), the legs together; the caste's hunch is added after. Its chore's state
// (this.chore: the style, the cycle) is what a device's frame times its reaction to. A hushed woman walking a Carillon
// call (s.called) walks dazed: shorter steps, arms close, the head bowed, the eyes half-lidded.
//
// An android (app.android: docs/androids.md) is one of these too, with another body: `new HumanModel(app)` makes the
// AndroidModel of android/model.js (it registers itself here: this file knows nothing of it), which keeps this skeleton
// and everything update() does with it, and says through `this.andr` what a machine does otherwise (android/moves.js: its
// own work and gaits, how its servos move).
import * as THREE from 'three';
import { paintSkin, partLayout, boxFaces, AU } from './skin.js';
import { FaceRig, AlienFace } from './face.js';
import { makeItemMesh } from './itemmesh.js';
import { clamp, lerp, angleDiff, hexToRgb } from './util.js';
import { displayPose } from './display_pose.js';
import { alienLook, alienBody, alienPosture, isMaskApp, MaskTells, darkness, HOLLOW_GREEN } from './hollow/alien.js';
import { holdPose, holdGroup, holdOf, holdSpeed, holdLying, poseOf } from './hollow/poses.js';
import { chorePose, choreArms, choreDrop, CHORE_TOOLS, NEAR_FACE, TIP_POUR, TIP_CRATE } from './hollow/chores.js';
import { NpcArms } from './weapons/npcweapon.js';            // weapons in hand and holstered (weapons/)
import { BodyReact, skinAt, limbAt } from './weapons/reactions.js';  // how their body takes a blow, and what is left of it after
import { Fall, rayJoints } from './weapons/fall.js';                    // going down, lying there, getting up again
import { ablazePose, weaponPose, pronePose } from './weapons/poses.js';            // what else a body does about weapons
import { paintMarks, soak, singe, PARTS as MARKED } from './weapons/marks.js';            // bruises, welts, burns, wounds and scars on the skin, what clothes have soaked up
import { VoltBody } from './weapons/volt.js';                // a Display Stand's current through them
import { Gait, legTo } from './gait.js';                    // the walk: the feet planted under them whichever way they go

const BLOODY_NOSE = Object.freeze({ f: 'n' }), BLOODY_MOUTH = Object.freeze({ f: 'm' });
const sstep = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// display options from Settings
export const PERSON_OPTS = { skinny: false };

// People are lit like Minecraft entities rather than by the scene lights: faces toward the viewer and
// upward are bright, sides and undersides darker, all scaled by the light level where the person stands
// (setLight). Colours stay saturated in daylight and fall off in shade and at night.
// the world's light, shared by every person's material (env.js sets it each frame): sun/moon direction and colour,
// sky colour, and how strongly direct light falls (0 indoors-ish / overcast .. 1 clear noon)
export const PERSON_LIGHT = {
  uSunDir: { value: new THREE.Vector3(-0.35, 0.8, 0.45).normalize() },
  uSunColor: { value: new THREE.Color(1.0, 0.95, 0.88) },
  uAmbColor: { value: new THREE.Color(0.78, 0.84, 0.95) },
  uDirect: { value: 0.75 },
};
export function shadedMaterial(params) {
  const m = new THREE.MeshBasicMaterial(Object.assign({ alphaTest: 0.5 }, params));
  const uLight = { value: 1 }, uTorch = { value: 0 }, uRot = { value: 0 };
  m.userData.uLight = uLight;
  m.userData.uTorch = uTorch;
  m.userData.uRot = uRot;
  m.onBeforeCompile = (sh) => {
    sh.uniforms.uLight = uLight;
    sh.uniforms.uTorch = uTorch;
    sh.uniforms.uRot = uRot;
    Object.assign(sh.uniforms, PERSON_LIGHT);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWN;\nvarying vec3 vWP;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvWN = normalize( mat3( modelMatrix ) * normal );\nvWP = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWN;\nvarying vec3 vWP;\nuniform float uLight;\nuniform float uTorch;\nuniform float uRot;\nuniform vec3 uSunDir;\nuniform vec3 uSunColor;\nuniform vec3 uAmbColor;\nuniform float uDirect;')
      .replace('#include <map_fragment>', `#include <map_fragment>
      {
        // a body after death: the colour drains to a dull grey over the days (skin and clothes alike)
        float grey = dot( diffuseColor.rgb, vec3( 0.3, 0.55, 0.15 ) );
        vec3 dead = vec3( grey * 0.86, grey * 0.9, grey * 0.84 ) * ( 1.0 - 0.3 * uRot );
        diffuseColor.rgb = mix( diffuseColor.rgb, dead, clamp( uRot, 0.0, 1.0 ) * 0.92 );
      }
      {
        // soft, modern character light that matches the world: cool sky light from above, warm sun wrapping
        // gently round the form, and a faint rim of light on the silhouette
        vec3 n = normalize( vWN );
        vec3 v = normalize( cameraPosition - vWP );
        float hemi = 0.72 + 0.28 * n.y;
        float wrap = clamp( ( dot( n, uSunDir ) + 0.35 ) / 1.35, 0.0, 1.0 );
        vec3 sky = uAmbColor * hemi;
        vec3 sun = uSunColor * wrap * wrap * uDirect;
        // keep a little face-to-face contrast even in flat light so the blocky form reads
        float form = 0.9 + 0.1 * max( dot( n, normalize( v + vec3( 0.0, 0.6, 0.0 ) ) ), 0.0 );
        vec3 lit = ( sky * ( 1.0 - 0.45 * uDirect ) + sun * 0.85 ) * form;
        // lit by lamps and fires: warm light from all round instead of sky and sun
        lit = mix( lit, vec3( 1.08, 0.86, 0.6 ) * ( 0.8 + 0.2 * hemi ) * form, uTorch );
        float rim = pow( 1.0 - max( dot( n, v ), 0.0 ), 3.0 ) * 0.22 * ( 0.4 + 0.6 * uDirect );
        diffuseColor.rgb = diffuseColor.rgb * min( lit, vec3( 1.25 ) ) * uLight + rim * uSunColor * uLight * 0.6;
        diffuseColor.rgb = diffuseColor.rgb / ( 1.0 + 0.22 * max( diffuseColor.rgb - 0.62, 0.0 ) );
      }`);
  };
  m.customProgramCacheKey = () => 'person-shaded-v3';
  return m;
}

// The true form's material (hollow/alien.js): the person's, plus - after the lighting, so night never dims them - the
// glow map (its veins and eyes; uGlow its strength), a glossy highlight of the sun on the black chitin, and the cloak:
// uCloak fades the body to almost nothing but a rim of bent light, an additive fresnel edge with slow waves running
// along it (a smooth wave in space and time, never a flicker); uShim is that rim alone, faint, on a Stalker. One program
// for every alien (its own cache key: the plain person program must never be reused for it, nor it for them).
export function glowShadedMaterial(params, glowTex, look) {
  const m = shadedMaterial(params);
  const rgb = hexToRgb((look && look.hue) || HOLLOW_GREEN);
  const u = { uGlowMap: { value: glowTex }, uGlow: { value: 1 }, uCloak: { value: 0 }, uShim: { value: (look && look.shimmer) || 0 },
    uHue: { value: new THREE.Color(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255) }, uTime: { value: 0 }, uGloss: { value: 0.55 } };
  Object.assign(m.userData, u);
  const base = m.onBeforeCompile;
  m.onBeforeCompile = (sh) => {
    base(sh);
    Object.assign(sh.uniforms, u);
    sh.fragmentShader = sh.fragmentShader
      .replace('uniform float uRot;', 'uniform float uRot;\nuniform sampler2D uGlowMap;\nuniform float uGlow;\nuniform float uCloak;\nuniform float uShim;\nuniform vec3 uHue;\nuniform float uTime;\nuniform float uGloss;')
      .replace('#include <alphatest_fragment>', `#include <alphatest_fragment>
      {
        vec3 n = normalize( vWN );
        vec3 v = normalize( cameraPosition - vWP );
        // glossy chitin: most of a person's soft rim taken back (on black it reads as dust), the sun caught sharply instead
        float rim0 = pow( 1.0 - max( dot( n, v ), 0.0 ), 3.0 ) * 0.22 * ( 0.4 + 0.6 * uDirect );
        diffuseColor.rgb = max( diffuseColor.rgb - rim0 * uSunColor * uLight * 0.42, 0.0 );
        float sp = pow( max( dot( reflect( -uSunDir, n ), v ), 0.0 ), 18.0 ) * uDirect * uGloss * ( 1.0 - uRot );
        diffuseColor.rgb += uSunColor * sp * uLight;
        // the veins and the eyes, unlit (a little calmer in broad light, where the eye expects less of them)
        diffuseColor.rgb += texture2D( uGlowMap, vMapUv ).rgb * uGlow * ( 1.12 - 0.4 * min( uLight, 1.0 ) ) * ( 1.0 - 0.85 * uCloak );
        // the cloak: the body gone but for a rim of bent light, slow waves running along it (+-22 %, a quarter hertz)
        float fr = pow( 1.0 - abs( dot( n, v ) ), 2.2 );
        float wave = 0.82 + 0.18 * sin( vWP.y * 7.0 + vWP.x * 3.0 + vWP.z * 2.0 - uTime * 1.6 );
        float rim = fr * wave * max( uCloak, uShim );
        diffuseColor.rgb = mix( diffuseColor.rgb, diffuseColor.rgb * 0.2, uCloak ) + uHue * rim * 0.5;
        diffuseColor.a *= mix( 1.0, 0.05 + 0.75 * fr * wave, uCloak );
      }`);
  };
  m.customProgramCacheKey = () => 'person-shaded-v3-glow';
  return m;
}
export function setPersonOptions(o) { Object.assign(PERSON_OPTS, o || {}); }

// shared pieces of the Hollow's gear (never freed with a model: userData.shared)
const GEAR = {};
function gearPlane(w, h) {
  const k = 'p' + w + ',' + h;
  if (!GEAR[k]) { GEAR[k] = new THREE.PlaneGeometry(w, h); GEAR[k].userData.shared = true; }
  return GEAR[k];
}
// the hive's sigil (the mark burnt into the back of a captive's left hand): 8 x 8, white on clear, tinted by its material
const SIGIL = ['..XXXX..', '.X.XX.X.', 'X..XX..X', 'XXX..XXX', 'X..XX..X', 'X.X..X.X', '.X....X.', '..XXXX..'];
function sigilTexture() {
  if (GEAR.sigil) return GEAR.sigil;
  const c = document.createElement('canvas');
  c.width = c.height = 8;
  const g = c.getContext('2d'), img = g.createImageData(8, 8);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) {
    const i = (y * 8 + x) * 4, on = SIGIL[y][x] === 'X';
    img.data[i] = img.data[i + 1] = img.data[i + 2] = 255; img.data[i + 3] = on ? 255 : 0;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.magFilter = THREE.NearestFilter; t.minFilter = THREE.NearestFilter; t.generateMipmaps = false;
  t.colorSpace = THREE.SRGBColorSpace;
  t.isShared = true;
  return (GEAR.sigil = t);
}
// boxes merged into one geometry (a mesh, a draw call): [{s: [w, h, d], m: Matrix4}], position and normal only
function mergeBoxes(list) {
  const pos = [], nor = [], idx = [];
  for (const b of list) {
    const g = new THREE.BoxGeometry(b.s[0], b.s[1], b.s[2]).applyMatrix4(b.m);
    const base = pos.length / 3;
    for (const v of g.attributes.position.array) pos.push(v);
    for (const v of g.attributes.normal.array) nor.push(v);
    for (const i of g.index.array) idx.push(base + i);
    g.dispose();
  }
  const out = new THREE.BufferGeometry();
  out.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  out.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  out.setIndex(idx);
  out.computeBoundingSphere();
  out.userData.shared = true;
  return out;
}
const at = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z);
// The Thrall Crown's two geometries (head pixels) for a grip (0..1 in tenths): a band of chitin round the skull with a
// glowing seam; nine spines round the back and sides (none over the face), leaning out at the tips - the harder the
// grip, the closer they lie - each with a glowing edge and tip; a ribbed plate down the nape with a seam, and the plug.
function crownGeometry(grip) {
  const k = 'crown' + grip;
  if (GEAR[k]) return GEAR[k];
  const body = [], light = [];
  const W = 9.2, T = 0.7, Y = 5.6;
  for (const [sx, sz, w, d] of [[0, -1, W, T], [0, 1, W, T], [-1, 0, T, W], [1, 0, T, W]]) {
    body.push({ s: [w, 1.1, d], m: at(sx * (W / 2 - T / 2), Y, sz * (W / 2 - T / 2)) });
    light.push({ s: [w + 0.1, 0.22, d + 0.1], m: at(sx * (W / 2 - T / 2), Y, sz * (W / 2 - T / 2)) });
  }
  const lean = 0.55 - 0.4 * grip;
  for (let i = 0; i < 9; i++) {
    const a = -Math.PI * 0.7 + (i / 8) * Math.PI * 1.4;                     // from one temple round the back to the other
    // its root on the band, turned to face outward, tilted about its own x (its local +z is away from the skull)
    const root = at(Math.sin(a) * (W / 2 - 0.1), Y + 0.4, Math.cos(a) * (W / 2 - 0.1))
      .multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(lean, a, 0, 'YXZ')));
    const len = i % 2 ? 3.0 : 3.9;
    body.push({ s: [0.7, len, 0.7], m: root.clone().multiply(at(0, len / 2, 0)) });
    light.push({ s: [0.26, len * 0.82, 0.26], m: root.clone().multiply(at(0, len * 0.45, 0.42)) });
    light.push({ s: [0.4, 0.4, 0.4], m: root.clone().multiply(at(0, len + 0.1, 0)) });
  }
  body.push({ s: [3.0, 5.4, 0.8], m: at(0, 1.5, 4.55) });
  for (let r = 0; r < 5; r++) body.push({ s: [3.6, 0.45, 1.15], m: at(0, 3.8 - r * 1.15, 4.6) });
  body.push({ s: [1.8, 1.3, 1.5], m: at(0, -1.4, 4.7) });
  light.push({ s: [0.3, 5.0, 0.25], m: at(0, 1.5, 5.0) }, { s: [1.0, 0.3, 1.6], m: at(0, -1.0, 4.7) });
  return (GEAR[k] = [mergeBoxes(body), mergeBoxes(light)]);
}
// the throat clamp's two geometries: a collar of chitin low on the throat with a green seam, a socket at the front
const CLAMP_W = 9.4, CLAMP_Y = 0.3;
function clampGeometry() {
  if (GEAR.clamp) return GEAR.clamp;
  const body = [], light = [];
  const W = CLAMP_W, T = 0.65, y = CLAMP_Y;
  for (const [sx, sz, w, d] of [[0, -1, W, T], [0, 1, W, T], [-1, 0, T, W], [1, 0, T, W]]) {
    body.push({ s: [w, 1.3, d], m: at(sx * (W / 2 - T / 2), y, sz * (W / 2 - T / 2)) });
    light.push({ s: [w + 0.12, 0.24, d + 0.12], m: at(sx * (W / 2 - T / 2), y, sz * (W / 2 - T / 2)) });
  }
  body.push({ s: [1.6, 1.5, 0.9], m: at(0, y - 0.3, -W / 2 - 0.5) });
  light.push({ s: [1.0, 0.3, 1.0], m: at(0, y - 1.1, -W / 2 - 0.5) });
  return (GEAR.clamp = [mergeBoxes(body), mergeBoxes(light)]);
}
const glowMaterial = (hex, opacity = 1, map = null) => new THREE.MeshBasicMaterial({ color: hex, map, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false });
// a soft round spot (a glint's halo): 16 x 16, white, its alpha falling off from the middle
function haloTexture() {
  if (GEAR.halo) return GEAR.halo;
  const c = document.createElement('canvas');
  c.width = c.height = 16;
  const g = c.getContext('2d'), img = g.createImageData(16, 16);
  for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) {
    const r = Math.hypot(x - 7.5, y - 7.5) / 7.5, i = (y * 16 + x) * 4;
    img.data[i] = img.data[i + 1] = img.data[i + 2] = 255;
    img.data[i + 3] = Math.round(255 * Math.max(0, 1 - r) ** 2);
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.isShared = true;
  return (GEAR.halo = t);
}
// The hive's tools a unit holds at its work (hollow/chores.js CHORE_TOOLS; CLIENT 7.1), each two shared geometries in
// metres in the right grip's frame (the forearm runs down -y from it): its body and its glowing part. A bone rod 0.35 m
// long with a glowing tip (the wand), a curved bone hook, a flat chitin blade on a short haft (the scraper), a ribbed
// chitin canister 0.25 m long held upright across the fist, a ribbed crate of goods held before the body in both hands.
const TOOL_SET = new Set(CHORE_TOOLS);
const TOOL_COL = { wand: 0xd6cbb0, hook: 0xcfc3a6, scraper: 0x2b2731, canister: 0x2a2630, crate: 0x302a2c };
const GLOW_TOOL = 0.9;          // a tool's glowing part at full light
// (scratch of _bothHands: a crate's or a canister's axes, its place, and their matrices)
const BX = new THREE.Vector3(), BF = new THREE.Vector3(), BU = new THREE.Vector3(), BY = new THREE.Vector3(), BZ = new THREE.Vector3(), BO = new THREE.Vector3(),
  BO1 = new THREE.Vector3(), BM = new THREE.Matrix4(), BN = new THREE.Matrix4(), BQ = new THREE.Quaternion();
function toolGeometry(name) {
  const k = 'tool:' + name;
  if (GEAR[k]) return GEAR[k];
  const body = [], light = [];
  const rot = (x, y, z, ax, ay = 0, az = 0) => at(x, y, z).multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(ax, ay, az)));
  if (name === 'wand') {
    body.push({ s: [0.022, 0.36, 0.022], m: at(0, -0.14, 0) });
    for (const y of [0.02, -0.1, -0.22]) body.push({ s: [0.032, 0.014, 0.032], m: at(0, y, 0) });           // knuckles of bone
    light.push({ s: [0.03, 0.035, 0.03], m: at(0, -0.335, 0) }, { s: [0.012, 0.2, 0.012], m: at(0, -0.2, -0.012) });
  } else if (name === 'hook') {
    body.push({ s: [0.024, 0.3, 0.024], m: at(0, -0.12, 0) });
    // the hook: three segments curling forward and back up
    body.push({ s: [0.022, 0.07, 0.022], m: rot(0, -0.285, -0.022, -0.9) });
    body.push({ s: [0.02, 0.07, 0.02], m: rot(0, -0.3, -0.075, Math.PI / 2) });
    body.push({ s: [0.018, 0.06, 0.018], m: rot(0, -0.27, -0.11, 0.9 + Math.PI / 2) });
    light.push({ s: [0.012, 0.012, 0.012], m: at(0, -0.245, -0.125) });
  } else if (name === 'scraper') {
    body.push({ s: [0.024, 0.13, 0.024], m: at(0, -0.04, 0) });
    body.push({ s: [0.1, 0.15, 0.008], m: at(0, -0.18, -0.006) });
    for (const y of [-0.13, -0.18, -0.23]) body.push({ s: [0.104, 0.008, 0.012], m: at(0, y, -0.006) });     // its ribs
    light.push({ s: [0.104, 0.006, 0.01], m: at(0, -0.257, -0.006) });                                      // the honed edge
  } else if (name === 'canister') {
    body.push({ s: [0.085, 0.085, 0.25], m: at(0, -0.01, -0.04) });
    for (const z of [-0.14, -0.06, 0.02, 0.07]) body.push({ s: [0.1, 0.1, 0.016], m: at(0, -0.01, z) });    // ribs round it
    body.push({ s: [0.05, 0.05, 0.03], m: at(0, -0.01, -0.18) });                                           // its stopper
    light.push({ s: [0.09, 0.09, 0.006], m: at(0, -0.01, -0.163) });                                        // a seam of the hive's light
  } else {                                                                                                  // crate
    body.push({ s: [0.36, 0.25, 0.27], m: at(-0.13, -0.04, -0.08) });
    for (const x of [-0.27, -0.13, 0.01]) body.push({ s: [0.03, 0.27, 0.29], m: at(x, -0.04, -0.08) });
    light.push({ s: [0.37, 0.006, 0.28], m: at(-0.13, 0.087, -0.08) });
  }
  return (GEAR[k] = [mergeBoxes(body), light.length ? mergeBoxes(light) : null]);
}

// ----------------------------------------------------------------------------- geometry
const EPS = 0.004;     // keep UVs a hair inside their texels so nearest sampling never bleeds
class Geo {
  constructor() { this.p = []; this.n = []; this.uv = []; this.ix = [[], []]; }
  quad(TL, TR, BR, BL, rect, group = 0, uv01) {
    const base = this.p.length / 3;
    const ax = BL[0] - TL[0], ay = BL[1] - TL[1], az = BL[2] - TL[2];
    const bx = TR[0] - TL[0], by = TR[1] - TL[1], bz = TR[2] - TL[2];
    let nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
    const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl;
    this.p.push(TL[0], TL[1], TL[2], TR[0], TR[1], TR[2], BR[0], BR[1], BR[2], BL[0], BL[1], BL[2]);
    for (let i = 0; i < 4; i++) this.n.push(nx, ny, nz);
    let u0, v0, u1, v1;
    if (uv01) [u0, v0, u1, v1] = uv01;
    else {
      const e = EPS * Math.sign(rect[2] || 1), f = EPS * Math.sign(rect[3] || 1);
      u0 = (rect[0] + e) / AU; u1 = (rect[0] + rect[2] - e) / AU; v0 = 1 - (rect[1] + f) / AU; v1 = 1 - (rect[1] + rect[3] - f) / AU;
    }
    this.uv.push(u0, v0, u1, v0, u1, v1, u0, v1);
    this.ix[group].push(base + 3, base + 2, base + 1, base + 3, base + 1, base);
  }
  // an axis-aligned box centred at c (or rotated by rot about its centre), faces mapped to atlas rects
  box(c, s, F, opts = {}) {
    const hw = s[0] / 2, hh = s[1] / 2, hd = s[2] / 2;
    const x0 = -hw, x1 = hw, y0 = -hh, y1 = hh, z0 = -hd, z1 = hd;
    let tf = (v) => [v[0] + c[0], v[1] + c[1], v[2] + c[2]];
    if (opts.rot) {
      const m = new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(opts.rot[0], opts.rot[1], opts.rot[2]));
      const e = m.elements;
      tf = (v) => [e[0] * v[0] + e[4] * v[1] + e[8] * v[2] + c[0], e[1] * v[0] + e[5] * v[1] + e[9] * v[2] + c[1], e[2] * v[0] + e[6] * v[1] + e[10] * v[2] + c[2]];
    }
    const FACES = {
      front: [[x1, y1, z0], [x0, y1, z0], [x0, y0, z0], [x1, y0, z0]],
      back: [[x0, y1, z1], [x1, y1, z1], [x1, y0, z1], [x0, y0, z1]],
      right: [[x1, y1, z1], [x1, y1, z0], [x1, y0, z0], [x1, y0, z1]],
      left: [[x0, y1, z0], [x0, y1, z1], [x0, y0, z1], [x0, y0, z0]],
      top: [[x1, y1, z1], [x0, y1, z1], [x0, y1, z0], [x1, y1, z0]],
      bottom: [[x1, y0, z0], [x0, y0, z0], [x0, y0, z1], [x1, y0, z1]],
    };
    for (const name of ['front', 'back', 'right', 'left', 'top', 'bottom']) {
      if (!F[name] || (opts.skip && opts.skip.includes(name))) continue;
      const q = FACES[name].map(tf);
      const grp = opts.group && opts.group[name] !== undefined ? opts.group[name] : 0;
      const uv01 = opts.uv01 && opts.uv01[name];
      this.quad(q[0], q[1], q[2], q[3], F[name], grp, uv01);
      if (opts.inside) this.quad(q[1], q[0], q[3], q[2], F[name], grp, uv01);
    }
  }
  empty() { return this.p.length === 0; }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.uv, 2));
    const idx = this.ix[0].concat(this.ix[1]);
    g.setIndex(idx);
    if (this.ix[1].length) { g.addGroup(0, this.ix[0].length, 0); g.addGroup(this.ix[0].length, this.ix[1].length, 1); }
    g.computeBoundingSphere();
    return g;
  }
}

// faces of the rows r0..r1 of a part (split limbs and torso segments)
function segFaces(part, layer, r0, r1) {
  const [u, v] = part[layer];
  const { w, h, d } = part;
  const hh = r1 - r0;
  return {
    right: [u, v + d + r0, d, hh], front: [u + d, v + d + r0, w, hh], left: [u + d + w, v + d + r0, d, hh], back: [u + 2 * d + w, v + d + r0, w, hh],
    top: r0 === 0 ? [u + d, v, w, d] : [u + d, v + d + r0, w, 0.5],
    bottom: r1 >= h ? [u + d + w, v, w, d] : [u + d, v + d + r1 - 0.5, w, 0.5],
  };
}

// ----------------------------------------------------------------------------- skirts
// A tapered tube whose lower rings follow the legs: waist and hem, and for a long one two more, above the knees and below
// them, so that the cloth makes a lap over bent thighs and falls from the knees (it used to run straight from the waist to
// a point under the knee, and seated or crouched the knees stood out through it).
class Skirt {
  constructor(p, mat, B) {
    this.p = p; this.B = B;
    const segs = p.len - p.topY > B.thighLen + 0.6 ? 3 : 1;
    this.segs = segs;
    this.geo = new THREE.BufferGeometry();
    const quads = 4 * segs * 2;
    this.pos = new Float32Array(quads * 4 * 3);
    this.nor = new Float32Array(quads * 4 * 3);
    const uv = new Float32Array(quads * 4 * 2);
    const idx = [];
    // uv layout: strip right | front | left | back, rows split at the thigh ring
    const X = p.o[0], Y = p.o[1], sw = p.sw, sd = p.sd;
    const cols = [[X, sd], [X + sd, sw], [X + sd + sw, sd], [X + 2 * sd + sw, sw]];
    const r1 = segs === 3 ? clamp(p.topY + B.thighLen, 1, p.len - 0.5) : p.len, kr = this.kr = Math.min(0.5, (p.len - r1) / 2);
    const rows = segs === 3 ? [[0, r1 - kr], [r1 - kr, r1 + kr], [r1 + kr, p.len]] : [[0, p.len]];
    let q = 0;
    for (let s = 0; s < segs; s++) {
      for (let f = 0; f < 4; f++) {
        for (const inside of [false, true]) {
          const [cx, cw] = cols[f];
          const u0 = (cx + EPS) / AU, u1 = (cx + cw - EPS) / AU, v0 = 1 - (Y + rows[s][0] + EPS) / AU, v1 = 1 - (Y + rows[s][1] - EPS) / AU;
          const o = q * 8;
          if (!inside) uv.set([u0, v0, u1, v0, u1, v1, u0, v1], o); else uv.set([u1, v0, u0, v0, u0, v1, u1, v1], o);
          const b = q * 4;
          idx.push(b + 3, b + 2, b + 1, b + 3, b + 1, b);
          q++;
        }
      }
    }
    this.geo.setAttribute('position', new THREE.BufferAttribute(this.pos, 3));
    this.geo.setAttribute('normal', new THREE.BufferAttribute(this.nor, 3));
    this.geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    this.geo.setIndex(idx);
    this.mesh = new THREE.Mesh(this.geo, mat);
    this.mesh.frustumCulled = false;
    this.update({});
  }
  // a: { fwd, back, spread } leg angles (radians), lap: whether bent thighs carry it, sit 0..1, lie 0..1 (lying on the back: the skirt lies flat behind the
  // legs rather than flaring down through the bed)
  update(a) {
    const p = this.p, B = this.B;
    const fwd = clamp(a.fwd || 0, 0, 1.6), back = clamp(a.back || 0, 0, 1.2), spread = clamp(a.spread || 0, 0, 0.8);
    const total = p.len, below = total - p.topY;           // length below the hip joint
    const thigh = Math.min(below, B.thighLen);
    const flare = (k) => [lerp(p.w0, p.w1, k) / 2, lerp(p.d0, p.d1, k) / 2];
    // ring 0 at the waist
    const rings = [];
    const [w0, d0] = flare(0);
    rings.push({ y: [p.topY, p.topY], zf: -d0 + p.z, zb: d0 + p.z, w: w0 });
    // ring 1 at the hem (short skirts) or at the knees; front pushed by the forward leg, back by the back leg
    const k1 = this.segs === 3 ? (p.topY + thigh) / total : 1;
    const [w1, d1] = flare(k1);
    const legHalf = B.legD / 2 + 0.45;
    // (round the front of the knee, not the thigh's end: bent, the kneecap stands out past it)
    const fz = -Math.max(d1 - p.z, (thigh + (thigh < below + 0.01 && thigh >= B.thighLen ? legHalf * 0.8 : 0)) * Math.sin(fwd) + legHalf * Math.cos(fwd) + 0.2) + p.z;
    const fy = -thigh * Math.cos(fwd) + (p.tight ? 0 : 0);
    const flat = clamp(a.lie || 0);
    const bz = lerp(Math.max(d1 + p.z, thigh * Math.sin(back) + legHalf + 0.2 + p.z), Math.max(d0, legHalf + 0.2) + p.z, flat);
    let by = -thigh * Math.cos(back);
    if (fwd > 1.0) by = lerp(by, -legHalf * 0.6, clamp((fwd - 1.0) / 0.4));      // seated: the back rests on the seat
    rings.push({ y: [fy - (fwd > 0.9 ? legHalf * 0.8 : 0), by], zf: fz, zb: bz, w: w1 + spread * thigh * 0.6 });
    if (this.segs === 3) {
      const rest = below - thigh;
      const [w2, d2] = flare(1);
      const shinF = clamp(a.shin || 0, -1.6, 1.6);
      const R0 = rings[0], K = rings.pop();
      const H = { y: [K.y[0] - rest * Math.cos(shinF * 0.5), by - rest], zf: Math.min(fz - (d2 - d1), fz - rest * Math.sin(Math.max(0, shinF)) * 0.6), zb: bz + (d2 - d1) * (1 - flat), w: w2 + spread * below * 0.5 };
      const mix = (A, C, k) => ({ y: [lerp(A.y[0], C.y[0], k), lerp(A.y[1], C.y[1], k)], zf: lerp(A.zf, C.zf, k), zb: lerp(A.zb, C.zb, k), w: lerp(A.w, C.w, k) });
      const over = mix(R0, K, 1 - this.kr / (p.topY + thigh)), under = mix(K, H, this.kr / Math.max(this.kr, rest));
      // the thighs up: over the top of them, round the front of the knees, and down (as much of it as there is left)
      const th = clamp(a.fwd || 0, 0, 2.5), bent = a.lap ? smooth01((th - 0.7) / 0.45) * (1 - flat) : 0;
      if (bent > 0) {
        const sg = clamp(a.shin || 0, -2.2, 1.2), sT = Math.sin(th), cT = Math.cos(th), sS = Math.sin(sg), cS = Math.cos(sg), g = legHalf + 0.15;
        const ay = -(thigh + g * 0.8) * cT + g * sT, az = -(thigh + g * 0.8) * sT - g * cT;       // (past the end of the thigh)
        const cy = -thigh * cT + g * sS + g * 0.4 * cS, cz = -thigh * sT - g * cS + g * 0.4 * sS;    // (before the shin, a little above the joint)
        R0.y = [lerp(R0.y[0], Math.max(R0.y[0], g * sT - cT * (-g * cT - R0.zf) / sT + 0.1), bent), R0.y[1]];      // (gathered up where thighs meet belly)
        const left = clamp(total - Math.hypot(ay - R0.y[0], az - R0.zf) - Math.hypot(cy - ay, cz - az), 0.6, rest + 3), out = Math.max(0, sg);
        over.y[0] = lerp(over.y[0], ay, bent); over.zf = lerp(over.zf, az, bent);
        under.y[0] = lerp(under.y[0], cy, bent); under.zf = lerp(under.zf, cz, bent);
        H.y[0] = lerp(H.y[0], cy - left * Math.cos(out), bent); H.zf = lerp(H.zf, cz - left * Math.sin(out), bent);
      }
      rings.push(over, under, H);
    }
    // the floor under her (a.floor: in the hips' frame, skin px - person.update passes her soles' plane): no ring passes
    // through it - what would hang below lies on it, the cloth carried out along the floor instead (front forward, back
    // behind), never through it; the hips' roll (a.roll) dips one side of a ring toward the floor, so a ring keeps that
    // much more above it
    if (Number.isFinite(a.floor)) {
      const sr = Math.abs(Math.sin(Number.isFinite(a.roll) ? a.roll : 0));
      for (const R of rings) {
        const fl = a.floor + 0.3 + R.w * sr;
        if (R.y[0] < fl) { R.zf -= fl - R.y[0]; R.y[0] = fl; }
        if (R.y[1] < fl) { R.zb += fl - R.y[1]; R.y[1] = fl; }
      }
    }
    // write the quads: faces right (+x), front (-z), left (-x), back (+z)
    const P = this.pos, N = this.nor;
    let q = 0;
    const put = (TL, TR, BR, BL) => {
      const o = q * 12;
      P.set([...TL, ...TR, ...BR, ...BL], o);
      const ax = BL[0] - TL[0], ay = BL[1] - TL[1], az = BL[2] - TL[2], bx = TR[0] - TL[0], by_ = TR[1] - TL[1], bz_ = TR[2] - TL[2];
      let nx = ay * bz_ - az * by_, ny = az * bx - ax * bz_, nz = ax * by_ - ay * bx;
      const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l;
      for (let i = 0; i < 4; i++) N.set([nx, ny, nz], o + i * 3);
      q++;
      // the inside, reversed
      const o2 = q * 12;
      P.set([...TR, ...TL, ...BL, ...BR], o2);
      for (let i = 0; i < 4; i++) N.set([-nx, -ny, -nz], o2 + i * 3);
      q++;
    };
    for (let s = 0; s < this.segs; s++) {
      const A = rings[s], Bn = rings[s + 1];
      // corners: front-right, front-left, back-left, back-right
      const c = (R, side, fb) => [side * R.w, fb < 0 ? R.y[0] : R.y[1], fb < 0 ? R.zf : R.zb];
      const tFR = c(A, 1, -1), tFL = c(A, -1, -1), tBL = c(A, -1, 1), tBR = c(A, 1, 1);
      const bFR = c(Bn, 1, -1), bFL = c(Bn, -1, -1), bBL = c(Bn, -1, 1), bBR = c(Bn, 1, 1);
      put(tBR, tFR, bFR, bBR);       // right side (+x): image left = back
      put(tFR, tFL, bFL, bFR);       // front (-z): image left = +x
      put(tFL, tBL, bBL, bFL);       // left side (-x): image left = front
      put(tBL, tBR, bBR, bBL);       // back (+z): image left = -x
    }
    this.geo.attributes.position.needsUpdate = true;
    this.geo.attributes.normal.needsUpdate = true;
    this.geo.computeBoundingSphere();
  }
}

// what the server calls the ways of being on the ground
const DOWN_ANIMS = new Set(['knockdown', 'faint', 'unconscious', 'dead', 'down']);
const ABLAZE = ['scream', 1];
// the legs' joints, as the pose targets name them (the walk is laid over them after the smoothing)
const LEG_KEYS = ['hipLX', 'hipRX', 'hipLZ', 'hipRZ', 'knL', 'knR', 'anL', 'anR'], LEG_OUT = [0, 0, 0], LEG_SET = new Set(LEG_KEYS);
// how far below the hip joint a leg bent so (thigh h, knee kn) reaches: its foot, or its knee (d: half as thick as it is,
// for a shin or a thigh that lies along the ground)
const legLow = (B, h, kn, d = 0) => {
  const ky = -B.thighLen * Math.cos(h), t = d * Math.abs(Math.sin(h + kn)), q = Math.min(ky, ky - B.shinLen * Math.cos(h + kn));
  return d ? Math.min(q - t * smooth01((t / d - 0.5) * 2), -d * smooth01((Math.sin(h) - 0.6) * 4)) : q;
};
const smooth01 = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
// (at none of these are their hands at work: a weapon on them has the whole of them; and the poses one gets up from slowly)
const IDLE_ANIMS = new Set(['idle', 'talk', 'stand_guard', 'walk', 'run', 'look_around', 'look_down', 'nod', 'sit', 'crouch', 'sneak', 'wave', 'dizzy']);
const LOW_POSES = new Set(['beg', 'pray', 'cower', 'kneel', 'sink', 'sob', 'cradle', 'sag', 'duck', 'drop', 'rouse', 'kneelby', 'press', 'bind', 'chafe', 'helpup', 'holdhand', 'pulse', 'takeup', 'scoop', 'trace', 'scrub']);

// a phase 0..2pi from a person's appearance (its seed), for rhythms that must not differ from one browser or run to the next
function seedPhase(app, salt = 0) {
  const sd = Math.abs(Number(app && app.seed)) || 7;
  return (((sd * 0.6180339887 + salt) % 1) + 1) % 1 * Math.PI * 2;
}

// a mesh of the body (by joint) and the body part it is, for aimed shots (partAt) - and back (partPoint)
const SKULL = new THREE.Box3(new THREE.Vector3(-4.2, 0, -4.2), new THREE.Vector3(4.2, 8, 4.2));      // (reactions.js skinAt)
const JOINT_PART = { head: 'head', chest: 'chest', spine: 'abdomen', hips: 'pelvis', shoulderL: 'l_upper_arm', shoulderR: 'r_upper_arm',
  elbowL: 'l_forearm', elbowR: 'r_forearm', hipL: 'l_thigh', hipR: 'r_thigh', kneeL: 'l_shin', kneeR: 'r_shin' };
const PART_JOINT = { head: 'head', neck: 'head', chest: 'chest', back: 'chest', abdomen: 'spine', pelvis: 'hips', buttocks: 'hips',
  l_upper_arm: 'shoulderL', r_upper_arm: 'shoulderR', l_forearm: 'elbowL', r_forearm: 'elbowR', l_hand: 'elbowL', r_hand: 'elbowR',
  l_thigh: 'hipL', r_thigh: 'hipR', l_shin: 'kneeL', r_shin: 'kneeR', l_foot: 'kneeL', r_foot: 'kneeR' };

// ----------------------------------------------------------------------------- the person
export class HumanModel {
  constructor(app, opts = {}) {
    if (app && app.android && new.target === HumanModel && HumanModel.Android) return new HumanModel.Android(app, opts);   // (made, not born: android/model.js)
    if (new.target === HumanModel && HumanModel.Person && HumanModel.Person.takes(app)) return new HumanModel.Person(app, opts);   // (anybody born here: folk/model.js)
    this.group = new THREE.Group();
    this.opts = opts;
    this.t = Math.random() * 10;
    this.phase = 0;
    this.gait = new Gait(); this._gaitO = { f: 0, r: 0, drop: 0, short: 1, limpL: 0, limpR: 0, fem: 0, turn: 0, weary: 0 };
    this.dropS = 0; this.yawV = 0; this._yaw = undefined; this.legC = null;
    this.blinkT = 1.5 + Math.random() * 3;
    this.blink = 0;
    this.cur = {};
    this.talkT = 0;
    this.headYaw = 0; this.headPitch = 0;
    this.eyeYaw = 0; this.eyePitch = 0;
    this.lightF = 1;
    this.heldKey = null; this.heldMesh = null;
    this.toolKey = null; this.toolMesh = null;
    this.arms = null;                 // the arsenal: the weapon in their hands, those holstered
    this.wpS = { on: false, name: null, t: 0, f: 0, s: 1, prone: 0, turn: 0, quick: 1, prop: null, low: 0, down: false, dy: 0, fol: 0, o: {} };   // ... what they do with one on them (weapons/poses.js)
    this.rx = null;                   // ... and how they take a blow (weapons/reactions.js)
    this.fall = null;                 // ... and go down, and get up (weapons/fall.js)
    this.volt = null;                 // ... and take the current, held in a Display Stand (weapons/volt.js)
    // at work (hollow/chores.js): the chore's state (kept: nothing made a frame), published as this.chore while it runs;
    // the point at a chore's anchor where no device answers for it
    // (_hands: which hands are still at a chore or on their way home from it, 1 the right, 2 the left)
    this._co = {}; this.chore = null; this._choreOn = false; this._hands = 0; this._upright = 0; this._laden = false;
    this._tT = { style: null, fwd: 0, up: 0, side: 0, prop: null, row: false, face: NEAR_FACE };
    this._tA = { fwd: NaN, side: NaN };
    if (!opts.later) this.build(app);
  }

  // The body `new HumanModel(app)` makes, a piece at a time: {model, gen}, gen.next() until it is done - so that somebody coming into view does not
  // hold up the frame they come into view in (entities.js). null: one who is only made in one go.
  static begin(app, opts = {}) {
    const K = !app ? null : app.android ? HumanModel.Android : HumanModel.Person && HumanModel.Person.takes(app) ? HumanModel.Person : null;
    if (!K || !K.prototype.stages) return null;
    const model = new K(app, { ...opts, later: true }); return { model, gen: model.stages(app) };
  }

  // body measures in skin pixels
  _measure(app) {
    const age = app.age ?? 30;
    const grow = Math.pow(clamp(age / 18), 0.85);
    const fem = app.sex === 'f' ? sstep(11, 18, age) : 0;
    const masc = app.sex === 'm' ? sstep(12, 19, age) : 0;
    const adultF = app.sex === 'f' ? sstep(14.5, 18, age) : 0;
    let form = app.form || (app.sex === 'f' ? 'slim' : 'classic');
    if (PERSON_OPTS.skinny || this.opts.skinny) form = form === 'classic' ? 'slim' : 'skinny';
    const F = app.face || {};
    const fat = clamp(app.fat ?? 0.2, 0.05, 0.6) - 0.2;
    const build = clamp(app.build || 0, -1.5, 1.5);
    const base = { classic: [4, 4, 4, 8], slim: [3, 4, 4, 8], skinny: [2.6, 3.2, 3.5, 7.4] }[form] || [4, 4, 4, 8];
    let [armW, armD, legW, chestW] = base;
    chestW += masc * (0.25 + clamp(F.shoulders || 0, -1, 1.5) * 0.25 + build * 0.15) - fem * 0.45 + fat * 1.6;
    let chestD = 4 + masc * 0.1 - fem * 0.2 + fat * 2 + (form === 'skinny' ? -0.4 : 0);
    armW += fat * 1.1 + masc * build * 0.15; armD += fat * 1.1;
    legW += fat * 1.2 - fem * 0.1;
    // children: smaller widths
    chestW = lerp(6.4, chestW, grow); chestD = lerp(3.4, chestD, grow);
    armW = lerp(Math.min(armW, 2.8), armW, grow); armD = lerp(2.8, armD, grow); legW = lerp(3.1, legW, grow);
    // waist and hips: adult women get a waist and curved hips; extra depth goes to the rear
    const hipsGene = clamp(F.hips || 0, -1.2, 1.8);
    const waistGene = clamp(F.waist || 0, -1.2, 1.6), thighGene = clamp(F.thighs || 0, -1.2, 1.5);
    let waistW = chestW - fem * (0.7 + Math.max(0, hipsGene) * 0.1 + waistGene * 0.4) - masc * (0.2 - waistGene * 0.1) + fat * 1.4;
    waistW = Math.max(waistW, chestW * 0.62);
    const waistD = chestD - fem * (0.3 + Math.max(0, waistGene) * 0.15) + fat * 1.2;
    const gap = fem * (form === 'skinny' ? 0.55 : form === 'slim' ? 0.38 : 0.25) * (1 - clamp(fat * 3, 0, 0.8)) * (1 - clamp(thighGene * 0.25, 0, 0.4));
    let hipsW = chestW + fem * (0.35 + hipsGene * 0.45) - masc * 0.15 + fat * 1.2;
    const thighW = legW + fem * (0.15 + thighGene * 0.28) + fat * 0.2, shinW = legW - fem * 0.35 - (1 - grow) * 0.2;
    hipsW = Math.max(hipsW, 2 * thighW + gap + 0.1);
    const hipsD = chestD + fem * (0.45 + Math.max(0, hipsGene) * 0.2) + fat * 0.6;
    const hipsZ = (hipsD - chestD) * 0.4;
    const bust = adultF * clamp(0.35 + (F.bust || 0) * 0.32, 0.15, 0.95);
    // heights
    const torso = lerp(8.4, 12, grow);
    const k = torso / 12;
    const legScale = lerp(0.6, 1, grow) * (1 + clamp(F.leg_ratio || 0, -1.5, 1.5) * 0.035);
    const armScale = lerp(0.72, 1, grow);
    const B = {
      age, grow, child: grow, fem, masc, adultF, form, slimTex: form !== 'classic', sex: app.sex,
      chestW, chestD, chestH: 6 * k, waistW, waistD, waistH: 2 * k, hipsW, hipsD, hipsH: 4 * k, hipsZ, bust,
      armW, armD, upperArm: 6 * armScale, lowerArm: 6 * armScale,
      legW: thighW, legD: thighW, shinW, shinD: shinW, thighLen: 6 * legScale, shinLen: 6 * legScale, gap,
      head: 8,
    };
    B.legX = thighW / 2 + gap / 2;
    B.legLen = B.thighLen + B.shinLen;
    B.torsoH = B.chestH + B.waistH + B.hipsH;
    B.total = B.legLen + B.torsoH + B.head;
    const look = alienLook(app);
    if (look) alienBody(B, look);                  // the Hollow's true form: its caste's proportions, the same joints
    return B;
  }

  dispose() {
    if (this.arms) { this.arms.dispose(); this.arms = null; }
    this._dropTools();                              // (every tool made, the ones put down too: they are not in the group)
    this.toolMesh = null; this.toolKey = null;
    this.group.traverse((o) => {
      if (o.geometry && !o.geometry.userData.shared) o.geometry.dispose();
      if (o.material) { const ms = Array.isArray(o.material) ? o.material : [o.material]; for (const m of ms) { if (m.map && !m.map.isShared) m.map.dispose(); m.dispose(); } }
    });
    if (this.face) this.face.dispose();
    if (this.skin && this.skin.glow) this.skin.glow.texture.dispose();      // (a uniform's texture: no material frees it)
    if (this.group.parent) this.group.parent.remove(this.group);
  }

  build(app) {
    this._dropTools();                              // (a tool's materials are the model's own; its scale this build's)
    this.toolMesh = null; this.toolKey = null;
    for (const ch of [...this.group.children]) this.group.remove(ch);
    this.app = app;
    const B = this.B = this._measure(app);
    const alien = this.alien = B.alien || null;
    const H = clamp((app.h || 1.7) * (alien ? alien.h : 1), 0.45, alien ? 2.7 : 2.3);
    const s = H / B.total;                        // metres per skin pixel
    this.s = s;
    this.dims = { H, s, B, child: B.grow, legLen: B.legLen * s };
    const skin = this.skin = paintSkin(app, B);
    const L = partLayout(B.slimTex);
    this.face = alien ? new AlienFace(app, skin.canvas, B, alien) : new FaceRig(app, skin.canvas, B);
    const mat = this.mat = alien && skin.glow ? glowShadedMaterial({ map: skin.texture }, skin.glow.texture, alien) : shadedMaterial({ map: skin.texture });
    const faceMat = this.faceMat = alien && this.face.glowTex ? glowShadedMaterial({ map: this.face.tex, alphaTest: 0 }, this.face.glowTex, alien)
      : shadedMaterial({ map: this.face.tex, alphaTest: 0 });
    this.materials = [mat, faceMat];
    // a Mask wearing its face, or a true form: the eyes' own way of staring and blinking (and a Mask's glint)
    this.mask = isMaskApp(app) ? app.mask : null;
    // (a true form's glowing eyes only ever blink slowly: a flutter of light is too near a flicker)
    this.tells = alien || this.mask ? new MaskTells(app.seed || 7, this.mask ? this.mask.tell : 0.2, { flutter: !alien }) : null;
    this.cloakF = 0; this.cloakOn = false;
    const J = (name, parent, x = 0, y = 0, z = 0) => { const o = new THREE.Object3D(); o.name = name; o.position.set(x, y, z); parent.add(o); return o; };
    const root = this.root = J('root', this.group);
    root.scale.setScalar(s);
    const j = this.j = {};
    j.hips = J('hips', root, 0, B.legLen, 0);
    j.spine = J('spine', j.hips, 0, B.hipsH, 0);
    j.chest = J('chest', j.spine, 0, B.waistH, 0);
    j.neck = J('neck', j.chest, 0, B.chestH, 0);
    j.head = J('head', j.neck, 0, B.neckH || 0, 0);
    if (B.headK) j.head.scale.setScalar(B.headK);         // (a true form's smaller head: hollow/alien.js alienBody)
    for (const side of ['L', 'R']) {
      const sx = side === 'L' ? -1 : 1;
      const sh = J('shoulder' + side, j.chest, sx * (B.chestW / 2 + B.armW / 2), B.chestH - 1.5, 0);
      sh.rotation.order = 'ZXY';
      j['shoulder' + side] = sh;
      j['elbow' + side] = J('elbow' + side, sh, 0, -(B.upperArm - 1.5), 0);
      j['wrist' + side] = J('wrist' + side, j['elbow' + side], 0, -B.lowerArm, 0);
      j['grip' + side] = J('grip' + side, j['elbow' + side], 0, -B.lowerArm + 1.3, -0.3);
      j['hip' + side] = J('hip' + side, j.hips, sx * B.legX, 0, 0);
      j['knee' + side] = J('knee' + side, j['hip' + side], 0, -B.thighLen, 0);
      j['ankle' + side] = J('ankle' + side, j['knee' + side], 0, -B.shinLen, 0);
    }
    // ------------------------------------------------------------ body boxes per joint
    const geos = {};
    const G = (joint) => geos[joint] || (geos[joint] = new Geo());
    const OV = 0.25;
    const add = (joint, c, sz, F, opts) => G(joint).box(c, sz, F, opts);
    const both = (joint, part, r0, r1, c, sz, ov = OV, opts = {}) => {
      add(joint, c, sz, segFaces(part, 'base', r0, r1), opts.base);
      add(joint, c, [sz[0] + ov * 2, sz[1] + ov * 2 * (opts.ovY ?? 1), sz[2] + ov * 2], segFaces(part, 'over', r0, r1), opts.over);
    };
    // head: the front of the base head is the face canvas (material 1)
    add('head', [0, 4, 0], [8, 8, 8], boxFaces(L.head.base, 8, 8, 8), { group: { front: 1 }, uv01: { front: [0, 1, 1, 0] } });
    add('head', [0, 4, 0], [9, 9, 9], boxFaces(L.head.over, 8, 8, 8));
    // torso segments: chest rows 0-6, waist 6-8, hips 8-12 of the body texture. A woman's torso steps in
    // through the lower ribs to the waist and flares out into the hips, so the outline reads as a curve
    if (B.fem > 0.3 && B.hipsW - B.waistW > 0.5) {
      const cH = B.chestH, rib = lerp(B.chestW, B.waistW, 0.45), flare = lerp(B.waistW, B.hipsW, 0.62);
      both('chest', L.body, 0, 4.5, [0, cH * 1.5 / 6 + cH * 4.5 / 12, 0], [B.chestW, cH * 4.5 / 6, B.chestD]);
      both('chest', L.body, 4.5, 6, [0, cH * 1.5 / 12, 0], [rib, cH * 1.5 / 6 + 0.05, lerp(B.chestD, B.waistD, 0.5)], OV, { ovY: 0.6 });
      both('spine', L.body, 6, 8, [0, B.waistH / 2 - 0.15, 0], [B.waistW, B.waistH + 0.3, B.waistD], OV, { ovY: 0.5 });
      const hH = B.hipsH, top = 1.3;                   // rows 8-9.3: the flare; 9.3-12: the full hips
      both('hips', L.body, 8, 8 + top, [0, hH - hH * top / 8, B.hipsZ * 0.6], [flare, hH * top / 4 + 0.05, lerp(B.waistD, B.hipsD, 0.6)], OV, { ovY: 0.6 });
      both('hips', L.body, 8 + top, 12, [0, (hH - hH * top / 4) / 2, B.hipsZ], [B.hipsW, hH - hH * top / 4, B.hipsD]);
    } else {
      both('chest', L.body, 0, 6, [0, B.chestH / 2, 0], [B.chestW, B.chestH, B.chestD]);
      both('spine', L.body, 6, 8, [0, B.waistH / 2 - 0.15, 0], [B.waistW, B.waistH + 0.3, B.waistD], OV, { ovY: 0.5 });
      both('hips', L.body, 8, 12, [0, B.hipsH / 2, B.hipsZ], [B.hipsW, B.hipsH, B.hipsD]);
    }
    if (B.bust > 0.12) {
      // a modest bust box textured from the chest rows it sits on, under and over the clothes
      const bw = B.chestW - 1.5, bh = 3 * B.chestH / 6, cy = B.chestH / 2 + 0.1 * B.chestH / 6;
      for (const [layer, ov] of [['base', 0], ['over', OV]]) {
        const [u, v] = L.body[layer];
        const fx = u + 4 + 1, fy = v + 4 + 1.5;
        const F = { front: [fx, fy, 6, 3], top: [fx, fy, 6, 0.5], bottom: [fx, fy + 2.5, 6, 0.5], right: [fx, fy, 0.5, 3], left: [fx + 5.5, fy, 0.5, 3] };
        const d = B.bust + 0.3 + ov;
        add('chest', [0, cy, -B.chestD / 2 - d / 2 + 0.3 - (ov ? 0.05 : 0)], [bw + ov * 2, bh + ov * 2, d], F);
      }
    }
    // arms: upper rows 0-6, lower 6-12; legs: thigh rows 0-6, shin 6-12 (each piece overlaps the next a little)
    for (const side of ['L', 'R']) {
      const arm = side === 'L' ? L.larm : L.rarm, leg = side === 'L' ? L.lleg : L.rleg;
      both('shoulder' + side, arm, 0, 6, [0, 1.5 - B.upperArm / 2, 0], [B.armW, B.upperArm, B.armD]);
      both('elbow' + side, arm, 6, 12, [0, -B.lowerArm / 2 + 0.2, 0], [B.armW * 0.98, B.lowerArm + 0.4, B.armD * 0.98]);
      both('hip' + side, leg, 0, 6, [0, -B.thighLen / 2 + 0.35, 0], [B.legW, B.thighLen + 0.7, B.legD]);
      both('knee' + side, leg, 6, 12, [0, -B.shinLen / 2 + 0.25, 0], [B.shinW, B.shinLen + 0.5, B.shinD]);
      // joint cubes at the elbow and knee: hidden inside the limb when straight, they fill the notch when it bends
      const cap = (joint, part, c, w, d) => {
        add(joint, c, [w - 0.2, d - 0.2, d - 0.2], segFaces(part, 'base', 5.5, 6.5));
        add(joint, c, [w + OV * 2 - 0.2, d + OV * 2 - 0.2, d + OV * 2 - 0.2], segFaces(part, 'over', 5.5, 6.5));
      };
      cap('shoulder' + side, arm, [0, -(B.upperArm - 1.5), 0], B.armW, B.armD);
      cap('hip' + side, leg, [0, -B.thighLen, 0], Math.min(B.legW, B.shinW + 0.2), Math.min(B.legD, B.shinD + 0.2));
    }
    // ------------------------------------------------------------ pieces from the skin painter
    this.hinges = [];
    this.skirts = [];
    const jointName = { shoulderL: 'shoulderL', shoulderR: 'shoulderR', ankleL: 'ankleL', ankleR: 'ankleR' };
    const pivots = {};
    for (const p of skin.pieces) {
      if (p.kind === 'skirt') {
        const sk = new Skirt(p, mat, B);
        sk.mesh.position.y = 0;
        j.hips.add(sk.mesh);
        this.skirts.push(sk);
        continue;
      }
      const joint = jointName[p.joint] || p.joint;
      if (p.hinge) {
        const piv = J('hinge_' + p.name, j[joint], p.hinge[0], p.hinge[1], p.hinge[2]);
        const g = new Geo();
        g.box([p.pos[0] - p.hinge[0], p.pos[1] - p.hinge[1], p.pos[2] - p.hinge[2]], p.size, p.reg.faces, { rot: p.rot });
        const m = new THREE.Mesh(g.build(), mat);
        piv.add(m);
        this.hinges.push({ piv, sway: p.sway || 0.5, swing: !!p.swing, cape: !!p.cape, side: Math.sign(p.hinge[0]), k: Math.random() * 6, drift: p.drift || 0 });
        pivots[p.name] = { piv, at: p.hinge, joint };
        continue;
      }
      // a piece bound to a hinged one (a braid's tie): on its pivot, so it swings with it
      const f = p.follow && pivots[p.follow];
      if (f && f.joint === joint) {
        const g = new Geo();
        g.box([p.pos[0] - f.at[0], p.pos[1] - f.at[1], p.pos[2] - f.at[2]], p.size, p.reg.faces, { rot: p.rot });
        f.piv.add(new THREE.Mesh(g.build(), mat));
        continue;
      }
      G(joint).box(p.pos, p.size, p.reg.faces, { rot: p.rot });
    }
    // meshes
    this.meshes = {};
    for (const [joint, geo] of Object.entries(geos)) {
      if (geo.empty()) continue;
      const m = new THREE.Mesh(geo.build(), joint === 'head' ? [mat, faceMat] : mat);
      j[joint].add(m);
      this.meshes[joint] = m;
    }
    // pregnancy (adult women only): a rounded belly on the waist, textured from the belly rows of the body
    // texture under and over the clothes - so whatever they wear covers it. Grown with setPregnancy (0..1).
    this.belly = null;
    if (B.adultF > 0.5 && (app.age ?? 30) >= 18) {
      const bg = new Geo();
      for (const [layer, ov] of [['base', 0], ['over', OV]]) {
        const [u, v] = L.body[layer];
        const fx = u + 4 + 1, fy = v + 4 + 5.5;
        const F = { front: [fx, fy, 6, 4], top: [fx, fy, 6, 0.5], bottom: [fx, fy + 3.5, 6, 0.5], right: [fx, fy, 0.5, 4], left: [fx + 5.5, fy, 0.5, 4] };
        const w = B.waistW - 0.6 + ov * 2, hgt = B.waistH + 2.6 + ov * 2, d = 2.6 + ov;
        bg.box([0, 0, -d / 2], [w, hgt, d], F);              // its back face at z = 0: it grows out of the body
      }
      this.belly = new THREE.Mesh(bg.build(), mat);
      this.belly.position.set(0, B.waistH / 2 - 0.9, -B.waistD / 2 + 0.25);
      this.belly.scale.set(0.001, 0.001, 0.001);
      this.belly.visible = false;
      j.spine.add(this.belly);
    }
    this.pregF = 0;
    // the NPC Collar, if they wear it (rebuilt with the body)
    if (this.collar) this.collar.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
    this.collar = null;
    if (this.collarOn) { this.collarOn = false; this.setCollar(true); }
    // glowing eyes for creatures of the night (a true form's glow from its own face: AlienFace)
    if (app.glow && !alien) {
      const gm = new THREE.MeshBasicMaterial({ color: app.glow });
      for (const sx of [-1, 1]) { const e = new THREE.Mesh(new THREE.BoxGeometry(1.2, 0.8, 0.1), gm); e.position.set(sx * 1.9, 3.1, -4.06); j.head.add(e); }
    }
    // where the right hand grips (the claws' hook on a true form): a tow tether's holder end (gripPoint)
    j.gripTip = J('gripTip', j.elbowR, 0, -B.lowerArm - (alien ? alien.claw * 0.5 : 0.4), -0.3);
    // the Hollow's gear is put on again by the next update (crown, mark, clamp)
    this.gearMats = [];
    this.crown = null; this.crownAnchor = null; this.markMesh = null; this.markKind = 0; this.clamp = null; this.clampAnchor = null; this.glint = null;
    this.group.traverse((o) => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; } });
    this._applyLight();
    this.heldKey = null;
    if (this.heldMesh) this.heldMesh = null;
    // the arsenal's state is rebuilt with the body (the weapon finds its new hands next frame); marks are painted again
    if (this.arms) this.arms.dispose();
    this.arms = new NpcArms(this);
    if (!this.rx) this.rx = new BodyReact(this);         // (a change of clothes doesn't cut short what a blow has started)
    if (!this.fall) this.fall = new Fall(this);
    this._drawn = false;
    this._marksKey = null; this._stainKey = null; this.stain = null;
  }

  // one of the hive's tools in the right hand (CHORE_TOOLS: wand, hook, scraper, canister, crate), or none. A tool is made
  // once a model, the first time it is wanted (its geometry shared, its materials the model's own, lit as the body is), and
  // kept when put down: a chore that takes a thing up and sets it down every few seconds makes nothing (CLIENT 0.2 #3).
  // Its glowing part comes up from dark (_propShow eases it: the light rule)
  setTool(name) {
    const k = name && TOOL_SET.has(name) ? name : null;
    if (k === this.toolKey) return;
    this.toolKey = k;
    if (this.toolMesh) { if (this.toolMesh.parent) this.toolMesh.parent.remove(this.toolMesh); this.toolMesh = null; }
    if (!k) return;
    const T = this._tools || (this._tools = {});
    let g = T[k];
    if (!g) {
      const [body, glow] = toolGeometry(k);
      g = new THREE.Group();
      g.name = 'tool_' + k;
      const mat = shadedMaterial({ color: TOOL_COL[k] });
      this.gearMats.push(mat);
      g.add(new THREE.Mesh(body, mat));
      if (glow) { const gm = new THREE.Mesh(glow, glowMaterial(HOLLOW_GREEN, 0)); gm.name = 'tool_glow'; g.add(gm); g.userData.glow = gm; }
      g.scale.setScalar(1 / this.s);
      T[k] = g;
      this._applyLight();
    }
    const gl = g.userData.glow;
    if (gl) { gl.material.opacity = 0; gl.visible = false; }
    g.visible = true;
    this.j.gripR.add(g);
    this.toolMesh = g;
  }
  // every tool the model made, let go (the model rebuilt or disposed)
  _dropTools() {
    const T = this._tools;
    this._tools = null;
    if (!T) return;
    if (!this.gearMats) this.gearMats = [];
    for (const k in T) this._dropGear(T[k]);
  }
  // what the right hand holds: key (one of the hive's tools, an item, or nothing) - the chore's prop (co: shown from the
  // grasp to the setting down, CLIENT 7.1) or what the snapshot says. A thing leaves the hand, and another comes into it,
  // only at the unit's own body (home: the hand hangs, or is where chores.js says a thing may be put away: its shoulder,
  // a crate down before it) - and a tool only when its light is out: it dims in the hand that brings it back. A tool that
  // works overhead is taken up at the shoulder (co.high), one held the wrong way round put away and taken again (co.regrip)
  _inHand(key, co, home, first, dt) {
    const again = !!co && co.regrip, up = !!co && co.high && !co.ready && !first;
    let cur = this.toolKey || this.heldKey || null;
    const g = this.toolMesh, gl = g && g.userData.glow, mesh = g || this.heldMesh;
    if (cur !== key || again) {
      if (cur && !(gl && gl.visible) && (home || !mesh || !mesh.visible)) { this.setTool(null); this.setHeld(null); cur = null; }
      if (!cur && key && !again && ((home && !up) || (co && co.prop === key && !co.show))) { if (TOOL_SET.has(key)) this.setTool(key); else this.setHeld(key); cur = key; }
    }
    const own = cur === key && !again, chore = own && co && co.prop === key;
    this._propShow(own ? !chore || co.show : !!mesh && mesh.visible, own && (!chore || co.lit), dt);
  }
  // what both hands hold, drawn as they have it (the joints set, the hands out at a chore): a crate between them, level across,
  // a hand to either side of it; the canister upright in the fist as it is raised to the port (turned there and back, never at
  // once). Both tipped with the pour. (In place, nothing made: the tool's own place in the right grip's frame.)
  _bothHands(first, dt) {
    const g = this.toolMesh, j = this.j, co = this._co, crate = this.toolKey === 'crate';
    if (!g || !g.visible || !(crate || this.toolKey === 'canister')) return;
    if (crate) { if (!this._hands) return; }                          // (let go of - the unit struck down: as the right hand has it)
    else {
      const w = this._hands ? co.over : 0, d = w - this._upright, st = 5 * Math.max(0, dt);
      this._upright = first || Math.abs(d) <= st ? w : this._upright + Math.sign(d) * st;
      if (!(this._upright > 0)) { g.quaternion.identity(); return; }
    }
    j.gripR.updateWorldMatrix(true, false);
    const e = j.gripR.matrixWorld.elements, k = Math.sqrt(e[0] * e[0] + e[1] * e[1] + e[2] * e[2]) / this.s;      // (a metre of the model's in the world)
    BO.set(e[12], e[13], e[14]);
    if (crate) {
      j.gripL.updateWorldMatrix(true, false);
      const f = j.gripL.matrixWorld.elements;
      BX.set(e[12] - f[12], e[13] - f[13], e[14] - f[14]);
      BO.addScaledVector(BX, -0.5);
    } else { const f = this.root.matrixWorld.elements; BX.set(f[0], 0, f[2]); }
    if (BX.lengthSq() < 1e-8) return;
    BX.normalize();
    BF.set(BX.z, 0, -BX.x).normalize(); BU.crossVectors(BX, BF);                                      // forward (level) and up, square to it
    const a = co.tip * (crate ? TIP_CRATE : TIP_POUR), ca = Math.cos(a), sa = Math.sin(a);
    BY.copy(BF).multiplyScalar(ca).addScaledVector(BU, -sa); BZ.copy(BU).multiplyScalar(ca).addScaledVector(BF, sa);          // ... tipped forward
    if (crate) BO.addScaledVector(BX, 0.13 * k).addScaledVector(BY, 0.04 * k).addScaledVector(BZ, -0.125 * k);                // (its middle about the hands: chores.js HOLD_W)
    // (its own axes in the grip's frame: x across, -y forward, -z up)
    BM.makeBasis(BX, BY.negate(), BZ.negate()).scale(BO1.setScalar(k)).setPosition(BO);
    BN.copy(j.gripR.matrixWorld).invert().multiply(BM).decompose(BO, BQ, BO1);
    if (crate) { g.position.copy(BO); g.quaternion.copy(BQ); } else g.quaternion.identity().slerp(BQ, this._upright);
  }
  // the thing in the hand shown or not - in place: nothing made or freed - and a tool's glowing part eased up and down,
  // never more than 0.2 a frame (its body stays in the hand until the light is out)
  _propShow(show, lit, dt) {
    if (this.heldMesh) this.heldMesh.visible = show;
    const g = this.toolMesh;
    if (!g) return;
    const gl = g.userData.glow;
    if (!gl) { g.visible = show; return; }
    const m = gl.material, step = Math.min(0.2, Math.max(0, dt) * 4.5);
    const want = lit ? GLOW_TOOL : 0, op = m.opacity;
    m.opacity = op < want ? Math.min(want, op + step) : Math.max(want, op - step);
    gl.visible = m.opacity > 0.002;
    g.visible = show || gl.visible;
  }

  // where a chore's hands go, in the unit's own frame (metres: fwd, up, side): the hub's service target (entities.js
  // s.tendT), else - a place no device answers for (a gullet, a vault: the logistics' hands), or a device not loaded - the
  // middle of the chore's anchor cell, a point no service row names (row false: chores.js works it at arm's length in
  // front of the cell's near face, half a block short of it - face NEAR_FACE -, never inside it: the cell may be a
  // device's with a woman held in it)
  _tendTarget(s, ctx) {
    const T = s.tendT;
    if (T && typeof T === 'object' && Number.isFinite(T.fwd) && Number.isFinite(T.up) && Number.isFinite(T.side)) return T;
    const td = s.tend, at = td && typeof td === 'object' ? td.at : null, wp = ctx && ctx.worldPos;
    if (!Array.isArray(at) || at.length < 3 || !wp) return null;
    const ax = Number(at[0]), ay = Number(at[1]), az = Number(at[2]);
    if (!Number.isFinite(ax) || !Number.isFinite(ay) || !Number.isFinite(az)) return null;
    const yaw = Number.isFinite(s.yaw) ? s.yaw : 0, o = this._tT;
    const dx = Math.floor(ax) + 0.5 - wp.x, dz = Math.floor(az) + 0.5 - wp.z;
    o.fwd = -dx * Math.sin(yaw) - dz * Math.cos(yaw);                  // (a model faces -z at yaw 0)
    o.side = dx * Math.cos(yaw) - dz * Math.sin(yaw);
    o.up = Math.floor(ay) + 0.5 - wp.y;
    o.style = null; o.prop = null; o.row = false; o.face = NEAR_FACE;
    return o;
  }

  // the middle of the chore's anchor cell in the unit's own frame (metres; NaN without one): where a woman held in a v1
  // device sits - chores.js keeps a point no service row names as clear of it as of the point itself
  _anchorOf(s, ctx) {
    const o = this._tA;
    o.fwd = NaN; o.side = NaN;
    const td = s.tend, at = td && typeof td === 'object' ? td.at : null, wp = ctx && ctx.worldPos;
    if (!Array.isArray(at) || at.length < 3 || !wp) return o;
    const ax = Number(at[0]), az = Number(at[2]);
    if (!Number.isFinite(ax) || !Number.isFinite(az)) return o;
    const yaw = Number.isFinite(s.yaw) ? s.yaw : 0;
    const dx = Math.floor(ax) + 0.5 - wp.x, dz = Math.floor(az) + 0.5 - wp.z;
    o.fwd = -dx * Math.sin(yaw) - dz * Math.cos(yaw);                  // (a model faces -z at yaw 0)
    o.side = dx * Math.cos(yaw) - dz * Math.sin(yaw);
    return o;
  }

  setHeld(k) {
    if (k === this.heldKey) return;
    this.heldKey = k;
    // (its geometries and its material are its own; the texture is the item's shared one)
    if (this.heldMesh) {
      this.heldMesh.parent && this.heldMesh.parent.remove(this.heldMesh);
      if (this.heldMesh.userData.free) this.heldMesh.userData.free();
      else this.heldMesh.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
      this.heldMesh = null;
    }
    if (!k) return;
    const m = makeItemMesh({ k, n: 1 }, this.dims.H * 0.26);
    m.scale.setScalar(1 / this.s);
    m.rotation.set(-Math.PI / 2 + 0.3, 0, 0);
    this.j.gripR.add(m);
    this.heldMesh = m; if (m.userData.light) m.userData.light(this.lightF ?? 1, this.torchF || 0);
  }

  setLight(f, torch = 0) {
    if (Math.abs(f - this.lightF) < 0.02 && Math.abs(torch - (this.torchF || 0)) < 0.04) return;
    this.lightF = f;
    this.torchF = torch;
    this._applyLight();
  }
  _applyLight() {
    for (const m of this.gearMats ? this.materials.concat(this.gearMats) : this.materials) {
      m.userData.uLight.value = this.lightF + (this.flickF || 0);
      if (m.userData.uTorch) m.userData.uTorch.value = this.torchF || 0;
    }
    if (this.heldMesh && this.heldMesh.userData.light) this.heldMesh.userData.light(this.lightF, this.torchF || 0);
  }

  // pregnancy 0..1: the belly shows from about the third month and grows to term
  // the NPC Collar: a band of steel round the neck with a ring at the front for the chain
  setCollar(on) {
    on = !!on;
    if (on === !!this.collarOn) return;
    this.collarOn = on;
    if (!on) {
      if (this.collar) {
        this.collar.parent && this.collar.parent.remove(this.collar);
        this.collar.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); });
      }
      this.collar = null;
      this.collarAnchor = null;              // (or collarPoint would go on reporting a ring nobody wears)
      return;
    }
    if (!this.j || !this.j.head) return;
    const g = new THREE.Group();
    const mat = new THREE.MeshPhongMaterial({ color: 0x8a8f98, specular: 0xf0f2f8, shininess: 80, emissive: 0x1a1c20 });
    const W = 9.5, Hh = 1.25, T = 0.55, y = 0.55;
    for (const [sx, sz, w, d] of [[0, -1, W, T], [0, 1, W, T], [-1, 0, T, W], [1, 0, T, W]]) {
      const m = new THREE.Mesh(new THREE.BoxGeometry(w, Hh, d), mat);
      m.position.set(sx * (W / 2 - T / 2), y, sz * (W / 2 - T / 2));
      g.add(m);
    }
    // the buckle behind, and the ring in front that the chain hangs from
    const buckle = new THREE.Mesh(new THREE.BoxGeometry(1.6, 1.6, 0.4), mat);
    buckle.position.set(0, y, W / 2 + 0.1);
    g.add(buckle);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.75, 0.2, 6, 14), mat);
    ring.position.set(0, y - 0.85, -W / 2 - 0.15);
    g.add(ring);
    const anchor = new THREE.Object3D();
    anchor.position.set(0, y - 1.55, -W / 2 - 0.15);
    g.add(anchor);
    g.name = 'collar';
    this.collarAnchor = anchor;
    this.j.head.add(g);
    this.collar = g;
  }

  // where the chain is fixed: the bottom of the collar's ring, in world space - or, on someone led on a tow tether, the
  // socket at the front of its throat clamp (tether.js)
  collarPoint(out) {
    const a = this.collarAnchor || this.clampAnchor;
    if (!a) return null;
    this.group.updateMatrixWorld(true);
    return a.getWorldPosition(out);
  }

  // the cable plug at the foot of a Thrall Crown's nape plate, in world space (tether.js runs the crown's cables from it)
  crownPoint(out) {
    if (!this.crownAnchor || !this.crown) return null;
    this.group.updateMatrixWorld(true);
    return this.crownAnchor.getWorldPosition(out);
  }

  // the right hand's grip (a true form's claws), in world space: the holder's end of a tow tether
  gripPoint(out) {
    if (!this.j || !this.j.gripTip) return null;
    this.group.updateMatrixWorld(true);
    return this.j.gripTip.getWorldPosition(out);
  }

  // ------------------------------------------------------------------ the Hollow's gear
  // The Thrall Crown (snapshot crown [grip 0..1, pulse 0..1], or null): a band of black chitin round the skull with a
  // ring of spines gripping it - the tighter its grip, the closer they lie - green light along their edges, and a ribbed
  // plate down the nape to the plug its cables run from (crownPoint). Two meshes (crownGeometry, shared by every crown
  // gripping as hard); the grip lays the spines closer, the pulse (eased: a punishment never jumps the light) brightens
  // them and quickens their slow throb (at most 1.6 Hz, +-22%).
  setCrown(cr) {
    const on = Array.isArray(cr);
    if (!on) {
      if (this.crown) { this._dropGear(this.crown); this.crown = null; this.crownAnchor = null; }
      return;
    }
    if (!this.crown && this.j && this.j.head) this._buildCrown();
    if (!this.crown) return;
    const grip = clamp(Number.isFinite(cr[0]) ? cr[0] : 1), pulse = clamp(Number.isFinite(cr[1]) ? cr[1] : 0);
    this.crown.userData.grip = grip; this.crown.userData.pulse = pulse;
  }

  _buildCrown() {
    const g = new THREE.Group(); g.name = 'crown';
    const chitin = shadedMaterial({ color: 0x1a1c20 });
    const glow = glowMaterial(HOLLOW_GREEN, 0.6);
    this.gearMats.push(chitin);
    // (two meshes for the whole crown - its chitin and its light - shared by every crown with the same grip)
    const q = 0.9, parts = crownGeometry(q);
    const body = new THREE.Mesh(parts[0], chitin), light = new THREE.Mesh(parts[1], glow);
    g.add(body, light);
    const anchor = new THREE.Object3D(); anchor.position.set(0, -2.0, 4.9); g.add(anchor);
    // (the throb's phase from her own appearance, never Math.random: a brightness is the same in every browser and run)
    g.userData = { body, light, glow, q, grip: 1, pulse: 0, pulseS: 0, ph: seedPhase(this.app, 0.37) };
    this.crownAnchor = anchor;
    this.j.head.add(g);
    this.crown = g;
    this._applyLight();
  }

  // The hive mark (snapshot mark: 1 the glowing sigil while held, 2 the scar it leaves): on the back of the left hand.
  setMark(k) {
    k = k === 1 || k === 2 ? k : 0;
    if (k === this.markKind) return;
    if (this.markMesh) { this._dropGear(this.markMesh); this.markMesh = null; }
    this.markKind = k;
    if (!k || !this.j || !this.j.elbowL) return;
    const tex = sigilTexture();
    // the sigil glows (unlit: as green at night as by day); the scar is a faint pale mark in the skin, lit like it
    const m = k === 1 ? new THREE.MeshBasicMaterial({ map: tex, color: '#6bffa0', transparent: true, alphaTest: 0.3, depthWrite: false })
      : shadedMaterial({ map: tex, color: 0xd09088, transparent: true, opacity: 0.68, alphaTest: 0.3, depthWrite: false });
    if (k === 2) this.gearMats.push(m);
    const mesh = new THREE.Mesh(gearPlane(1.3, 1.3), m);
    const B = this.B;
    mesh.position.set(-B.armW / 2 - 0.27, -B.lowerArm + 1.0, 0);           // the outer side of the left hand
    mesh.rotation.y = -Math.PI / 2;
    mesh.name = 'hive_mark';
    this.j.elbowL.add(mesh);
    this.markMesh = mesh;
    this._applyLight();
  }

  // The tow tether's throat clamp (snapshot lead set): a collar of black chitin with a green seam and a socket at the
  // front where the tether is fixed (collarPoint).
  setClamp(on) {
    on = !!on;
    if (on === !!this.clamp) return;
    if (!on) { this._dropGear(this.clamp); this.clamp = null; this.clampAnchor = null; return; }
    if (!this.j || !this.j.head) return;
    const g = new THREE.Group(); g.name = 'throat_clamp';
    const chitin = shadedMaterial({ color: 0x15171a });
    const glow = glowMaterial(HOLLOW_GREEN, 0.75);
    this.gearMats.push(chitin);
    const parts = clampGeometry();
    g.add(new THREE.Mesh(parts[0], chitin), new THREE.Mesh(parts[1], glow));
    const anchor = new THREE.Object3D(); anchor.position.set(0, CLAMP_Y - 1.3, -CLAMP_W / 2 - 0.5); g.add(anchor);
    g.userData = { glow };
    this.clampAnchor = anchor;
    this.j.head.add(g);
    this.clamp = g;
    this._applyLight();
  }

  // A cloaking Stalker (snapshot cloak 0..1): the body fades to a faint rim of bent light (glowShadedMaterial). Eased in
  // and out; the materials go transparent only while it is cloaked (a program of its own: three.js switches it).
  setCloak(k, dt) {
    if (!this.alien) return;
    const want = clamp(Number.isFinite(k) ? k : 0);
    this.cloakF += (want - this.cloakF) * (1 - Math.exp(-Math.max(0, dt || 0) * 3));
    if (Math.abs(this.cloakF - want) < 0.002) this.cloakF = want;
    const on = this.cloakF > 0.004;
    if (on !== this.cloakOn) {
      this.cloakOn = on;
      for (const m of this.materials) { m.transparent = on; m.depthWrite = !on; m.needsUpdate = true; }
    }
    for (const m of this.materials) if (m.userData.uCloak) m.userData.uCloak.value = this.cloakF;
  }

  _dropGear(o) {
    if (!o) return;
    if (o.parent) o.parent.remove(o);
    o.traverse((x) => {
      if (x.geometry && !x.geometry.userData.shared) x.geometry.dispose();
      if (x.material) { const i = this.gearMats.indexOf(x.material); if (i >= 0) this.gearMats.splice(i, 1); x.material.dispose(); }
    });
  }

  // the whole figure turned for a device's pose (entities.js, each frame while held; null when the hold ends)
  holdPlace(hold, dt) { holdGroup(this, hold, dt); }

  // per update: the gear on or off as the snapshot says, its light animated; the cloak; the true form's glow; a Mask's glint
  _gear(s, dt, ctx, open) {
    this.setCrown(Array.isArray(s.crown) ? s.crown : null);
    this.setMark(s.mark);
    this.setClamp(!!s.lead);
    const cr = this.crown;
    if (cr) {
      const u = cr.userData;
      u.pulseS += (u.pulse - u.pulseS) * (1 - Math.exp(-dt * 3));          // eased: a punishment brightens it over ~0.3 s
      u.ph = (u.ph + dt * Math.PI * 2 * (0.35 + 1.25 * u.pulseS)) % (Math.PI * 200);
      u.glow.opacity = clamp((0.45 + 0.55 * u.pulseS) * (1 + 0.22 * Math.sin(u.ph)));
      const q = Math.round(u.grip * 10) / 10;                              // the spines lie closer the harder it grips
      if (q !== u.q) { const parts = crownGeometry(q); u.body.geometry = parts[0]; u.light.geometry = parts[1]; u.q = q; }
    }
    if (this.markMesh && this.markKind === 1) this.markMesh.material.opacity = 0.82 + 0.12 * Math.sin(this.t * 1.3);
    if (this.clamp) this.clamp.userData.glow.opacity = 0.6 + 0.12 * Math.sin(this.t * 1.1);
    if (this.alien) {
      this.setCloak(s.cloak, dt);
      const lit = s.dead ? 0.12 : this.alien.glow;
      for (const m of this.materials) {
        if (m.userData.uGlow) m.userData.uGlow.value = lit * (0.88 + 0.12 * Math.sin(this.t * 1.2));
        if (m.userData.uTime) m.userData.uTime.value = this.t;
      }
    }
    if (this.mask) this._glint(ctx, open, dt);
  }

  // A Mask's glint: a green point of light on each eye's highlight - unlit and additive, so only the dark shows it - when
  // the light where it stands is low and its eyes are open, now and then, fading in and out slowly (MaskTells)
  _glint(ctx, open, dt) {
    const d = Number.isFinite(ctx.dist) ? ctx.dist : 0;
    // (the eyes' opening followed gently: a flutter of the lids dims the glint a little, never flickers it)
    this.glintOpen = (this.glintOpen ?? 1) + (clamp(open) - (this.glintOpen ?? 1)) * (1 - Math.exp(-Math.max(0, dt || 0) * 5));
    const want = clamp(this.mask.tell ?? 0.5) * darkness(this.lightF) * (this.tellEnv || 0) * this.glintOpen * clamp(1 - (d - 10) / 14);
    if (want < 0.004 && !this.glint) return;
    if (!this.glint) {
      const g = new THREE.Group(); g.name = 'mask_glint';
      const dot = glowMaterial('#8affb4', 0), halo = glowMaterial(HOLLOW_GREEN, 0, haloTexture());
      for (let i = 0; i < 2; i++) {
        const q = new THREE.Mesh(gearPlane(0.5, 0.5), dot); q.position.z = -4.15; q.rotation.y = Math.PI; g.add(q);
        const hq = new THREE.Mesh(gearPlane(1.6, 1.6), halo); hq.position.z = -4.16; hq.rotation.y = Math.PI; g.add(hq);
      }
      g.userData = { dot, halo };
      this.j.head.add(g);
      this.glint = g;
    }
    const hl = (this.face && this.face.hl) || [];
    const g = this.glint, u = g.userData;
    u.dot.opacity = want * 0.85; u.halo.opacity = want * 0.3;
    g.visible = want > 0.004 && hl.length > 0;
    for (let i = 0; i < 2; i++) {
      const p = hl[i] || hl[0];
      if (!p) continue;
      const x = 4 - (p[0] + 0.5) / 2, y = 8 - (p[1] + 0.5) / 2;               // the face canvas's (0,0) is at (+4, 8)
      g.children[i * 2].position.set(x, y, -4.15); g.children[i * 2 + 1].position.set(x, y, -4.16);
    }
  }

  setPregnancy(f) {
    f = Math.max(0, Math.min(1, f || 0));
    if (!this.belly || Math.abs(f - this.pregF) < 0.005) return;
    this.pregF = f;
    // it shows from about the fourth month and grows steadily to a full, rounded bump at term
    const g = Math.max(0, Math.min(1, (f - 0.15) / 0.75));
    const e = Math.pow(g, 0.8);
    this.belly.visible = e > 0.02;
    this.belly.scale.set(0.72 + 0.3 * e, 0.75 + 0.27 * e, Math.max(0.001, e * 1.2));
  }

  // how far a dead body has decayed: 0 fresh .. 1 grey
  setRot(r) {
    r = Math.max(0, Math.min(1, r || 0));
    if (Math.abs(r - (this.rotF || 0)) < 0.01) return;
    this.rotF = r;
    for (const m of this.materials) if (m.userData.uRot) m.userData.uRot.value = r;
  }

  // ------------------------------------------------------------------ animation
  // s: {anim, pose, expr:[name,i], look:[x,y,z]|['yaw',v]|null, held, crouch, duck, sit, sleep, dead, uncon, speech, speed, yaw}
  // and, for a portrait (selfview.js), optionally: lids (0..1, the eyelids - closed below 0.3 without lying down),
  // flinch (0..1: the head jerks back, the shoulders come up), breath ([rate, depth]: panting, the slow breath of sleep)
  // and, held by the Hollow: hold {k, m, sg, sa, ey, sp...} (hollow/poses.js); their gear: crown, mark, lead; cloak
  update(dt, s, ctx = {}) {
    this.t += dt;
    poseOf(this);                                    // (whose hold is asked about below: a pose's pace may go by her own measures)
    const B = this.B, S = this.s;
    const px = (m) => m / S;                         // metres to skin pixels
    // held in one of the Hollow's devices: only the wheel walks (in place, at its step speed); a body carried along by a
    // beam, a sling or a belt never walks on air
    const hold = s.disp ? null : holdOf(s);
    // knocked down, out cold, dead: the body falls and lies as it falls (weapons/fall.js; nobody held, nobody in a bed). The
    // pose below is then the one they get up into
    const F = this.fall, fd = !!F && (F.on || !!s.dn) && !hold && !s.disp ? F.update(dt, s, ctx) : (F && F.stop(), false);
    const anim = fd ? (s.dead || s.uncon || !s.anim || DOWN_ANIMS.has(s.anim) ? 'idle' : s.anim) : s.dead || s.uncon ? 'down' : (s.anim || 'idle');
    const speed = hold ? (holdSpeed(hold) ?? 0) : (s.speed || 0);
    const moving = speed > 0.25;
    const fem = B.fem, kid = 1 - B.grow;
    // a hushed woman walking a Carillon call (s.called, audit 2 #5): the dazed, obedient walk - shorter steps
    const called = !!s.called && !hold && !s.disp && !s.dead && !s.uncon;
    const stride = this.dims.legLen * 1.15 * (called ? 0.7 : 1);
    // the walk (gait.js): the feet planted under them whichever way they go - ahead, back or to the side (s.mv, metres a
    // second in their own frame) - at its own pace; held in a device, the step in place as before
    const G = this.gait, mv = s.mv;
    const andr = this.andr || null;                  // (an android's own ways: android/moves.js)
    const walks = !hold && !s.disp && !s.sit && anim !== 'down' && anim !== 'sleep' && anim !== 'jump' && !s.fall && !(andr && andr.gait);
    if (!walks) this.phase += dt * speed / Math.max(0.2, stride) * Math.PI;
    if (Number.isFinite(s.yaw)) {
      const dy = this._yaw === undefined ? 0 : angleDiff(this._yaw, s.yaw) / Math.max(dt, 1e-3);
      this._yaw = s.yaw;
      this.yawV = (this.yawV || 0) + (clamp(dy, -12, 12) - (this.yawV || 0)) * (1 - Math.exp(-dt * 9));
    }
    const turns = walks && !moving && Math.abs(this.yawV || 0) > 0.5;
    if (walks) {
      G.ph = (this.phase - Math.PI / 2) / (Math.PI * 2);
      const o = this._gaitO;
      o.f = !moving ? 0 : mv ? mv[0] : speed; o.r = moving && mv ? mv[1] : 0; o.drop = this.dropS || 0; o.short = called ? 0.7 : 1;
      o.fem = fem; o.turn = turns ? this.yawV : 0;
      if (andr && andr.style) andr.style(o);
      if (this.rx) { o.limpL = this.rx.af.limpL; o.limpR = this.rx.af.limpR; o.weary = this.rx.af.wind; }
      G.step(dt, B, S, o);
      this.phase = G.ph * Math.PI * 2 + Math.PI / 2;
    }
    // at work at a device (hollow/chores.js): where its hands go - the hub's service target, or the chore's anchor
    const tendT = anim === 'work' && !hold && !s.disp && !s.dead && !s.sit && (s.tendT || s.tend) ? this._tendTarget(s, ctx) : null;
    let choreOn = false;
    const first = this.cur.shRX === undefined;       // (nothing drawn of it yet)
    const p = {};
    const w = Math.sin(this.phase), wc = Math.cos(this.phase);
    let hipsY = B.legLen, lean = 0, bob = 0, spin = 0;
    // breathing: a phase of its own, so its pace can change (panting, sleep) without a jump - begun from the model's own
    // clock, which starts somewhere different for everyone (a crowd never breathes in step)
    const br = s.breath;
    this.brPh = (this.brPh ?? (this.t - dt) * 1.7) + dt * (br ? br[0] : 1.7);
    const breathe = Math.sin(this.brPh) * (br ? br[1] : 0.015);
    p.chestX = breathe; p.spineX = 0; p.spineZ = 0; p.chestY = 0; p.chestZ = 0;
    p.shLX = 0.03; p.shLZ = -0.05 - fem * 0.03; p.shRX = 0.03; p.shRZ = 0.05 + fem * 0.03; p.elL = 0.12 + fem * 0.1; p.elR = 0.12 + fem * 0.1; p.wrL = 0; p.wrR = 0;
    p.shLY = 0; p.shRY = 0;
    p.hipLX = 0; p.hipRX = 0; p.knL = 0; p.knR = 0; p.anL = 0; p.anR = 0; p.hipLZ = 0; p.hipRZ = 0;
    p.headZ = 0; p.pelvisY = 0; p.pelvisZ = 0;
    const still = !hold && !moving && !called && !s.sit && !s.sleep && !s.dead && !s.uncon && !(andr && andr.flat) && (anim === 'idle' || anim === 'talk' || anim === 'stand_guard');
    // ---- standing at rest: weight shifts (more hip for women), breathing, idle variety and small fidgets
    if (still) {
      const w8 = Math.sin(this.t * 0.35 + B.legLen * 3);
      p.pelvisZ = w8 * (0.035 + fem * 0.03);
      p.spineZ = -w8 * (0.03 + fem * 0.02);
      if (w8 > 0) { p.knL = -0.14 * w8; p.anL = 0.1 * w8; p.hipLZ = -0.02 * w8 * fem; } else { p.knR = 0.14 * w8; p.anR = -0.1 * w8; p.hipRZ = -0.02 * w8 * fem; }
      p.shLZ -= breathe * 0.6; p.shRZ += breathe * 0.6;
      this.fidgetT = (this.fidgetT ?? 4 + Math.random() * 6) - dt;
      if (this.fidgetT <= 0) {
        // (with a weapon in the right hand it is the left that goes to the face, and nobody stretches with it)
        // (nor for a while after a blow: whoever is hurt looks about them and shifts their weight)
        const R = this.rx, sore = !!s.bd || (R && (R.live || this.t - (R.hits[R.hits.length - 1] ?? -99) < 25));
        const kinds = sore ? ['look', 'shift', 'look'] : s.hw ? ['look', 'face', 'shift', 'tilt', 'look'] : ['look', 'face', 'clothes', 'stretch', 'shift', 'tilt'];
        if (fem > 0.5 && !sore) kinds.push('hair', 'tilt', 'sway');
        this.fidget = { kind: kinds[Math.floor(Math.random() * kinds.length)], t: 0 };
        this.fidgetT = 6 + Math.random() * 9;
      }
      const f = this.fidget;
      if (f && !s.pose && !s.wp && !s.wa) {
        f.t += dt;
        const k = Math.sin(Math.min(1, f.t / 1.8) * Math.PI);
        if (f.kind === 'look') p.headY = Math.sin(f.t * 2.2) * 0.7 * k;
        else if (f.kind === 'face') { if (s.hw) { p.shLX = 0.03 + 1.0 * k; p.shLY = -0.6 * k; p.elL = 0.18 + 2.0 * k; } else { p.shRX = 0.03 + 1.0 * k; p.shRY = 0.6 * k; p.elR = 0.18 + 2.0 * k; } }
        else if (f.kind === 'clothes') { p.shLX = 0.03 + 0.35 * k; p.shRX = 0.03 + 0.35 * k; p.shLY = -0.9 * k; p.shRY = 0.9 * k; p.elL = 0.18 + 1.3 * k; p.elR = 0.18 + 1.3 * k; p.headX = 0.3 * k; }
        else if (f.kind === 'stretch') { p.shLZ = -0.05 - 2.6 * k; p.shRZ = 0.05 + 2.6 * k; p.elL = 0.3 * k; p.elR = 0.3 * k; p.chestX = -0.12 * k; p.headX = -0.2 * k; }
        else if (f.kind === 'shift') p.pelvisZ += 0.06 * k;
        else if (f.kind === 'tilt') { p.headZ = 0.22 * k; p.headX = -0.05 * k; }
        else if (f.kind === 'hair') { if (s.hw) { p.shLX = 0.9 * k; p.shLZ = -0.05 - 0.75 * k; p.shLY = -0.6 * k; p.elL = 0.2 + 2.2 * k; p.headZ = 0.12 * k; } else { p.shRX = 0.9 * k; p.shRZ = 0.05 + 0.75 * k; p.shRY = 0.6 * k; p.elR = 0.2 + 2.2 * k; p.headZ = -0.12 * k; } }
        else if (f.kind === 'sway') { p.pelvisZ += Math.sin(f.t * 3) * 0.06 * k; p.pelvisY = Math.sin(f.t * 3) * 0.08 * k; p.headZ = Math.sin(f.t * 3 + 1) * 0.06 * k; }
        if (f.t > 1.8) this.fidget = null;
      }
    } else this.fidget = null;
    let lieDown = 0;
    if (anim !== 'despair') this.despT = 0;
    // ---- gaits
    if (moving && !s.sit && anim !== 'down' && anim !== 'sleep') {
      // (the legs themselves come after the smoothing, planted; what the rest of the body does with each step is here)
      const run = walks ? G.run > 0.5 : speed > 3.2;
      const ahead = mv ? clamp(mv[0] / Math.max(0.2, speed), -1, 1) : 1;
      const A = (run ? 0.78 : clamp(speed / 3, 0.22, 0.5)) * (called ? 0.7 : 1) * (ahead < 0.3 ? 0.55 : 1);
      if (!walks) {
        p.hipLX = w * A; p.hipRX = -w * A;
        p.knL = -Math.max(0, -wc) * (run ? 1.3 : 0.8) - 0.05; p.knR = -Math.max(0, wc) * (run ? 1.3 : 0.8) - 0.05;
        p.anL = Math.max(0, w) * 0.2; p.anR = Math.max(0, -w) * 0.2;
      }
      const armA = A * (0.85 - fem * 0.3 + kid * 0.2) * (called ? 0.45 : 1);
      p.shLX = -w * armA; p.shRX = w * armA;
      p.elL = 0.2 + (run ? 0.9 : 0.15 + fem * 0.25) + Math.max(0, -w) * 0.3; p.elR = 0.2 + (run ? 0.9 : 0.15 + fem * 0.25) + Math.max(0, w) * 0.3;
      if (!walks) bob = Math.abs(wc) * px(run ? 0.04 : kid * 0.02);         // walking rises and falls through the planted legs
      lean = (run ? 0.2 : 0.045) * (ahead < 0 ? ahead * 0.6 : ahead);
      p.chestY = w * 0.06;
      if (fem > 0 && !run) {
        // a softer walk: feet placed toward the midline, hips sway and roll with the stride
        if (!walks) { p.hipLZ = 0.035 * fem; p.hipRZ = -0.035 * fem; }
        p.pelvisY = w * 0.13 * fem; p.pelvisZ = -wc * 0.06 * fem;
        p.chestY = -w * 0.07 * fem;
        p.shLZ -= 0.1 * fem; p.shRZ += 0.1 * fem;
        p.wrL = 0.25 * fem; p.wrR = 0.25 * fem;
      }
      if (B.masc > 0.5 && !run) { p.shLZ -= 0.04; p.shRZ += 0.04; }
    }
    // ---- the called walk (CLIENT 4.6): the arms hanging close to the sides, barely swinging, the head bowed, the gaze
    // unfocused (the lids below) - walking or stopped, never a word on screen
    if (called) {
      p.shLZ = -0.03; p.shRZ = 0.03; p.wrL = 0; p.wrR = 0;
      p.elL = Math.min(p.elL, 0.3); p.elR = Math.min(p.elR, 0.3);
      p.headX = 0.25; p.pelvisY *= 0.5; p.chestY *= 0.5;
    }
    const swing = (fq, a) => Math.sin(this.t * fq) * a;
    // ---- activities
    switch (anim) {
      case 'hammer': case 'chop': case 'mine': case 'build':
        p.shRX = 1.4 + swing(5, 0.7); p.elR = 0.6 + swing(5, 0.4); p.shLX = 0.6; p.elL = 0.8; lean = 0.15; break;
      case 'saw': p.shRX = 0.9 + swing(4, 0.25); p.elR = 1.0 + swing(4, 0.5); p.shLX = 0.7; p.elL = 0.9; lean = 0.25; break;
      case 'knead': case 'press':
        p.shLX = 0.9 + swing(3, 0.2); p.shRX = 0.9 + swing(3, 0.2); p.elL = 0.7; p.elR = 0.7; lean = 0.35 + swing(3, 0.05); break;
      case 'farm': case 'kneel': case 'garden': {
        // kneeling on one knee, working the soil with both hands
        p.hipLX = 1.5; p.knL = -1.5; p.anL = 0.05; p.hipRX = -0.12; p.knR = -1.5; p.anR = 1.0;
        lean = 0.5; p.shLX = 1.0 + swing(3, 0.25); p.shRX = 1.1 - swing(3, 0.25); p.elL = 0.5; p.elR = 0.5; p.headX = 0.35; break;
      }
      case 'pickup': case 'squat': {
        // a squat to reach the ground, knees together
        const k = anim === 'pickup' ? 0.85 + swing(2, 0.1) : 1;
        p.hipLX = 1.65 * k; p.hipRX = 1.65 * k; p.knL = -2.2 * k; p.knR = -2.2 * k; p.anL = 0.55 * k; p.anR = 0.55 * k;
        lean = 0.45 * k; p.shRX = 0.9 + 0.4 * k; p.elR = 0.2; p.shLX = 0.5 * k; p.elL = 0.9; p.hipLZ = -0.05; p.hipRZ = 0.05; p.headX = 0.3; break;
      }
      case 'bend': lean = 1.1; p.shLX = 1.2; p.shRX = 1.2; p.elL = 0.3; p.elR = 0.3; p.knL = -0.15; p.knR = -0.15; break;
      case 'work': {
        if (tendT) {
          // at a device's service point, in its chore's own style (hollow/chores.js): the hands at the work, the legs
          // together, the prop in the hand; the caste's hunch is added below as for every true form (the hands are drawn on
          // the body once it is eased: choreArms). A model first drawn at its work is in the middle of it
          this._co.snap = first;
          const co = chorePose(this, p, s, tendT, dt, this._co, this._anchorOf(s, ctx));
          lean = co.lean; choreOn = true;
          break;
        }
        // at work on a machine or at a bench (the Hollow tending a device, a rescuer working a captive free, a job with no
        // station of its own): standing, legs together, both hands forward at the work and busy in turn - a reach, a turn
        // of the wrist, never a sweep - the head bent to it
        const ph = seedPhase(this.app, 0.11), a = Math.sin(this.t * 2.6 + ph), b = Math.sin(this.t * 2.6 + ph + 2.1);
        p.shLX = 0.85 + a * 0.1; p.shRX = 0.8 - b * 0.1; p.shLY = -0.22; p.shRY = 0.22; p.shLZ = -0.06; p.shRZ = 0.06;
        p.elL = 1.0 + b * 0.16; p.elR = 1.05 + a * 0.16; p.wrL = a * 0.12; p.wrR = -b * 0.12;
        p.headX = 0.32; lean = 0.1; break;
      }
      case 'weave': case 'sew': case 'type': case 'write': case 'examine':
        p.shLX = 0.7; p.shRX = 0.7; p.elL = 1.1 + swing(6, 0.1); p.elR = 1.1 + swing(7, 0.1); lean = 0.18; break;
      case 'serve': case 'reach': p.shRX = 1.2 + swing(2, 0.2); p.elR = 0.3; break;
      case 'lecture': case 'preach': case 'talk':
        p.shRX = 0.5 + swing(2.3, 0.3); p.elR = 1.0 + swing(3.1, 0.3); p.shRZ = 0.2; p.shLX = 0.3 + swing(1.7, 0.2); p.elL = 0.6; break;
      case 'play_music': p.shLX = 0.9; p.shLY = -0.6; p.shLZ = -0.35; p.elL = 1.5; p.shRX = 0.5; p.shRY = 0.7; p.elR = 1.4 + swing(8, 0.2); break;
      case 'eat': case 'drink': { const k = (Math.sin(this.t * 1.6) + 1) / 2; p.shRX = 0.55 + k * 0.35; p.shRY = 0.55; p.shRZ = 0.05; p.elR = 1.6 + k * 0.8; p.chestX = 0.05; break; }
      case 'wash': p.shLX = 0.9; p.shRX = 0.9; p.elL = 1.0 + swing(5, 0.4); p.elR = 1.0 - swing(5, 0.4); lean = 0.3; break;
      case 'dress': p.shLX = 1.3 + swing(2, 0.3); p.shRX = 1.3 - swing(2, 0.3); p.shLY = -0.8; p.shRY = 0.8; p.elL = 1.6; p.elR = 1.6; break;
      case 'pray': p.shLX = 0.6; p.shRX = 0.6; p.shLY = -0.95; p.shRY = 0.95; p.elL = 1.75; p.elR = 1.75; p.headX = 0.35; break;
      case 'stand_guard': p.shLZ = -0.04; p.shRZ = 0.04; p.chestX = -0.04; break;
      case 'look_around': p.headY = Math.sin(this.t * 0.8) * 0.9; break;
      case 'dizzy': { // just set down out of a capsule: a hand to the forehead, swaying, unsteady on their feet
        const sw = Math.sin(this.t * 2.1), sw2 = Math.sin(this.t * 1.3 + 1.0);
        p.shRX = 1.0; p.shRY = 0.5; p.shRZ = 0.25; p.elR = 2.45;
        p.shLX = 0.25 + sw * 0.15; p.shLZ = -0.35; p.elL = 0.3;
        p.headX = 0.15 + sw2 * 0.06; p.headZ = sw * 0.16; p.chestX = 0.06;
        p.knL = -0.2; p.knR = -0.2; lean = 0.08 + sw2 * 0.05; break;
      }
      case 'look_down': p.headX = 0.5; break;
      case 'nod': p.headX = 0.15 + swing(7, 0.15); break;
      case 'wave': p.shRZ = 2.5; p.shRX = 0.2; p.elR = 0.5 + swing(9, 0.45); p.headZ = 0.08; break;
      case 'embrace': p.shLX = 1.3; p.shRX = 1.3; p.shLY = -0.9; p.shRY = 0.9; p.shLZ = -0.2; p.shRZ = 0.2; p.elL = 1.3; p.elR = 1.3; break;
      case 'fight_stance': p.shLX = 1.0; p.shRX = 0.8; p.shLY = -0.6; p.shRY = 0.5; p.elL = 1.9; p.elR = 2.0; p.knL = -0.35; p.knR = -0.35; p.hipLX = 0.25; p.hipRX = 0.25; lean = 0.1; break;
      case 'vomit': lean = 0.8; p.shLX = 0.4; p.shRX = 0.4; break;
      case 'jump': p.hipLX = 0.6; p.hipRX = 0.6; p.knL = -1.0; p.knR = -1.0; p.shLX = -0.4; p.shRX = -0.4; break;
      case 'dance': this._dance(p, B, (o) => { hipsY += o.dy || 0; spin = o.spin || 0; }); break;
      case 'clap': { const k = (Math.sin(this.t * 9) + 1) / 2; p.shLX = 0.9; p.shRX = 0.9; p.shLY = -0.7 - k * 0.25; p.shRY = 0.7 + k * 0.25; p.elL = 1.2; p.elR = 1.2; break; }
      case 'cheer': {
        // jumping for joy: little hops with both arms thrown up, a twirl now and then
        const hop = Math.max(0, Math.sin(this.t * 7.5));
        hipsY += px(0.16) * hop; p.hipLX = 0.25 * hop; p.hipRX = 0.25 * hop; p.knL = -0.5 * hop; p.knR = -0.5 * hop;
        p.shLZ = -2.6 - swing(7.5, 0.2); p.shRZ = 2.6 + swing(7.5, 0.2); p.elL = 0.3; p.elR = 0.3; p.chestX = -0.12; p.headX = -0.2;
        if (Math.sin(this.t * 0.9) > 0.85) spin = 7;
        break;
      }
      case 'giddy': { // a happy little sway and clap for those past jumping
        const k = (Math.sin(this.t * 6) + 1) / 2; p.shLX = 0.9; p.shRX = 0.9; p.shLY = -0.7 - k * 0.25; p.shRY = 0.7 + k * 0.25; p.elL = 1.2; p.elR = 1.2;
        p.pelvisZ = swing(3, 0.07); p.headZ = swing(3, 0.1); p.headX = -0.12; break;
      }
      case 'cry': {
        // face in the hands, shoulders shaking with each sob
        const sob = Math.max(0, Math.sin(this.t * 5.5)) * (Math.sin(this.t * 0.7) > -0.3 ? 1 : 0.3);
        p.shLX = 1.55; p.shRX = 1.55; p.shLY = -0.55; p.shRY = 0.55; p.shLZ = 0.15; p.shRZ = -0.15; p.elL = 2.35; p.elR = 2.35;
        p.headX = 0.45 + sob * 0.06; p.chestX = 0.18 + sob * 0.05; p.spineX = 0.1; lean = 0.12;
        p.shLZ += sob * 0.05; p.shRZ -= sob * 0.05; p.knL = -0.12; p.knR = -0.05;
        break;
      }
      case 'despair': {
        // sinking down: first onto the knees, then forward onto the hands - head hanging, sobbing
        this.despT = (this.despT || 0) + dt;
        const k = clamp(this.despT / 2.5);                 // knees
        const f = clamp((this.despT - 4) / 2.5);           // forward onto all fours
        const sob = Math.max(0, Math.sin(this.t * 4.5));
        p.hipLX = 1.35 * k - 0.2 * f; p.hipRX = 1.35 * k - 0.2 * f; p.knL = -2.6 * k; p.knR = -2.6 * k; p.anL = 1.2 * k; p.anR = 1.2 * k;
        lean = 0.25 * k + 0.85 * f;
        // arms: first to the face, then down to the floor in front of the knees (palms on the ground)
        p.shLX = lerp(1.5, 1.35, f) + sob * 0.05 * (1 - f); p.shRX = lerp(1.5, 1.35, f); p.elL = lerp(2.3, 0.1, f); p.elR = lerp(2.3, 0.1, f);
        p.shLY = -0.5 * (1 - f); p.shRY = 0.5 * (1 - f); p.shLZ = -0.1 * f; p.shRZ = 0.1 * f;
        p.headX = 0.5 + sob * 0.08; p.chestX = 0.1 + sob * 0.06;
        break;
      }
      case 'rage': {
        // fists clenched, stamping, a fist shaken at the sky
        const st = Math.max(0, Math.sin(this.t * 6));
        p.hipLX = 0.5 * st; p.knL = -0.7 * st; p.shLX = 0.25; p.shLZ = -0.25; p.elL = 1.9; p.shRX = 2.6 + swing(12, 0.15); p.shRZ = 0.2; p.elR = 0.7 + swing(12, 0.3);
        p.chestX = 0.1; p.headX = -0.25; lean = 0.08; break;
      }
      case 'sulk': p.shLX = 0.42; p.shRX = 0.42; p.shLY = -1.25; p.shRY = 1.25; p.elL = 1.95; p.elR = 1.85; p.headX = 0.25; p.headZ = 0.12;
        p.pelvisZ = 0.06; p.knR = -0.3; p.anR = 0.2; break;
      case 'phone': p.shRX = 1.0; p.shRY = 0.9; p.shRZ = 0.35; p.elR = 2.5; p.headZ = 0.12; p.shLX = 0.15; p.elL = 0.5; break;
      case 'faint': case 'down': case 'unconscious': case 'dead': case 'knockdown': lieDown = 1; break;
      case 'sleep': lieDown = s.sit ? 0 : 1; break;
      case 'crouch': case 'sneak': p.hipLX += 0.9; p.hipRX += 0.9; p.knL -= 1.5; p.knR -= 1.5; p.anL += 0.6; p.anR += 0.6; lean += 0.35; break;
      default: break;
    }
    if (andr) { const o = andr.work(p, anim, s, dt, moving, w); if (o) { lean += o.lean; hipsY += o.dy; if (o.lie) lieDown = o.lie; if (o.spin) spin = o.spin; } }
    this._choreOn = choreOn;                        // (the feelings below leave a chore's hands at the work)
    // ---- held in one of the Hollow's devices: the device decides (out cold in a frame, she hangs in it - never lies down
    // but in a berth)
    if (hold) lieDown = 0;
    // ---- poses (server-chosen or idle) - never on the dead, who lie straight and still
    if (!s.dead) this._pose(p, s.pose, B);
    else { p.shLZ = -0.25; p.shRZ = 0.25; p.elL = 0.2; p.elR = 0.25; p.headZ = 0.25; p.knL = -0.1; p.knR = -0.05; }
    if (s.fi && !s.dead && !hold && !s.disp && !fd && !lieDown) lean += ablazePose(p, this.t, seedPhase(this.app, 0.37));
    // ---- a weapon on them, or on someone else, or heard: what the body says to that (weapons/poses.js; which, and how
    // frightened: ai/gunpoint.py)
    const wp = s.wp && !s.dead && !s.uncon && !s.sleep && !s.fi && !hold && !s.disp && !fd && !lieDown && !this.alien ? s.wp : null;
    const W = this.wpS;
    W.on = !!wp;
    if (wp || W.prone > 0) {
      const o = this._weaponPose(p, wp, s, dt, lean, moving, choreOn || !IDLE_ANIMS.has(anim), fd || !!hold || !!s.disp || !!s.dead);
      lean = o.lean; hipsY += o.dy;
    } else { W.name = null; W.turn = 0; W.quick = 1; W.prop = null; W.down = false; W.low = Math.max(0, W.low - dt); }
    // ---- everything up to here speaks of the torso as people do: a positive lean, spineX or chestX bows it forward. The
    // joints turn the other way about (positive tips the torso back - the sense the Hollow's poses, the chores and the
    // Display Stand's are written in), so it is turned over here, once; the feelings and the flinch below, written the
    // same way, are turned over round their own additions
    const tip = () => { lean = -lean; p.chestX = -p.chestX; p.spineX = -p.spineX; };
    if (!choreOn && !hold && !s.disp) tip();
    // ---- the true form's stance (hollow/alien.js): bent forward by its caste's hunch, the head raised, arms held off
    if (this.alien && !s.dead && !s.disp && !hold && !lieDown && !s.sit) alienPosture(p, this.alien, this.t);
    // ---- the body shows the feeling: posture, tension and tremble layered over whatever they are doing
    const busyAnim = ['cheer', 'giddy', 'cry', 'despair', 'rage', 'sulk', 'dance', 'sleep', 'down', 'dead', 'faint', 'unconscious', 'fight_stance'].includes(anim);
    // (someone held in a device keeps the posture her device was fitted to)
    if (andr) { if (!choreOn && !hold && !s.disp) tip(); lean += andr.stance(p, s, moving, busyAnim); if (!choreOn && !hold && !s.disp) tip(); }
    if (!lieDown && !busyAnim && !(andr && andr.flat)) {
      const own = !hold && !s.disp;
      if (own) tip();
      this._emotionLayer(p, s, B, moving, (o) => { if (o.lean) lean += o.lean; if (o.dy) hipsY += o.dy; });
      if (own) tip();
    }
    // ---- a flinch (a blow, a fright): the head jerks back, the shoulders come up and in
    if (s.flinch > 0.01 && !lieDown) {
      const f = clamp(s.flinch);
      p.headX = (p.headX || 0) - 0.3 * f; p.headZ = (p.headZ || 0) + 0.1 * f; p.chestX += (hold || s.disp ? -0.12 : 0.12) * f;
      p.shLZ += 0.14 * f; p.shRZ -= 0.14 * f; p.elL = Math.max(p.elL, 0.6 * f); p.elR = Math.max(p.elR, 0.6 * f);
    }
    // ---- held in a Display Stand's field (display_pose.js): the cuffs pose the floating body, the person's own state
    // (struggle, sag, a flinch, dizziness, the mode's head) moves it; out cold or dozing they hang limp, never lie down
    // ---- held in a device of the Hollow (hollow/poses.js): its fixed pose - lying, standing, seated, curled, kneeling,
    // floating - moved by her own struggle, sag and mode
    let ho = null;
    if (s.disp) { const o = displayPose(this, p, s, dt); lieDown = 0; hipsY = o.hipsY; lean = o.lean; }
    else if (hold) { ho = holdPose(this, p, s, hold, dt); lieDown = ho.lie ? 1 : 0; hipsY = ho.hipsY; lean = ho.lean; if (ho.spin) spin = ho.spin; }
    const fixed = !!(s.disp || hold);      // (held: never crouching, sitting, holding something or planting the feet)
    if ((s.crouch || s.duck) && !fixed) { p.hipLX += 0.7; p.hipRX += 0.7; p.knL -= 1.2; p.knR -= 1.2; p.anL += 0.45; p.anR += 0.45; lean -= s.duck ? 0.45 : 0.3; }
    if (s.sit && !lieDown && !fixed) {
      hipsY = px(0.04) + B.legD * 0.3; p.hipLX = 1.5; p.hipRX = 1.5; p.knL = -1.45; p.knR = -1.45; p.anL = 0; p.anR = 0;
      if (fem > 0.5) { p.hipLZ = 0.06; p.hipRZ = -0.06; p.knL = -1.35; p.knR = -1.55; }
      if ((anim === 'idle' || anim === 'sit') && !W.on) { p.shLX = 0.35; p.shRX = 0.35; p.elL = 0.75; p.elR = 0.75; if (fem > 0.5) { p.shLY = -0.35; p.shRY = 0.35; } }
    }
    if (s.held && !s.hw && !s.dead && !fixed && !choreOn && !['hammer', 'chop', 'mine', 'saw', 'build', 'eat', 'drink', 'play_music', 'dance'].includes(anim) && !s.pose && !W.on) {
      p.elR = Math.max(p.elR, 0.7); p.shRX = Math.max(p.shRX, 0.25);
    }
    // (a head, a body, a limb, an armful of something: both arms before them, or the one it hangs from - android/held.js)
    if ((s.hh || s.ad && s.ad.ar) && !fixed && !choreOn && HumanModel.armsFor) HumanModel.armsFor(p, s);
    this._lf = false; if (s.rg && !fixed && !choreOn && HumanModel.armFor) HumanModel.armFor(this, p, s);      // (somebody in a lantern, on their arm: android/worn.js)
    // ---- foot planting on steps and slabs (two-bone IK on each leg)
    if (!moving && !lieDown && !s.sit && !fixed && ctx.ground && anim !== 'farm' && anim !== 'pickup' && anim !== 'squat' && anim !== 'kneel') {
      const gl = px(ctx.ground(-1)), gr = px(ctx.ground(1));
      for (const [side, gh] of [['L', gl], ['R', gr]]) {
        if (gh > px(0.02) && gh < px(0.6)) {
          const L1 = B.thighLen, L2 = B.shinLen;
          const D = clamp(L1 + L2 - gh, Math.abs(L1 - L2) + 0.01, L1 + L2 - 0.001);
          const kneeA = Math.PI - Math.acos(clamp((L1 * L1 + L2 * L2 - D * D) / (2 * L1 * L2), -1, 1));
          const hipA = Math.acos(clamp((L1 * L1 + D * D - L2 * L2) / (2 * L1 * D), -1, 1));
          p['hip' + side + 'X'] += hipA; p['kn' + side] -= kneeA; p['an' + side] += kneeA - hipA;
        }
      }
    }
    // ---- keep the feet (or a kneeling knee) on the ground: the pelvis height follows the lowest point of the legs
    // (a device's standing and kneeling poses too: a frame's sag, the wheel's step, the echo's knees)
    let follow = null;
    if (!s.sit && !lieDown && (!fixed || (ho && ho.follow)) && anim !== 'jump') {
      const thick = W.on || W.low > 0 ? B.legD / 2 : 0;
      const lowest = Math.min(legLow(B, p.hipLX, p.knL, thick), legLow(B, p.hipRX, p.knR, thick));
      follow = hipsY - B.legLen;
      // (how much lower than upright the pose stands: the walk goes that much lower too)
      this.dropS = lerp(this.dropS || 0, Math.max(0, B.legLen + lowest), 1 - Math.exp(-dt * 10));
      hipsY = -lowest + (hipsY - B.legLen);           // keep extra offsets (dance bounce, stance) on top
    } else this.dropS = 0;
    // ---- smoothing towards the targets (a fright is quicker than that; and nobody springs up off their knees)
    const k = 1 - Math.exp(-dt * (andr ? andr.servo : 12) * W.quick), kl = W.low > 0 && !W.down && !moving ? 1 - Math.exp(-dt * 4.5) : k;
    const c = this.cur;
    // (the legs' own targets are smoothed apart: c holds them as drawn, the walk's steps in them)
    const legC = this.legC || (this.legC = {});
    for (const key of LEG_KEYS) if (legC[key] !== undefined) c[key] = legC[key];
    for (const key in p) c[key] = c[key] === undefined ? p[key] : lerp(c[key], p[key], kl !== k && LEG_SET.has(key) ? kl : k);
    for (const key in c) if (!(key in p) && typeof c[key] === 'number' && !['lie', 'hipsY', 'lean', 'spin'].includes(key)) c[key] = lerp(c[key], 0, k);
    const j = this.j;
    c.lie = lerp(c.lie || 0, lieDown, 1 - Math.exp(-dt * 4));
    c.hipsY = lerp(c.hipsY ?? hipsY, hipsY - bob, kl);
    if (follow !== null && !fixed && (W.on || W.low > 0)) {
      // (down on their knees and up again: the height goes with the legs as they are on the way, not as they are to be)
      W.dy += (follow - W.dy) * k;
      const at = -Math.min(legLow(B, c.hipLX, c.knL, B.legD / 2), legLow(B, c.hipRX, c.knR, B.legD / 2)) + W.dy;
      W.fol = Math.min(1, W.fol + dt * 6); c.hipsY = lerp(c.hipsY, at, W.fol);
    } else { W.dy = 0; W.fol = 0; }
    c.lean = lerp(c.lean || 0, lean, kl);
    for (const key of LEG_KEYS) legC[key] = c[key] || 0;
    // ---- a chore's hands (hollow/chores.js choreArms), on the body as it is now drawn: out to the work close by the unit's own
    // body and back the same way when it ends, solved, not eased; a unit struck down, seated, held, or with a weapon in its
    // hands or before it once the chore is over, lets go at once
    const co = choreOn ? this._co : null;
    const holds = co && co.prop ? co.prop : (fixed || s.hw || this._laden ? null : s.held || W.prop || null);
    if (choreOn || this._hands) {
      this._hands = fixed || fd || lieDown || s.sit || s.dead || s.uncon || (!choreOn && (s.hw || W.on)) ? choreDrop(this._co)
        : choreArms(this, c, dt, this._co, choreOn && !s.pose, (this.toolKey || this.heldKey || null) !== holds, s.yaw, ctx.worldPos);
      // (no idle fidget - a scratch, a stretch of the arms - for a while after a chore: it stands beside a captive still)
      this.fidgetT = Math.max(this.fidgetT || 0, 6);
    }
    // the walk takes the legs as they set off and gives them back as they stop
    const walkOn = walks && (moving || turns) && !lieDown;
    G.w = clamp(G.w + (walkOn ? 1 : -1) * dt * (walkOn ? 8 : 5));
    const gw = walks ? G.w * G.w * (3 - 2 * G.w) : 0;
    j.hips.position.set(G.sway * gw, lerp(lerp(c.hipsY, G.h + (c.hipsY - B.legLen + (this.dropS || 0)) * 0.5, gw), px(this.dims.H * 0.09), c.lie), 0);
    this.spinA = spin ? ((this.spinA || 0) + spin * dt) % (Math.PI * 2) : (this.spinA || 0) + angleDiff(this.spinA || 0, 0) * k;
    // lying down (sleep, fainting, death): turn over and lie back, head toward the facing (the pillow), face up,
    // resting on the back rather than sinking into the bed or the ground
    this.root.rotation.set(-c.lie * Math.PI / 2, this.spinA + c.lie * Math.PI, 0);
    this.root.position.y = c.lie * (B.hipsD / 2 + B.hipsZ + 0.1) * S;
    this.root.position.z = 0;
    j.hips.rotation.set(0, c.pelvisY || 0, c.pelvisZ || 0);
    if (gw > 0.001 && c.lie < 0.5) {
      const Q = j.hips.quaternion, O = LEG_OUT;
      for (let sd = -1; sd < 2; sd += 2) {
        const f = sd < 0 ? G.footL : G.footR, P = sd < 0 ? G.L : G.R, n = sd < 0 ? 'L' : 'R';
        legTo(B, j.hips.position, Q, sd, f[0], f[1], f[2], O);
        // the sole flat while it is down, the heel up as it pushes off, the toes up as it comes through
        const flat = -(O[0] + O[2]);
        const an = P[2] < 1 ? flat - Math.max(0, P[2] - 0.72) * 1.3 * (mv && mv[0] < 0 ? 0 : 1) : lerp(flat, 0.12, 0.7);
        c['hip' + n + 'X'] = lerp(c['hip' + n + 'X'], O[0], gw); c['hip' + n + 'Z'] = lerp(c['hip' + n + 'Z'] || 0, O[1], gw);
        c['kn' + n] = lerp(c['kn' + n], O[2], gw); c['an' + n] = lerp(c['an' + n], clamp(an, -0.6, 0.55), gw);
      }
    }
    j.spine.rotation.set(c.lean * 0.6 + (c.spineX || 0), -(c.pelvisY || 0) * 0.5, c.spineZ || 0);
    j.chest.rotation.set(c.lean * 0.4 + (c.chestX || 0), c.chestY || 0, c.chestZ || 0);
    if (W.turn > 0) {
      // face down (weapons/poses.js pronePose): the whole of them turned over about the knees, the pelvis where it was (never
      // further than the back has straightened by then: the face would go through the floor)
      const th = Math.min(W.turn * Math.PI / 2, Math.max(0, 1.56 + Math.min(0, j.spine.rotation.x + j.chest.rotation.x))), h = j.hips.position.y;
      const w8 = clamp(th * 5), flat = Math.max(B.hipsD / 2 - B.hipsZ, B.chestD / 2 + B.bust * 0.7) + 0.3;
      this.root.rotation.x -= th;
      this.root.position.y += w8 * (flat * (1 - Math.cos(th)) + (B.thighLen + 2 - h) * Math.cos(th)) * S;
      this.root.position.z = h * Math.sin(th) * S;
    }
    j.shoulderL.rotation.set(c.shLX, c.shLY || 0, c.shLZ); j.shoulderR.rotation.set(c.shRX, c.shRY || 0, c.shRZ);
    j.elbowL.rotation.x = c.elL; j.elbowR.rotation.x = c.elR;
    j.hipL.rotation.set(c.hipLX, 0, c.hipLZ || 0); j.hipR.rotation.set(c.hipRX, 0, c.hipRZ || 0);
    j.kneeL.rotation.x = c.knL; j.kneeR.rotation.x = c.knR;
    j.ankleL.rotation.x = c.anL; j.ankleR.rotation.x = c.anR;
    // ---- a blow, and what is left of one: the back, the pelvis, the legs under it (weapons/reactions.js; the head, the
    // face and the hands further down). Held in a device, lying or dead, a body only jerks
    const rx = this.rx && (this.rx.live || s.bd) ? this.rx : null;
    const own = !fixed && !fd && c.lie < 0.35 && !s.dead && !s.uncon && !s.sleep;
    // (a weapon in their hands first: how they stand to use it, the weight behind a blow - weapons/npcweapon.js)
    const arms = this.arms, armed = !!arms && !fd && !fixed && (s.hw || arms.w || arms.swing || arms.ref);
    if (armed) arms.body(dt, s, c, gw, own && !s.sit && anim !== 'jump' && !W.on);
    if (rx) { rx.step(dt, s, own); if (!fd) rx.body(s, c, gw, own && !s.sit && anim !== 'jump'); }
    else if (this.rx) this.rx.rest();
    if (fd) F.body(c);
    // (held in a Display Stand, and its current through them: over the pose, nothing of it slowed down)
    const el = s.disp ? s.disp.el || null : null, out = !!s.uncon || (!!s.disp && s.disp.m === 'limp');
    if (!s.disp) this.volt = null;
    else if (!this.volt && el) this.volt = new VoltBody(this);
    const volt = this.volt;
    if (volt) { volt.step(dt, el, s.disp, out); if (volt.live) volt.body(); }
    // ---- skirts follow the legs
    if (this.skirts.length) {
      // (a current through the legs is not in the pose: where it has thrown them)
      const jl = volt && volt.live, hl = jl ? j.hipL.rotation.x : c.hipLX, hr = jl ? j.hipR.rotation.x : c.hipRX, kl = jl ? j.kneeL.rotation.x : c.knL, kr = jl ? j.kneeR.rotation.x : c.knR;
      const fwd = Math.max(0, hl, hr), back = Math.max(0, -Math.min(hl, hr));
      const spread = Math.max(0, -(c.hipLZ || 0), c.hipRZ || 0);
      const shin = Math.max(hl + kl, hr + kr);
      // the floor she stands or sits over, in the hips' frame (skin px): her lower ankle's plane (where the feet-on-the-
      // floor rule and the seated poses put it) - a long hem rests on it, never through it (on the transit car's 0.11 m
      // seat a gown's back hem hung 12-22 cm through the floor; WP-19's measure and fix)
      const soleL = -B.thighLen * Math.cos(hl) - B.shinLen * Math.cos(hl + kl);
      const soleR = -B.thighLen * Math.cos(hr) - B.shinLen * Math.cos(hr + kr);
      // (no floor in her hips' frame when she lies, or a device turns the whole of her - on her side in the Hush Cradle,
      // holdGroup's rz 1.45: the plane under her soles would be sideways, and the cloth carried along it flared out; nor
      // when she floats in a Display Stand's field: the hem hangs free of her soles)
      const ht = this.holdTurn;
      const turned = !!hold && (holdLying(hold) || !!(ht && (Math.abs(ht.rz) > 0.5 || Math.abs(ht.rx) > 0.5)));
      const flat = fd ? F.flat : Math.max(c.lie, W.turn), floor = flat > 0.5 || turned || fd || s.disp ? null : Math.min(soleL, soleR);
      for (const sk of this.skirts) sk.update({ fwd, back, spread, shin, lie: flat, floor, roll: c.pelvisZ || 0, lap: !turned });
    }
    // ---- look-at with neck and head limits; the server turns the body when the target leaves the cone
    // pitch: positive bows the head (looks down). A device that holds the head (the memory loom's halo, the organ's
    // plate, the chrysalis) ignores a look target; lying in a berth the head may still turn from side to side.
    // (a torso bowed forward - running, crouched, bent to something - and the head raised again by as much to look ahead;
    // what a device, a chore or a true form's hunch does with the head is reckoned in their own poses)
    let tyaw = 0, tpitch = c.headX || 0;
    const upright = !fixed && !choreOn && !this.alien, bowed = -(j.spine.rotation.x + j.chest.rotation.x);
    if (s.look && s.look[0] !== 'yaw' && ctx.worldPos && !(ho && !ho.look) && !(W.prone > 0.3)) {
      const eye = ctx.worldPos.clone(); eye.y += this.dims.eye || this.dims.H * 0.9;
      const dx = s.look[0] - eye.x, dy = s.look[1] - eye.y, dz = s.look[2] - eye.z;
      const yawTo = Math.atan2(-dx, -dz);
      tyaw = angleDiff((s.yaw || 0) + (this.spinA || 0), yawTo);
      tpitch = -Math.atan2(dy, Math.hypot(dx, dz)) + (c.headX || 0) * 0.5;
      if (upright) tpitch -= bowed;
    } else {
      if (c.headY) tyaw = c.headY;
      if (upright && (moving || s.crouch || s.duck || anim === 'crouch' || anim === 'sneak' || anim === 'fight_stance')) tpitch -= bowed * 0.85;
    }
    if (c.lie > 0.3) { tpitch = 0; if (!(ho && ho.headLying)) tyaw = 0; }     // lying down: the head rests
    const lim = 1.22;  // ~70 degrees
    const hy = clamp(tyaw, -lim, lim), hp = clamp(tpitch, upright && bowed > 0 ? -0.5 - Math.min(0.45, bowed * 0.6) : -0.5, 0.6);
    this.headYaw = lerp(this.headYaw, hy, 1 - Math.exp(-dt * 6));
    this.headPitch = lerp(this.headPitch, hp, 1 - Math.exp(-dt * 6));
    j.neck.rotation.set(-this.headPitch * 0.35 + (c.neckX || 0), this.headYaw * 0.4, 0);     // (neckX: tipped back further)
    j.head.rotation.set(-this.headPitch * 0.65, this.headYaw * 0.6, (c.headZ || 0) + Math.sin(this.t * 0.7) * 0.015);
    if (armed) arms.head();
    if (fd) F.head(); else if (rx) rx.head();
    if (volt && volt.live) volt.head();
    // eyes: what the head can't turn to, the eyes follow (iris moves a texel left/right, up/down); a device may move them
    const ey = clamp(tyaw - hy, -0.5, 0.5), ep = clamp(tpitch - hp, -0.4, 0.4);
    const gz = ho && ho.gaze;
    this.eyeYaw = lerp(this.eyeYaw, (gz ? gz[0] * 0.22 : ey) + Math.sin(this.t * 0.37) * 0.05, 1 - Math.exp(-dt * 18));
    this.eyePitch = lerp(this.eyePitch, gz ? gz[1] * 0.22 : ep, 1 - Math.exp(-dt * 18));
    // ---- face: blinking, expression, talking
    const vf = volt && volt.live && !s.dead ? volt.face(out) : null;                 // (the current's own faces: even out cold)
    const [en, ei] = vf || (ho && ho.expr) || (fd && F.face()) || (rx && own && rx.face()) || (s.fi && !hold && !s.dead && !s.uncon ? ABLAZE : s.expr) || ['neutral', 0];
    // (held in a field, the eyes follow the person's state too: squeezed shut enduring it, half-lidded hanging limp)
    // (a portrait sets the lids itself: half-lidded and tired, shut asleep - upright, not lying down)
    // (held in a device: the lids the server sends, or the mode's)
    const lids = vf && vf[2] !== null ? vf[2] : Number.isFinite(s.lids) ? clamp(s.lids) : s.disp && Number.isFinite(s.disp.ey) ? clamp(s.disp.ey) : ho ? clamp(ho.lids) : called ? 0.6 : 1;
    const under = !vf && !!(s.sleep || s.dead || s.uncon), shut = lids < 0.3 && !under;
    const closed = under || lids < 0.3;
    // blinking: a person's every few seconds; a Mask's (and a true form's) its own way - long stares, then a slow blink or
    // a flutter of three (hollow/alien.js MaskTells); none while a device holds the eyes open
    let lid = 1;
    if (this.tells) { const tl = this.tells.step(dt); lid = tl.open; this.tellEnv = tl.glint; }
    else {
      this.blinkT -= dt;
      if (this.blinkT <= 0) { this.blink = 0.16; this.blinkT = 1.8 + Math.random() * 4.5; if (Math.random() < 0.12) this.blinkT = 0.35; }
      this.blink = Math.max(0, this.blink - dt);
      lid = this.blink > 0 ? (this.blink > 0.11 || this.blink < 0.04 ? 0.5 : 0.1) : 1;
    }
    if (ho && ho.noBlink) lid = 1;
    const open = closed ? 0 : Math.min(lids, lid);
    let talk = 0;
    const talking = vf && volt.J ? 0 : s.speech ? 1 : ho ? ho.talk || 0 : 0;         // (not with that going through them)
    if (talking && (!closed || shut)) {
      this.talkT += dt;
      talk = (Math.sin(this.talkT * 15) * 0.5 + 0.5) * (Math.sin(this.talkT * 2.7) > -0.55 ? 1 : 0.05) * talking;
    } else this.talkT = 0;
    const blush = en === 'blushing' || en === 'smitten' || en === 'ashamed' ? clamp(ei * 1.5) : 0;
    if (!ctx.far) {
      const g = [clamp(this.eyeYaw / 0.22, -1, 1), clamp(this.eyePitch / 0.22, -1, 1)];
      // (eyes shut in the field keep the face's feeling - a pained squeeze reads as shut - rather than a sleepy face)
      if (s.bd || !s.dead) this.hurtF = s.bd || (el && (el.n || el.m) ? el.n ? BLOODY_NOSE : BLOODY_MOUTH : null);     // (the dead keep the face they died with)
      this.face.update({ expr: [closed && !s.dead && !shut ? 'sleepy' : en, ei], open, gaze: g, talk, blush, closed: closed && !(shut && en === 'pain'), dead: s.dead, hurt: this.hurtF });
    }
    // ---- hair, tails and capes sway with movement (a true form's dorsal tubes drift on their own, slowly)
    // (they stream out behind someone running, hang straight down from a back that is bent - lying on it, never through it -
    // and swing on as the head or the shoulders are jerked)
    const back = j.spine.rotation.x + j.chest.rotation.x, ahead = mv ? clamp(mv[0] / Math.max(0.2, speed), -1, 1) : 1;
    const nape = back + j.neck.rotation.x + j.head.rotation.x;
    for (const h of this.hinges) {
      const wob = Math.sin(this.t * (moving ? 6 : 1.6) + h.k) * (moving ? 0.07 : 0.025) * h.sway + (h.drift ? Math.sin(this.t * 0.8 + h.k) * h.drift : 0);
      let at;
      if (fixed) at = (h.cape ? 0.2 : 0) + wob - (c.lean || 0) * 0.5;               // (held: as her device was fitted)
      else if (fd) at = F.hang(h.piv.parent === j.head, h.side);                      // (down on the ground: whichever way that is)
      else {
        const stream = (h.cape ? 0.1 + clamp(speed * 0.12, 0, 0.7) * Math.max(0, ahead) : clamp(speed * 0.07, 0, 0.35) * h.sway * Math.max(0, ahead));
        at = clamp(-(h.piv.parent === j.head ? nape : back) * 0.9 + W.turn * 1.5, -1.1, h.side ? 0.5 : 0.05) - stream + wob;
      }
      const onEnd = volt ? volt.hairK : 0;                                          // (a charge on them: it stands up)
      if (onEnd > 0.02) at = volt.hang(h, at);
      h.piv.rotation.x = lerp(h.piv.rotation.x, at, 1 - Math.exp(-dt * (onEnd > 0.05 ? 18 : 6)));
      if (h.swing) h.piv.rotation.z = lerp(h.piv.rotation.z, Math.sin(this.t * 1.3 + h.k) * 0.06 + (c.pelvisY || 0) * 0.3 * h.side, 1 - Math.exp(-dt * 5));
      // (the figure turned on its side - curled in a cradle: hanging hair falls the way the ground is)
      if (this.holdTurn && !h.drift) h.piv.rotation.z = lerp(h.piv.rotation.z, -this.holdTurn.rz * 0.9, 1 - Math.exp(-dt * 5));
    }
    // ---- in the right hand: a chore's prop (one of the hive's tools, or an item), else what the snapshot says it holds; never
    // anything while held in a device or a field, nor beside a weapon or what fills their arms (android/held.js: placed at the
    // hands as they are now)
    this._laden = !(co && co.prop) && !fixed && !s.hw && !!HumanModel.hands && !!HumanModel.hands(this, s, dt);
    this._inHand(this._laden ? null : holds, co, first || !(this._hands & 1) || !!this._co.ready, first, dt);
    this._bothHands(first, dt);
    if ((s.rg || this._rg) && HumanModel.worn && !ctx.far) HumanModel.worn(this, s, dt);
    this.chore = co;                                // (a device's frame times its reaction to it: CLIENT 7.4)
    // ---- the Hollow's gear and looks: the crown, the hive mark, the throat clamp; the cloak and the glow; a Mask's glint
    this._gear(s, dt, ctx, ctx.far ? 0 : open);
    // ---- the arsenal: the weapon in their hands (the arms solved onto it), those holstered; then a blow's word for the
    // hands: to where it hurts
    try {
      const A = this.arms, up = A && (s.hw || s.hol || A.w || A.hol.size || A.swing || A.stow);
      if (up) A.update(dt, s);
      if (fd) { F.arms(); if (A && A.w) A.loose(F.w); } else if (rx) rx.hands(!!(A && A.w));
      if (up) A.finish();
    } catch (e) { if (!this._armsErr) { this._armsErr = 1; console.warn('weapon pose', e); } }
    this._drawn = true;
    // ---- marks on the skin (repainted only when they changed)
    if (s.mkv !== undefined && s.mk) this.setMarks(s.mk, s.mkv);
    else if (s.mkv === undefined && this._marksKey) this.setMarks([], null);
    if (!s.dead) { const u = s.bd && s.bd.u; this.setStain(el ? el.w : u ? u[0] : 0, u ? u[1] : 0, el ? el.r : s.bd ? s.bd.h : 0); }
  }

  // ------------------------------------------------------------------ the arsenal's hooks (weapons/)
  // a blow: what the body did (r), where, which way it went (the world's x and z), how hard, what kind of harm (dt), what
  // came of it (ev); o: {f, u, v (where on the part), g (how well they bear it), a (with what), n (how many at once)}
  // - where on their skin it landed: {part, f, u, v}
  react(r, part, dir, sev, dt, ev, o) {
    if (!this.rx) return null;
    const at = this.rx.hit({ ...o, r, part, dir, sev, dt, ev });
    if (at && this.fall) this.fall.hit({ ...at, dir, sev, dt, a: o && o.a, g: o && o.g });      // (if it puts them down: weapons/fall.js)
    return at;
  }
  // such a place as a point in the world (and which way is out of the skin there)
  skinPoint(q, out = new THREE.Vector3(), n = null) {
    if (!this.j) return null;
    const S = skinAt(this.B, q.part, q.f, q.u, q.v), o = this.j[S.j];
    if (!o) return null;
    o.updateWorldMatrix(true, false);
    out.copy(S.p).applyMatrix4(o.matrixWorld);
    if (n) n.copy(S.n).transformDirection(o.matrixWorld);
    return out;
  }
  // lit for an instant by something on them (a current's flashes: weapons/impact.js): that much more light than there is
  flicker(k) { if (k !== (this.flickF || 0)) { this.flickF = k; this._applyLight(); } }
  // the voice they cry out in: its pitch by sex, size and who they are
  voice() {
    const a = this.app || {}, r = ((a.seed || 7) % 97) / 97, grow = this.B.grow ?? 1, fem = this.B.fem > 0.5;
    const f = grow < 0.8 ? 330 - grow * 60 + r * 50 : fem ? 200 + r * 60 : 105 + r * 50;
    return { f: this.alien ? f * 0.7 : f, kid: grow < 0.8 };
  }
  weaponKick(rec) { if (this.arms) this.arms.kickWeapon(rec); }
  weaponSwing(a, dt, o) { return this.arms ? this.arms.startSwing(a, dt, o) : 0; }
  // a blow seen coming at them, in so many seconds (df: 'catch' | 'arms' | 'cower' | 'slip'): p where it is going, over: from above,
  // side: which side of them it comes to
  weaponBrace(df, secs, p, over, side) {
    if (df === 'catch' && this.arms && this.arms.brace(secs, p, over)) return;
    if (this.rx) { if (df === 'slip') { this.rx.kick('hy', -1.4); this.rx.kick('bow', 0.16); } else this.rx.ward(df === 'cower' ? 'cower' : 'arms', secs, side); }
  }
  weaponReload(time, n, sound) { if (this.arms) this.arms.startReload(time, n, sound); }
  weaponDrop() { if (this.arms) this.arms.dropped(); }
  weaponAnchor(name) { return this.arms ? this.arms.anchor(name) : null; }

  // marks on the skin: painted over the clean skin (kept the first time), on bare skin only
  setMarks(list, v) {
    const key = v === null ? null : JSON.stringify(list);
    if (key === this._marksKey) return;
    this._marksKey = key;
    this.marks = list; this.marksV = v;                                  // (for the portrait of them: panels.js)
    this.open = (list || []).filter((m) => m[8] && !m[9]).map((m) => ({ part: MARKED[m[0]], f: m[3], u: m[4], v: m[5], k: m[2] }));       // (still bleeding: bleed.js)
    this._dye();
    const sk = this.skin;
    if (!sk || !sk.canvas) return;
    if (!sk.brow && sk.under) { sk.brow = new Uint8ClampedArray(1024); for (let y = 0; y < 16; y++) sk.brow.set(sk.under.subarray(((y + 16) * sk.canvas.width + 16) * 4, ((y + 16) * sk.canvas.width + 32) * 4), y * 64); }
    if (this.face && this.face.setMarks) this.face.setMarks(list, sk.brow);
  }
  // what their clothes have soaked up below the belt (0..1, and how much of it is blood), and how far their hair is singed
  setStain(wet, blood, burnt) {
    const st = (v) => (v > 0.04 ? Math.ceil(clamp(v) * 7) / 7 : 0), w = st(wet), h = st(burnt), b = w ? Math.round(clamp(blood || 0) * 5) / 5 : 0;
    const key = w || h ? w + '|' + b + '|' + h : null;
    if (key === this._stainKey) return;
    this._stainKey = key;
    this.stain = key ? [w, b, h] : null;
    this._dye();
  }
  // both of them, over the skin as it was painted (kept the first time)
  _dye() {
    const list = this.marks, sk = this.skin;
    if (!sk || !sk.canvas || !sk.texture) return;
    const g = sk.canvas.getContext('2d');
    if (!sk.clean) sk.clean = g.getImageData(0, 0, sk.canvas.width, sk.canvas.height);
    const img = new ImageData(new Uint8ClampedArray(sk.clean.data), sk.canvas.width, sk.canvas.height);
    const W = sk.canvas.width, seed = (this.app && this.app.seed) || 1, st = this.stain;
    try {
      if (st && st[2]) singe(img.data, W, st[2], sk, seed);
      paintMarks(img.data, sk.under, W, list || [], this.B.slimTex, seed);
      if (st && st[0]) soak(img.data, W, st[0], st[1], this.B.slimTex, sk, seed);
    } catch (e) { console.warn('marks', e); }
    g.putImageData(img, 0, 0);
    sk.texture.needsUpdate = true;
  }

  // the body part under a ray from the eye (an aimed shot, a prod): {part, face, u, v} or null
  // how far along a ray their own limbs are, however bent (somebody down on the ground: entities.js pick), or null
  rayBody(origin, dir, max) { return rayJoints(this, origin, dir, max); }

  partAt(origin, dir) {
    if (!this.meshes) return null;
    const rc = this._rc || (this._rc = new THREE.Raycaster());
    rc.set(origin, dir);
    rc.far = 300;
    this.group.updateMatrixWorld(true);
    const list = Object.entries(this.meshes).filter(([k]) => JOINT_PART[k]).map(([, m]) => m);
    const hit = rc.intersectObjects(list, false)[0];
    if (!hit) return null;
    const joint = Object.keys(this.meshes).find((k) => this.meshes[k] === hit.object);
    let part = JOINT_PART[joint];
    let loc = hit.object.worldToLocal(hit.point.clone());
    let bb = hit.object.geometry.boundingBox || (hit.object.geometry.computeBoundingBox(), hit.object.geometry.boundingBox);
    let n = hit.face ? hit.face.normal : new THREE.Vector3(0, 0, -1);
    if (joint === 'head') {
      // (the head itself, not the hair or the hat on it: where the line comes into the skull)
      bb = SKULL;
      const o = hit.object.worldToLocal(origin.clone()), d = hit.object.worldToLocal(origin.clone().add(dir)).sub(o);
      let near = -Infinity, far = Infinity, ax = 'z';
      for (const k of ['x', 'y', 'z']) {
        const a = (bb.min[k] - o[k]) / (d[k] || 1e-9), b = (bb.max[k] - o[k]) / (d[k] || 1e-9);
        if (Math.min(a, b) > near) { near = Math.min(a, b); ax = k; }
        far = Math.min(far, Math.max(a, b));
      }
      if (near > 0 && near < far) { loc = o.addScaledVector(d, near); n = new THREE.Vector3(); n[ax] = d[ax] > 0 ? -1 : 1; }
      if (ax === 'y' || Math.abs(n.y) > 0.5) n = Math.abs(d.x) > Math.abs(d.z) ? new THREE.Vector3(d.x > 0 ? -1 : 1, 0, 0) : new THREE.Vector3(0, 0, d.z > 0 ? -1 : 1);
    }
    const face = n.z < -0.5 ? 0 : n.z > 0.5 ? 1 : n.x > 0.5 ? 3 : n.x < -0.5 ? 2 : 0;
    let v = (bb.max.y - loc.y) / Math.max(0.01, bb.max.y - bb.min.y);
    let u = face === 0 ? (bb.max.x - loc.x) / (bb.max.x - bb.min.x) : face === 1 ? (loc.x - bb.min.x) / (bb.max.x - bb.min.x)
      : face === 3 ? (bb.max.z - loc.z) / (bb.max.z - bb.min.z) : (loc.z - bb.min.z) / (bb.max.z - bb.min.z);
    if (joint === 'chest' && (face === 2 || face === 3)) u = 0.5 + (face === 3 ? -loc.z : loc.z) / this.B.chestD;     // (its depth without the bust)
    if (/^(shoulder|elbow|hip|knee)[LR]$/.test(joint)) {
      const [end, w] = limbAt(this.B, joint, loc.y);
      if (end) part = (joint.endsWith('L') ? 'l_' : 'r_') + (joint.startsWith('elbow') ? 'hand' : 'foot');
      v = w;
    }
    if (joint === 'head' && loc.y < (face === 0 ? 0.5 : 1.3)) {
      // (what there is to be seen of the neck: under the chin, and behind the jaw)
      part = 'neck'; v = (1.1 - loc.y) / 1.6;
      const w = 2.5, e = this.B.chestD / 2;
      u = face === 0 ? (w - loc.x) / (2 * w) : face === 1 ? (loc.x + w) / (2 * w) : face === 3 ? (e - loc.z) / (2 * e) : (loc.z + e) / (2 * e);
    }
    // (the back is both: the chest's six tenths of it, then the waist's - life/anatomy.py, sim/combat.py faced)
    if (face === 1 && (joint === 'chest' || joint === 'spine')) { part = 'back'; v = joint === 'chest' ? clamp(v) * 0.6 : 0.6 + clamp(v) * 0.4; }
    if (face === 1 && joint === 'hips') part = 'buttocks';
    return { part, face, u: Math.round(clamp(u) * 100) / 100, v: Math.round(clamp(v) * 100) / 100 };
  }

  // the middle of a body part, in the world (where a blow's effects go)
  partPoint(part) {
    const jn = PART_JOINT[part] || 'chest';
    const m = this.meshes && this.meshes[jn];
    if (!m) return null;
    this.group.updateMatrixWorld(true);
    const bb = m.geometry.boundingBox || (m.geometry.computeBoundingBox(), m.geometry.boundingBox);
    const c = bb.getCenter(new THREE.Vector3());
    if (part.endsWith('hand')) c.y = bb.min.y + 1; else if (part.endsWith('foot')) c.y = bb.min.y + 0.5;
    return c.applyMatrix4(m.matrixWorld);
  }

  // emotional body language. s.em = [strongest feeling, intensity], s.cold = cold stress, s.pain = pain
  // the pose for a weapon (wp: [which, how long already, how frightened, which side leads], from the server; null: getting up
  // again): laid over p; returns {lean, dy, ...}
  _weaponPose(p, wp, s, dt, lean, moving, busy, off) {
    const W = this.wpS;
    if (wp) {
      if (W.name !== wp[0] || wp[1] < W.t - 0.35 || wp[1] > W.t + 0.8) { W.t = wp[1] || 0; W.name = wp[0]; } else W.t += dt;
      W.f += ((wp[2] || 0) - W.f) * (1 - Math.exp(-dt * 5)); W.s = wp[3] < 0 ? -1 : 1;
    } else W.name = null;
    const o = W.o, age = (this.app && this.app.age) ?? 30;
    o.T = this.t; o.t = W.t; o.f = W.f; o.s = W.s; o.v = seedPhase(this.app, 0.53) / (Math.PI * 2); o.kid = 1 - this.B.grow; o.old = age > 64 ? 1 : 0; o.short = this.B.grip ? 1 : 0;
    o.moving = moving; o.busy = busy; o.dy = 0; o.quick = 1; o.prop = null; o.low = false; o.part = (wp && wp[5]) || null; o.face = (wp && wp[6]) || 0;
    // face down on the ground: a way to go, and the way back
    const down = !!wp && (wp[0] === 'flat' || wp[0] === 'dive') && !moving && !s.sit && !off;
    o.dive = down ? wp[0] === 'dive' : o.dive;
    W.prone = off || s.sit ? 0 : clamp(W.prone + (down ? dt * (o.dive ? 2.5 : 0.85) : -dt * (moving ? 2.6 : 1.05)));
    if (wp && !down) lean += weaponPose(p, wp[0], o);
    W.turn = 0;
    if (W.prone > 0) { const r = pronePose(p, W.prone, o, lean); lean = r[0]; W.turn = r[1]; }
    W.quick = o.quick; W.prop = o.prop;
    W.down = W.prone > 0 || LOW_POSES.has(W.name) || o.low;
    W.low = W.down ? 0.9 : Math.max(0, W.low - dt);
    o.lean = lean;
    return o;
  }

  _emotionLayer(p, s, B, moving, set) {
    const [emo, xi] = s.em || [null, 0];
    const k = clamp(xi);
    const free = !s.pose && !s.sit && !this._choreOn && !this.wpS.on;   // arms are free unless a pose, a seat or a chore already uses them
    const t = this.t;
    if (s.cold > 0.4) {                               // shivering: a fast fine tremble, arms in when standing
      const sh = Math.sin(t * 34) * 0.03 * s.cold;
      p.chestX += 0.06 * s.cold + sh; p.headX = (p.headX || 0) + 0.12 * s.cold;
      if (free && !moving) { p.shLX = 0.7; p.shRX = 0.7; p.shLY = -1.05; p.shRY = 1.05; p.elL = 2.0; p.elR = 2.0; p.shLZ = 0.18 + sh; p.shRZ = -0.18 - sh; }
    }
    if (s.pain > 0.45 && !s.bd) { p.chestX += 0.1 * s.pain; set({ lean: 0.08 * s.pain }); if (free && !moving) { p.shRX = 0.9; p.elR = 1.4; } }
    if (!emo || k < 0.15) return;
    switch (emo) {
      case 'joy': case 'contentment': case 'gratitude': case 'hope': {
        p.chestX -= 0.06 * k; p.headX = (p.headX || 0) - 0.1 * k;
        if (!moving) { set({ dy: Math.max(0, Math.sin(t * 5)) * 0.012 * k }); p.pelvisZ += Math.sin(t * 2.5) * 0.04 * k; }
        else { p.shLX *= 1 + 0.4 * k; p.shRX *= 1 + 0.4 * k; set({ dy: Math.abs(Math.sin(this.phase)) * 0.02 * k }); }
        break;
      }
      case 'pride': p.chestX -= 0.1 * k; p.headX = (p.headX || 0) - 0.15 * k; if (free && !moving && k > 0.5) this._pose(p, 'hands_on_hips', B); break;
      case 'affection': case 'attraction':
        p.headZ = (p.headZ || 0) + 0.12 * k; p.pelvisZ += Math.sin(t * 1.6) * 0.05 * k;
        if (free && !moving && k > 0.4) this._pose(p, 'hands_clasped', B); break;
      case 'embarrassment': case 'shame':
        p.headX = (p.headX || 0) + 0.35 * k; p.chestX += 0.08 * k; if (free && !moving && k > 0.35) this._pose(p, 'shy', B); break;
      case 'sadness': case 'grief': case 'loneliness': {
        // slumped: shoulders rolled in, head hanging, a slower heavier walk
        p.chestX += 0.18 * k; p.spineX += 0.08 * k; p.headX = (p.headX || 0) + 0.38 * k;
        p.shLZ += 0.12 * k; p.shRZ -= 0.12 * k; p.shLX *= 1 - 0.5 * k; p.shRX *= 1 - 0.5 * k;
        if (free && !moving && k > 0.55 && emo === 'loneliness') this._pose(p, 'hug_self', B);
        if (k > 0.7 && !moving) p.shLZ += Math.max(0, Math.sin(t * 5)) * 0.03;           // a sob
        break;
      }
      case 'fear': case 'anxiety': {
        // hunched and tense, a tremble, eyes darting
        const tr = Math.sin(t * 27) * 0.02 * k;
        p.chestX += 0.12 * k + tr; p.shLZ += 0.08 * k; p.shRZ -= 0.08 * k; p.headY = (p.headY || 0) + Math.sin(t * 2.3) * 0.35 * k;
        if (free && !moving) { p.elL = Math.max(p.elL, 1.1 * k); p.elR = Math.max(p.elR, 1.1 * k); p.shLX = Math.max(p.shLX, 0.35 * k); p.shRX = Math.max(p.shRX, 0.35 * k); }
        if (emo === 'anxiety' && free && !moving) { p.shLY = -0.7 * k; p.shRY = 0.7 * k; p.elL = 1.4 + Math.sin(t * 4) * 0.15; p.elR = 1.4 - Math.sin(t * 4) * 0.15; }
        break;
      }
      case 'anger': case 'jealousy': {
        // fists, squared shoulders, chin forward, a heavier stamp to the step
        p.chestX -= 0.04 * k; p.headX = (p.headX || 0) + 0.12 * k; p.shLZ -= 0.12 * k; p.shRZ += 0.12 * k;
        if (free) { p.elL = Math.max(p.elL, 0.9 * k); p.elR = Math.max(p.elR, 0.9 * k); }
        if (!moving && k > 0.5 && free) { p.shRX = 0.4 + Math.max(0, Math.sin(t * 3)) * 0.8 * (k - 0.5); }
        break;
      }
      case 'disgust': set({ lean: -0.08 * k }); p.headY = (p.headY || 0) + 0.4 * k; p.headX = (p.headX || 0) - 0.1 * k;
        if (free && !moving && k > 0.4) { p.shRX = 0.9; p.elR = 1.6; } break;
      case 'surprise': p.headX = (p.headX || 0) - 0.2 * k; set({ lean: -0.06 * k }); if (free && k > 0.4) { p.shLX = 0.5 * k; p.shRX = 0.5 * k; p.elL = 1.3 * k; p.elR = 1.3 * k; } break;
      case 'boredom':
        p.chestX += 0.1 * k; p.headX = (p.headX || 0) + 0.1 * k; p.pelvisZ += 0.07 * k;
        if (!moving && free) { p.headY = (p.headY || 0) + Math.sin(t * 0.4) * 0.6 * k; if (Math.sin(t * 0.21) > 0.9) { p.shLZ -= 0.3; p.shRZ += 0.3; } } break;
      case 'curiosity': set({ lean: 0.06 * k }); p.headZ = (p.headZ || 0) + 0.15 * k; break;
      default: break;
    }
  }

  _pose(p, pose, B) {
    switch (pose) {
      case 'hands_on_hips': p.shLZ = -0.7; p.shRZ = 0.7; p.shLX = -0.2; p.shRX = -0.2; p.shLY = -1.45; p.shRY = 1.45; p.elL = 1.6; p.elR = 1.6; break;
      case 'hand_on_hip': p.shLZ = -0.7; p.shLX = -0.2; p.shLY = -1.45; p.elL = 1.6; p.pelvisZ = (p.pelvisZ || 0) + 0.06 * (1 + B.fem); p.headZ = 0.06; break;
      case 'hand_on_belly': p.shRX = 0.55; p.shRY = 0.75; p.shRZ = 0.12; p.elR = 1.55; p.shLX = -0.3; p.shLY = 0.85; p.shLZ = -0.1; p.elL = 1.1; p.chestX = -0.06; break;
      case 'arms_crossed': p.shLX = 0.42; p.shRX = 0.42; p.shLY = -1.25; p.shRY = 1.25; p.shLZ = 0.0; p.shRZ = 0.0; p.elL = 1.95; p.elR = 1.85; break;
      case 'arms_behind_back': p.shLX = -0.35; p.shRX = -0.35; p.shLY = 0.9; p.shRY = -0.9; p.shLZ = -0.12; p.shRZ = 0.12; p.elL = 0.9; p.elR = 0.9; p.chestX = -0.05; break;
      case 'hands_clasped': p.shLX = 0.3; p.shRX = 0.3; p.shLY = -0.85; p.shRY = 0.85; p.shLZ = 0.05; p.shRZ = -0.05; p.elL = 0.8; p.elR = 0.8; p.headX = 0.12; p.knL = -0.2; p.hipLZ = 0.06; break;
      case 'head_tilt': p.headZ = 0.24; p.shLX = -0.25; p.shRX = -0.25; p.shLY = 0.9; p.shRY = -0.9; p.elL = 0.9; p.elR = 0.9; p.pelvisZ = (p.pelvisZ || 0) - 0.05; break;
      case 'thinking': p.shLX = 0.42; p.shLY = -1.25; p.elL = 1.9; p.shRX = 0.75; p.shRY = 0.55; p.elR = 2.3; p.headX = 0.1; p.headZ = -0.08; break;
      case 'hair_tuck': p.shRX = 0.9; p.shRZ = 0.8; p.shRY = 0.6; p.elR = 2.4; p.headZ = -0.14; p.shLX = 0.2; p.elL = 0.4; break;
      case 'shy': p.shLX = 0.3; p.shRX = 0.3; p.shLY = -0.85; p.shRY = 0.85; p.elL = 0.8; p.elR = 0.8; p.headX = 0.28; p.headZ = 0.1; p.knR = -0.35; p.hipRZ = -0.08; p.anR = 0.25; break;
      case 'cover_body': p.shLX = 0.45; p.shLY = -1.25; p.shLZ = 0.05; p.elL = 1.95; p.shRX = 0.3; p.shRY = 1.1; p.shRZ = -0.05; p.elR = 1.2; p.headX = 0.35; p.knL = -0.25; p.knR = -0.25; p.hipLZ = 0.05; p.hipRZ = -0.05; break;
      // pulled along on a chain and fighting it: leaning back, both hands on the chain in front, heels dug in
      case 'dragged': p.shLX = 1.15; p.shRX = 1.15; p.shLY = -0.55; p.shRY = 0.55; p.shLZ = 0.05; p.shRZ = -0.05; p.elL = 0.9; p.elR = 0.9;
        p.chestX = -0.26; p.headX = -0.12; p.knL -= 0.35; p.knR -= 0.2; p.hipLX += 0.25; p.hipRX += 0.1; break;
      // both hands at the throat, pulling at the collar
      case 'collar_tug': { const j = Math.sin(this.t * 7.5) * 0.07;
        p.shLX = 1.05 + j; p.shRX = 1.05 - j; p.shLY = -1.05; p.shRY = 1.05; p.shLZ = 0.15; p.shRZ = -0.15; p.elL = 2.35; p.elR = 2.35;
        p.headX = -0.18; p.headZ = j * 0.6; break; }
      case 'cower': p.shLX = 1.35; p.shRX = 1.35; p.shLY = -0.7; p.shRY = 0.7; p.shLZ = 0.1; p.shRZ = -0.1; p.elL = 2.1; p.elR = 2.1; p.knL -= 0.6; p.knR -= 0.6; p.hipLX += 0.4; p.hipRX += 0.4; p.headX = 0.4; break;
      case 'hands_on_counter': p.shLX = 0.65; p.shRX = 0.65; p.shLY = -0.3; p.shRY = 0.3; p.elL = 0.45; p.elR = 0.45; break;
      case 'wave': p.shRZ = 2.5; p.shRX = 0.2; p.elR = 0.5 + Math.sin(this.t * 9) * 0.45; p.headZ = 0.08; break;
      case 'hug_self': { // cold or lonely: arms wrapped around the body, a shiver now and then
        const sh = Math.sin(this.t * 31) * 0.025;
        p.shLX = 0.75; p.shRX = 0.75; p.shLY = -1.1; p.shRY = 1.1; p.shLZ = 0.2; p.shRZ = -0.2; p.elL = 2.1; p.elR = 2.1;
        p.chestX = 0.12 + sh; p.headX = 0.2; p.shLZ += sh; p.shRZ -= sh; break;
      }
      case 'hands_to_fire': p.shLX = 1.2; p.shRX = 1.2; p.shLY = -0.25; p.shRY = 0.25; p.elL = 0.35; p.elR = 0.35; p.chestX = 0.05; break;
      case 'tend_wound': p.shLX = 1.3; p.shRX = 1.2; p.shLY = -0.4; p.shRY = 0.5; p.elL = 1.0; p.elR = 1.2; p.headX = 0.5; break;
      case 'stretch': { const k = (Math.sin(this.t * 0.8) + 1) / 2; p.shLZ = -2.7 - k * 0.2; p.shRZ = 2.7 + k * 0.2; p.elL = 0.25; p.elR = 0.25; p.chestX = -0.1 * k; p.headX = -0.15; break; }
      // a portrait's own (selfview.js), close up: a bite - the food to the mouth and down again
      case 'bite': {
        const k = Math.pow(Math.max(0, Math.sin(this.t * 2.2)), 0.6);
        p.shRX = 0.5 + 0.58 * k; p.shRY = 0.15 + 0.5 * k; p.shRZ = 0.05; p.elR = 1.4 + 0.9 * k; p.headX = (p.headX || 0) + 0.06 * k; break;
      }
      // ... and a sip - the drink raised, the head tipped back to it
      case 'sip': {
        const k = Math.pow(clamp(Math.sin(this.t * 1.5) * 1.3), 0.7);
        p.shRX = 0.55 + 0.62 * k; p.shRY = 0.1 + 0.45 * k; p.shRZ = 0.08; p.elR = 1.5 + 0.85 * k; p.headX = (p.headX || 0) - 0.24 * k; break;
      }
      default: break;
    }
  }

  // dances cycle through variations: arms raised, hip sway, twirl, bounce, side steps
  _dance(p, B, set) {
    const t = this.t, seedOff = (B.legLen * 7) % 4;
    const v = Math.floor(t / 7 + seedOff) % 5;
    const beat = t * 4.2;
    const b = Math.sin(beat), b2 = Math.sin(beat * 0.5);
    const fem = B.fem;
    if (v === 0) {           // arms raised, swaying
      p.shLZ = -2.5 - b * 0.2; p.shRZ = 2.5 - b * 0.2; p.elL = 0.4; p.elR = 0.4; p.pelvisZ = b * 0.08; p.pelvisY = b2 * 0.12; p.headZ = b * 0.08;
      p.knL = -0.2 - Math.max(0, b) * 0.3; p.knR = -0.2 - Math.max(0, -b) * 0.3;
    } else if (v === 1) {    // hip sway with a hand on the hip
      p.shLZ = -0.7; p.shLX = -0.2; p.shLY = -1.45; p.elL = 1.6; p.shRZ = 0.6 + b * 0.3; p.shRX = 0.4; p.elR = 1.2 + b * 0.3;
      p.pelvisZ = b * (0.1 + fem * 0.05); p.pelvisY = b * 0.15; p.chestZ = -b * 0.06; p.headZ = -b * 0.06;
      p.knL = -0.15 - Math.max(0, b) * 0.35; p.knR = -0.15 - Math.max(0, -b) * 0.35;
    } else if (v === 2) {    // twirl
      p.shLZ = -1.2; p.shRZ = 1.2; p.elL = 0.3; p.elR = 0.3; p.headX = -0.1;
      set({ spin: 3.2 });
    } else if (v === 3) {    // bounce and clap
      const k = (Math.sin(beat * 2) + 1) / 2;
      p.shLX = 0.9; p.shRX = 0.9; p.shLY = -0.7 - k * 0.25; p.shRY = 0.7 + k * 0.25; p.elL = 1.2; p.elR = 1.2;
      p.knL = -0.35 * k; p.knR = -0.35 * k; p.hipLX = 0.15 * k; p.hipRX = 0.15 * k;
      set({ dy: -k * 0.6 });
    } else {                 // side steps, arms swinging
      p.hipLZ = -Math.max(0, b) * 0.25; p.hipRZ = Math.max(0, -b) * 0.25; p.shLX = b * 0.6; p.shRX = -b * 0.6; p.elL = 0.8; p.elR = 0.8;
      p.pelvisZ = b * 0.06; p.headZ = b * 0.05;
    }
  }
}
