// The Hollow's devices in the browser (docs/hollow.md "Device tiles"; CLIENT 3, the renderer manager v2): every hive
// device near the camera, drawn from its anchor block's `hdev` tile - the living parts the block mesh cannot show: glass
// lids with drifting mist, the Lumen Gland with its swirling blood and growing gem, the cocoons' resin bands and geodes, the
// loom's tendrils, the memory cloud and the halo fitted to her head, the open Hush Cradle, the organ's pipes, the great
// wheel, the Maw's jaw, the bell, the vine, the skin vat, the niche and the dais - plus the treads of the hive's conveyor
// belts and the intakes they end in. Occupants are the people whose snapshot `hold.at` is the anchor cell: cuffs, sleeves,
// masks, the cocoon's bands and the throat sac follow their joints (the hub calls update after the people are posed).
//
// The manager (CLIENT 3.2-3.12): a record per device (dist, tier, deck, the looks, the slots), and one frame in a fixed
// order - distances and tiers, the build queue, then each built device. Four tiers by the kind's own radii with 2 m of
// hysteresis (L0 near: everything, `frame` every frame; L1 far: the static body at the far quality and the living parts it
// keeps, `frame` every third frame; L2: only its impostor beacons, the far lights of the factory, all in one draw; L3:
// nothing, freed after 3 s beyond its `free` radius). Repeated kinds' static bodies are drawn by cross-device batches
// (one InstancedMesh per material per part per deck, rows added and removed in O(1)). Builds are budgeted (at most 6 a
// frame, 3 ms, the nearest first, one static merge a frame while frames are fast) and the geometry of kinds within 160 m
// is merged ahead of need; the programs compile asynchronously at start. A frame makes nothing in steady state: every
// scratch object lives on the manager or on the device's visuals. While frames take over 22 ms the hero kinds' radii
// shrink (lodScale, audit 3.4), and grow back when frames are fast again. Kinds can contribute from their own modules
// (kinds_fold.js, kinds_works.js, kinds_engine.js, kinds_every.js: empty until WP-31 lists the 33).
//
// Light rule (display.js's): nothing strobes. Pulses are swells of at most +/-22 % at 2 Hz or slower, a glow's strength
// moves at most 0.2 a frame - batch columns, impostor beacons and the six lamps included - a failing hive dims with
// display_pose.js flickerAt, never a random brightness per frame.
//
// Where a device is: chunk payloads carry its tile (onChunk), a 'blocks' edit brings a new one or breaks it (_onBlock),
// live 'hdev_state' messages change it without a re-mesh (onState: the newer v wins, and the tile is written back into
// the chunk so a reload of the payload never undoes it). The tile's `g` (static, from the server: integration 3.8, N-5b)
// gives every slot's body frame (`sc`) and the model's origin (`ax`, the point of the model a kind names by its `origin`);
// without it the kind's own seats and the anchor do. A kind may take its middle (`atOf`) and its geometry variant
// (`variant`: the static body, its batch and its warm-up are per kind:variant) from `g` too (CLIENT 3.1).
//
// Made of modules beside it (CLIENT 0.5): biomech.js, the geometry kit; bmat.js, the shaders, the materials and the
// canvas pictures; anchors.js, the import-free constants; kinds_common.js, the budget classes, defaults and helpers every
// kind module shares.
import * as THREE from 'three';
import { UP, V3, setHex, rawCol, hexCol, seeded, hashKey,
  xf, uvm, box, cyl as cyl0, sph as sph0, torus as torus0, lathe as lathe0, tube as tube0, merge, pair, ell, flexTubes, ribbonStrips,
  sweep, FLAT, mergeX, ribTube, vertebralArch, rootFlare, boneKnot, boneClamp, tendonWrap, webbing, pathArc, withAttr, hide, ribsUnder, HIDE, TISSUE } from './biomech.js';
import { APPLY, makeUniforms, makeMaterials, deviceTextures, stepLamp, warmScene, LAMPS } from './bmat.js';
import { TAU, HIVE_GLOW, DIRS, GEM, GEODE, PANES,
  GLAND_C, GLAND_R, LOOM_BASES, PIPES, WHEEL_R, WHEEL_C, ARCH, BELL, VINE } from './anchors.js';
import { ECHO_SEAT } from './poses.js';
import { WORLD_H as H } from '../shapes.js';       // chunk height
import { Figure, parseLook, lookString } from './standins.js';
import { lodOf, budgetOf, tierOf, STANDIN, VIEW as VIEW_BY, DETAIL as DETAIL_BY, CAM as CAM_BY, SLOTS_MAX, pulseStep, glowStep } from './kinds_common.js';
import * as FOLD from './kinds_fold.js';
import * as WORKS from './kinds_works.js';
import * as ENGINE from './kinds_engine.js';
import * as EVERY from './kinds_every.js';

const HYST = 2;                // metres past a tier's edge before the tier changes (CLIENT 3.4)
const BUILD_N = 6;             // builds a frame at most (CLIENT 3.8) ...
const BUILD_MS = 3;            // ... and no more once this many ms went on builds (at least one a frame)
const WARM_R = 160;            // kinds of devices within this are merged ahead of need, one a fast frame
const FAST_DT = 0.022;         // a frame faster than this may merge a kind (and lets lodScale grow back)
const SLOW_DT = 0.022;         // frames slower than this (smoothed) shrink the hero radii (audit 3.4)
const LOD_MIN = 0.6;           // ... down to this much of them
const FREE_T = 3;              // seconds beyond `free` before a device's visuals go
const HIDDEN_T = 20;           // seconds hidden by deck culling before they go too
const BATCH_MIN = 2;           // rows of one batch before a batched kind leaves its own meshes for it
const DARK = 0.1;              // what is left of a broken or dormant machine's lights (CLIENT 6.0)
const DARK_DV = 0.06;          // ... reached by this much a frame (instances have colours above 2, and may be moving themselves)
const DARK_KEYS = ['uI', 'uInner', 'uGlowI'];  // ... and what a mesh's values call them
const IMP_MAX = 1024;          // impostor beacons in their one draw (CLIENT 3.6)
const IMP_DT = 0.25;           // ... listed every quarter second
const IMP_FADE = 18;           // metres inside `any` over which a far device's beacons come up (no popping at the edge)
const SOUNDS = 3;              // the nearest few sounding devices within their radius sound (CLIENT 8.5) ...
const LANDMARKS = 2;           // ... and up to two landmarks farther off (the Heart, the Lung: their kinds say so)
const SOUND_R = 18;            // a sounding kind's radius when it names none
const LAMP_R = 40;             // lamps (kinds with `lamp`) within this light the devices (uLamps, the six nearest)
const PICK_R = 12;             // pick boxes of devices within this of the ray's origin are tested (CLIENT 3.12)
const PANEL_KIND = 'hdev';

const keyOf = (p) => Math.floor(p[0]) + ',' + Math.floor(p[1]) + ',' + Math.floor(p[2]);
const vOf = (t) => (t && Number.isFinite(Number(t.v)) ? Math.floor(Number(t.v)) : 0);
const NONE = [];
const NOOP = () => {};
// value helpers small enough that V8 inlines them wherever they are called (at most 27 bytes of bytecode; biomech's num,
// c01 and util's clamp, with their default parameters, are a little bigger): a number passed to or returned from a call
// that is not inlined is a new heap number, and these run for every device every frame. cl(v, a, b) is clamp, fin(v, d)
// is num, cl(fin(v, d), 0, 1) is c01; a + cl(b - a, -m, m) is toward(a, b, m); and kinds_common.glowStep the glow's step
const cl = (v, a, b) => (v < a ? a : v > b ? b : v);
const fin = (v, d) => (Number.isFinite(v) ? v : d);
const G0 = Object.freeze({});
// two layouts (a tile's g: plain JSON) alike, value for value
function sameG(a, b) {
  if (a === b) return true;
  if (!a || !b || typeof a !== 'object' || typeof b !== 'object' || Array.isArray(a) !== Array.isArray(b)) return false;
  if (Array.isArray(a)) { if (a.length !== b.length) return false; for (let i = 0; i < a.length; i++) if (!sameG(a[i], b[i])) return false; return true; }
  for (const k in a) if (!sameG(a[k], b[k])) return false;
  for (const k in b) if (!(k in a)) return false;
  return true;
}
const has = (o, k) => !!o && Object.prototype.hasOwnProperty.call(o, k);
const now = () => (typeof performance !== 'undefined' && performance.now ? performance.now() : Date.now());

// ------------------------------------------------------------------------------------------------- quality
// A kind's parts(q) is called at full quality (q 1) and at the far quality (q 0.45: the L1 model). The geometry kit's
// segment counts follow QS while parts run, so a kind writes its parts once (and may also merge or drop materials when
// q < 1: fewer draws far away).
let QS = 1;
const qn = (n, min) => Math.max(min, Math.round(n * QS));
const polyLen = (pts) => { let l = 0; for (let i = 1; i < pts.length; i++) l += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1], pts[i][2] - pts[i - 1][2]); return l; };
const tube = (pts, r0, r1 = r0, o = {}) => (QS === 1 ? tube0(pts, r0, r1, o)
  : tube0(pts, r0, r1, Object.assign({}, o, { radial: qn(o.radial || 7, 3), segs: qn(o.segs || Math.max(4, Math.min(64, Math.round(polyLen(pts) * 12))), 3), knot: 0 })));
const cyl = (rt, rb, h, seg, pos, rot, open, ts, tl) => cyl0(rt, rb, h, QS === 1 ? seg : qn(seg, 4), pos, rot, open, ts, tl);
const sph = (r, pos, scl, ws = 12, hs = 9) => sph0(r, pos, scl, QS === 1 ? ws : qn(ws, 5), QS === 1 ? hs : qn(hs, 3));
const torus = (r, t, pos, rot, rs = 6, ts = 24, arc = TAU) => torus0(r, t, pos, rot, QS === 1 ? rs : qn(rs, 3), QS === 1 ? ts : qn(ts, 6), arc);
const lathe = (profile, seg = 20) => lathe0(profile, QS === 1 ? seg : qn(seg, 6));
const FAR_Q = 0.45;

// display_pose.js flickerAt, value for value, without its per-call array (it runs per device per frame while a hive fails):
// flick(D, rate, seed) at the time D.time * rate, the value left in FLK[0] - a number handed back from a call that is not
// inlined is a new heap number every time, and so is one handed in (the seed is a small integer: no number made)
const FLK = new Float64Array(1);
// a device's own run of random numbers, drawn when it is built (a frame reads them in turn: Math.random in a branch V8 does
// not inline is a new heap number each call)
function randTable(seed, n) { const r = seeded(seed), t = new Float32Array(n); for (let i = 0; i < n; i++) t[i] = r(); return t; }
function hash01(n) {
  let h = Math.imul((n | 0) ^ 0x9e3779b9, 0x85ebca6b);
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35);
  return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
}
function flick(D, rate, seed) {
  const t = D.time * rate;
  const tt = Number.isFinite(t) ? t : 0;
  const base = 0.55 + 0.45 * (0.5 + 0.5 * Math.cos(TAU * 1.6 * tt));
  const slot = Math.floor(tt * 2);
  let f = base;
  for (let k = slot - 1; k <= slot + 1; k++) {
    if (hash01(k * 7919 + (seed | 0) * 104729) > 0.6) continue;
    const c = (k + 0.15 + 0.2 * hash01(k * 31 + seed * 17 + 5)) * 0.5;
    const u = Math.abs(tt - c) / 0.15;
    if (u >= 1) continue;
    f = Math.min(f, base + (0.3 - base) * (0.5 + 0.5 * Math.cos(Math.PI * u)));
  }
  FLK[0] = f;
}

// ------------------------------------------------------------------------------------------------- the sounds of a kind
// k: loudness 0..1 (distance, the effects volume, the hive's power, the Looks' machine sound). Above the kinds, so the kind
// modules can add theirs (kinds_*.js SOUND).
const SOUNDING = {
  organ(D, d, au, k, f) {
    let occ = 0;
    for (let i = 0; i < d.occ.length; i++) if (d.occ[i]) occ++;
    const ctx = au.ctx, n = cl(Math.round(fin(d.st.n, occ || 1)), 1, 6);
    let s = d.snd;
    if (!s || s.n !== n) {
      if (s) D._stopSound(d);
      // a chord of human voices, a little wrong: thirds and a tritone, each voice detuned its own way
      const RATIOS = [1, 1.19, 1.498, 1.887, 2.38, 2.83];
      const g = ctx.createGain(), lp = ctx.createBiquadFilter(), bp = ctx.createBiquadFilter(), lfo = ctx.createOscillator(), lfoG = ctx.createGain();
      g.gain.value = 0;
      lp.type = 'lowpass'; lp.frequency.value = 1400;
      bp.type = 'bandpass'; bp.frequency.value = 720; bp.Q.value = 1.6;
      lfo.frequency.value = 0.15; lfoG.gain.value = 4;
      lfo.connect(lfoG);
      const oscs = [];
      for (let i = 0; i < n; i++) {
        const o = ctx.createOscillator();
        o.type = i % 2 ? 'triangle' : 'sawtooth';
        o.frequency.value = 98 * RATIOS[i];
        o.detune.value = (i % 2 ? 7 : -6) * (1 + i * 0.3);
        lfoG.connect(o.detune);
        o.connect(bp);
        o.start();
        oscs.push(o);
      }
      bp.connect(lp); lp.connect(g); g.connect(au.master);
      lfo.start();
      s = d.snd = { n, gain: g, lfo, lfoG, nodes: [...oscs, lfo, lfoG, bp, lp, g] };
    }
    const hum = d.sm.hum, brk = d.sm.brk, t = ctx.currentTime;
    // breaking: the wobble deepens and quickens into a dissonance (at most 5 Hz)
    s.lfo.frequency.setTargetAtTime(0.15 + 4.8 * brk, t, 0.3);
    s.lfoG.gain.setTargetAtTime(4 + 70 * brk, t, 0.3);
    s.gain.gain.setTargetAtTime(0.022 * k * hum / Math.sqrt(n), t, 0.25);
  },
  frame(D, d, au, k, f) {
    // a slow wet pulse on each swell of the gland (only while it draws)
    if (!(d.sm.flow > 0.05)) return;
    const beat = Math.floor(d.ph / TAU);
    if (d._beat < 0) d._beat = beat;
    if (beat !== d._beat) {
      d._beat = beat;
      au._burst(180, 0.22, 0.09 * k * d.sm.flow, 2, 'lowpass');
      au._tone(62, 0.3, 0.05 * k * d.sm.flow, 'sine', 0.7);
    }
  },
  dynamo(D, d, au, k, f) {
    // bone ratchet clacks, one a tooth (at most ten a second)
    const v = d.vis;
    if (!v) return;
    if (v.clack >= 1) {
      const n = Math.floor(v.clack);
      v.clack -= n;
      if (D.time - d._clackT > 0.1) {
        d._clackT = D.time;
        au._burst(2300 + Math.random() * 500, 0.035, 0.07 * k, 6);
        au._burst(800, 0.05, 0.05 * k, 3, 'bandpass', 0.012);
      }
    }
  },
  cocoon(D, d, au, k, f) {
    // a faint creak of the resin now and then
    d._creak = (d._creak < 0 ? 3 + Math.random() * 6 : d._creak) - f.dt;
    if (d._creak > 0) return;
    d._creak = 5 + Math.random() * 7;
    au._burst(260 + Math.random() * 120, 0.55, 0.035 * k, 9, 'bandpass');
    au._tone(70 + Math.random() * 25, 0.5, 0.015 * k, 'triangle', 0.85);
  },
};

// ------------------------------------------------------------------------------------------------- the kinds
// Each kind, in its own frame (origin at the anchor cell's centre on its floor - or at the tile's `g.ax` - +x its side, -z
// the way it faces), as a KIND v2 entry (CLIENT 3.1): today's fields
//   at      the device's middle (distance, the light it stands in); low: its lowest part (the F6 cutaway)
//   parts(q) its static geometry by part and material (q 1 near, 0.45 far), built once and shared by every device of the kind
//   build   its living parts; frame: animating them (f: {dt, t, rt, full, occ: [entities holding here], cam, tier, tend}; rt:
//           the server's seconds - its panels' and locks' - by which a timing lock's clue turns: panel_math timingGlow(f.rt, t0))
// and the v2 fields: tier and lod (radii), far (a far part: parts(0.45)), batch (its static `base` drawn by its deck's
// batch), beacons [[x, y, z, size, colour, src]], seats [[x, y, z, yaw]] and pose (the hold.k of each slot), standin
// (its stand-ins' modes), pick boxes, sound, demo / view / detail / cam (the shown states and the cameras of the gallery
// and the tour), reads (every tile.st key its frame reads), budget (draws near / far, triangles near), onFx.
// Living parts that only show near go into a near group (D._nearGroup: hidden in L1); v.att (world space: what follows her
// joints) shows only in L0.
const KIND = Object.create(null);
// Her faces, for whatever closes on her or bears her. A person of folk/ is one skinned mesh (its bones: her joints, her hands
// and toes, the links her hair and her sashes hang by); the bodies person.js builds are meshes of boxes, one to a joint, with
// hinged pieces. Both read alike here: corners (rest: where they stand with the joints unturned, in the frame of the joint they
// belong to; at: the same in their own bones' frames, two bones a corner at most), faces of four of them (a triangle: its last
// corner twice), and for each face the joint it hangs on and whether it hangs loose there (a braid, a sash: hung).
// Worked out once a body, never in a steady frame
const FACE_JOINTS = new Set(['head', 'chest', 'spine', 'hips', 'shoulderL', 'shoulderR', 'elbowL', 'elbowR', 'hipL', 'hipR', 'kneeL', 'kneeR', 'ankleL', 'ankleR']);
const FACES = new WeakMap();
// what tells one body from the next (a change of clothes or of hair makes a new one)
const bodyOf = (m) => m.body || (m.meshes && m.meshes.head) || m;
function facesOf(m) {
  const key = bodyOf(m), had = FACES.get(key);
  if (had) return had;
  const nodes = [], rest = [], at = [], who = [], share = [], face = [], of = Object.create(null);
  const out = { nodes, of };                                                // (of: joint -> [the faces rigid on it, those hung there])
  const put = (joint, hung, a, b, c, d) => { const l = of[joint] || (of[joint] = [[], []]); l[hung ? 1 : 0].push(face.length / 4); face.push(a, b, c, d); };
  const sk = m.body && m.body.isSkinnedMesh ? m.skeleton || m.body.skeleton : null;
  if (sk) {
    const g = m.body.geometry.attributes, p = g.position, si = g.skinIndex, sw = g.skinWeight, ix = m.body.geometry.index.array, inv = sk.boneInverses.map((q) => q.elements);
    const isB = new Set(sk.bones), own = sk.bones.map((b) => { let q = b, loose = false; while (q && isB.has(q) && !FACE_JOINTS.has(q.name)) { loose = loose || !(m.j && m.j[q.name] === q); q = q.parent; } return [q && isB.has(q) ? q.name : 'hips', loose]; });
    const base = new Map(sk.bones.map((b, i) => [b.name, inv[i]]));
    sk.bones.forEach((b, i) => nodes.push({ o: b, inv: inv[i] }));
    const seen = new Map(), corner = (v) => {                               // (corners that lie together and follow the same bones are one)
      const w = [0, 1, 2, 3].map((k) => [sw.array[v * 4 + k], si.array[v * 4 + k]]).sort((a, b) => b[0] - a[0]), x = p.array[v * 3], y = p.array[v * 3 + 1], z = p.array[v * 3 + 2], t = w[0][0] + w[1][0] || 1, k = w[0][0] / t;
      const id = Math.round(x * 500) + ',' + Math.round(y * 500) + ',' + Math.round(z * 500) + ',' + w[0][1] + ',' + (k > 0.98 ? -1 : w[1][1]) + ',' + Math.round(k * 50);
      let n = seen.get(id);
      if (n === undefined) { n = share.length; seen.set(id, n); rest.push(x, y, z); at.push(x, y, z); who.push(w[0][1], k > 0.98 ? w[0][1] : w[1][1]); share.push(k > 0.98 ? 1 : k); }
      return n;
    };
    for (let i = 0; i + 2 < ix.length; i += 3) {
      const a = corner(ix[i]), b = corner(ix[i + 1]), c = corner(ix[i + 2]), quad = i + 5 < ix.length && ix[i + 3] === ix[i] && ix[i + 4] === ix[i + 2];   // (mesh.js writes a flat piece as two triangles about its first corner)
      const n = [a, b, c].map((v) => who[v * 2]), [joint, loose] = own[n[0] === n[1] || n[0] === n[2] ? n[0] : n[1]];
      put(joint, loose, a, b, c, quad ? corner(ix[i + 5]) : c);
      if (quad) i += 3;
    }
    out.base = (joint) => { const e = base.get(joint); return e ? [e[12], e[13], e[14]] : [0, 0, 0]; };
  } else {
    const take = (mesh, joint, hung, ox, oy, oz) => {
      const p = mesh.geometry && mesh.geometry.attributes.position; if (!p) return;
      const n = nodes.push({ o: mesh, inv: null }) - 1;
      for (let i = 0; i + 3 < p.count; i += 4) {                            // (person.js builds of boxes: four corners a face, in turn)
        const v = share.length;
        for (let k = i; k < i + 4; k++) { at.push(p.getX(k), p.getY(k), p.getZ(k)); rest.push(p.getX(k) + ox, p.getY(k) + oy, p.getZ(k) + oz); who.push(n, n); share.push(1); }
        put(joint, hung, v, v + 1, v + 2, v + 3);
      }
    };
    for (const joint in m.meshes || {}) { if (m.meshes[joint]) take(m.meshes[joint], joint, false, 0, 0, 0); }
    for (const joint in m.j) for (const c of m.j[joint].children || []) if (c.name.startsWith('hinge_')) for (const h of c.children) if (h.isMesh) take(h, joint, true, c.position.x, c.position.y, c.position.z);
    out.base = () => [0, 0, 0];
  }
  out.rest = Float32Array.from(rest); out.at = Float32Array.from(at); out.who = Uint16Array.from(who); out.share = Float32Array.from(share); out.face = Uint32Array.from(face);
  FACES.set(key, out);
  return out;
}
// What a fitted part closes on: the box, in one of her joints' own frame (skin pixels), of every face that hangs rigidly on it
// - the limb, the clothes drawn over it, what she wears there; what hangs loose (a braid, a curtain of hair) with a little to
// spare for its sway - and passes through the box y0..y1 (and o.x0..o.x1, o.z0..o.z1; o.hung: true the loose pieces alone,
// false none of them). So a cuff closes on a slim wrist and on a wide sleeve alike, and a plate lies on hair and never in it
const GIRTH = { x0: 0, x1: 0, y0: 0, y1: 0, z0: 0, z1: 0, n: 0 };
function girthOf(m, joint, y0, y1, o = G0) {
  const G = GIRTH, rx0 = fin(o.x0, -1e3), rx1 = fin(o.x1, 1e3), rz0 = fin(o.z0, -1e3), rz1 = fin(o.z1, 1e3), F = facesOf(m), l = F.of[joint], [ox, oy, oz] = F.base(joint), R = F.rest;
  G.x0 = G.y0 = G.z0 = 1e3; G.x1 = G.y1 = G.z1 = -1e3; G.n = 0;
  if (l) for (let h = 0; h < 2; h++) {
    if (h ? o.hung === false : o.hung === true) continue;
    const sway = h ? 0.3 : 0;
    for (const f of l[h]) {
      let ax = 1e3, bx = -1e3, ay = 1e3, by = -1e3, az = 1e3, bz = -1e3;
      for (let k = f * 4; k < f * 4 + 4; k++) {
        const v = F.face[k] * 3, x = R[v] + ox, y = R[v + 1] + oy, z = R[v + 2] + oz;
        ax = Math.min(ax, x - sway); bx = Math.max(bx, x + sway); ay = Math.min(ay, y); by = Math.max(by, y); az = Math.min(az, z - sway); bz = Math.max(bz, z + sway);
      }
      if (bx <= rx0 || ax >= rx1 || by <= y0 || ay >= y1 || bz <= rz0 || az >= rz1) continue;
      G.x0 = Math.min(G.x0, ax); G.x1 = Math.max(G.x1, bx); G.y0 = Math.min(G.y0, ay); G.y1 = Math.max(G.y1, by);
      G.z0 = Math.min(G.z0, az); G.z1 = Math.max(G.z1, bz); G.n++;
    }
  }
  return G;
}
// the half width of a rounded square (uBand's, its corners CORNER of it) that holds a square limb of half width g, a hair's
// breadth clear of it (skin pixels)
const CORNER = 0.14;
const roundTo = (g) => g * 1.043 + 0.06;
// A band bent round the front and both sides of a limb, open behind: a jaw of a cuff, a graft sleeve. Unit sizes, scaled to
// what it closes on: its inside a rounded square of half width 1 (its front at z -1, its two ends at z `end`), its length 1
// along y. prof: its section as [out, y], from one edge round the outside to the other; shut: its inner face too; half: the
// half of it at -x alone, from the middle of the front round that side
function uBand(prof, end = 0, shut = true, half = false) {
  let path = [[1, end, 1, 0, 0]];
  const r = CORNER, pos = [], nor = [], uv = [], idx = [];
  for (let k = 0; k <= 2; k++) { const a = k / 2 * Math.PI / 2, c = Math.cos(a), n = Math.sin(a); path.push([1 - r + r * c, r - 1 - r * n, c, -n, end + 1 + k * 0.1]); }
  for (let k = path.length - 1; k >= 0; k--) { const q = path[k]; path.push([-q[0], q[1], -q[2], q[3], 2 * (end + 1.2) + 1.7 - q[4]]); }
  if (half) path = [[0, -1, 0, -1, end + 2.05]].concat(path.slice(path.length / 2));
  const sec = shut ? prof.concat([prof[0]]) : prof;
  let v0 = 0;
  for (let k = 0; k + 1 < sec.length; k++) {
    const [oa, ya] = sec[k], [ob, yb] = sec[k + 1], l = Math.hypot(ob - oa, yb - ya) || 1, no = (yb - ya) / l, ny = -(ob - oa) / l, base = pos.length / 3;
    for (const [x, z, nx, nz, u] of path) for (const [o, y, w] of [[oa, ya, v0], [ob, yb, v0 + l]]) { pos.push(x + nx * o, y, z + nz * o); nor.push(nx * no, ny, nz * no); uv.push(u * 0.12, w * 0.12); }
    for (let i = 0; i + 1 < path.length; i++) { const a = base + i * 2; idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    v0 += l;
  }
  for (const s of [1, -1]) {                                               // its two ends, closed
    const base = pos.length / 3, mid = half && s > 0;
    for (const [o, y] of prof) { pos.push(mid ? 0 : s * (1 + o), y, mid ? -1 - o : end); nor.push(mid ? 1 : 0, 0, mid ? 0 : 1); uv.push(o * 0.12, y * 0.12); }
    for (let k = 1; k + 1 < prof.length; k++) idx.push(base, base + (s > 0 ? k : k + 1), base + (s > 0 ? k + 1 : k));
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}
// Her outline from below, for what bears her (a pod's bows, a cradle's bed): her faces (facesOf) and her skirts' walls. add:
// once a body; pose: once a frame, their corners in the device's frame - or, with `to` (a world-to-frame matrix), in that of a
// part that moves. Then `cut` gives the corners of her outline in a thin slab across the device, `probe` the lowest of her over
// single points, `field` over a level grid. Numbers in and out through typed arrays: after add nothing is made
class Outline {
  constructor() {
    this.F = null; this.faces = new Uint32Array(0); this.n = 0; this.verts = new Uint32Array(0); this.nv = 0; this.to = null; this.skirts = [];
    this.V = new Float64Array(0); this.M = new Float64Array(0); this.used = new Uint8Array(0);
    this.C = new Float64Array(12); this.I = new Float64Array(3);           // (a face's corners; cut's slab: its axis - 0 or 2 -, its middle, its half breadth)
    this.X = new Float64Array(6000); this.Y = new Float64Array(6000);      // (cut's corners: along the slab, up)
    this.Px = new Float64Array(32); this.Pz = new Float64Array(32); this.Py = new Float64Array(32);   // (probe's points, its answers)
  }
  // the faces of these joints of hers, what hangs loose from them with them; and her skirts, if they are wanted
  add(m, joints, skirts = false) {
    const F = this.F = facesOf(m), list = [], seen = new Set();
    for (const j of joints) if (F.of[j]) for (const l of F.of[j]) for (const f of l) list.push(f);
    this.n = list.length; this.faces = Uint32Array.from(list);
    for (const f of list) for (let k = 0; k < 4; k++) seen.add(F.face[f * 4 + k]);
    this.verts = Uint32Array.from(seen); this.nv = seen.size;
    this.V = new Float64Array((F.share.length) * 3); this.M = new Float64Array((F.nodes.length + 1) * 12); this.used = new Uint8Array(F.nodes.length);
    for (const v of seen) { this.used[F.who[v * 2]] = 1; this.used[F.who[v * 2 + 1]] = 1; }
    this.skirts.length = 0;
    if (skirts) for (const q of m.skirts || []) this.skirts.push(q);
  }
  // the columns of a mesh's or a bone's matrix in the device's frame (or `to`'s), its rows' ends its origin there: row k of M
  frameOf(dev, e, k) {
    const M = this.M, o = k * 12;
    if (this.to) {
      const T = this.to.elements;
      for (let r = 0; r < 3; r++) {
        for (let d = 0; d < 3; d++) M[o + r * 4 + d] = T[r] * e[d * 4] + T[r + 4] * e[d * 4 + 1] + T[r + 8] * e[d * 4 + 2];
        M[o + r * 4 + 3] = T[r] * e[12] + T[r + 4] * e[13] + T[r + 8] * e[14] + T[r + 12];
      }
      return;
    }
    const c = dev.cos, s = dev.sin, x = e[12] - dev.ox, z = e[14] - dev.oz;
    for (let d = 0; d < 3; d++) { const a = d * 4; M[o + d] = e[a] * c - e[a + 2] * s; M[o + 4 + d] = e[a + 1]; M[o + 8 + d] = e[a] * s + e[a + 2] * c; }
    M[o + 3] = x * c - z * s; M[o + 7] = e[13] - dev.oy; M[o + 11] = x * s + z * c;
  }
  pose(dev) {
    const F = this.F, M = this.M, V = this.V, A = F.at, W = F.who, S = F.share;
    this.dev = dev;
    for (let k = 0; k < F.nodes.length; k++) {
      if (!this.used[k]) continue;
      this.frameOf(dev, F.nodes[k].o.matrixWorld.elements, k);
      const q = F.nodes[k].inv;
      if (q) for (let r = 0, o = k * 12; r < 3; r++, o += 4) M[o + 3] += M[o] * q[12] + M[o + 1] * q[13] + M[o + 2] * q[14];   // (a bone's inverse is a shift alone)
    }
    for (let i = 0; i < this.nv; i++) {
      const v = this.verts[i], a = v * 3, x = A[a], y = A[a + 1], z = A[a + 2], w = S[v], o = W[v * 2] * 12;
      let X = M[o] * x + M[o + 1] * y + M[o + 2] * z + M[o + 3], Y = M[o + 4] * x + M[o + 5] * y + M[o + 6] * z + M[o + 7], Z = M[o + 8] * x + M[o + 9] * y + M[o + 10] * z + M[o + 11];
      if (w < 1) {
        const p = W[v * 2 + 1] * 12, u = 1 - w;
        X = X * w + u * (M[p] * x + M[p + 1] * y + M[p + 2] * z + M[p + 3]); Y = Y * w + u * (M[p + 4] * x + M[p + 5] * y + M[p + 6] * z + M[p + 7]); Z = Z * w + u * (M[p + 8] * x + M[p + 9] * y + M[p + 10] * z + M[p + 11]);
      }
      V[a] = X; V[a + 1] = Y; V[a + 2] = Z;
    }
  }
  // corner k of face i into C
  faceAt(i) { const C = this.C, V = this.V, f = this.faces[i] * 4, q = this.F.face; for (let k = 0; k < 4; k++) { const v = q[f + k] * 3; C[k * 3] = V[v]; C[k * 3 + 1] = V[v + 1]; C[k * 3 + 2] = V[v + 2]; } }
  // a skirt's walls (its rings follow her legs): each four corners of its mesh as they are now
  skirtAt(p, k) { const C = this.C, M = this.M, o = this.F.nodes.length * 12; for (let n = 0; n < 4; n++) for (let d = 0; d < 3; d++) C[n * 3 + d] = M[o + d * 4] * p[k + n * 3] + M[o + d * 4 + 1] * p[k + n * 3 + 1] + M[o + d * 4 + 2] * p[k + n * 3 + 2] + M[o + d * 4 + 3]; }
  // the edge from corner a to corner b of C, as far as it runs within the slab: its two ends there into X and Y from place c
  edge(a, b, c, ax, lo, hi) {
    const C = this.C, za = C[a + ax], zb = C[b + ax];
    if ((za < lo && zb < lo) || (za > hi && zb > hi) || c + 2 > this.X.length) return c;
    const al = 2 - ax, dz = zb - za, t0 = Math.abs(dz) < 1e-9 ? 0 : cl((lo - za) / dz, 0, 1), t1 = Math.abs(dz) < 1e-9 ? 1 : cl((hi - za) / dz, 0, 1);
    this.X[c] = C[a + al] + (C[b + al] - C[a + al]) * t0; this.Y[c] = C[a + 1] + (C[b + 1] - C[a + 1]) * t0;
    this.X[c + 1] = C[a + al] + (C[b + al] - C[a + al]) * t1; this.Y[c + 1] = C[a + 1] + (C[b + 1] - C[a + 1]) * t1;
    return c + 2;
  }
  cut() {
    const I = this.I, ax = I[0] | 0, lo = I[1] - I[2], hi = I[1] + I[2], C = this.C;
    let c = 0;
    for (let i = 0; i < this.n; i++) {
      this.faceAt(i);
      const a = C[ax], b = C[ax + 3], d = C[ax + 6], e = C[ax + 9];
      if ((a < lo && b < lo && d < lo && e < lo) || (a > hi && b > hi && d > hi && e > hi)) continue;
      c = this.edge(0, 3, c, ax, lo, hi); c = this.edge(3, 6, c, ax, lo, hi); c = this.edge(6, 9, c, ax, lo, hi); c = this.edge(9, 0, c, ax, lo, hi);
    }
    for (let i = 0; i < this.skirts.length; i++) {
      const g = this.skirts[i].mesh, p = g.geometry.attributes.position.array;
      this.frameOf(this.dev, g.matrixWorld.elements, this.F.nodes.length);
      for (let k = 0; k + 11 < p.length; k += 12) { this.skirtAt(p, k); c = this.edge(0, 3, c, ax, lo, hi); c = this.edge(3, 6, c, ax, lo, hi); c = this.edge(6, 9, c, ax, lo, hi); c = this.edge(9, 0, c, ax, lo, hi); }
    }
    return c;
  }
  // the lowest of her faces over each of the first n points (Px, Pz), into Py (Infinity: nothing)
  probe(n) {
    const C = this.C, X = this.Px, Z = this.Pz, Y = this.Py;
    for (let k = 0; k < n; k++) Y[k] = Infinity;
    for (let i = 0; i < this.n; i++) {
      this.faceAt(i);
      const x0 = Math.min(C[0], C[3], C[6], C[9]), x1 = Math.max(C[0], C[3], C[6], C[9]), z0 = Math.min(C[2], C[5], C[8], C[11]), z1 = Math.max(C[2], C[5], C[8], C[11]);
      for (let k = 0; k < n; k++) {
        const x = X[k], z = Z[k];
        if (x < x0 || x > x1 || z < z0 || z > z1) continue;
        for (let t = 3; t < 9; t += 3) {                                    // (its two triangles about its first corner)
          const ax = C[t] - C[0], az = C[t + 2] - C[2], bx = C[t + 3] - C[0], bz = C[t + 5] - C[2], det = ax * bz - bx * az;
          if (Math.abs(det) < 1e-10) continue;
          const u = ((x - C[0]) * bz - bx * (z - C[2])) / det, w = (ax * (z - C[2]) - (x - C[0]) * az) / det;
          if (u < -1e-6 || w < -1e-6 || u + w > 1.000001) continue;
          const y = C[1] + (C[t + 1] - C[1]) * u + (C[t + 4] - C[1]) * w;
          if (y < Y[k]) Y[k] = y;
        }
      }
    }
  }
  // the lowest of her over every point of a level grid (G: {x0, z0, h, nx, nz, y: Float32Array nx x nz, row by row along x}):
  // her faces and her skirts' walls, sampled as close as the grid. What nothing of her covers is 9
  field(G) {
    G.y.fill(9);
    for (let i = 0; i < this.n; i++) { this.faceAt(i); this.spread(G); }
    for (let i = 0; i < this.skirts.length; i++) {
      const g = this.skirts[i].mesh, p = g.geometry.attributes.position.array;
      this.frameOf(this.dev, g.matrixWorld.elements, this.F.nodes.length);
      for (let k = 0; k + 11 < p.length; k += 12) { this.skirtAt(p, k); this.spread(G); }
    }
  }
  spread(G) {
    const C = this.C, y = G.y, h = G.h;
    const nu = Math.min(60, Math.ceil(Math.max(Math.abs(C[3] - C[0]), Math.abs(C[5] - C[2]), Math.abs(C[6] - C[9]), Math.abs(C[8] - C[11])) / h) || 1);
    const nv = Math.min(60, Math.ceil(Math.max(Math.abs(C[9] - C[0]), Math.abs(C[11] - C[2]), Math.abs(C[6] - C[3]), Math.abs(C[8] - C[5])) / h) || 1);
    for (let a = 0; a <= nu; a++) for (let c = 0; c <= nv; c++) {
      const s = a / nu, t = c / nv, w0 = (1 - s) * (1 - t), w1 = s * (1 - t), w2 = s * t, w3 = (1 - s) * t;
      const u = Math.round((w0 * C[0] + w1 * C[3] + w2 * C[6] + w3 * C[9] - G.x0) / h), v = Math.round((w0 * C[2] + w1 * C[5] + w2 * C[8] + w3 * C[11] - G.z0) / h);
      if (u < 0 || v < 0 || u >= G.nx || v >= G.nz) continue;
      const yy = w0 * C[1] + w1 * C[4] + w2 * C[7] + w3 * C[10], at = u * G.nz + v;
      if (yy < y[at]) y[at] = yy;
    }
  }
}
// a slab across x of half width hw, its section `loop` ([z, y] points round it), its two ends drawn in a little
function slabX(loop, hw, q = 1) {
  const L = q < 1 ? loop.filter((_, i) => i % 2 === 0) : loop, n = L.length, xs = [-hw, -hw + 0.012, hw - 0.012, hw], pos = [], uv = [], idx = [];
  let cz = 0, cy = 0;
  for (const [z, y] of L) { cz += z / n; cy += y / n; }
  let run = 0;
  for (let i = 0; i <= n; i++) {
    const [z, y] = L[i % n], [pz, py] = L[(i + n - 1) % n];
    if (i) run += Math.hypot(z - pz, y - py);
    for (const x of xs) { const k = Math.abs(x) === hw ? 0.93 : 1, ky = Math.abs(x) === hw ? 0.72 : 1; pos.push(x, cy + (y - cy) * ky, cz + (z - cz) * k); uv.push(x, run); }
  }
  for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) { const a = i * 4 + j, b = a + 4; idx.push(a, b, a + 1, a + 1, b, b + 1); }
  for (const j of [0, 3]) {                                                 // the two ends, closed
    const c = pos.length / 3, x = xs[j];
    pos.push(x, cy, cz); uv.push(0, 0);
    for (let i = 0; i <= n; i++) { const o = (i * 4 + j) * 3; pos.push(pos[o], pos[o + 1], pos[o + 2]); uv.push(pos[o + 2], pos[o + 1]); }
    for (let i = 0; i < n; i++) if (j) idx.push(c, c + 1 + i, c + 2 + i); else idx.push(c, c + 2 + i, c + 1 + i);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
// the glow colour of a beacon: 'glow' the device's own (its Looks' light hue), or a hex
const BEACON = { berth: '#ffa847', gland: '#ff7a30', resin: '#ffb24a', cloud: '#9adcff', lavender: '#a682ff', throat: '#d6f2e4', pods: '#c8e4a4' };

// --- berth: a coffin pod from A to A+d. A keel of vertebrae rises at the foot end to carry a bed of ribbed resin under her
// hips and her legs; at the small of her back it forks, and its two arms run on to the head end round an open well, where her
// shoulders, her head and her hair hang in the amber mist, borne on bows of sinew sprung from arm to arm: they give with her
// (each one's crest lies against the lowest of her over it). Over her a hood of flat ribs from sill to sill with smoky glass
// between them: the glass slides back to the head end, and the pane at the foot end - the end that faces the aisle in a rack,
// so whoever walks there sees who lies in each pod - slides up, on an empty or an opened pod. A ribbed mask breathes for her
const BERTH_BED = 0.43;                    // under her back (she lies half-way up the pod: her head thrown back dips 0.4 m below it)
const POD_Z = [0.475, -1.495];             // the hoops at the head end and at the foot end
// the hood's section, [x, y] from the middle of its top round one side down to the sill: outside a tall broad woman's arms
// as she struggles (|x| 0.61 m), over her head and her hair, inside the one metre of a rack's tier
const HOOD = [[0, 0.986], [0.36, 0.985], [0.52, 0.977], [0.605, 0.945], [0.645, 0.875], [0.655, 0.7], [0.655, 0.46], [0.645, 0.3], [0.61, 0.205], [0.54, 0.15], [0.47, 0.125]];
const podHoop = (z, lean = 0) => HOOD.slice(1).reverse().map(([x, y]) => [-x, y, z - lean * (y - 0.125)]).concat(HOOD.map(([x, y]) => [x, y, z - lean * (y - 0.125)]));
// the keel under the bed, [z, y] from the fork to the foot end; the fork's arms, [x, y, z] from it round the well to the hoop
// at the head end (outside her head thrown back, under her arms)
const POD_KEEL = [[-0.7, 0.17], [-0.78, 0.21], [-0.88, 0.245], [-1.03, 0.283], [-1.47, 0.285]];
const POD_ARM = [[0.02, 0.185, -0.75], [0.1, 0.125, -0.68], [0.19, 0.095, -0.58], [0.235, 0.09, -0.42], [0.285, 0.09, -0.2], [0.36, 0.092, 0.0], [0.415, 0.098, 0.2], [0.455, 0.115, 0.38], [0.475, 0.14, 0.475]];
// the bows, [joint, y in skin pixels up it]: under her shoulders, her shoulder blades, and the back of her head
const POD_BOW = [['chest', 1.2], ['chest', 3.4], ['chest', 5.4], ['head', 4.6]], BOW_R = 0.012, BOW_N = 9;
// the bed, [z, half width, top y] from its tongue under the small of her back to her heels
const POD_BED = [[-0.7, 0.07, 0.283], [-0.76, 0.1, 0.292], [-0.82, 0.115, 0.312], [-0.88, 0.12, 0.336], [-0.95, 0.125, 0.348], [-0.995, 0.2, 0.351], [-1.03, 0.33, 0.352], [-1.07, 0.39, 0.353], [-1.13, 0.41, 0.353], [-1.28, 0.41, 0.353], [-1.4, 0.39, 0.353], [-1.455, 0.34, 0.348]];
function podBed(q) {
  const P = q < 1 ? POD_BED.filter((_, i) => i % 2 === 0) : POD_BED, X = [-1, -0.94, -0.5, 0, 0.5, 0.94, 1], pos = [], uv = [], idx = [], rows = [];
  for (let i = 0; i + 1 < P.length; i++) {                                 // (ribbed: a groove every 5 cm)
    const n = q < 1 ? 1 : Math.max(1, Math.round((P[i][0] - P[i + 1][0]) / 0.025));
    for (let k = 0; k < n; k++) rows.push(P[i].map((v, d) => v + (P[i + 1][d] - v) * k / n));
  }
  rows.push(P[P.length - 1]);
  rows.forEach(([z, w, y], i) => X.forEach((x) => { const e = Math.abs(x); pos.push(x * w, y - (e === 1 ? 0.045 : e === 0.94 ? 0.012 : 0) - (i % 2 && e < 1 ? 0.007 : 0), z); uv.push(x * w, z); }));
  const m = X.length;
  for (let i = 0; i + 1 < rows.length; i++) for (let j = 0; j + 1 < m; j++) { const a = i * m + j, b = a + 1, c = a + m, d = c + 1; idx.push(a, b, c, b, d, c); }
  for (const i of [0, rows.length - 1]) {                                  // its two ends, closed downward
    const o = pos.length / 3, r = i * m;
    for (let j = 0; j < m; j++) { const p = (r + j) * 3; pos.push(pos[p], pos[p + 1], pos[p + 2], pos[p] * 0.9, rows[i][2] - 0.05, pos[p + 2]); uv.push(pos[p], 0, pos[p], 0.05); }
    for (let j = 0; j + 1 < m; j++) { const a = o + j * 2; if (i) idx.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); else idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
// the glass between the hoops (its length 1, from z 0 to the foot end: it slides by its scale) and the pane at the foot end
function podGlass() {
  const R = podHoop(0), n = R.length, nz = 5, pos = [], uv = [], idx = [];
  let u = 0;
  R.forEach((p, i) => { if (i) u += Math.hypot(p[0] - R[i - 1][0], p[1] - R[i - 1][1]); for (let k = 0; k <= nz; k++) { pos.push(p[0], p[1], -k / nz); uv.push(u, k / nz * 1.97); } });
  for (let i = 0; i + 1 < n; i++) for (let k = 0; k < nz; k++) { const a = i * (nz + 1) + k, b = a + nz + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
function podPane() {                       // (y down from the hood's top: it slides up by its scale)
  const R = podHoop(0), top = HOOD[0][1], pos = [0, 0.5 - top, 0], nor = [0, 0, -1], uv = [0, 0], idx = [];
  R.forEach(([x, y]) => { pos.push(x, y - top, 0); nor.push(0, 0, -1); uv.push(x, y); });
  for (let i = 0; i < R.length; i++) idx.push(0, 1 + i, 1 + (i + 1) % R.length);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}
// the fork's arm at z: [x, y] (its tube's own middle line; read into one array)
const ARM_AT = [0, 0];
let ARM_T = null;
function armAt(z) {
  if (!ARM_T) ARM_T = new THREE.CatmullRomCurve3(POD_ARM.map(V3), false, 'centripetal').getSpacedPoints(48);
  let i = 0;
  while (i + 2 < ARM_T.length && ARM_T[i + 1].z < z) i++;
  const p = ARM_T[i], q = ARM_T[i + 1], u = cl((z - p.z) / (q.z - p.z), 0, 1);
  ARM_AT[0] = p.x + (q.x - p.x) * u; ARM_AT[1] = p.y + (q.y - p.y) * u;
  return ARM_AT;
}
const POD_PORT = [0.4, 0.955, 0.08];       // where the mask's hose comes out of a hoop (on the side it leaves the mask)
const POD_BORNE = ['spine', 'chest', 'head'];                           // what of her the bows bear
KIND.berth = {
  at: [0, 0.45, -0.5],
  tier: 'row', batch: true, far: true, lod: { crowd: 20 },
  seats: [[0, 0.12, -0.126, Math.PI]], pose: 'berth', standin: { on: 'dream', off: 'dream', night: 'dream', mix: [['doze', 0.2]] },
  demo: { st: { fog: 0.7, on: 1 }, occ: 1 }, reads: ['fog', 'on'],
  view: [0.35, 3.0, 0.45, 0.55, 2.4], detail: [0, 0.55, 0.0, 0.9, 1.0, 1.15], cam: [4, 1.6, -0.2],
  beacons: [[0, 0.1, 0.15, 0.7, 'glow'], [0, 0.1, -1.15, 0.7, 'glow'], [0, 0.5, -0.5, 0.75, BEACON.berth, (d) => d.sm.mist * d.glowK]],
  pick: [[-0.68, 0, -1.6, 0.68, 1.02, 0.52]],
  budget: { draws: 7, drawsFar: 2, tris: 8000 },
  // her place: on the bed, her soles at the foot end whatever her height, her head at the head end. (Kind.body_at counts her
  // half-length from the wrong end and leaves her head outside the pod, in the wall behind a rack.)
  carried: true,
  slotFrame(D, dev, s, out) {
    const v = dev.vis, e = dev.slots[0], m = e && e.model && e.model.dims ? e.model : null, lk = dev.lk.length ? dev.lk[0] : null;
    if (v.lkS !== lk) { v.lkS = lk; v.lkH = parseLook(lk, dev.key + '#0').h / 100; }
    const p = out.p;
    p.x = 0; p.y = BERTH_BED; p.z = m ? 0.391 * m.dims.H - 1.465 : 0.352 * v.lkH - 1.495;   // (how far her soles are from her origin, in boots, her feet flexed as she struggles; a stand-in's toes are pointed)
    D._toWorld(dev, p);
    out.yaw = dev.yaw + Math.PI;
  },
  parts(q) {
    const far = q < 1;
    const chitin = [], bone = [], resin = far ? bone : [], glow = [];
    // the hood's two ends: a knuckled hoop each, sill to sill; the ribs between them in pairs, each a flat blade that rises
    // from its sill, broadens over the shoulder (a thorn on it) and runs in to the breastbone, leaning to the foot end like
    // the ribs of a chest; the breastbone a chain of flat plates, one to a pair
    const bell = (u) => Math.exp(-u * u);
    const knot = (t) => { let k = 0; for (const c of [0.07, 0.2, 0.33]) k += bell(((t < 0.5 ? t : 1 - t) - c) / 0.02); return k; };
    const RIB_Z = [0.17, -0.18, -0.53, -0.88, -1.23], LEAN = 0.16;
    if (far) for (const z of [POD_Z[0]].concat(RIB_Z, [POD_Z[1]])) chitin.push(tube(podHoop(z, Math.abs(z + 0.51) > 0.9 ? 0 : LEAN), 0.026, 0.026, { radial: 4, segs: 12 }));
    else {
      POD_Z.forEach((z, i) => chitin.push(sweep(podHoop(z), (t) => (i ? 0.024 : 0.021 - 0.007 * bell((t - 0.5) / 0.16)) * (1 + 0.42 * knot(t)), { radial: i ? 6 : 5, nseg: i ? 42 : 26, up: [0, 0, 1] })));
      for (const z of RIB_Z) for (const s of [1, -1]) {
        const P = HOOD.slice().reverse().map(([x, y]) => [s * x, y, z - LEAN * (y - 0.125)]);
        chitin.push(sweep(P, (t) => 0.027 + 0.016 * bell(t / 0.06) + 0.019 * bell((t - 0.6) / 0.08), { ts: [0, 0.045, 0.105, 0.17, 0.28, 0.43, 0.53, 0.59, 0.65, 0.76, 1], radial: 6, profile: FLAT(0.32), up: [0, 0, 1] }));
        const zt = z - LEAN * 0.82;
        chitin.push(tube([[s * 0.61, 0.93, zt], [s * 0.665, 0.965, zt - 0.035], [s * 0.69, 0.985, zt - 0.1]], 0.02, 0.003, { radial: 3, segs: 3 }));
      }
    }
    const joint = (t) => { let k = 0; for (const z of RIB_Z) k += bell((0.035 - 1.525 * t - z + LEAN * 0.86) / 0.035); return k; };
    chitin.push(sweep([[0, 0.987, 0.035], [0, 0.987, -0.7], [0, 0.985, -1.49]], (t) => 0.024 + (far ? 0.008 : 0.026 * Math.min(1, joint(t))), { radial: far ? 4 : 6, nseg: far ? 3 : 34, cap: true, profile: FLAT(0.3), up: [1, 0, 0] }));
    for (const s of [1, -1]) {
      chitin.push(tube([[s * 0.465, 0.12, 0.5], [s * 0.475, 0.12, -0.5], [s * 0.465, 0.12, -1.52]], 0.04, 0.04, { radial: 7, segs: far ? 3 : 8, cap: true }));   // the sills
      if (!far) glow.push(tube([[s * 0.427, 0.1, 0.44], [s * 0.437, 0.1, -0.5], [s * 0.427, 0.1, -1.46]], 0.01, 0.01, { radial: 4, segs: 6 }));
      if (!far) for (const [x, y, z] of [[0.47, 0.44, -1.6], [0.36, 0.3, -1.58]]) {                                                                // a pair of tusks either side of the foot end
        const x0 = x > 0.4 ? 0.485 : 0.44;
        chitin.push(tube([[s * x0, 0.13, -1.48], [s * (x0 + 0.03), y * 0.55, -1.56], [s * (x + 0.01), y * 0.85, z]].concat([[s * x, y, z + 0.015]]), 0.034, 0.004, { radial: 5, segs: 6 }));
      }
    }
    // the keel, a vertebra to every rib under the bed, and the fork's two arms round the well
    const K = new THREE.CatmullRomCurve3(POD_KEEL.map(([z, y]) => V3([0, y, z])), false, 'centripetal'), nv = 8;
    const bump = (t, n) => Math.pow(0.5 + 0.5 * Math.cos(t * n * TAU), 3);
    chitin.push(tube(POD_KEEL.map(([z, y]) => [0, y, z]), (t) => 0.034 * (1 + (far ? 0.1 : 0.32 * bump(t, nv))), 0, { radial: far ? 5 : 7, segs: far ? 6 : nv * 4, cap: true }));
    for (const s of [1, -1]) chitin.push(tube(POD_ARM.map(([x, y, z]) => [s * x, y, z]), (t) => (0.027 - 0.009 * cl(t * 3, 0, 1)) * (1 + (far ? 0.1 : 0.34 * bump(t, 7))), 0, { radial: far ? 4 : 6, segs: far ? 7 : 28 }));
    // the ribs: arched under the bed at the foot end; from the fork's arms out to the sills round the well
    for (let i = 0; i <= nv; i += far ? 2 : 1) {
      const p = K.getPointAt(i / nv), z = Math.min(p.z, -0.76), y = Math.max(p.y, 0.2), h = cl((y - 0.12) / 0.16, 0, 1);
      const lo = z > -0.97 ? 0.035 : 0;                                    // (her elbows hang beside the bed's narrow end)
      const P = [[0.468, 0.125 + 0.015 * h, z], [0.41 + 0.01 * h, 0.062 + 0.17 * h - lo, z], [0.29, 0.046 + 0.264 * h - lo * 1.3, z], [0.12, y - 0.004 + 0.032 * h - lo, z]];
      bone.push(tube(P.map(([x, yy, zz]) => [-x, yy, zz]).concat([[0, y + 0.012 * h, z]], P.reverse()), (t) => 0.013 + 0.009 * Math.abs(2 * t - 1), 0, { radial: far ? 3 : 5, segs: far ? 6 : 14 }));
    }
    for (let i = 0; i < 8; i += far ? 3 : 1) for (const s of [1, -1]) {
      const z = -0.62 + i * 0.125, x = armAt(z)[0];
      bone.push(tube([[s * x, 0.09, z], [s * (x * 0.5 + 0.235), 0.058, z + 0.012], [s * 0.468, 0.115, z + 0.03]], 0.014, 0.02, { radial: far ? 3 : 4, segs: far ? 2 : 4 }));
    }
    resin.push(podBed(q));
    if (!far) for (const s of [1, -1]) chitin.push(cyl(0.03, 0.04, 0.05, 8, [s * POD_PORT[0], POD_PORT[1] + 0.005, POD_PORT[2]]));   // the mask's hose port
    return { base: { chitin, bone, resin, glow } };
  },
  ownGlow: true,
  build(D, dev, v) {
    const S = D.S;
    const glassDv = v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.05, 0.16, 0.1), uAlpha: 0.18, uMistC: rawCol(0.95, 0.62, 0.22), uMist: 0.5 };
    v.hood = new THREE.Group();                                            // (its glass: from the head end, its length its scale)
    v.hood.position.set(0, 0, POD_Z[0]);
    v.grp.add(v.hood);
    const back = D._mesh(S.g.lid, S.m.glassB, glassDv, D._nearGroup(v, v.hood));   // (the far side of the glass: near only)
    back.renderOrder = 8;
    const front = D._mesh(S.g.lid, S.m.glassF, glassDv, v.hood);
    front.renderOrder = 9;
    v.pane = D._mesh(S.g.podCap, S.m.glassF, glassDv, D._nearGroup(v, v.grp));     // the foot end's pane, before its hoop
    v.pane.position.set(0, HOOD[0][1], POD_Z[1] - 0.012);
    v.pane.renderOrder = 9;
    v.under = D._mesh(S.g.quad, S.m.glowSoft, v.underDv = { uColor: dev.u.uGlowC, uI: 0 }, v.grp);
    v.under.rotation.x = -Math.PI / 2;
    v.under.position.set(0, 0.07, -0.5);
    v.under.scale.set(1.7, 2.9, 1);
    v.lidA = 1;
    // the breathing mask and its hose (placed on her face every frame); the bows under her
    v.mask = D._mesh(S.g.mask, S.m.chitin, dev.u, v.att);
    v.lines = D._flex(1 + POD_BOW.length, 8, 5, S.m.sinew, dev.u, v.att);
    v.mask.visible = v.lines.mesh.visible = false;
    v.low = new Outline(); v.fitM = null;
    v.lkS = undefined; v.lkH = 1.67;
  },
  frame(D, dev, v, f) {
    const st = dev.st, e = f.occ[0], on = st.on !== false && st.on !== 0;
    const held = coHeld(dev, e), want = held && on ? 0 : 1;                // the glass is drawn back on an empty or an opened pod
    v.lidA += (want - v.lidA) * (1 - Math.exp(-f.dt * 2.2));
    v.hood.scale.z = (POD_Z[0] - POD_Z[1]) * (1 - 0.9 * v.lidA);
    v.pane.scale.y = 1 - 0.93 * v.lidA;
    const fog = st.fog !== undefined ? cl(fin(st.fog, 0), 0, 1) : cl(fin(dev.cfg.fog, 0.6), 0, 1);
    dev.sm.mist += ((held && on ? fog : fog * 0.25) * dev.look.hazeK - dev.sm.mist) * (1 - Math.exp(-f.dt * 0.8));
    v.glassDv.uMist = dev.sm.mist * (0.5 + 0.5 * dev.pwK);
    // the slowed heartbeat underneath: a swell, at most 0.5 Hz
    pulseStep(dev, held ? 0.45 : 0.2, f);
    v.underDv.uI += glowStep(((held ? 1.1 : 0.5) * (0.78 + 0.22 * Math.sin(dev.ph)) * dev.glowK) - v.underDv.uI);
    v.gdv.uI += glowStep(((held ? 0.9 : 0.4) * (0.78 + 0.22 * Math.sin(dev.ph)) * dev.glowK) - v.gdv.uI);
    const m = f.full && D._model(e);
    v.mask.visible = v.lines.mesh.visible = !!m;
    if (!m) return;
    const j = m.j, q = D._q;
    j.head.localToWorld(D._v[0].set(0, 1.5, -4.05));
    D._worldQuat(j.head, q);
    const br = 1 + 0.045 * Math.sin(f.t * TAU * 0.22 + dev.seed);        // it breathes for her
    v.mask.position.copy(D._v[0]);
    v.mask.quaternion.copy(q);
    const k = m.s / 0.053;
    const ms = v.mask.scale; ms.x = k * br; ms.y = k * br; ms.z = k * (0.9 + 0.1 * br);
    // the hose: from the side of the mask up to the port in the hoop over her, on the side it leaves the mask
    const a = j.head.localToWorld(D._v[1].set(-1.9, 1.5, -4.6)), b = D._v[3], up = D._v[4];
    const side = D._toLocal(dev, a, D._v[2]).x < 0 ? -1 : 1;
    b.x = side * POD_PORT[0]; b.y = POD_PORT[1]; b.z = POD_PORT[2]; D._toWorld(dev, b);
    up.x = 0; up.y = 1; up.z = 0;
    v.lines.set(0, a, b, 0.03, 0.016, up);
    // the bows: strung from arm to arm of the fork under her shoulders and her head, as high as whatever hangs lowest of her
    // there lets them rise (her back, her hair, a braid under it)
    const L = v.low;
    if (v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m); L.add(m, POD_BORNE); }
    L.pose(dev);
    for (let i = 0; i < POD_BOW.length; i++) {
      const B = POD_BOW[i], P = D._toLocal(dev, j[B[0]].localToWorld(D._v[5].set(0, B[1], 2)), D._v[6]);
      const z = P.z < -0.6 ? -0.6 : P.z > 0.36 ? 0.36 : P.z, A = armAt(z), w = A[0], y0 = A[1] + 0.012;
      // (h: its crest over its feet; under them it hangs. Every corner of her outline over it, and what lies between them)
      let h = 0.5;
      L.I[0] = 2; L.I[1] = z; L.I[2] = BOW_R;
      const c = L.cut(), top = y0 + BOW_R + 0.003;
      for (let n = 0; n < c; n++) { const u = L.X[n] / w; if (u > -0.97 && u < 0.97) { const y = (L.Y[n] - top) / (1 - u * u); if (y < h) h = y; } }
      for (let n = 0; n < BOW_N * 3; n++) { L.Px[n] = w * (2 * (n % BOW_N + 1) / (BOW_N + 1) - 1); L.Pz[n] = z + ((n / BOW_N | 0) - 1) * BOW_R; }
      L.probe(BOW_N * 3);
      for (let n = 0; n < BOW_N * 3; n++) { const u = L.Px[n] / w, y = (L.Py[n] - top) / (1 - u * u); if (y < h) h = y; }
      a.x = -w; a.y = y0; a.z = z; b.x = w; b.y = y0; b.z = z;
      if (h > 0.49 || h < -0.09) v.lines.hide(1 + i);                      // (nothing of her over it, or no room left under her)
      else { D._toWorld(dev, a); D._toWorld(dev, b); v.lines.set(1 + i, a, b, -h, BOW_R, up); }
    }
    v.lines.commit();
  },
};

// --- frame: an upright ribcage of black chitin round her, cuffs at wrists and ankles, the Lumen Gland above, the chute
const CUFFS = ['elbowL', 'elbowR', 'kneeL', 'kneeR'];                   // wrists and ankles: the joints above them
const STRUT = { r: 0.024 }, STRUT_L = new THREE.Vector3(-0.765, 1.03, 0), STRUT_R = new THREE.Vector3(0.765, 1.03, 0);   // (on the second ribs)
// Her four cuffs, closed on what is there (girthOf): the wrists' just above her hands, over a sleeve if it reaches so far;
// the ankles' on top of her shoes, her stockings' or her trousers' width. Each is two jaws hinged on the outside of the limb,
// their claws round its front and its back: the inside is open - there her arm swings against her hip and her skirt (they
// come within 1.2 skin pixels of the middle of her wrist), there is no room for any band. Under the hanging pocket of a wide
// sleeve the back jaw is left off: the cloth hangs free there; and a hem that hangs down over the ankles' cuffs hides them
function fitCuffs(m, v) {
  const B = m.B, hh = 0.8;
  let hem = 99;                                                             // (the lowest hem, over her knee)
  for (const { p } of m.skirts || []) hem = Math.min(hem, p.topY - p.len + B.thighLen);
  for (let i = 0; i < 4; i++) {
    const arm = i < 2, side = i & 1 ? 1 : -1, back = B.armD / 2 - 0.5;
    let yc = -B.lowerArm + 1.6;
    if (!arm) { const A = girthOf(m, i === 2 ? 'ankleL' : 'ankleR', -99, 99); yc = -B.shinLen + Math.max(1.5, (A.n ? A.y1 : 0) + 0.1 + hh); }
    const pocket = arm && girthOf(m, CUFFS[i], yc - hh, yc + hh, { z0: B.armD / 2 + 1 }).n > 0, on = arm || hem > yc + hh ? 1 : 0;
    const g = girthOf(m, CUFFS[i], yc - hh, yc + hh, arm ? { z1: back } : G0);
    const wx = roundTo(Math.max(-g.x0, g.x1)) * on, zf = roundTo(-g.z0) * on, zb = roundTo(g.z1) * (pocket ? 0 : on), h = 2 * hh * on;
    // (S.g.jaw is the front jaw of a left limb; each of the others is it turned half round about an axis)
    v.jaws[i * 2].makeScale(-side * wx, -side * h, zf).setPosition(0, yc, 0);
    v.jaws[i * 2 + 1].makeScale(-side * wx, pocket ? 0 : side * h, -zb).setPosition(0, yc, 0);
    v.held[i] = on;
    if (arm) v.hold[i][0].set(side * (wx * 1.14 + 0.35), yc, 0);
    else { v.hold[i][0].set(0, yc - hh * 0.4, zb * 1.16 + 0.42); v.hold[i][1].set(0, -B.shinLen, zb + 1.3); }
  }
}
KIND.frame = {
  at: [0, 1.3, 0],
  tier: 'standard', batch: true, far: true,
  seats: [[0, 0.0625, 0, 0]], pose: 'frame', standin: { on: 'endure', off: 'watch', night: 'doze', mix: [['sag', 0.15], ['despair', 0.1]] },
  demo: { st: { gem: 0.6, gk: 'gem_emerald', flow: 0.8, on: 1 }, occ: 1 }, reads: ['on', 'flow', 'gem', 'gk'],
  view: [1.55, 4.3, 0.12, 0.55, 2.4], detail: [0, 1.0, 0, 1.9, 0.5, 0.15], cam: [4.5, 1.8, -0.12],
  beacons: [[GLAND_C[0], GLAND_C[1], GLAND_C[2], 0.75, BEACON.gland, (d) => (0.35 + 0.65 * d.sm.flow) * d.glowK], [0, 1.15, 0.3, 0.5, 'glow']],
  pick: [[-0.82, 0, -0.82, 0.82, 3.1, 0.76]],
  budget: { draws: 8, drawsFar: 2, tris: 9000 },
  parts(q) {
    const chitin = [], bone = [];
    // the spine stands well behind her: her head thrown back, a ponytail, the hem of a long skirt keep their room (a 1.92 m
    // woman's hair swings back to z 0.57 m, the skirt to 0.43 m)
    chitin.push(tube([[0, 0.04, 0.6], [0, 0.5, 0.645], [0, 1.0, 0.665], [0, 1.7, 0.665], [0, 2.2, 0.62], [0, 2.6, 0.5], [0, 2.95, 0.3], [0, 3.02, 0.1]], 0.066, 0.045,
      { radial: 9, knot: 0.14 }));
    for (const a of [0.5, 1.2, 1.94, 2.64]) {                               // roots of the spine, spread behind her heels
      chitin.push(tube([[0, 0.2, 0.63], [Math.cos(a) * 0.25, 0.06, 0.62 + Math.sin(a) * 0.12], [Math.cos(a) * 0.45, 0.0, 0.62 + Math.sin(a) * 0.2]], 0.04, 0.012));
    }
    // the ribs, opened outward in front: the lower three wide round her arms and her wide sleeves (a 1.92 m woman's forearms
    // tug out to 0.72 m), the upper two drawn in round her shoulders and the swing of her head
    for (const y of [0.55, 0.85, 1.15]) {
      chitin.push(...pair((s) => tube([[s * 0.04, y, 0.655], [s * 0.34, y + 0.03, 0.645], [s * 0.6, y + 0.06, 0.565], [s * 0.735, y + 0.1, 0.4], [s * 0.775, y + 0.15, 0.12],
        [s * 0.775, y + 0.21, -0.12], [s * 0.79, y + 0.34, -0.36]], 0.042, 0.013, { radial: 7 })));
    }
    for (const y of [1.45, 1.75]) {
      chitin.push(...pair((s) => tube([[s * 0.04, y, 0.65], [s * 0.28, y + 0.03, 0.635], [s * 0.47, y + 0.07, 0.52], [s * 0.6, y + 0.12, 0.3], [s * 0.645, y + 0.18, 0.05],
        [s * 0.65, y + 0.27, -0.2], [s * 0.7, y + 0.42, -0.4]], 0.042, 0.013, { radial: 7 })));
    }
    // the gland's cradle: collars top and bottom, three straps over the bulb, the two feed ports
    chitin.push(torus(0.085, 0.03, [GLAND_C[0], 2.87, GLAND_C[2]], [Math.PI / 2, 0, 0]));
    chitin.push(torus(0.075, 0.028, [GLAND_C[0], 2.25, GLAND_C[2]], [Math.PI / 2, 0, 0]));
    chitin.push(tube([[0, 3.02, 0.1], [0, 2.93, 0.1], [0, 2.87, 0.1]], 0.05, 0.06));
    for (const az of [0.5, 2.6, 4.7]) {
      const pts = [];
      for (let k = 0; k <= 6; k++) pts.push(ell(GLAND_C, [GLAND_R[0] * 1.05, GLAND_R[1] * 1.05, GLAND_R[2] * 1.05], 0.2 + k * (Math.PI - 0.4) / 6, az));
      chitin.push(tube(pts, 0.013, 0.013, { radial: 5 }));
    }
    for (const s of [1, -1]) chitin.push(tube([[s * 0.1, 2.44, 0.1], [s * 0.16, 2.41, 0.1], [s * 0.19, 2.37, 0.1]], 0.03, 0.022, { cap: true }));
    // the chute: close under the gland and out over her head (a tall woman's hair pinned up reaches y 2.18 m), then outside
    // the ribs, down and round in front to its mouth over the belt
    bone.push(tube([[0, 2.26, 0.1], [0.2, 2.265, 0.11], [0.44, 2.2, 0.08], [0.64, 1.98, 0], [0.745, 1.65, -0.18], [0.72, 1.35, -0.42], [0.5, 1.16, -0.68], [0.12, 1.09, -0.76], [0, 1.1, -0.75]],
      0.055, 0.05, { radial: 9, knot: 0.22 }));
    bone.push(cyl(0.095, 0.06, 0.08, 12, [0, 1.07, -0.75], [0, 0, 0], true));
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.gland = new THREE.Group();
    v.gland.position.set(GLAND_C[0], GLAND_C[1], GLAND_C[2]);
    v.grp.add(v.gland);
    const near = D._nearGroup(v, v.gland);
    v.coreDv = { uFlow: 0, uI: 1 };
    const core = D._mesh(S.g.sphere, S.m.gland, v.coreDv, v.gland);
    core.scale.set(GLAND_R[0] * 0.9, GLAND_R[1] * 0.9, GLAND_R[2] * 0.9);
    core.renderOrder = 7;
    v.skinDv = { uLL: dev.u.uLL, uTint: rawCol(0.7, 0.6, 0.55), uAlpha: 0.2, uVeinC: rawCol(0.5, 0.05, 0.08), uVein: 0.5,
      uInnerC: rawCol(1.0, 0.45, 0.2), uInner: 0.15, uSeed: dev.seed % 17 };
    D._memb(v, v.skinDv);
    for (const [mat, ro] of [[S.m.membB, 8], [S.m.membF, 9]]) {
      const m = D._mesh(S.g.sphere, mat, v.skinDv, ro === 8 ? near : v.gland);
      m.scale.set(GLAND_R[0], GLAND_R[1], GLAND_R[2]);
      m.renderOrder = ro;
    }
    v.gemDv = { uLL: dev.u.uLL, uColor: hexCol(GEM.gem_quartz), uI: 1 };
    v.gem = D._mesh(S.g.gem, S.m.cryst, v.gemDv, near);
    v.gem.position.set(0, -0.08, 0);
    v.haloDv = { uColor: rawCol(1.0, 0.42, 0.18), uI: 0 };
    v.halo = D._mesh(S.g.quad, S.m.glowSoft, v.haloDv, near);
    v.halo.scale.setScalar(1.05);
    // the cuffs at her wrists and her ankles - two jaws each, a line of light in each jaw - and the four struts that hold
    // them: from the wrists out to the ribs, from the ankles down into the floor behind her heels
    v.cuffs = D._inst(S.g.jaw, S.m.chitin, dev.u, 8, v.att);
    v.seams = D._inst(S.g.jawSeam, S.m.glow, { uColor: dev.u.uGlowC, uI: 0 }, 8, v.att);
    v.seamDv = v.seams.userData.dv;
    v.struts = D._inst(S.g.link, S.m.chitin, dev.u, 4, v.att);
    v.jaws = Array.from({ length: 8 }, () => new THREE.Matrix4());         // (each jaw in the frame of the joint above it)
    v.hold = Array.from({ length: 4 }, () => [new THREE.Vector3(), new THREE.Vector3()]);   // (each strut's two ends there)
    v.held = [1, 1, 1, 1];                                                // (a cuff under her hem: 0, and its strut with it)
    v.fitM = null;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0];
    const on = st.on !== false && st.on !== 0;
    sm.flow += ((on && e ? cl(fin(st.flow, 0.5), 0, 1) : 0) - sm.flow) * (1 - Math.exp(-f.dt * 1.2));
    sm.gem += (cl(fin(st.gem, 0), 0, 1) - sm.gem) * (1 - Math.exp(-f.dt * 2));
    sm.kick = Math.max(0, sm.kick - f.dt * 0.8);                            // (a gem dropped: the gland swells bright, then settles)
    // a slow swell (< 0.7 Hz): pulseStep's step written here (its rate worked out: a number handed to it would be boxed)
    dev.ph = (dev.ph + TAU * Math.min(2, Math.max(0, (0.3 + 0.35 * sm.flow) * dev.look.pulseK)) * f.dt) % (TAU * 1000);
    const pw = (0.78 + 0.22 * Math.sin(dev.ph));
    v.gland.scale.setScalar(1 + 0.03 * Math.sin(dev.ph) + 0.04 * sm.kick);
    v.coreDv.uFlow = sm.flow;
    v.coreDv.uI += glowStep(((0.5 + 0.6 * sm.flow + 0.15 * (e ? 1 : 0) + 0.4 * sm.kick) * pw * dev.glowK) - v.coreDv.uI);
    v.skinDv.uInner += glowStep((0.08 + 0.18 * sm.flow * dev.glowK) - v.skinDv.uInner);
    if (!f.full) return;
    v.haloDv.uI += glowStep(((0.1 + 0.28 * sm.flow + 0.2 * sm.kick) * pw * dev.glowK) - v.haloDv.uI);
    D._face(v.halo, v.gland, f.cam);
    v.gem.visible = sm.gem > 0.01;
    if (v.gem.visible) {
      v.gem.scale.setScalar(0.018 + 0.085 * sm.gem);
      v.gem.rotation.y += f.dt * 0.35;
      if (st.gk !== v.gk) { v.gk = st.gk; setHex(v.gemDv.uColor, (typeof st.gk === 'string' && has(GEM, st.gk) && GEM[st.gk]) || GEM.gem_quartz); }
      v.gemDv.uI = 0.6 + 0.4 * pw;
    }
    const m = D._model(e);
    v.cuffs.visible = v.seams.visible = v.struts.visible = !!m;
    if (!m) return;
    D._raise(m, 0.22 + 0.25 * sm.flow * dev.pwK);
    if (v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m); fitCuffs(m, v); }
    const M = D._m, a = D._v[0], b = D._v[1];
    for (let i = 0; i < 4; i++) {
      const joint = m.j[CUFFS[i]];
      joint.updateWorldMatrix(true, false);
      for (let k = i * 2; k < i * 2 + 2; k++) { M.multiplyMatrices(joint.matrixWorld, v.jaws[k]); v.cuffs.setMatrixAt(k, M); v.seams.setMatrixAt(k, M); }
      a.copy(v.hold[i][0]).applyMatrix4(joint.matrixWorld);
      if (i < 2) D._toWorld(dev, b.copy(i ? STRUT_R : STRUT_L));
      else { b.copy(v.hold[i][1]).applyMatrix4(joint.matrixWorld); b.y = dev.oy + 0.05; }
      if (v.held[i]) D._spanK(M, b, a, STRUT); else M.makeScale(0, 0, 0);
      v.struts.setMatrixAt(i, M);
    }
    v.cuffs.instanceMatrix.needsUpdate = v.seams.instanceMatrix.needsUpdate = v.struts.instanceMatrix.needsUpdate = true;
    v.seamDv.uI += glowStep((0.55 * dev.glowK * (0.85 + 0.15 * Math.sin(f.t * TAU * 0.5))) - v.seamDv.uI);
  },
  onFx(D, dev, v, m) { if (m.kind === 'hollow_gem') dev.sm.kick = 1; },
};

// --- cocoon: the Lithic Cocoon (no pod round her: the coordinator's content-gate decision on WP-18's note 12, audit A3/A4).
// An upright back-shell of ribbed amber resin and chitin behind her, a deep U open at its front and rooted to the floor by
// its tendrils: low behind her legs (a long skirt's flare stands clear in front of it), rising at its sides into two
// shoulder towers beyond her arms, its lips turned forward outside her. Its spine climbs out of the low middle and arches
// back behind her head - clear of it however she tips it back or turns it, and of her hair however it swings - its ribs
// reaching out to the towers, and it ends in a crown of chitin spurs above and behind her head. She stands in the open in
// front of it, her front and her face free and clothed, held by flat resin bands that grow out of the segmented chitin
// tracks on its lips: one low round her hips, one round her shins, and a clamp round each upper arm from the towers -
// each fitted to her (her live model's own geometry, a stand-in's boxes), never through her, never across her chest.
// Nothing of its static body comes near her, her clothes or her hair, at any height, build, mode or feeling her snapshot
// carries (the people suite measures it against person.js's figures and the crowd's). Empty, the bands lie retracted in the
// tracks. The geodes bud from the flanks, the towers and the crown and grow with st.grow and st.cr; the mineral the resin
// draws from her bones creeps over the shell and up the spine in pale veins as they grow; a crack dims its light for a
// moment.
const CO_NOTCH = 0.72;          // the shell's top at its middle: under the lowest a braid or a tail swings behind her
const CO_TOP = 1.88;            // the towers' tops (above the tallest woman's shoulders, beside her head)
const CO_TH = 0.11;             // the shell's thickness
const CO_ZE = 0.2;              // the depth of its lips, where its inner face has turned forward outside her
const CO_TZ = CO_ZE + 0.024;    // the depth of the tracks running up the lips (the bands grow out of them)
const coSS = (a, b, x) => { const t = cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
// the outline's half-width: at its foot outside the widest hem, with room for the lips to turn forward round it; narrowing
// to the hips; widening above into the towers beyond the broadest arms
const coHalfW = (y) => 0.585 - 0.085 * coSS(0.05, 0.72, y) + 0.13 * coSS(0.72, 1.12, y) - 0.02 * coSS(1.5, 1.86, y);
// where she can be (every woman 1.50-1.92 m, slim to the broadest, a long skirt's or a dress's flare, her arms and
// shoulders, with the body language her snapshot carries - measured on person.js's figures): how far to each side the
// inner face stands flat behind her before it turns forward to the lips, and how far back it stands (behind a hem's
// flare below; above, behind her shoulders and arms and the tails or braids that swing back from the sides of a bowed head)
const coClearW = (y) => 0.565 - 0.2 * y + (0.02 + 0.2 * y) * coSS(0.75, 1.1, y);
const coBack = (y) => { const a = 0.455 - 0.196 * y, d = a - 0.39; return 0.5 * (a + 0.39 + Math.sqrt(d * d + 0.0009)); };
// the inner face (toward her) and the outer face
const coZin = (x, y) => { const b = coBack(y); return b - (b - CO_ZE) * coSS(coClearW(y), coHalfW(y), Math.abs(x)); };
const coZout = (x, y) => { const u = x / coHalfW(y); return coZin(x, y) + CO_TH + 0.04 * (1 - Math.min(1, u * u)); };
// the notch between the towers: the shell's top at |x|. Its walls lean out as they rise - clear of a head turning or tipped
// back and of a tail or a braid swinging behind her, at every height; the towers' tops rounded, lower at their outer edges
const CO_WALL = [[0, CO_NOTCH], [0.2, CO_NOTCH], [0.225, 0.8], [0.245, 0.9], [0.27, 1.0], [0.29, 1.12], [0.31, 1.25], [0.33, 1.34],
  [0.355, 1.42], [0.38, 1.52], [0.405, 1.6], [0.43, 1.68], [0.45, 1.76], [0.47, 1.83], [0.5, 1.87], [0.53, CO_TOP], [0.57, CO_TOP],
  [0.61, 1.84], [0.66, 1.74]];
const coTop = (x) => {
  const a = Math.abs(x), W = CO_WALL;
  for (let i = 1; i < W.length; i++) if (a <= W[i][0]) { const p = W[i - 1], q = W[i]; return p[1] + (q[1] - p[1]) * (a - p[0]) / (q[0] - p[0]); }
  return W[W.length - 1][1];
};
// where a tower's inner wall stands at height y (the notch's half-width there)
const coWallX = (y) => { let a = 0.2, b = 0.53; for (let i = 0; i < 26; i++) { const m = 0.5 * (a + b); if (coTop(m) < y) a = m; else b = m; } return b; };
// the spine's path: up the low middle's back, out of it at the notch and arching back behind her head (a 1.92 m woman's
// head tipped back in fear reaches 0.61 m behind her; a bowed head swings a braid or a tail 0.54 m back), to the crest
const CO_SPINE = [[0, 0.24, 0.6], [0, 0.55, 0.555], [0, 0.8, 0.575], [0, 1.0, 0.645], [0, 1.15, 0.685], [0, 1.4, 0.72], [0, 1.65, 0.755],
  [0, 1.86, 0.77], [0, 2.0, 0.745]];
const CO_CROWN = [0, 2.04, 0.725];
// the spine path's depth at height y (its centre line, piecewise straight between its points)
const coSpineZ = (y) => {
  const P = CO_SPINE;
  if (y <= P[0][1]) return P[0][2];
  for (let i = 1; i < P.length; i++) if (y <= P[i][1]) { const a = P[i - 1], b = P[i]; return a[2] + (b[2] - a[2]) * (y - a[1]) / (b[1] - a[1]); }
  return P[P.length - 1][2];
};
// the spine's ribs out to the towers' backs (behind her head and hair: bowed backward, never nearer her than the spine)
const CO_COSTAE = [[1.22, 0.36, 1.16], [1.55, 0.44, 1.49], [1.86, 0.52, 1.8]];
// the crest: seven chitin spurs fanned from the spine's end above and behind her head [dx, dy, dz] of each tip
const CO_SPURS = [[-0.52, 0.2, 0.06], [-0.4, 0.38, 0.03], [-0.2, 0.5, 0.0], [0, 0.56, -0.02], [0.2, 0.5, 0.0], [0.4, 0.38, 0.03], [0.52, 0.2, 0.06]];
// the towers' horns: on from the tracks' tops, up, out and back (far outside her head)
const coHorn = (s) => [[s * 0.636, 1.72, CO_TZ], [s * 0.645, 1.86, 0.26], [s * 0.67, 1.98, 0.34], [s * 0.7, 2.03, 0.46], [s * 0.71, 1.97, 0.55]];
// the geodes' nine sites [x, y, z, out x, out y, out z]: the low flanks and the towers' flanks (on the outer face, budding
// outward and back), the towers' tops and the crest (seeded order: a cocoon's clusters bud where its own seed says)
const coSite = (x, y, ox, oy, oz) => [x, y, coZout(x, y) + 0.005, ox, oy, oz];
const CO_SITES = [coSite(-0.49, 0.4, -0.75, 0.2, 0.6), coSite(0.49, 0.48, 0.75, 0.2, 0.6), coSite(-0.6, 1.08, -1, 0.25, 0.4),
  coSite(0.6, 1.16, 1, 0.25, 0.4), [-0.55, CO_TOP + 0.01, 0.45, -0.45, 0.9, 0.15], [0.55, CO_TOP + 0.01, 0.45, 0.45, 0.9, 0.15],
  [0, 2.11, 0.765, 0, 1, 0.15], [-0.13, 2.09, 0.75, -0.6, 0.75, 0], [0.14, 2.1, 0.76, 0.6, 0.75, 0.05]];
// the pale veins of drawn mineral (bone, revealed with the growth: aT 0 at their roots .. 1 at the geodes): over the
// inner face up the low flanks and the towers, and over the low middle and up the spine's front to the crest
// (a point [x, y] on the inner face, or [x, y, 's'] on the spine's front)
const coVein = (pts) => pts.map((p) => [p[0], p[1], p[2] === 's' ? coSpineZ(p[1]) - 0.062 : coZin(p[0], p[1]) + 0.004]);
const CO_VEINS = [
  coVein([[-0.45, 0.14], [-0.47, 0.4], [-0.5, 0.68], [-0.555, 0.98], [-0.57, 1.33], [-0.56, 1.72]]),
  coVein([[0.43, 0.18], [0.46, 0.45], [0.5, 0.74], [0.56, 1.04], [0.57, 1.4], [0.56, 1.76]]),
  coVein([[-0.14, 0.3], [-0.1, 0.55], [-0.045, 0.7], [-0.02, 0.8, 's'], [-0.03, 1.2, 's'], [-0.05, 1.65, 's'], [-0.09, 1.98, 's']]),
  coVein([[0.13, 0.36], [0.09, 0.6], [0.04, 0.705], [0.02, 0.82, 's'], [0.03, 1.4, 's'], [0.05, 1.8, 's'], [0.1, 2.0, 's']]),
];
// the sheet's columns across (fractions of its half-width): close where the notch's walls rise into the towers and where
// the lips turn forward
const CO_U = [-1, -0.96, -0.91, -0.86, -0.8, -0.74, -0.68, -0.62, -0.56, -0.5, -0.45, -0.415, -0.39, -0.2, 0,
  0.2, 0.39, 0.415, 0.45, 0.5, 0.56, 0.62, 0.68, 0.74, 0.8, 0.86, 0.91, 0.96, 1];
const CO_UF = [-1, -0.94, -0.86, -0.76, -0.66, -0.56, -0.47, -0.415, -0.39, -0.2, 0, 0.2, 0.39, 0.415, 0.47, 0.56, 0.66, 0.76, 0.86, 0.94, 1];
// the top of the sheet's column u: the height where it meets the outline (y = coTop(u * coHalfW(y)))
function coColTop(u) {
  let a = 0, b = 2.2;
  for (let i = 0; i < 40; i++) { const m = 0.5 * (a + b); if (coTop(u * coHalfW(m)) > m) a = m; else b = m; }
  return 0.5 * (a + b);
}
// a thick curved sheet of the shell: its inner face (toward her), its outer face, its sides and its notched top; uv in
// metres (the resin's ribs run across it, one every 0.11 m of height)
function cocoonShellGeo(q = 1) {
  const U = q < 1 ? CO_UF : CO_U, nu = U.length - 1, nv = Math.max(6, Math.round(16 * q)), pos = [], uv = [], idx = [];
  const tops = U.map(coColTop);
  const at = (i, v, outer) => {
    const y = v * tops[i], x = U[i] * coHalfW(y);
    return [x, y, outer ? coZout(x, y) : coZin(x, y)];
  };
  const sheet = (outer) => {
    const o = pos.length / 3;
    for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const p = at(i, j / nv, outer); pos.push(p[0], p[1], p[2]); uv.push(p[0], p[1]); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
      const a = o + j * (nu + 1) + i, b = a + 1, c = a + nu + 1, d = c + 1;
      if (outer) idx.push(a, b, c, b, d, c); else idx.push(a, c, b, b, c, d);
    }
  };
  sheet(false); sheet(true);
  // the rims: the two sides (u -1, u 1) and the top (v 1), inner edge to outer edge
  const rim = (n, P, flip) => {
    const o = pos.length / 3;
    for (let k = 0; k <= n; k++) { const a = P(k, false), b = P(k, true); pos.push(a[0], a[1], a[2], b[0], b[1], b[2]); uv.push(k / n * 2, 0, k / n * 2, CO_TH); }
    for (let k = 0; k < n; k++) { const a = o + k * 2, b = a + 1, c = a + 2, d = a + 3; if (flip) idx.push(a, b, c, b, d, c); else idx.push(a, c, b, b, c, d); }
  };
  rim(nv, (k, outer) => at(0, k / nv, outer), false);
  rim(nv, (k, outer) => at(nu, k / nv, outer), true);
  rim(nu, (k, outer) => at(k, 1, outer), false);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}
// a point on the shell's outer face, lifted off it by `lift`
const coOn = (x, y, lift) => [x, y, coZout(x, y) + lift];

// ---- the bands: one owned geometry of four flat resin ribbons (the hip band, the shin band, the left and the right arm
// clamps), each swept along its path in the device's frame and rewritten in place when the fit or the reach changes
const CO_NB = 4;
const CO_RINGS = [28, 26, 16, 16];
// the band's section [out, up] (units of its half-thickness and half-height): a flat strap, a bead along each edge
const CO_PROF = [[1, 0], [0.9, 0.86], [0.25, 1], [-0.65, 0.92], [-1, 0.45], [-1, -0.45], [-0.65, -0.92], [0.25, -1], [0.9, -0.86]];
const CO_NP = CO_PROF.length;
const CO_PN = CO_PROF.map((p, j) => {                                  // the section's outward normals
  const a = CO_PROF[(j + CO_NP - 1) % CO_NP], b = CO_PROF[(j + 1) % CO_NP], tx = b[0] - a[0], ty = b[1] - a[1], l = Math.hypot(tx, ty) || 1;
  return [ty / l, -tx / l];
});
const CO_PER = (() => { let l = 0; for (let j = 0; j < CO_NP; j++) { const a = CO_PROF[j], b = CO_PROF[(j + 1) % CO_NP]; l += Math.hypot(b[0] - a[0], b[1] - a[1]); } return l; })();
// each band's path runs from where it grows (its root) toward its tip; K: which way its outward side turns from its
// tangent (the hip band and the left clamp go round her clockwise seen from above, the shin band and the right clamp
// the other way)
const CO_K = [-1, 1, -1, 1];
const CO_DENSE = 64;            // points of a band's whole path
const CO_TB = 0.011;            // a band's half-thickness
const CO_GAP = 0.009;           // how far a band keeps off her
const CO_STUB = 0.035;          // what shows of a band retracted into its track
const CO_BEND = 0.12;           // metres of ring spacing a radian of a band's turn is worth
const CO_REACH = [2.2, 1.6];    // seconds for the bands to reach round her / to draw back
// where each band holds her, in skin pixels from her joints: the hips (low on the pelvis, under the elbows of the
// broadest arms), the shins (mid-shin) and the upper arms (below the deltoid, under the lowest a bowed head reaches)
const CO_SLAB = [[1.4, 2.7], [-3.8, -2.6], [-3.3, -2.2], [-3.3, -2.2]];
// scratch for the fit (made once: a fit runs when her figure changes, never in steady state)
const CO_Q = new THREE.Vector3(), CO_M4 = new THREE.Matrix4();
const CO_CA = new Float64Array(36), CO_CB = new Float64Array(36);     // a clipped polygon (12 points)
let CO_VB = new Float32Array(3 * 4096);                               // a mesh's vertices in the device's frame
const CO_BOX = [[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]];
const CO_FACES = [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6], [0, 4, 5], [0, 5, 1], [3, 2, 6], [3, 6, 7], [0, 3, 7], [0, 7, 4], [1, 5, 6], [1, 6, 2]];
const CO_HOLD = { k: 'cocoon', m: 'endure', sg: 0, sa: 0, ey: 1, at: null, f: 0, s: 0, sp: NaN, kick: null, ka: -1 };

// the bands' geometry for a device (its own: freed with it)
function coBandGeo() {
  let nv = 0, ni = 0;
  for (let b = 0; b < CO_NB; b++) { nv += CO_RINGS[b] * (CO_NP + 1); ni += (CO_RINGS[b] - 1) * CO_NP * 6; }
  const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), uv = new Float32Array(nv * 2), idx = new Uint16Array(ni);
  let o = 0, ii = 0;
  for (let b = 0; b < CO_NB; b++) {
    const R = CO_RINGS[b], ring = CO_NP + 1, flip = CO_K[b] > 0;
    for (let i = 0; i + 1 < R; i++) for (let j = 0; j < CO_NP; j++) {
      const a = o + i * ring + j, bb = a + 1, c = a + ring, d = c + 1;
      if (flip) { idx[ii++] = a; idx[ii++] = c; idx[ii++] = bb; idx[ii++] = bb; idx[ii++] = c; idx[ii++] = d; }
      else { idx[ii++] = a; idx[ii++] = bb; idx[ii++] = c; idx[ii++] = bb; idx[ii++] = d; idx[ii++] = c; }
    }
    o += R * ring;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('normal', new THREE.BufferAttribute(nor, 3).setUsage(THREE.DynamicDrawUsage));
  g.setAttribute('uv', new THREE.BufferAttribute(uv, 2).setUsage(THREE.DynamicDrawUsage));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, 1, 0), 3);
  return g;
}
// Sutherland-Hodgman: the points of polygon A (n of them) on the kept side of a plane (axis 0 x, 1 y, 2 z; sg 1 keeps
// >= v, -1 keeps <= v) into B; their count
function coClip(A, n, B, axis, sg, v) {
  let m = 0;
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n, ai = i * 3, aj = j * 3, da = sg * (A[ai + axis] - v), db = sg * (A[aj + axis] - v);
    if (da >= 0 && m < 12) { B[m * 3] = A[ai]; B[m * 3 + 1] = A[ai + 1]; B[m * 3 + 2] = A[ai + 2]; m++; }
    if ((da >= 0) !== (db >= 0) && m < 12) {
      const t = da / (da - db);
      B[m * 3] = A[ai] + (A[aj] - A[ai]) * t; B[m * 3 + 1] = A[ai + 1] + (A[aj + 1] - A[ai + 1]) * t; B[m * 3 + 2] = A[ai + 2] + (A[aj + 2] - A[ai + 2]) * t;
      m++;
    }
  }
  return m;
}
// one triangle (three points of P from offsets i0, i1, i2) into each band's slab (the bands in `mask`, a bit a band):
// the extents of what lies in it
function coTri(Bd, P, i0, i1, i2, mask) {
  const y0 = Math.min(P[i0 + 1], P[i1 + 1], P[i2 + 1]), y1 = Math.max(P[i0 + 1], P[i1 + 1], P[i2 + 1]);
  for (let b = 0; b < CO_NB; b++) {
    const s0 = Bd.sy0[b], s1 = Bd.sy1[b];
    if (!(mask & (1 << b)) || y1 < s0 || y0 > s1) continue;
    const A = CO_CA, C = CO_CB;
    A[0] = P[i0]; A[1] = P[i0 + 1]; A[2] = P[i0 + 2]; A[3] = P[i1]; A[4] = P[i1 + 1]; A[5] = P[i1 + 2]; A[6] = P[i2]; A[7] = P[i2 + 1]; A[8] = P[i2 + 2];
    let n = coClip(A, 3, C, 1, 1, s0);
    if (n < 1) continue;
    n = coClip(C, n, A, 1, -1, s1);
    if (n < 1) continue;
    let Q = A;
    if (b >= 2) { n = coClip(A, n, C, 0, b === 2 ? -1 : 1, b === 2 ? -Bd.xin : Bd.xin); Q = C; if (n < 1) continue; }
    const o = b * 4, E = Bd.ext;
    for (let k = 0; k < n; k++) {
      const x = Q[k * 3], z = Q[k * 3 + 2];
      if (x < E[o]) E[o] = x; if (x > E[o + 1]) E[o + 1] = x; if (z < E[o + 2]) E[o + 2] = z; if (z > E[o + 3]) E[o + 3] = z;
    }
    Bd.cnt[b]++;
  }
}
// her live model's every mesh, triangle by triangle, in the device's frame (a fit's scan: module state, no closure made)
let CO_SD = null, CO_SDEV = null, CO_SBD = null;
function coScanMesh(o) {
  if (!o.isMesh || !o.geometry || !o.geometry.attributes.position) return;
  const pa = o.geometry.attributes.position, n = pa.count, ix = o.geometry.index;
  if (CO_VB.length < n * 3) CO_VB = new Float32Array(n * 3 + 3072);
  const P = CO_VB, D = CO_SD, dev = CO_SDEV;
  for (let i = 0; i < n; i++) {
    CO_Q.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld);
    D._toLocal(dev, CO_Q, CO_Q);
    P[i * 3] = CO_Q.x; P[i * 3 + 1] = CO_Q.y; P[i * 3 + 2] = CO_Q.z;
  }
  const nt = ix ? ix.count / 3 : n / 3;
  for (let t = 0; t < nt; t++) {
    const a = ix ? ix.getX(t * 3) : t * 3, b = ix ? ix.getX(t * 3 + 1) : t * 3 + 1, c = ix ? ix.getX(t * 3 + 2) : t * 3 + 2;
    coTri(CO_SBD, P, a * 3, b * 3, c * 3, 15);
  }
}
// a stand-in's boxes (standins.js's Figure, posed in the cocoon at the seat) into the slabs in `only` (a bit a band)
function coScanFigure(Bd, F, only) {
  const T = F.boxes, P = CO_VB;
  for (let k = 0; k < T.length / 7; k++) {
    const j = T[k * 7], M = F.J[j];
    if (!M || j === 5) continue;                                       // (the head and its hair: never in a band's way)
    for (let c = 0; c < 8; c++) {
      const s = CO_BOX[c];
      CO_Q.set(T[k * 7 + 1] + s[0] * T[k * 7 + 4] / 2, T[k * 7 + 2] + s[1] * T[k * 7 + 5] / 2, T[k * 7 + 3] + s[2] * T[k * 7 + 6] / 2).applyMatrix4(M);
      P[c * 3] = CO_Q.x; P[c * 3 + 1] = CO_Q.y; P[c * 3 + 2] = CO_Q.z;
    }
    for (let f = 0; f < 12; f++) { const q = CO_FACES[f]; coTri(Bd, P, q[0] * 3, q[1] * 3, q[2] * 3, only); }
  }
}
// standins.js's Figure posed in the cocoon at the seat (the tile's g.sc when it has one), for the look `str` (a tile look,
// or null: the default woman)
function coPose(Bd, dev, str) {
  const F = Bd.fig, sc = dev.g && Array.isArray(dev.g.sc) ? dev.g.sc[0] : null, st = KIND.cocoon.seats[0];
  F.reset(parseLook(str, dev.key + '#0'), 0);
  if (Array.isArray(sc) && sc.length >= 4 && Number.isFinite(sc[1])) F.world.makeTranslation(0, sc[1], 0);
  else F.world.makeTranslation(st[0], st[1], st[2]);
  F.pose(CO_HOLD, 0);
  return F;
}
// a quadratic Bezier (or a line: the control at its middle) from (ax, az) by (cx, cz) to (bx, bz) into the dense path
// from point k0 to k1 (inclusive)
function coBez(Bd, b, k0, k1, ax, az, cx, cz, bx, bz) {
  const D = Bd.dense, y = Bd.y[b];
  for (let k = k0; k <= k1; k++) {
    const t = k1 > k0 ? (k - k0) / (k1 - k0) : 1, u = 1 - t, o = (b * CO_DENSE + k) * 3;
    D[o] = u * u * ax + 2 * u * t * cx + t * t * bx; D[o + 1] = y; D[o + 2] = u * u * az + 2 * u * t * cz + t * t * bz;
  }
}
// a quarter circle about (cx, cz), radius r, from angle a0 to a1 (radians from +x toward +z)
function coArc(Bd, b, k0, k1, cx, cz, r, a0, a1) {
  const D = Bd.dense, y = Bd.y[b];
  for (let k = k0; k <= k1; k++) {
    const t = k1 > k0 ? (k - k0) / (k1 - k0) : 1, a = a0 + (a1 - a0) * t, o = (b * CO_DENSE + k) * 3;
    D[o] = cx + r * Math.cos(a); D[o + 1] = y; D[o + 2] = cz + r * Math.sin(a);
  }
}
// a band's path from its fitted extents: a wrap round her (the hip and shin bands) from one track to the other, or a clamp
// from its tower round the outside and the front of her upper arm to a tip short of her chest - each kept GAP + its half-
// thickness off her section's box, its corners rounded by exactly that (so nothing of her is ever inside it)
function coPath(Bd, b) {
  const E = Bd.ext, o4 = b * 4, off = CO_GAP + CO_TB, x0 = E[o4], x1 = E[o4 + 1], z0 = E[o4 + 2], z1 = E[o4 + 3];
  const F = z0 - off, r = off;
  if (b < 2) {
    // from the left track (the hip band) or the right one (the shin band): out along the flank, forward down her side,
    // across her front, back up the other side into the other track
    const tw = coHalfW(Bd.y[b]) + 0.014, L = x0 - off, R = x1 + off, xa = Math.min(-tw, L), xb = Math.max(tw, R);
    const za = CO_TZ, zs = za - Math.min(0.09, 0.45 * (za - F - r));
    const n = CO_DENSE;   // 0..9 bezier, 10..17 side, 18..23 corner, 24..39 front, 40..45 corner, 46..53 side, 54..63 bezier
    if (b === 0) {
      coBez(Bd, b, 0, 9, xa, za, L, za, L, zs); coBez(Bd, b, 10, 17, L, zs - (zs - F - r) / 8, L, (zs + F + r) / 2, L, F + r);
      coArc(Bd, b, 18, 23, L + r, F + r, r, Math.PI, Math.PI * 1.5); coBez(Bd, b, 24, 39, L + r + (R - L - 2 * r) / 16, F, (L + R) / 2, F, R - r, F);
      coArc(Bd, b, 40, 45, R - r, F + r, r, Math.PI * 1.5, Math.PI * 2); coBez(Bd, b, 46, 53, R, F + r + (zs - F - r) / 8, R, (zs + F + r) / 2, R, zs);
      coBez(Bd, b, 54, n - 1, R, zs + 0.001, R, za, xb, za);
    } else {
      coBez(Bd, b, 0, 9, xb, za, R, za, R, zs); coBez(Bd, b, 10, 17, R, zs - (zs - F - r) / 8, R, (zs + F + r) / 2, R, F + r);
      coArc(Bd, b, 18, 23, R - r, F + r, r, 0, -Math.PI / 2); coBez(Bd, b, 24, 39, R - r - (R - L - 2 * r) / 16, F, (L + R) / 2, F, L + r, F);
      coArc(Bd, b, 40, 45, L + r, F + r, r, -Math.PI / 2, -Math.PI); coBez(Bd, b, 46, 53, L, F + r + (zs - F - r) / 8, L, (zs + F + r) / 2, L, zs);
      coBez(Bd, b, 54, n - 1, L, zs + 0.001, L, za, xa, za);
    }
  } else {
    // from its tower: forward round the outside of her upper arm, across its front, inward to a tip clear of her chest
    const s = b === 2 ? -1 : 1, O = s > 0 ? x1 + off : x0 - off, I = s * Bd.xin;
    const xr = s * Math.max(coHalfW(Bd.y[b]) + 0.002, s * O), zr = CO_TZ, zs = zr - Math.min(0.08, 0.45 * (zr - F - r));
    const n = CO_DENSE;   // 0..15 bezier, 16..27 side, 28..35 corner, 36..63 front to the tip
    coBez(Bd, b, 0, 15, xr, zr, O, zr, O, zs);
    coBez(Bd, b, 16, 27, O, zs - (zs - F - r) / 12, O, (zs + F + r) / 2, O, F + r);
    if (s > 0) coArc(Bd, b, 28, 35, O - r, F + r, r, 0, -Math.PI / 2); else coArc(Bd, b, 28, 35, O + r, F + r, r, Math.PI, Math.PI * 1.5);
    const xf = O - s * r, step = (xf - I) / 28;
    coBez(Bd, b, 36, n - 1, xf - step, F, (xf - step + I) / 2, F, I, F);
  }
  // its length along the way, and a length weighted by how much it turns (the rings are spaced evenly in that: close in
  // its bends, so the ribbon follows a corner rounded only GAP + its half-thickness off her and never cuts it)
  const D = Bd.dense, C = Bd.cum, Wc = Bd.wcum, o = b * CO_DENSE;
  let L = 0, Wt = 0;
  C[o] = 0; Wc[o] = 0;
  for (let k = 1; k < CO_DENSE; k++) {
    const a = (o + k - 1) * 3, c = a + 3, ds = Math.hypot(D[c] - D[a], D[c + 2] - D[a + 2]);
    let turn = 0;
    if (k >= 2) {
      const z = a - 3, ux = D[a] - D[z], uz = D[a + 2] - D[z + 2], vx = D[c] - D[a], vz = D[c + 2] - D[a + 2];
      if ((ux * ux + uz * uz) > 1e-12 && ds > 1e-6) turn = Math.abs(Math.atan2(ux * vz - uz * vx, ux * vx + uz * vz));
    }
    L += ds; Wt += ds + CO_BEND * turn;
    C[o + k] = L; Wc[o + k] = Wt;
  }
  Bd.len[b] = L;
}
// the fit: who the bands hold - her live model (its own triangles, every piece she wears), or a stand-in's boxes (the
// tile's look: standins.js's Figure in the cocoon pose), or (empty, never fitted) the default woman - her joints for the
// bands' heights, her section in each band's slab, the four paths
function coFit(D, dev, v, m, lk) {
  const Bd = v.bands;
  let s, hipsY, kneeY, shY, chestW;
  if (m) {
    const j = m.j;
    s = m.s; chestW = m.B.chestW;
    hipsY = D._toLocal(dev, j.hips.getWorldPosition(CO_Q), CO_Q).y;
    kneeY = j.kneeL ? D._toLocal(dev, j.kneeL.getWorldPosition(CO_Q), CO_Q).y : hipsY - m.B.thighLen * s;
    shY = j.shoulderL ? D._toLocal(dev, j.shoulderL.getWorldPosition(CO_Q), CO_Q).y : hipsY + (m.B.hipsH + m.B.waistH + m.B.chestH - 1.5) * s;
    Bd.hx = j.hips.matrixWorld.elements[12]; Bd.hy = j.hips.matrixWorld.elements[13]; Bd.hz = j.hips.matrixWorld.elements[14];
  } else {
    const F = coPose(Bd, dev, typeof lk === 'string' ? lk : null);
    s = F.M.s; chestW = F.M.B.chestW;
    hipsY = F.J[1].elements[13]; kneeY = F.J[12].elements[13]; shY = (F.J[6].elements[13] + F.J[7].elements[13]) / 2;
  }
  for (let b = 0; b < CO_NB; b++) {
    const hy = b === 0 ? hipsY : b === 1 ? kneeY : shY;
    Bd.sy0[b] = hy + CO_SLAB[b][0] * s; Bd.sy1[b] = hy + CO_SLAB[b][1] * s;
    Bd.y[b] = (Bd.sy0[b] + Bd.sy1[b]) / 2; Bd.hb[b] = (Bd.sy1[b] - Bd.sy0[b]) / 2;
    Bd.ext[b * 4] = Infinity; Bd.ext[b * 4 + 1] = -Infinity; Bd.ext[b * 4 + 2] = Infinity; Bd.ext[b * 4 + 3] = -Infinity;
    Bd.cnt[b] = 0;
  }
  Bd.xin = (chestW / 2 + 0.6) * s;                                       // her chest's side and its clothes, and a little more
  if (m && m.group) {
    CO_SD = D; CO_SDEV = dev; CO_SBD = Bd;
    m.group.traverse(coScanMesh);
    CO_SD = CO_SDEV = CO_SBD = null;
  }
  let missing = 0;
  for (let b = 0; b < CO_NB; b++) if (!Bd.cnt[b]) missing |= 1 << b;
  if (missing) {
    // (no triangles of hers in a slab - a stand-in, or a model with no meshes: the Figure's boxes, of her height when the
    // model has one)
    const F = m ? coPose(Bd, dev, lookString({ skin: 0, hair: 0, hl: 0, top: 0, sl: 2, bot: 0, bk: 0, shoe: 0, b: 0, seed: 0,
      h: Math.round(cl(fin(m.dims && m.dims.H, 1.65), 1.4, 2.0) * 100) })) : Bd.fig;
    coScanFigure(Bd, F, missing);
  }
  for (let b = 0; b < CO_NB; b++) {
    const o = b * 4;
    if (!(Bd.ext[o] < Bd.ext[o + 1])) { Bd.ext[o] = b === 3 ? Bd.xin : -0.2; Bd.ext[o + 1] = b === 2 ? -Bd.xin : 0.2; Bd.ext[o + 2] = -0.12; Bd.ext[o + 3] = 0.12; }
    coPath(Bd, b);
  }
  Bd.fitted = true;
  Bd.wrote = -1;
}
// the four ribbons written along their paths as far as they reach (ext 0: retracted, a stub at the track; 1: round her)
function coWrite(Bd, ext) {
  const P = Bd.pos, N = Bd.nor, U = Bd.uvA, Dn = Bd.dense, C = Bd.cum;
  let v = 0;
  for (let b = 0; b < CO_NB; b++) {
    const R = CO_RINGS[b], L = Bd.len[b], hb = Bd.hb[b], k = CO_K[b], base = b * CO_DENSE, Wc = Bd.wcum;
    const reach = CO_STUB + (L - CO_STUB) * ext, dock = b < 2 ? coSS(0.93, 1, ext) : 0;
    // the weighted length at its reach; each ring at its share of that, back to a length along the path
    let kr = 0;
    while (kr < CO_DENSE - 2 && C[base + kr + 1] < reach) kr++;
    const cr0 = C[base + kr], cr1 = C[base + kr + 1];
    const wReach = Wc[base + kr] + (Wc[base + kr + 1] - Wc[base + kr]) * (cr1 > cr0 ? cl((reach - cr0) / (cr1 - cr0), 0, 1) : 0);
    let seg = 0, sw = 0;
    for (let i = 0; i < R; i++) {
      const wt = wReach * i / (R - 1);
      while (sw < CO_DENSE - 2 && Wc[base + sw + 1] < wt) sw++;
      const w0 = Wc[base + sw], w1 = Wc[base + sw + 1];
      const sv = Math.min(reach, C[base + sw] + (C[base + sw + 1] - C[base + sw]) * (w1 > w0 ? cl((wt - w0) / (w1 - w0), 0, 1) : 0));
      while (seg < CO_DENSE - 2 && C[base + seg + 1] < sv) seg++;
      const c0 = C[base + seg], c1 = C[base + seg + 1], t = c1 > c0 ? cl((sv - c0) / (c1 - c0), 0, 1) : 0;
      const a = (base + seg) * 3, bq = a + 3;
      const px = Dn[a] + (Dn[bq] - Dn[a]) * t, py = Dn[a + 1], pz = Dn[a + 2] + (Dn[bq + 2] - Dn[a + 2]) * t;
      let tx = Dn[bq] - Dn[a], tz = Dn[bq + 2] - Dn[a + 2];
      const tl = Math.sqrt(tx * tx + tz * tz) || 1;
      tx /= tl; tz /= tl;
      const nx = -tz * k, nz = tx * k;                                  // its outward side, level
      // flared where it grows out of the track (and, reaching all the way, where it docks in the other one); tapering to
      // its tip while it grows round her (a clamp always ends in a tip)
      const fromRoot = sv, toTip = reach - sv;
      // (its inner face, toward her, keeps to the path less its half-thickness - only the tip's taper moves it; the flares
      // and a ridge every 7.5 cm swell its outer face alone: a segmented strap)
      const taper = (1 - dock) * (0.3 + 0.7 * coSS(0, 0.05, toTip)) + dock;
      const flare = 1 + 0.45 * (1 - coSS(0, 0.06, fromRoot)) + dock * 0.45 * (1 - coSS(0, 0.06, toTip));
      const rid = Math.cos(TAU * sv / 0.075), ridge = rid > 0 ? rid * rid * rid * rid * rid * rid : 0;
      const tb = CO_TB * taper, to = tb * flare * (1 + 0.32 * ridge), hh = hb * (0.75 + 0.25 * taper);
      for (let j = 0; j <= CO_NP; j++) {
        const p = CO_PROF[j % CO_NP], q = CO_PN[j % CO_NP], o3 = v * 3, o2 = v * 2, t = p[0] > 0 ? to : tb;
        P[o3] = px + nx * p[0] * t; P[o3 + 1] = py + p[1] * hh; P[o3 + 2] = pz + nz * p[0] * t;
        const ny = q[1] * tb / Math.max(1e-4, hh), nl = Math.sqrt(q[0] * q[0] + ny * ny) || 1;
        N[o3] = nx * q[0] / nl; N[o3 + 1] = ny / nl; N[o3 + 2] = nz * q[0] / nl;
        U[o2] = j / CO_NP * CO_PER * (CO_TB + hb); U[o2 + 1] = sv;
        v++;
      }
    }
  }
  const g = Bd.geo;
  g.attributes.position.needsUpdate = true; g.attributes.normal.needsUpdate = true; g.attributes.uv.needsUpdate = true;
  Bd.wrote = ext;
}
// is the cocoon holding someone (a live woman, or the tile's stand-in)?
const coHeld = (dev, e) => !!e || (dev.occ.length > 0 && dev.occ[0] !== null && dev.occ[0] !== undefined && dev.occ[0] !== false);
// the bands' frame: whom they hold (a fit when that changes, again as her pose settles, and when she has moved), how far
// they reach (growing round her as she is put in, drawing back into the tracks when she is gone), rewritten as they move
function coBands(D, dev, v, f, e) {
  const Bd = v.bands, held = coHeld(dev, e);
  const m = held ? D._model(e) : null;
  if (m) {
    const mw = m.j.hips.matrixWorld.elements;
    Bd.settle += f.dt;
    const moved = Math.abs(mw[12] - Bd.hx) + Math.abs(mw[13] - Bd.hy) + Math.abs(mw[14] - Bd.hz) > 0.03;
    if (Bd.src !== m || Bd.srcB !== m.B) { Bd.src = m; Bd.srcB = m.B; Bd.srcLk = null; Bd.settle = 0; Bd.n = 0; coFit(D, dev, v, m, null); }
    else if ((Bd.n === 0 && Bd.settle > 0.5) || (Bd.n === 1 && Bd.settle > 1.2) || moved) { Bd.n++; coFit(D, dev, v, m, null); }
  } else if (held) {
    const lk = dev.lk.length && typeof dev.lk[0] === 'string' ? dev.lk[0] : '';
    if (Bd.src !== null || Bd.srcLk !== lk || Bd.srcF !== dev.f || !Bd.fitted) { Bd.src = null; Bd.srcB = null; Bd.srcLk = lk; Bd.srcF = dev.f; coFit(D, dev, v, null, lk || null); }
  } else if (!Bd.fitted) coFit(D, dev, v, null, null);
  // how far they reach: eased both ways (seconds CO_REACH), the first frame of a device built round her already there
  const want = held ? 1 : 0;
  if (Bd.first) { Bd.first = false; Bd.ph = want; }
  else if (Bd.ph !== want) Bd.ph = want > Bd.ph ? Math.min(1, Bd.ph + f.dt / CO_REACH[0]) : Math.max(0, Bd.ph - f.dt / CO_REACH[1]);
  const ext = coSS(0, 1, Bd.ph);
  if (Bd.wrote !== ext) coWrite(Bd, ext);
  return m;
}
KIND.cocoon = {
  at: [0, 1.05, 0.12],
  tier: 'standard', batch: true, far: true, ownGlow: true,
  seats: [[0, 0.0625, 0, 0]], pose: 'cocoon', standin: { on: 'endure', off: 'endure', night: 'doze', mix: [['claustro', 0.2], ['despair', 0.1]] },
  demo: { st: { grow: 0.7, cr: 7 }, occ: 1 }, reads: ['grow', 'cr'],
  view: [1.15, 3.9, 0.1, 0.55, 2.4], detail: [0, 1.0, 0.02, 2.0, 0.35, 0.1], cam: [4.4, 1.6, -0.1],
  beacons: [[0, 1.0, 0.42, 1.0, BEACON.resin, (d) => (0.4 + 0.5 * d.sm.grow) * d.glowK], [0, 2.2, 0.76, 0.6, BEACON.resin, (d) => 0.5 * d.sm.grow * d.glowK]],
  pick: [[-0.7, 0, -0.4, 0.7, 2.62, 0.92]],
  budget: { draws: 4, drawsFar: 2, tris: 13500 },
  parts(q) {
    const far = q < 1, hero = q >= 0.7;
    const resin = [], chitin = [], bone = [], cart = far ? bone : [], sinew = far ? chitin : [], glow = [];
    // the back-shell: one thick sheet of ribbed resin behind her, a U open at its front, its foot on the floor
    resin.push(cocoonShellGeo(q));
    // ribs of chitin round its back, clasping its lips (the shell's bones, holding the resin): three round the low middle,
    // three round each tower
    const rib = (y, x0, x1, endL, endR) => {
      const pts = [];
      if (endL) pts.push([x0 + 0.03, y + 0.01, coZin(x0 + 0.03, y) - 0.006], [x0 - 0.016, y + 0.006, CO_ZE + 0.03]);
      for (let k = 0; k <= 8; k++) { const x = x0 + (x1 - x0) * k / 8; pts.push(coOn(x, y - 0.012 * Math.sin(k / 8 * Math.PI), 0.012)); }
      if (endR) pts.push([x1 + 0.016, y + 0.006, CO_ZE + 0.03], [x1 - 0.03, y + 0.01, coZin(x1 - 0.03, y) - 0.006]);
      chitin.push(sweep(pts, (t) => 0.034 * (0.78 + 0.22 * Math.sin(Math.PI * t)), { profile: FLAT(0.32), up: [0, 1, 0], radial: hero ? 6 : 4, segs: hero ? 10 : 5, cap: true, q }));
    };
    for (const y of [0.2, 0.42, 0.62]) rib(y, -coHalfW(y), coHalfW(y), true, true);
    for (const y of far ? [1.1, 1.55] : [1.05, 1.35, 1.62]) for (const s of [-1, 1]) { const w = coHalfW(y), x0 = coWallX(y) + 0.012; rib(y, s < 0 ? -w : x0, s < 0 ? -x0 : w, s < 0, s > 0); }
    // the tracks: a knuckled chitin conduit up each lip (the bands' roots in it), running on into the tower's horn; a seam
    // of the hive's light in the groove beside it, on the inner face
    for (const s of [-1, 1]) {
      const pts = [];
      for (let k = 0; k <= 10; k++) { const y = 0.05 + 1.67 * k / 10; pts.push([s * (coHalfW(y) + 0.014), y, CO_TZ]); }
      chitin.push(tube(pts, 0.029, 0.025, { radial: 7, knot: 0.11, cap: true }));
      chitin.push(sweep(coHorn(s), (t) => 0.028 * (1 - 0.82 * Math.pow(t, 0.9)), { radial: hero ? 8 : 5, segs: hero ? 12 : 5, cap: true, q, knot: hero ? 0.09 : 0 }));
      if (!far) glow.push(tube(pts.map((p) => { const x = p[0] - s * 0.026; return [x, p[1], coZin(x, p[1]) - 0.003]; }), 0.0045, 0.0045, { radial: 3, cap: true }));
      // the tower's crest: a knot of bone where the track turns into the horn
      bone.push(boneKnot([s * 0.625, 1.75, 0.25], 0.05, { seed: s > 0 ? 7 : 9, lobes: 5, q: q * 0.6 }));
      // the foot: the low middle's root flaring into the floor behind her
      chitin.push(rootFlare([s * 0.3, 0, 0.53], [0, 1, 0], 0.07, { h: 0.22, spread: 2.4, roots: 0, seg: 12, nv: 6, q }));
      // spines down the tower's outer edge, raking back (the shell's own dorsal row)
      for (let k = 0; k < (far ? 2 : 4); k++) {
        const y = 0.95 + 0.21 * k * (far ? 2 : 1), w = coHalfW(y), z = CO_ZE + 0.07, len = 0.09 + 0.03 * Math.sin(k * 1.7);
        chitin.push(sweep([[s * (w + 0.02), y, z], [s * (w + 0.06), y + 0.02, z + len * 0.6], [s * (w + 0.08), y + 0.035, z + len]], (t) => 0.016 * (1 - 0.85 * t),
          { radial: hero ? 5 : 3, segs: hero ? 4 : 2, cap: true, q }));
      }
    }
    // the spine: a dark ringed core of chitin threaded through vertebrae of bone (their processes raking back, away from
    // her; the vertebrae, not the core, are what the eye reads), a ligament of sinew down their backs; where it leaves the
    // low middle at the notch a flat plate of bone welds it to the notch's floor (seen through the open notch it reads as a
    // joint, not a bulb), clamped where it rises free and again higher (the clamps' lugs to its sides)
    chitin.push(ribTube(CO_SPINE, (t) => 0.048 * (1 - 0.3 * t), { ribs: 7, ribAmp: 0.16, radial: hero ? 6 : 4, q, cap: true }));
    bone.push(vertebralArch(CO_SPINE, { pitch: 0.28, vert: { r: 0.086 }, scale: (t) => 1.1 - 0.35 * t, back: [0, 0, 1], q: Math.min(q, 0.6) }));
    sinew.push(sweep(CO_SPINE.map((p) => [p[0], p[1], p[2] + 0.11]), 0.012, { radial: 4, segs: hero ? 10 : 4, cap: true, q }));
    bone.push(boneKnot([0, CO_NOTCH + 0.005, 0.53], 0.075, { seed: 13, lobes: 7, sx: 2.0, sy: 0.4, sz: 1.2, q: q * 0.7 }));
    if (!far) bone.push(boneClamp(CO_SPINE, 0.32, 0.06, { q: Math.min(q, 0.6), up: [0, 0, 1] }));
    bone.push(boneClamp(CO_SPINE, 0.62, 0.05, { q: Math.min(q, 0.6), up: [0, 0, 1] }));
    if (hero) sinew.push(tendonWrap(CO_SPINE, 0.06, 0.16, 0.06, { turns: 2, q }));
    // its ribs: flat bands of bone leaving the spine's sides, drooping and bowing back behind her head and hair as a
    // ribcage's do, curving forward at last into the towers' backs and grown into them
    for (const [ys, xt, yt] of CO_COSTAE) for (const s of [-1, 1]) {
      const zs = coSpineZ(ys), zt = coZout(s * xt, yt);
      const pts = [[s * 0.05, ys, zs], [s * 0.16, ys - 0.025, zs + 0.035], [s * 0.55 * xt, ys - 0.07, zs + 0.02], [s * (xt - 0.05), yt - 0.02, zt + 0.05],
        [s * (xt + 0.02), yt - 0.03, zt - 0.02]];
      bone.push(sweep(pts, (t) => 0.022 * (1 - 0.45 * t), { profile: FLAT(0.42), up: [0, 1, 0], radial: hero ? 6 : 4, segs: hero ? 12 : 4, cap: true, q }));
    }
    // the crest: the spine's end splayed into seven chitin spurs fanned above and behind her head, a web of cartilage
    // between their roots, a plate of bone where they meet (flat: no knob)
    bone.push(boneKnot(CO_CROWN, 0.06, { seed: 21, lobes: 6, sx: 1.7, sy: 0.6, sz: 0.7, q: q * 0.7 }));
    const c = CO_CROWN, spur = [];
    CO_SPURS.forEach(([dx, dy, dz], k) => {
      const p = [[c[0] + dx * 0.12, c[1] + dy * 0.12, c[2]], [c[0] + dx * 0.5, c[1] + dy * 0.55, c[2] + 0.04 + dz * 0.5], [c[0] + dx, c[1] + dy, c[2] + 0.06 + dz]];
      spur.push(p);
      chitin.push(sweep(p, (t) => (k === 3 ? 0.04 : 0.036) * (1 - 0.9 * Math.pow(t, 0.8)), { radial: hero ? 6 : 4, segs: hero ? 9 : 4, cap: true, q, aK: k }));
    });
    if (!far) for (let k = 0; k + 1 < spur.length; k++) {
      const a = spur[k], b = spur[k + 1], cut = (p) => [p[0][0], p[0][1], p[0][2]], mid = (p) => [p[0][0] + (p[1][0] - p[0][0]) * 0.9, p[0][1] + (p[1][1] - p[0][1]) * 0.9, p[0][2] + (p[1][2] - p[0][2]) * 0.9];
      cart.push(webbing([cut(a), mid(a)], [cut(b), mid(b)], { nu: 5, nv: 3, sag: 0.025, sagDir: [0, -0.3, 1] }));
    }
    // the floor: tendrils from the low middle's foot gripping the deck round it, behind and beside her (never under her feet
    // or a hem)
    for (let k = 0; k < (far ? 3 : 6); k++) {
      const a = Math.PI * (0.08 + 0.84 * k / ((far ? 3 : 6) - 1)), r0 = 0.3, ca = -Math.cos(a), sa = Math.sin(a);
      const pts = [[ca * r0 * 0.9, 0.05, 0.47 + sa * 0.06], [ca * (r0 + 0.2), 0.03, 0.49 + sa * 0.18], [ca * (r0 + 0.42), 0.012, 0.47 + sa * 0.34], [ca * (r0 + 0.55), 0.004, 0.45 + sa * 0.44]];
      (k % 2 ? sinew : chitin).push(sweep(pts, (t) => 0.034 * (1 - 0.8 * t), { radial: hero ? 6 : 4, segs: hero ? 8 : 4, cap: true, q, up: [0, 1, 0] }));
    }
    return { base: { resin, chitin, bone, cart, sinew, glow } };
  },
  build(D, dev, v) {
    const S = D.S;
    const near = D._nearGroup(v, v.grp);
    v.gdv.uI = 0;
    // the bands (one draw for the four; near only: beyond the full detail a crowd figure stands in for her); their geometry
    // is this device's own
    const geo = coBandGeo();
    if (D._own) D._own.push(geo);
    const bands = D._mesh(geo, S.m.resin, dev.u, near);
    bands.frustumCulled = false;
    v.bands = { geo, mesh: bands, pos: geo.attributes.position.array, nor: geo.attributes.normal.array, uvA: geo.attributes.uv.array,
      dense: new Float32Array(CO_NB * CO_DENSE * 3), cum: new Float32Array(CO_NB * CO_DENSE), wcum: new Float32Array(CO_NB * CO_DENSE), len: new Float32Array(CO_NB),
      ext: new Float64Array(CO_NB * 4), cnt: new Int32Array(CO_NB), sy0: new Float64Array(CO_NB), sy1: new Float64Array(CO_NB),
      y: new Float64Array(CO_NB), hb: new Float64Array(CO_NB), xin: 0.22,
      fig: new Figure(), src: null, srcB: null, srcLk: null, srcF: -1, settle: 0, n: 0, hx: 0, hy: 0, hz: 0, fitted: false, first: true, ph: 0, wrote: -1 };
    // the veins of drawn mineral, revealed up the shell as the geodes grow (their geometry shared by every cocoon)
    if (!S.g.cocoonVeins) S.g.cocoonVeins = mergeX(CO_VEINS.map((p, k) => sweep(p, (t) => 0.011 * (1 - 0.55 * t), { radial: 5, segs: 14, cap: true, aK: k })));
    v.veinDv = { uLL: dev.u.uLL, uGlowC: dev.u.uGlowC, uGlowI: 0.2, uGrow: 0 };
    D._mesh(S.g.cocoonVeins, S.m.mv('bone', 'GROW'), v.veinDv, near);
    // nine cluster sites on the flanks, the towers and the crown, each of four crystals (seeded: the same cocoon in every
    // browser), in an order of the cocoon's own
    const r = seeded(dev.seed);
    v.crystals = D._inst(S.g.crystal, S.m.cryst, { uLL: dev.u.uLL, uColor: rawCol(1, 1, 1), uI: 0.8 }, 36, near, true);
    v.sites = [];
    const order = [0, 1, 2, 3, 4, 5, 6, 7, 8];
    for (let i = order.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)), t = order[i]; order[i] = order[j]; order[j] = t; }
    const n = new THREE.Vector3();
    for (let k = 0; k < 9; k++) {
      const S9 = CO_SITES[order[k]];
      const p = new THREE.Vector3(S9[0] + (r() - 0.5) * 0.03, S9[1] + (r() - 0.5) * 0.06, S9[2] + (r() - 0.5) * 0.03);
      n.set(S9[3], S9[4], S9[5]).normalize();
      const col = setHex(new THREE.Color(), GEODE[Math.floor(r() * GEODE.length)]);
      const xs = [];
      for (let c = 0; c < 4; c++) {
        const d = new THREE.Vector3(n.x + (r() - 0.5) * 0.9, n.y + (r() - 0.3) * 0.8, n.z + (r() - 0.5) * 0.9).normalize();
        xs.push({ q: new THREE.Quaternion().setFromUnitVectors(UP, d), s: 0.55 + r() * 0.6, w: 0.7 + r() * 0.5 });
      }
      v.sites.push({ p, xs, col });
    }
    v.crystals.count = 0;
    v.crN = -1; v.crG = -1;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0];
    sm.grow += (cl(fin(st.grow, 0), 0, 1) - sm.grow) * (1 - Math.exp(-f.dt * 1.5));
    sm.kick = Math.max(0, sm.kick - f.dt * 0.7);                            // (the shell cracked: its light dips, then comes back)
    // the light in its tracks: brighter while it holds someone, a slow swell (0.3 Hz), dimming with the hive's power
    pulseStep(dev, 0.3, f);
    const held = coHeld(dev, e);
    v.gdv.uI += glowStep(((0.3 + 0.45 * (held ? 1 : 0)) * dev.glowK * (1 - 0.5 * sm.kick) * (0.86 + 0.14 * Math.sin(dev.ph))) - v.gdv.uI);
    v.veinDv.uGrow = sm.grow < 0.01 ? 0 : 0.04 + 0.96 * sm.grow;
    const ncr = cl(Math.round(fin(st.cr, 0)), 0, 9), gq = Math.round(sm.grow * 100);
    if (ncr !== v.crN || gq !== v.crG) {                                   // the crystals: as many clusters as st.cr, as big as the growth
      v.crN = ncr; v.crG = gq;
      const M = D._m, sc = D._v[5];
      let i = 0;
      for (let k = 0; k < ncr; k++) {
        const site = v.sites[k], xs = site.xs;
        for (let c = 0; c < xs.length; c++) {
          const x = xs[c], g = (0.035 + 0.11 * sm.grow) * x.s;
          v.crystals.setMatrixAt(i, M.compose(site.p, x.q, sc.set(g * x.w * 0.55, g, g * x.w * 0.55)));
          v.crystals.setColorAt(i, site.col);
          i++;
        }
      }
      v.crystals.count = i;
      v.crystals.instanceMatrix.needsUpdate = true;
      if (v.crystals.instanceColor) v.crystals.instanceColor.needsUpdate = true;
    }
    // the bands round her (or drawn back into the tracks); the light the shell throws on her
    const m = coBands(D, dev, v, f, e);
    if (m) D._raise(m, 0.2 * dev.pwK);
  },
  onFx(D, dev, v, m) { if (m.kind === 'hollow_crack') dev.sm.kick = 1; },
};
// the bands of a cocoon device as drawn (for the tests): each band's height, half-height, length, slab and fitted extents
// [x0, x1, z0, z1] in the device's frame and its path's points; how far they reach; and the ribbons as written (pos: the
// device-frame vertices, band after band, `rings` rings of np + 1 points each - the last a copy of the first)
export function cocoonBands(dev) {
  const Bd = dev && dev.vis && dev.vis.bands;
  if (!Bd) return null;
  const out = [];
  for (let b = 0; b < CO_NB; b++) {
    const pts = [];
    for (let k = 0; k < CO_DENSE; k++) { const o = (b * CO_DENSE + k) * 3; pts.push([Bd.dense[o], Bd.dense[o + 1], Bd.dense[o + 2]]); }
    out.push({ y: Bd.y[b], hb: Bd.hb[b], len: Bd.len[b], ext: Array.from(Bd.ext.slice(b * 4, b * 4 + 4)), slab: [Bd.sy0[b], Bd.sy1[b]], pts });
  }
  return { bands: out, reach: Bd.wrote, xin: Bd.xin, fitted: Bd.fitted, rings: CO_RINGS.slice(), np: CO_NP, pos: Bd.pos };
}

// --- loom: a desk of fused bone and black metal at A+d, graft sleeves over her forearms, tendril-arms above, a tray
const LOOM_EL = ['elbowL', 'elbowR'];
const LOOM_TRAY = [[-0.14, -1.27], [-0.06, -1.33], [0.1, -1.28]];   // where the parts she made lie in the tray
const LOOM_ROOT = [new THREE.Vector3(-0.11, 0.862, -0.75), new THREE.Vector3(0.11, 0.862, -0.75)];   // the sleeves' roots in the desk
const GRAFT = { y1: -2.3, end: 0.35 }, TENDRIL = { r: 0.011 };         // a sleeve's upper edge (skin pixels under her elbow), its lips
// The graft sleeves, closed over what she has on her forearms (girthOf), open below: the hanging pocket of a wide sleeve and
// the tendrils have their room there. v.lip: a point of each sleeve's inner lip (the tendrils start on it, so they never cross
// her arm), v.back: the middle of the back of each hand (the claws hold off it)
function fitGrafts(m, v) {
  const B = m.B, y0 = -B.lowerArm + 1.5, y1 = GRAFT.y1;
  for (let i = 0; i < 2; i++) {
    const h = girthOf(m, LOOM_EL[i], -B.lowerArm - 0.5, y0);
    v.back[i].set(0, -B.lowerArm + 0.9, h.n ? h.z0 : -B.armD / 2);
    const g = girthOf(m, LOOM_EL[i], -B.lowerArm + 0.2, y1, { z1: B.armD / 2 - 0.5 });
    const wx = roundTo(Math.max(-g.x0, g.x1)), zf = roundTo(-g.z0);
    v.graftM[i].makeScale(wx, y1 - y0, zf).setPosition(0, (y0 + y1) / 2, 0);
    v.lip[i].set((i ? -1.07 : 1.07) * wx, y0, zf * GRAFT.end);
  }
}
const LOOM_BASE_V = LOOM_BASES.map((b) => new THREE.Vector3(b[0], b[1], b[2]));
const LOOM_POLE = new THREE.Vector3(0, 0.6, -1), ORIGIN = new THREE.Vector3();
const LOOM_SEG = [null, 1, 2, 3, 4, 5].map((s) => ({ r: 0.034 - 0.004 * s }));   // the arm segments' radii, thinning to the claw
KIND.loom = {
  at: [0, 0.9, -0.5],
  tier: 'standard', batch: true, far: true,
  seats: [[0, 0.625, 0, 0]], pose: 'loom', standin: { on: 'work', off: 'work', night: 'doze', mix: [['sag', 0.15]] },
  demo: { st: { on: 1, tray: 2 }, occ: 1 }, reads: ['on', 'tray'],
  view: [1.0, 3.3, 0.3, 1.25, 2.3], detail: [0, 1.0, -0.4, 1.7, 1.1, 0.45], cam: [4.0, 1.8, -0.2],
  beacons: [[0, 0.95, -1.0, 0.35, 'glow'], [0, 0.9, -1.3, 0.3, 'glow', (d) => (0.3 + 0.2 * Math.min(3, fin(d.st.tray, 0))) * d.glowK]],
  pick: [[-0.54, 0, -1.5, 0.54, 2.1, -0.6]],
  budget: { draws: 3, drawsFar: 1, tris: 4000 },
  parts(q) {
    const far = q < 1;
    const metal = [], bone = [], chitin = far ? metal : [], flesh = far ? bone : [], glow = [];
    // (its near edge a hand's breadth beyond her knees and the pockets of a wide sleeve: a 1.92 m woman's thighs reach z -0.58)
    metal.push(box(0.96, 0.07, 0.8, [0, 0.815, -1.06]));
    bone.push(tube([[-0.49, 0.815, -0.655], [-0.25, 0.82, -0.67], [0, 0.825, -0.675], [0.25, 0.82, -0.67], [0.49, 0.815, -0.655]], 0.04, 0.04, { knot: 0.18, cap: true }));
    bone.push(...pair((s) => tube([[s * 0.48, 0.82, -0.65], [s * 0.5, 0.83, -1.02], [s * 0.48, 0.82, -1.46]], 0.04, 0.04, { knot: 0.2, cap: true })));
    for (const z of [-0.68, -1.4]) bone.push(...pair((s) => tube([[s * 0.42, 0.8, z], [s * 0.47, 0.42, z - 0.03 * Math.sign(z + 1)], [s * 0.41, 0.0, z]], 0.05, 0.035, { knot: 0.16 })));
    chitin.push(cyl(0.16, 0.22, 0.78, 10, [0, 0.39, -1.02]));
    for (const p of LOOM_ROOT) flesh.push(torus(0.07, 0.028, [p.x, p.y, p.z], [Math.PI / 2, 0, 0], 6, 14));   // the sleeves' roots
    // the arch over the desk that the tendril-arms hang from
    bone.push(tube([[-0.5, 0.84, -1.38], [-0.46, 1.65, -1.12], [-0.2, 1.98, -0.9], [0, 2.06, -0.86], [0.2, 1.98, -0.9], [0.46, 1.65, -1.12], [0.5, 0.84, -1.38]],
      0.05, 0.05, { knot: 0.24, radial: 8 }));
    for (const b of LOOM_BASES) chitin.push(sph(0.05, b, [1, 0.8, 1], 8, 6));
    // the tray where parts drop, and what lies in it
    bone.push(box(0.52, 0.025, 0.24, [0, 0.862, -1.3]));
    for (const [w, d, x, z] of [[0.52, 0.02, 0, -1.19], [0.52, 0.02, 0, -1.41], [0.02, 0.24, -0.25, -1.3], [0.02, 0.24, 0.25, -1.3]]) bone.push(box(w, 0.07, d, [x, 0.89, z]));
    if (!far) chitin.push(box(0.08, 0.012, 0.06, [0.17, 0.882, -1.33], [0, 0.3, 0]), box(0.07, 0.012, 0.05, [0.03, 0.882, -1.25], [0, -0.5, 0]));
    // the crown cable's socket
    chitin.push(cyl(0.045, 0.06, 0.1, 10, [0, 0.9, -1.0]));
    if (!far) glow.push(torus(0.04, 0.008, [0, 0.952, -1.0], [Math.PI / 2, 0, 0], 5, 14));
    return { base: { metal, bone, chitin, flesh, glow } };
  },
  build(D, dev, v) {
    // what she has made lies in the tray, glowing faintly (st.tray: how many parts are in it, three shown at most)
    const near = D._nearGroup(v, v.grp);
    v.trayDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.trayParts = D._inst(D.S.g.rod, D.S.m.glow, v.trayDv, 3, near);
    const M = D._m, q = D._q, sc = D._v[5].set(1, 1, 1);
    LOOM_TRAY.forEach(([x, z], i) => { q.setFromEuler(D._e.set(0, 0.4 + x, Math.PI / 2)); v.trayParts.setMatrixAt(i, M.compose(D._v[0].set(x, 0.895, z), q, sc)); });
    v.trayParts.instanceMatrix.needsUpdate = true;
    v.trayParts.count = 0;
    // the sleeves' tendrils into the desk (6), the arms (3 x 5 segments) and their claws (3): one draw; the sleeves: one
    v.ten = D._inst(D.S.g.unitCyl, D.S.m.sinew, dev.u, 24, v.att);
    v.graft = D._inst(D.S.g.graft, D.S.m.bone, dev.u, 2, v.att);
    v.bend = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    v.tips = LOOM_BASES.map(() => ({ p: new THREE.Vector3(), o: new THREE.Vector3(), j: 0, i: -2 }));   // (a claw: where it is, how far from what it works at, its next twitch, which hand)
    v.rt = randTable(dev.seed + 7, 256); v.ri = 0;
    v.hands = [new THREE.Vector3(), new THREE.Vector3()];
    v.graftM = [new THREE.Matrix4(), new THREE.Matrix4()];
    v.lip = [new THREE.Vector3(), new THREE.Vector3()]; v.back = [new THREE.Vector3(), new THREE.Vector3()]; v.fitM = null;
  },
  // (the arms and tendrils are written component by component: a number passed to a call V8 does not inline is a new heap
  // number, and this runs every frame)
  frame(D, dev, v, f) {
    const e = f.occ[0];
    v.trayParts.count = cl(Math.floor(fin(dev.st.tray, 0)), 0, 3);
    v.trayDv.uI += glowStep((0.7 * dev.glowK) - v.trayDv.uI);
    v.ten.visible = f.full; v.graft.visible = false;
    if (!f.full) return;
    const m = D._model(e), M = D._m, t = f.t;
    let n = 0;
    if (m) {
      if (v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m); fitGrafts(m, v); }
      const len = m.B.lowerArm - 1.5 + GRAFT.y1;
      v.graft.visible = true;
      for (let i = 0; i < 2; i++) {
        const el = m.j[LOOM_EL[i]], p = D._v[1], q = D._v[2], root = LOOM_ROOT[i];
        el.localToWorld(v.hands[i].copy(v.back[i]));
        v.graft.setMatrixAt(i, M.multiplyMatrices(el.matrixWorld, v.graftM[i]));
        // three tendrils from the sleeve's inner lip down into its root on the desk
        for (let k = 0; k < 3; k++) {
          p.copy(v.lip[i]); p.y += len * (0.14 + 0.36 * k); el.localToWorld(p);
          q.x = root.x; q.y = root.y; q.z = root.z + 0.035 * (k - 1); D._toWorld(dev, q);
          D._spanK(M, q, p, TENDRIL); v.ten.setMatrixAt(n++, M);
        }
      }
      v.graft.instanceMatrix.needsUpdate = true;
      D._raise(m, 0.18 * dev.pwK);
    }
    // the arms: their claws at work over the backs of her hands (or idle over the tray). A claw keeps its place by the hand
    // it works at - a quick hand carries it along, so it never lags into her - and only the rest is eased: the way from one
    // hand to the other, the slow lift and fall
    const ea = 1 - Math.exp(-f.dt * 6);
    for (let k = 0; k < 3; k++) {
      const base = D._toWorld(dev, D._v[0].copy(LOOM_BASE_V[k]));
      const tip = v.tips[k], tp = tip.p, o = tip.o;
      const want = D._v[1];
      const i = !m ? -1 : k === 0 ? 0 : k === 2 ? 1 : (Math.sin(t * 0.7) > 0 ? 0 : 1);
      const h = i < 0 ? ORIGIN : v.hands[i];
      if (m) { const s = 0.14 + 0.03 * Math.sin(t * 9 + k * 2); want.x = -0.045 * dev.sin; want.y = s; want.z = -0.045 * dev.cos; }
      else {
        const lb = LOOM_BASES[k];
        want.x = lb[0] * 0.8; want.y = 1.12 + 0.05 * Math.sin(t * 0.8 + k); want.z = -1.2 + 0.08 * Math.sin(t * 0.5 + k * 1.7);
        D._toWorld(dev, want);
      }
      if (tip.i === -2) o.copy(want);
      else if (tip.i !== i) { o.x = tp.x - h.x; o.y = tp.y - h.y; o.z = tp.z - h.z; }
      tip.i = i;
      // a twitch: a quick jerk now and then, up and away from her, not a smooth drift (mechanical)
      tip.j -= f.dt;
      if (tip.j <= 0) {
        const R = v.rt;
        let ri = v.ri;
        tip.j = 0.12 + R[ri = (ri + 1) & 255] * 0.4;
        const jx = (R[ri = (ri + 1) & 255] - 0.5) * 0.05, jy = R[ri = (ri + 1) & 255] * 0.04, jz = R[ri = (ri + 1) & 255] * 0.05;
        o.x += jx * dev.cos - jz * dev.sin; o.y += jy; o.z -= jx * dev.sin + jz * dev.cos;
        v.ri = ri;
      }
      o.x += (want.x - o.x) * ea; o.y += (want.y - o.y) * ea; o.z += (want.z - o.z) * ea;
      tp.x = h.x + o.x; tp.y = h.y + o.y; tp.z = h.z + o.z;
      const elbow = D._ik(base, tp, 0.62, 0.62, D._toWorldDir(dev, D._v[7].copy(LOOM_POLE)), D._v[2]);
      // a tendril, not a rod: a bend through the joint, thinning to the claw
      const p0 = v.bend[0], p1 = v.bend[1], ctl = v.bend[2];
      ctl.x = 2 * elbow.x - 0.5 * (base.x + tp.x); ctl.y = 2 * elbow.y - 0.5 * (base.y + tp.y); ctl.z = 2 * elbow.z - 0.5 * (base.z + tp.z);
      p0.copy(base);
      for (let s = 1; s <= 5; s++) {
        const u = s / 5, ca = (1 - u) * (1 - u), cb = 2 * (1 - u) * u, cc = u * u;
        p1.x = ca * base.x + cb * ctl.x + cc * tp.x; p1.y = ca * base.y + cb * ctl.y + cc * tp.y; p1.z = ca * base.z + cb * ctl.z + cc * tp.z;
        D._spanK(M, p0, p1, LOOM_SEG[s]); v.ten.setMatrixAt(n++, M);
        p0.copy(p1);
      }
      const claw = D._v[3];
      let cx = tp.x - ctl.x, cy = tp.y - ctl.y, cz = tp.z - ctl.z;
      const cl = Math.sqrt(cx * cx + cy * cy + cz * cz), ic = cl > 0 ? 0.08 / cl : 0;
      cx *= ic; cy *= ic; cz *= ic;
      claw.x = tp.x + cx; claw.y = tp.y + cy; claw.z = tp.z + cz;
      D._spanM(M, tp, claw, 0.01); v.ten.setMatrixAt(n++, M);
    }
    v.ten.count = n;
    v.ten.instanceMatrix.needsUpdate = true;
  },
};

// --- memory: a bone stalk cupping the chair, the halo whose fine contact filaments rest on her hair (tether.js draws them:
// nothing pierces her), a lens ring before her eyes, a cloud of light with memories. The halo is sized and placed from her
// own head (WP-09's probe: a fixed ring 1.62 m up passed through the heads of women 1.72 m and taller): it hovers just over
// her crown, round enough to clear the head and the hair of any woman 1.50-1.92 m at any turn of the head; nobody held, it
// rests over the empty chair ABOVE every seated head and wider than any, so that when she is put in it comes down onto her
// head - never through it. The stalk leans away behind the chair, climbs behind the farthest her head and its hair ever
// reach and arches high over them to the knuckle the halo's arms hang from (seated, any mode, feeling and hair, in the
// device's frame: a 1.92 m woman's hair reaches z 0.88 m at y 1.26-1.42 m and y 2.0 m, pinned up on her crown 2.07 m; a
// 1.50 m woman's z 0.69 m and y 1.6 m). The hand's fingers open round that same room - the inner two back beside the stalk,
// the outer two out past her shoulders - and its thumb lies low along the chair's side, under her forearm and outside a
// long skirt. D.haloOf(at) tells tether.js where the halo is.
const HALO_PX = 7.0;           // the ring's radius in her head's skin pixels (the hair cap's half diagonal is 6.36)
const HALO_UP = 8.9;           // its height over the head's base, skin pixels (the head is 8 tall, the hair cap's top 8.5)
const POD = [[0, 0.02], [0.04, 0.0], [0.085, -0.06], [0.1, -0.13], [0.085, -0.2], [0.045, -0.245], [0, -0.26]];   // the vine's pod (lathe profile)
const HALO_REST = [0, 2.04, 0.4];   // its place over the empty chair (local metres): its lowest point 0.1 m over the tallest head
const HALO_R0 = 0.44;          // ... and its radius there: wider than any target ring (0.33-0.42 m), so it only ever narrows onto her
const MEM_KN = [0, 2.27, 0.36];     // the knuckle its arms hang from, over her head's middle
// where the three arms hold the ring: straight back, on the stalk's side, and to the front on either side of her brow (none
// to the back sides: buns pinned up there would meet them)
const HALO_RING = [0, 1, 2].map((i) => { const a = Math.PI / 2 + (i - 1) * TAU / 3; return new THREE.Vector3(Math.cos(a), 0, Math.sin(a)); });
const MEM_CLOUD = [0, 2.66, 0.22];  // the cloud of light and memories, over the knuckle
KIND.memory = {
  at: [0, 1.25, 0],
  tier: 'hero', far: true,
  seats: [[0, 0.5, 0, 0]], pose: 'memory', standin: { on: 'engaged', off: 'watch', night: 'doze', mix: [['relive', 0.3]] },
  demo: { st: { on: 1, img: ['town', 'face', 'road', 'map', 'home'] }, occ: 1 }, reads: ['on', 'img'],
  view: [1.55, 3.6, 0.15, 0.55, 2.4], detail: [0, 1.45, 0, 1.4, 0.45, 0.1], cam: [4.2, 1.8, -0.12],
  beacons: [[MEM_CLOUD[0], MEM_CLOUD[1], MEM_CLOUD[2], 1.1, BEACON.cloud, (d) => (0.25 + 0.75 * d.sm.on) * d.glowK], [HALO_REST[0], HALO_REST[1], HALO_REST[2], 0.5, 'glow']],
  pick: [[-0.66, 0, -0.55, 0.66, 2.38, 1.06]],
  budget: { draws: 14, drawsFar: 4, tris: 6000 },
  parts(q) {
    const far = q < 1;
    const bone = [], chitin = far ? bone : [];
    // the stalk: away behind the chair and up behind her head, then arching high over it to the knuckle (clear of the tallest)
    bone.push(tube([[0, 0.12, 0.56], [0, 0.5, 0.65], [0, 0.95, 0.85], [0, 1.32, 0.99], [0, 1.6, 0.965], [0, 1.9, 0.85], [0, 2.2, 0.7], [0, 2.35, 0.53],
      [MEM_KN[0], MEM_KN[1], MEM_KN[2]]], 0.065, 0.04, { knot: 0.2, radial: 8 }));
    for (const x of [-0.3, -0.1, 0.1, 0.3]) {                              // fingers opening behind the chair's back: a hand
      // (the inner two rise behind her head beside the stalk, never over or into it; the outer two open past her shoulders
      // and curl forward beside it)
      bone.push(tube(Math.abs(x) < 0.2 ? [[x * 0.8, 0.45, 0.5], [x * 1.4, 0.82, 0.63], [x * 1.9, 1.08, 0.855], [x * 2.1, 1.3, 0.96], [x * 1.9, 1.48, 0.93]]
        : [[x * 0.8, 0.45, 0.5], [x * 1.3, 0.9, 0.56], [x * 1.75, 1.2, 0.55], [x * 1.92, 1.42, 0.42], [x * 1.88, 1.56, 0.25]], 0.045, 0.02, { knot: 0.13 }));
    }
    bone.push(tube([[0.3, 0.25, 0.55], [0.56, 0.33, 0.44], [0.64, 0.4, 0.12], [0.625, 0.455, -0.17]], 0.045, 0.022, { knot: 0.12 }));   // the thumb
    chitin.push(sph(0.05, MEM_KN, [1, 0.8, 1], 8, 6));                    // the knuckle the halo's arms hang from
    return { base: { bone, chitin } };
  },
  build(D, dev, v) {
    const S = D.S;
    // the halo (a ring with the filaments' ten roots, one geometry a metre round: scaled to its radius) and its three arms
    // from the stalk's knuckle (flex tubes: they follow the ring), with the lens's arm in the same draw
    v.halo = D._mesh(S.g.halo, S.m.bone, dev.u, v.grp);
    D._farGeo(v, v.halo, S.g.haloFar);                                    // (far: the plain ring)
    v.haloP = new THREE.Vector3(HALO_REST[0], HALO_REST[1], HALO_REST[2]);   // (local: where it is now, eased toward her head)
    v.haloQ = new THREE.Quaternion();
    v.haloR = HALO_R0;
    v.haloW = new THREE.Vector3();                                         // (world: its centre, for tether.js)
    v.haloUp = new THREE.Vector3(0, 1, 0);
    v.halo.position.copy(v.haloP);
    v.halo.scale.setScalar(HALO_R0);
    v.arms = D._flex(4, 8, 5, S.m.chitin, dev.u, v.grp);
    v.armsSet = false;
    const near = D._nearGroup(v, v.grp);
    // the cloud: a turning swarm of soft lights, a haze, and the panes of what is being read
    v.cloud = new THREE.Group();
    v.cloud.position.set(MEM_CLOUD[0], MEM_CLOUD[1], MEM_CLOUD[2]);
    v.grp.add(v.cloud);
    const cloudNear = D._nearGroup(v, v.cloud);
    v.hazeDv = { uColor: rawCol(0.55, 0.85, 1.0), uI: 0 };
    v.haze = D._mesh(S.g.quad, S.m.glowSoft, v.hazeDv, v.cloud);
    v.haze.scale.setScalar(1.3);
    v.ptsDv = { uColor: rawCol(0.7, 0.92, 1.0), uI: 0, uSize: 0.06 };
    v.pts = D._points(64, v.ptsDv, cloudNear, dev.seed);
    v.panes = [];
    for (let k = 0; k < 5; k++) {
      const dv = { uTex: S.tex.panes, uCell: new THREE.Vector4(0, 0, 1 / 8, 1), uColor: rawCol(0.75, 0.95, 1.0), uI: 0, uPane: 1 };
      const p = D._mesh(S.g.pane, S.m.tex, dv, cloudNear);
      p.visible = false;
      v.panes.push(p);
    }
    void near;
    v.lens = D._mesh(S.g.lens, S.m.chitin, dev.u, v.att);
    v.lensGlass = D._mesh(S.g.disc, S.m.glassF, { uLL: dev.u.uLL, uTint: rawCol(0.4, 0.75, 0.7), uAlpha: 0.12, uMistC: rawCol(1, 1, 1), uMist: 0 }, v.att);
    v.lensGlass.renderOrder = 9;
    v.lensGlowDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.lensGlow = D._mesh(S.g.lensGlow, S.m.glow, v.lensGlowDv, v.att);
    v.lens.visible = v.lensGlass.visible = v.lensGlow.visible = false;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0];
    const on = (st.on !== false && st.on !== 0) && !!e;
    sm.on += ((on ? 1 : 0) - sm.on) * (1 - Math.exp(-f.dt * 1.2));
    pulseStep(dev, 0.35, f);
    const pw = (0.78 + 0.22 * Math.sin(dev.ph)), k = (0.2 + 0.8 * sm.on) * dev.pwK;
    v.cloud.rotation.y += f.dt * (0.12 + 0.25 * sm.on);
    v.hazeDv.uI += glowStep((0.22 * k * pw * dev.look.hazeK) - v.hazeDv.uI);
    v.ptsDv.uI += glowStep((0.9 * k * Math.min(1.5, dev.look.sparksK)) - v.ptsDv.uI);
    D._face(v.haze, v.cloud, f.cam);
    // the halo: over her crown, fitted to her head (in her head's frame: the ring round it, just above the hair), or at
    // rest over the empty chair (above every head, wider than any ring: put in, she has it come down onto her head, and
    // narrow to it, never pass through it); eased (0.4 s), never a jump
    const m = D._model(e);
    const wantP = D._v[8], wantQ = D._q2;
    let wantR = HALO_R0;
    if (m && f.full) {
      const hsc = m.j.head.scale, kh = hsc && Number.isFinite(hsc.x) && hsc.x > 0 ? hsc.x : 1;   // (a true form's smaller head)
      m.j.head.localToWorld(wantP.set(0, HALO_UP, 0));
      D._toLocal(dev, wantP, wantP);
      D._worldQuat(m.j.head, wantQ);
      wantQ.premultiply(dev.qInv);                                          // (into the device's frame)
      wantR = HALO_PX * m.s * kh;
    } else if (!m) {
      wantP.x = HALO_REST[0]; wantP.y = HALO_REST[1]; wantP.z = HALO_REST[2];   // (written one by one: no number boxed into a call)
      wantQ.identity();
    } else { wantP.copy(v.haloP); wantQ.copy(v.haloQ); wantR = v.haloR; }   // (far: it stays where it was)
    const ea = v.armsSet ? 1 - Math.exp(-f.dt * 6) : 1;
    // (eased by hand - the turn the short way round, normalised: no numbers handed to three's lerp and slerp)
    const hp = v.haloP, hq = v.haloQ;
    hp.x += (wantP.x - hp.x) * ea; hp.y += (wantP.y - hp.y) * ea; hp.z += (wantP.z - hp.z) * ea;
    let bx = wantQ.x, by = wantQ.y, bz = wantQ.z, bw = wantQ.w;
    if (hq.x * bx + hq.y * by + hq.z * bz + hq.w * bw < 0) { bx = -bx; by = -by; bz = -bz; bw = -bw; }
    const qx = hq.x + (bx - hq.x) * ea, qy = hq.y + (by - hq.y) * ea, qz = hq.z + (bz - hq.z) * ea, qw = hq.w + (bw - hq.w) * ea;
    const iq = 1 / (Math.sqrt(qx * qx + qy * qy + qz * qz + qw * qw) || 1);
    hq.x = qx * iq; hq.y = qy * iq; hq.z = qz * iq; hq.w = qw * iq;
    v.haloR += (wantR - v.haloR) * ea;
    v.halo.position.copy(v.haloP); v.halo.quaternion.copy(v.haloQ); v.halo.scale.setScalar(v.haloR);
    v.haloW.copy(v.haloP); D._toWorld(dev, v.haloW);
    v.haloUp.set(0, 1, 0).applyQuaternion(v.haloQ); D._toWorldDir(dev, v.haloUp);
    // its arms: from the knuckle to three points on the ring, arched up over it like a spider's legs - her head thrown back,
    // the one to the ring's back passes over the hair pinned up at her crown (local; the flex mesh is in the device's group)
    const kn = D._v[9], over = D._v[7].set(0, 1, 0).applyQuaternion(v.haloQ);
    kn.x = MEM_KN[0]; kn.y = MEM_KN[1]; kn.z = MEM_KN[2];
    for (let i = 0; i < 3; i++) {
      const rp = D._v[10].copy(HALO_RING[i]).applyQuaternion(v.haloQ).multiplyScalar(v.haloR).add(v.haloP);
      v.arms.set(i, kn, rp, -0.2, 0.012, over);
    }
    if (!f.full || !m) v.arms.hide(3);
    v.armsSet = true;
    v.cloud.visible = f.full || sm.on > 0.05;
    if (f.full) D._stepCloud(v.pts, f, 0.42, 0.22, sm);
    // the memories: up to five panes orbiting in the cloud, each a picture of one thing read (unknown: a blur)
    const imgs = Array.isArray(st.img) ? st.img : NONE;
    for (let i = 0; i < v.panes.length; i++) {
      const p = v.panes[i], im = imgs[i];
      p.visible = f.full && sm.on > 0.05 && im !== undefined;
      if (!p.visible) continue;
      let cell = PANES.indexOf(String(im));
      if (cell < 0) cell = PANES.length - 1;
      if (p.userData.cell !== cell) { p.userData.cell = cell; p.userData.dv.uCell.set(cell / 8, 0, 1 / 8, 1); }
      const a = i / Math.max(1, imgs.length) * TAU + f.t * 0.08, pp = p.position;
      pp.x = Math.cos(a) * 0.3; pp.y = 0.04 * Math.sin(f.t * 0.6 + i * 1.7); pp.z = Math.sin(a) * 0.3;
      D._face(p, v.cloud, f.cam);
      p.userData.dv.uI += glowStep((0.85 * sm.on * dev.pwK * (0.85 + 0.15 * Math.sin(f.t * 0.9 + i))) - p.userData.dv.uI);
    }
    const mm = f.full && m;
    v.lens.visible = v.lensGlass.visible = v.lensGlow.visible = !!mm;
    if (!mm) { v.arms.commit(); return; }
    const q = D._q;
    D._worldQuat(m.j.head, q);
    m.j.head.localToWorld(D._v[0].set(0, 3.3, -5.1));
    const ls = m.s / 0.053;
    v.lens.position.copy(D._v[0]); v.lens.quaternion.copy(q); v.lens.scale.setScalar(ls);
    v.lensGlow.position.copy(D._v[0]); v.lensGlow.quaternion.copy(q); v.lensGlow.scale.setScalar(ls);
    v.lensGlass.position.copy(D._v[0]); v.lensGlass.quaternion.copy(q); v.lensGlass.scale.x = 0.105 * ls; v.lensGlass.scale.y = 0.06 * ls;
    v.lensGlowDv.uI += glowStep(((0.35 + 0.5 * sm.on) * dev.glowK * pw) - v.lensGlowDv.uI);
    // the lens's arm: from the ring's front, down past her brow to the lens's rim (local, in the flex draw)
    const top = D._toLocal(dev, m.j.head.localToWorld(D._v[1].set(0, 5.6, -5.0)), D._v[1]);
    const front = D._v[2].set(0, 0, -1).applyQuaternion(v.haloQ).multiplyScalar(v.haloR).add(v.haloP);
    v.arms.set(3, front, top, 0.01, 0.008);
    v.arms.commit();
    D._raise(m, 0.25 + 0.3 * sm.on * dev.pwK);
  },
};

// --- cradle: the Hush Cradle - an open cradle hung from the ceiling on three fleshy cords: a ribbed bone frame round a
// bed of hide drawn over ribs of horn, a canopy of ribs and a lavender-lit membrane over the head end, the sides open;
// she rests curled on her side on the bed, her whole figure in view (audit A3: no person enclosed in a sac or pod). The
// bed is moulded to her: its top follows the underside of every woman of 1.50-1.92 m in the cradle pose (poses.js) a
// centimetre below her, measured from person.js's own figures (CRADLE_BED: millimetres off its level, rows along x from
// -1.3 m, columns along z from -0.95 m, 0.1 m apart). The frame, the bed and the canopy rock with her (holdGroup's slow
// sway, about her middle), so she never sinks into the bed or lifts off it; the vapour that sedates her is a faint dry
// haze under the canopy, and the lavender light under it swells with st.pulse (0 empty, 0.15 off, 0.55 a sleeper, 0.95
// deep). Under a broad woman, wide sleeves, a skirt, long hair the bed gives further, ribs and hide together (PressedBed).
const CRADLE_Y = -3.6;                         // her body_at: the anchor's floor - 3.6 (dev_basic.Cradle)
const CRADLE_RZ = 1.45;                        // the cradle pose's lie about z (holdGroup): the frame rocks by what is beyond it
const BED_TOP = -3.575;                        // the bed's level where nobody presses on it
const CRADLE_BED = { x0: -1.3, z0: -0.95, s: 0.1, top: BED_TOP, rows: [
  [104, 103, 102, 101, 100, 100, 102, 103, 103, 103, 103, 103, 104, 104, 104], [102, 101, 99, 97, 96, 96, 97, 98, 98, 98, 97, 97, 98, 99, 100],
  [94, 92, 90, 87, 85, 83, 82, 82, 81, 80, 77, 76, 78, 83, 86], [75, 74, 71, 68, 65, 59, 54, 50, 49, 42, 33, 27, 36, 49, 60],
  [43, 42, 41, 39, 37, 30, 6, 6, 6, -4, -45, -45, -45, 11, 27], [2, 2, 2, 2, 2, 2, -10, -27, -40, -56, -61, -64, -58, -20, -1],
  [0, 0, -2, -5, -11, -22, -37, -58, -107, -107, -107, -78, -72, -34, -17], [-1, -2, -7, -14, -27, -44, -74, -87, -107, -107, -107, -85, -72, -38, -21],
  [-1, -4, -11, -25, -45, -71, -94, -115, -115, -107, -101, -78, -69, -32, -18], [-2, -4, -13, -31, -62, -110, -133, -133, -124, -103, -92, -63, -38, -22, -12],
  [-1, -4, -12, -31, -70, -132, -133, -133, -124, -102, -61, -38, -21, -11, -6], [-1, -3, -9, -26, -60, -132, -132, -132, -124, -68, -39, -20, -10, -4, -2],
  [0, -2, -6, -17, -40, -69, -120, -120, -70, -43, -21, -9, -4, -1, -1], [0, -1, -2, -8, -19, -37, -51, -52, -39, -22, -12, -5, -2, 0, 0],
  [0, 0, -1, -3, -7, -14, -19, -20, -17, -12, -8, -4, -2, 0, 0], [0, 0, 0, -1, -2, -5, -7, -8, -8, -8, -8, -3, -1, 0, 0],
  [0, 0, 0, 0, -1, -2, -3, -4, -4, -4, -3, -2, -1, 0, 0], [0, 0, 0, 0, 0, -1, -1, -2, -2, -2, -1, -1, 0, 0, 0],
  [0, 0, 0, 0, 0, -1, -1, -1, -1, -1, 0, 0, 0, 0, 0]] };
// the bed's top at (x, z) in the cradle's frame (bilinear in the table; its level outside)
export function cradleBedTop(x, z) {
  const B = CRADLE_BED, R = B.rows, nx = R.length, nz = R[0].length;
  const fi = (x - B.x0) / B.s, fj = (z - B.z0) / B.s;
  const i = Math.max(0, Math.min(nx - 2, Math.floor(fi))), j = Math.max(0, Math.min(nz - 2, Math.floor(fj)));
  const u = Math.max(0, Math.min(1, fi - i)), w = Math.max(0, Math.min(1, fj - j));
  const mm = R[i][j] * (1 - u) * (1 - w) + R[i + 1][j] * u * (1 - w) + R[i][j + 1] * (1 - u) * w + R[i + 1][j + 1] * u * w;
  return B.top + mm / 1000;
}
// the bed's extent; the cradle's own ribs, one every 0.2 m along it: from the keel out under the bed and up its two long
// sides (s -1 or 1) to the rails, in nearly upright posts
const BED_X = [-1.24, 0.44], BED_Z = [-0.9, 0.4], BED_RIBS = Array.from({ length: 9 }, (_, k) => -1.15 + k * 0.2);
const ease01 = (t) => { const u = cl(t, 0, 1); return u * u * (3 - 2 * u); };
// how far down there is room under the bed: a hull, deepest under her shoulders and her hair (the keel and the ribs run along
// it, cradleRib)
const bedHull = (x, z) => -3.81 - 0.19 * ease01((x + 1.24) / 0.13) * ease01((0.44 - x) / 0.6) * ease01((z + 0.9) / 0.42) * ease01((0.4 - z) / 0.17);
const underBed = (x, z) => bedHull(x, z) - 0.026;
const cradleRib = (x, s) => {
  const zr = s < 0 ? BED_Z[0] - 0.06 : BED_Z[1] + 0.06, top = cradleBedTop(x, s < 0 ? BED_Z[0] + 0.05 : BED_Z[1] - 0.05) + 0.07;
  return [[x, underBed(x, -0.25) - 0.012, -0.25]].concat([0.25, 0.5, 0.72, 0.9].map((k) => { const z = -0.25 + (zr + 0.25) * k; return [x, underBed(x, z) - 0.004, z]; }), [[x, -3.79, zr], [x, top, zr]]);
};
// the bed: a hide drawn taut over ribs of horn laid across between those posts, moulded as cradleBedTop - it reaches that
// height on each rib and nowhere rises over it, sinks a little between two (deeper where she does not lie) - with a tendon
// strained along either side, outside her. Each rib is bound round its two posts by a loop of tendon, so it slides down them
// and up again where the bed gives (PressedBed)
function cradleBedGeo(q = 1) {
  // (it lies `lift` clear of its ribs: they go down steeply from one to the next where her weight has moulded it)
  const near = q >= 1, r = 0.0125, lift = near ? 0.002 : 0.008, R = r + lift + HIDE, cover = 0.86, d = 0.02, posts = [], ribs = [], n = new THREE.Vector3();
  for (const x of BED_RIBS) {
    const line = [], ends = [-1, 1].map((s) => {                          // where each post passes the bed's height at its side
      const c = new THREE.CatmullRomCurve3(cradleRib(x, s).map(V3), false, 'centripetal'), y = cradleBedTop(x, s < 0 ? BED_Z[0] : BED_Z[1]) - R;
      let a = 0.6, b = 1;
      for (let i = 0; i < 20; i++) { const m = (a + b) / 2; if (c.getPointAt(m).y < y) a = m; else b = m; }
      return [c.getPointAt(a), c.getTangentAt(a), 0.024 - 0.01 * a];
    });
    for (let j = 0; j <= 13; j++) {
      const z = BED_Z[0] + 0.02 + (BED_Z[1] - BED_Z[0] - 0.04) * j / 13;
      n.set(cradleBedTop(x - d, z) - cradleBedTop(x + d, z), 2 * d, cradleBedTop(x, z - d) - cradleBedTop(x, z + d)).normalize();
      line.push([x - n.x * R, cradleBedTop(x, z) - n.y * R, z - n.z * R]);
    }
    posts.push(...ends);
    ribs.push([ends[0][0].toArray(), ...line, ends[1][0].toArray()]);
  }
  const across = Array.from({ length: near ? 14 : 7 }, (_, j) => -1 + 2 * j / (near ? 13 : 6));
  const list = ribsUnder(ribs, { r, cover, across, tip: 0.6, twist: 1.6, horn: true, q });
  list.push(hide(ribs, { r: r + lift, cover, across, scallop: 0.075, wrap: [true, true], straps: [-0.84, 0.84], seed: 23, q, under: cradleBedTop,
    sag: (x, z) => 0.05 + 0.07 * cl(1 - (BED_TOP - cradleBedTop(x, z)) / 0.05, 0, 1) }));
  if (near) for (const [p, t, pr] of posts) list.push(withAttr(sweep([-1, 0, 1].map((e) => p.clone().addScaledVector(t, e * 0.017).toArray()), (u) => pr + 0.008 * Math.sin(Math.PI * (0.12 + 0.76 * u)), { radial: 6, nseg: 2 }), 'aP', TISSUE.tendon + 0.6));
  return list;
}
// The bed under a woman: wherever she lies lower than it is moulded - a broad shoulder, a sleeve's pocket, the hair that hangs
// off her as she lies on her side, a hem - its ribs bend and the hide over them sinks with them, all of it by the same depth
// at the same place, to BED_GAP under the lowest of her (Outline) and never through its hull. How deep, is worked out on a
// level grid: the least of what is wanted within BED_R steps (a face of the hide spans up to 9 cm), then smoothed over BED_B.
// It sinks with her at once and comes up again slowly. Its geometry is its device's own
const BED_GAP = 0.008, BED_UP = 0.25, BED_H = 0.03, BED_B = 2, BED_R = 4 + BED_B;   // (m; m/s; m; steps; steps)
class PressedBed {
  constructor(geo) {
    this.geometry = geo; this.pos = geo.attributes.position.setUsage(THREE.DynamicDrawUsage); this.nor = geo.attributes.normal.setUsage(THREE.DynamicDrawUsage);
    this.rest = Float32Array.from(this.pos.array); this.nor0 = Float32Array.from(this.nor.array);
    const nx = Math.round((BED_X[1] - BED_X[0]) / BED_H) + 7, nz = Math.round((BED_Z[1] - BED_Z[0]) / BED_H) + 7, n = nx * nz, G = this.G = { x0: BED_X[0] - 3 * BED_H, z0: BED_Z[0] - 3 * BED_H, h: BED_H, nx, nz, y: new Float32Array(n) };
    this.top = new Float32Array(n); this.least = new Float32Array(n); this.d = new Float32Array(n); this.a = new Float32Array(n); this.b = new Float32Array(n);
    for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
      const x = G.x0 + u * BED_H, z = G.z0 + v * BED_H, k = u * nz + v;
      this.top[k] = cradleBedTop(x, z); this.least[k] = Math.min(0, bedHull(x, z) + 0.045 - this.top[k]);
    }
    this.dt = new Float64Array(1); this.deep = 0;                           // (how far down the deepest of it is)
  }
  // how deep it is pressed at (x, z) (for the tests)
  at(x, z) {
    const G = this.G, d = this.d, fu = cl((x - G.x0) / BED_H, 0, G.nx - 1.001), fv = cl((z - G.z0) / BED_H, 0, G.nz - 1.001), u = fu | 0, v = fv | 0, s = fu - u, t = fv - v, k = u * G.nz + v;
    return (d[k] * (1 - t) + d[k + 1] * t) * (1 - s) + (d[k + G.nz] * (1 - t) + d[k + G.nz + 1] * t) * s;
  }
  // press it: her outline posed in the cradle's frame, or null (nobody there: it comes up again); dt[0]: since the last time
  press(low) {
    const G = this.G, nx = G.nx, nz = G.nz, y = G.y, d = this.d, a = this.a, b = this.b, up = BED_UP * this.dt[0];
    if (low) {
      low.field(G);
      for (let k = 0; k < nx * nz; k++) { const w = y[k] - BED_GAP - this.top[k]; y[k] = w < 0 ? w : 0; }
      for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
        let m = 0;
        for (let k = v < BED_R ? 0 : v - BED_R, e = v + BED_R < nz ? v + BED_R : nz - 1; k <= e; k++) { const q = y[u * nz + k]; if (q < m) m = q; }
        a[u * nz + v] = m;
      }
      for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
        let m = 0;
        for (let c = u < BED_R ? 0 : u - BED_R, e = u + BED_R < nx ? u + BED_R : nx - 1; c <= e; c++) { const q = a[c * nz + v]; if (q < m) m = q; }
        b[u * nz + v] = m;
      }
      for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
        let m = 0;
        for (let k = -BED_B; k <= BED_B; k++) m += b[u * nz + (v + k < 0 ? 0 : v + k >= nz ? nz - 1 : v + k)];
        a[u * nz + v] = m / (2 * BED_B + 1);
      }
      for (let u = 0; u < nx; u++) for (let v = 0; v < nz; v++) {
        let m = 0;
        for (let k = -BED_B; k <= BED_B; k++) m += a[(u + k < 0 ? 0 : u + k >= nx ? nx - 1 : u + k) * nz + v];
        b[u * nz + v] = m / (2 * BED_B + 1);
      }
    }
    let deep = 0;
    for (let k = 0; k < nx * nz; k++) {
      const want = low ? (b[k] < this.least[k] ? this.least[k] : b[k]) : 0, now = d[k] + up;
      d[k] = want < now ? want : now;
      if (-d[k] > deep) deep = -d[k];
    }
    this.deep = deep;
    const P = this.pos.array, N = this.nor.array, R = this.rest, M = this.nor0;
    for (let i = 0; i < P.length; i += 3) {                                 // (each point of it by the depth where it is, its light by the slope there)
      const fu = (R[i] - G.x0) / BED_H, fv = (R[i + 2] - G.z0) / BED_H, u = fu < 0 ? 0 : fu > nx - 1.001 ? nx - 2 : fu | 0, v = fv < 0 ? 0 : fv > nz - 1.001 ? nz - 2 : fv | 0;
      const s = fu < 0 ? 0 : fu - u > 1 ? 1 : fu - u, t = fv < 0 ? 0 : fv - v > 1 ? 1 : fv - v, k = u * nz + v, q0 = d[k], q1 = d[k + 1], q2 = d[k + nz], q3 = d[k + nz + 1];
      P[i + 1] = R[i + 1] + (q0 * (1 - t) + q1 * t) * (1 - s) + (q2 * (1 - t) + q3 * t) * s;
      const x = M[i] - M[i + 1] * ((q2 - q0) * (1 - t) + (q3 - q1) * t) / BED_H, z = M[i + 2] - M[i + 1] * ((q1 - q0) * (1 - s) + (q3 - q2) * s) / BED_H, l = 1 / Math.sqrt(x * x + M[i + 1] * M[i + 1] + z * z + 1e-12);
      N[i] = x * l; N[i + 1] = M[i + 1] * l; N[i + 2] = z * l;
    }
    this.pos.needsUpdate = true; this.nor.needsUpdate = true;
  }
}
// the canopy over the head end: a cap of a sphere (centre CAN_C, radius CAN_R) from its crown down to CAN_T rad, over the
// head-end half only, both sides open - its rim (-2.51 m) a little over 0.2 m above her highest point there (the shoulder
// of a 1.92 m woman curled on her side reaches -2.73 m, a 1.50 m woman's -2.92 m: person.js's women in the cradle pose,
// measured live by test_hollow_factory_client), so the hood stays over her and never comes down round her
const CAN_C = [-0.72, -3.08, -0.22], CAN_R = 0.86, CAN_T = 0.85;
const CAN_RIM = CAN_C[1] + CAN_R * Math.cos(CAN_T);
function canopyGeo(q = 1) {
  const g = new THREE.SphereGeometry(CAN_R, Math.max(8, Math.round(22 * q)), Math.max(4, Math.round(9 * q)), -Math.PI / 2, Math.PI, 0, CAN_T);
  g.translate(CAN_C[0], CAN_C[1], CAN_C[2]);
  return uvm(g, 2, 2);
}
// a point of the cap at bearing psi across the half (0 the +z side, PI/2 the head end, PI the -z side) and th from its crown
const canopyAt = (psi, th, out) => out.set(CAN_C[0] - CAN_R * Math.sin(th) * Math.sin(psi), CAN_C[1] + CAN_R * Math.cos(th), CAN_C[2] + CAN_R * Math.sin(th) * Math.cos(psi));
// the canopy's numbers for the tests: its sphere, its rim's height, and the two posts it stands on (rim to rail, as parts
// lays them: [[top], [foot]])
export function cradleCanopy() {
  const P = new THREE.Vector3(), posts = [];
  for (const s of [-1, 1]) {
    canopyAt(s < 0 ? 0 : Math.PI, CAN_T, P);
    const zr = s < 0 ? BED_Z[1] + 0.06 : BED_Z[0] - 0.06;
    posts.push([[P.x, P.y, P.z], [P.x + 0.08, cradleBedTop(P.x, zr) + 0.075, zr]]);
  }
  return { c: CAN_C.slice(), r: CAN_R, t: CAN_T, rimY: CAN_RIM, posts };
}
KIND.cradle = {
  at: [0, -3.3, 0],
  low: -4.1,
  tier: 'standard', far: true,
  seats: [[0, CRADLE_Y, 0, 0]], pose: 'cradle', standin: { on: 'drift', off: 'watch', night: 'drift', mix: [['doze', 0.25]] },
  demo: { st: { on: 1, pulse: 0.55 }, occ: 1 }, reads: ['on', 'pulse'],
  view: [-3.1, 5.2, 0.12, 0.55, 2.4], detail: [-0.35, -3.25, 0, 2.4, 0.4, 0.25], cam: [4.5, 1.2, -0.1],
  beacons: [[-0.6, CAN_C[1] + 0.34, -0.2, 1.1, BEACON.lavender, (d) => (0.25 + 0.75 * d.sm.pulse) * d.glowK], [0.1, -3.45, -0.25, 0.7, BEACON.lavender, (d) => 0.6 * d.sm.pulse * d.glowK]],
  pick: [[-1.3, -4.1, -0.98, 0.5, CAN_C[1] + CAN_R + 0.04, 0.48], [-0.12, CAN_C[1] + CAN_R, -0.12, 0.12, 0, 0.12]],
  budget: { draws: 8, drawsFar: 4, tris: 12000 },
  parts(q) {
    const far = q < 1;
    // the root in the ceiling: a boss of chitin with its roots spread on the rock (too small to matter far away); the three
    // cords down to the cradle are flex tubes (build), so they stay fast to it as it rocks
    const boss = [];
    if (!far) {
      boss.push(sph(0.16, [0, -0.03, 0], [1, 0.45, 1], 10, 6));
      for (let k = 0; k < 5; k++) { const a = k / 5 * TAU + 0.3; boss.push(tube([[0, -0.02, 0], [Math.cos(a) * 0.22, 0.0, Math.sin(a) * 0.22], [Math.cos(a) * 0.4, 0.04, Math.sin(a) * 0.4]], 0.045, 0.012, { radial: 5 })); }
    }
    // the cradle (it rocks: its own part), in the device's frame: the keel, a spine of bone under the bed, curving up at
    // both ends like a boat's
    const bone = [], pad = [];
    bone.push(tube([[-1.36, -3.64, -0.25]].concat([-1.2, -1.05, -0.8, -0.45, -0.15, 0.1, 0.32].map((x) => [x, underBed(x, -0.25) - 0.03, -0.25]), [[0.5, -3.7, -0.25]]), 0.05, 0.04, { radial: 8, knot: 0.1 }));
    // ribs: from the keel out under the bed and up its two long sides to the rails - low, so her whole figure shows
    for (const x of BED_RIBS) for (const s of [-1, 1]) bone.push(tube(cradleRib(x, s), 0.024, 0.014, { radial: 6 }));
    // the rails along both sides and round the foot, a little over the bed's edge
    for (const s of [-1, 1]) {
      const zr = s < 0 ? BED_Z[0] - 0.06 : BED_Z[1] + 0.06, pts = [];
      for (let k = 0; k <= 8; k++) { const x = -1.26 + k * 0.215; pts.push([x, cradleBedTop(x, s < 0 ? BED_Z[0] + 0.05 : BED_Z[1] - 0.05) + 0.075, zr]); }
      bone.push(tube(pts, 0.026, 0.026, { radial: 7, knot: 0.22 }));
    }
    bone.push(tube([[0.46, -3.5, BED_Z[0] - 0.06], [0.54, -3.52, -0.25], [0.46, -3.5, BED_Z[1] + 0.06]], 0.026, 0.026, { radial: 7 }));
    // the canopy's ribs: from its crown fanning down over the head end to its rim (meridians of the cap), and the rim
    const P = new THREE.Vector3();
    for (let k = 0; k < 6; k++) {
      const psi = (k + 0.5) / 6 * Math.PI, pts = [];
      for (let i = 0; i <= 8; i++) { canopyAt(psi, i / 8 * CAN_T, P); pts.push([P.x, P.y + 0.014, P.z]); }
      bone.push(tube(pts, 0.016, 0.022, { radial: 6 }));
    }
    { const pts = []; for (let i = 0; i <= 16; i++) { canopyAt(i / 16 * Math.PI, CAN_T, P); pts.push([P.x, P.y, P.z]); } bone.push(tube(pts, 0.022, 0.022, { radial: 6 })); }
    // the canopy's two posts down to the rails: it stands on these, over the open sides
    for (const s of [-1, 1]) {
      canopyAt(s < 0 ? 0 : Math.PI, CAN_T, P);
      const zr = s < 0 ? BED_Z[1] + 0.06 : BED_Z[0] - 0.06;
      bone.push(tube([[P.x, P.y, P.z], [P.x + 0.04, (P.y + cradleBedTop(P.x, zr) + 0.075) / 2, (P.z + zr) / 2], [P.x + 0.08, cradleBedTop(P.x, zr) + 0.075, zr]], 0.02, 0.026, { radial: 6 }));
    }
    // the bed: its hide, its ribs and their loops (their own tissue, in the flesh's draw near and the bone's far)
    pad.push(...cradleBedGeo(q));
    return { base: { chitin: boss }, rock: far ? { bone: bone.concat(pad) } : { bone, flesh: pad } };
  },
  build(D, dev, v) {
    const S = D.S;
    // the rocking cradle: turned about her middle (P), its geometry in the device's frame (inner offset -P)
    v.rock = new THREE.Group();
    v.rock.position.set(0, CRADLE_Y + 0.29, 0);
    v.grp.add(v.rock);
    v.rockIn = new THREE.Group();
    v.rockIn.position.set(0, -(CRADLE_Y + 0.29), 0);
    v.rock.add(v.rockIn);
    D._static(dev, v, 'rock', v.rockIn);
    const near = D._nearGroup(v, v.rockIn);
    // (the bed: its own mesh near. While someone lies on it, and until it has come up again, the pressed one is drawn)
    v.pad = null;
    for (let i = 0; i < v.statics.length; i++) if (v.statics[i].part === 'rock' && v.statics[i].mat === 'flesh') v.pad = v.statics[i].mesh;
    v.bed = new PressedBed(v.pad.geometry.clone());
    D._own.push(v.bed.geometry);
    v.press = D._mesh(v.bed.geometry, S.m.flesh, dev.u, near);
    v.press.visible = false;
    v.low = new Outline(); v.low.to = new THREE.Matrix4(); v.atM = new THREE.Matrix4(); v.atX = v.atY = v.atZ = v.atA = NaN; v.fitM = null; v.pressN = 0;
    // the canopy's membrane, lit lavender from within, and the soft light it throws down on her
    v.mDv = { uLL: dev.u.uLL, uTint: rawCol(0.36, 0.33, 0.42), uAlpha: 0.55, uVeinC: rawCol(0.62, 0.48, 0.82), uVein: 0.45,
      uInnerC: rawCol(0.66, 0.5, 1.0), uInner: 0, uSeed: dev.seed % 13 };
    D._memb(v, v.mDv);
    const back = D._mesh(S.g.canopy, S.m.membB, v.mDv, near); back.renderOrder = 8;
    const front = D._mesh(S.g.canopy, S.m.membF, v.mDv, v.rockIn); front.renderOrder = 9;
    v.innerDv = { uColor: rawCol(0.62, 0.45, 1.0), uI: 0 };
    v.inner = D._mesh(S.g.quad, S.m.glowSoft, v.innerDv, v.rockIn);
    v.inner.position.set(CAN_C[0] + 0.08, CAN_C[1] + 0.42, CAN_C[2]);
    v.inner.rotation.x = Math.PI / 2;                                      // (facing down: a pool of light under the canopy)
    v.inner.scale.set(1.5, 1.3, 1);
    v.vapDv = { uColor: rawCol(0.7, 0.6, 0.95), uI: 0 };
    v.vap = D._mesh(S.g.quad, S.m.haze, v.vapDv, near);
    v.vap.position.set(-0.6, -3.2, -0.25);
    v.vap.scale.setScalar(1.3);
    v.rk = { rx: 0, rz: 0 };
    // the three fleshy cords from the root in the ceiling to the canopy's crown and the foot of the rails (fast to the cradle)
    v.cords = D._flex(3, 12, 6, S.m.flesh, dev.u, v.grp);
    v.cordTop = [new THREE.Vector3(-0.06, -0.04, -0.02), new THREE.Vector3(0.04, -0.04, -0.06), new THREE.Vector3(0.04, -0.04, 0.03)];
    v.cordEnd = [new THREE.Vector3(CAN_C[0], CAN_C[1] + CAN_R + 0.01, CAN_C[2]), new THREE.Vector3(0.46, -3.49, BED_Z[0] - 0.06), new THREE.Vector3(0.46, -3.49, BED_Z[1] + 0.06)];
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0], on = (st.on !== false && st.on !== 0);
    // the rock: its own slow sway (holdGroup's law) while nobody lies on it, hers once she does (holdGroup's turn, less the
    // lie: the bed then turns with her exactly, so the gap under her holds) - blended by how far down she is, so the bed
    // never tilts under a woman still being laid onto it (her turn rises from 0 to the lie over a second), and followed
    // closely once she is down (a lag would let the swaying bed rise into her: 30/s then, 4/s on its own)
    const m = D._model(e), ht = m && m.holdTurn;
    const tt = f.t + dev.seed % 17;
    let rx = Math.sin(tt * 0.3 + 1) * 0.04, rz = Math.sin(tt * 0.45) * 0.05, w = 0;
    if (ht && Number.isFinite(ht.rx) && Number.isFinite(ht.rz)) {
      w = cl((ht.rz - CRADLE_RZ + 0.3) / 0.25, 0, 1);                      // (0 until 1.15 rad of her lie, 1 from 1.40)
      rx += (ht.rx - rx) * w; rz += (ht.rz - CRADLE_RZ - rz) * w;
      v.rock.position.y = CRADLE_Y + (m.B ? m.B.legLen * 0.45 : 6) * (m.s || 0.055);
    } else v.rock.position.y = CRADLE_Y + 0.29;
    const ea = 1 - Math.exp(-f.dt * (4 + 26 * w));
    v.rk.rx += (cl(rx, -0.12, 0.12) - v.rk.rx) * ea; v.rk.rz += (cl(rz, -0.15, 0.15) - v.rk.rz) * ea;
    v.rock.rotation.x = v.rk.rx; v.rock.rotation.z = v.rk.rz;
    v.rockIn.position.y = -v.rock.position.y;
    // the cords: from the root to where the rocking cradle holds them now
    v.rock.updateMatrix(); v.rockIn.updateMatrix();
    const M = D._m.multiplyMatrices(v.rock.matrix, v.rockIn.matrix);
    for (let i = 0; i < 3; i++) v.cords.set(i, v.cordTop[i], D._v[0].copy(v.cordEnd[i]).applyMatrix4(M), 0.04, i ? 0.024 : 0.03);
    v.cords.commit();
    // the bed gives under her (in its own rocking frame): every frame while she is laid onto it, twenty times a second once
    // she lies there - she and the bed rock as one, only her hair, her breath and what she struggles with still move
    if (f.full && v.pad) {
      v.bed.dt[0] += f.dt; v.pressN++;
      if (m && v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m); v.low.add(m, FACE_JOINTS, true); v.pressN = 0; }
      const lies = (w > 0.99 || !ht) && v.pressN > 90;
      if ((m || v.bed.deep > 0.001) && !(lies && v.bed.dt[0] < 0.045)) {
        if (v.atX !== dev.ox || v.atY !== dev.oy || v.atZ !== dev.oz || v.atA !== dev.yaw) { v.atX = dev.ox; v.atY = dev.oy; v.atZ = dev.oz; v.atA = dev.yaw; v.atM.makeRotationY(dev.yaw).setPosition(dev.ox, dev.oy, dev.oz); }
        if (m) { v.low.to.multiplyMatrices(v.atM, M).invert(); v.low.pose(dev); }
        else v.fitM = null;
        v.bed.press(m ? v.low : null);
        v.bed.dt[0] = 0;
      }
      v.press.visible = !!m || v.bed.deep > 0.001; v.pad.visible = !v.press.visible;
    }
    // the light: st.pulse (the server's: 0 empty, 0.15 the vapour off, 0.55 a sleeper, 0.95 deep), a slow swell (0.22 Hz)
    const want = st.pulse !== undefined ? cl(fin(st.pulse, 0), 0, 1) : (e && on ? 0.55 : 0);
    sm.pulse += (want - sm.pulse) * (1 - Math.exp(-f.dt * 1.2));
    pulseStep(dev, 0.22, f);
    const pw = (0.78 + 0.22 * Math.sin(dev.ph)), k = (0.2 + 0.8 * sm.pulse) * dev.glowK;
    v.mDv.uInner += glowStep((0.4 * k * pw) - v.mDv.uInner);
    v.innerDv.uI += glowStep((0.36 * k * pw) - v.innerDv.uI);
    if (f.full) {
      v.vapDv.uI += glowStep(((on ? 0.1 : 0.02) * sm.pulse * dev.glowK * dev.look.hazeK) - v.vapDv.uI);
      D._face(v.vap, v.grp, f.cam);
    }
    if (m && f.full) D._raise(m, 0.18 + 0.22 * k);
  },
};

// --- organ: the Choir Organ - a lyre of black chitin behind her: two tusks rooted behind her heels, curving out past her arms
// and up into the manifold over her head, where the bone pipes begin and rise into the dark; low ribs and a keel between
// their feet. From the small of her back upward it stands open: her head is held back on the hum, and there her hair, a
// braid, a tail, the pocket of a wide sleeve swing (a 1.92 m woman's hair to z 0.80 m, her head's own back to z 0.62 m). Of
// all of it only the plate she is fused to touches her: two fans of ribs, each on its own keel, flat on her clothes either side
// of her spine and under whatever hair hangs down her back, and the sinews that tie them to the low ribs. Under her lifted chin
// hangs the throat sac, on two strands from her jaw, clear of her head and her breast, swelling with the hum
const ORG_TOP = 2.38, ORG_MOUTH = 2.72;                                 // where the pipes begin; where each one speaks
const WING = { x0: 1.5, x1: 3.3, y0: -0.2, y1: 4.0 };                   // a wing on her back: x0..x1 to its side, y0..y1 over her chest's foot (skin pixels)
const WING_REST = [0, 0.9, 0.25, 0.0522];                              // (nobody there: where her chest would be, and a skin pixel)
const WING_ROOT = [[0.18, 0.84, 0.466], [0.205, 0.7, 0.468]];           // where its two sinews are rooted, on the low ribs
const SAC_Y = -0.14, SAC_Z = -3.0;                                      // the sac's top and back, in her head's skin pixels: under the jaw, before her throat
// the plate on her: on the clothes over her back and her waist (girthOf), inside her arms
function fitWings(m, v) {
  const z = girthOf(m, 'chest', 0, WING.y1, { x0: -3, x1: 3, z0: 0, hung: false }).z1;
  v.wingFit.makeScale((m.B.chestW / 2 - 0.45) / WING.x1, 1, 1).setPosition(0, 0, z + 0.12);
}
// the plate's two wings in one geometry (her chest's skin pixels, its inner face at z 0, a hand's thickness of bone): each a
// keel of small vertebrae beside the channel at her spine, six ribs fanned out of it, a thin sheet of bone between them
function wingsGeo() {
  const list = [], END = [2.45, 2.8, 3.1, WING.x1, WING.x1, 3.0], Y = WING.y0, keelX = (y) => 1.62 + 0.03 * (y - Y - 1.9) ** 2;
  for (const s of [1, -1]) {
    list.push(tube0([[s * keelX(Y), Y, 0.2], [s * keelX(Y + 1.3), Y + 1.3, 0.24], [s * keelX(Y + 2.9), Y + 2.9, 0.24], [s * keelX(WING.y1), WING.y1, 0.18]],
      (t) => (0.13 + 0.05 * Math.sin(t * Math.PI)) * (1 + 0.3 * Math.pow(0.5 + 0.5 * Math.cos(t * 7 * TAU), 2)), 0, { radial: 5, segs: 21, cap: true }));
    const ribs = END.map((x, k) => { const y = Y + 0.35 + 0.66 * k, x0 = keelX(y); return [[s * x0, y, 0.24], [s * (x0 + (x - x0) * 0.4), y + 0.3, 0.42], [s * (x0 + (x - x0) * 0.78), y + 0.24, 0.32], [s * x, y - 0.08, 0.1]]; });
    for (const R of ribs) list.push(tube0(R, 0.12, 0.05, { radial: 5, segs: 5, cap: true }));
    const pos = [], uv = [], idx = [];                                    // the sheet, sunk between the ribs
    ribs.forEach((R, k) => R.forEach((p) => { pos.push(p[0], p[1], p[2] * 0.45 + 0.02); uv.push(p[0] * 0.05, p[1] * 0.05); }));
    for (let k = 0; k + 1 < ribs.length; k++) for (let i = 0; i < 3; i++) { const a = k * 4 + i, b = a + 1, c = a + 4, d = c + 1; if (s > 0) idx.push(a, b, c, b, d, c); else idx.push(a, c, b, b, c, d); }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.computeVertexNormals();
    list.push(g);
  }
  return merge(list);
}
KIND.organ = {
  at: [0, 1.6, 0.2],
  tier: 'hero', far: true,
  seats: [[0, 0.0625, 0, 0]], pose: 'organ', standin: { on: 'hum', off: 'silence', night: 'hum', mix: [['endure', 0.1]] },
  demo: { st: { hum: 0.75, n: 3, brk: 0.25 }, occ: 1 }, reads: ['hum', 'brk', 'n'],
  view: [3.8, 9.5, 0.1, 0.55, 1.4], detail: [0, 1.55, 0, 1.3, 0.45, 0.05], cam: [10, 3, -0.1],
  beacons: PIPES.map(([x, top, r]) => [x, ORG_MOUTH, 0.45 - r, 0.45, 'glow', (d) => (0.15 + 0.85 * d.sm.hum) * d.glowK]).concat(
    PIPES.map(([x, top, r]) => [x, (ORG_MOUTH + top) / 2, 0.45 - r, 0.3, 'glow', (d) => (0.1 + 0.6 * d.sm.hum) * d.glowK])),
  pick: [[-0.36, 0, -0.42, 0.36, 2.1, 0.28], [-0.56, 0, 0.42, 0.56, 2.3, 0.56], [-0.62, 2.2, 0.3, 0.62, 9.1, 0.6]],
  budget: { draws: 7, drawsFar: 3, tris: 9500 },
  parts(q) {
    const far = q < 1, chitin = [], bone = [];
    const tusk = (s) => [[s * -0.03, 0.1, 0.47], [s * 0.3, 0.16, 0.48], [s * 0.47, 0.42, 0.5], [s * 0.505, 0.9, 0.51], [s * 0.515, 1.5, 0.52], [s * 0.5, 2.0, 0.5], [s * 0.4, 2.32, 0.46]];
    const N = 17, bump = (t) => Math.pow(0.5 + 0.5 * Math.cos(t * N * TAU), 3);
    for (const s of [1, -1]) {
      // a tusk: a column of vertebrae, a thorn on the outside of each; two sinews wound up it to the manifold
      chitin.push(tube(tusk(s), (t) => (0.044 - 0.01 * t) * (1 + (far ? 0.12 : 0.36 * bump(t))), 0, { radial: far ? 6 : 8, segs: far ? 16 : N * 3, cap: true }));
      if (far) continue;
      const C = new THREE.CatmullRomCurve3(tusk(s).map(V3), false, 'centripetal');
      for (let i = 2; i < N; i++) {
        const p = C.getPointAt(i / N), l = 0.05 + 0.03 * Math.sin(i / N * Math.PI);
        chitin.push(tube([[p.x + s * 0.035, p.y, p.z + 0.02], [p.x + s * (0.045 + l * 0.7), p.y + 0.012, p.z + 0.03 + l * 0.5], [p.x + s * (0.045 + l), p.y - 0.02, p.z + 0.03 + l]], 0.018, 0.003, { radial: 3, segs: 2 }));
      }
      for (const k of [0, 1]) {
        const w = [];
        for (let i = 0; i <= 9; i++) { const t = 0.1 + i / 9 * 0.88, p = C.getPointAt(t), a = k * Math.PI + i * 0.75; w.push([p.x + s * (0.03 + 0.028 * Math.cos(a)), p.y, p.z + 0.03 + 0.028 * Math.sin(a)]); }
        bone.push(tube(w, 0.01, 0.007, { radial: 3, segs: 17 }));
      }
      for (const [x, z] of [[0.36, 0.36], [0.6, 0.4], [0.5, 0.66]]) chitin.push(tube([[s * 0.34, 0.2, 0.485], [s * (0.34 + x) / 2, 0.09, (0.485 + z) / 2], [s * x, 0.0, z]], 0.03, 0.01, { radial: 5 }));   // its roots
    }
    // the low ribs, thick where they grow out of the tusks, on a keel of small vertebrae
    for (const [i, y] of [0.25, 0.4, 0.55, 0.7, 0.84].entries()) {
      bone.push(tube([[-0.49, y + 0.08, 0.505], [-0.4, y + 0.035, 0.492], [-0.2, y, 0.478], [0, y - 0.02, 0.47], [0.2, y, 0.478], [0.4, y + 0.035, 0.492], [0.49, y + 0.08, 0.505]],
        (t) => 0.017 + 0.02 * (2 * t - 1) ** 4 + 0.006 * Math.exp(-(((t - 0.5) / 0.06) ** 2)) - i * 0.001, 0, { radial: far ? 4 : 5, segs: far ? 6 : 14 }));
    }
    chitin.push(tube([[0, 0.04, 0.475], [0, 0.45, 0.492], [0, 0.88, 0.5]], (t) => 0.022 * (1 + 0.45 * bump((t * 0.84 + 0.01) / (0.15 * N))), 0, { radial: 5, segs: far ? 6 : 24, cap: true }));
    chitin.push(tube([[-0.72, ORG_TOP - 0.02, 0.45], [0, ORG_TOP, 0.47], [0.72, ORG_TOP - 0.02, 0.45]], 0.09, 0.09, { cap: true, radial: 9 }));   // the manifold
    if (!far) for (const x of [-0.62, -0.38, -0.13, 0.13, 0.38, 0.62]) chitin.push(torus(0.094, 0.016, [x, ORG_TOP - 0.02 * Math.abs(x) / 0.72, 0.47 - 0.02 * (x / 0.72) ** 2], [0, Math.PI / 2, 0], 4, 12));
    for (const [x, top, r] of PIPES) {
      bone.push(tube([[x, ORG_TOP, 0.45], [x, (ORG_TOP + top) / 2, 0.45], [x, top, 0.45]], r, r, { knot: 0.45, radial: far ? 7 : 8, segs: Math.round((top - ORG_TOP) / 0.45) * (far ? 1 : 2) }));
      bone.push(cyl(r * 1.35, r, 0.12, 9, [x, top + 0.04, 0.45], [0, 0, 0], true));
      if (!far) chitin.push(torus(r + 0.008, 0.026, [x, ORG_TOP + 0.085, 0.45], [Math.PI / 2, 0, 0], 4, 12));   // its collar on the manifold
      chitin.push(box(r * 1.1, 0.16, 0.02, [x, ORG_MOUTH, 0.45 - r]));      // its mouth
    }
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    // the light in the pipes: a line up each one, a flare at each mouth (per pipe: flickering apart when the chord breaks)
    v.lines = D._inst(S.g.unitBox, S.m.glow, { uColor: dev.u.uGlowC, uI: 1 }, PIPES.length * 2, v.grp, true);
    const M = D._m, q = D._q.identity(), sc = D._v[5];
    PIPES.forEach(([x, top, r], i) => {
      v.lines.setMatrixAt(i * 2, M.compose(D._v[0].set(x, (ORG_MOUTH + 0.13 + top - 0.2) / 2, 0.45 - r - 0.004), q, sc.set(0.014, top - ORG_MOUTH - 0.33, 0.004)));
      v.lines.setMatrixAt(i * 2 + 1, M.compose(D._v[0].set(x, ORG_MOUTH, 0.45 - r - 0.012), q, sc.set(r * 0.9, 0.12, 0.004)));
    });
    v.lines.instanceMatrix.needsUpdate = true;
    v.lineCol = new THREE.Color();
    v.lineK = new Float32Array(PIPES.length);
    // the plate's wings and their sinews (four from the wings to the low ribs, two from the sac to her jaw)
    v.wings = D._mesh(S.g.wings, S.m.bone, dev.u, v.att);
    v.wings.matrixAutoUpdate = false;
    v.sinews = D._flex(6, 6, 5, S.m.sinew, dev.u, v.att);
    const [rx, ry, rz, rs] = WING_REST;
    v.wingRest = new THREE.Matrix4().makeScale(rs, rs, rs).setPosition(rx, ry, rz);   // (hung on their sinews over the empty place, in the device's frame)
    v.wingHung = new THREE.Matrix4(); v.restX = v.restY = v.restZ = v.restA = NaN;   // (the same in the world)
    v.wingFit = new THREE.Matrix4();                                      // (on her: in her chest's frame)
    v.wingOn = new THREE.Matrix4();                                       // (the same in the world, the last she had them)
    v.wingK = 0; v.fitM = null;
    v.sacDv = { uLL: dev.u.uLL, uTint: rawCol(0.78, 0.72, 0.7), uAlpha: 0.6, uVeinC: rawCol(0.4, 0.95, 0.55), uVein: 0.8,
      uInnerC: rawCol(0.5, 1.0, 0.65), uInner: 0, uSeed: dev.seed % 11 };
    D._memb(v, v.sacDv);
    v.sac = [S.m.membB, S.m.membF].map((mat, i) => { const m = D._mesh(S.g.sphere, mat, v.sacDv, v.att); m.renderOrder = 8 + i; m.visible = false; return m; });
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm, e = f.occ[0];
    sm.hum += (cl(fin(st.hum, 0), 0, 1) - sm.hum) * (1 - Math.exp(-f.dt * 1.5));
    sm.brk += (cl(fin(st.brk, 0), 0, 1) - sm.brk) * (1 - Math.exp(-f.dt * 1.5));
    sm.kick = Math.max(0, sm.kick - f.dt * 0.6);                            // (the chord rang out: the pipes swell, then settle)
    pulseStep(dev, 0.4, f);
    const base = (0.12 + 0.88 * sm.hum + 0.3 * sm.kick) * dev.glowK * (0.78 + 0.22 * Math.sin(dev.ph));
    for (let i = 0; i < PIPES.length; i++) {
      // a broken chord: each pipe dims and recovers on its own (slowly: flickerAt at half speed)
      let fl = 1;
      if (sm.brk > 0) { flick(D, 0.5, dev.seed + i * 31); fl = 1 - sm.brk * (1 - FLK[0]); }
      const k = cl(base * fl * (0.9 + 0.1 * Math.sin(f.t * 0.7 + i)), 0, 2);
      const kk = v.lineK[i] = (v.lineK[i] + cl(k - v.lineK[i], -0.15, 0.15));              // (the mouth's flare is 1.4 times this: still < 0.25 a frame)
      v.lines.setColorAt(i * 2, v.lineCol.setScalar(kk));
      v.lines.setColorAt(i * 2 + 1, v.lineCol.setScalar(kk * 1.4));
    }
    if (v.lines.instanceColor) v.lines.instanceColor.needsUpdate = true;
    if (!f.full) { v.sac[0].visible = v.sac[1].visible = false; return; }
    const m = D._model(e);
    v.sac[0].visible = v.sac[1].visible = !!m;
    // the plate: its wings lie on her back, or hang on their sinews over the empty place; from one to the other in a third of
    // a second
    if (m && v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m); fitWings(m, v); }
    v.wingK = cl(v.wingK + (m ? f.dt : -f.dt) * 3, 0, 1);
    const wk = v.wingK * v.wingK * (3 - 2 * v.wingK), W = v.wings.matrix, P = D._v[0], Q = D._v[1];
    if (m) v.wingOn.multiplyMatrices(m.j.chest.matrixWorld, v.wingFit);
    if (v.restX !== dev.ox || v.restY !== dev.oy || v.restZ !== dev.oz || v.restA !== dev.yaw) {   // (where they hang in the world: once, unless it is set elsewhere)
      v.restX = dev.ox; v.restY = dev.oy; v.restZ = dev.oz; v.restA = dev.yaw;
      v.wingHung.multiplyMatrices(D._m.makeRotationY(dev.yaw).setPosition(dev.ox, dev.oy, dev.oz), v.wingRest);
    }
    W.copy(v.wingHung);
    const a = W.elements, b = v.wingOn.elements;
    for (let n = 0; n < 16; n++) a[n] += (b[n] - a[n]) * wk;
    v.wings.matrixWorldNeedsUpdate = true;
    for (let i = 0; i < 4; i++) {                                           // the sinews, two from the ribs of each wing, past either side of a sash's knot
      const r = WING_ROOT[i >> 1], s = i & 1 ? 1 : -1;
      P.x = s * 2.93; P.y = WING.y0 + 2.57 + 0.66 * (i >> 1); P.z = 0.32; P.applyMatrix4(W);
      Q.x = s * r[0]; Q.y = r[1]; Q.z = r[2]; D._toWorld(dev, Q);
      v.sinews.set(i, P, Q, 0.012, 0.009);
    }
    if (!m) { v.sinews.hide(4); v.sinews.hide(5); v.sinews.commit(); return; }
    // the sac: under her chin, in front of her throat (in her head's skin pixels: 0.9 x 0.4 x 0.5, swelling to 1.6 times that)
    const sw = 1 + sm.hum * (0.35 + 0.25 * Math.sin(f.t * TAU * 0.45 + dev.seed));   // swelling with the hum (< 0.5 Hz)
    const hs = D._headScale(m), sy = 0.4 * sw, sz = 0.5 * sw, hm = m.j.head.matrixWorld;
    P.x = 0; P.y = SAC_Y - sy; P.z = SAC_Z - sz; P.applyMatrix4(hm);
    D._worldQuat(m.j.head, D._q);
    for (let i = 0; i < 2; i++) { const s = v.sac[i], ss = s.scale; s.position.copy(P); s.quaternion.copy(D._q); ss.x = 0.9 * sw * hs; ss.y = sy * hs; ss.z = sz * hs; }
    v.sacDv.uInner += glowStep(((0.15 + 0.4 * sm.hum) * dev.glowK) - v.sacDv.uInner);
    for (let i = 0; i < 2; i++) {
      const x = i ? 1 : -1;
      P.x = x * 0.78 * sw; P.y = SAC_Y - sy * 0.9; P.z = SAC_Z - sz; P.applyMatrix4(hm);
      Q.x = x * 3.5; Q.y = SAC_Y; Q.z = -3.3; Q.applyMatrix4(hm);
      v.sinews.set(4 + i, P, Q, 0.004, 0.005);
    }
    v.sinews.commit();
    D._raise(m, 0.18 + 0.25 * sm.hum * dev.pwK);
  },
  onFx(D, dev, v, m) { if (m.kind === 'hollow_chord') dev.sm.kick = m.broken ? 0.6 : 1; },
};

// --- dynamo: a great wheel of black ribs and membrane turning about the axle, a coil at the hub throwing green arcs
// Three walk abreast in it, the outer two a metre from the middle (the hives' `walk` cells): their arms swing out to |x|
// 1.56 m (a broad woman of 1.92 m in a kimono), so the rims, the spokes and the membranes beyond the reach of their heads
// stand at WHEEL_HW and only close in on the axle over them. The slats of the tread run through the outer half of the rims:
// their tops pass where the walkers' soles ride (3 to 6 cm under the hall's floor, 3.5 m under the axle), not over their toes
const WHEEL_HW = 1.68, WHEEL_TREAD = WHEEL_R + 0.078;
const SPOKE = [[0.5, 0.95], [1.05, 1.5], [1.6, 1.66], [2.7, 1.7], [WHEEL_R - 0.04, WHEEL_HW]];   // [how far from the axle, how far out]
const SPOKE_A = [0, 0.03, 0.06, 0.1, 0.12];                             // (their sweep round the axle)
const spokeX = (r) => { let i = 1; while (i < SPOKE.length - 1 && SPOKE[i][0] < r) i++; const a = SPOKE[i - 1], b = SPOKE[i]; return a[1] + (b[1] - a[1]) * cl((r - a[0]) / (b[0] - a[0]), 0, 1); };
KIND.dynamo = {
  at: [0, -1.0, 0],
  low: -3.3,
  // the point of the model (drawn about its axle cell) that the tile's g.ax names: integration 3.8 gives a kind of many
  // places the centroid of their body frames - the three walkers', 3 m under the axle
  origin: [0, -3, 0],
  tier: 'hero', far: true,
  seats: [[-0.9, -3, 0, 0], [0, -3, 0, 0], [0.9, -3, 0, 0]], pose: 'wheel', standin: { on: 'walk', off: 'sag', night: 'walk', mix: [['endure', 0.15]] },
  demo: { st: { spin: 0.6, n: 3 }, occ: 3 }, reads: ['spin', 'n', 'jam'],
  view: [-0.8, 11.5, 0.08, 0.55, 2.2], detail: [0, 0.2, 0, 3.4, 0.85, 0.12], cam: [12, 2.5, -0.05],
  beacons: [[0.75, 0.5, 0, 0.6, 'glow', (d) => (0.2 + 0.8 * (d.vis ? d.vis.act || 0 : 0)) * d.glowK], [-0.75, 0.5, 0, 0.6, 'glow', (d) => (0.2 + 0.8 * (d.vis ? d.vis.act || 0 : 0)) * d.glowK],
    [0, -2.9, 0, 0.9, 'glow', (d) => 0.25 * d.glowK]],
  pick: [[-1.8, -3.05, -3.62, 1.8, 4.05, 3.62]],
  budget: { draws: 8, drawsFar: 4, tris: 24000 },
  parts(q) {
    const far = q < 1;
    const chitin = [], bone = far ? chitin : [], memb = [], stat = [], glow = [];
    const ax = [0, 0, Math.PI / 2];                                       // things round the axle (along x)
    for (const s of [1, -1]) {
      chitin.push(torus(WHEEL_R, 0.085, [s * WHEEL_HW, 0, 0], [0, Math.PI / 2, 0], 6, 72));
      chitin.push(torus(0.55, 0.06, [s * SPOKE[0][1], 0, 0], [0, Math.PI / 2, 0], 6, 16));
      for (let k = 0; k < 12; k++) {                                       // the spokes: ribs curving out from the hub and up to the rim
        const a = k / 12 * TAU, p = ([r, x], i) => [s * x, Math.sin(a + SPOKE_A[i]) * r, Math.cos(a + SPOKE_A[i]) * r];
        chitin.push(tube(SPOKE.map(p), 0.07, 0.035, { radial: 6 }));
      }
      for (let k = 0; k < 12; k += 2) {                                    // membrane stretched on them in every other bay
        const g = new THREE.RingGeometry(0.58, WHEEL_R - 0.06, far ? 5 : 10, far ? 2 : 4, k / 12 * TAU + 0.12, TAU / 12 - 0.02);
        uvm(g, 3, 3);
        const gp = g.attributes.position;
        for (let i = 0; i < gp.count; i++) gp.setZ(i, s * spokeX(Math.hypot(gp.getX(i), gp.getY(i))));   // (it follows them out)
        g.computeVertexNormals();
        memb.push(xf(g, [0, 0, 0], [0, Math.PI / 2, 0]));
      }
    }
    for (let k = 0; k < (far ? 28 : 56); k++) {                            // the tread inside the rim: bone slats
      const a = k / (far ? 28 : 56) * TAU;
      bone.push(cyl(0.035, 0.035, WHEEL_HW * 2, 5, [0, Math.sin(a) * WHEEL_TREAD, Math.cos(a) * WHEEL_TREAD], ax, false));
    }
    // the stator (not turning): the axle, its A-frames into the pit, the coils
    stat.push(cyl(0.16, 0.16, 4.12, 10, WHEEL_C, ax));
    for (const s of [1, -1]) {
      for (const z of [1.7, -1.7]) stat.push(tube([[s * 1.95, 0.5, 0], [s * 1.98, -1.4, z * 0.55], [s * 2.0, -3.3, z]], 0.09, 0.07, { radial: 7 }));
      stat.push(tube([[s * 2.0, -2.6, 1.4], [s * 2.02, -2.65, 0], [s * 2.0, -2.6, -1.4]], 0.05, 0.05));
      const pts = [];
      for (let i = 0; i <= 60; i++) { const a = i / 60 * TAU * 6; pts.push([s * (0.55 + 0.4 * i / 60), 0.5 + Math.sin(a) * 0.26, Math.cos(a) * 0.26]); }
      glow.push(tube(pts, 0.016, 0.016, { radial: 4, segs: 180 }));
      stat.push(cyl(0.2, 0.2, 0.46, 10, [s * 0.75, 0.5, 0], ax));
    }
    return { wheel: { chitin, bone }, memb: { memb }, base: { chitin: stat, glow } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.wheel = new THREE.Group();
    v.wheel.position.set(WHEEL_C[0], WHEEL_C[1], WHEEL_C[2]);
    v.grp.add(v.wheel);
    D._static(dev, v, 'wheel', v.wheel);
    v.membDv = { uLL: dev.u.uLL, uTint: rawCol(0.11, 0.12, 0.11), uAlpha: 0.78, uVeinC: rawCol(0.2, 0.55, 0.3), uVein: 0.3,
      uInnerC: rawCol(0.3, 1.0, 0.5), uInner: 0, uSeed: 3 };
    D._memb(v, v.membDv);
    const near = D._nearGroup(v, v.wheel);
    for (const [mat, ro] of [[S.m.membB, 8], [S.m.membF, 9]]) { const m = D._mesh(D._kg(dev.kv).memb.memb, mat, v.membDv, ro === 8 ? near : v.wheel); m.renderOrder = ro; }
    // arcs: three at a time, each six short strokes of light, a new path every so often (fading in and out, never a flash)
    v.arcs = D._inst(S.g.unitCyl, S.m.glow, { uColor: dev.u.uGlowC, uI: 1 }, 32, v.att, true);   // (world space)
    v.arcT = [0.99, 0.74, 0.49, 0.24];
    v.arcPath = [0, 1, 2, 3].map(() => Array.from({ length: 9 }, () => new THREE.Vector3()));
    v.arcNew = [true, true, true, true];
    v.arcK = new Float32Array([1, 1, 1, 1]);
    v.arcP0 = new THREE.Vector3(); v.arcP1 = new THREE.Vector3();
    v.rt = randTable(dev.seed + 11, 1024); v.ri = 0;
    v.angle = 0;
    v.clack = 0;
    v.act = 0;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm;
    sm.spin += (fin(st.spin, 0) - sm.spin) * (1 - Math.exp(-f.dt * 1.2));    // the wheel spins up and runs down
    sm.kick = Math.max(0, sm.kick - f.dt * 0.5);
    const d = sm.spin * f.dt;
    v.angle = (v.angle + d) % (TAU * 1000);
    v.wheel.rotation.x = -(v.angle % TAU);                                 // (its bottom runs back under the walkers)
    v.clack = Math.min(4, v.clack + Math.abs(d) * 16 / TAU);              // sixteen ratchet teeth a turn (the sound's)
    const jam = st.jam ? 0.12 : 1;                                          // (jammed: the arcs die down to a weak crackle)
    v.act = (v.act + cl((Math.max(cl(Math.abs(sm.spin) / 0.6, 0, 1), st.jam ? 0.3 : 0) * jam * dev.glowK * (1 - 0.7 * sm.kick)) - v.act, -0.05, 0.05));   // (smoothed: never a jump)
    const act = v.act;
    v.membDv.uInner += glowStep((0.08 * act) - v.membDv.uInner);
    v.arcs.visible = f.full;
    if (!f.full) return;
    const M = D._m, col = D._col;
    const arcsOn = 4 * Math.min(1, dev.look.sparksK);                       // (the Looks' spark density: arcs ramped in and out)
    let n = 0;
    for (let a = 0; a < 4; a++) {
      v.arcT[a] += f.dt / 0.9;
      if (v.arcT[a] >= 1 || v.arcNew[a]) {                                  // a new arc from the coil to the frame
        v.arcT[a] %= 1;
        v.arcNew[a] = false;
        // from the coil to a leg of the A-frame or the wheel's hub ring - both outside the axle block, which hides anything within
        // (the device's own random run, and the points written component by component: nothing made)
        const R = v.rt;
        let ri = v.ri;
        const s = R[ri = (ri + 1) & 1023] < 0.5 ? 1 : -1, ang = R[ri = (ri + 1) & 1023] * TAU, t = 0.08 + R[ri = (ri + 1) & 1023] * 0.35, b = R[ri = (ri + 1) & 1023] * TAU;
        const p0 = v.arcP0, p1 = v.arcP1;
        p0.x = s * (0.6 + R[ri = (ri + 1) & 1023] * 0.33); p0.y = 0.5 + Math.sin(ang) * 0.27; p0.z = Math.cos(ang) * 0.27;
        if (R[ri = (ri + 1) & 1023] < 0.55) { p1.x = s * (1.95 + 0.04 * t); p1.y = 0.5 - 1.9 * t; p1.z = (R[ri = (ri + 1) & 1023] < 0.5 ? 1 : -1) * 0.94 * t; }
        else { p1.x = s * SPOKE[0][1]; p1.y = 0.5 + Math.sin(b) * 0.55; p1.z = Math.cos(b) * 0.55; }
        const pts = v.arcPath[a];
        for (let i = 0; i <= 8; i++) {
          const tt = i / 8, j = Math.sin(tt * Math.PI) * 0.2, pt = pts[i];
          pt.x = p0.x + (p1.x - p0.x) * tt + (R[ri = (ri + 1) & 1023] - 0.5) * j;
          pt.y = p0.y + (p1.y - p0.y) * tt + (R[ri = (ri + 1) & 1023] - 0.5) * j;
          pt.z = p0.z + (p1.z - p0.z) * tt + (R[ri = (ri + 1) & 1023] - 0.5) * j;
          D._toWorld(dev, pt);
        }
        v.ri = ri;
      }
      v.arcK[a] = (v.arcK[a] + cl((cl(arcsOn - a, 0, 1)) - v.arcK[a], -0.05, 0.05));
      const env = Math.sin(v.arcT[a] * Math.PI) ** 2 * (0.3 + 0.7 * act) * v.arcK[a];   // in and out over 0.9 s: smooth
      const pts = v.arcPath[a];
      for (let i = 0; i < 8; i++) {
        D._spanM(M, pts[i], pts[i + 1], 0.022);
        v.arcs.setMatrixAt(n, M);
        v.arcs.setColorAt(n, col.setScalar(env * 2.2));
        n++;
      }
    }
    v.arcs.count = n;
    v.arcs.instanceMatrix.needsUpdate = true;
    if (v.arcs.instanceColor) v.arcs.instanceColor.needsUpdate = true;
  },
  onFx(D, dev, v, m) { if (m.kind === 'hollow_crack') dev.sm.kick = 1; },
};

// --- maw: an arch of fused ribs like a jaw (3 wide, 4 high), a throat of pale light behind; nothing in it reaches for
// her - what is in her pockets goes into the tray of black chitin at her right (MAW_TRAY), a pale band of light scans her
// while it works, and the band of chitin it closes round her left wrist is hers to wear while she is the hive's (the
// snapshot's `band`, drawn with her own gear by person.js), not a part of the arch
const archAt = (z, t, k = 1) => { const c = new THREE.CatmullRomCurve3(ARCH(z, k).map(V3), false, 'centripetal'); return c.getPointAt(t); };
const MAW_TRAY = [0.985, 0.95, -0.26];    // the tray's dish: its middle (a hand's reach from where she stands, never at her: clear of the
                                          // forearms of a broad woman of 1.92 m, which swing out to 0.76 m)
KIND.maw = {
  at: [0, 1.8, 0],
  tier: 'hero', far: true,
  seats: [[0, 0.0625, 0, 0]], pose: 'maw', standin: { on: 'watch', off: 'watch', night: 'watch', mix: [['terror', 0.3]] },
  demo: { st: { busy: 1 }, occ: 1 }, reads: ['busy'],
  view: [2.0, 7.0, 0.08, 0.55, 2.4], detail: [0, 2.6, 0, 3.0, 0.4, -0.25], cam: [8, 2.4, -0.1],
  beacons: [[0, 1.85, 0.47, 2.2, BEACON.throat, (d) => (0.3 + 0.5 * (d.vis ? d.vis.busy || 0 : 0)) * d.glowK], [0, 3.9, -0.46, 0.5, 'glow']],
  pick: [[-1.62, 0, -0.56, 1.62, 4.1, 0.56]],
  budget: { draws: 7, drawsFar: 3, tris: 8000 },
  parts(q) {
    const far = q < 1;
    const bone = [], chitin = [], flesh = far ? chitin : [];
    const thin = (t) => 0.1 * (1 - 0.45 * Math.sin(t * Math.PI));
    [[0.46, 1.06, bone], [0.23, 1.0, chitin], [0.0, 0.97, chitin], [-0.23, 1.0, chitin], [-0.46, 1.06, bone]].forEach(([z, k, list]) => {
      list.push(tube(ARCH(z, k), thin, 0, { radial: 8, knot: list === bone ? 0.35 : 0, segs: 60 }));
    });
    for (let i = 1; i < 16; i++) {                                         // teeth along the inside of the front arch
      if (i === 8 || (far && i % 2)) continue;
      const t = i / 16, p = archAt(-0.46, t, 1.06), qq = archAt(-0.46, t + 0.01, 1.06);
      const dir = new THREE.Vector3(qq.y - p.y, -(qq.x - p.x), 0).normalize();   // inward, across the arch
      const tip = p.clone().addScaledVector(dir, 0.26 + 0.08 * Math.sin(i * 1.7));
      bone.push(tube([[p.x, p.y, -0.48], [tip.x, tip.y, -0.52]], 0.045, 0.004, { radial: 5 }));
    }
    for (const s of [1, -1]) chitin.push(box(0.36, 0.1, 1.1, [s * 1.45, 0.05, 0]));
    flesh.push(tube(ARCH(0.5, 1.0), 0.06, 0.06, { radial: 6, segs: 60 }));
    // the tray: a shallow dish of black chitin on a knuckled stalk of bone grown from the arch's foot
    const [tx, ty, tz] = MAW_TRAY;
    chitin.push(xf(lathe([[0, -0.05], [0.12, -0.045], [0.19, -0.015], [0.2, 0.03], [0.17, 0.0], [0.1, -0.02], [0, -0.025]], 20), [tx, ty, tz]));
    bone.push(tube([[1.3, 0.1, -0.05], [1.17, 0.45, -0.12], [tx + 0.08, ty - 0.3, tz], [tx, ty - 0.05, tz]], 0.05, 0.03, { knot: 0.12, radial: 6 }));
    return { base: { bone, chitin, flesh } };
  },
  build(D, dev, v) {
    const S = D.S;
    const near = D._nearGroup(v, v.grp);
    v.throatDv = { uColor: rawCol(0.82, 0.95, 0.88), uI: 0 };
    v.throat = D._mesh(S.g.quad, S.m.glowSoft, v.throatDv, v.grp);
    v.throat.position.set(0, 1.85, 0.47);
    v.throat.scale.set(3.6, 4.6, 1);
    v.throat.rotation.y = Math.PI;
    v.scanDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.scan = D._mesh(S.g.unitBox, S.m.glow, v.scanDv, near);
    v.sheetDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.sheet = D._mesh(S.g.quad, S.m.glowSoft, v.sheetDv, near);
    v.scan.scale.set(2.7, 0.012, 0.012); v.sheet.rotation.x = -Math.PI / 2; v.sheet.scale.set(2.97, 1, 1);   // (the frame moves them)
    // the tray's pale light: what it took from her pockets lies in it while the arch works
    v.trayDv = { uColor: rawCol(0.85, 0.95, 0.9), uI: 0 };
    v.tray = D._mesh(S.g.disc, S.m.glowSoft, v.trayDv, near);
    v.tray.position.set(MAW_TRAY[0], MAW_TRAY[1] - 0.012, MAW_TRAY[2]);
    v.tray.rotation.x = -Math.PI / 2;
    v.tray.scale.setScalar(0.16);
    v.busy = 0;
  },
  frame(D, dev, v, f) {
    const st = dev.st;
    v.busy += ((st.busy ? 1 : 0) - v.busy) * (1 - Math.exp(-f.dt * 1.5));
    dev.ph = (dev.ph + TAU * Math.min(2, Math.max(0, (0.2 + 0.3 * v.busy) * dev.look.pulseK)) * f.dt) % (TAU * 1000);   // (pulseStep's step)
    v.throatDv.uI += glowStep(((0.18 + 0.32 * v.busy) * dev.glowK * (0.78 + 0.22 * Math.sin(dev.ph))) - v.throatDv.uI);
    if (!f.full) return;
    // the scan: a band of light passing slowly up and down through the arch while it works
    const sy = 0.2 + 1.8 * (0.5 - 0.5 * Math.cos(f.t * 0.9));
    const sw = 2.7 * cl(1 - Math.pow(sy / 3.9, 3), 0, 1);
    v.scan.position.y = sy;
    v.scan.scale.x = sw;
    v.sheet.position.y = sy;
    v.sheet.scale.x = sw * 1.1;
    v.scanDv.uI += glowStep((1.2 * v.busy * dev.glowK) - v.scanDv.uI);
    v.sheetDv.uI += glowStep((0.18 * v.busy * dev.glowK) - v.sheetDv.uI);
    v.trayDv.uI += glowStep(((0.06 + 0.3 * v.busy) * dev.glowK * (0.78 + 0.22 * Math.sin(dev.ph * 0.5))) - v.trayDv.uI);
  },
};

// --- echo: a tall bell of dark glass over a low bone bench; she sits upright on it (poses.js), and a resonator plate on a
// jointed arm from the bell's crown rests at the side of her jaw - never at her throat, nothing at her mouth
const ECHO_FLOOR = 0.0625;                 // the anchor's carpet: where her soles are (Kind.body_at)
const ECHO_TOP = ECHO_FLOOR + ECHO_SEAT;   // the bench's top, under her (poses.js seats her at ECHO_SEAT over her soles)
// the bell's glass: anchors.js' BELL let out by 8-13 % (a tall broad woman's elbows, the hem of her skirt and the sway of her
// head keep 3 cm from it)
const ECHO_BELL = BELL.map(([r, y]) => [r * (1.08 + 0.05 * Math.sin(Math.PI * Math.min(1, y / 2.1))), y]);
// the bench's section, [z, y] round it from the front edge over the top to the back and home underneath. The top: 2 mm under
// the lowest any woman of 1.44 to 1.92 m brings the backs of her thighs there (poses.js seatLow: they rise to the knee on a
// tall one, fall to it on a short one)
const ECHO_SADDLE = [[-0.168, 0.203], [-0.162, 0.2175], [-0.14, 0.2262], [-0.1, 0.2322], [-0.065, 0.2325], [-0.02, 0.2288], [0.02, 0.2258], [0.056, 0.2252], [0.078, 0.232], [0.098, 0.252],
  [0.112, ECHO_TOP], [0.124, 0.256], [0.122, 0.232], [0.075, 0.194], [0, 0.19], [-0.08, 0.196], [-0.15, 0.19]];
// the plate on her head (her head's own frame, skin pixels: +x her right, -z her face, y up from the head's base): against the
// side of the jaw, flat on whatever hair lies there, before the hair that hangs behind her ears and behind the locks that
// frame her face (z -1.5..0.1 is free on every head)
const PLATE_Y = 1.55, PLATE_Z = -0.78;
const ECHO_CROWN = [0.2, 2.135, 0], ECHO_LINK = Array.from({ length: 12 }, (_, i) => ({ r: 0.0165 + 0.0008 * i }));   // the arm's root; its vertebrae, thicker toward it
function fitPlate(m, v) {
  const at = v.plateAt, z0 = PLATE_Z - 0.8, z1 = PLATE_Z + 0.75;
  const h = girthOf(m, 'head', 0.3, 2.6, { x0: 2, z0, z1, hung: true });  // (a braid from behind her ear: the plate lies above its root)
  at.y = Math.min(3, Math.max(PLATE_Y, h.n ? h.y1 + 1.2 : 0));
  const g = girthOf(m, 'head', at.y - 1, at.y + 1, { x0: 2, z0, z1, hung: false });
  at.x = Math.max(4, g.n ? g.x1 : 4.5) + 0.37;
  const t = girthOf(m, 'shoulderR', 0, 99);
  v.shTop = t.n ? t.y1 : 1.75;
}
KIND.echo = {
  at: [0, 1.0, 0],
  tier: 'standard', far: true,
  seats: [[0, 0.0625, 0, 0]], pose: 'echo', standin: { on: 'silence', off: 'silence', night: 'doze', mix: [['speak', 0.4]] },
  demo: { st: { on: 1 }, occ: 1 }, reads: ['on'],
  view: [1.1, 4.0, 0.12, 0.55, 2.4], detail: [0, 1.0, 0, 1.6, 0.6, 0.15], cam: [4.5, 1.8, -0.12],
  beacons: [[0, 1.1, 0, 0.9, 'glow', (d) => (0.2 + 0.6 * (d.st.on ? 1 : 0)) * d.glowK], [0, 2.28, 0, 0.35, 'glow']],
  pick: [[-0.84, 0, -0.84, 0.84, 2.62, 0.84]],
  budget: { draws: 8, drawsFar: 4, tris: 6000 },
  parts(q) {
    const chitin = [], bone = [];
    chitin.push(torus(0.79, 0.04, [0, 0.04, 0], [Math.PI / 2, 0, 0], 7, 36));   // the foot: low and wide (her soles and her hem inside it)
    chitin.push(cyl(0.2, 0.27, 0.16, 12, [0, 2.21, 0]));
    chitin.push(tube([[0, 2.29, 0], [0, 2.45, 0.02], [0.05, 2.6, 0.1]], 0.05, 0.015));
    for (let k = 0; k < 8; k++) {                                          // ribs running down the outside of the glass
      const a = k / 8 * TAU + 0.2;
      chitin.push(tube(ECHO_BELL.slice(0, 6).map(([r, y]) => [Math.cos(a) * (r + 0.02), y, Math.sin(a) * (r + 0.02)]), 0.022, 0.03, { radial: 5 }));
    }
    // the low bench: a slab of bone carved to a saddle - under the backs of her thighs, which lie to the front on a short
    // woman and to the back on a tall one (within 25 mm of them all), its cantle at ECHO_TOP behind her - clear of her calves,
    // ribbed underneath, on four knuckled legs; no wider than she sits, so that a skirt falls free on both sides of it
    bone.push(slabX(ECHO_SADDLE, 0.165, q));
    for (const z of [-0.13, -0.03, 0.07]) bone.push(tube([[-0.155, ECHO_TOP - 0.066, z], [0, ECHO_TOP - 0.092, z], [0.155, ECHO_TOP - 0.066, z]], 0.016, 0.016, { radial: 5 }));
    for (const [x, z] of [[0.13, -0.13], [-0.13, -0.13], [0.125, 0.07], [-0.125, 0.07]]) {
      bone.push(tube([[x, ECHO_TOP - 0.06, z], [x * 1.03, (ECHO_TOP + ECHO_FLOOR) / 2 - 0.01, z * 1.06], [x * 1.06, ECHO_FLOOR + 0.01, z * 1.12]], 0.028, 0.022, { knot: 0.07, cap: true }));
    }
    for (const s of [1, -1]) bone.push(tube([[s * 0.136, ECHO_FLOOR + 0.07, -0.14], [s * 0.13, ECHO_FLOOR + 0.07, 0.08]], 0.012, 0.012, { radial: 5 }));
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    const near = D._nearGroup(v, v.grp);
    v.bellDv = { uLL: dev.u.uLL, uTint: rawCol(0.012, 0.03, 0.03), uAlpha: 0.55, uMistC: rawCol(0.4, 0.75, 0.6), uMist: 0 };
    for (const [mat, ro] of [[S.m.glassB, 8], [S.m.glassF, 9]]) { const m = D._mesh(S.g.bell, mat, v.bellDv, ro === 8 ? near : v.grp); m.renderOrder = ro; }
    v.voiceDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.voice = D._mesh(S.g.ring, S.m.glow, v.voiceDv, v.grp);
    v.voiceT = 0;
    // the resonator plate and its arm, a chain of small vertebrae (placed at her jaw every frame)
    v.arm = D._inst(S.g.link, S.m.chitin, dev.u, ECHO_LINK.length, v.att);
    v.plateAt = new THREE.Vector3(4.87, PLATE_Y, PLATE_Z); v.shTop = 1.75; v.fitM = null;
    v.plate = D._mesh(S.g.plate, S.m.chitin, dev.u, v.att);
    v.plateDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.plateGlow = D._mesh(S.g.plateGlow, S.m.glow, v.plateDv, v.att);   // (drawn before the bell's glass, as the voice ring: dimmed by it)
    v.arm.visible = v.plate.visible = v.plateGlow.visible = false;
  },
  frame(D, dev, v, f) {
    const st = dev.st, e = f.occ[0], on = !!(st.on && e);
    // her voice kept: a faint ring of light rising through the glass while she is made to speak
    v.voiceT = (v.voiceT + f.dt / 2.4) % 1;
    const y = 0.3 + v.voiceT * 1.7;
    let r = 0.7;
    for (let i = 1; i < ECHO_BELL.length; i++) if (ECHO_BELL[i][1] >= y) { const a = ECHO_BELL[i - 1], b = ECHO_BELL[i]; r = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]); break; }
    v.voice.position.y = y;
    v.voice.scale.setScalar(r - 0.01);
    v.voiceDv.uI += glowStep((on ? 0.5 * Math.sin(v.voiceT * Math.PI) * dev.glowK : 0) - v.voiceDv.uI);
    v.bellDv.uMist = (v.bellDv.uMist + cl(((on ? 0.18 : 0.05) * dev.look.hazeK) - v.bellDv.uMist, -0.01, 0.01));
    const m = f.full && D._model(e);
    v.arm.visible = v.plate.visible = v.plateGlow.visible = !!m;
    if (!m) return;
    // the plate, turned with her head, against the side of her jaw (sized for her head); its membrane glows faintly with
    // the voice it takes. Her right shoulder, drawn up or leant on, pushes it up along the jaw before it
    const hd = m.j.head, ks = m.s / 0.053, px = D._v[0], sh = D._v[1], up = D._v[2];
    if (v.fitM !== bodyOf(m)) { v.fitM = bodyOf(m); fitPlate(m, v); }
    px.copy(v.plateAt);
    sh.x = 0; sh.y = v.shTop; sh.z = 0; hd.worldToLocal(m.j.shoulderR.localToWorld(sh));
    up.x = 0; up.y = v.shTop + 1; up.z = 0; hd.worldToLocal(m.j.shoulderR.localToWorld(up)); up.sub(sh);
    const lean = Math.sqrt(Math.max(0, 1 - up.y * up.y)) * 2.6;           // (as far as the shoulder's top can reach over its middle)
    const over = cl(-(up.x * (px.x - sh.x) + up.z * (px.z - sh.z)) / Math.max(0.3, up.y), -lean, lean);
    px.y = cl(sh.y + over + 1.5, px.y, 4.6);
    const ex = px.x + 0.3, ey = px.y, ez = px.z;
    hd.localToWorld(px);
    D._worldQuat(hd, D._q);
    v.plate.position.copy(px); v.plate.quaternion.copy(D._q); v.plate.scale.setScalar(ks);
    v.plateGlow.position.copy(px); v.plateGlow.quaternion.copy(D._q); v.plateGlow.scale.setScalar(ks);
    v.plateDv.uI += glowStep(((on ? 0.22 + 0.25 * Math.sin(v.voiceT * Math.PI) : 0.06) * dev.glowK) - v.plateDv.uI);
    // its arm: from the plate out before the hair at her side and up in one long curve to the bell's crown
    const M = D._m, a = D._v[1], b = D._v[2], c1 = D._v[3], c2 = D._v[4], c3 = D._v[5], E = hd.matrixWorld.elements, o = 0.2 / m.s;
    a.x = ex; a.y = ey; a.z = ez; hd.localToWorld(a);
    c1.x = a.x + (E[0] - 0.3 * E[8]) * o; c1.y = a.y + (E[1] - 0.3 * E[9]) * o; c1.z = a.z + (E[2] - 0.3 * E[10]) * o;   // (E: her head's own right, and a little before her)
    c3.x = ECHO_CROWN[0]; c3.y = ECHO_CROWN[1]; c3.z = ECHO_CROWN[2]; D._toWorld(dev, c3);
    c2.x = ECHO_CROWN[0] + 0.34; c2.y = ECHO_CROWN[1] - 0.09; c2.z = ECHO_CROWN[2] - 0.06; D._toWorld(dev, c2);
    const ax = a.x, ay = a.y, az = a.z, N = ECHO_LINK.length;
    for (let i = 1; i <= N; i++) {
      const t = i / N, w = 1 - t, k0 = w * w * w, k1 = 3 * w * w * t, k2 = 3 * w * t * t, k3 = t * t * t;
      b.x = k0 * ax + k1 * c1.x + k2 * c2.x + k3 * c3.x; b.y = k0 * ay + k1 * c1.y + k2 * c2.y + k3 * c3.y; b.z = k0 * az + k1 * c1.z + k2 * c2.z + k3 * c3.z;
      D._spanK(M, a, b, ECHO_LINK[i - 1]); v.arm.setMatrixAt(i - 1, M);
      a.copy(b);
    }
    v.arm.instanceMatrix.needsUpdate = true;
  },
};

// --- vine: a thick glistening vine hanging from the ceiling, pale weeping pods at its end, over a chitin basin
KIND.vine = {
  at: [0, -1.8, 0],
  low: -2.6,
  tier: 'fixture', far: true,
  seats: [], pose: null,
  demo: { st: { pods: 0.8 }, occ: 0 }, reads: ['pods'],
  view: [-2.2, 5.0, 0.05, 0.55, 2.4], detail: [0, -2.5, 0, 1.6, 0.5, 0.05], cam: [5, 1.2, -0.1],
  beacons: [[0, -2.46, 0, 0.6, BEACON.pods, (d) => (0.2 + 0.5 * d.sm.pods) * d.glowK]],
  pick: [[-0.22, -2.72, -0.22, 0.22, 0, 0.22]],
  budget: { draws: 7, drawsFar: 4, tris: 3500 },
  parts(q) {
    const far = q < 1;
    const sinew = [], flesh = far ? sinew : [];
    sinew.push(tube(VINE, 0.12, 0.075, { radial: 9 }));
    if (!far) {
      const coil = [], curve = new THREE.CatmullRomCurve3(VINE.map(V3));
      for (let i = 0; i <= 40; i++) {
        const t = i / 40, a = t * TAU * 5, c = curve.getPointAt(Math.min(0.97, t));
        const r = 0.12 + (0.075 - 0.12) * t + 0.02;
        coil.push([c.x + Math.cos(a) * r, c.y, c.z + Math.sin(a) * r]);
      }
      flesh.push(tube(coil, 0.02, 0.011, { radial: 5 }));
    }
    flesh.push(sph(0.13, [0, -2.42, 0], [1, 0.7, 1], 10, 7));
    return { sway: { sinew, flesh } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.sway = new THREE.Group();
    v.grp.add(v.sway);
    D._static(dev, v, 'sway', v.sway);
    v.podDv = { uLL: dev.u.uLL, uTint: rawCol(0.86, 0.85, 0.74), uAlpha: 0.82, uVeinC: rawCol(0.6, 0.72, 0.5), uVein: 0.3,
      uInnerC: rawCol(0.75, 0.9, 0.62), uInner: 0, uSeed: dev.seed % 7 };
    D._memb(v, v.podDv);
    v.pods = D._inst(S.g.pod, S.m.membF, v.podDv, 6, v.sway, true);
    D._farGeo(v, v.pods, S.g.podFar);
    v.pods.renderOrder = 9;
    v.podAt = [];
    const r = seeded(dev.seed);
    for (let k = 0; k < 6; k++) {
      const a = k / 6 * TAU + r() * 0.5;
      v.podAt.push({ p: new THREE.Vector3(Math.cos(a) * 0.11, -2.46 - r() * 0.1, Math.sin(a) * 0.11), q: new THREE.Quaternion().setFromUnitVectors(UP,
        new THREE.Vector3(-Math.cos(a) * 0.22, 1, -Math.sin(a) * 0.22).normalize()), s: 0.8 + r() * 0.4 });
    }
    // drops weeping from the pods into the basin, and the basin itself on the floor below (found when built)
    const near = D._nearGroup(v, v.grp);
    v.dropDv = { uColor: rawCol(0.75, 0.85, 0.62), uI: 0.7, uSize: 0.035 };
    v.drops = D._points(8, v.dropDv, near, dev.seed);
    v.dropT = v.drops.userData.t = new Float32Array(8).map(() => Math.random());
    const floor = D._floorBelow(dev, 2, 9);
    v.floorY = floor;
    v.basin = new THREE.Group();
    v.basin.position.set(0, floor, 0);
    v.grp.add(v.basin);
    D._mesh(S.g.basin, S.m.chitin, dev.u, v.basin);
    const bnear = D._nearGroup(v, v.basin);
    D._mesh(S.g.basinRim, S.m.bone, dev.u, bnear);
    const gel = D._mesh(S.g.disc, S.m.membF, { uLL: dev.u.uLL, uTint: rawCol(0.42, 0.5, 0.36), uAlpha: 0.85, uVeinC: rawCol(0.5, 0.6, 0.4), uVein: 0.1,
      uInnerC: rawCol(0.5, 0.7, 0.4), uInner: 0.05, uSeed: 2 }, bnear);
    gel.rotation.x = -Math.PI / 2;
    gel.position.y = 0.2;
    gel.scale.setScalar(0.47);
    v.podQ = -1;
  },
  frame(D, dev, v, f) {
    const st = dev.st, sm = dev.sm;
    sm.pods += (cl(fin(st.pods, 0.5), 0, 1) - sm.pods) * (1 - Math.exp(-f.dt * 1.2));
    v.sway.rotation.x = Math.sin(f.t * TAU / 9 + dev.seed) * 0.025; v.sway.rotation.z = Math.cos(f.t * TAU / 11 + dev.seed) * 0.02;
    const pq = Math.round(sm.pods * 100);
    if (pq !== v.podQ) {
      v.podQ = pq;
      const M = D._m, sc = D._v[5];
      for (let i = 0; i < v.podAt.length; i++) {
        const p = v.podAt[i], s = (0.45 + 0.6 * sm.pods) * p.s;
        v.pods.setMatrixAt(i, M.compose(p.p, p.q, sc.set(s, s, s)));
      }
      v.pods.instanceMatrix.needsUpdate = true;
    }
    pulseStep(dev, 0.25, f);
    v.podDv.uInner += glowStep((0.12 * sm.pods * dev.glowK * (0.78 + 0.22 * Math.sin(dev.ph))) - v.podDv.uInner);
    // drops: more of them the fuller the pods; each falls from a pod to the gel
    if (!f.full) return;
    const pos = v.drops.geometry.attributes.position, col = v.drops.geometry.attributes.color;
    const fall = Math.max(0.1, -2.55 - (v.floorY + 0.2));
    for (let i = 0; i < 8; i++) {
      v.dropT[i] += f.dt * (0.15 + 0.6 * sm.pods) / Math.sqrt(fall);
      if (v.dropT[i] >= 1) v.dropT[i] -= 1;
      const t = v.dropT[i], on = i < 2 + Math.round(6 * sm.pods);
      const p = v.podAt[i % 6].p;
      pos.setXYZ(i, p.x * 0.9, -2.55 - t * t * fall, p.z * 0.9);
      const k = on ? Math.sin(Math.min(1, t * 1.2) * Math.PI) : 0;
      col.setXYZ(i, k, k, k);
    }
    pos.needsUpdate = col.needsUpdate = true;
  },
};

// --- skin vat: a vat of murky fluid on the anchor, a pale empty husk hanging in it, growing (indistinct: no detail)
KIND.skinvat = {
  at: [0, 2.0, 0],
  tier: 'fixture', far: true,
  seats: [], pose: null,
  demo: { st: { grow: 0.65 }, occ: 0 }, reads: ['grow'],
  view: [2.0, 4.0, 0.1, 0.55, 2.4], detail: [0, 2.0, 0, 2.0, 0.4, 0.05], cam: [5, 2.2, -0.1],
  beacons: [[0, 1.2, 0, 0.8, 'glow'], [0, 2.0, 0, 0.9, '#6f8452', (d) => 0.4 * d.glowK]],
  pick: [[-0.56, 1.0, -0.56, 0.56, 3.5, 0.56]],
  budget: { draws: 7, drawsFar: 4, tris: 6000 },
  parts(q) {
    const chitin = [], bone = q < 1 ? chitin : [];
    chitin.push(cyl(0.52, 0.55, 0.12, 16, [0, 1.06, 0]));
    chitin.push(torus(0.5, 0.04, [0, 1.13, 0], [Math.PI / 2, 0, 0], 6, 24));
    chitin.push(cyl(0.54, 0.5, 0.16, 16, [0, 2.93, 0]));
    for (let k = 0; k < 6; k++) {
      const a = k / 6 * TAU;
      chitin.push(tube([[Math.cos(a) * 0.5, 1.12, Math.sin(a) * 0.5], [Math.cos(a) * 0.53, 2.0, Math.sin(a) * 0.53], [Math.cos(a) * 0.5, 2.86, Math.sin(a) * 0.5]], 0.028, 0.028));
    }
    for (let k = 0; k < 3; k++) {
      const a = k / 3 * TAU + 0.5;
      chitin.push(tube([[Math.cos(a) * 0.25, 3.0, Math.sin(a) * 0.25], [Math.cos(a) * 0.3, 3.3, Math.sin(a) * 0.3], [Math.cos(a) * 0.55, 3.45, Math.sin(a) * 0.55]], 0.045, 0.045));
    }
    bone.push(tube([[0, 2.86, 0], [0, 2.74, 0], [0.04, 2.66, 0], [0.0, 2.62, 0]], 0.02, 0.012));
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    const near = D._nearGroup(v, v.grp);
    // the husk: a few pale, soft shapes (head, a long sack of a body, limp arms and legs) in one draw, drawn first so the
    // fluid veils it
    v.husk = new THREE.Group();
    v.husk.position.set(0, 2.62, 0);
    near.add(v.husk);
    v.huskDv = { uLL: dev.u.uLL, uTint: rawCol(0.9, 0.84, 0.78), uAlpha: 0.7, uVeinC: rawCol(0.7, 0.55, 0.55), uVein: 0.2,
      uInnerC: rawCol(0.75, 0.95, 0.8), uInner: 0.1, uSeed: dev.seed % 9 };
    D._memb(v, v.huskDv, true);
    const hm = D._mesh(S.g.husk, S.m.membF, v.huskDv, v.husk);
    hm.renderOrder = 6;
    v.fluidDv = { uLL: dev.u.uLL, uTint: rawCol(0.16, 0.2, 0.13), uAlpha: 0.26, uMistC: rawCol(0.42, 0.5, 0.33), uMist: 0.42 };
    const fl = D._mesh(S.g.vatFluid, S.m.glassF, v.fluidDv, v.grp);
    fl.renderOrder = 7;
    v.glassDv = { uLL: dev.u.uLL, uTint: rawCol(0.04, 0.09, 0.07), uAlpha: 0.12, uMistC: rawCol(0.4, 0.5, 0.3), uMist: 0 };
    for (const [mat, ro] of [[S.m.glassB, 8], [S.m.glassF, 9]]) { const m = D._mesh(S.g.vatGlass, mat, v.glassDv, ro === 8 ? near : v.grp); m.renderOrder = ro; }
    v.glowDv = { uColor: dev.u.uGlowC, uI: 0 };
    v.glow = D._mesh(S.g.quad, S.m.glowSoft, v.glowDv, v.grp);
    v.glow.position.set(0, 1.2, 0); v.glow.rotation.x = -Math.PI / 2; v.glow.scale.setScalar(0.9);
  },
  frame(D, dev, v, f) {
    const sm = dev.sm;
    sm.grow += (cl(fin(dev.st.grow, 0), 0, 1) - sm.grow) * (1 - Math.exp(-f.dt * 1.0));
    const g = 0.25 + 0.75 * sm.grow;
    v.husk.scale.setScalar(g);
    v.husk.rotation.y = Math.sin(f.t * 0.12 + dev.seed) * 0.35;
    v.huskDv.uAlpha = (0.35 + 0.45 * sm.grow) * (v.huskDv.aK || 1);
    pulseStep(dev, 0.2, f);
    v.glowDv.uI += glowStep((0.35 * dev.glowK * (0.78 + 0.22 * Math.sin(dev.ph))) - v.glowDv.uI);
  },
};

// --- rest: a ribbed niche glowing faintly; nexus: the Cantor's dais, a slowly turning ring of glyphs
KIND.rest = {
  at: [0, 1.1, 0.2],
  tier: 'row', batch: true, far: true,
  seats: [], pose: null,
  demo: { st: {}, occ: 0 }, reads: [],
  view: [1.2, 3.8, 0.12, 0.55, 2.4], detail: [0, 1.3, 0.3, 2.4, 0.4, 0.1], cam: [4, 1.6, -0.1],
  beacons: [[0, 1.0, 0.62, 0.7, 'glow']],
  pick: [[-0.68, 0, 0, 0.68, 2.6, 0.8]],
  budget: { draws: 0, drawsFar: 0, tris: 4000 },
  ownGlow: true,
  parts(q) {
    const chitin = [], flesh = [], glow = [];
    for (let k = 0; k <= 6; k++) {
      const a = k / 6 * Math.PI, c = Math.cos(a), s = Math.sin(a);
      chitin.push(tube([[c * 0.62, 0, 0.1 + s * 0.42], [c * 0.66, 1.3, 0.14 + s * 0.44], [c * 0.5, 2.15, 0.2 + s * 0.36], [c * 0.2, 2.48, 0.3 + s * 0.2], [0, 2.54, 0.38]],
        0.05, 0.03, { radial: 6 }));
    }
    flesh.push(cyl(0.6, 0.62, 2.4, 14, [0, 1.2, 0.12], [0, 0, 0], true, -(Math.PI - 0.5) / 2, Math.PI - 0.5));
    for (const x of [-0.28, 0, 0.28]) glow.push(tube([[x, 0.15, 0.62], [x * 1.1, 1.0, 0.64], [x * 0.9, 1.9, 0.56]], 0.012, 0.008, { radial: 4 }));
    return { base: { chitin, flesh, glow } };
  },
  build(D, dev, v) {},
  frame(D, dev, v, f) {
    pulseStep(dev, 0.15, f);
    v.gdv.uI += glowStep((0.45 * dev.glowK * (0.78 + 0.22 * Math.sin(dev.ph))) - v.gdv.uI);
  },
};
KIND.nexus = {
  at: [0, 0.8, 0],
  tier: 'fixture', far: true,
  seats: [], pose: null,
  demo: { st: { glyphs: 0.8 }, occ: 0 }, reads: ['glyphs'],
  view: [0.9, 5.2, 0.35, 0.55, 2.4], detail: [0, 1.5, 0, 3.0, 0.4, 0.3], cam: [6, 2.4, -0.25],
  beacons: [[0, 1.55, 0, 1.4, 'glow'], [0, 0.3, 0, 1.2, 'glow', (d) => 0.6 * d.glowK]],
  pick: [[-1.52, 0, -1.52, 1.52, 1.72, 1.52]],
  budget: { draws: 4, drawsFar: 4, tris: 3000 },
  parts(q) {
    const chitin = [], bone = [];
    chitin.push(cyl(1.25, 1.32, 0.26, 28, [0, 0.13, 0]));
    bone.push(torus(1.25, 0.035, [0, 0.26, 0], [Math.PI / 2, 0, 0], 6, 40));
    bone.push(torus(0.92, 0.025, [0, 0.265, 0], [Math.PI / 2, 0, 0], 6, 36));
    for (let k = 0; k < 8; k++) {
      const a = k / 8 * TAU;
      bone.push(tube([[Math.cos(a) * 0.32, 0.27, Math.sin(a) * 0.32], [Math.cos(a + 0.1) * 0.62, 0.275, Math.sin(a + 0.1) * 0.62], [Math.cos(a) * 0.9, 0.27, Math.sin(a) * 0.9]], 0.022, 0.016, { radial: 5 }));
      chitin.push(tube([[Math.cos(a) * 1.3, 0.0, Math.sin(a) * 1.3], [Math.cos(a) * 1.5, 0.0, Math.sin(a) * 1.5]], 0.05, 0.01, { radial: 5 }));
    }
    return { base: { chitin, bone } };
  },
  build(D, dev, v) {
    const S = D.S;
    v.ring = D._mesh(S.g.glyphBand, S.m.tex, v.ringDv = { uTex: S.tex.glyphs, uCell: new THREE.Vector4(0, 0, 3, 1), uColor: dev.u.uGlowC, uI: 0, uPane: 0 }, v.grp);
    v.ring.position.y = 1.55;
    v.floor = D._mesh(S.g.glyphDisc, S.m.tex, v.floorDv = { uTex: S.tex.glyphs, uCell: new THREE.Vector4(0, 0, 2, 1), uColor: dev.u.uGlowC, uI: 0, uPane: 0 }, v.grp);
    v.floor.position.y = 0.275;
  },
  frame(D, dev, v, f) {
    v.ring.rotation.y = (v.ring.rotation.y + f.dt * 0.12) % TAU;
    v.floor.rotation.y = (v.floor.rotation.y - f.dt * 0.07) % TAU;
    dev.sm.on += (cl(fin(dev.st.glyphs, 0), 0, 1) - dev.sm.on) * (1 - Math.exp(-f.dt * 1.2));   // (the Cantor speaking for the hive)
    pulseStep(dev, 0.25, f);
    const k = dev.glowK * (0.78 + 0.22 * Math.sin(dev.ph));
    v.ringDv.uI += glowStep(((0.35 + 0.65 * dev.sm.on) * 0.9 * k) - v.ringDv.uI);
    v.floorDv.uI += glowStep(((0.5 + 0.5 * dev.sm.on) * 0.6 * k) - v.floorDv.uI);
  },
};

// ------------------------------------------------------------------------------------------------- the registry
// the kinds' own modules (the deck aggregators; empty until WP-31 lists them): a v1 kind is never replaced
const V1_KINDS = Object.freeze(Object.keys(KIND));
for (const M of [FOLD, WORKS, ENGINE, EVERY]) {
  const K = M && M.KIND, SND = M && M.SOUND;
  if (K) for (const k in K) if (!(k in KIND) && K[k] && typeof K[k].parts === 'function') KIND[k] = K[k];
  if (SND) for (const k in SND) if (!has(SOUNDING, k) && typeof SND[k] === 'function') SOUNDING[k] = SND[k];
}
// every entry with its v2 fields filled from its tier's defaults (CLIENT 3.1): read every frame, never written
const ZERO3 = Object.freeze([0, 0, 0]);
for (const k in KIND) {
  const K = KIND[k];
  K.tier = tierOf(K);
  K._lod = lodOf(K);
  K._budget = budgetOf(K);
  if (!Array.isArray(K.at) || K.at.length < 3) K.at = ZERO3;
  if (!Array.isArray(K.origin) || K.origin.length < 3 || !K.origin.slice(0, 3).every(Number.isFinite)) K.origin = ZERO3;
  if (!Number.isFinite(K.low)) K.low = 0;
  if (!Array.isArray(K.seats)) K.seats = [];
  if (!Array.isArray(K.beacons)) K.beacons = [];
  if (!Array.isArray(K.reads)) K.reads = [];
  if (!Array.isArray(K.pick)) K.pick = [];
  if (typeof K.layoutOf !== 'function') K.layoutOf = null;
  if (!K.demo || typeof K.demo !== 'object') K.demo = { st: {}, occ: K.seats.length };
  if (!Array.isArray(K.view)) K.view = VIEW_BY[K.tier];
  if (!Array.isArray(K.detail)) K.detail = DETAIL_BY[K.tier];
  if (!Array.isArray(K.cam)) K.cam = CAM_BY[K.tier];
  if (K.seats.length && !K.standin) K.standin = STANDIN;
  if (typeof K.build !== 'function') K.build = () => {};
  if (typeof K.frame !== 'function') K.frame = () => {};
  // its sound: the SOUNDING entry its sound.fn names, else its own (CLIENT 3.1: sound {r, fn})
  const fn = K.sound && typeof K.sound.fn === 'string' && has(SOUNDING, K.sound.fn) ? K.sound.fn : (has(SOUNDING, k) ? k : null);
  K._snd = fn ? SOUNDING[fn] : null;
}
export const DEVICE_KINDS = Object.keys(KIND);
// the kinds that ship with the v1 hives (always live) and the shown state of each kind (CLIENT 6.34: the gallery's and
// the tour's tables now live in the kinds)
export { V1_KINDS };

// the kinds that sound (SOUNDING's keys: every one a kind - the registry-sync test)
export const soundKinds = () => Object.keys(SOUNDING);
// a kind's KIND v2 entry itself (the hub's stand-ins, carried holds, crown sockets and service tables read it): read only
export function kindDef(kind) { return typeof kind === 'string' && has(KIND, kind) ? KIND[kind] : null; }

// What tests and tools read of a kind (CLIENT 3.1): a fresh copy (nothing of it is the kind's own object)
export function kindMeta(kind) {
  const K = typeof kind === 'string' && has(KIND, kind) ? KIND[kind] : null;
  if (!K) return null;
  const pose = K.seats.length ? (K.pose === undefined ? kind : K.pose) : null;
  return {
    kind, tier: K.tier, lod: Object.assign({}, K._lod), at: K.at.slice(), low: K.low, seats: K.seats.map((s) => s.slice()), pose: Array.isArray(pose) ? pose.slice() : pose,
    demo: JSON.parse(JSON.stringify(K.demo)), view: K.view.slice(), detail: K.detail.slice(), cam: K.cam.slice(), budget: Object.assign({}, K._budget),
    carried: !!K.carried, span: K.span || null, batch: !!K.batch, far: !!K.far, beacons: K.beacons.length, reads: K.reads.slice(), pick: K.pick.map((b) => b.slice()),
    sound: K.sound ? Object.assign({}, K.sound) : (has(SOUNDING, kind) ? { r: SOUND_R } : null), standin: K.standin ? JSON.parse(JSON.stringify(K.standin)) : null,
    stub: !!K.stub, v1: V1_KINDS.includes(kind), onFx: typeof K.onFx === 'function', origin: K.origin.slice(0, 3),
    atOf: typeof K.atOf === 'function', layoutOf: !!K.layoutOf, variant: typeof K.variant === 'function', hx: typeof K.hx === 'function', sig: typeof K.sig === 'function',
    soundFn: K._snd ? (K.sound && typeof K.sound.fn === 'string' && has(SOUNDING, K.sound.fn) ? K.sound.fn : kind) : null,
  };
}

// where an effect happened: its `pos`, then its further anchors - `also: [[x, y, z], ...]`, one effect at several devices
// (an inner and an outer gallery round one spire: the bolt and its crack play once, at pos; every device named hears it
// and everybody held there flinches) -, each cell once and at most FX_PLACES of them; [] for a message without a place
const FX_PLACES = 8;
export function fxPlaces(m) {
  const out = [], seen = [];
  if (!m || !Array.isArray(m.pos)) return out;
  const add = (p) => {
    if (out.length >= FX_PLACES || !Array.isArray(p) || p.length < 3) return;
    const q = [Number(p[0]), Number(p[1]), Number(p[2])];
    if (!q.every(Number.isFinite)) return;
    const key = keyOf(q);
    if (!seen.includes(key)) { seen.push(key); out.push(q); }
  };
  add(m.pos);
  if (out.length && Array.isArray(m.also)) for (let i = 0; i < m.also.length && i < 32; i++) add(m.also[i]);
  return out;
}

// ------------------------------------------------------------------------------------------------- cross-device batches
// One batch (CLIENT 3.5): the static part `part` ('base' or 'far') of the kind `kv` on deck `deck`, drawn for every device
// in it by one InstancedMesh per material. Each mesh's geometry shares the merged part's attributes by reference (nothing
// copied) and adds the instance columns iA (sky light, block light, power, glow strength) and iC (glow colour) - the lit
// materials' and the glow's own iA (a lit surface glows with uGlowI, the glow part with its own strength), one iC.
// Rows: add appends, remove swaps the last row into the hole (O(1)), set rewrites a row's columns; capacity doubles when
// full (the only allocation: never in steady state).
// a set of flex tubes (biomech.flexTubes' geometry: n tubes of seg + 1 rings of radial + 1 vertices, CLIENT 1.4) laid by
// the hub's own setter - the same tube as biomech's set: points on a line from a to b sagging `sag` metres (along -up,
// world down by default), a frame carried along it (parallel transport), a ring of radius r round each point - in plain
// arithmetic on its own arrays: no vector methods, so a frame's cords and arms make no garbage (a number passed between
// calls that are not inlined is a new heap number each time)
class Flex {
  constructor(fl) {
    this.fl = fl;
    this.geometry = fl.geometry;
    this.n = fl.n; this.seg = fl.seg; this.radial = fl.radial;
    this.ring = fl.radial + 1;
    this.per = (fl.seg + 1) * this.ring;
    this.P = fl.geometry.attributes.position; this.N = fl.geometry.attributes.normal;
    this.pos = this.P.array; this.nor = this.N.array;
    this.px = new Float64Array(fl.seg + 1); this.py = new Float64Array(fl.seg + 1); this.pz = new Float64Array(fl.seg + 1);
    this.cs = new Float64Array(this.ring); this.sn = new Float64Array(this.ring);
    for (let j = 0; j < this.ring; j++) { this.cs[j] = Math.cos(j / fl.radial * TAU); this.sn[j] = Math.sin(j / fl.radial * TAU); }
    this.mesh = null;
    this.dirty = false;
  }
  set(i, a, b, sag = 0.1, r = 0.012, up = null) {
    if (i < 0 || i >= this.n) return;
    const seg = this.seg, px = this.px, py = this.py, pz = this.pz;
    const ux = up ? up.x : 0, uy = up ? up.y : 1, uz = up ? up.z : 0;
    const ax = a.x, ay = a.y, az = a.z, dx = b.x - ax, dy = b.y - ay, dz = b.z - az;
    for (let k = 0; k <= seg; k++) {
      const t = k / seg, s = 4 * sag * t * (1 - t);
      px[k] = ax + dx * t - ux * s; py[k] = ay + dy * t - uy * s; pz[k] = az + dz * t - uz * s;
    }
    const pos = this.pos, nor = this.nor, cs = this.cs, sn = this.sn, ring = this.ring, o3 = i * this.per * 3;
    let nx = 0, ny = 0, nz = 0, qx = 0, qy = 1, qz = 0;                      // (the normal; the last tangent)
    for (let k = 0; k <= seg; k++) {
      const k0 = k > 0 ? k - 1 : 0, k1 = k < seg ? k + 1 : seg;
      let tx = px[k1] - px[k0], ty = py[k1] - py[k0], tz = pz[k1] - pz[k0];
      const tl = tx * tx + ty * ty + tz * tz;
      if (tl < 1e-12) { tx = 0; ty = 1; tz = 0; } else { const il = 1 / Math.sqrt(tl); tx *= il; ty *= il; tz *= il; }
      if (k === 0) {
        let wx = ux, wy = uy, wz = uz;
        if (wx * wx + wy * wy + wz * wz < 1e-9) { wx = 0; wy = 1; wz = 0; }
        const d = wx * tx + wy * ty + wz * tz;
        nx = wx - tx * d; ny = wy - ty * d; nz = wz - tz * d;
        if (nx * nx + ny * ny + nz * nz < 1e-8) { nx = 1 - tx * tx; ny = -ty * tx; nz = -tz * tx; }
      } else {
        // turn the normal with the tangent (about last x this, by the angle between them)
        const cx = qy * tz - qz * ty, cy = qz * tx - qx * tz, cz = qx * ty - qy * tx;
        const sl = Math.sqrt(cx * cx + cy * cy + cz * cz);
        if (sl > 1e-9) {
          const co0 = qx * tx + qy * ty + qz * tz, h = Math.sqrt(sl * sl + co0 * co0), co = co0 / h, si = sl / h;
          const kx = cx / sl, ky = cy / sl, kz = cz / sl, kd = (kx * nx + ky * ny + kz * nz) * (1 - co);
          const rx = nx * co + (ky * nz - kz * ny) * si + kx * kd, ry = ny * co + (kz * nx - kx * nz) * si + ky * kd, rz = nz * co + (kx * ny - ky * nx) * si + kz * kd;
          nx = rx; ny = ry; nz = rz;
        }
        const d = nx * tx + ny * ty + nz * tz;
        nx -= tx * d; ny -= ty * d; nz -= tz * d;
      }
      const nl = Math.sqrt(nx * nx + ny * ny + nz * nz), inl = nl > 0 ? 1 / nl : 0;
      nx *= inl; ny *= inl; nz *= inl;
      const bx = ty * nz - tz * ny, by = tz * nx - tx * nz, bz = tx * ny - ty * nx;
      qx = tx; qy = ty; qz = tz;
      const ox = px[k], oy = py[k], oz = pz[k];
      for (let j = 0; j < ring; j++) {
        const rx = nx * cs[j] + bx * sn[j], ry = ny * cs[j] + by * sn[j], rz = nz * cs[j] + bz * sn[j], v = o3 + (k * ring + j) * 3;
        pos[v] = ox + rx * r; pos[v + 1] = oy + ry * r; pos[v + 2] = oz + rz * r;
        nor[v] = rx; nor[v + 1] = ry; nor[v + 2] = rz;
      }
    }
    this.dirty = true;
  }
  hide(i) { if (i < 0 || i >= this.n) return; this.pos.fill(0, i * this.per * 3, (i + 1) * this.per * 3); this.dirty = true; }
  commit() { if (!this.dirty) return; this.P.needsUpdate = true; this.N.needsUpdate = true; this.dirty = false; }
}

const LIT_FAM = new Set(['chitin', 'bone', 'flesh', 'metal', 'sinew', 'throat', 'resin', 'cart']);
class KindBatch {
  constructor(D, key, kv, part, deck, geos) {
    this.D = D; this.key = key; this.kv = kv; this.part = part; this.deck = deck; this.geos = geos;
    this.rows = []; this.count = 0; this.cap = 0; this.meshes = []; this.grows = 0; this.dirtyM = false; this.dirtyA = false;
    this.litA = null; this.glowA = null; this.col = null;
    this._grow(16);
  }
  _grow(cap) {
    const D = this.D, old = this.meshes, oldLit = this.litA, oldGlow = this.glowA, oldCol = this.col;
    this.cap = cap;
    this.litA = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.glowA = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4).setUsage(THREE.DynamicDrawUsage);
    this.col = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3), 3).setUsage(THREE.DynamicDrawUsage);
    if (oldLit) { this.litA.array.set(oldLit.array); this.glowA.array.set(oldGlow.array); this.col.array.set(oldCol.array); }
    this.meshes = [];
    for (const mat in this.geos) {
      const src = this.geos[mat], glow = mat === 'glow';
      const material = glow ? D.S.m.mv('glow', 'BATCH') : D.S.m.mv(mat, 'BATCH');
      if (!material) continue;
      const g = new THREE.BufferGeometry();
      for (const name in src.attributes) g.setAttribute(name, src.attributes[name]);
      if (src.index) g.setIndex(src.index);
      g.setAttribute('iA', glow ? this.glowA : this.litA);
      g.setAttribute('iC', this.col);
      g.boundingSphere = src.boundingSphere || null;
      const m = new THREE.InstancedMesh(g, material, cap);
      m.name = 'hdev-batch ' + this.key + ' ' + mat;
      m.frustumCulled = false;
      m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      if (old.length) { const o = old[this.meshes.length]; if (o) m.instanceMatrix.array.set(o.instanceMatrix.array); }
      m.count = this.count;
      m.visible = this.count > 0;
      if (glow) m.renderOrder = 10;
      m.onBeforeRender = APPLY;
      m.userData.dv = null;
      m.userData.batch = this;
      D.group.add(m);
      this.meshes.push(m);
    }
    for (const o of old) { D.group.remove(o); o.geometry.dispose(); o.dispose(); }
    if (oldLit) this.grows++;
    this.dirtyM = this.dirtyA = true;
  }
  add(dev) {
    if (this.count >= this.cap) this._grow(this.cap * 2);
    const i = this.count++;
    this.rows[i] = dev;
    dev.bat = this; dev.brow = i;
    this.setMatrix(dev);
    this.set(dev);
    for (const m of this.meshes) { m.count = this.count; m.visible = true; }
  }
  remove(dev) {
    if (dev.bat !== this) return;
    const i = dev.brow, last = --this.count;
    if (i !== last) {
      const mv = this.rows[last];
      this.rows[i] = mv; mv.brow = i;
      for (const m of this.meshes) m.instanceMatrix.array.copyWithin(i * 16, last * 16, last * 16 + 16);
      this.litA.array.copyWithin(i * 4, last * 4, last * 4 + 4);
      this.glowA.array.copyWithin(i * 4, last * 4, last * 4 + 4);
      this.col.array.copyWithin(i * 3, last * 3, last * 3 + 3);
    }
    this.rows[last] = null;
    dev.bat = null; dev.brow = -1;
    for (const m of this.meshes) { m.count = this.count; m.visible = this.count > 0; }
    this.dirtyM = this.dirtyA = true;
  }
  // a row's columns: the light it stands in, the hive's power, its glow strengths and colour (both glows already moved by
  // at most 0.2 a frame: the light rule holds in the batch as on the device's own meshes)
  set(dev) {
    const i = dev.brow, a = this.litA.array, b = this.glowA.array, c = this.col.array, u = dev.u, o4 = i * 4, o3 = i * 3;
    const gi = dev.vis && dev.vis.gdv ? dev.vis.gdv.uI : 0;
    a[o4] = b[o4] = u.uLL.x; a[o4 + 1] = b[o4 + 1] = u.uLL.y; a[o4 + 2] = b[o4 + 2] = u.uLL.z;
    a[o4 + 3] = u.uGlowI; b[o4 + 3] = gi;
    c[o3] = u.uGlowC.r; c[o3 + 1] = u.uGlowC.g; c[o3 + 2] = u.uGlowC.b;
    this.dirtyA = true;
  }
  setMatrix(dev) {
    const M = this.D._bm;
    M.makeRotationY(dev.yaw);
    M.setPosition(dev.ox, dev.oy, dev.oz);
    const o = dev.brow * 16;
    for (const m of this.meshes) M.toArray(m.instanceMatrix.array, o);
    this.dirtyM = true;
  }
  flush(seen) {
    const vis = this.count > 0 && seen;
    for (const m of this.meshes) {
      if (m.visible !== vis) m.visible = vis;
      if (this.dirtyM) m.instanceMatrix.needsUpdate = true;
    }
    if (this.dirtyA) { this.litA.needsUpdate = true; this.glowA.needsUpdate = true; this.col.needsUpdate = true; }
    this.dirtyM = this.dirtyA = false;
  }
  dispose() {
    for (const o of this.meshes) { this.D.group.remove(o); o.geometry.dispose(); o.dispose(); }
    this.meshes = []; this.rows = []; this.count = 0;
  }
}

// ------------------------------------------------------------------------------------------------- impostor beacons
// The far lights of the factory (CLIENT 3.6): one Points draw for every beacon of every device in the beacon tier (and,
// coming up over the last metres of the far model's range, of those about to reach it - so a device never pops: its light
// is already there when its body goes). Re-listed every quarter second; each beacon's strength is the device's own,
// moved at most 0.2 an update (a watched glow, kept on the device: dev.bk). The beacons are the device's (dev.beacons: its
// kind's, or what the kind's layoutOf gives for its layout).
class Impostors {
  constructor(D) {
    this.D = D;
    const geo = new THREE.BufferGeometry();
    this.pos = new Float32Array(IMP_MAX * 3); this.colA = new Float32Array(IMP_MAX * 3); this.size = new Float32Array(IMP_MAX);
    this.aPos = new THREE.BufferAttribute(this.pos, 3).setUsage(THREE.DynamicDrawUsage);
    this.aCol = new THREE.BufferAttribute(this.colA, 3).setUsage(THREE.DynamicDrawUsage);
    this.aSize = new THREE.BufferAttribute(this.size, 1).setUsage(THREE.DynamicDrawUsage);
    geo.setAttribute('position', this.aPos); geo.setAttribute('color', this.aCol); geo.setAttribute('size', this.aSize);
    geo.setDrawRange(0, 0);
    geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6);
    this.points = new THREE.Points(geo, D.S.m.imp);
    this.points.name = 'hdev-impostors';
    this.points.frustumCulled = false;
    this.points.renderOrder = 12;
    this.points.onBeforeRender = APPLY;
    this.points.userData.dv = { uColor: rawCol(1, 1, 1), uI: 1, uSize: 1 };
    this.n = 0; this.t = 0;
    D.group.add(this.points);
  }
  update(f) {
    const dt = f.dt0;
    this.t -= dt;
    if (this.t > 0) return;
    this.t = IMP_DT;
    const D = this.D, list = D._list, P = D._v[11];
    let n = 0;
    for (let li = 0; li < list.length; li++) {
      const dev = list[li], B = dev.beacons, bk = dev.bk;
      if (!B.length) continue;
      // how far into the beacon range: 0 inside the fade band, 1 from `any` on (and nothing beyond the beacon tier)
      const L = dev.lodR, imp = L.imp, any = L.any;
      const cut = D._cutHides(dev);
      let w = 0;
      if (imp > any && dev.see && !cut && dev.tierN <= 2 && dev.dist <= imp + HYST) w = cl((dev.dist - (any - IMP_FADE)) / IMP_FADE, 0, 1);
      if (w > 0 && (dev.tierN === 2 || !dev.vis)) D._power(dev);          // (no frame in L2: its glow kept going as _updateDev would)
      for (let b = 0; b < B.length; b++) {
        const bb = B[b];
        let want = 0;
        if (w > 0) { const src = bb[5]; want = w * cl(typeof src === 'function' ? fin(src(dev), 0) : dev.glowK, 0, dev.gBroken || dev.gDorm ? DARK : 1.6); }
        bk[b] = (bk[b] + cl(want - bk[b], -0.2, 0.2));
        if (!(bk[b] > 0.004) || n >= IMP_MAX) continue;
        D._toWorld(dev, P.set(bb[0], bb[1], bb[2]));
        const c = dev.bcol[b] || dev.u.uGlowC, o = n * 3;
        this.pos[o] = P.x; this.pos[o + 1] = P.y; this.pos[o + 2] = P.z;
        this.colA[o] = c.r * bk[b]; this.colA[o + 1] = c.g * bk[b]; this.colA[o + 2] = c.b * bk[b];
        this.size[n] = bb[3];
        n++;
      }
    }
    this.n = n;
    this.points.geometry.setDrawRange(0, n);
    this.points.visible = n > 0;
    if (n) { this.aPos.needsUpdate = true; this.aCol.needsUpdate = true; this.aSize.needsUpdate = true; }
  }
  dispose() { this.D.group.remove(this.points); this.points.geometry.dispose(); }
}
// beacon colours as the shaders take them (a kind's hex strings once, 'glow' the device's own: null here)
const beaconCols = (B) => B.map((b) => (typeof b[4] === 'string' && /^#[0-9a-f]{6}$/i.test(b[4]) ? hexCol(b[4]) : null));
for (const k in KIND) KIND[k]._bcol = beaconCols(KIND[k].beacons);
// what a kind's layoutOf may give for a device, each in the form of the kind's own field (the first n of each row numbers)
const rowsOk = (A, n) => Array.isArray(A) && A.every((b) => Array.isArray(b) && b.length >= n && b.slice(0, n).every(Number.isFinite));

// ------------------------------------------------------------------------------------------------- the belts' intake
// What a belt ends in (block hollow_gullet), a machine let into the floor: a collar of old bone - a rim on four braces, a
// second, inner rim, eighteen spokes leaning from one to the other over the works, each ending in a tooth over the opening
// - and under it nine blades of black chitin, each turning on a pin in the collar: shut they lie over each other and meet
// in the middle, open they lie back under the spokes and leave a shaft 0.49 m across (the block's own painting). Dry, hard
// and still: it moves only when something comes in (_updateGullet). Metres, from the middle of the block's top; two draws
const INTAKE = Object.freeze({ n: 9, pin: 0.34, r: 0.245, w: 0.2, span: 1.25, back: 0.14, turn: 0.78 });
// one blade lying open, from its root past the pin (at angle 0) round to its point: a sector of a ring, a little hollow, a
// keel along it, its inner edge the higher - so each blade's edge rides over the next one's back as they turn
function intakeBlade(far = false) {
  const { r: R, w, span, back } = INTAKE, nu = far ? 3 : 10, pos = [], nor = [], uv = [], idx = [];
  // across it: a skirt, a bevel, the keel, a bevel, a skirt (the share of its width, the height there)
  const sec = far ? [[0, 0], [0.46, 0.012], [1, -0.002]] : [[0, -0.006], [0, 0.002], [0.14, 0.0065], [0.46, 0.012], [0.86, 0.0055], [1, 0.001], [1, -0.006]];
  const ang = (t) => -back + t * (span + back);
  const at = (t, [u, h]) => {
    const r = R + 0.01 * t * t + w * Math.sqrt(Math.max(0, 1 - t)) * (0.4 + 0.6 * Math.sin(Math.min(1, t / 0.24) * Math.PI / 2)) * u;
    return [Math.cos(ang(t)) * r, 0.01 + 0.016 * (1 - u) + h * (1 - 0.5 * t) + 0.006 * t * t, Math.sin(ang(t)) * r];
  };
  const sub = (p, q) => [p[0] - q[0], p[1] - q[1], p[2] - q[2]], cross = (d, e) => [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]];
  const V = (i) => pos.slice(i * 3, i * 3 + 3);
  for (let j = 0; j < sec.length - 1; j++) {
    const base = pos.length / 3, side = far ? 0 : j === 0 ? -1 : j === sec.length - 2 ? 1 : 0;
    for (let i = 0; i <= nu; i++) {
      const t = i / nu, tt = cl(t, 0.03, 0.96), a = ang(t), n = cross(sub(at(tt + 0.02, sec[j]), at(tt - 0.02, sec[j])), sub(at(tt, sec[j + 1]), at(tt, sec[j])));
      const out = side ? [side * Math.cos(a), 0, side * Math.sin(a)] : [0, 1, 0], l = Math.hypot(...n) || 1, k = n[0] * out[0] + n[1] * out[1] + n[2] * out[2] < 0 ? -1 / l : 1 / l;
      for (const e of [sec[j], sec[j + 1]]) { pos.push(...at(t, e)); nor.push(n[0] * k, n[1] * k, n[2] * k); uv.push(t * 0.45, e[0] * w); }
    }
    for (let i = 0; i < nu; i++) for (const T of [[0, 1, 2], [1, 3, 2]]) {
      const [a, b, c] = T.map((v) => base + i * 2 + v), n = cross(sub(V(b), V(a)), sub(V(c), V(a)));
      if (n[0] * nor[a * 3] + n[1] * nor[a * 3 + 1] + n[2] * nor[a * 3 + 2] < 0) idx.push(a, c, b); else idx.push(a, b, c);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  return g;
}
function intakeCollar(far = false) {
  const { n, pin } = INTAKE, parts = [], P = (r, y, a) => [Math.cos(a) * r, y, Math.sin(a) * r];
  const rim = (r, y, t, k, seg) => sweep(pathArc([0, y, 0], r, 0, TAU, 32), t, { closed: true, radial: far ? 3 : 6, nseg: far ? 18 : seg, profile: far ? undefined : FLAT(k) });
  parts.push(rim(0.452, 0.01, 0.03, 0.72, 36), rim(0.264, 0.046, 0.012, 0.8, 32));
  // two spokes between every two pins (the pins stand clear between them), thick at the rim, a claw at the inner end
  for (let i = 0; i < 2 * n; i++) {
    const a = (i + 0.5) / (2 * n) * TAU;
    parts.push(sweep([P(0.455, 0.013, a + 0.03), P(0.415, 0.043, a), P(0.335, 0.056, a - 0.07), P(0.264, 0.052, a - 0.13), P(0.21, 0.04, a - 0.17)],
      (t) => (t < 0.72 ? 0.0165 - 0.0065 * Math.sin(Math.min(1, t / 0.62) * Math.PI) : 0.0165 * (1 - (t - 0.72) / 0.28) + 0.0012),
      { ts: far ? [0, 0.4, 1] : [0, 0.18, 0.4, 0.6, 0.72, 0.86, 1], radial: far ? 3 : 5, cap: !far, profile: far ? undefined : FLAT(0.75), up: [0, 1, 0] }));
  }
  if (!far) for (let i = 0; i < n; i++) parts.push(cyl0(0.0095, 0.0135, 0.022, 7, P(pin, 0.036, i / n * TAU)));
  // the braces that carry it, out to the block's corners, a knot of bone at the end of each
  for (let i = 0; i < 4; i++) {
    const a = (i + 0.5) / 4 * TAU;
    parts.push(sweep([P(0.44, 0.01, a), P(0.54, 0.02, a + 0.02), P(0.645, 0.009, a)], (t) => 0.024 - 0.01 * t, { ts: far ? [0, 1] : [0, 0.3, 0.65, 1], radial: far ? 3 : 6, profile: far ? undefined : FLAT(0.7), up: [0, 1, 0] }));
    if (!far) parts.push(boneKnot(P(0.634, 0.004, a), 0.028, { seed: 11 + i, q: 0.6 }));
  }
  return mergeX(parts);
}
// the nine blades o of the way open (0 shut, 1 lying back under the spokes), each turned about its pin: nothing grows,
// shrinks or bends
function intakeSet(mesh, o, M) {
  const { n, pin, turn } = INTAKE;
  for (let i = 0; i < n; i++) {
    const a = i / n * TAU, A = a + turn * (1 - o), c = Math.cos(A), s = Math.sin(A);
    mesh.setMatrixAt(i, M.set(c, 0, -s, pin * (Math.cos(a) - c), 0, 1, 0, 0, s, 0, c, pin * (Math.sin(a) - s), 0, 0, 0, 1));
  }
  mesh.instanceMatrix.needsUpdate = true;
}

// ------------------------------------------------------------------------------------------------- the manager
const LIGHT_OFF = [0, 0, 0, 1, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, -1, 0, 1, 0];    // the six cells a device's light is sampled at
// the Looks every kind gets (panel.LOOKS_COMMON, audit 2 #4): what the player sees and hears of the device, from its cfg -
// a value equal to the Looks' default leaves the kind's own palette (the server may send the defaults)
const LOOK_DEF = { lk_hue: HIVE_GLOW, lk_light: 0.6, lk_pulse: 0.5, lk_haze: 0.5, lk_membrane: 0.5, lk_vein: '#c0303a', lk_sparks: 0.5, lk_hum: 0.7, lk_hall: 0.5 };
// '#rrggbb' read by hand (the Looks change in play: no lowered copies, matches or substrings made)
const hexDigit = (c) => (c >= 48 && c <= 57 ? c - 48 : c >= 97 && c <= 102 ? c - 87 : c >= 65 && c <= 70 ? c - 55 : -1);
function isHex7(s) {
  if (typeof s !== 'string' || s.length !== 7 || s.charCodeAt(0) !== 35) return false;
  for (let i = 1; i < 7; i++) if (hexDigit(s.charCodeAt(i)) < 0) return false;
  return true;
}
function sameHex(a, b) { for (let i = 1; i < 7; i++) if (hexDigit(a.charCodeAt(i)) !== hexDigit(b.charCodeAt(i))) return false; return true; }
// into a colour as written (biomech.setHex's values: these shaders draw sRGB values)
function hexInto(col, s) {
  col.r = (hexDigit(s.charCodeAt(1)) * 16 + hexDigit(s.charCodeAt(2))) / 255;
  col.g = (hexDigit(s.charCodeAt(3)) * 16 + hexDigit(s.charCodeAt(4))) / 255;
  col.b = (hexDigit(s.charCodeAt(5)) * 16 + hexDigit(s.charCodeAt(6))) / 255;
  return col;
}
const lookNum = (c, k) => { const x = c[k]; return typeof x === 'number' && Number.isFinite(x) ? x : LOOK_DEF[k]; };
export class DeviceVisuals {
  constructor(game, hub) {
    this.game = game;
    this.hub = hub;
    this.devs = new Map();             // 'x,y,z' -> a device as this browser knows it (and its visuals once built)
    this._list = [];                   // the same devices in an array (the frame walks it: no iterator a frame)
    this.beltChunks = new Map();       // 'cx,cz' -> the belts of a chunk and their tread
    this.gullets = new Map();          // 'x,y,z' -> an intake at a belt's end
    this._items = []; this._nItems = 0;     // the things lying or riding about, as entities.js draws them (listed only where there are intakes)
    this.time = 0;
    this.frameN = 0;
    this._valT = 0;
    this._valI = 0;                    // the next device _validate looks at
    this._sndT = 0;
    this._errs = new Map();
    this._stood = new Map();           // kind -> whether a model of it stands (true) or failed to be built (false)
    this._sockStand = false;           // something stands on the sockets that is no device (a tank)
    this._bared = new Set();           // the block ids the world was told not to draw
    this._bareT = -1;                  // seconds till the world is told what changed (< 0: nothing did)
    this.sockChunks = new Set();       // the chunks ('cx,cz') that hold sockets
    this.disposed = false;
    this._occ = new Map();             // anchor key -> the people held there (this frame: a list stamped with the frame)
    this._tend = new Map();            // anchor key -> the alien at work on it (this frame)
    this._kgeo = {};                   // kind:variant -> part -> material -> geometry (shared by every device of the kind and variant)
    this._kgeoFar = {};                // the same at the far quality
    this._kvs = new Map();             // kind:variant -> {kind, variant} (what a key's geometry is merged from)
    this._batches = new Map();         // batch key -> KindBatch
    this._batchList = [];              // the same in an array (flushed every frame)
    this._bcount = Object.create(null); // batch key -> {cur, prev}: devices that could share it
    this._bq = [];                     // the build queue (reused)
    this._warm = new Set();            // kinds (kind:variant) to merge ahead of need
    this._v = Array.from({ length: 12 }, () => new THREE.Vector3());
    this._q = new THREE.Quaternion(); this._q2 = new THREE.Quaternion(); this._q3 = new THREE.Quaternion();
    this._m = new THREE.Matrix4(); this._bm = new THREE.Matrix4(); this._e = new THREE.Euler();
    this._rm = new THREE.Matrix4(); this._hq = new THREE.Quaternion(); this._sr = 0.5;
    this._h = { d: new THREE.Vector3(), m: new THREE.Vector3(), s: new THREE.Vector3(), p: new THREE.Vector3(), q: new THREE.Quaternion() };
    this._hk = { d: new THREE.Vector3(), p: new THREE.Vector3(), b: new THREE.Vector3() };
    this._col = new THREE.Color();
    this._f = { dt0: 0, dt: 0, t: 0, rt: 0.5, full: true, occ: NONE, cam: null, tier: 0, tend: null };
    this._lampDev = new Array(LAMPS).fill(null); this._lampT = 0; this._lampOut = { x: 0, y: 0, z: 0, want: 0, col: null };
    this._halo = { c: null, r: 0, up: null };
    this.sig = { breath: 0, beat: 0, shock: 0 };   // the hub signals (CLIENT 3.3 step 1): the Lung's breath, the Heart's beat and shock
    this._sigOut = { breath: NaN, beat: NaN };
    this.lodScale = 1; this._dtS = 1 / 60;
    this.stats = { builds: 0, merges: 0, frameBuilds: 0 };
    this.decks = null;                 // deck culling (WP-25: decks.js) - {update(cam), visible(dev), deckOf(dev), wellOf(dev), deckSeen(deck)}
    this.standins = null;              // stand-ins and the crowd (WP-19: standins.js) - {device(D, dev, f), hide(D, dev), flush(D)}
    this._ids();
    this.group = new THREE.Group();
    this.group.name = 'hollow-devices';
    if (game.scene) game.scene.add(this.group);
    this._makeShared();
    this.imp = new Impostors(this);
    this._occEach = this._occEach.bind(this);
    this._pruneEach = (l, k, map) => { if (l.f < this.frameN - 600) map.delete(k); };
    this._beltEach = (bc) => { try { this._updateBeltChunk(bc, this._f, this._f.cam); } catch (err) { this._fail('belts', err); } };
    this._gulletEach = (gu) => { try { this._updateGullet(gu, this._f, this._f.cam); } catch (err) { this._fail('gullet', err); } };
    this._beltValEach = (bc, k, map) => {
      const w = this.game.world, c = w && w.chunks && typeof w.chunks.get === 'function' ? w.chunks.get(bc.key) : (w && w.chunk ? w.chunk(bc.cx, bc.cz) : null);
      if (!c || !c.ids) { this._freeBelts(bc); map.delete(k); } else if (bc.vis) this._lightAt(Math.floor(bc.mid[0]), Math.floor(bc.mid[1]), Math.floor(bc.mid[2]), bc.light, c);
    };
    this._gulletValEach = (gu) => {
      const w = this.game.world, p = this.game.player, id = w.get(gu.pos[0], gu.pos[1], gu.pos[2]);
      if (id === -1 ? (p && p.pos && Math.hypot(gu.pos[0] - p.pos[0], gu.pos[2] - p.pos[2]) > 200) : id !== this.gulletId) this._removeGullet(gu.key);
      else if (gu.vis) { const L = this._lightAt(gu.pos[0], gu.pos[1] + 1, gu.pos[2], gu.vis.light); gu.vis.dv.uLL.set(L[0], L[1], this.powerNear(gu.pos[0], gu.pos[1], gu.pos[2])); }
    };
    this._cutY = Infinity;
    this._onBlock = this._onBlock.bind(this);
    if (game.world && game.world.listeners) game.world.listeners.push(this._onBlock);
    this._offChunk = game.on ? game.on('chunk', (c) => this.onChunk(c)) : null;
    if (game.world && game.world.chunks) for (const c of game.world.chunks.values()) this.onChunk(c);
    this._compile();
  }

  // the block ids: the device anchors (hdev_<kind>, kinds this browser can draw), the belt, the gullet, the sockets
  _ids() {
    const reg = (this.game.reg && this.game.reg.blocks) || [];
    this.kindOf = new Map();
    this.cls = new Uint8Array(Math.max(1, reg.length));
    this.beltId = this.gulletId = this.socketId = -1;
    reg.forEach((b, i) => {
      if (!b || typeof b.name !== 'string') return;
      if (b.name.startsWith('hdev_') && has(KIND, b.name.slice(5))) { this.kindOf.set(i, b.name.slice(5)); this.cls[i] = 1; }
      else if (b.name === 'hollow_belt') { this.beltId = i; this.cls[i] = 2; }
      else if (b.name === 'hollow_gullet') { this.gulletId = i; this.cls[i] = 3; }
      else if (b.name === 'hollow_socket') { this.socketId = i; this.cls[i] = 4; }
    });
  }

  // ---- the factory's own blocks under the models (the registry's `bare`: a factory kind's anchor, the sockets of its further
  // places, consoles and steps, and of a tank's bay). The model is the whole machine there, so the chunk mesher leaves them out
  // (world.js setBare) - once a model of the kind stands: until its first is built the blocks are drawn, and again when a build
  // fails; a placeholder never hides its block. A machine is never invisible. (The blocks stay what they are: in the way, to be
  // picked, outlined and broken.) What changes is told to the world a moment later, all at once
  _stands(kind, ok) {
    const K = KIND[kind];
    if (!K || K.stub || this._stood.get(kind) === ok) return;
    this._stood.set(kind, ok);
    if (this._bareT < 0) this._bareT = 0.25;
  }
  socketsStand() { if (!this._sockStand) { this._sockStand = true; if (this._bareT < 0) this._bareT = 0.25; } }
  _bareBlocks(none = false) {
    this._bareT = -1;
    const w = this.game.world, reg = (this.game.reg && this.game.reg.blocks) || [], ids = new Set(), keys = new Set();
    if (!w || typeof w.setBare !== 'function') return;
    let sock = this._sockStand;
    if (!none) this.kindOf.forEach((kind, id) => { if (reg[id] && reg[id].bare && this._stood.get(kind)) { ids.add(id); sock = true; } });
    if (!none && sock && this.socketId > 0 && reg[this.socketId].bare) ids.add(this.socketId);
    if (ids.size === this._bared.size) { let same = true; for (const id of ids) if (!this._bared.has(id)) same = false; if (same) return; }
    for (const dev of this._list) { const id = this._anchorId(dev.kind); if (ids.has(id) !== this._bared.has(id)) keys.add(dev.ck); }
    if (ids.has(this.socketId) !== this._bared.has(this.socketId)) for (const k of this.sockChunks) keys.add(k);
    this._bared = ids;
    w.setBare(ids, keys);
  }
  _anchorId(kind) { for (const [id, k] of this.kindOf) if (k === kind) return id; return -1; }

  // ---------------------------------------------------------------------------------------------- shared assets
  _makeShared() {
    const S = this.S = { m: {}, g: {}, tex: deviceTextures() };
    this.U = makeUniforms();
    S.m = makeMaterials(this.U, S.tex);
    // shared shapes (unit sizes: scaled per use)
    S.g.sphere = new THREE.SphereGeometry(1, 16, 12);
    S.g.quad = new THREE.PlaneGeometry(1, 1);
    S.g.pane = new THREE.PlaneGeometry(0.22, 0.22);
    S.g.disc = new THREE.CircleGeometry(1, 24);
    S.g.unitCyl = new THREE.CylinderGeometry(1, 1, 1, 8, 1, true);
    S.g.openCyl = new THREE.CylinderGeometry(1, 1, 1, 14, 1, true);
    S.g.unitBox = new THREE.BoxGeometry(1, 1, 1);
    S.g.ring = new THREE.TorusGeometry(1, 0.06, 5, 24).rotateX(Math.PI / 2);
    S.g.gem = new THREE.OctahedronGeometry(1, 0).scale(0.72, 1, 0.72);
    S.g.crystal = merge([cyl0(0.5, 0.5, 0.75, 6, [0, 0.375, 0]), cyl0(0, 0.5, 0.25, 6, [0, 0.875, 0])]);
    S.g.lid = podGlass();
    S.g.podCap = podPane();
    // the breathing mask, in metres for a head of nominal size, its front toward -z: a ribbed half shell over nose and mouth
    S.g.mask = merge([
      xf(uvm(new THREE.SphereGeometry(1, 14, 10, Math.PI, Math.PI), 0.4, 0.3), [0, 0, 0], [0, 0, 0], [0.105, 0.075, 0.06]),
      ...[-0.035, 0, 0.035].map((y) => {
        const r = Math.sqrt(Math.max(0.05, 1 - (y / 0.075) ** 2));
        return xf(torus0(1, 0.09, [0, 0, 0], [-Math.PI / 2, 0, 0], 4, 14, Math.PI), [0, y, 0], [0, 0, 0], [0.108 * r, 1, 0.064 * r]).scale(1, 0.09, 1).translate(0, y - y * 0.09, 0);
      }),
      cyl0(0.016, 0.02, 0.05, 8, [-0.07, -0.01, -0.03], [0, 0, Math.PI / 2 - 0.3]),
    ]);
    // the Echo Cistern's resonator plate, in metres for a head of nominal size, its face toward +x (the side of her jaw): a
    // shallow upright oval of chitin in a rim, a second ring within it, and the faint membrane of its outer face
    S.g.plate = merge([
      xf(new THREE.SphereGeometry(1, 14, 8), [0, 0, 0], [0, 0, 0], [0.014, 0.05, 0.038]),
      xf(torus0(1, 0.13, [0, 0, 0], [0, Math.PI / 2, 0], 5, 22), [0, 0, 0], [0, 0, 0], [0.06, 0.05, 0.038]),
      xf(torus0(1, 0.1, [0, 0, 0], [0, Math.PI / 2, 0], 4, 18), [0.011, 0, 0], [0, 0, 0], [0.05, 0.034, 0.026]),
    ]);
    S.g.plateGlow = xf(new THREE.CircleGeometry(1, 20), [0.0155, 0, 0], [0, Math.PI / 2, 0], [0.026, 0.034, 1]);   // (scaled, then turned)
    // a small vertebra along +y (a unit long, a unit across its two flares, two short processes): the arm of that plate, the
    // struts of the frame's cuffs
    S.g.link = merge([lathe0([[0.6, -0.5], [1, -0.34], [0.55, -0.08], [0.55, 0.12], [1, 0.36], [0.6, 0.5]], 7),
      ...[1, -1].map((z) => cyl0(0.12, 0.5, 1.1, 4, [0, -0.3, z * 1.15], [z * Math.PI / 2, 0, 0], true))]);
    // a jaw of a cuff (half a uBand: rims, the groove between them): two claws on past the middle of the limb, and where it
    // meets the other jaw a finger of the hinge and its pin; and the line of light in its groove
    S.g.jaw = merge([uBand([[0, -0.5], [0.13, -0.5], [0.16, -0.4], [0.13, -0.27], [0.07, -0.2], [0.07, 0.2], [0.13, 0.27], [0.16, 0.4], [0.13, 0.5], [0, 0.5]], 0, true, true),
      ...[0.3, -0.3].map((y) => tube0([[-0.1, y, -1.08], [0.2, y, -1.1], [0.42, y * 0.8, -1.03]], 0.075, 0.012, { radial: 4, segs: 3 })),
      tube0([[-1.1, 0.24, -0.12], [-1.12, 0.24, 0.12], [-1.08, 0.24, 0.32]], 0.085, 0.03, { radial: 4, segs: 3 }), cyl0(0.08, 0.08, 1.12, 6, [-1.13, 0, 0])]);
    S.g.jawSeam = uBand([[0.085, -0.075], [0.085, 0.075]], 0, false, true);
    // the Bone Loom's graft sleeve (uBand: a trough of four ribs, its lips a little under the middle of her arm) with two thin
    // spurs that run on over the back of her hand
    S.g.graft = merge([uBand([[0, -0.5], [0.1, -0.5], [0.15, -0.44], [0.15, -0.36], [0.07, -0.3], [0.07, -0.22], [0.13, -0.17], [0.13, -0.09], [0.06, -0.04],
      [0.06, 0.04], [0.13, 0.09], [0.13, 0.17], [0.07, 0.22], [0.07, 0.3], [0.15, 0.36], [0.15, 0.44], [0.1, 0.5], [0, 0.5]], GRAFT.end),
    ...pair((x) => tube0([[x * 0.5, -0.46, -1.09], [x * 0.52, -0.72, -1.14], [x * 0.46, -0.96, -1.08]], 0.075, 0.025, { radial: 5, segs: 4 }))]);
    S.g.wings = wingsGeo();                                              // (the Choir Organ's back plate)
    S.g.lens = merge([torus0(0.085, 0.012, [0, 0, 0], [0, 0, 0], 6, 20)]).scale(1.3, 0.75, 1);
    S.g.lensGlow = torus0(0.085, 0.004, [0, 0, -0.012], [0, 0, 0], 4, 24).scale(1.22, 0.68, 1);
    // the Memory Loom's halo, a metre round (scaled to its radius): the ring and the ten roots of the filaments under it
    S.g.halo = merge([torus0(1, 0.07, [0, 0, 0], [Math.PI / 2, 0, 0], 6, 40),
      ...Array.from({ length: 10 }, (_, k) => { const a = k / 10 * TAU; return sph0(0.073, [Math.cos(a), -0.035, Math.sin(a)], [1, 1.4, 1], 6, 5); })]);
    S.g.haloFar = torus0(1, 0.07, [0, 0, 0], [Math.PI / 2, 0, 0], 4, 20);
    S.g.canopy = canopyGeo(1);
    S.g.bell = lathe0(ECHO_BELL, 28);
    S.g.pod = lathe0(POD, 12);
    S.g.podFar = lathe0(POD, 6);                                          // (far: half the facets)
    S.g.basin = lathe0([[0, 0.02], [0.4, 0.04], [0.52, 0.12], [0.56, 0.26], [0.5, 0.24], [0.44, 0.14], [0, 0.12]], 18);
    S.g.basinRim = torus0(0.54, 0.03, [0, 0.26, 0], [Math.PI / 2, 0, 0], 6, 28);
    S.g.vatGlass = cyl0(0.47, 0.47, 1.74, 24, [0, 1.99, 0], [0, 0, 0], true);
    S.g.vatFluid = cyl0(0.44, 0.44, 1.55, 24, [0, 1.9, 0]);
    // the skin vat's husk: a few pale, soft shapes in one geometry (head, a long sack of a body, limp arms and legs)
    S.g.husk = merge([[[0, -0.1, 0], [0.075, 0.09, 0.075]], [[0, -0.55, 0], [0.13, 0.36, 0.08]], [[-0.17, -0.5, 0], [0.035, 0.3, 0.035]],
      [[0.17, -0.5, 0], [0.035, 0.3, 0.035]], [[-0.07, -1.18, 0], [0.045, 0.36, 0.04]], [[0.07, -1.18, 0], [0.045, 0.36, 0.04]]]
      .map(([p, s]) => xf(new THREE.SphereGeometry(1, 16, 12), p, [0, 0, 0], s)));
    S.g.glyphBand = cyl0(1.05, 1.05, 0.3, 48, [0, 0, 0], [0, 0, 0], true);
    S.g.glyphDisc = new THREE.RingGeometry(0.42, 0.82, 48, 1).rotateX(-Math.PI / 2);
    S.g.tread = new THREE.PlaneGeometry(0.96, 1).rotateX(-Math.PI / 2);
    S.g.intake = intakeCollar(); S.g.intakeFar = intakeCollar(true);
    S.g.intakeBlade = intakeBlade(); S.g.intakeBladeFar = intakeBlade(true);
    S.g.ember = new THREE.PlaneGeometry(0.5, 0.5);
    S.g.rod = cyl0(0.018, 0.018, 0.09, 6, [0, 0, 0]);
    // the panes' and glyphs' cells in texture space: a pane is 1/8 of the atlas; the band wraps three glyph strips round
    const gb = S.g.glyphBand.attributes.uv;
    for (let i = 0; i < gb.count; i++) gb.setXY(i, gb.getX(i) / (TAU * 1.05), gb.getY(i) / 0.3);
    const gd = S.g.glyphDisc.attributes.uv, gp = S.g.glyphDisc.attributes.position;
    for (let i = 0; i < gd.count; i++) { const x = gp.getX(i), z = gp.getZ(i); gd.setXY(i, (Math.atan2(z, x) / TAU + 1) % 1, (Math.hypot(x, z) - 0.42) / 0.4); }
  }

  // the programs compiled in the background at start (CLIENT 2.7, 3.8): one tiny object of each program form, through the
  // renderer's compileAsync (absent in Node: skipped); its scene is let go once compiled
  _compile() {
    const r = this.game.renderer, cam = this.game.camera;
    if (!r || typeof r.compileAsync !== 'function' || !cam) return;
    try {
      const w = warmScene(this.S.m);
      this._warmScene = w.scene;
      const done = () => { if (this._warmScene === w.scene) this._dropWarm(); };
      r.compileAsync(w.scene, cam).then(done, done);
    } catch (err) { this._fail('compile', err); }
  }
  _dropWarm() {
    const s = this._warmScene;
    this._warmScene = null;
    if (s) s.traverse((o) => { if (o.geometry) o.geometry.dispose(); });
  }

  // the static geometry of a kind (or kind:variant, a device's dev.kv) at full quality (q 1) or far (q < 1): both merged the
  // first time either is needed - a device never makes geometry once it is built (the far part is ready when it first goes
  // far); a variant's parts are the kind's parts(q, variant)
  _kg(kv, q = 1) {
    if (!this._kgeo[kv]) this._mergeKind(kv);
    return q < 1 ? this._kgeoFar[kv] : this._kgeo[kv];
  }
  _merged(kv) { return !!this._kgeo[kv]; }
  _mergeKind(kv) {
    const info = this._kvs.get(kv), kind = info ? info.kind : kv, variant = info ? info.variant : '';
    const K = KIND[kind], out = {}, far = {};
    const one = (q, into) => {
      QS = q;
      let parts;
      try { parts = K.parts(q, variant); } finally { QS = 1; }
      for (const p in parts) {
        into[p] = {};
        const seen = [];
        for (const mat in parts[p]) {
          const list = parts[p][mat];
          // (a material whose list is an earlier one's - the far model folding chitin into metal, say - is drawn once, as
          // that one)
          if (!list || !list.length || seen.indexOf(list) >= 0) continue;
          seen.push(list);
          into[p][mat] = merge(list);
        }
      }
    };
    one(1, out);
    if (K.far) { try { one(FAR_Q, far); } catch (err) { this._fail('far ' + kv, err); } }
    this._kgeo[kv] = out;
    this._kgeoFar[kv] = K.far ? far : out;
    this.stats.merges++;
    this._warm.delete(kv);
  }

  // ---------------------------------------------------------------------------------------------- where devices are
  _track(pos, kind) {
    const key = keyOf(pos);
    const p = [Math.floor(pos[0]), Math.floor(pos[1]), Math.floor(pos[2])];
    const seed = hashKey(key) & 0x3fffffff, K = KIND[kind];                // (a small integer: no heap number when it is used)
    const dev = { key, pos: p, kind, K, v: -1, f: 0, fSet: false, occ: NONE, pw: 1, st: {}, cfg: {}, lk: NONE, g: G0, id: null, vis: null,
      far: 0, hid: 0, miss: 0, gone: 0, seed, ph: (seed % 1000) / 1000 * TAU, glowK: 0, pwK: 1, light: [0.5, 0.5],
      dist: 1e9, tierN: 3, deck: 0, well: null, see: true, lodR: Object.assign({}, K._lod), bat: null, brow: -1, bkey: '', bc: null,
      slots: new Array(SLOTS_MAX).fill(null), fig: new Array(SLOTS_MAX).fill(-1), hx: null, bk: new Float32Array(Math.max(1, K.beacons.length)),
      pick: K.pick, beacons: K.beacons, bcol: K._bcol, service: null,
      look: { lightK: 1, pulseK: 1, hazeK: 1, membK: 0.5, sparksK: 1, humK: 1, hall: 0.5, hue: null, vein: null, veinC: new THREE.Color() }, lookDirty: true,
      sm: { gem: 0, flow: 0, grow: 0, hum: 0, brk: 0, spin: 0, pods: 0.5, on: 0, mist: 0, kick: 0, pulse: 0, gr: 1, sig: 0 },
      u: { uLL: new THREE.Vector3(0.5, 0.5, 1), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0.35 },
      ox: 0, oy: 0, oz: 0, yaw: 0, cos: 1, sin: 0, qInv: new THREE.Quaternion(), mid: new THREE.Vector3(), _i: this._list.length, valT: 0,
      ck: (p[0] >> 4) + ',' + (p[2] >> 4),
      lod0: K._lod, hero: K.tier === 'hero', low: K.low, kb: !!K.batch, kog: !!K.ownGlow, kfar: !!K.far,
      vg: null, va: null, vgd: null, vem: null, vemd: null, stS: null, gBroken: false, gDorm: false, gFault: false, gOff: false, gGr: -1,
      kv: kind, kg: null, khx: typeof K.hx === 'function', lck: ['', '', '', '', '', ''], lx: p[0], ly: p[1], lz: p[2],
      acc: 0, shown: -1, patch: null, patchT: 0, snd: null, _beat: -1, _creak: -1, _clackT: 0 };
    dev.valT = this.time;
    this._place(dev);
    this._bkey(dev);
    this.devs.set(key, dev);
    this._list.push(dev);
    return dev;
  }
  // its geometry key: the kind, or kind:variant when the kind has a variant (KIND.variant(dev), from tile.g: the palate's
  // segment, a size) - its static geometry, its warm-up and its batch go by it
  _kvOf(dev) {
    const K = dev.K;
    if (typeof K.variant !== 'function') return dev.kind;
    let variant = '';
    try { const r = K.variant(dev); variant = r === undefined || r === null ? '' : String(r); } catch (err) { this._fail('variant ' + dev.kind, err); }
    if (!variant) return dev.kind;
    const kv = dev.kind + ':' + variant;
    if (!this._kvs.has(kv)) this._kvs.set(kv, { kind: dev.kind, variant });
    return kv;
  }
  // its batch key (the kind, its geometry variant, its deck) and the count of the devices that could share its batch
  _bkey(dev) {
    const kv = this._kvOf(dev);
    if (kv !== dev.kv) { dev.kv = kv; dev.kg = null; }
    if (!dev.K.batch) { dev.bkey = ''; dev.bc = null; return; }
    dev.bkey = kv + '|' + (dev.deck || 0);
    dev.bc = this._bcount[dev.bkey] || (this._bcount[dev.bkey] = { cur: 0, prev: 0, f: -1 });
  }

  // its frame: facing (the tile's, else the block's meta), the yaw that turns local -z to face it, the model's origin and its
  // middle in the world. The origin: the anchor cell's floor centre, or - when the tile carries g.ax (integration 3.8, N-5b:
  // world axes, metres from that centre) - that point less the kind's `origin` turned to its facing (the point of its model
  // that ax names: 0 for a kind drawn about its origin; the v1 dynamo, drawn about its axle cell, names its walkers'
  // centroid). The middle: the kind's atOf(dev, out) (world: its middle when it depends on tile.g - the censer's swing, the
  // carillon's ring, the lung's landing), else its `at`; distances, tiers, light, sound and effects go by it
  _place(dev) {
    const w = this.game.world;
    let f = dev.fSet ? dev.f : (w && w.getMeta ? w.getMeta(dev.pos[0], dev.pos[1], dev.pos[2]) & 3 : 0);
    if (!Number.isFinite(f)) f = 0;
    dev.f = f & 3;
    dev.yaw = -dev.f * Math.PI / 2;
    dev.cos = Math.cos(dev.yaw); dev.sin = Math.sin(dev.yaw);
    dev.qInv.setFromAxisAngle(UP, dev.yaw).invert();
    const g = dev.g, gax = g && Array.isArray(g.ax) && g.ax.length >= 3 ? g.ax : null;
    let ax = 0, ay = 0, az = 0;
    if (gax && Number.isFinite(gax[0]) && Number.isFinite(gax[1]) && Number.isFinite(gax[2]) && Math.abs(gax[0]) < 64 && Math.abs(gax[1]) < 64 && Math.abs(gax[2]) < 64) {
      const o = dev.K.origin;
      ax = gax[0] - (o[0] * dev.cos + o[2] * dev.sin); ay = gax[1] - o[1]; az = gax[2] - (-o[0] * dev.sin + o[2] * dev.cos);
    }
    dev.ox = dev.pos[0] + 0.5 + ax; dev.oy = dev.pos[1] + ay; dev.oz = dev.pos[2] + 0.5 + az;
    const at = dev.K.at;
    this._toWorld(dev, dev.mid.set(at[0], at[1], at[2]));
    if (typeof dev.K.atOf === 'function') {
      const P = this._v[11].copy(dev.mid);
      try { dev.K.atOf(dev, P, this); } catch (err) { this._fail('atOf ' + dev.kind, err); P.copy(dev.mid); }
      if (Number.isFinite(P.x) && Number.isFinite(P.y) && Number.isFinite(P.z) && Math.abs(P.x - dev.pos[0]) < 256 && Math.abs(P.y - dev.pos[1]) < 256
        && Math.abs(P.z - dev.pos[2]) < 256) dev.mid.copy(P);
    }
    if (dev.K.layoutOf) this._fit(dev);
    this._lightKeys(dev);
    if (dev.vis) { dev.vis.grp.rotation.y = dev.yaw; dev.vis.grp.position.set(dev.ox, dev.oy, dev.oz); }
    if (dev.bat) dev.bat.setMatrix(dev);
  }
  // what of its kind follows the hive's layout: KIND.layoutOf(dev, at) -> any of { pick, beacons, service } for this device
  // (its tile.g and dev.f: a bowl at g.h, a boom at its hub's height, the far end of a row, a second ring), each in the form
  // of the kind's own field and in the model's frame, as that is - at([x, y, z]) takes a place as tile.g gives it (metres from
  // the anchor cell's floor centre, the world's axes) into that frame. Read when the device is placed, never every frame;
  // what it leaves out (or gives in another form) is the kind's own
  _fit(dev) {
    const K = dev.K;
    const at = (q) => {
      const x = dev.pos[0] + 0.5 + q[0] - dev.ox, z = dev.pos[2] + 0.5 + q[2] - dev.oz;
      return [x * dev.cos - z * dev.sin, dev.pos[1] + q[1] - dev.oy, x * dev.sin + z * dev.cos];
    };
    let L = null;
    try { L = K.layoutOf(dev, at); } catch (err) { this._fail('layoutOf ' + dev.kind, err); }
    if (!L || typeof L !== 'object') L = G0;
    dev.pick = rowsOk(L.pick, 6) ? L.pick : K.pick;
    dev.service = L.service && typeof L.service === 'object' && !Array.isArray(L.service) ? L.service : null;
    const B = rowsOk(L.beacons, 4) ? L.beacons : K.beacons;
    if (B === dev.beacons) return;
    dev.beacons = B;
    dev.bcol = B === K.beacons ? K._bcol : beaconCols(B);
    if (dev.bk.length !== Math.max(1, B.length)) { const bk = new Float32Array(Math.max(1, B.length)); for (let i = 0; i < B.length && i < dev.bk.length; i++) bk[i] = dev.bk[i]; dev.bk = bk; }
  }
  // the six cells its light is sampled at (round its middle) and the keys of their chunks, kept on the device: the light
  // is read from the chunks' own arrays (world.lightAt makes a key string and an array every call)
  _lightKeys(dev) {
    const x = Math.floor(dev.mid.x), y = Math.floor(dev.mid.y), z = Math.floor(dev.mid.z);
    dev.lx = x; dev.ly = y; dev.lz = z;
    for (let i = 0; i < 6; i++) {
      const k = ((x + LIGHT_OFF[i * 3]) >> 4) + ',' + ((z + LIGHT_OFF[i * 3 + 2]) >> 4);
      if (dev.lck[i] !== k) dev.lck[i] = k;
    }
  }

  _fromTile(dev, t) {
    dev.v = vOf(t);
    const f = Number(t.f);
    const fSet = Number.isFinite(f), was = dev.f, wasG = dev.g;
    dev.fSet = fSet;
    if (fSet) dev.f = ((Math.floor(f) % 4) + 4) % 4;
    dev.occ = Array.isArray(t.occ) ? t.occ.slice(0, SLOTS_MAX) : NONE;
    dev.pw = Number.isFinite(Number(t.pw)) ? cl(Number(t.pw), 0, 1) : 1;
    dev.st = t.st && typeof t.st === 'object' ? t.st : {};
    dev.cfg = t.cfg && typeof t.cfg === 'object' ? t.cfg : {};
    dev.lk = Array.isArray(t.lk) ? t.lk.slice(0, SLOTS_MAX) : NONE;
    // where the hive built it never changes: a push brings an equal copy (the device keeps its own, and is not placed again),
    // and a tile that carries none (a payload saved before tiles had one) takes nothing from the same device
    const g = t.g && typeof t.g === 'object' && !Array.isArray(t.g) ? t.g : typeof t.dev === 'string' && t.dev === dev.id ? wasG : G0;
    if (!sameG(g, wasG)) dev.g = g;
    // the panel's preview stays over the server's states for a moment (an echo of an older setting never flashes back)
    if (dev.patch) { if (this.time - dev.patchT < 0.8) dev.cfg = Object.assign({}, dev.cfg, dev.patch); else dev.patch = null; }
    dev.id = typeof t.dev === 'string' ? t.dev : null;
    this._looks(dev);
    if (!fSet || dev.f !== was || dev.g !== wasG) this._place(dev);
    // a new g may be a new variant (its static body, its batch): built again with that one
    if (dev.g !== wasG && typeof dev.K.variant === 'function' && this._kvOf(dev) !== dev.kv) {
      if (dev.bat) dev.bat.remove(dev);
      if (dev.vis) this._freeVis(dev);
      this._bkey(dev);
    }
  }

  // light sent out through its deck's conduits from a place of the machine (q: a point of its own frame): what it sends into
  // its deck, seen (conduits.js wave: speed in m/s, k its strength). A kind calls it once, when that comes to the wall; false
  // where there is no network to carry it
  wave(dev, q, speed, k) {
    const C = this.hub && this.hub.conduits;
    if (!C || typeof C.wave !== 'function' || !Array.isArray(q)) return false;
    const w = this._toWorld(dev, new THREE.Vector3(+q[0], +q[1], +q[2]));
    return C.wave(null, w.x, w.y, w.z, speed, k);
  }

  // the browser's copy of the tile, as a payload would carry it
  _tileOf(dev) {
    const t = { type: 'hdev', kind: dev.kind, dev: dev.id, v: dev.v, f: dev.f, occ: dev.occ.slice(), pw: dev.pw, st: Object.assign({}, dev.st), cfg: Object.assign({}, dev.cfg) };
    if (dev.lk.length) t.lk = dev.lk.slice();
    if (dev.g !== G0) t.g = dev.g;
    return t;
  }

  onChunk(c) {
    if (this.disposed || !c || !c.ids) return;
    try {
      const seen = new Set(), ids = c.ids;
      for (const k in c.tiles) {
        const t = c.tiles[k];
        if (!t || t.type !== 'hdev') continue;
        const i = +k, kind = this.kindOf.get(ids[i]);
        if (!kind || t.kind !== kind) continue;                            // (a kind this browser cannot draw, or not its block)
        const y = i % H, col = (i - y) / H;
        const pos = [c.cx * 16 + (col >> 4), y, c.cz * 16 + (col & 15)];
        let dev = this.devs.get(keyOf(pos));
        if (dev && dev.kind !== kind) { this._remove(dev.key); dev = null; }
        dev = dev || this._track(pos, kind);
        // an hdev_state that came while the chunk was on its way is newer than the payload fetched before it: kept
        if (dev.v < 0 || vOf(t) >= dev.v) this._fromTile(dev, t); else c.tiles[k] = this._tileOf(dev);
        dev.miss = dev.gone = 0;
        seen.add(i);
      }
      // devices with no tile yet (drawn empty), the belts and the gullets
      const cls = this.cls, belts = [];
      for (let i = 0; i < ids.length; i++) {
        const cl = cls[ids[i]];
        if (!cl) continue;
        const y = i % H, col = (i - y) / H;
        const x = c.cx * 16 + (col >> 4), z = c.cz * 16 + (col & 15);
        if (cl === 1) {
          if (seen.has(i)) continue;
          const kind = this.kindOf.get(ids[i]), key = x + ',' + y + ',' + z;
          let dev = this.devs.get(key);
          if (dev && dev.kind !== kind) { this._remove(key); dev = null; }
          dev = dev || this._track([x, y, z], kind);
          dev.miss = dev.gone = 0;
          if (!dev.fSet) this._place(dev);
        } else if (cl === 2) belts.push([x, y, z, c.meta[i] & 3]);
        else if (cl === 3) { const key = x + ',' + y + ',' + z; if (!this.gullets.has(key)) this.gullets.set(key, { key, pos: [x, y, z], vis: null, far: 0, open: 0, hold: 0, item: null, fall: null }); }
        else if (cl === 4) this.sockChunks.add(c.cx + ',' + c.cz);
      }
      this._setBelts(c.cx, c.cz, belts);
    } catch (err) { this._fail('chunk', err); }
  }

  // a world edit: a device, belt or gullet placed (its tile came with it) or broken
  _onBlock(x, y, z, id, meta, old) {
    if (this.disposed) return;
    try {
      const cl = this.cls[id] || 0, co = this.cls[old] || 0, key = x + ',' + y + ',' + z;
      if (cl === 2 || co === 2) this._beltsDirty(x >> 4, z >> 4);
      if (cl === 4) this.sockChunks.add((x >> 4) + ',' + (z >> 4));
      if (cl === 3) { if (!this.gullets.has(key)) this.gullets.set(key, { key, pos: [x, y, z], vis: null, far: 0, open: 0, hold: 0, item: null, fall: null }); }
      else if (this.gullets.has(key)) this._removeGullet(key);
      if (cl === 1) {
        const kind = this.kindOf.get(id), t = this.game.world.getTile(x, y, z);
        let dev = this.devs.get(key);
        if (dev && dev.kind !== kind) { this._remove(key); dev = null; }
        dev = dev || this._track([x, y, z], kind);
        if (t && t.type === 'hdev' && t.kind === kind && (dev.v < 0 || vOf(t) >= dev.v)) this._fromTile(dev, t);
        else if (!dev.fSet) this._place(dev);
        dev.miss = dev.gone = 0;
      } else if (this.devs.has(key)) this._remove(key);
    } catch (err) { this._fail('block', err); }
  }

  // hdev_state: a device's tile changed (state, occupants, power, looks) - or it is gone
  onState(m) {
    if (this.disposed || !m || !Array.isArray(m.pos) || m.pos.length < 3) return;
    const pos = m.pos.map((v) => Math.floor(Number(v)));
    if (!pos.every(Number.isFinite)) return;
    const key = keyOf(pos);
    if (m.gone || m.tile === null) { this._remove(key); return; }
    const t = m.tile;
    if (!t || typeof t !== 'object' || (t.type && t.type !== 'hdev')) return;
    const kind = t.kind;
    if (typeof kind !== 'string' || !has(KIND, kind)) return;              // (unknown kinds: ignored)
    const w = this.game.world, here = w ? w.get(pos[0], pos[1], pos[2]) : -1;
    if (here >= 0 && this.kindOf.get(here) !== kind) return;               // (not what the block there is)
    let dev = this.devs.get(key);
    if (dev && dev.kind !== kind) { this._remove(key); dev = null; }
    dev = dev || this._track(pos, kind);
    if (dev.v >= 0 && vOf(t) < dev.v) return;                              // (an older state, late)
    this._fromTile(dev, Object.assign({ type: 'hdev' }, t));
    dev.miss = dev.gone = 0;
    // the client's copy of the tile (no world.set: nothing is re-meshed)
    const c = w && w.chunk && w.chunk(pos[0] >> 4, pos[2] >> 4);
    if (c && c.ids && here >= 0) c.tiles[String((((pos[0] & 15) << 4) | (pos[2] & 15)) * H + pos[1])] = this._tileOf(dev);
  }

  // the panel's live preview: a cosmetic setting shown at once, before the server's state confirms it
  preview(pos, patch) {
    const dev = Array.isArray(pos) && patch ? this.devs.get(keyOf(pos)) : null;
    if (!dev) return;
    dev.patch = Object.assign(dev.patch || {}, patch);
    dev.patchT = this.time;
    dev.cfg = Object.assign({}, dev.cfg, patch);
    this._looks(dev);
  }

  // the Looks (LOOKS_COMMON): what the player sees and hears of a device, from its cfg (in place: nothing made)
  _looks(dev) {
    const c = dev.cfg || {}, L = dev.look;
    const lh = c.lk_hue, gl = c.glow;
    const hue = isHex7(lh) && !sameHex(lh, LOOK_DEF.lk_hue) ? lh : (isHex7(gl) ? gl : HIVE_GLOW);
    if (hue !== L.hue) { L.hue = hue; hexInto(dev.u.uGlowC, hue); }
    L.lightK = 0.4 + cl(lookNum(c, 'lk_light'), 0, 1);                              // 0.6 (the default) -> 1
    L.pulseK = cl(lookNum(c, 'lk_pulse'), 0, 2) / 0.5;                         // the pulse rates scaled (kinds cap them at 2 Hz)
    L.hazeK = Math.min(1, 2 * cl(lookNum(c, 'lk_haze'), 0, 1));                     // never more than the device's own
    L.membK = cl(lookNum(c, 'lk_membrane'), 0, 1);
    L.sparksK = 2 * cl(lookNum(c, 'lk_sparks'), 0, 1);
    L.humK = Math.min(1.3, cl(lookNum(c, 'lk_hum'), 0, 1) / 0.7);
    L.hall = cl(lookNum(c, 'lk_hall'), 0, 1);
    const lv = c.lk_vein, vein = isHex7(lv) && !sameHex(lv, LOOK_DEF.lk_vein) ? lv : null;
    if (vein !== L.vein) { L.vein = vein; if (vein) hexInto(L.veinC, vein); }
    dev.lookDirty = true;
  }
  // a membrane's alpha and vein colour after the Looks (each membrane's own values kept: a0, v0)
  _applyLooks(dev, v) {
    dev.lookDirty = false;
    if (!v || !v.membs) return;
    const k = 1.5 - dev.look.membK;                                       // 0.5 -> as built; more translucent toward 1
    for (let i = 0; i < v.membs.length; i++) {
      const dv = v.membs[i];
      dv.aK = k;
      if (!dv.animA) dv.uAlpha = cl(dv.a0 * k, 0.04, 1.6);
      if (dv.v0) dv.uVeinC.copy(dev.look.vein ? dev.look.veinC : dv.v0);
    }
  }

  // for the other parts (tether.js, fx.js, the panel): the device at a cell as this browser knows it
  devAt(x, y, z) { return this.devs.get(x + ',' + y + ',' + z) || null; }
  // the hive's power near a point (the nearest device's), 1 when none is known
  powerNear(x, y, z, r = 48) {
    let best = 1, bd = r * r;
    const L = this._list;
    for (let i = 0; i < L.length; i++) {
      const d = L[i], dd = (d.pos[0] - x) ** 2 + (d.pos[1] - y) ** 2 + (d.pos[2] - z) ** 2;
      if (dd < bd) { bd = dd; best = d.pw; }
    }
    return best;
  }
  // where the Memory Loom's halo is now (tether.js hangs the filaments from it): {c: world centre, r: radius, up: its axis}
  // (a reused object), or null - the device at `at` is not a built Memory Loom
  haloOf(at) {
    const dev = Array.isArray(at) && at.length >= 3 ? this.devs.get(keyOf(at)) : null;
    const v = dev && dev.kind === 'memory' && dev.vis;
    if (!v || !v.haloW) return null;
    this._halo.c = v.haloW; this._halo.r = v.haloR; this._halo.up = v.haloUp;
    return this._halo;
  }
  // a slot's body frame: its world place into `out`, its yaw returned - the tile's g.sc (the server's body_at, exact), else
  // the kind's seat; null when the slot has neither
  seatOf(dev, s, out) {
    const sc = dev.g && Array.isArray(dev.g.sc) ? dev.g.sc[s] : null;
    if (Array.isArray(sc) && sc.length >= 4 && sc.every(Number.isFinite)) {
      out.set(dev.pos[0] + 0.5 + sc[0], dev.pos[1] + sc[1], dev.pos[2] + 0.5 + sc[2]);
      return sc[3];
    }
    const st = dev.K.seats[s];
    if (!st) return null;
    this._toWorld(dev, out.set(st[0], st[1], st[2]));
    return dev.yaw + st[3];
  }
  // carried holds (CLIENT 4.5): a live occupant of a carried kind placed by the kind's own slot frame (out.p, a Vector3, and
  // out.yaw, as KIND.slotFrame fills them); false otherwise (the snapshot's place)
  carriedFrame(hold, out) {
    const at = hold && Array.isArray(hold.at) ? hold.at : null;
    const dev = at && at.length >= 3 ? this.devs.get(keyOf(at)) : null;
    if (!dev || !dev.vis || !dev.K.carried || typeof dev.K.slotFrame !== 'function' || !out || !out.p) return false;
    try { dev.K.slotFrame(this, dev, Math.floor(fin(hold.s, 0)), out); } catch (err) { this._fail('slotFrame ' + dev.kind, err); return false; }
    return Number.isFinite(out.yaw) && Number.isFinite(out.p.x) && Number.isFinite(out.p.y) && Number.isFinite(out.p.z);
  }
  // her pose's per-slot extras (KIND.hx fills dev.hx[s] in its frame): the reused object, or null
  holdExtras(hold) {
    const at = hold && Array.isArray(hold.at) ? hold.at : null;
    const dev = at && at.length >= 3 ? this.devs.get(keyOf(at)) : null;
    return dev && dev.hx ? dev.hx[Math.floor(fin(hold.s, 0))] || null : null;
  }

  _remove(key) {
    const dev = this.devs.get(key);
    if (!dev) return;
    this.devs.delete(key);
    const L = this._list, i = dev._i, last = L.length - 1;
    if (L[i] === dev) { if (i !== last) { L[i] = L[last]; L[i]._i = i; } L.length = last; }
    this._freeVis(dev);
    this._stopSound(dev);
  }

  // ---------------------------------------------------------------------------------------------- effects
  // an effect at a place (game.js hands every hollow_* fx to the hub, the hub to each part): the device it happened at
  // (the nearest within 4 m of its pos whose kind has onFx) hears it - a flare, a dip, a kick of its own (light rule kept) -
  // and so does the one at each further anchor it names (fxPlaces), each device once
  onFx(m) {
    if (this.disposed || !m || typeof m.kind !== 'string') return;
    const at = fxPlaces(m);
    if (!at.length) return;
    if (m.kind === 'hollow_heart') this.sig.shock = 1;                    // (the hub signal: the Heart's shock, CLIENT 3.3)
    else if (m.kind === 'hollow_gulp') this._gulletGulp(at[0]);           // (an intake has taken what a belt brought)
    const told = [];
    for (const [x, y, z] of at) {
      let best = null, bd = 16;
      const L = this._list;
      for (let i = 0; i < L.length; i++) {
        const d = L[i];
        if (typeof d.K.onFx !== 'function') continue;
        const dd = Math.min((d.mid.x - x) ** 2 + (d.mid.y - y) ** 2 + (d.mid.z - z) ** 2, (d.pos[0] + 0.5 - x) ** 2 + (d.pos[1] + 0.5 - y) ** 2 + (d.pos[2] + 0.5 - z) ** 2);
        if (dd < bd) { bd = dd; best = d; }
      }
      if (!best || told.includes(best)) continue;
      told.push(best);
      try { best.K.onFx(this, best, best.vis, m); } catch (err) { this._fail('fx ' + best.kind, err); }
    }
  }

  // ---------------------------------------------------------------------------------------------- picking (CLIENT 3.12)
  // the anchor of the nearest built device whose pick boxes the ray meets within `max` metres (big, high or hanging
  // devices: the player clicks the body, the panel opens for the anchor; the server's distance check runs from the anchor)
  pickDevice(ray, max = 7) {
    if (!ray || !ray.origin || !ray.direction) return null;
    const o = ray.origin, d = ray.direction, L = this._list;
    let best = null, bt = max;
    for (let i = 0; i < L.length; i++) {
      const dev = L[i], B = dev.pick;
      if (!B.length || !dev.vis || !dev.vis.grp.visible) continue;
      if ((dev.mid.x - o.x) ** 2 + (dev.mid.y - o.y) ** 2 + (dev.mid.z - o.z) ** 2 > PICK_R * PICK_R * 4) continue;
      // the ray in the device's frame
      const rx = o.x - dev.ox, ry = o.y - dev.oy, rz = o.z - dev.oz;
      const lx = rx * dev.cos - rz * dev.sin, ly = ry, lz = rx * dev.sin + rz * dev.cos;
      const dx = d.x * dev.cos - d.z * dev.sin, dy = d.y, dz = d.x * dev.sin + d.z * dev.cos;
      for (let b = 0; b < B.length; b++) {
        const bx = B[b];
        let t0 = 0, t1 = bt;
        const slab = (p, dd, lo, hi) => {
          if (Math.abs(dd) < 1e-9) return p >= lo && p <= hi;
          let a = (lo - p) / dd, c = (hi - p) / dd;
          if (a > c) { const s = a; a = c; c = s; }
          t0 = Math.max(t0, a); t1 = Math.min(t1, c);
          return t0 <= t1;
        };
        if (slab(lx, dx, bx[0], bx[3]) && slab(ly, dy, bx[1], bx[4]) && slab(lz, dz, bx[2], bx[5]) && t0 < bt) { bt = t0; best = dev; }
      }
    }
    return best ? { pos: best.pos.slice(), kind: best.kind, dist: bt } : null;
  }

  // ---------------------------------------------------------------------------------------------- every frame
  update(dt, camera) {
    if (this.disposed) return;
    const g = this.game;
    this.time += dt;
    this.frameN++;
    const cam = camera || (g.admin && g.admin.camOn ? g.admin.camera : g.camera);
    if (!cam) return;
    const f = this._f;
    f.dt0 = Math.min(0.1, Math.max(0, dt)); f.dt = 0; f.t = this.time; f.rt = this._serverT(); f.full = true; f.occ = NONE; f.cam = cam; f.tier = 0; f.tend = null;
    this._frameRate(f);
    this._shared(cam);
    try { this._signals(f); } catch (err) { this._fail('signals', err); }
    const adm = g.admin;
    this._cutY = adm && adm.cutAt ? fin(adm.cutAt(), Infinity) : Infinity;
    if (this.decks && this.decks.update) { try { this.decks.update(cam); } catch (err) { this._fail('decks', err); } }
    try { this._validate(f); } catch (err) { this._fail('validate', err); }
    try { this._indexOcc(); } catch (err) { this._fail('occupants', err); }
    // 1. where each device stands: its distance, whether it is seen, its tier; the build queue
    const L = this._list, bq = this._bq;
    bq.length = 0;
    for (let i = 0; i < L.length; i++) { try { this._scan(L[i], f, cam); } catch (err) { this._fail('device ' + L[i].kind, err); } }
    // 2. builds within the budget, nearest first (and one kind merged ahead of need on a fast frame)
    try { this._builds(f); } catch (err) { this._fail('build', err); }
    if (this._bareT >= 0 && (this._bareT -= f.dt0) < 0) { try { this._bareBlocks(); } catch (err) { this._fail('bare blocks', err); } }
    // 3. each built device
    for (let i = 0; i < L.length; i++) {
      const dev = L[i];
      if (!dev.vis) continue;
      try { this._updateDev(dev, f, cam); } catch (err) { this._fail('device ' + dev.kind, err); }
    }
    f.dt = f.dt0;
    const BL = this._batchList;
    for (let i = 0; i < BL.length; i++) BL[i].flush(this._batchSeen(BL[i]));
    try { this.imp.update(f); } catch (err) { this._fail('impostors', err); }
    if (this.standins && this.standins.flush) { try { this.standins.flush(this); } catch (err) { this._fail('standins', err); } }
    this._updateBelts(f, cam);
    this.gullets.forEach(this._gulletEach);
    try { this._lamps(f, cam); } catch (err) { this._fail('lamps', err); }
    try { this._sounds(f, cam); } catch (err) { this._fail('sound', err); }
    try { const w = g.ui && g.ui.find && g.ui.find(PANEL_KIND); if (w && w.obj && w.obj.tick) w.obj.tick(dt); } catch (err) { this._fail('panel', err); }
  }

  // the server's own seconds (its ticks: the clock of its panels, its locks and the snapshots) at this moment, as the
  // snapshots' arrivals tell (entities.js serverNow); this browser's before the first
  _serverT() {
    const E = this.game.entities, t = E && typeof E.serverNow === 'function' ? E.serverNow(performance.now() / 1000) : this.time;
    return Number.isFinite(t) ? t : this.time;
  }

  // the fallback LOD step (audit 3.4): while frames take over 22 ms (smoothed) the hero kinds' near and far radii shrink,
  // down to 60 %, a tenth a second; fast frames let them grow back
  _frameRate(f) {
    const dt = f.dt0;
    this._dtS += (dt - this._dtS) * 0.05;
    if (this._dtS > SLOW_DT) this.lodScale = Math.max(LOD_MIN, this.lodScale - 0.1 * dt);
    else if (this._dtS < SLOW_DT * 0.8) this.lodScale = Math.min(1, this.lodScale + 0.05 * dt);
  }

  // the hub signals (CLIENT 3.3 step 1) others read (the conduits, the living hall): sig.breath and sig.beat 0..1 from the
  // nearest seen device whose kind gives them (KIND.sig(D, dev, out) writes out.breath and/or out.beat - the Lung's and the
  // Heart's own phases; left NaN: none), each moved toward its source by at most 0.05 a frame (back to 0 with none near);
  // sig.shock 1 on a hollow_heart effect, fading over a second
  _signals(f) {
    const S = this.sig, o = this._sigOut, L = this._list;
    let br = NaN, bd = Infinity, bt = NaN, td = Infinity;
    for (let i = 0; i < L.length; i++) {
      const d = L[i], fn = d.K.sig;
      if (typeof fn !== 'function' || !d.see) continue;
      o.breath = NaN; o.beat = NaN;
      try { fn(this, d, o); } catch (err) { this._fail('sig ' + d.kind, err); continue; }
      if (Number.isFinite(o.breath) && d.dist < bd) { bd = d.dist; br = o.breath; }
      if (Number.isFinite(o.beat) && d.dist < td) { td = d.dist; bt = o.beat; }
    }
    const wb = br === br ? cl(br, 0, 1) : 0, wt = bt === bt ? cl(bt, 0, 1) : 0;
    S.breath += cl(wb - S.breath, -0.05, 0.05);
    S.beat += cl(wt - S.beat, -0.05, 0.05);
    S.shock = S.shock > f.dt0 ? S.shock - f.dt0 : 0;
  }

  // the world's light, fog and cutaway as the terrain has them this frame (one write for every material)
  _shared(cam) {
    const U = this.U, w = this.game.world, sh = w && w.materials && w.materials.shared;
    U.uTime.value = this.time % 3600;
    if (sh) {
      if (sh.uDaylight) U.uDaylight.value = sh.uDaylight.value;
      if (sh.uMinLight) U.uMinLight.value = sh.uMinLight.value;
      if (sh.uFogNear) U.uFogNear.value = sh.uFogNear.value;
      if (sh.uFogFar) U.uFogFar.value = sh.uFogFar.value;
      if (sh.uHaze) U.uHaze.value = sh.uHaze.value;
      if (sh.uCut) U.uCut.value = sh.uCut.value;
      if (sh.uAmbColor) U.uAmbColor.value.copy(sh.uAmbColor.value);
      if (sh.uSunColor) U.uSunColor.value.copy(sh.uSunColor.value);
      if (sh.uFogColor) U.uFogColor.value.copy(sh.uFogColor.value);
      if (sh.uSunDir) U.uSunDir.value.copy(sh.uSunDir.value);
    }
    const r = this.game.renderer, el = r && r.domElement;
    if (el && el.height) U.uPx.value = el.height / 2 / Math.tan(((cam.fov || 60) * Math.PI / 180) / 2);
  }

  // who is held where: the people whose newest snapshot holds them at an anchor (several on the wheel), in slot order -
  // lists kept per anchor and stamped with the frame (nothing made once each anchor has its list); and the Hollow at work
  _indexOcc() {
    const ents = this.game.entities;
    this._nItems = 0;
    if (!ents || !ents.map) return;
    ents.map.forEach(this._occEach);
    for (let i = this._nItems; i < this._items.length && this._items[i]; i++) this._items[i] = null;     // (none kept past its time)
  }
  _occEach(e) {
    const s = e.last;
    if (s && s.type === 'item' && this.gullets.size) { this._items[this._nItems++] = e; return; }
    const h = s && s.hold;
    if (h && Array.isArray(h.at) && h.at.length >= 3) this._index(this._occ, e, h.at, fin(h.s, 0));
    const td = s && s.tend;
    if (td && Array.isArray(td.at) && td.at.length >= 3) this._index(this._tend, e, td.at, 0);
  }
  _index(map, e, at, s) {
    const x = Math.floor(at[0]), y = Math.floor(at[1]), z = Math.floor(at[2]);
    if (!(e._hk && e._hx === x && e._hy === y && e._hz === z && e._hm === map)) { e._hk = x + ',' + y + ',' + z; e._hx = x; e._hy = y; e._hz = z; e._hm = map; }
    let list = map.get(e._hk);
    if (!list) { list = []; list.f = -1; map.set(e._hk, list); }
    // (a list's first entry this frame: set, never truncated to nothing - an emptied array lets go of its storage, and
    // the next push would make it again)
    if (list.f !== this.frameN) { list.f = this.frameN; list[0] = e; if (list.length !== 1) list.length = 1; return; }
    // (in slot order, by insertion: nothing sorted, nothing made)
    let i = list.length;
    list.push(e);
    while (i > 0 && fin(list[i - 1].last.hold && list[i - 1].last.hold.s, 0) > s) { list[i] = list[i - 1]; i--; }
    list[i] = e;
  }
  _occOf(key) { const l = this._occ.get(key); return l && l.f === this.frameN ? l : NONE; }
  _tendOf(key) { const l = this._tend.get(key); return l && l.f === this.frameN && l.length ? l[0] : null; }

  // every device looked at again every half second, a slice of them each frame (spread out: no spike, and a function run
  // every frame is optimised where one run twice a second is not): a device whose block is gone is forgotten (a chunk not
  // loaded only after a while: a state for a chunk still on its way must survive until it comes); the light it stands in;
  // its deck (a plan arrived late). The anchors' lists and the belts and gullets every half second.
  _validate(f) {
    const dt = f.dt0;
    const w = this.game.world, p = this.game.player;
    if (!w) return;
    const L = this._list;
    let k = Math.ceil(L.length * Math.min(1, dt / 0.5));
    if (k > L.length) k = L.length;
    for (let c = 0; c < k; c++) {
      if (this._valI >= L.length) this._valI = 0;
      const dev = L[this._valI++];
      if (!dev) continue;
      const el = Math.min(1, Math.max(0, this.time - dev.valT));
      dev.valT = this.time;
      const x = dev.pos[0], y = dev.pos[1], z = dev.pos[2];
      // (its block read from its chunk, found by the key kept on the device: world.get makes a key string every call)
      const ch = w.chunks && w.chunks.get ? w.chunks.get(dev.ck) : undefined;
      const id = ch && ch.ids && y >= 0 && y < H ? ch.ids[((((x & 15) << 4) | (z & 15)) * H) + y] : w.get(x, y, z);
      if (id === -1) {
        dev.miss += el;
        const far = p && p.pos ? Math.hypot(x - p.pos[0], z - p.pos[2]) > 200 : false;
        if (dev.miss > 30 || far) this._remove(dev.key);
        continue;
      }
      dev.miss = 0;
      if (this.kindOf.get(id) !== dev.kind) { dev.gone += el; if (dev.gone > 1.5) this._remove(dev.key); continue; }
      dev.gone = 0;
      if (this.decks && this.decks.deckOf) {
        const dk = Math.floor(fin(this.decks.deckOf(dev), 0)), wl = this.decks.wellOf ? this.decks.wellOf(dev) || null : null;
        if (dk !== dev.deck) { dev.deck = dk; if (dev.bat) dev.bat.remove(dev); this._bkey(dev); }
        dev.well = wl;
      }
      if (dev.vis) this._light(dev);
    }
    // (anchors nobody is held at any more: their lists let go)
    this._valT -= dt;
    if (this._valT > 0) return;
    this._valT = 0.5;
    this._occ.forEach(this._pruneEach);
    this._tend.forEach(this._pruneEach);
    this.beltChunks.forEach(this._beltValEach);
    this.gullets.forEach(this._gulletValEach);
  }

  // the light at a cell (its six neighbours' best, as the terrain lights a face), into out [sky, block] 0..1 (the belts:
  // cells in the chunk `ch` are read from its light array - world.lightAt makes a key string and an array every call)
  _lightAt(x, y, z, out, ch) {
    const w = this.game.world;
    if (!w || !w.lightAt) { out[0] = 1; out[1] = 0; return out; }
    let sky = 0, blk = 0;
    const lit = ch && ch.light ? ch.light : null;
    for (let i = 0; i < LIGHT_OFF.length; i += 3) {
      const nx = x + LIGHT_OFF[i], ny = y + LIGHT_OFF[i + 1], nz = z + LIGHT_OFF[i + 2];
      if (lit && ny >= 0 && ny < H && (nx >> 4) === ch.cx && (nz >> 4) === ch.cz) {
        const v = lit[((((nx & 15) << 4) | (nz & 15)) * H) + ny], s = v >> 4, b = v & 15;
        if (s > sky) sky = s; if (b > blk) blk = b;
        continue;
      }
      const L = w.lightAt(nx, ny, nz);
      if (L) { if (L[0] > sky) sky = L[0]; if (L[1] > blk) blk = L[1]; }
    }
    out[0] = sky / 15; out[1] = blk / 15;
    return out;
  }
  // the light a device stands in: the six cells round its middle, each read from its chunk's light array (sky << 4 | block,
  // as world.js keeps it) found by the key kept on the device (_lightKeys) - nothing made, whichever chunk a cell is in;
  // world.lightAt only for a cell whose chunk has no light yet (not meshed) or one off the world's height
  _light(dev) {
    const w = this.game.world, out = dev.light;
    if (!w || !w.lightAt) { out[0] = 1; out[1] = 0; return; }
    const C = w.chunks && typeof w.chunks.get === 'function' ? w.chunks : null, keys = dev.lck;
    let sky = 0, blk = 0;
    for (let i = 0; i < 6; i++) {
      const nx = dev.lx + LIGHT_OFF[i * 3], ny = dev.ly + LIGHT_OFF[i * 3 + 1], nz = dev.lz + LIGHT_OFF[i * 3 + 2];
      const c = C !== null && ny >= 0 && ny < H ? C.get(keys[i]) : undefined, lit = c ? c.light : null;
      if (lit && lit.length >= 16 * 16 * H) {
        const v = lit[((((nx & 15) << 4) | (nz & 15)) * H) + ny], s = v >> 4, b = v & 15;
        if (s > sky) sky = s; if (b > blk) blk = b;
        continue;
      }
      const L = w.lightAt(nx, ny, nz);
      if (L) { if (L[0] > sky) sky = L[0]; if (L[1] > blk) blk = L[1]; }
    }
    out[0] = sky / 15; out[1] = blk / 15;
  }

  // the cutaway (F6) hides a device whole only when even its lowest part is above the cut (the shaders cut the rest)
  // (the cut read once a frame into _cutY by update: not asked of the admin for every device)
  _cutHides(dev) { return dev.pos[1] + dev.low >= this._cutY + 0.5; }

  // 1. a device's distance and tier (CLIENT 3.4): edges `full`, `any`, `imp` (a hero kind's shrunk by lodScale), each moved
  // only 2 m past it; the far timers; the build queue
  _scan(dev, f, cam) {
    const L0 = dev.lod0, R = dev.lodR;
    const s = dev.hero ? this.lodScale : 1;
    R.full = L0.full * s; R.any = Math.max(R.full, L0.any * s); R.imp = L0.imp;
    const d = dev.dist = cam.position.distanceTo(dev.mid);
    dev.see = this.decks && this.decks.visible ? this.decks.visible(dev) !== false : true;
    // the tier, with hysteresis
    let t = dev.tierN;
    const e0 = R.full, e1 = R.any, e2 = Math.max(R.imp, R.any);
    if (!dev.see) t = 3;
    else {
      if (t > 3) t = 3;
      for (;;) {
        const out = t === 0 ? e0 : t === 1 ? e1 : t === 2 ? e2 : Infinity;
        if (t < 3 && d > out + HYST) { t++; continue; }
        const inner = t === 1 ? e0 : t === 2 ? e1 : t === 3 ? e2 : -Infinity;
        if (t > 0 && d < inner - HYST) { t--; continue; }
        break;
      }
    }
    dev.tierN = t;
    // freed after 3 s beyond `free`, or 20 s unseen (deck culling)
    if (d > L0.free) { dev.far += f.dt0; if (dev.far > FREE_T && dev.vis) this._freeVis(dev); } else dev.far = 0;
    if (!dev.see) { dev.hid += f.dt0; if (dev.hid > HIDDEN_T && dev.vis) this._freeVis(dev); } else dev.hid = 0;
    // the batch it could share: counted this frame (the decision reads last frame's count)
    const bc = dev.bc;
    if (bc) { if (bc.f !== this.frameN) { bc.f = this.frameN; bc.prev = bc.cur; bc.cur = 0; } if (t <= 1 && dev.see) bc.cur++; }
    // geometry merged ahead of need (within 160 m), the build queue (within `build`, seen)
    if (d <= WARM_R && dev.kg === null) { const kg = this._kgeo[dev.kv]; if (kg) dev.kg = kg; else this._warm.add(dev.kv); }
    if (!dev.vis && dev.see && d <= L0.build && t <= 1) this._bq.push(dev);
  }

  // 2. builds (CLIENT 3.8): the nearest first, at most 6 a frame and at most 3 ms (at least one); a kind whose static
  // geometry is not merged yet counts double and is taken only as the frame's first build; one kind merged ahead of need
  // on a fast frame (the largest by its triangles first) - in a frame whose cold build merged its own kind, only when that
  // left at least half of the 3 ms (so a frame never carries two costly merges: CLIENT 0.4's one merge a frame, where a
  // merge costs; 11.1 #7's 47 kinds appearing at once still all built within 40 frames where merges are cheap)
  _builds(f) {
    const bq = this._bq;
    let n = 0, made = 0;
    this._coldBuilt = false;
    const t0 = bq.length ? now() : 0;
    while (bq.length && n < BUILD_N) {
      let bi = 0;
      for (let i = 1; i < bq.length; i++) if (bq[i].dist < bq[bi].dist) bi = i;
      const dev = bq[bi];
      bq[bi] = bq[bq.length - 1]; bq.length--;
      if (!this._blockOk(dev)) continue;
      const cold = !this._kgeo[dev.kv];
      if (cold && n > 0) continue;                                         // (next frame: a merge counts double)
      try { this._buildVis(dev); } catch (err) { this._stands(dev.kind, false); throw err; }
      this._stands(dev.kind, true);
      made++;
      n += cold ? 2 : 1;
      if (cold) this._coldBuilt = true;
      if (now() - t0 > BUILD_MS) break;
    }
    this.stats.frameBuilds = made;
    this.stats.builds += made;
    // (one merge ahead of need on a fast frame - after a cold build's own merge only if it was cheap)
    if (this._warm.size && f.dt0 < FAST_DT && (!this._coldBuilt || now() - t0 < BUILD_MS * 0.5)) {
      let best = null, bt = -1;
      for (const k of this._warm) { const info = this._kvs.get(k), K = KIND[info ? info.kind : k], tr = K ? K._budget.tris : 0; if (tr > bt) { bt = tr; best = k; } }
      if (best) { try { this._mergeKind(best); } catch (err) { this._warm.delete(best); this._fail('merge ' + best, err); } }
    }
  }

  // the power a device draws on: everything dims as the hive fails and a failing hive's light falters (flickerAt);
  // broken or dormant, dark; the Looks' light intensity; the glows moved at most 0.2 a frame
  // (written out, no helpers: this runs for every device every frame, and a number passed to or returned from a call that
  // is not inlined is a new heap number)
  _power(dev) {
    if (dev.st !== dev.stS) this._stGen(dev);
    const pw = dev.pw;
    let fail = (0.3 - pw) / 0.3;
    fail = fail > 1 ? 1 : fail > 0 ? fail : 0;
    let falter = 1;
    if (fail > 0) { flick(this, 0.6, dev.seed); falter = 1 - fail * (1 - FLK[0]); }
    dev.pwK = (0.25 + 0.75 * pw) * falter;
    const dark = dev.gBroken || dev.gDorm ? DARK : 1;
    let d = dev.pwK * dev.look.lightK * dark - dev.glowK;
    dev.glowK += d > 0.2 ? 0.2 : d < -0.2 ? -0.2 : d;
    const u = dev.u;
    d = (dev.gOff ? 0.1 : 0.4) * dev.glowK - u.uGlowI;
    u.uGlowI += d > 0.2 ? 0.2 : d < -0.2 ? -0.2 : d;
    const ll = u.uLL;
    ll.x = dev.light[0]; ll.y = dev.light[1]; ll.z = pw;
  }

  // broken or dormant, a machine is dark (CLIENT 6.0) - and it gets no frame, so what its kind lit would burn on as it was
  // left: every light its meshes carry (DARK_KEYS) is put out here, down to a tenth, well inside the light rule; one that was
  // dimmer stays so. Mended, those nobody else moves (a kind's constant lights) are given back what they had. A light that something else moves - its kind's frame, or a render hook of its own -
  // is left to that (hence the few frames of watching first: far kinds move theirs every third). now: at once (built when it
  // was dead already). The list is made when it breaks, nothing after
  _dark(dev, v, dark, now = false) {
    let L = v.dark;
    if (!L) {
      const of = [], key = [], seen = new Set([dev.u]);
      if (!dev.kog && v.gdv) seen.add(v.gdv);                               // (these two follow dev.glowK: _power, _updateDev)
      const add = (dv) => {
        if (!dv || seen.has(dv)) return;
        seen.add(dv);
        for (const k of DARK_KEYS) if (typeof dv[k] === 'number') { of.push(dv); key.push(k); }
      };
      const see = (o) => add(o.userData.dv);
      add(v.gdv); v.grp.traverse(see); v.att.traverse(see);
      L = v.dark = { of, key, on: dark, from: Float64Array.from(of, (dv, i) => dv[key[i]]), was: Float64Array.from(of, (dv, i) => dv[key[i]]), idle: new Uint8Array(of.length) };
    }
    if (L.on !== dark) { L.on = dark; L.idle.fill(0); }
    if (dark) dev.acc = 0;                                                  // (mended, it goes on from where it stood)
    if (now && dev.u.uGlowI > DARK) dev.u.uGlowI = DARK;
    const of = L.of, key = L.key, was = L.was, from = L.from, idle = L.idle;
    let left = dark;
    for (let i = 0; i < of.length; i++) {
      const dv = of[i], k = key[i], x = dv[k];
      if (now) { if (x > DARK) dv[k] = DARK; }
      else if (x !== was[i]) { idle[i] = 0; if (!dark) from[i] = 0; }
      else if (idle[i] < 4) idle[i]++;
      else if (dark) { if (x > DARK) dv[k] = x - Math.min(DARK_DV, x - DARK); }
      else if (x < from[i]) dv[k] = x + Math.min(DARK_DV, from[i] - x);
      was[i] = dv[k];
      if (was[i] < from[i]) left = true;
    }
    if (!left) v.dark = null;
  }

  // 3. a built device (CLIENT 3.3 step 7): visibility by tier, the far model, power and glow, its batch row, its slots,
  // then the kind's frame at its cadence (every frame near, every third far)
  // (what it reads of the kind and the visuals is on the record: dev.vg, dev.kb ... - one shape for every device)
  _updateDev(dev, f, cam) {
    if (dev.st !== dev.stS) this._stGen(dev);
    const v = dev.vis, tier = dev.tierN, grp = dev.vg;
    const show = tier <= 1 && dev.see && !this._cutHides(dev);
    if (grp.visible !== show) grp.visible = show;
    if (!show) {
      dev.va.visible = false;
      if (dev.bat) dev.bat.remove(dev);
      if (this.standins && this.standins.hide) this.standins.hide(this, dev);
      dev.shown = -1;
      return;
    }
    const full = tier === 0;
    if (dev.shown !== tier) {
      dev.shown = tier;
      for (let i = 0; i < v.nears.length; i++) v.nears[i].visible = full;
      const fs = v.farSwap;                                                 // (living parts with a coarser far shape)
      if (fs) for (let i = 0; i < fs.length; i += 3) fs[i].geometry = full ? fs[i + 1] : fs[i + 2];
      this._applyStatics(dev, v);
    }
    dev.va.visible = full;
    this._power(dev);
    if (!dev.kog) { const gv = dev.vgd, gd = (dev.gOff ? 0.2 : 0.8) * dev.glowK - gv.uI; gv.uI += gd > 0.2 ? 0.2 : gd < -0.2 ? -0.2 : gd; }
    if (dev.gBroken || dev.gDorm || v.dark) this._dark(dev, v, dev.gBroken || dev.gDorm);
    if (dev.lookDirty) this._applyLooks(dev, v);
    // the generic states (CLIENT 6.0): growing into its alcove (scaled from its root), a fault (an amber ember, a stutter)
    const gr = dev.gGr >= 0 ? dev.gGr : (dev.gDorm ? 0.35 : 1);
    dev.sm.gr += (gr - dev.sm.gr) * (1 - Math.exp(-f.dt0 * 1.5));
    const sc = 0.35 + 0.65 * dev.sm.gr;
    if (Math.abs(grp.scale.x - sc) > 1e-4) grp.scale.setScalar(sc);
    const fault = dev.gFault && !dev.gBroken, em = dev.vem;
    em.visible = fault && full;
    if (fault) {
      const emd = dev.vemd, ed = 0.5 * dev.glowK * (0.78 + 0.22 * Math.sin(this.time * TAU * 0.5)) - emd.uI;
      emd.uI += ed > 0.2 ? 0.2 : ed < -0.2 ? -0.2 : ed;
      if (full) this._face(em, grp, cam);
    }
    // its row in the batch of its kind and deck (with at least BATCH_MIN devices to share it), its own meshes otherwise
    if (dev.kb) this._batchRow(dev, v, tier);
    // the frame: far ones every third frame (with the time gone by); broken: frozen where it stopped; growing: not before
    // it is nearly grown
    dev.acc += f.dt0;
    if (dev.gBroken || dev.sm.gr < 0.95 || (!full && (this.frameN + (dev.seed & 3)) % 3)) { if (dev.bat) dev.bat.set(dev); return; }
    let stut = 1;
    if (fault) { flick(this, 0.5, dev.seed); stut = 0.55 + 0.45 * FLK[0]; }
    f.dt = Math.min(0.3, dev.acc) * stut;
    dev.acc = 0;
    f.full = full;
    f.tier = tier;
    f.occ = this._occOf(dev.key);
    f.tend = this._tendOf(dev.key);
    const slots = dev.slots;
    for (let s = 0; s < SLOTS_MAX; s++) slots[s] = null;
    for (let i = 0; i < f.occ.length; i++) { const e = f.occ[i], s = Math.floor(fin(e.last.hold.s, 0)); if (s >= 0 && s < SLOTS_MAX && !slots[s]) slots[s] = e; }
    dev.K.frame(this, dev, v, f);
    if (dev.khx) this._hx(dev, v, f);
    if (dev.bat) dev.bat.set(dev);
    if (this.standins && this.standins.device) this.standins.device(this, dev, f);
  }
  // a kind's per-slot extras for her pose (CLIENT 3.1, 4.5: KIND.hx(D, dev, v, s, out) fills out = dev.hx[s] after its frame,
  // for the live occupant and the stand-in alike - holdExtras hands them to entities.js; one reused object a seat)
  _hx(dev, v, f) {
    const H = dev.hx, K = dev.K;
    for (let s = 0; s < H.length; s++) { try { K.hx(this, dev, v, s, H[s], f); } catch (err) { this._fail('hx ' + dev.kind, err); } }
  }

  // the generic states (CLIENT 6.0) of a new st, onto the record: broken, dormant, faulty, growing (gr, -1 when not sent);
  // stopped (a factory kind's st.on: its seams sink to a quarter, as its kind's own lights do; a v1 kind's `on` is that
  // someone works at it)
  _stGen(dev) {
    const st = dev.st || NONE, g = st.gr;
    dev.stS = dev.st;
    dev.gBroken = !!st.broken; dev.gDorm = !!st.dorm; dev.gFault = !!st.fault;
    dev.gOff = (st.on === false || st.on === 0) && !V1_KINDS.includes(dev.kind);
    dev.gGr = typeof g === 'number' ? (g > 1 ? 1 : g > 0 ? g : 0) : -1;
  }

  // the static parts at the tier's quality (the far part in L1, if the kind has one: a material it lacks is not drawn)
  // and the batched part hidden while the batch draws it
  _applyStatics(dev, v) {
    const far = dev.shown === 1 && dev.K.far, kg = this._kg(dev.kv), kf = this._kgeoFar[dev.kv] || kg;
    for (let i = 0; i < v.statics.length; i++) {
      const s = v.statics[i];
      const geo = far ? (kf[s.part] && kf[s.part][s.mat]) : (kg[s.part] && kg[s.part][s.mat]);
      const batched = !!dev.bat && s.part === 'base';
      s.mesh.visible = !!geo && !batched;
      if (geo && s.mesh.geometry !== geo) s.mesh.geometry = geo;
    }
  }

  // a batched kind's row: in the deck's batch of its far part (L1) or base (L0) when at least BATCH_MIN devices could share
  // it, else none (its own meshes draw it)
  _batchRow(dev, v, tier) {
    const want = dev.bc && dev.bc.prev >= BATCH_MIN ? (tier === 1 && dev.kfar ? 'far' : 'base') : null;
    const cur = dev.bat ? dev.bat.part : null;
    if (want === cur) return;
    if (dev.bat) dev.bat.remove(dev);
    if (want) { const b = this._batch(dev, want); if (b) b.add(dev); }
    this._applyStatics(dev, v);
  }
  _batch(dev, part) {
    const key = dev.bkey + '|' + part;
    let b = this._batches.get(key);
    if (!b) {
      const geos = part === 'far' ? (this._kgeoFar[dev.kv] || {}).base : (this._kgeo[dev.kv] || {}).base;
      if (!geos) return null;
      const lit = {};
      for (const mat in geos) if (LIT_FAM.has(mat) || mat === 'glow') lit[mat] = geos[mat];
      b = new KindBatch(this, key, dev.kv, part, dev.deck || 0, lit);
      this._batches.set(key, b);
      this._batchList.push(b);
      // (its twin made with it: a device going far never makes a batch in steady state)
      const twin = part === 'far' ? 'base' : 'far';
      if (dev.K.far && !this._batches.has(dev.bkey + '|' + twin)) this._batch(dev, twin);
    }
    return b;
  }
  // a batch is drawn when its deck is seen (deck culling: every deck without a plan)
  _batchSeen(b) { return !this.decks || !this.decks.deckSeen || this.decks.deckSeen(b.deck) !== false; }

  _blockOk(dev) {
    const w = this.game.world;
    return !!w && this.kindOf.get(w.get(dev.pos[0], dev.pos[1], dev.pos[2])) === dev.kind;
  }

  _buildVis(dev) {
    const g = new THREE.Group();
    g.name = 'hdev ' + dev.kind + ' ' + dev.key;
    g.position.set(dev.ox, dev.oy, dev.oz);
    g.rotation.y = dev.yaw;
    this.group.add(g);
    const att = new THREE.Group();                                        // (in world space: what follows the occupant's joints)
    att.name = 'hdev-att ' + dev.key;
    this.group.add(att);
    const v = dev.vis = { grp: g, att, own: [], statics: [], nears: [], membs: [], gdv: { uColor: dev.u.uGlowC, uI: 0 }, ember: null, emberDv: null, dark: null };
    dev.vg = g; dev.va = att; dev.vgd = v.gdv;
    if (dev.khx && !dev.hx) { dev.hx = []; for (let s = 0; s < Math.max(1, dev.K.seats.length); s++) dev.hx.push({}); }
    dev.acc = 0; dev.shown = -1;
    this._light(dev);
    this._own = v.own;                                                    // (what is made now is this device's own)
    try {
      this._static(dev, v, 'base', g);
      dev.K.build(this, dev, v);
      v.emberDv = { uColor: rawCol(1.0, 0.6, 0.2), uI: 0 };
      v.ember = this._mesh(this.S.g.ember, this.S.m.glowSoft, v.emberDv, g);
      v.ember.position.set(dev.K.at[0], dev.K.at[1], dev.K.at[2]);
      v.ember.visible = false;
      v.ember.renderOrder = 11;
      dev.vem = v.ember; dev.vemd = v.emberDv; dev.vgd = v.gdv;
    } finally { this._own = null; }
    if (dev.st !== dev.stS) this._stGen(dev);
    if (dev.gBroken || dev.gDorm) this._dark(dev, v, true, true);           // (come upon dead: never seen lit)
    dev.lookDirty = true;
  }

  // a kind's static part as meshes (shared geometry, shared materials; this device's values), recorded for the far model
  _static(dev, v, part, parent) {
    const kg = this._kg(dev.kv)[part];
    if (!kg) return;
    for (const mat in kg) {
      const material = mat === 'glow' ? this.S.m.glow : this.S.m[mat];
      if (!material) continue;
      const m = this._mesh(kg[mat], material, mat === 'glow' ? v.gdv : dev.u, parent);
      if (mat === 'glow') m.renderOrder = 10;
      v.statics.push({ mesh: m, part, mat });
    }
  }
  // a group of living parts shown only near (L0): hidden with the device's far model
  // a living part (moved by the frame, so not in the static far model) drawn with a coarser shape in the far tier
  _farGeo(v, mesh, farGeo) { (v.farSwap || (v.farSwap = [])).push(mesh, mesh.geometry, farGeo); }
  _nearGroup(v, parent) {
    const g = new THREE.Group();
    g.name = 'near';
    parent.add(g);
    v.nears.push(g);
    return g;
  }
  // a membrane the Looks reach (its translucency and vein colour; its own values kept); animA: the kind sets uAlpha itself
  // (times dv.aK)
  _memb(v, dv, animA = false) {
    dv.a0 = dv.uAlpha; dv.aK = 1; dv.animA = animA;
    if (dv.uVeinC && dv.uVeinC.isColor) dv.v0 = dv.uVeinC.clone();
    v.membs.push(dv);
    return dv;
  }

  _mesh(geo, mat, dv, parent) {
    const m = new THREE.Mesh(geo, mat);
    m.userData.dv = dv;
    m.onBeforeRender = APPLY;
    if (parent) parent.add(m);
    return m;
  }

  // instances of a shared shape (their matrices set per frame; colour per instance when asked)
  _inst(geo, mat, dv, n, parent, colors = false) {
    const m = new THREE.InstancedMesh(geo, mat, n);
    m.userData.dv = dv;
    m.onBeforeRender = APPLY;
    m.frustumCulled = false;
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    if (colors) { m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3).fill(1), 3); m.instanceColor.setUsage(THREE.DynamicDrawUsage); }
    if (this._own) this._own.push(m);
    if (parent) parent.add(m);
    return m;
  }

  // n flex tubes in one mesh (CLIENT 1.4: biomech.flexTubes, rewritten in place - nothing made after this): cords, hoses,
  // threads, the halo's arms; and n camera-facing ribbons (biomech.ribbonStrips): sparks, bolts, arcs
  _flex(n, seg, radial, mat, dv, parent) {
    const fl = new Flex(flexTubes(n, seg, radial));
    const m = this._mesh(fl.geometry, mat, dv, parent);
    m.frustumCulled = false;
    fl.mesh = m;
    if (this._own) this._own.push(fl.geometry);
    return fl;
  }
  _ribbons(n, seg, mat, dv, parent) {
    const rb = ribbonStrips(n, seg);
    const m = this._mesh(rb.geometry, mat, dv, parent);
    m.frustumCulled = false;
    rb.mesh = m;
    if (this._own) this._own.push(rb.geometry);
    return rb;
  }

  // soft points of light (their own small geometry: positions per frame)
  _points(n, dv, parent, seed) {
    const geo = new THREE.BufferGeometry();
    const pos = new Float32Array(n * 3), col = new Float32Array(n * 3).fill(1), size = new Float32Array(n);
    const r = seeded(seed + 101);
    const meta = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) { size[i] = 0.5 + r() * 1.0; meta[i * 4] = r() * TAU; meta[i * 4 + 1] = Math.sqrt(r()); meta[i * 4 + 2] = r() * 2 - 1; meta[i * 4 + 3] = r(); }
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3).setUsage(THREE.DynamicDrawUsage));
    geo.setAttribute('size', new THREE.BufferAttribute(size, 1));
    const p = new THREE.Points(geo, this.S.m.pts);
    p.userData.dv = dv;
    p.userData.meta = meta;
    p.onBeforeRender = APPLY;
    p.frustumCulled = false;
    p.renderOrder = 12;
    if (this._own) this._own.push(p);
    parent.add(p);
    return p;
  }

  // the cloud's points: a slowly turning swirl, denser and quicker while it reads
  _stepCloud(p, f, R, Hh, sm) {
    const t = f.t, on = sm.on, pos = p.geometry.attributes.position, col = p.geometry.attributes.color, meta = p.userData.meta, n = pos.count;
    for (let i = 0; i < n; i++) {
      const a = meta[i * 4] + t * (0.12 + 0.3 * meta[i * 4 + 3]) * (0.4 + 0.6 * on);
      const r = R * meta[i * 4 + 1] * (0.85 + 0.15 * Math.sin(t * 0.5 + i));
      pos.setXYZ(i, Math.cos(a) * r, meta[i * 4 + 2] * Hh * (0.6 + 0.4 * on) + 0.03 * Math.sin(t * 0.8 + i * 1.3), Math.sin(a) * r);
      const k = 0.55 + 0.45 * Math.sin(t * 0.7 + meta[i * 4 + 3] * TAU);   // a slow twinkle (0.1 Hz)
      col.setXYZ(i, k, k, k);
    }
    pos.needsUpdate = col.needsUpdate = true;
  }

  _freeVis(dev) {
    const v = dev.vis;
    if (!v) return;
    if (dev.bat) dev.bat.remove(dev);
    if (this.standins && this.standins.hide) { try { this.standins.hide(this, dev); } catch (err) { this._fail('standins', err); } }
    dev.vis = null;
    dev.vg = dev.va = dev.vgd = dev.vem = dev.vemd = null;
    this.group.remove(v.grp);
    this.group.remove(v.att);
    // (shared geometries and materials stay; what is this device's own goes)
    for (const o of v.own) { if (o.isInstancedMesh) o.dispose(); else if (o.isPoints) o.geometry.dispose(); else if (o.isBufferGeometry) o.dispose(); }
  }

  // what a device draws now (for the tests and the gallery): its own draws and triangles (visible meshes under its group
  // and attachments) and, batched, the batch it shares
  _drawStats(dev) {
    const v = dev.vis, out = { draws: 0, tris: 0, batched: !!dev.bat, batchTris: 0 };
    if (!v) return out;
    const walk = (o) => {
      if (!o.visible) return;
      if ((o.isMesh || o.isPoints) && o.geometry) {
        const geo = o.geometry, n = geo.index ? geo.index.count : (geo.attributes.position ? geo.attributes.position.count : 0);
        const inst = o.isInstancedMesh ? o.count : 1;
        const range = geo.drawRange && Number.isFinite(geo.drawRange.count) ? Math.min(n, geo.drawRange.count) : n;
        if (inst > 0 && range > 0) { out.draws++; if (o.isMesh) out.tris += range / 3 * inst; }
      }
      for (let i = 0; i < o.children.length; i++) walk(o.children[i]);
    };
    walk(v.grp); walk(v.att);
    if (dev.bat) for (const m of dev.bat.meshes) out.batchTris += (m.geometry.index ? m.geometry.index.count : m.geometry.attributes.position.count) / 3;
    out.tris = Math.round(out.tris); out.batchTris = Math.round(out.batchTris);
    return out;
  }

  // ---------------------------------------------------------------------------------------------- helpers for the kinds
  // (the components written one by one: these are inlined into the kinds' frames, where a call to three's set with the
  // numbers worked out would box each of them)
  _toWorld(dev, p) {
    const x = p.x, z = p.z;
    p.x = dev.ox + x * dev.cos + z * dev.sin; p.y = dev.oy + p.y; p.z = dev.oz - x * dev.sin + z * dev.cos;
    return p;
  }
  _toWorldDir(dev, p) { const x = p.x, z = p.z; p.x = x * dev.cos + z * dev.sin; p.z = -x * dev.sin + z * dev.cos; return p; }
  _toLocal(dev, w, out) {
    const x = w.x - dev.ox, z = w.z - dev.oz, y = w.y - dev.oy;
    out.x = x * dev.cos - z * dev.sin; out.y = y; out.z = x * dev.sin + z * dev.cos;
    return out;
  }
  // a person's model ready to read joints from (its world matrices brought up to date this frame), or null
  _model(e) {
    const m = e && e.model;
    if (!m || !m.j || !m.B || !m.j.head) return null;
    if (e._hdevF !== this.frameN) { e._hdevF = this.frameN; if (e.obj) e.obj.updateMatrixWorld(true); }
    if (!m.s) m.s = (m.dims && m.dims.s) || 0.056;
    return m;
  }
  // metres per skin pixel of her head (a true form's smaller head: its joint's own scale)
  _headScale(m) { const k = m.j.head.scale && Number.isFinite(m.j.head.scale.x) ? m.j.head.scale.x : 1; return m.s * (k > 0 ? k : 1); }
  // the light the device throws on its occupant (only ever raised: the world's own light is the floor)
  _raise(m, L) { if (m && L > m.lightF) this._raiseAt(m, L); }
  _raiseAt(m, L) { if (m.setLight) m.setLight(Math.min(1.1, L), m.torchF || 0); }
  // an object's world rotation from its world matrix (its basis normalised: these groups are scaled evenly), into `out` -
  // the matrix as it stands (a person's is brought up to date by _model each frame; a device's by the last render): no
  // decompose, no parents walked again, nothing boxed
  _worldQuat(obj, out) {
    const e = obj.matrixWorld.elements, m = this._rm.elements;
    const ix = 1 / (Math.sqrt(e[0] * e[0] + e[1] * e[1] + e[2] * e[2]) || 1), iy = 1 / (Math.sqrt(e[4] * e[4] + e[5] * e[5] + e[6] * e[6]) || 1);
    const iz = 1 / (Math.sqrt(e[8] * e[8] + e[9] * e[9] + e[10] * e[10]) || 1);
    m[0] = e[0] * ix; m[1] = e[1] * ix; m[2] = e[2] * ix;
    m[4] = e[4] * iy; m[5] = e[5] * iy; m[6] = e[6] * iy;
    m[8] = e[8] * iz; m[9] = e[9] * iz; m[10] = e[10] * iz;
    return out.setFromRotationMatrix(this._rm);
  }
  // a quad turned to the camera inside its group (a billboard: its Euler angles are never read, so not kept in step)
  _face(mesh, parentGrp, cam) {
    const q = this._hq;
    this._worldQuat(parentGrp, q).invert();
    const mq = mesh.quaternion;
    if (mq._onChangeCallback !== NOOP) mq._onChange(NOOP);
    mq.copy(q).multiply(cam.quaternion);
  }
  // a unit cylinder (or box) set between two points (the helpers keep their own scratch: callers pass this._v freely)
  // (a tiny wrapper that keeps the radius in a field, and the work written out in plain arithmetic: nothing boxed, nothing
  // made - the turn taking +y onto b - a as three's setFromUnitVectors, the matrix as its compose)
  _spanM(M, a, b, r) { this._sr = r; return this._spanAt(M, a, b); }
  _spanK(M, a, b, ro) { this._sr = ro.r; return this._spanAt(M, a, b); }
  _spanAt(M, a, b) {
    const r = this._sr;
    let dx = b.x - a.x, dy = b.y - a.y, dz = b.z - a.z;
    let len = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (len < 1e-4) len = 1e-4;
    dx /= len; dy /= len; dz /= len;
    let qx = dz, qz = -dx, qw = dy + 1;                                  // (y is 0: the turn is about an axis in the floor)
    if (qw < 1e-12) { qx = 0; qz = 1; qw = 0; }
    const ql = Math.sqrt(qx * qx + qz * qz + qw * qw);
    if (ql > 0) { qx /= ql; qz /= ql; qw /= ql; } else { qw = 1; }
    const x2 = qx + qx, z2 = qz + qz, xx = qx * x2, xz = qx * z2, zz = qz * z2, wx = qw * x2, wz = qw * z2;
    const te = M.elements;
    te[0] = (1 - zz) * r; te[1] = wz * r; te[2] = xz * r; te[3] = 0;
    te[4] = -wz * len; te[5] = (1 - (xx + zz)) * len; te[6] = wx * len; te[7] = 0;
    te[8] = xz * r; te[9] = -wx * r; te[10] = (1 - xx) * r; te[11] = 0;
    te[12] = (a.x + b.x) * 0.5; te[13] = (a.y + b.y) * 0.5; te[14] = (a.z + b.z) * 0.5; te[15] = 1;
    return M;
  }
  // (a mesh laid by spans keeps its matrix as given: its position, rotation and scale are not used)
  _span(mesh, a, b, r) {
    if (mesh.matrixAutoUpdate) mesh.matrixAutoUpdate = false;
    this._spanM(mesh.matrix, a, b, r);
    mesh.matrixWorldNeedsUpdate = true;
  }
  // two bones from a base to a tip, bending toward `pole`: the joint between them
  _ik(base, tip, l1, l2, pole, out) {
    let dx = tip.x - base.x, dy = tip.y - base.y, dz = tip.z - base.z;
    let L = Math.sqrt(dx * dx + dy * dy + dz * dz);
    if (L < 1e-4) return out.copy(base);
    dx /= L; dy /= L; dz /= L;
    L = Math.min(L, (l1 + l2) * 0.999);
    const a = (l1 * l1 - l2 * l2 + L * L) / (2 * L), hh = Math.sqrt(Math.max(0, l1 * l1 - a * a));
    const pd = pole.x * dx + pole.y * dy + pole.z * dz;
    let px = pole.x - dx * pd, py = pole.y - dy * pd, pz = pole.z - dz * pd;
    if (px * px + py * py + pz * pz < 1e-6) { px = -dx * dy; py = 1 - dy * dy; pz = -dz * dy; }
    const ip = 1 / (Math.sqrt(px * px + py * py + pz * pz) || 1);
    const bx = base.x, by = base.y, bz = base.z;
    out.x = bx + dx * a + px * ip * hh; out.y = by + dy * a + py * ip * hh; out.z = bz + dz * a + pz * ip * hh;
    return out;
  }

  // wrists and ankles (world) from the joints, the cuffs' radii (as display.js measures them)
  _cuffPoints(m, v) {
    const B = m.B, j = m.j, s = m.s;
    const pts = v.pts || (v.pts = CUFFS.map(() => ({ pos: new THREE.Vector3(), quat: new THREE.Quaternion(), r: 0.05 })));
    const ra = (Math.max(B.armW, B.armD) / 2 + 0.45) * s, rl = (Math.max(B.shinW, B.shinD) / 2 + 0.45) * s;
    for (let i = 0; i < 4; i++) {
      const c = pts[i], joint = j[CUFFS[i]], arm = i < 2, p = c.pos;
      p.x = 0; p.y = arm ? -B.lowerArm + 1.6 : -B.shinLen + 1.5; p.z = 0;
      joint.localToWorld(p);
      this._worldQuat(joint, c.quat);
      c.r = arm ? ra : rl;
    }
    return pts;
  }
  // the floor under a hanging device: the top of the first solid block below it (else `max` blocks down)
  _floorBelow(dev, from, max) {
    const w = this.game.world, T = this.game.reg && this.game.reg.blocks;
    const [x, y, z] = dev.pos;
    for (let k = from; k <= max; k++) {
      const id = w ? w.get(x, y - k, z) : -1;
      if (id > 0 && T && T[id] && T[id].solid) return -k + 1;
    }
    return -max;
  }

  // ---------------------------------------------------------------------------------------------- belts and gullets
  _setBelts(cx, cz, list) {
    const k = cx + ',' + cz;
    let bc = this.beltChunks.get(k);
    if (!list.length) { if (bc) { this._freeBelts(bc); this.beltChunks.delete(k); } return; }
    if (!bc) { bc = { key: k, cx, cz, list: [], vis: null, scroll: Math.random(), speed: 0, light: [0.5, 0.5], mid: [0, 0, 0], dirty: true }; this.beltChunks.set(k, bc); }
    bc.list = list;
    bc.dirty = true;
    let sx = 0, sy = 0, sz = 0;
    for (const b of list) { sx += b[0]; sy += b[1]; sz += b[2]; }
    bc.mid = [sx / list.length + 0.5, sy / list.length + 1, sz / list.length + 0.5];
  }

  // an edit to a belt: the chunk's belts read again from its blocks
  _beltsDirty(cx, cz) {
    const w = this.game.world, c = w && w.chunk && w.chunk(cx, cz);
    if (!c || !c.ids) return;
    const list = [], ids = c.ids, id = this.beltId;
    for (let i = 0; i < ids.length; i++) {
      if (ids[i] !== id) continue;
      const y = i % H, col = (i - y) / H;
      list.push([cx * 16 + (col >> 4), y, cz * 16 + (col & 15), c.meta[i] & 3]);
    }
    this._setBelts(cx, cz, list);
  }

  _updateBelts(f, cam) { this.beltChunks.forEach(this._beltEach); }

  _updateBeltChunk(bc, f, cam) {
    const cutY = this._cutY;
    const dist = Math.hypot(bc.mid[0] - cam.position.x, bc.mid[1] - cam.position.y, bc.mid[2] - cam.position.z);
    if (dist > 92) { if (bc.vis) this._freeBelts(bc); return; }
    if (!bc.vis || bc.dirty) this._buildBelts(bc);
    const v = bc.vis;
    v.mesh.visible = dist <= 84 && bc.mid[1] - 1 < cutY + 0.5;
    if (!v.mesh.visible) return;
    // the tread runs at the items' pace (1.5 blocks/s) while the hive has power: slowing, then stopping, as it fails
    const pw = this.powerNear(bc.mid[0], bc.mid[1], bc.mid[2]);
    bc.speed += (1.5 * cl((pw - 0.1) / 0.3, 0, 1) - bc.speed) * (1 - Math.exp(-f.dt * 1.5));
    bc.scroll = (bc.scroll + bc.speed * f.dt) % 1000;
    v.dv.uScroll = bc.scroll;
    v.dv.uLL.set(bc.light[0], bc.light[1], pw);
    v.dv.uGlowI = (v.dv.uGlowI + cl((0.35 * cl(0.25 + 0.75 * pw, 0, 1)) - v.dv.uGlowI, -0.05, 0.05));
  }

  _buildBelts(bc) {
    if (bc.vis) this._freeBelts(bc);
    bc.dirty = false;
    const n = bc.list.length;
    const dv = { uLL: new THREE.Vector3(0.5, 0.5, 1), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0.3, uScroll: bc.scroll };
    const mesh = new THREE.InstancedMesh(this.S.g.tread, this.S.m.tread, n);
    mesh.userData.dv = dv;
    mesh.onBeforeRender = APPLY;
    mesh.frustumCulled = false;
    const M = this._m, q = this._q, s = this._v[5].set(1, 1, 1);
    bc.list.forEach(([x, y, z, d], i) => {
      // the plane's v runs the way the belt carries (meta & 3: N, E, S, W)
      const [dx, dz] = DIRS[d];
      q.setFromAxisAngle(UP, Math.atan2(-dx, -dz));
      mesh.setMatrixAt(i, M.compose(this._v[0].set(x + 0.5, y + 1.004, z + 0.5), q, s));
    });
    mesh.instanceMatrix.needsUpdate = true;
    mesh.renderOrder = 1;
    this.group.add(mesh);
    bc.vis = { mesh, dv };
    this._lightAt(bc.mid[0], bc.mid[1], bc.mid[2], bc.light);
  }

  _freeBelts(bc) {
    if (!bc.vis) return;
    this.group.remove(bc.vis.mesh);
    bc.vis.mesh.dispose();
    bc.vis = null;
  }

  // an intake: shut and still but for what comes in. A thing riding toward it opens it as it draws near (gu.item); the
  // server takes the thing at the rim (hollow_gulp: _gulletGulp), and from there its own mesh goes on: into the middle, down
  // through the open blades, gone below the floor; then it shuts. Each blade turns on its pin, a third of a second to open,
  // half of one to shut; nothing here glows, breathes or changes its size
  _updateGullet(gu, f, cam) {
    const [x, y, z] = gu.pos;
    const dist = Math.hypot(x + 0.5 - cam.position.x, y + 1 - cam.position.y, z + 0.5 - cam.position.z);
    if (dist > 80) { gu.far += f.dt; if (gu.far > 3 && gu.vis) this._freeGullet(gu); return; }
    gu.far = 0;
    if (!gu.vis) {
      if (dist > 64 || !this.game.world || this.game.world.get(x, y, z) !== this.gulletId) return;
      const g = new THREE.Group();
      g.position.set(x + 0.5, y + 1, z + 0.5);
      const light = this._lightAt(x, y + 1, z, [0, 0]);
      const dv = { uLL: new THREE.Vector3(light[0], light[1], this.powerNear(x, y, z)), uGlowC: hexCol(HIVE_GLOW), uGlowI: 0 };
      const far = dist > 24, collar = this._mesh(far ? this.S.g.intakeFar : this.S.g.intake, this.S.m.bone, dv, g);
      const blades = new THREE.InstancedMesh(far ? this.S.g.intakeBladeFar : this.S.g.intakeBlade, this.S.m.chitin, INTAKE.n);
      blades.userData.dv = dv; blades.onBeforeRender = APPLY; blades.frustumCulled = false;
      g.add(blades);
      this.group.add(g);
      gu.open = 0;
      intakeSet(blades, 0, this._m);
      gu.vis = { grp: g, collar, blades, dv, light, far };
    }
    const v = gu.vis, adm = this.game.admin;
    v.grp.visible = dist <= 72 && !(adm && adm.cutAt && y >= adm.cutAt() + 0.5);
    if (v.far ? dist < 22 : dist > 26) { v.far = !v.far; v.collar.geometry = v.far ? this.S.g.intakeFar : this.S.g.intake; v.blades.geometry = v.far ? this.S.g.intakeBladeFar : this.S.g.intakeBlade; }
    if (dist < 40) {
      // the nearest thing on its way here (one that lies still beside it opens nothing: only what moves carries its speed)
      let it = null, bd = 1.35;
      for (let i = 0; i < this._nItems; i++) {
        const e = this._items[i], p = e.pos, u = e.last.v;
        if (!Array.isArray(p) || !Array.isArray(u) || Math.abs(p[1] - y - 1) > 1.3) continue;
        const dx = x + 0.5 - p[0], dz = z + 0.5 - p[2], d = Math.hypot(dx, dz);
        if (d < bd && u[0] * dx + u[2] * dz > 0.05) { bd = d; it = e; }
      }
      if (it) { gu.item = it; gu.hold = 0.5; }
    }
    if (gu.fall) this._gulletFall(gu, f.dt);
    if (gu.fall) gu.hold = 0.25;
    gu.hold = Math.max(0, gu.hold - f.dt);
    if (gu.hold <= 0) gu.item = null;
    const o = cl(gu.open + (gu.hold > 0 ? f.dt / 0.33 : -f.dt / 0.5), 0, 1);
    if (o !== gu.open) { gu.open = o; intakeSet(v.blades, o * o * (3 - 2 * o), this._m); }
  }
  // hollow_gulp: the server has taken what rode onto the intake here (or within a cell of it) - the thing's own mesh is
  // borrowed (its shapes are shared, not copied) to be drawn on from where it is once the entity is gone
  _gulletGulp(p) {
    let gu = null, bd = 1.6;
    this.gullets.forEach((q) => { const d = Math.hypot(q.pos[0] + 0.5 - p[0], q.pos[2] + 0.5 - p[2]); if (q.vis && d < bd && Math.abs(q.pos[1] + 1 - p[1]) < 1.6) { bd = d; gu = q; } });
    if (!gu) return;
    gu.hold = Math.max(gu.hold, 0.5);
    const e = gu.item, m = e && e.obj && e.model && e.model.group;
    if (!m || gu.fall) return;
    const o = new THREE.Group();
    const ud = m.userData;                              // (a weapon's or a round's whole model record hangs there: not copied)
    m.userData = {};
    try { o.add(m.clone()); } finally { m.userData = ud; }
    o.visible = false;
    o.position.copy(e.obj.position); o.quaternion.copy(e.obj.quaternion);
    this.group.add(o);
    // (own: shapes of its own, let go of with it; weapons, rounds and an android's parts share theirs with every other)
    gu.fall = { o, e, own: !ud.free && !e.model.lie, t: 0, vy: 0, on: false };
  }
  _gulletFall(gu, dt) {
    const F = gu.fall, E = this.game.entities, p = F.o.position, cx = gu.pos[0] + 0.5, cy = gu.pos[1] + 1, cz = gu.pos[2] + 0.5;
    F.t += dt;
    if (!F.on) {
      // the entity still stands (the snapshot without it is a tenth of a second behind the effect): follow it, unseen
      if (E && E.map && E.map.get(F.e.id) === F.e && F.t < 0.6) { p.copy(F.e.obj.position); F.o.quaternion.copy(F.e.obj.quaternion); return; }
      if (F.t >= 0.6) { this._gulletDrop(gu); return; }
      F.on = true; F.o.visible = true;
    }
    // over the rim at the belt's pace, then down
    const dx = cx - p.x, dz = cz - p.z, d = Math.hypot(dx, dz), go = Math.min(d, 1.5 * dt);
    if (d > 1e-4) { p.x += dx / d * go; p.z += dz / d * go; }
    if (d < 0.14) F.vy -= 9.8 * dt;
    p.y += F.vy * dt;
    F.o.rotation.y += 1.5 * dt;
    if (p.y < cy - 0.45 || F.t > 2.5) this._gulletDrop(gu);
  }
  _gulletDrop(gu) {
    const F = gu.fall;
    gu.fall = null;
    if (!F) return;
    this.group.remove(F.o);
    if (F.own) F.o.traverse((q) => { if (q.geometry) q.geometry.dispose(); });      // (the item's own shapes, drawn a moment past it: let go of again)
  }
  _removeGullet(key) { const gu = this.gullets.get(key); if (!gu) return; this.gullets.delete(key); this._freeGullet(gu); }
  _freeGullet(gu) { this._gulletDrop(gu); if (!gu.vis) return; this.group.remove(gu.vis.grp); gu.vis.blades.dispose(); gu.vis = null; gu.open = 0; }

  // ---------------------------------------------------------------------------------------------- lamps (CLIENT 2.5)
  // the six nearest lamps (kinds with `lamp(D, dev, out)`: the Vigils) within 40 m light every device surface (uLamps):
  // chosen every quarter second, each written every frame through stepLamp (at most 0.2 a frame; a slot fades out before
  // it moves); none near: the slots fade to dark
  _lamps(f, cam) {
    const U = this.U, sel = this._lampDev;
    this._lampT -= f.dt0;
    if (this._lampT <= 0) {
      this._lampT = 0.25;
      for (let i = 0; i < LAMPS; i++) sel[i] = null;
      const L = this._list;
      for (let i = 0; i < L.length; i++) {
        const d = L[i];
        if (typeof d.K.lamp !== 'function' || !d.vis || !d.see || d.dist > LAMP_R) continue;
        // (insertion into the six nearest, in place)
        let j = LAMPS - 1;
        if (sel[j] && sel[j].dist <= d.dist) continue;
        while (j > 0 && (!sel[j - 1] || sel[j - 1].dist > d.dist)) { sel[j] = sel[j - 1]; j--; }
        sel[j] = d;
      }
    }
    const o = this._lampOut;
    for (let i = 0; i < LAMPS; i++) {
      const d = sel[i];
      if (d && d.vis) {
        o.want = 0; o.col = null;
        try { d.K.lamp(this, d, o); } catch (err) { this._fail('lamp ' + d.kind, err); o.want = 0; }
        if ((d.gBroken || d.gDorm) && o.want > DARK) o.want = DARK;
        this._lampStep(i, d.key, o);
      } else stepLamp(U, i, null, 0, 0, 0, 0, null);
    }
  }
  // bmat.stepLamp for a lit lamp, step for step, its place and strength read from the kind's out object (six a frame: a
  // number handed to a call that is not inlined would be a new heap number each)
  _lampStep(i, id, o) {
    const U = this.U, L = U.uLamps, v = L.value[i];
    if (!v || !v.isVector4) return;
    if (!Number.isFinite(v.w) || !Number.isFinite(v.x) || !Number.isFinite(v.y) || !Number.isFinite(v.z)) { v.x = 0; v.y = -1e4; v.z = 0; v.w = 0; }
    const ok = Number.isFinite(o.x) && Number.isFinite(o.y) && Number.isFinite(o.z);
    const key = ok ? id : null;
    if (L.ids[i] !== key) {
      if (v.w > 0) { v.w = v.w > 0.2 ? v.w - 0.2 : 0; return; }
      L.ids[i] = key;
    }
    if (key === null) { v.w = v.w > 0.2 ? v.w - 0.2 : v.w < -0.2 ? v.w + 0.2 : 0; return; }
    v.x = o.x; v.y = o.y; v.z = o.z;
    const want = cl(fin(o.want, 0), 0, 1), dw = want - v.w;
    v.w += dw > 0.2 ? 0.2 : dw < -0.2 ? -0.2 : dw;
    const c = U.uLampC && U.uLampC.value ? U.uLampC.value[i] : null, col = o.col;
    if (c && col && col.isColor && Number.isFinite(col.r) && Number.isFinite(col.g) && Number.isFinite(col.b)) c.copy(col);
  }

  // ---------------------------------------------------------------------------------------------- sound
  // The nearest three sounding devices within their radius (a kind's sound.r, else 18 m), quietly, and up to two landmarks
  // (kinds whose sound is a landmark: heard farther); the organ's chord (one voice per singer, a beautiful, wrong chord that
  // wobbles as it breaks), a gland's slow wet pulse, the wheel's bone ratchet, a cocoon's creak. Chosen every quarter
  // second in fixed arrays (nothing made); a device that drops out is stopped and its nodes let go.
  _sounds(f, cam) {
    const au = this.game.audio, L = this._list;
    if (!this._loudA) { this._loudA = new Array(SOUNDS + LANDMARKS).fill(null); this._prevA = new Array(SOUNDS + LANDMARKS).fill(null); this._nearA = new Array(SOUNDS).fill(null);
      this._nearD = new Array(SOUNDS).fill(0); this._lmA = new Array(LANDMARKS).fill(null); this._lmD = new Array(LANDMARKS).fill(0); this._loudN = 0; }
    const loud = this._loudA, prev = this._prevA;
    if (!au || !au.ctx || !au.master) {
      for (let i = 0; i < this._loudN; i++) { this._stopSound(loud[i]); loud[i] = null; }
      this._loudN = 0;
      return;
    }
    this._sndT -= f.dt;
    if (this._sndT <= 0) {
      this._sndT = 0.25;
      const pn = this._loudN;
      for (let i = 0; i < pn; i++) prev[i] = loud[i];
      const near = this._nearA, nd = this._nearD, lm = this._lmA, ld = this._lmD;
      let nn = 0, nl = 0;
      for (let i = 0; i < L.length; i++) {
        const d = L[i];
        if (!d.vis || !d.see || !d.K._snd) continue;
        const so = d.K.sound, r = so && Number.isFinite(so.r) ? so.r : SOUND_R;
        if (!(d.dist < r)) continue;
        const isL = !!(so && so.landmark), A = isL ? lm : near, AD = isL ? ld : nd, cap = isL ? LANDMARKS : SOUNDS, n = isL ? nl : nn;
        if (n === cap && AD[cap - 1] <= d.dist) continue;
        let j = n < cap ? n : cap - 1;
        while (j > 0 && AD[j - 1] > d.dist) { A[j] = A[j - 1]; AD[j] = AD[j - 1]; j--; }
        A[j] = d; AD[j] = d.dist;
        if (n < cap) { if (isL) nl++; else nn++; }
      }
      let w = 0;
      for (let i = 0; i < nn; i++) loud[w++] = near[i];
      for (let i = 0; i < nl; i++) loud[w++] = lm[i];
      for (let i = w; i < loud.length; i++) loud[i] = null;
      this._loudN = w;
      for (let i = 0; i < pn; i++) {
        const d = prev[i];
        let kept = false;
        for (let k = 0; k < w; k++) if (loud[k] === d) { kept = true; break; }
        if (!kept && d) this._stopSound(d);
        prev[i] = null;
      }
    }
    const vol = au.vol && Number.isFinite(au.vol.effects) ? au.vol.effects : 0.8;
    for (let i = 0; i < this._loudN; i++) {
      const d = loud[i];
      if (!d || !d.vis || this.devs.get(d.key) !== d) continue;
      const so = d.K.sound, r = so && Number.isFinite(so.r) ? so.r : SOUND_R;
      const k = d.gBroken || d.gDorm ? 0 : cl(1 - d.dist / r, 0, 1) * vol * (0.3 + 0.7 * d.pw) * d.look.humK;     // (what stands still is silent)
      d.K._snd(this, d, au, k, f);
    }
  }
  // the devices sounding now (the tests read it)
  get _loud() { return (this._loudA || NONE).slice(0, this._loudN || 0); }

  _stopSound(dev) {
    const s = dev.snd;
    dev.snd = null;
    if (!s || !s.nodes) return;
    const au = this.game.audio, t = au && au.ctx ? au.ctx.currentTime : 0;
    try { if (s.gain) s.gain.gain.setTargetAtTime(0, t, 0.15); } catch (e) { /* closed */ }
    const nodes = s.nodes;
    setTimeout(() => {
      for (const n of nodes) { try { if (n.stop) n.stop(); } catch (e) { /* stopped */ } }
      for (const n of nodes) { try { n.disconnect(); } catch (e) { /* gone */ } }
    }, 700);
  }

  // ---------------------------------------------------------------------------------------------- the end
  _fail(where, err) {
    const key = where + ' ' + (err && err.message);
    const n = (this._errs.get(key) || 0) + 1;
    this._errs.set(key, n);
    if (n === 1 && this._errs.size <= 40) console.error('hollow devices: ' + where + ' failed', err);
  }

  dispose() {
    if (this.disposed) return;
    this.disposed = true;
    try { this._bareBlocks(true); } catch (e) { /* the world gone with it */ }
    try { if (this._offChunk) this._offChunk(); } catch (e) { /* gone */ }
    const w = this.game.world;
    if (w && w.listeners) { const i = w.listeners.indexOf(this._onBlock); if (i >= 0) w.listeners.splice(i, 1); }
    for (const dev of this.devs.values()) { this._freeVis(dev); this._stopSound(dev); }
    this.devs.clear();
    this._list.length = 0;
    for (let i = 0; i < this._batchList.length; i++) this._batchList[i].dispose();
    this._batches.clear(); this._batchList.length = 0;
    if (this.imp) this.imp.dispose();
    this._dropWarm();
    for (const bc of this.beltChunks.values()) this._freeBelts(bc);
    this.beltChunks.clear();
    for (const gu of this.gullets.values()) this._freeGullet(gu);
    this.gullets.clear();
    if (this.group.parent) this.group.parent.remove(this.group);
    for (const set of [this._kgeo, this._kgeoFar]) for (const kind in set) for (const p in set[kind]) for (const m in set[kind][p]) set[kind][p][m].dispose();
    this._kgeo = {}; this._kgeoFar = {};
    for (const k in this.S.g) this.S.g[k].dispose();
    for (const k in this.S.m) this.S.m[k].dispose();
    for (const k in this.S.tex) if (this.S.tex[k]) this.S.tex[k].dispose();
  }
}
