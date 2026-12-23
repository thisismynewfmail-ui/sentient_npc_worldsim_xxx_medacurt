"""The Hollow's crowd in the browser (web/js/hollow/standins.js, the hub's kicks, extras and carried frames in index.js,
and entities.js's side of it), run in Node.js on the browser's own code (CLIENT 11.1 #9, #10; plan WP-19):

  * tile looks: parseLook over 2000 fuzzed strings never throws - anything malformed is the default look (seeded by its
    slot), every well-formed string parses with its ranges clamped, a look is made once per string (a 512-entry cache),
    and a look written back is the same string; lookOfApp gives, for women made by the server's own generator and dressed
    from the clothes registry, exactly the string the reference derivation below gives (CLIENT 4.1's table, the server's
    G-1 contract);
  * the garment rule: for every look - fuzzed, and every look whose top or bottom is her very skin tone or near it - the
    torso, waist and hips boxes are never skin and never read as skin, in the table and in the crowd's own buffers; a
    figure's colours never change with what a device does to her (a fever, a drain);
  * one source per slot (#9): with the real entities.js and the hub, a slot is drawn by exactly one figure, every frame,
    as a woman enters the snapshot before her look has come (the crowd from her live hold), when her model is built (her
    model shows only once posed, the crowd keeps her until then), as the camera crosses her kind's crowd radius both ways
    (4 m of hysteresis), when she leaves the snapshot (the tile's stand-in) and when the slot empties (nothing); a hidden
    deck's device and an unbuilt device pose no stand-ins;
  * carried holds (#10): a live woman on a carried kind is placed at its slot frame (1 mm), her yaw too, while it moves;
    back at her snapshot's place when the device is not built; the kind's stand-ins ride its slot frames as well;
  * kicks and extras: a device's per-slot extras reach her composed hold (the snapshot's own fields win), a kick lasts
    KICK_S seconds with its age, the fasciculation is refused (audit E3), kickAt reaches the live and the stand-ins, the
    arc's fx kicks the occupants of its device, a capsule kicks its passenger 'launch' as it leaves and 'dock' as it
    arrives (a reroute moves the arrival);
  * a captive the crowd draws keeps her speech bubble every frame it is wanted (no flicker with her model's updates);
  * nothing is made per frame: once warm, 600 frames of 120 posing stand-ins of ten kinds make no THREE object and no typed
    array, and the JS heap grows by at most 96 bytes a frame for all of them (well within CLIENT 0.4's 256 for the whole
    device frame), driven either way; every figure is one InstancedMesh (one draw), at most 256 figures (more slots are
    refused, never thrown);
  * stand-ins' moods: deterministic, a new choice only every 40-90 s, staggered, the tables' mix honoured, night moods;
  * seats: the 14 v1 kinds' stand-in seats from their tile-less fallback agree with where the server seats them (I-6: 0.02 m,
    0.02 rad) for every facing and slot - its body_at, and for the dynamo the walker cells of real v1 blueprints (hive_gen
    through Devices.make, every size and rotation); tile.g.sc and a kind's seats win; the loom's and dynamo's stand-ins wear
    a crown;
  * every v1 stand-in kind poses in every mode without a non-finite joint, standing ones about as tall as their look;
  * the hub keeps a tile's looks and seat frames (lk, g) from chunk payloads and device states, newest first.

    python tests/test_hollow_standins.py
"""
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


COUNTED_THREE = r"""
import * as T from '%s';
export * from '%s';
export const COUNT = { n: 0 };
const wrap = (Base) => class extends Base { constructor(...a) { super(...a); COUNT.n++; } };
export const Vector2 = wrap(T.Vector2), Vector3 = wrap(T.Vector3), Vector4 = wrap(T.Vector4), Matrix3 = wrap(T.Matrix3), Matrix4 = wrap(T.Matrix4);
export const Quaternion = wrap(T.Quaternion), Euler = wrap(T.Euler), Color = wrap(T.Color), Box3 = wrap(T.Box3), Sphere = wrap(T.Sphere);
export const Object3D = wrap(T.Object3D), Group = wrap(T.Group), Mesh = wrap(T.Mesh), InstancedMesh = wrap(T.InstancedMesh), Points = wrap(T.Points);
export const BufferGeometry = wrap(T.BufferGeometry), BufferAttribute = wrap(T.BufferAttribute), Float32BufferAttribute = wrap(T.Float32BufferAttribute);
export const InstancedBufferAttribute = wrap(T.InstancedBufferAttribute), ShaderMaterial = wrap(T.ShaderMaterial), CatmullRomCurve3 = wrap(T.CatmullRomCurve3);
"""

# a stand-in for the 3D people (entities.js only): a group, a clock, the holds it was posed and placed in
MODELS_STUB = r"""
import * as THREE from 'three';
export function makeItemMesh() { return new THREE.Group(); }
class Stub { constructor(s) { this.group = new THREE.Group(); this.holds = []; this.dims = { H: 1.7 }; this.t = 3.25; this.phase = 0; this.n = 0; }
  update(dt, s) { this.n++; this.t += dt; this.last = s; } setLight() {} dispose() { if (this.group.parent) this.group.parent.remove(this.group); }
  holdPlace(h) { this.holds.push(h ? h.k : null); } }
export class HumanModel extends Stub { constructor(app) { super(); this.app = app; } }
export class CreatureModel extends Stub {}
export function setPersonOptions() {}
export function shadedMaterial() { return new THREE.MeshBasicMaterial(); }
"""

RUN_JS = r"""
// counting typed arrays, installed before anything is imported
const TA = { n: 0 };
for (const name of ['Float32Array', 'Float64Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array', 'Uint8ClampedArray']) {
  const Base = globalThis[name];
  globalThis[name] = class extends Base { constructor(...a) { super(...a); TA.n++; } };
}
const ROOTDIR = process.argv[2];
const IN = JSON.parse((await import('node:fs')).readFileSync(process.argv[3], 'utf8'));
const v8 = await import('node:v8');
// the page entities.js expects (labels, a clock it reads through performance.now)
let NOW = 0;
Object.defineProperty(globalThis, 'performance', { value: { now: () => NOW * 1000 }, configurable: true, writable: true });
class Node_ {}
globalThis.Node = Node_;
class Txt extends Node_ { constructor(t) { super(); this.t = t; } get textContent() { return this.t; } remove() {} }
class El extends Node_ {
  constructor(tag) { super(); this.tagName = tag; this.childNodes = []; this.style = {}; this.className = ''; }
  appendChild(c) { this.childNodes.push(c); return c; } removeChild(c) { return c; } replaceChildren() { this.childNodes = []; } remove() {}
  set innerHTML(v) { this.childNodes = []; } get textContent() { return ''; } set textContent(v) {} setAttribute() {} addEventListener() {} }
globalThis.document = { createElement: (t) => new El(t), createTextNode: (t) => new Txt(t), getElementById: () => new El('div'), querySelectorAll: () => [] };
globalThis.window = { innerWidth: 800, innerHeight: 600 };

const THREE = await import(ROOTDIR + '/three_counted.mjs');
const S = await import(ROOTDIR + '/js/hollow/standins.js');
const PO = await import(ROOTDIR + '/js/hollow/poses.js');
const { Entities } = await import(ROOTDIR + '/js/entities.js');
const HUB = await import(ROOTDIR + '/js/hollow/index.js');
const out = {};
const G = (name, fn) => { try { out[name] = fn(); } catch (e) { out[name] = { err: String(e && e.stack || e).slice(0, 1500) }; } };
const fin = (a) => { for (let i = 0; i < a.length; i++) if (!Number.isFinite(a[i])) return false; return true; };
// a deterministic generator (the fuzz is the same every run: its seed is printed by the suite)
let SEED = IN.seed >>> 0;
const rnd = () => { SEED = (Math.imul(SEED ^ (SEED >>> 15), 0x2c1b3c6d) + 0x9e3779b9) >>> 0; SEED ^= SEED >>> 12; return (SEED >>> 0) / 4294967296; };
const pickA = (a) => a[Math.floor(rnd() * a.length)];
const hex = (n) => ('00000' + (n >>> 0).toString(16)).slice(-6);

// ================================================================== A. looks
G('looks', () => {
  const R = { thrown: [], badNotDefault: [], goodWrong: [], n: 0, good: 0, defaults: 0 };
  const D = S.DEFAULT_LOOK;
  const valid = () => ['a', hex(rnd() * 0xffffff), hex(rnd() * 0xffffff), Math.floor(rnd() * 4), hex(rnd() * 0xffffff), Math.floor(rnd() * 3),
    hex(rnd() * 0xffffff), Math.floor(rnd() * 3), hex(rnd() * 0xffffff), ('00' + Math.floor(rnd() * 1000)).slice(-3), Math.floor(rnd() * 7) - 3,
    Math.floor(rnd() * 100000)].join(':');
  const mutate = (s) => {
    const k = Math.floor(rnd() * 9), f = s.split(':');
    if (k === 0) return s.slice(0, Math.floor(rnd() * s.length));                       // cut short
    if (k === 1) { f.splice(Math.floor(rnd() * f.length), 1); return f.join(':'); }     // a field missing
    if (k === 2) return s.toUpperCase();                                                // capitals
    if (k === 3) return s + ':' + Math.floor(rnd() * 9);                                // a field too many
    if (k === 4) { f[3] = String(4 + Math.floor(rnd() * 6)); return f.join(':'); }     // hair length out of range
    if (k === 5) { f[10] = String(4 + Math.floor(rnd() * 5)); return f.join(':'); }    // build out of range
    if (k === 6) { f[1] = 'zz' + f[1].slice(2); return f.join(':'); }                   // not hex
    if (k === 7) return ' ' + s;                                                        // a space
    return s.replace('a:', 'b:');                                                       // another version
  };
  const odd = [null, undefined, 7, NaN, {}, [], 'a', '', 'a:' + 'f'.repeat(500), '__proto__', 'constructor', Symbol ? 'toString' : '', { toString() { throw new Error('x'); } }];
  for (let i = 0; i < 2000; i++) {
    let s, kind;
    if (i < odd.length) { s = odd[i]; kind = 'odd'; }
    else if (i % 3 === 0) { s = valid(); kind = 'good'; }
    else if (i % 3 === 1) { s = mutate(valid()); kind = 'bad'; }
    else { s = Array.from({ length: Math.floor(rnd() * 60) }, () => String.fromCharCode(32 + Math.floor(rnd() * 95))).join(''); kind = 'junk'; }
    R.n++;
    let L;
    try { L = S.parseLook(s, 'dev:' + i); } catch (e) { R.thrown.push([kind, String(e)]); continue; }
    const ok = typeof s === 'string' && S.LOOK_RE.test(s);
    if (ok) {
      R.good++;
      const f = s.split(':');
      const want = { skin: parseInt(f[1], 16), top: parseInt(f[4], 16), hl: +f[3], sl: +f[5], bk: +f[7], h: Math.max(140, Math.min(200, +f[9])), b: +f[10], seed: +f[11] };
      for (const k in want) if (L[k] !== want[k]) { if (R.goodWrong.length < 6) R.goodWrong.push([s, k, L[k], want[k]]); break; }
    } else {
      R.defaults++;
      if (L.skin !== D.skin || L.top !== D.top || L.bot !== D.bot || L.h !== D.h || L.hl !== D.hl || L.str !== null || !(L.seed >= 0 && L.seed < 100000))
        if (R.badNotDefault.length < 6) R.badNotDefault.push([String(s).slice(0, 60), L]);
    }
  }
  // the default look's seed follows its slot (two empty slots are not the same woman), and is stable
  const d1 = S.parseLook(null, '1,60,2:0'), d2 = S.parseLook(null, '1,60,2:1'), d1b = S.parseLook('junk', '1,60,2:0');
  // made once per string: the same object again; round trip; the cache holds at most 512 strings
  const s0 = 'a:c9a27e:3a2a1a:2:6b6458:2:4a4038:2:2a2420:165:0:4242';
  const same = S.parseLook(s0, 'x') === S.parseLook(s0, 'y');
  let trips = 0, tripBad = [];
  for (let i = 0; i < 300; i++) {
    const f = valid().split(':'); f[9] = String(140 + Math.floor(rnd() * 61)); const s = f.join(':');      // (heights in range: a string written back)
    const L = S.parseLook(s, 'k'); trips++; if (S.lookString(L) !== s) tripBad.push([s, S.lookString(L)]);
  }
  const clamp = [S.parseLook('a:000000:000000:0:000000:0:000000:0:000000:100:0:1', 'k').h, S.parseLook('a:000000:000000:0:000000:0:000000:0:000000:999:0:1', 'k').h];
  return { R, seeds: [d1.seed, d2.seed, d1b.seed], same, trips, tripBad: tripBad.slice(0, 3), clamp };
});

// ================================================================== B. lookOfApp against the reference strings
G('lookOfApp', () => {
  const bad = [];
  for (const [app, want] of IN.apps) { const got = S.lookOfApp(app, { clothes: IN.clothes }).str; if (got !== want && bad.length < 8) bad.push([app.seed, got, want]); }
  // junk appearances never throw and give a well-formed look
  const junk = [null, {}, { outfit: 7 }, { h: 'x', fat: NaN, seed: -5, skin: '#zzzzzz', outfit: { outer_top: { k: 'cloth:nope', col: 12 } } }, { hairstyle: null, outfit: { jacket: null } }];
  const junkOk = junk.map((a) => { try { return S.LOOK_RE.test(S.lookOfApp(a, null).str); } catch (e) { return String(e); } });
  return { n: IN.apps.length, bad, junkOk };
});

// ================================================================== C. the garment rule
G('garment', () => {
  const near = (c, sk) => Math.abs(((c >> 16) & 255) - ((sk >> 16) & 255)) + Math.abs(((c >> 8) & 255) - ((sk >> 8) & 255)) + Math.abs((c & 255) - (sk & 255));
  const R = { n: 0, skinOnTorso: [], tooNear: [], minDist: 1e9, sleeveSkin: 0, limbWrong: [], limbNear: [], limbMin: 1e9, limbBoxes: 0 };
  const cols = new Array(S.BOXES * 4);
  // CLIENT 4.2's table with the garments as drawn (top' = the torso's colour, bot' = the hips'): [c0 above the split, c1
  // below it, split] for the boxes 3..13 - the sleeves by SL (the part above the split included), the thighs, the shins
  // by BK; whatever the table draws in a garment is that garment's drawn colour, all of it
  const want = (L, b, top_, bot_) => {
    const sk = L.skin;
    if (b === 3 || b === 4) return [top_, top_, 0];
    if (b === 5 || b === 10 || b === 11) return [bot_, bot_, 0];
    if (b === 6 || b === 7) return L.sl === 2 ? [top_, top_, 0] : L.sl === 1 ? [top_, sk, 0.55] : [sk, sk, 0];
    if (b === 8 || b === 9) return L.sl === 2 ? [top_, top_, 0] : [sk, sk, 0];
    return L.bk === 1 ? [sk, sk, 0] : [bot_, bot_, 0];                              // 12, 13
  };
  for (let i = 0; i < 2000; i++) {
    const skin = Math.floor(rnd() * 0xffffff);
    const nudge = (c) => Math.max(0, Math.min(255, c + Math.floor(rnd() * 31) - 15));
    const nearSkin = (nudge((skin >> 16) & 255) << 16) | (nudge((skin >> 8) & 255) << 8) | nudge(skin & 255);
    const k = i % 5;
    const top = k === 0 ? skin : k === 1 ? nearSkin : Math.floor(rnd() * 0xffffff);
    const bot = k === 2 ? skin : k === 3 ? nearSkin : Math.floor(rnd() * 0xffffff);
    const s = ['a', hex(skin), hex(rnd() * 0xffffff), Math.floor(rnd() * 4), hex(top), Math.floor(rnd() * 3), hex(bot), Math.floor(rnd() * 3), hex(rnd() * 0xffffff),
      150 + Math.floor(rnd() * 50), Math.floor(rnd() * 7) - 3, Math.floor(rnd() * 100000)].join(':');
    const L = S.parseLook(s, 'g' + i);
    S.boxColours(L, false, cols);
    R.n++;
    for (const b of [3, 4, 5]) for (const c of [cols[b * 4], cols[b * 4 + 1]]) {
      if (c === L.skin && R.skinOnTorso.length < 5) R.skinOnTorso.push([s, b]);
      const d = near(c, L.skin);
      R.minDist = Math.min(R.minDist, d);
      if (d < S.GARMENT_MIN && R.tooNear.length < 5) R.tooNear.push([s, b, hex(c), d]);
    }
    // the rest of each garment: every box the table draws in TOP or BOT is the garment as drawn on the torso / the hips
    // (never the raw colour of her skin tone), every garment part held apart from her skin
    const top_ = cols[3 * 4], bot_ = cols[5 * 4];
    for (let b = 3; b <= 13; b++) {
      const w = want(L, b, top_, bot_), got = [cols[b * 4], cols[b * 4 + 1], cols[b * 4 + 2]];
      if ((got[0] !== w[0] || got[1] !== w[1] || Math.abs(got[2] - w[2]) > 1e-9) && R.limbWrong.length < 5) R.limbWrong.push([s, b, got.map((c, j) => (j < 2 ? hex(c) : c)), w.map((c, j) => (j < 2 ? hex(c) : c))]);
      for (let j = 0; j < 2; j++) {
        if (w[j] === L.skin) continue;                                                     // (bare by the table: her skin)
        R.limbBoxes++;
        const d = near(got[j], L.skin);
        R.limbMin = Math.min(R.limbMin, d);
        if (d < S.GARMENT_MIN && R.limbNear.length < 5) R.limbNear.push([s, b, j, hex(got[j]), d]);
      }
    }
  }
  // in the crowd's own buffers: a figure's torso, waist and hips colours, posed through a fever and a drain
  const C = new S.Crowd(null, 4), F = new S.Figure();
  const L = S.parseLook('a:d8a888:3a2a1a:2:d8a888:1:d9a989:1:2a2420:168:0:777', 'x');      // her top and skirt her skin tone
  F.reset(L, 0); F.world.identity(); F.block = C.alloc(); F.crowned = false;
  C.setLook(F.block, L, false);
  const c0 = Array.from(C.c0.array.slice(0, S.BOXES * 3)), c1 = Array.from(C.c1.array.slice(0, S.BOXES * 3));
  const sk = [(L.skin >> 16 & 255) / 255, (L.skin >> 8 & 255) / 255, (L.skin & 255) / 255];
  const bufSkin = [3, 4, 5].some((b) => [c0, c1].some((a) => Math.abs(a[b * 3] - sk[0]) + Math.abs(a[b * 3 + 1] - sk[1]) + Math.abs(a[b * 3 + 2] - sk[2]) < 0.2));
  // the limbs in the buffers: women in long sleeves and trousers, or a long dress, of their own skin tone (the verifier's
  // three: a pale woman in pale trousers, a long dress of her tone, a dark woman in long sleeves of hers) - every garment
  // part of a limb (upper arms above the split, forearms, thighs, shins) is the torso's or the hips' drawn colour, held
  // apart from her skin in the GPU's own numbers
  const bufLimbs = [];
  const C2 = new S.Crowd(null, 4);
  for (const str of ['a:e2b896:3a2a1a:2:304050:2:e0b694:0:2a2420:165:0:9', 'a:c9a27e:3a2a1a:2:c8a07c:2:c8a07c:2:2a2420:165:0:9',
    'a:8d5a3c:1a1a1a:2:8f5c3e:2:20202a:2:2a2420:170:0:12', 'a:d8a888:3a2a1a:2:d8a888:1:d9a989:1:2a2420:168:0:777']) {
    const L2 = S.parseLook(str, str), b = C2.alloc();
    C2.setLook(b, L2, false, 0);
    const a0 = C2.c0.array, a1 = C2.c1.array, o = b * S.BOXES * 3;
    const s2 = [(L2.skin >> 16 & 255) / 255, (L2.skin >> 8 & 255) / 255, (L2.skin & 255) / 255];
    const dist = (a, i) => Math.abs(a[o + i * 3] - s2[0]) + Math.abs(a[o + i * 3 + 1] - s2[1]) + Math.abs(a[o + i * 3 + 2] - s2[2]);
    const same = (a, i, ref) => Math.abs(a[o + i * 3] - a0[o + ref * 3]) + Math.abs(a[o + i * 3 + 1] - a0[o + ref * 3 + 1]) + Math.abs(a[o + i * 3 + 2] - a0[o + ref * 3 + 2]) < 1e-6;
    const parts = [];
    if (L2.sl >= 1) parts.push([6, a0, 3], [7, a0, 3]);                       // the sleeve above the split (SL 1) or all of it (SL 2)
    if (L2.sl === 2) parts.push([6, a1, 3], [7, a1, 3], [8, a0, 3], [9, a0, 3], [8, a1, 3], [9, a1, 3]);
    parts.push([10, a0, 5], [11, a0, 5], [10, a1, 5], [11, a1, 5]);
    if (L2.bk !== 1) parts.push([12, a0, 5], [13, a0, 5], [12, a1, 5], [13, a1, 5]);
    let minD = 9, mismatch = 0;
    for (const [i, a, ref] of parts) { minD = Math.min(minD, dist(a, i)); if (!same(a, i, ref)) mismatch++; }
    bufLimbs.push({ str, parts: parts.length, minD: +minD.toFixed(3), mismatch });
  }
  const hold = { k: 'frame', m: 'endure', sg: 0, sa: 0, tmp: 0, drn: 0 };
  let changed = 0;
  for (let i = 0; i < 120; i++) {
    hold.tmp = (i % 60) / 59; hold.drn = 1 - hold.tmp;
    F.pose(hold, 1 / 30); C.setBody(F.block, F); C.flush();
    const a = C.c0.array, b = C.c1.array;
    for (let q = 0; q < S.BOXES * 3; q++) if (a[q] !== c0[q] || b[q] !== c1[q]) changed++;
  }
  return { R, bufSkin, bufLimbs, changed, min: S.GARMENT_MIN };
});

// ================================================================== D. every v1 stand-in kind poses in every mode
G('poses', () => {
  const bad = [], tall = {}, modes = Object.keys(PO.MODES).concat(['zzz', '__proto__']);
  const v = new THREE.Vector3();
  let pointForms = 0;
  for (const kind of Object.keys(S.V1_STANDINS)) {
    const spec = S.standinSpec(kind, null), F = new S.Figure();
    const L = S.parseLook('a:c9a27e:3a2a1a:2:6b6458:2:4a4038:0:2a2420:170:0:' + (1000 + kind.length), kind);
    F.reset(L, 0); F.world.identity();
    let lo = 1e9, hi = -1e9;
    for (const m of modes) for (const sg of [0, 1]) for (const sa of [0, 1]) {
      const hold = { k: S.poseOfSlot(spec.pose, 0), m, sg, sa, at: [0, 60, 0], f: 0, s: 0 };
      for (let i = 0; i < 4; i++) F.pose(hold, 1 / 10);
      for (const J of F.J) if (!fin(J.elements)) { if (bad.length < 6) bad.push([kind, m, sg, sa]); break; }
    }
    // settled in its stand-in mood: the head's height over the soles, the span of her joints, her thighs' slope
    const hold = { k: S.poseOfSlot(spec.pose, 0), m: spec.mood.on, sg: 0, sa: 0, at: [0, 60, 0], f: 0, s: 0 };
    F.reset(L, 0); F.world.identity();
    for (let i = 0; i < 90; i++) F.pose(hold, 1 / 30);
    for (const j of ['head', 'ankleL', 'ankleR', 'hips', 'kneeL', 'kneeR', 'shoulderL', 'shoulderR']) { const y = F.point(j, 0, j === 'head' ? 8 : 0, 0, v).y; lo = Math.min(lo, y); hi = Math.max(hi, y); }
    const y = (j) => F.point(j, 0, 0, 0, v).y;
    const pa = F.point('elbowR', [0.5, -3, 1], new THREE.Vector3()), pb = F.point('elbowR', 0.5, -3, 1, new THREE.Vector3());
    pointForms = Math.max(pointForms, pa.distanceTo(pb));
    tall[kind] = { span: +(hi - lo).toFixed(3), head: +(F.point('head', 0, 8, 0, v).y - Math.min(y('ankleL'), y('ankleR'))).toFixed(3), H: L.h / 100,
      thigh: +Math.abs(y('hipL') - y('kneeL')).toFixed(3) };
  }
  return { bad, tall, pointForms };
});

// ================================================================== the world for the hub and entities.js
const woman = (seed, extra = {}) => Object.assign({ sex: 'f', age: 29, h: 1.67, fat: 0.2, build: 0, skin: '#e2b896', hair: '#5a3a22',
  hairstyle: { style: 'braid' }, face: {}, outfit: {}, seed, form: 'slim' }, extra);
function makeWorld(defs) {
  const scene = new THREE.Scene();
  const game = { link: { send() {} }, world: { lightAt: () => [15, 0], get: () => 0, getMeta: () => 0 }, env: { daylight: 1 }, scene,
    settings: { gameplay: { show_names: true } }, admin: { active: false }, reg: { clothes: IN.clothes } };
  const devs = new Map();
  const devices = { devs, devAt: (x, y, z) => devs.get(x + ',' + y + ',' + z) || null };
  const hub = Object.create(HUB.Hollow.prototype);
  Object.assign(hub, { game, _errs: new Set(), devices, _tiles: new Map(), _cf: { p: new THREE.Vector3(), yaw: NaN }, _sv: new THREE.Vector3() });
  hub.kindDef = (k) => (defs && Object.prototype.hasOwnProperty.call(defs, k) ? defs[k] : null);
  hub.standins = new S.Standins(game, hub, {});
  hub.parts = [hub.standins];
  game.hollow = hub;
  const E = new Entities(game);
  E.labels = new El('div');
  game.entities = E;
  const cam = new THREE.PerspectiveCamera(70, 800 / 600, 0.05, 1200);
  const addDev = (kind, pos, f, occ, extra = {}) => {
    const key = pos[0] + ',' + pos[1] + ',' + pos[2];
    const dev = Object.assign({ key, kind, pos, f, yaw: -f * Math.PI / 2, occ, vis: { grp: { visible: true } }, light: [0.6, 0.4], st: {}, pw: 1,
      mid: new THREE.Vector3(pos[0] + 0.5, pos[1] + 1, pos[2] + 0.5), fSet: true, v: 1 }, extra);
    devs.set(key, dev);
    return dev;
  };
  let tick = 100;
  const snap = (list) => { tick += 2; E.onSnapshot({ t: 'ents', tick, list }); };
  const frame = () => { NOW += 1 / 60; cam.updateMatrixWorld(); E.update(1 / 60, cam); hub.update(1 / 60, cam); };
  return { game, hub, E, cam, addDev, snap, frame, devs };
}
const blockOn = (C, b) => { if (!(b >= 0)) return false; const a = C.mesh.instanceMatrix.array; for (let i = b * S.BOXES * 16; i < (b + 1) * S.BOXES * 16; i++) if (a[i] !== 0) return true; return false; };

// ================================================================== E. one source per slot (#9)
G('sources', () => {
  NOW = 10;
  const W = makeWorld({});
  const { E, hub, cam, addDev, snap, frame } = W;
  const D1 = addDev('frame', [0, 60, -5], 0, ['n1']);
  const D2 = addDev('dynamo', [6, 63, -5], 0, ['n2', 'x', null]);
  const n1 = (x = 0.5, z = -4.5) => ({ id: 'n1', type: 'npc', p: [x, 60.0625, z], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'frame', m: 'endure', sg: 0, sa: 0, at: [0, 60, -5], f: 0, s: 0 }, name: 'Ada' });
  const n2 = { id: 'n2', type: 'npc', p: [5.6, 60, -4.5], yaw: 0, anim: 'walk', pose: 'hold', hold: { k: 'wheel', m: 'walk', sp: 1.1, at: [6, 63, -5], f: 0, s: 0 }, name: 'Bea' };
  const log = [], viol = [], d2 = {};
  let list = [], phase = '';
  const drawnBy = (devKey, s, id) => {
    const e = id ? E.map.get(id) : null;
    const live = !!(e && e.model && e.model.group.visible && e.model.group.parent && e.obj.visible !== false);
    const F = hub.standins.figureAt(devKey, s);
    const crowd = !!(F && blockOn(hub.standins.crowd, F.block));
    return [live, crowd, hub.standins.drawn.get(devKey + ':' + s) || null];
  };
  const look = (want1) => {
    const [l, c, src] = drawnBy(D1.key, 0, 'n1');
    const occ = D1.occ[0] !== null;
    const n = (l ? 1 : 0) + (c ? 1 : 0);
    if ((occ && n !== 1) || (!occ && n !== 0)) { if (viol.length < 10) viol.push([phase, +NOW.toFixed(2), l, c, src]); }
    const [l2, c2] = drawnBy(D2.key, 0, 'n2'), [l3, c3] = drawnBy(D2.key, 1, null), [l4, c4] = drawnBy(D2.key, 2, null);
    if ((l2 ? 1 : 0) + (c2 ? 1 : 0) !== 1 || (l3 ? 1 : 0) + (c3 ? 1 : 0) !== 1 || l4 || c4) { if (viol.length < 10) viol.push([phase + ' dynamo', +NOW.toFixed(2), l2, c2, l3, c3, l4, c4]); }
    return src;
  };
  const run = (name, frames, each) => {
    phase = name;
    const seen = {};
    for (let i = 0; i < frames; i++) {
      if (i % 6 === 0) snap(list);
      if (each) each(i);
      frame();
      const src = look();
      seen[src] = (seen[src] || 0) + 1;
      const s2 = hub.standins.drawn.get(D2.key + ':0') || null;
      d2[name] = d2[name] || {}; d2[name][s2] = (d2[name][s2] || 0) + 1;
    }
    log.push([name, seen]);
    return seen;
  };
  E.onApps({ n2: woman(222) });
  cam.position.set(0.5, 61.5, 1.5); cam.lookAt(0.5, 61, -4.5);
  list = [n2];
  const s1 = run('nobody live', 30);
  list = [n1(), n2];
  const s2 = run('live, no look yet', 30);
  E.onApps({ n1: woman(111) });
  // her model built: hidden until posed, the crowd keeping her until then
  let firstLive = null;
  const s3 = run('look came', 40, () => { if (firstLive === null && E.map.get('n1') && E.map.get('n1').model) firstLive = NOW; });
  const R = hub.crowdRadius(n1().hold);
  // the camera backs away from her model to between R and R + 4 (still her model: the crowd takes her only past R + 4),
  // then past R + 4 (crowd), stays between R and R + 4 (still crowd), comes in past R (live again)
  const s3b = run('between, from near (hysteresis)', 40, () => cam.position.set(0.5, 61.5, -4.5 + R + 2));
  const s4 = run('far', 40, () => cam.position.set(0.5, 61.5, -4.5 + R + 6));
  const s5 = run('between (hysteresis)', 40, () => cam.position.set(0.5, 61.5, -4.5 + R + 2));
  const s6 = run('near again', 40, () => cam.position.set(0.5, 61.5, -4.5 + R - 2));
  const s6b = run('near again, settled', 20);
  // she leaves the snapshot: the tile still holds her - the stand-in
  list = [n2];
  const s7 = run('left the snapshot', 30);
  // the slot empties
  D1.occ = [null];
  const s8 = run('slot empty', 20);
  // a deck hidden, a device not built: no stand-ins
  const D3 = addDev('maw', [12, 60, -5], 0, ['y'], { see: false });
  const D4 = addDev('maw', [14, 60, -5], 0, ['z'], { vis: null });
  const D5 = addDev('maw', [16, 60, -5], 0, ['w']);
  const s9 = run('hidden and unbuilt', 10);
  const hidden = { deck: !hub.standins.figureAt(D3.key, 0), unbuilt: !hub.standins.figureAt(D4.key, 0), shown: !!hub.standins.figureAt(D5.key, 0) };
  const e2 = E.map.get('n2');
  // slung behind an alien and lifted in a harrow-ship's beam: holds with no device (no `at`) - the crowd cannot draw them,
  // so their own models do, near and far (40 m) alike; and a woman held in a device whose tile has not yet caught up with
  // her snapshot (its occ still empty): far, the crowd draws her (her model hidden for it), near her model
  const nS = { id: 'n5', type: 'npc', p: [40.5, 60, -5.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'sling', m: 'limp', sg: 0, sa: 1, ey: 0 }, name: 'Sly' };
  const nB = { id: 'n6', type: 'npc', p: [43.5, 64, -5.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'beam', m: 'limp', sg: 0, sa: 1, ey: 0, lift: 0.4 }, name: 'Bim' };
  const D6 = addDev('frame', [46, 60, -5], 0, []);
  const nL = { id: 'n7', type: 'npc', p: [46.5, 60.0625, -4.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'frame', m: 'endure', at: [46, 60, -5], f: 0, s: 0 }, name: 'Lag' };
  E.onApps({ n5: woman(555), n6: woman(666), n7: woman(777) });
  list = [n2, nS, nB, nL];
  const free = { near: null, far: null, back: null };
  const seeFree = () => {
    const vis = (id) => { const e = E.map.get(id); return !!(e && e.model && e.model.group.visible && e.model.group.parent && e.obj.visible !== false); };
    const crowdOf = (id) => { const e = E.map.get(id); return !!(e && e._crowd); };
    const F = hub.standins.figureAt(D6.key, 0), lagCrowd = !!(F && blockOn(hub.standins.crowd, F.block));
    return { sling: vis('n5'), beam: vis('n6'), slingCrowd: crowdOf('n5'), beamCrowd: crowdOf('n6'), lagLive: vis('n7'), lagCrowd,
      lagDrawn: hub.standins.drawn.get(D6.key + ':0') || null };
  };
  const runFree = (frames, at) => { let worst = null; for (let i = 0; i < frames; i++) { if (i % 6 === 0) snap(list); cam.position.set(at[0], at[1], at[2]); frame();
    const v = seeFree(); if (i >= frames - 20) { if (!worst) worst = Object.assign({ frames: 0, ok: 0 }, v); worst.frames++;
      const one = (v.lagLive ? 1 : 0) + (v.lagCrowd ? 1 : 0) === 1;
      if (v.sling && v.beam && !v.slingCrowd && !v.beamCrowd && one) worst.ok++; } } return worst; };
  cam.lookAt(43, 61, -5.5);
  free.near = runFree(40, [43.5, 61.5, 0]);
  free.far = runFree(60, [43.5, 61.5, 40]);
  free.back = runFree(40, [43.5, 61.5, 0]);
  return { viol, log, R, firstLive, s2, s3, s3b, s4, s5, s6, s6b, s7, s8, hidden, d2, free, figs: hub.standins.figs.size, errors: hub.standins.errors };
});

// ================================================================== F. the faces they wear
// CLIENT 4.2: the head's front face samples bio_face<k> (textures.js: 0 at rest, 1 uneasy, 2 eyes closed, 3 afraid - wide
// eyes and the mouth open). The face follows her state, never her seed; the Echo's is never open-mouthed (decisions: her
// mouth moves only when she speaks) - nor any registered pose's that says `shut`.
G('faces', () => {
  const modes = Object.keys(PO.MODES).concat(['zzz', '__proto__']);
  const FEAR = new Set(['panic', 'terror', 'claustro', 'break']);
  const R = { n: 0, echoOpen: [], closedOpen: [], fearWrong: [], seedDep: [], counts: {} };
  const kinds = Object.keys(S.V1_STANDINS).map((k) => S.poseOfSlot(S.standinSpec(k, null).pose, 0)).concat(['beam', 'sling', 'zzunknown']);
  for (const k of kinds) for (const m of modes) for (const ey of [undefined, NaN, 0, 0.2, 0.41, 0.45, 0.8, 1]) {
    const f = S.faceOf(k, m, ey);
    R.n++;
    R.counts[f] = (R.counts[f] || 0) + 1;
    const lids = typeof ey === 'number' && Number.isFinite(ey) ? ey : (Object.prototype.hasOwnProperty.call(PO.MODES, m) ? PO.MODES[m].lids : 1);
    if (k === 'echo' && f === 3 && R.echoOpen.length < 5) R.echoOpen.push([m, ey]);
    if (lids < S.FACE_LIDS && f !== 2 && R.closedOpen.length < 5) R.closedOpen.push([k, m, ey, f]);
    if (lids >= S.FACE_LIDS && (f === 3) !== (FEAR.has(m) && k !== 'echo') && R.fearWrong.length < 5) R.fearWrong.push([k, m, ey, f]);
  }
  // a registered pose that shuts her face (as the echo's) never wears the afraid face; one that does not, may
  PO.registerPose('zz_shutface', { pose(p, o) { PO.stand(p); PO.arms(p, 0.08); o.follow = true; }, shut: true });
  PO.registerPose('zz_openface', { pose(p, o) { PO.stand(p); PO.arms(p, 0.08); o.follow = true; } });
  const reg = { shut: S.faceOf('zz_shutface', 'panic'), open: S.faceOf('zz_openface', 'panic') };
  // in the crowd's own buffers: eight echo stand-ins of eight seeds (the verifier's) and eight at a frame, through every
  // mode their device can be given (its stand-in table set to one mode at a time): the head's face layer (iP.y) is the
  // same for every seed, the echo's never the open-mouthed one; a frame's follows the mode (afraid in panic, eyes closed
  // dozing) - and a mode change rewrites the face alone, never the colours
  const DEFS = { echo: { standin: { on: 'silence', off: 'silence', mix: [] } }, frame: { standin: { on: 'watch', off: 'watch', mix: [] } } };
  const W = makeWorld(DEFS);
  const { hub, cam } = W;
  for (let i = 0; i < 8; i++) {
    W.addDev('echo', [i * 3, 60, -6], 0, ['n' + i], { lk: ['a:c9a27e:3a2a1a:2:6b6458:2:4a4038:2:2a2420:165:0:' + (1000 + i)] });
    W.addDev('frame', [i * 3, 60, -10], 0, ['m' + i], { lk: ['a:c9a27e:3a2a1a:2:6b6458:2:4a4038:0:2a2420:165:0:' + (2000 + i)] });
  }
  cam.position.set(10, 62, 2); cam.lookAt(10, 61, -8);
  const bufs = { echo: {}, frame: {} };
  let colourWrites = 0;
  const S0 = hub.standins, C = S0.crowd;
  const c0Was = () => Array.from(C.c0.array.slice(0, C.high * S.BOXES * 3)).join(',');
  for (const m of Object.keys(PO.MODES)) {
    DEFS.echo = { standin: { on: m, off: m, mix: [] } };
    DEFS.frame = { standin: { on: m, off: m, mix: [] } };
    const before = C.high ? c0Was() : null;
    for (let i = 0; i < 3; i++) { NOW += 1 / 60; cam.updateMatrixWorld(); hub.update(1 / 60, cam); }
    if (before !== null && c0Was() !== before) colourWrites++;
    for (const kind of ['echo', 'frame']) {
      const faces = new Set(), z = kind === 'echo' ? -6 : -10;
      for (let i = 0; i < 8; i++) { const F = S0.figureAt((i * 3) + ',60,' + z, 0); faces.add(F ? C.faceOf(F.block) : 'none'); }
      bufs[kind][m] = [...faces];
    }
  }
  // a live echo captive drawn by the crowd (far): her own hold's mode, never the open-mouthed face
  const W2 = makeWorld({});
  W2.addDev('echo', [0, 60, -6], 0, ['q1']);
  W2.E.onApps({ q1: woman(77) });
  const liveFaces = {};
  for (const m of ['panic', 'terror', 'struggle', 'speak', 'silence', 'doze']) {
    const list = [{ id: 'q1', type: 'npc', p: [0.5, 60.0625, -5.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'echo', m, sg: 0.5, sa: 0, ey: m === 'doze' ? 0 : 1, at: [0, 60, -6], f: 0, s: 0 }, name: 'Q' }];
    W2.cam.position.set(0.5, 61.5, 60); W2.cam.lookAt(0.5, 61, -5.5);
    for (let i = 0; i < 40; i++) { if (i % 6 === 0) W2.snap(list); W2.frame(); }      // (the render clock reaches her new snapshot)
    const F = W2.hub.standins.figureAt('0,60,-6', 0);
    liveFaces[m] = F ? [W2.hub.standins.drawn.get('0,60,-6:0'), W2.hub.standins.crowd.faceOf(F.block)] : null;
  }
  return { R, reg, bufs, colourWrites, liveFaces, lidsAt: S.FACE_LIDS };
});

// ================================================================== G. carried holds (#10)
G('carried', () => {
  NOW = 50;
  let CT = 0;
  const DEFS = { zz_carried: { carried: true, pose: 'frame', lod: { crowd: 28 },
    slotFrame(D, dev, s, o) { o.p.set(dev.pos[0] + 0.5 + 2 * Math.cos(CT + s), dev.pos[1] + 1.2, dev.pos[2] + 0.5 + 2 * Math.sin(CT + s)); o.yaw = CT * 0.5 + s; } } };
  const W = makeWorld(DEFS);
  const { E, hub, cam, addDev, snap, frame } = W;
  const D = addDev('zz_carried', [0, 60, -8], 0, ['c1', 'c2']);
  // the same kind with nobody live in it: its stand-ins ride it too (CLIENT 4.5: the kinds' occupants at the slot frame)
  const D2 = addDev('zz_carried', [6, 60, -8], 0, ['x1', 'y1']);
  E.onApps({ c1: woman(31), c2: woman(32) });
  cam.position.set(0, 62, 0); cam.lookAt(0, 61, -8);
  const list = [0, 1].map((s) => ({ id: 'c' + (s + 1), type: 'npc', p: [0.5, 60, -7.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'frame', m: 'endure', at: [0, 60, -8], f: 0, s }, name: 'C' + s }));
  let worst = 0, worstYaw = 0, label = 0, sWorst = 0, sYaw = 0, sRoot = 0, sSeen = 0;
  const p3 = new THREE.Vector3(), q3 = new THREE.Quaternion(), s3 = new THREE.Vector3(), r3 = new THREE.Vector3();
  const dAng = (a, b) => Math.abs(Math.atan2(Math.sin(a - b), Math.cos(a - b)));
  for (let i = 0; i < 120; i++) {
    if (i % 6 === 0) snap(list);
    CT = i * 0.05;
    frame();
    if (i < 10) continue;
    for (let s = 0; s < 2; s++) {
      const e = E.map.get('c' + (s + 1));
      const want = [D.pos[0] + 0.5 + 2 * Math.cos(CT + s), D.pos[1] + 1.2, D.pos[2] + 0.5 + 2 * Math.sin(CT + s)];
      const p = e.obj.position;
      worst = Math.max(worst, Math.hypot(p.x - want[0], p.y - want[1], p.z - want[2]));
      worstYaw = Math.max(worstYaw, Math.abs(e.obj.rotation.y - (CT * 0.5 + s)));
      label = Math.max(label, Math.hypot(e.pos[0] - want[0], e.pos[1] - want[1], e.pos[2] - want[2]));
      // the stand-in of the same slot of the other device: its figure where the slot frame is this frame, its body on it
      const F = hub.standins.figureAt(D2.key, s);
      if (!F) { sWorst = Infinity; continue; }
      sSeen++;
      const w2 = [D2.pos[0] + 0.5 + 2 * Math.cos(CT + s), D2.pos[1] + 1.2, D2.pos[2] + 0.5 + 2 * Math.sin(CT + s)];
      F.world.decompose(p3, q3, s3);
      sWorst = Math.max(sWorst, Math.hypot(p3.x - w2[0], p3.y - w2[1], p3.z - w2[2]));
      sYaw = Math.max(sYaw, dAng(2 * Math.atan2(q3.y, q3.w), CT * 0.5 + s));
      r3.setFromMatrixPosition(F.J[0]);
      sRoot = Math.max(sRoot, r3.distanceTo(p3));
    }
  }
  // the device not built: her snapshot's place again
  D.vis = null;
  for (let i = 0; i < 12; i++) { if (i % 6 === 0) snap(list); frame(); }
  const e1 = E.map.get('c1');
  const back = Math.hypot(e1.obj.position.x - 0.5, e1.obj.position.z + 7.5);
  return { worst, worstYaw, label, back, standins: { worst: sWorst, yaw: sYaw, root: sRoot, seen: sSeen, drawn: hub.standins.drawn.get(D2.key + ':0') || null } };
});

// ================================================================== H. kicks and extras
G('kicks', () => {
  NOW = 80;
  const W = makeWorld({});
  const { E, hub, cam, addDev, snap, frame } = W;
  const D = addDev('frame', [0, 60, -6], 0, ['k1'], { hx: [{ u: 0.42, tmp: 0.9, m: 'nope' }] });
  const D2 = addDev('frame', [3, 60, -6], 0, ['k9']);
  E.onApps({ k1: woman(41) });
  cam.position.set(0, 62, 0); cam.lookAt(0, 61, -6);
  const list = [{ id: 'k1', type: 'npc', p: [0.5, 60.0625, -5.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'frame', m: 'endure', at: [0, 60, -6], f: 0, s: 0 }, name: 'K' }];
  for (let i = 0; i < 20; i++) { if (i % 6 === 0) snap(list); frame(); }
  const e = E.map.get('k1');
  const extras = { u: e._hold.u, tmp: e._hold.tmp, m: e._hold.m, model: e.model && e.model.last && e.model.last.hold ? e.model.last.hold.u : null };
  const fascOk = hub.kick('k1', 'fasc');
  const joltOk = hub.kick('k1', 'jolt');
  const ka = [];
  for (let i = 0; i < 240; i++) { if (i % 6 === 0) snap(list); frame(); if (i % 30 === 0) ka.push([e._hold.kick, +(+e._hold.ka).toFixed(2)]); }
  // a device's extra taken away: gone from her hold too
  D.hx = [{ tmp: 0.5 }];
  for (let i = 0; i < 6; i++) { if (i % 6 === 0) snap(list); frame(); }
  const afterDrop = { u: e._hold.u, tmp: e._hold.tmp };
  const steps0 = (n, stop) => { for (let i = 0; i < n; i++) { if (i % 6 === 0) snap(list); frame(); if (stop && stop()) return (i + 1) / 60; } return null; };
  // kickAt: the live occupant of one device and the stand-in of another; the arc's fx kicks its device's occupants
  const nAt = hub.kickAt(D.pos, null, 'start') + hub.kickAt(D2.pos, 0, 'start');
  for (let i = 0; i < 3; i++) frame();
  const F = hub.standins.figureAt(D2.key, 0);
  const standinKick = F ? [F.hold.kick, F.kick] : null;
  hub.onFx({ kind: 'hollow_arc', pos: D.pos });
  for (let i = 0; i < 2; i++) frame();
  const arc = e._hold.kick;
  // one arc at a spire with two galleries: the devices at its further anchors too (also), the live occupant of one and the
  // stand-in of the other, each device kicked once
  steps0(200);
  const kickAt0 = hub.kickAt, kicked = [];
  hub.kickAt = function (p, s, n) { kicked.push(p.join(',') + ' ' + s + ' ' + n); return kickAt0.call(this, p, s, n); };
  const before = [e._hold.kick || null, (hub.standins.figureAt(D2.key, 0) || { hold: {} }).hold.kick || null];
  hub.onFx({ kind: 'hollow_arc', pos: [9, 66, -9], also: [D.pos, D2.pos, D.pos, null, [NaN, 0, 0]] });
  for (let i = 0; i < 3; i++) frame();
  const F2 = hub.standins.figureAt(D2.key, 0);
  const also = { before, live: e._hold.kick, standin: F2 ? F2.hold.kick : null, kicked };
  hub.kickAt = kickAt0;
  // a capsule with her in it (integration 3.5): 'launch' as it leaves; a reroute (from: null, G-17) launches nothing and
  // moves its arrival; 'dock' when it arrives, dur seconds on (the conduits' 4..25 s); a trip of no length docks nobody
  const steps = steps0;
  steps(200);                                                                 // (the arc's jolt gone)
  const cap = {};
  hub.onFx({ kind: 'hollow_capsule', id: 'cap1', from: 'st1', to: 'st2', dur: 6, cargo: 1, nid: 'k1' });
  steps(1);
  cap.launch = [e._hold.kick, +(+e._hold.ka).toFixed(2)];
  steps(120);                                                                 // 2 s on: rerouted, 5 s to go from here
  hub.onFx({ kind: 'hollow_capsule', id: 'cap1', from: null, to: 'st3', dur: 5, cargo: 1, nid: 'k1' });
  steps(1);
  cap.reroute = [e._hold.kick, +(+e._hold.ka).toFixed(2)];
  cap.dockAt = steps(500, () => e._hold.kick === 'dock');
  if (cap.dockAt !== null) cap.dockAt += 1 / 60;
  steps(240);
  hub.onFx({ kind: 'hollow_capsule', id: 'cap2', from: 'st1', to: 'st2', dur: 1, cargo: 1, nid: 'k1' });
  cap.dock2 = steps(500, () => e._hold.kick === 'dock');
  steps(240);
  hub.onFx({ kind: 'hollow_capsule', id: 'cap3', from: 'st1', to: 'st2', dur: 'soon', cargo: 1, nid: 'k1' });
  cap.dock3 = steps(1600, () => e._hold.kick === 'dock');
  cap.docksLeft = hub._docks ? hub._docks.size : 0;
  // the pace her machine gives (hx.sp), for the live woman and the stand-in alike; none, once it gives none
  const paces = () => { steps(2); const F3 = hub.standins.figureAt(D2.key, 0); return [e._hold.sp, F3 && F3.hold.sp].map((v) => (typeof v === 'number' && v === v ? v : null)); };
  D.hx = [{ sp: 0.4 }]; D2.hx = [{ sp: 0.4 }]; const pace = [paces()];
  D.hx = [{ tmp: 1 }]; D2.hx = [{ tmp: 1 }]; pace.push(paces());
  return { extras, fascOk, joltOk, ka, afterDrop, nAt, standinKick, arc, also, kicks: PO.KICKS, cap, pace };
});

// ================================================================== N. a far captive's speech bubble
// drawn by the crowd (her model hidden, posed every 8th frame), a captive who speaks keeps her bubble every frame it is
// wanted: a berth's crowd radius is 20 m, bubbles show to 28 m - between 24 and 28 m the crowd draws her, and her bubble
// must not flicker
G('labels', () => {
  NOW = 120;
  const W = makeWorld({});
  const { E, hub, cam, addDev, snap, frame } = W;
  addDev('berth', [0, 60, -5], 0, ['b1']);
  E.onApps({ b1: woman(515) });
  const list = [{ id: 'b1', type: 'npc', p: [0.5, 60.12, -4.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'berth', m: 'dream', at: [0, 60, -5], f: 0, s: 0 }, name: 'Bo' }];
  cam.position.set(0.5, 61.5, -4.5 + 26); cam.lookAt(0.5, 60.5, -4.5);
  for (let i = 0; i < 30; i++) { if (i % 6 === 0) snap(list); frame(); }
  const e = E.map.get('b1');
  E.say('b1', 'please, let me out', 'Bo');
  let shown = 0, placed = 0, n = 0;
  for (let i = 0; i < 48; i++) {
    if (i % 6 === 0) snap(list);
    frame(); n++;
    if (e.bubble && e.bubble.style.display !== 'none') shown++;
    if (e.bubble && e.bubbleFrame === E.frame - 1) placed++;
  }
  return { crowd: !!e._crowd, R: hub.crowdRadius(list[0].hold), dist: +e.dist.toFixed(2), n, shown, placed, drawn: hub.standins.drawn.get('0,60,-5:0') || null };
});

// ================================================================== I. nothing made per frame; one draw; the cap
G('alloc', () => {
  NOW = 120;
  const kinds = ['frame', 'cocoon', 'loom', 'memory', 'cradle', 'organ', 'maw', 'echo', 'berth', 'dynamo'];
  const floor = (W) => {
    for (let i = 0; i < 40; i++) {
      const k = kinds[i % kinds.length], n = k === 'dynamo' ? 3 : 1;
      const occ = Array.from({ length: n }, (_, s) => 'a' + i + 's' + s);
      W.addDev(k, [(i % 8) * 4, 60, -6 - Math.floor(i / 8) * 4], i % 4, occ.concat(k === 'dynamo' ? [] : ['b' + i, 'c' + i]).slice(0, Math.max(n, 3)), {
        lk: ['a:' + hex(0xc0a080 + i) + ':3a2a1a:' + (i % 4) + ':6b6458:' + (i % 3) + ':4a4038:' + (i % 3) + ':2a2420:16' + (i % 10) + ':' + ((i % 7) - 3) + ':' + (500 + i), null, 'junk'],
        _acc: 0.5, _far: i >= 20, _sd: i });
    }
    W.cam.position.set(14, 62, 2); W.cam.lookAt(14, 61, -12);
    W.cam.updateMatrixWorld();
  };
  const space = () => { const st = v8.getHeapSpaceStatistics(); for (const s of st) if (s.space_name === 'new_space') return s.space_used_size; return 0; };
  const med = (a) => { const s = a.slice().sort((x, y) => x - y); return s.length ? s[Math.floor(s.length / 2)] : 0; };
  const mean = (a) => (a.length ? a.reduce((x, y) => x + y, 0) / a.length : 0);
  // the frames in runs of 50 between two readings of the young generation (a run with a scavenge in it is not counted):
  // bytes made a frame, the measurement's own taken off - and, for a driver of the test's own (the manager's hook), the
  // driver's own frames with the crowd's calls left out, measured alike, so what is left is the crowd's
  const measure = (step, own) => {
    for (let i = 0; i < 2400; i++) step();             // (warm: the JIT has compiled the frame, as it has in a game after a few seconds)
    if (own) for (let i = 0; i < 600; i++) own();
    const c0 = THREE.COUNT.n, t0 = TA.n;
    const deltas = [], base = [];
    let sink = 0;
    for (let k = 0; k < 12; k++) {
      const a0 = space();
      if (own) for (let i = 0; i < 50; i++) own();         // (the driver alone)
      else for (let i = 0; i < 50; i++) sink += i;         // (the measurement itself, with nothing in it)
      const b0 = space();
      if (b0 >= a0) base.push((b0 - a0) / 50);
      const a = space();
      for (let i = 0; i < 50; i++) step();
      const b = space();
      if (b >= a) deltas.push((b - a) / 50);
    }
    return { median: med(deltas) - med(base), perFrame: mean(deltas) - mean(base), samples: deltas.length * 50, base: med(base),
      threeMade: THREE.COUNT.n - c0, arrays: TA.n - t0 };
  };
  const W = makeWorld({});
  floor(W);
  const { hub, cam } = W;
  const m1 = measure(() => { hub.update(1 / 60, cam); });   // (the camera still: nothing of the test's own is counted)
  const figs = hub.standins.figs.size;
  const threeMade = m1.threeMade, arrays = m1.arrays;
  const C = hub.standins.crowd;
  // the same floor driven by a manager's hook: each device after its frame (the near half every frame, the far half every
  // third, f.dt the time since), flush at the end
  const W3 = makeWorld({});
  floor(W3);
  const FD = { devs: W3.devs, frameN: 0, standins: null };
  W3.hub.devices = FD;
  W3.hub._wireStandins();
  const S3 = W3.hub.standins, f3 = { dt0: 1 / 60, dt: 0.5, t: 0.5, cam: W3.cam };
  const D3 = { call: true };
  const each3 = (dev) => {
    dev._acc += f3.dt0;
    if (dev._far && (FD.frameN + (dev._sd & 3)) % 3) return;
    f3.dt = dev._acc; dev._acc = 0.5 - 0.5;
    if (D3.call) S3.device(FD, dev, f3);
  };
  const frame3 = () => { FD.frameN++; f3.t += f3.dt0; W3.devs.forEach(each3); if (D3.call) S3.flush(FD); W3.hub.update(1 / 60, W3.cam); };
  const m3 = measure(() => { D3.call = true; frame3(); }, () => { D3.call = false; frame3(); D3.call = true; });
  const managed = { figs: S3.figs.size, median: m3.median, perFrame: m3.perFrame, samples: m3.samples, threeMade: m3.threeMade, arrays: m3.arrays,
    errors: S3.errors, managed: S3.managed, own: m3.base };
  // the cap: a crowd of 4 figures and 6 occupied slots - four drawn, no error
  const W2 = makeWorld({});
  W2.hub.standins.dispose();
  W2.hub.standins = new S.Standins(W2.game, W2.hub, { cap: 4 });
  W2.hub.parts = [W2.hub.standins];
  for (let i = 0; i < 6; i++) W2.addDev('maw', [i * 2, 60, -4], 0, ['q' + i]);
  W2.cam.position.set(5, 62, 2); W2.cam.lookAt(5, 61, -4);
  let capErr = null;
  try { for (let i = 0; i < 10; i++) { NOW += 1 / 60; W2.cam.updateMatrixWorld(); W2.hub.update(1 / 60, W2.cam); } } catch (e) { capErr = String(e); }
  return { figs, threeMade, arrays, perFrame: m1.perFrame, median: m1.median, samples: m1.samples, base: m1.base, managed,
    oneMesh: C.mesh.isInstancedMesh === true, count: C.mesh.count, high: C.high, boxes: S.BOXES, cap: S.CROWD_FIG, capFigs: W2.hub.standins.figs.size, capErr,
    meshesInScene: (() => { let n = 0; W.game.scene.traverse((o) => { if (o.isMesh) n++; }); return n; })() };
});

// ================================================================== C'. the live figure's shut face
// (after the measure of the heap: a pose handed objects of another shape than the game's would make holdPose slower for good)
G('shutLive', () => {
  // what she feels, the pose's own face, the hum's - each with its closed-mouthed face; without `shut` the face is hers
  PO.registerPose('zz_shutown', { pose(p, o, C) { PO.stand(p); PO.arms(p, 0.08); o.follow = true; PO.face(o, 'surprised', 0.6); }, shut: true });
  const live = (k, m, expr) => { const o = PO.holdPose({ B: { legLen: 13, legD: 4, thighLen: 6.5, shinLen: 6.5 }, s: 0.055, t: 1 }, {}, { expr }, { k, m, s: 0 }, 1 / 60); return o.expr && [...o.expr]; };
  return [live('zz_shutface', 'panic', ['scared', 0.9]), live('zz_shutface', 'calm', ['content', 0.5]), live('zz_shutface', 'calm', null), live('zz_shutown', 'panic', ['scared', 0.9]),
    live('zz_shutface', 'hum', ['scared', 0.9]), live('zz_openface', 'panic', ['scared', 0.9]), PO.POSE_ERRORS.filter((e) => e.startsWith('zz_shut'))];
});

// ================================================================== J. stand-ins' moods
G('moods', () => {
  const T = S.V1_STANDINS.maw.mood, D = null;
  let changesOff = 0, det = true, sameSecond = 0;
  const counts = {};
  const N = 400;
  for (let sd = 0; sd < N; sd++) {
    const seed = sd * 7919 + 13;
    let last = null, lastChange = null, minGap = 1e9;
    for (let t = 0; t < 600; t += 0.5) {
      const m = S.standinMode(T, true, false, seed, t);
      if (S.standinMode(T, true, false, seed, t) !== m) det = false;
      if (last !== null && m !== last) { if (lastChange !== null) minGap = Math.min(minGap, t - lastChange); lastChange = t; }   // (between two changes)
      last = m;
    }
    if (minGap < 39.5) changesOff++;
    const md = S.standinMode(null, true, false, seed, 100);
    counts[md] = (counts[md] || 0) + 1;
  }
  // staggered: of 400 women, how many change their choice within the same half second
  let worstTogether = 0;
  for (let t = 0; t < 300; t += 0.5) {
    let n = 0;
    for (let sd = 0; sd < N; sd++) { const seed = sd * 7919 + 13; if (S.standinMode(T, true, false, seed, t) !== S.standinMode(T, true, false, seed, t + 0.5)) n++; }
    worstTogether = Math.max(worstTogether, n);
  }
  // ... nor in step where their choices last as long: 60 seeds of one period (47 s) - CLIENT 4.3.5 offsets each epoch by the
  // seed (seed % 61), so a row of women whose choices last the same time still never change together
  const MANY = { on: 'endure', off: 'endure', mix: ['endure', 'watch', 'listen', 'despair', 'doze', 'sag', 'calm', 'haze', 'slump', 'drift'].map((m) => [m, 0.1]) };
  let samePeriodTogether = 0;
  const samePeriods = new Set();
  for (let j = 0; j < 60; j++) samePeriods.add(S.moodPeriod(50 * j + 7));
  for (let t = 0; t < 300; t += 0.5) {
    let n = 0;
    for (let j = 0; j < 60; j++) { const seed = 50 * j + 7; if (S.standinMode(MANY, true, false, seed, t) !== S.standinMode(MANY, true, false, seed, t + 0.5)) n++; }
    samePeriodTogether = Math.max(samePeriodTogether, n);
  }
  let nightDoze = 0;
  for (let sd = 0; sd < N; sd++) if (S.standinMode(null, true, true, sd * 31 + 5, 77) === 'doze') nightDoze++;
  const off = S.standinMode({ on: 'work', off: 'slump', mix: [] }, false, false, 5, 10);
  const junk = [S.standinMode({ on: 'zzz', off: 'zzz', mix: [['__proto__', 1]] }, true, false, 5, 10), S.standinMode(7, true, false, NaN, NaN),
    S.standinMode({ on: 'walk', off: 'walk', mix: 'x' }, true, false, 5, 10)];
  const periods = [0, 1, 49, 50, 99999].map(S.moodPeriod);
  return { changesOff, det, counts, N, worstTogether, samePeriodTogether, samePeriods: [...samePeriods], nightDoze, off, junk, periods };
});

// ================================================================== O. on her way to a station in its capsule
// the station's tile says that its car is gone with her in it (dock 0, who 1): neither she nor a stand-in sits in the bare
// cradle, whether or not this browser was told of her trip; before (who 0), docked (dock 1), open (dock 2) she is there
G('awaited', () => {
  NOW = 120;
  const W = makeWorld({}), { E, hub, cam, addDev, snap, frame } = W, r = [];
  const A = addDev('throatway', [0, 60, -5], 0, ['r1']), B = addDev('throatway', [4, 60, -5], 0, ['r2']), C = addDev('frame', [8, 60, -5], 0, ['r3']);
  E.onApps({ r1: woman(9) });
  cam.position.set(2, 61.5, -1); cam.lookAt(2, 60.5, -5);
  const list = [{ id: 'r1', type: 'npc', p: [0.5, 60.1, -4.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'throatway', m: 'calm', at: [0, 60, -5], f: 0, s: 0 }, name: 'Ria' }];
  for (const [dock, who] of [[0, 0], [0, 1], [1, 1], [0, 1], [2, 1], [0, 2]]) {
    A.st = { dock, who }; B.st = { dock, who }; C.st = { dock, who };
    for (let i = 0; i < 24; i++) { if (i % 6 === 0) snap(list); frame(); }
    const e = E.map.get('r1');
    r.push([dock, who, hub.riding('r1'), !!(e && e.obj.visible !== false), !!hub.standins.drawn.get(B.key + ':0'), !!hub.standins.drawn.get(C.key + ':0')]);
  }
  return { rows: r };
});

// ================================================================== K. the v1 stand-ins' seats against the server's body_at
G('seats', () => {
  const bad = [];
  const out4 = [0, 0, 0, 0];
  let dyn = 0, dynWalk = 0;
  for (const [kind, a, f, slot, H, want, walk] of IN.seats) {
    const spec = S.standinSpec(kind, null);
    const got = spec.seat(a, f, slot, H, out4);
    const dyaw = Math.abs(Math.atan2(Math.sin(got[3] - want[3]), Math.cos(got[3] - want[3])));
    const d = Math.hypot(got[0] - want[0], got[1] - want[1], got[2] - want[2]);
    if ((d > 0.02 || dyaw > 0.02) && bad.length < 8) bad.push([kind, f, slot, H, got.slice(), want]);
    if (kind === 'dynamo') { dyn++; if (walk) dynWalk++; }
  }
  // tile.g.sc wins, then a kind's own seats (local, turned by the facing)
  const W = makeWorld({ zz_seated: { pose: 'frame', seats: [[1, 0.5, -0.3, Math.PI / 2]] } });
  const { hub, cam, addDev } = W;
  addDev('frame', [0, 60, -6], 0, ['s1']);
  hub._keepTile('0,60,-6', { v: 3, lk: ['a:c9a27e:3a2a1a:2:6b6458:2:4a4038:2:2a2420:165:0:9'], g: { sc: [[0.25, 0.3, -0.4, 1.0]] } });
  addDev('zz_seated', [4, 60, -6], 1, ['s2']);
  cam.position.set(2, 62, 0); cam.lookAt(2, 61, -6);
  for (let i = 0; i < 3; i++) { NOW += 1 / 60; cam.updateMatrixWorld(); hub.update(1 / 60, cam); }
  const p = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3();
  const F1 = hub.standins.figureAt('0,60,-6', 0), F2 = hub.standins.figureAt('4,60,-6', 0);
  F1.world.decompose(p, q, sc);
  const sc1 = [p.x, p.y, p.z, 2 * Math.atan2(q.y, q.w)];
  F2.world.decompose(p, q, sc);
  const sc2 = [p.x, p.y, p.z, 2 * Math.atan2(q.y, q.w)];
  // the crown: the loom's and the dynamo's stand-ins wear one (the 17th box), a frame's does not
  const W3 = makeWorld({});
  W3.addDev('loom', [0, 60, -5], 0, ['l1']); W3.addDev('frame', [3, 60, -5], 0, ['f1']);
  W3.cam.position.set(1.5, 62, 0); W3.cam.lookAt(1.5, 61, -5);
  for (let i = 0; i < 3; i++) { NOW += 1 / 60; W3.cam.updateMatrixWorld(); W3.hub.update(1 / 60, W3.cam); }
  const crownOn = (F) => { const a = W3.hub.standins.crowd.mesh.instanceMatrix.array, o = (F.block * S.BOXES + 16) * 16; for (let i = 0; i < 16; i++) if (a[o + i] !== 0) return true; return false; };
  const loomF = W3.hub.standins.figureAt('0,60,-5', 0), frameF = W3.hub.standins.figureAt('3,60,-5', 0);
  // a live woman at a loom drawn by the crowd (far): crowned while her snapshot has a crown, bare-headed once it was taken off
  // in a release - her own crown, not the kind's (a stand-in's)
  const W4 = makeWorld({});
  W4.addDev('loom', [0, 60, -5], 0, ['lv']);
  W4.E.onApps({ lv: woman(616) });
  const lv = (crown) => [Object.assign({ id: 'lv', type: 'npc', p: [0.5, 60.625, -4.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'loom', m: 'work', at: [0, 60, -5], f: 0, s: 0 }, name: 'Liv' }, crown ? { crown: [1, 0] } : {})];
  W4.cam.position.set(0.5, 62, 40); W4.cam.lookAt(0.5, 61, -4.5);
  const crownOn4 = () => { const F = W4.hub.standins.figureAt('0,60,-5', 0); if (!F) return null; const a = W4.hub.standins.crowd.mesh.instanceMatrix.array, o = (F.block * S.BOXES + 16) * 16; for (let i = 0; i < 16; i++) if (a[o + i] !== 0) return true; return false; };
  for (let i = 0; i < 40; i++) { if (i % 6 === 0) W4.snap(lv(true)); W4.frame(); }
  const liveCrown = { with: crownOn4(), drawn: W4.hub.standins.drawn.get('0,60,-5:0') || null };
  for (let i = 0; i < 40; i++) { if (i % 6 === 0) W4.snap(lv(false)); W4.frame(); }
  liveCrown.without = crownOn4();
  return { n: IN.seats.length, dyn, dynWalk, bad, sc1, sc2, looks: F1.look.seed, crowns: [!!loomF && crownOn(loomF), !!frameF && crownOn(frameF)], liveCrown };
});

// ================================================================== L. the hub keeps tiles' looks and seat frames
G('tiles', () => {
  const W = makeWorld({});
  const hub = W.hub;
  hub._keepTile('1,2,3', { v: 5, lk: ['A', null] });
  hub._keepTile('1,2,3', { v: 4, lk: ['OLD'] });                         // older: ignored
  hub._keepTile('1,2,3', { v: 6, g: { sc: [[0, 0, 0, 0]] } });          // newer, no looks: the looks kept
  const a = { lk: hub.tileLooks('1,2,3'), g: hub.tileGeom('1,2,3') };
  hub.onDeviceState({ pos: [1, 2, 3], tile: { v: 7, lk: ['B'] } });
  const b = hub.tileLooks('1,2,3');
  hub.onDeviceState({ pos: [1, 2, 3], gone: true });
  const c = hub.tileLooks('1,2,3');
  // a chunk payload: tile index i = ((x & 15) << 4 | (z & 15)) * 128 + y
  const tiles = {}; tiles[String(((5 << 4) | 9) * 128 + 61)] = { type: 'hdev', kind: 'frame', v: 2, lk: ['C'] };
  hub._chunkTiles({ cx: 2, cz: -1, tiles });
  // the manager v2 (devices.js) offers its live KIND entries: a known kind gives its definition, an unknown one nothing
  const kd = HUB.Hollow.prototype.kindDef.call(hub, 'frame');
  return { a, b, c, chunk: hub.tileLooks((2 * 16 + 5) + ',61,' + (-16 + 9)),
    kindDef: kd ? { pose: kd.pose, seats: Array.isArray(kd.seats) ? kd.seats.length : -1 } : null,
    kindNope: HUB.Hollow.prototype.kindDef.call(hub, 'nope') };
});

// ================================================================== M. driven by the manager v2's hook
G('managed', () => {
  NOW = 50;
  const W = makeWorld({});
  const { E, hub, cam, addDev, snap } = W;
  const S = hub.standins;
  // a manager with the hook, driving the crowd as devices.js v2 does: shown devices after their frame (every frame near,
  // every third far with f.dt the time since), hidden ones hide() every frame, broken ones skipped (frozen), removed ones
  // hidden once and gone; flush at the end of its frame
  const FD = { devs: W.devs, frameN: 0, standins: null };
  hub.devices = FD;
  const wired = hub._wireStandins();
  const plain = makeWorld({});
  const plainWired = plain.hub._wireStandins();
  const f = { dt0: 0, dt: 0, t: 0, cam, full: true, tier: 0 };
  const state = new Map(), calls = new Map();
  const tierOf = (dev) => { let st = state.get(dev.key); if (!st) { st = { tier: 0, acc: 0 }; state.set(dev.key, st); } return st; };
  let flushOnly = false;
  const frameM = () => {
    NOW += 1 / 60; cam.updateMatrixWorld(); E.update(1 / 60, cam);
    FD.frameN++; f.dt0 = 1 / 60; f.t = NOW;
    if (!flushOnly) FD.devs.forEach((dev) => {
      const st = tierOf(dev);
      if (st.tier === 'hidden') { S.hide(FD, dev); return; }
      st.acc += f.dt0;
      if (st.tier === 'broken') return;
      if (st.tier === 1 && (FD.frameN + (dev.seed & 3)) % 3) return;
      f.dt = st.acc; st.acc = 0;
      calls.set(dev.key, (calls.get(dev.key) || 0) + 1);
      S.device(FD, dev, f);
    });
    S.flush(FD);
    hub.update(1 / 60, cam);
  };
  const A = addDev('frame', [0, 60, -5], 0, ['n1', 'a'], { seed: 0 });
  const B = addDev('maw', [3, 60, -5], 0, ['b'], { seed: 1 });
  const C = addDev('organ', [6, 60, -5], 0, ['c'], { seed: 2 });
  const Dd = addDev('cocoon', [9, 60, -5], 0, ['d'], { seed: 3 });
  const X = addDev('maw', [12, 60, -5], 0, ['x'], { seed: 0 });
  const Y = addDev('maw', [15, 60, -5], 0, ['y'], { seed: 0 });
  tierOf(B).tier = 1;
  const n1 = { id: 'n1', type: 'npc', p: [0.5, 60.0625, -4.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'frame', m: 'endure', sg: 0, sa: 0, at: [0, 60, -5], f: 0, s: 0 }, name: 'Ada' };
  E.onApps({ n1: woman(111) });
  cam.position.set(4, 61.5, 1.5); cam.lookAt(4, 61, -4.5);
  const viol = [];
  const one = (dev, s, id) => {
    const e = id ? E.map.get(id) : null;
    const live = !!(e && e.model && e.model.group.visible && e.model.group.parent && e.obj.visible !== false);
    const F = S.figureAt(dev.key, s);
    const crowd = !!(F && blockOn(S.crowd, F.block));
    return (live ? 1 : 0) + (crowd ? 1 : 0);
  };
  const look = (tag) => {
    const want = (dev, s, id, n) => { const got = one(dev, s, id); if (got !== n && viol.length < 10) viol.push([tag, dev.kind + ':' + s, got, n]); };
    want(A, 0, 'n1', 1); want(A, 1, null, 1); want(Dd, 0, null, 1);
    if (calls.get(B.key)) want(B, 0, null, 1);                         // (drawn from the manager's first call for it on)
    const st = tierOf(C).tier;
    want(C, 0, null, st === 'hidden' ? 0 : 1);
  };
  const frame0 = S.frame, time0 = S.time;
  let frames = 0;
  const run = (n, tag) => { for (let i = 0; i < n; i++) { if (i % 6 === 0) snap([n1]); frameM(); frames++; look(tag); } };
  run(60, 'shown');
  const callsB = calls.get(B.key), nB = S.figureAt(B.key, 0) ? S.figureAt(B.key, 0).n : -1;
  const callsA = calls.get(A.key), nA = S.figureAt(A.key, 1) ? S.figureAt(A.key, 1).n : -1;
  const liveA = S.drawn.get(A.key + ':0') || null;
  // C hidden: its figure goes at once and its slot is drawn by nobody; shown again: back
  tierOf(C).tier = 'hidden';
  run(1, 'hidden');
  const hid = { fig: !!S.figureAt(C.key, 0) && S.figs.has(C.key + ':0'), drawn: S.drawn.get(C.key + ':0') || null, keysKept: S._keys.has(C.key) };
  run(20, 'hidden');
  tierOf(C).tier = 0;
  run(2, 'shown again');
  const back = S.drawn.get(C.key + ':0') || null;
  // D broken: the manager skips it; its stand-in stays as it was, past the two seconds a device gone silently is given
  tierOf(Dd).tier = 'broken';
  const FD0 = S.figureAt(Dd.key, 0), dn0 = FD0 ? FD0.n : -1;
  run(200, 'broken');
  const FD1 = S.figureAt(Dd.key, 0);
  const frozen = { same: FD0 === FD1 && !!FD1, n: FD1 ? FD1.n - dn0 : -1, drawn: S.drawn.get(Dd.key + ':0') || null };
  // X removed as devices.js removes a device (hide, then out of its map); Y gone from the map without a word
  S.hide(FD, X); W.devs.delete(X.key);
  W.devs.delete(Y.key);
  run(1, 'removed');
  const gone1 = { x: S.drawn.has(X.key + ':0'), y: S.drawn.has(Y.key + ':0') };
  run(130, 'removed');
  const gone2 = { x: S.drawn.has(X.key + ':0'), y: S.drawn.has(Y.key + ':0'), yKeys: S._keys.has(Y.key) };
  // a live woman at a far device the manager hides (past its far tier, on a hidden deck): her own model draws her - never
  // hidden for a crowd that draws nobody there; shown again, the crowd takes her: one figure every frame, hand-overs included
  const Hf = addDev('frame', [0, 60, -45], 0, ['n9'], { seed: 1 });
  const n9 = { id: 'n9', type: 'npc', p: [0.5, 60.0625, -44.5], yaw: 0, anim: 'idle', pose: 'hold', hold: { k: 'frame', m: 'endure', sg: 0, sa: 0, at: [0, 60, -45], f: 0, s: 0 }, name: 'Nia' };
  E.onApps({ n9: woman(999) });
  const hf = { shown: {}, hidden: {}, back: {}, zero: [], two: [] };
  const runH = (n, tag) => {
    for (let i = 0; i < n; i++) {
      if (i % 6 === 0) snap([n1, n9]);
      frameM(); frames++;
      const e9 = E.map.get('n9'), F9 = S.figureAt(Hf.key, 0);
      const live = !!(e9 && e9.model && e9.model.group.visible && e9.model.group.parent && e9.obj.visible !== false), crowd = !!(F9 && blockOn(S.crowd, F9.block));
      if (e9 && !live && !crowd && hf.zero.length < 5) hf.zero.push([tag, i]);
      if (live && crowd && hf.two.length < 5) hf.two.push([tag, i]);
      if (i >= n - 10) { const src = live ? 'live' : crowd ? 'crowd' : 'none'; hf[tag][src] = (hf[tag][src] || 0) + 1; }
    }
  };
  runH(40, 'shown');
  tierOf(Hf).tier = 'hidden';
  runH(30, 'hidden');
  tierOf(Hf).tier = 0;
  runH(30, 'back');
  // frames with no shown device: flush alone moves the crowd's frame on
  flushOnly = true;
  const fr0 = S.frame;
  for (let i = 0; i < 5; i++) { frameM(); frames++; }
  const flushFrames = S.frame - fr0;
  flushOnly = false;
  run(3, 'after');
  return { wired, managedFlag: S.managed, hook: FD.standins === S, plainWired, plainManaged: plain.hub.standins.managed, viol, errors: S.errors,
    frames, advanced: S.frame - frame0, timeGone: S.time - time0, callsA, nA, callsB, nB, liveA, hid, back, frozen, gone1, gone2, flushFrames, hf };
});

console.log(JSON.stringify(out));
"""


# ---------------------------------------------------------------------------------------------- the reference derivation
# CLIENT 4.1's table, the server's G-1 contract: the tile look of a woman from her appearance and the clothes registry
DRESSY = {"dress", "robe", "gown"}
LONG = {"floor", "ankle", "shin"}
SHORT_DRESS = {"knee", "thigh"}
SHORTS = {"short", "hot", "mini", "knee"}


def hair_length(style):
    s = style if isinstance(style, str) else ""
    if s.startswith("long_") or s == "hime" or "braid" in s:
        return 3
    if s.startswith("bob") or s in ("shoulder", "layered"):
        return 2
    if s in ("crew", "pixie", "buzz", "bald", "receding"):
        return 0
    return 1


def reference_look(app, clothes):
    hexre = re.compile(r"^#?[0-9a-fA-F]{6}$")

    def col(inst):
        c = inst.get("col") if isinstance(inst, dict) else None
        return c.lstrip("#").lower() if isinstance(c, str) and hexre.match(c) else None

    def shape(inst):
        k = inst.get("k") if isinstance(inst, dict) else None
        key = k.split(":")[1] if isinstance(k, str) and ":" in k else None
        return (clothes.get(key) or {}).get("shape") or {} if key else {}

    def sleeves(sh):
        if sh.get("sleeveless"):
            return 0
        v = sh.get("sleeve", sh.get("sleeves"))
        return 0 if v == "none" else 1 if v in ("short", "puff") else 2

    o = app.get("outfit") or {}
    skin = app["skin"].lstrip("#").lower()
    hair = app["hair"].lstrip("#").lower()
    hl = hair_length((app.get("hairstyle") or {}).get("style"))
    top, sl = "6b6458", 2
    for slot in ("jacket", "outer_top", "inner_top"):
        if col(o.get(slot)):
            top, sl = col(o[slot]), sleeves(shape(o[slot]))
            break
    bot, bk = "4a4038", 0
    ot = o.get("outer_top")
    os_ = shape(ot) if ot else {}
    if col(ot) and (os_.get("kind") in DRESSY or os_.get("length") in LONG):
        bot, bk = col(ot), 1 if os_.get("length") in SHORT_DRESS else 2
    elif col(o.get("outer_bottom")):
        ob = o["outer_bottom"]
        bs = shape(ob)
        bot = col(ob)
        if bs.get("kind") == "skirt":
            bk = 2 if bs.get("length") in LONG else 1
        elif bs.get("kind") == "overalls":
            bk = 0
        else:
            bk = 1 if bs.get("length") in SHORTS else 0
    elif col(o.get("inner_bottom")):
        bot = col(o["inner_bottom"])
    shoe = col(o.get("feet_outer")) or "2a2420"
    h = max(140, min(200, int(math.floor(app["h"] * 100 + 0.5))))
    b = max(-3, min(3, int(math.floor(max(-3.0, min(3.0, (app.get("fat", 0.2) - 0.2) * 8 + app.get("build", 0))) + 0.5))))
    seed = abs(int(app.get("seed", 0))) % 100000
    return "a:%s:%s:%d:%s:%d:%s:%d:%s:%03d:%d:%d" % (skin, hair, hl, top, sl, bot, bk, shoe, h, b, seed)


def make_people(n):
    """Women from the server's own generator, dressed from their wardrobes (every outfit), and the clothes registry."""
    from sentient.life.npc import make_npc, NPC
    from sentient.items import clothing as C
    rng = random.Random(1907)
    apps = []
    cultures = ["neo", "elder", "hearth", "frost", "stone", "verdant"]
    for i in range(n):
        d = make_npc(rng, "w%d" % i, None, None, culture=cultures[i % len(cultures)], sex="f", age=20 + (i * 7) % 40, wealth_tier=1 + i % 3)
        npc = NPC(d)
        wardrobe = d.get("wardrobe") or {}
        names = sorted(k for k, v in wardrobe.items() if isinstance(v, dict))
        if names:
            npc.outfit = wardrobe[names[i % len(names)]]
        apps.append(npc.appearance())
    return apps, C.client_templates()


def server_seats():
    """The server's own seats for the 14 v1 kinds' holding slots: every facing, every slot, three heights (Kind.body_at) -
    and the dynamo's where the server really seats its walkers: on the walker cells of real v1 blueprints (hive_gen, every
    size, through Devices.make in every rotation - body_at's `walk` branch; every generated dynamo has them)."""
    from sentient.hollow import devices as D, hive_gen
    from sentient.build.blueprint import rotate_xz
    D.load_kinds()

    class N:
        def __init__(self, h):
            self.phen = {"height": h}
    rows = []
    a = [10, 60, 20]
    for kind, slots in (("berth", 1), ("frame", 1), ("cocoon", 1), ("loom", 1), ("memory", 1), ("cradle", 1), ("organ", 1),
                        ("maw", 1), ("echo", 1)):
        for f in range(4):
            for slot in range(slots):
                for h in ((1.5, 1.67, 1.85) if kind == "berth" else (1.67,)):
                    p, yaw = D.KINDS[kind].body_at({"a": list(a), "f": f, "kind": kind, "id": "t"}, slot, N(h))
                    rows.append([kind, a, f, slot, h, [p[0], p[1], p[2], yaw], False])

    class Hive:
        # (a stand-in for Devices as make() uses it: the clock, framework v2's spec copy - WP-20 - and the tile's g, which
        # this section does not read - it proves the body frames make() writes, dev["body"])
        _spec_v2 = staticmethod(D.Devices._spec_v2)

        def _now(self):
            return 0.0

        def geometry(self, hive, dev):
            return {}
    for size in ("small", "medium", "large"):
        plan = hive_gen.build_hive(7, "harvest", size)
        w, d = plan["w"], plan["d"]
        for rot in range(4):
            def to_world(x, y, z, rot=rot):
                rx, rz = rotate_xz(x, z, w, d, rot)
                return 1000 + rx, 40 + y, 2000 + rz
            for spec in plan["devices"]:
                if spec.get("kind") != "dynamo":
                    continue
                dev = D.Devices.make(Hive(), {"id": "h"}, spec, to_world, rot)
                for slot, b in enumerate(dev["body"]):
                    rows.append(["dynamo", list(dev["a"]), dev["f"], slot, 1.67, list(b), bool(dev.get("walk"))])
    return rows


def main():
    t0 = time.time()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    seed = int(os.environ.get("FUZZ_SEED", "20261218")) & 0xffffffff
    print("     fuzz seed %d (FUZZ_SEED to repeat)" % seed)
    apps, clothes = make_people(240)
    want = [[a, reference_look(a, clothes)] for a in apps]
    seats = server_seats()
    tmp = tempfile.mkdtemp(prefix="hollow_standins_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        counted = "file://" + os.path.join(tmp, "three_counted.mjs").replace("\\", "/")
        for sub in ("", "hollow", "weapons"):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            src = os.path.join(ROOT, "web", "js", sub)
            for name in os.listdir(src):
                if not name.endswith(".js"):
                    continue
                with open(os.path.join(src, name), "r", encoding="utf-8") as f:
                    txt = f.read()
                if sub == "" and name == "models.js":
                    txt = MODELS_STUB
                with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                    f.write(txt.replace("from 'three'", "from '%s'" % counted))
        with open(os.path.join(tmp, "three_counted.mjs"), "w", encoding="utf-8") as f:
            f.write(COUNTED_THREE % (three, three))
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(RUN_JS)
        with open(os.path.join(tmp, "in.json"), "w", encoding="utf-8") as f:
            json.dump({"seed": seed, "apps": want, "clothes": clothes, "seats": seats}, f)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), "file://" + tmp.replace("\\", "/"), os.path.join(tmp, "in.json")],
                           capture_output=True, text=True, timeout=300, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the crowd ran in Node (%s)" % (r.stderr.strip()[-1500:] or r.stdout.strip()[-1500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    def part(name):
        v = res.get(name)
        if not isinstance(v, dict) or "err" in v:
            check(False, "%s ran (%s)" % (name, (v or {}).get("err", "missing")[:1200] if isinstance(v, dict) else v))
            return None
        return v

    # A. looks
    L = part("looks")
    if L:
        R = L["R"]
        check(R["n"] == 2000 and not R["thrown"], "parseLook over 2000 fuzzed strings never throws (%d strings: %d well formed, %d not; thrown %s)"
              % (R["n"], R["good"], R["defaults"], R["thrown"][:3]))
        check(R["good"] >= 600 and not R["goodWrong"], "every well-formed look parses to its fields, its height clamped to 140..200 cm (%s)" % (R["goodWrong"][:3] or "all"))
        check(R["defaults"] >= 1000 and not R["badNotDefault"], "anything malformed is the default look (skin c9a27e, top 6b6458, bottom 4a4038, 165 cm), "
              "its seed from the slot (%s)" % (R["badNotDefault"][:2] or "all"))
        s = L["seeds"]
        check(s[0] != s[1] and s[0] == s[2], "two empty slots are two different default women; the same slot is always the same one (%s)" % s)
        check(L["same"] and L["trips"] >= 150 and not L["tripBad"] and L["clamp"] == [140, 200],
              "a look is made once per string (the same object again), written back it is the same string (%d round trips), heights clamped (%s)"
              % (L["trips"], L["clamp"]))
    B = part("lookOfApp")
    if B:
        check(B["n"] >= 200 and not B["bad"], "lookOfApp gives the reference derivation's string for %d generated women in every outfit (%s)" % (B["n"], B["bad"][:3] or "all"))
        check(all(v is True for v in B["junkOk"]), "junk appearances never throw and give a well-formed look (%s)" % B["junkOk"])
    # C. the garment rule
    C = part("garment")
    if C:
        R = C["R"]
        check(R["n"] == 2000 and not R["skinOnTorso"], "for 2000 looks (top or bottom her very skin tone in 2 of 5) the torso, waist and hips are never drawn in her skin colour (%s)"
              % (R["skinOnTorso"][:2] or "none"))
        check(not R["tooNear"] and R["minDist"] >= C["min"] >= 96, "... and never in a colour that reads as skin: at least %d apart in colour (closest %d; %s)"
              % (C["min"], R["minDist"], R["tooNear"][:2] or "none"))
        check(not C["bufSkin"], "in the crowd's own buffers too: a woman in a top and skirt of her own skin tone shows garment colours on her torso, waist and hips")
        check(not R["limbWrong"] and R["limbBoxes"] > 10000, "every box CLIENT 4.2 draws in a garment is that garment as drawn on the torso or the hips - the "
              "sleeves by SL (above the split too), the thighs, the shins by BK; only what the table leaves bare is skin (%d garment parts; %s)"
              % (R["limbBoxes"], R["limbWrong"][:2] or "all"))
        check(not R["limbNear"] and R["limbMin"] >= C["min"], "... so no garment part of a limb reads as skin either: at least %d apart (closest %d; %s)"
              % (C["min"], R["limbMin"], R["limbNear"][:2] or "none"))
        bl = C["bufLimbs"]
        check(len(bl) == 4 and all(b["mismatch"] == 0 and b["minD"] >= C["min"] / 255.0 - 1e-6 for b in bl),
              "in the GPU buffers: women in trousers, a long dress or long sleeves of their own skin tone wear the garment's drawn colour on every "
              "garment part of their limbs, never a bare-looking limb under a band of cloth (%s)" % bl)
        check(C["changed"] == 0, "a figure's colours never change with what a device does to her: 120 frames of fever and drain, %d colour values changed" % C["changed"])
    # F. faces
    Fc = part("faces")
    if Fc:
        R = Fc["R"]
        check(R["n"] > 1000 and not R["echoOpen"], "the Echo's stand-ins never wear the open-mouthed face, in any mode or lids (%d faces worked out; %s)"
              % (R["n"], R["echoOpen"][:3] or "none"))
        check(not R["closedOpen"] and not R["fearWrong"], "the face follows her state: eyes closed when her lids are below %.2f, the afraid face only in "
              "the modes of fear, never from her seed (%s %s; faces %s)" % (Fc["lidsAt"], R["closedOpen"][:2], R["fearWrong"][:2], R["counts"]))
        check(Fc["reg"] == {"shut": 1, "open": 3}, "a registered pose that shuts her face (shut: as the echo's) never wears the afraid face (%s)" % Fc["reg"])
        live = res.get("shutLive")
        check(live == [["worried", 0.9], ["content", 0.5], ["neutral", 0], ["curious", 0.6], ["uneasy", 0.7], None, []],
              "... nor does the live figure: what she feels, the pose's own face and the hum's with a closed mouth; without shut the face is hers (%s)" % (live,))
        be, bf = Fc["bufs"]["echo"], Fc["bufs"]["frame"]
        check(len(be) == 32 and all(v != ["none"] and len(v) == 1 and v[0] != 3 for v in be.values()),
              "in the crowd's buffers: eight echo stand-ins of eight seeds wear one face per mode, never the open-mouthed one, in all 32 modes (%s)"
              % {m: v for m, v in be.items() if len(v) != 1 or v[0] == 3 or v == ["none"]})
        check(bf.get("panic") == [3] and bf.get("doze") == [2] and bf.get("watch") == [0] and bf.get("despair") == [1] and all(len(v) == 1 for v in bf.values()),
              "a frame's stand-ins follow their mode: afraid in panic, eyes closed dozing, at rest watching, uneasy in despair - the same for every seed (%s)"
              % {m: bf.get(m) for m in ("panic", "doze", "watch", "despair")})
        check(Fc["colourWrites"] == 0, "a mode change rewrites the face alone: the colours never (%d colour rewrites over 32 mode changes)" % Fc["colourWrites"])
        lf = Fc["liveFaces"]
        check(all(v is not None and v[0] == "crowd" for v in lf.values()) and all(v[1] != 3 for v in lf.values()) and lf["doze"][1] == 2,
              "a live echo captive drawn far by the crowd wears her own mode's face, never the open-mouthed one, even in panic or terror (%s)" % lf)
    # D. poses
    D = part("poses")
    if D:
        check(not D["bad"], "every v1 stand-in kind poses in all 32 modes and unknown ones x struggle and sag 0 or 1 with finite joints (%s)" % (D["bad"][:3] or "all"))
        T = D["tall"]
        standing = ["frame", "cocoon", "organ", "maw", "dynamo"]
        check(all(abs(T[k]["head"] - T[k]["H"]) < 0.12 for k in standing),
              "standing stand-ins stand as tall as their look (head's top over the soles: %s)" % {k: (T[k]["head"], T[k]["H"]) for k in standing})
        check(T["berth"]["span"] < 0.45 and T["cradle"]["span"] < 0.6 and all(T[k]["thigh"] < 0.15 for k in ("loom", "memory", "echo"))
              and all(T[k]["thigh"] > 0.25 for k in ("frame", "maw", "organ")),
              "lying and curled stand-ins lie low (spans %s); seated ones sit, thighs about level (%s); standing ones' thighs hang"
              % ({k: T[k]["span"] for k in ("berth", "cradle")}, {k: T[k]["thigh"] for k in ("loom", "memory", "echo", "frame")}))
        check(D["pointForms"] < 1e-9, "the body accessor takes CLIENT 6's point(joint, [x, y, z], out) and point(joint, x, y, z, out) alike (%.1e m)" % D["pointForms"])
    # E. one source per slot
    E = part("sources")
    if E:
        check(not E["viol"] and not E["errors"], "every occupied slot drawn by exactly one figure every frame, empty slots by none (%s)" % (E["viol"][:4] or "no violation"))
        print("     sources by phase: %s" % E["log"])
        check(E["s2"].get("crowd", 0) == 30, "in the snapshot before her look has come: the crowd, from her live hold (%s)" % E["s2"])
        check(E["s3"].get("live", 0) == 40, "her look came: her model, built and posed in the same frame, takes over with no frame without her (%s)" % E["s3"])
        check(E["s3b"].get("live", 0) == 40 and E["s4"].get("crowd", 0) >= 35 and E["s5"].get("crowd", 0) == 40 and E["s6b"].get("live", 0) == 20,
              "hysteresis both ways: backing away to between her kind's crowd radius and +4 m her model still draws her; past the radius + 4 m the "
              "crowd does; back between, still the crowd; within the radius her model again (R %s m: between from near %s, far %s, between from far %s, "
              "near %s)" % (E["R"], E["s3b"], E["s4"], E["s5"], E["s6b"]))
        fr = E["free"]
        check(all(fr[k] and fr[k]["frames"] == 20 and fr[k]["ok"] == 20 for k in ("near", "far", "back")),
              "slung behind an alien or lifted in a harrow-ship's beam (holds with no device: nothing the crowd draws) her own model draws her near, "
              "at 40 m and near again - never hidden for the crowd; a woman whose device's tile has not caught up with her snapshot yet is drawn by "
              "exactly one figure all the while (near %s, far %s, back %s)" % (fr["near"], fr["far"], fr["back"]))
        check(fr["far"] and fr["far"]["lagCrowd"] and fr["far"]["lagDrawn"] == "crowd" and fr["near"] and fr["near"]["lagLive"] and fr["back"]["lagLive"],
              "... far, the crowd draws her in the slot her snapshot names though the tile lists nobody there; near, her model (far %s)" % fr["far"])
        check(E["s7"].get("standin", 0) == 30 and E["s8"].get("null", 0) == 20, "gone from the snapshot: the tile's stand-in; the slot empty: nothing (%s, %s)" % (E["s7"], E["s8"]))
        h = E["hidden"]
        check(h["deck"] and h["unbuilt"] and h["shown"], "a hidden deck's device and an unbuilt device pose no stand-ins; a shown one does (%s)" % h)
        d2 = E["d2"]
        check(d2["far"].get("crowd", 0) == 40 and d2["near again, settled"].get("live", 0) == 20 and d2["nobody live"].get("live", 0) == 30,
              "the dynamo's walker likewise: her model near, the crowd far; its second slot the tile's stand-in, its empty third nothing (%s)" % d2)
    # G. carried
    G_ = part("carried")
    if G_:
        check(G_["worst"] < 0.001 and G_["worstYaw"] < 1e-6 and G_["label"] < 0.001, "a carried hold places her at its moving slot frame: %.5f m, yaw %.1e, her name tag with her (%.5f m)"
              % (G_["worst"], G_["worstYaw"], G_["label"]))
        check(G_["back"] < 0.01, "the device not built: her snapshot's place again (%.4f m)" % G_["back"])
        st = G_["standins"]
        check(st["seen"] == 220 and st["drawn"] == "standin" and st["worst"] < 0.001 and st["yaw"] < 1e-5 and st["root"] < 0.001,
              "a carried kind's stand-ins ride it too: each figure at its slot's moving frame every frame it is posed (%.5f m, yaw %.1e), her "
              "body on it (%.5f m; %d figure frames)" % (st["worst"], st["yaw"], st["root"], st["seen"]))
    # H. kicks and extras
    H = part("kicks")
    if H:
        x = H["extras"]
        check(x["u"] == 0.42 and x["tmp"] == 0.9 and x["m"] == "endure" and x["model"] == 0.42,
              "the device's per-slot extras reach her composed hold and her model, the snapshot's own fields win (%s)" % x)
        check(H["fascOk"] is False and "fasc" not in H["kicks"] and H["joltOk"] is True, "no fasciculation kick (audit E3: refused); the arc's jolt is one (%s)" % H["kicks"])
        ka = H["ka"]
        check(ka[0][0] == "jolt" and 0 <= ka[0][1] < 0.1 and ka[5][0] == "jolt" and ka[6][0] is None and all(ka[i][1] < ka[i + 1][1] for i in range(5)),
              "a kick lasts 3 s in her hold with its age, then goes (%s)" % ka)
        check(H["afterDrop"].get("u") is None and H["afterDrop"].get("tmp") == 0.5, "an extra the device drops is gone from her hold (%s)" % H["afterDrop"])
        cp = H["cap"]
        check(cp["launch"][0] == "launch" and cp["launch"][1] < 0.1 and cp["reroute"][0] == "launch" and cp["reroute"][1] > 1.9
              and cp["dockAt"] is not None and 4.9 < cp["dockAt"] < 5.15 and cp["dock2"] is not None and 3.9 < cp["dock2"] < 4.15
              and cp["dock3"] is None and cp["docksLeft"] == 0,
              "a capsule with her in it: 'launch' as it leaves, a reroute launches nothing and moves its arrival, 'dock' when it arrives - dur "
              "on, 4..25 s (integration 3.5); a trip of no length docks nobody (%s)" % cp)
        check(H["nAt"] == 2 and H["standinKick"] == ["start", "start"] and H["arc"] == "jolt",
              "kickAt reaches the live occupant and a device's stand-in; the arc's fx kicks its device's occupants (%s, %s, %s)" % (H["nAt"], H["standinKick"], H["arc"]))
        check(H["pace"] == [[0.4, 0.4], [None, None]], "the pace a machine gives (hx.sp) is her walk, live or a stand-in (%s)" % H["pace"])
        al = H["also"]
        check(al["before"] == [None, None] and al["live"] == "jolt" and al["standin"] == "jolt"
              and al["kicked"] == ["9,66,-9 null jolt", "0,60,-6 null jolt", "3,60,-6 null jolt"],
              "one arc at two devices (also): everybody in both flinches, each device once (%s)" % al)
    # N. labels
    N = part("labels")
    if N:
        check(N["crowd"] and N["drawn"] == "crowd" and N["R"] == 20 and N["n"] == 48 and N["shown"] == 48 and N["placed"] == 48,
              "a captive the crowd draws (a berth at %.1f m: its crowd radius %s m + 4) keeps her speech bubble every frame it is wanted, never "
              "flickering with her model's 8th-frame update (%d of %d frames shown, %d placed)" % (N["dist"], N["R"], N["shown"], N["n"], N["placed"]))
    # O. on her way to a station in its capsule
    O = part("awaited")
    if O:
        there, away = [False, True, True, True], [True, False, False, True]
        O = O["rows"]
        check(O == [[0, 0] + there, [0, 1] + away, [1, 1] + there, [0, 1] + away, [2, 1] + there, [0, 2] + there],
              "a rider whose trip this browser was never told of is not seen in her station's bare cradle while its tile says she is under way (dock 0, who 1), "
              "live or a stand-in; she is there once it has docked, and nobody else is hidden ([dock, who, riding, she, a stand-in, one elsewhere]: %s)" % O)
    # I. allocation, one draw, the cap
    I = part("alloc")
    if I:
        check(I["figs"] >= 100, "a factory floor of stand-ins: %d figures posing" % I["figs"])
        check(I["threeMade"] == 0 and I["arrays"] == 0, "600 frames make no THREE object (%d) and no typed array (%d)" % (I["threeMade"], I["arrays"]))
        # CLIENT 0.4 / 11.1 #4: 256 bytes a frame for the whole of DeviceVisuals.update - the crowd's 120 figures of ten kinds take
        # at most 96 of it (median; 160 on average). (A process that runs nothing else measures about 2 bytes a frame either way;
        # this suite, after its other sections, a little more: the many objects it made earlier leave some property loads generic)
        check(I["median"] <= 96 and I["perFrame"] <= 160 and I["samples"] >= 300,
              "the JS heap grows by at most 96 bytes a frame for a floor of %d posing figures of ten kinds once warm - well within CLIENT 0.4's "
              "256 for the whole device frame: %.0f bytes a frame (median; %.0f mean; %d frames measured; the measurement's own %.0f taken off)"
              % (I["figs"], I["median"], I["perFrame"], I["samples"], I["base"]))
        mg = I["managed"]
        check(mg["managed"] and mg["figs"] == I["figs"] and mg["threeMade"] == 0 and mg["arrays"] == 0 and not mg["errors"]
              and mg["median"] <= 96 and mg["perFrame"] <= 160 and mg["samples"] >= 300,
              "driven by a manager's hook (half the floor far, posed every third frame): %.0f bytes a frame for %d figures (median; %.0f mean; "
              "the test's own driver, %.0f, taken off), no THREE object, no typed array" % (mg["median"], mg["figs"], mg["perFrame"], mg["own"]))
        check(I["oneMesh"] and I["meshesInScene"] == 1 and I["count"] == I["high"] * I["boxes"] and I["cap"] == 256,
              "every figure is one InstancedMesh: one draw (%d boxes drawn, %d meshes in the scene; at most %d figures)" % (I["count"], I["meshesInScene"], I["cap"]))
        check(I["capFigs"] == 4 and I["capErr"] is None, "more occupied slots than the crowd holds: as many as fit are drawn, never an error (%s, %s)" % (I["capFigs"], I["capErr"]))
    # J. moods
    J = part("moods")
    if J:
        check(J["det"] and J["changesOff"] == 0, "a stand-in's mood is the same for the same moment and changes only every 40-90 s (%d women changed sooner)" % J["changesOff"])
        check(J["worstTogether"] <= J["N"] * 0.1, "staggered: at most %d of %d women change their mood within the same half second" % (J["worstTogether"], J["N"]))
        check(J["samePeriods"] == [47] and J["samePeriodTogether"] <= 6,
              "... even women whose choices last the same time (60 seeds of one 47 s period): each epoch offset by her seed, at most %d of them "
              "change within the same half second" % J["samePeriodTogether"])
        c = J["counts"]
        check(0.08 < c.get("despair", 0) / J["N"] < 0.22 and 0.04 < c.get("listen", 0) / J["N"] < 0.16 and c.get("endure", 0) > J["N"] * 0.6,
              "the default table's mix is honoured (despair 15 %%, listen 10 %%, endure the rest: %s)" % c)
        check(J["nightDoze"] > J["N"] * 0.3 and J["off"] == "slump" and J["junk"][0] == "endure" and J["junk"][1] in ("endure", "despair", "listen")
              and J["junk"][2] in ("walk", "despair", "listen") and min(J["periods"]) == 40 and max(J["periods"]) == 89,
              "night moods by night, a stopped device's mood, junk tables harmless, periods 40-89 s (%s)" % J)
    # K. seats
    K = part("seats")
    if K:
        check(K["n"] >= 60 and K["dyn"] >= 36 and K["dynWalk"] == K["dyn"] and not K["bad"],
              "the 14 v1 kinds' stand-in seats agree with where the server seats them for every facing, slot and height - body_at, and the "
              "dynamo's walkers on their blueprint's walker cells (hive_gen in every size through Devices.make in every rotation: %d of its "
              "seats, %d on walker cells) - %d seats; %s" % (K["dyn"], K["dynWalk"], K["n"], K["bad"][:3] or "all within 2 cm and 0.02 rad"))
        a1, a2 = K["sc1"], K["sc2"]
        check(all(abs(x - y) < 1e-5 for x, y in zip(a1, [0.75, 60.3, -5.9, 1.0])), "the tile's seat frames (g.sc) win (%s)" % a1)
        want2 = [4.5 + 1 * math.cos(-math.pi / 2) + (-0.3) * math.sin(-math.pi / 2), 60.5, -5.5 - 1 * math.sin(-math.pi / 2) + (-0.3) * math.cos(-math.pi / 2), -math.pi / 2 + math.pi / 2]
        check(all(abs(x - y) < 1e-5 for x, y in zip(a2, want2)), "a kind's own seats are turned by its facing (%s vs %s)" % (a2, want2))
        check(K["looks"] == 9 and K["crowns"] == [True, False], "the tile's look reaches the stand-in; the loom's stand-in wears its crown, the frame's does not (%s)" % K["crowns"])
        lc = K["liveCrown"]
        check(lc["drawn"] == "crowd" and lc["with"] is True and lc["without"] is False,
              "a live woman at a loom drawn by the crowd wears a crown only while her own snapshot has one - bare-headed once it is taken off, "
              "whatever the kind's stand-ins wear (%s)" % lc)
    # L. tiles
    T = part("tiles")
    if T:
        check(T["a"] == {"lk": ["A", None], "g": {"sc": [[0, 0, 0, 0]]}} and T["b"] == ["B"] and T["c"] is None and T["chunk"] == ["C"]
              and T["kindDef"] == {"pose": "frame", "seats": 1} and T["kindNope"] is None,
              "the hub keeps tiles' looks and seat frames, newest first, from states and chunk payloads; a kind's definition comes from "
              "the manager v2 (the frame's: pose frame, one seat), an unknown kind has none (%s)" % T)

    # M. driven by the manager's hook
    M = part("managed")
    if M:
        check(M["wired"] and M["managedFlag"] and M["hook"] and M["plainWired"] is False and M["plainManaged"] is False,
              "a manager with the stand-ins hook drives the crowd (devices.standins = the crowd); today's manager without it: the crowd drives itself")
        check(not M["viol"] and not M["errors"] and M["liveA"] == "live",
              "driven by the hook: every occupied slot of a shown device drawn by exactly one figure every frame, the frames the far cadence skips "
              "included, the live woman by her model (%s)" % (M["viol"][:4] or "no violation"))
        check(M["advanced"] == M["frames"] and abs(M["timeGone"] - (M["frames"] - 5) / 60.0) < 1e-6 and M["flushFrames"] == 5,
              "one crowd frame per manager frame, however many devices it shows; its clock on by the manager's frame time (%d frames, %d crowd "
              "frames, %.4f s; flush alone %d frames, its clock still)" % (M["frames"], M["advanced"], M["timeGone"], M["flushFrames"]))
        check(M["nA"] == M["callsA"] and M["nB"] == M["callsB"] and 18 <= M["callsB"] <= 21 and M["callsA"] == 60,
              "posed on the manager's calls: near every frame (%d of %d), far on each of its every-third calls (%d of %d)" % (M["nA"], M["callsA"], M["nB"], M["callsB"]))
        h = M["hid"]
        check(not h["fig"] and h["drawn"] is None and not h["keysKept"] and M["back"] == "standin",
              "hide(): the device's figures go at once and its slots are drawn by nobody; shown again, its stand-in is back (%s, %s)" % (h, M["back"]))
        fz = M["frozen"]
        check(fz["same"] and fz["n"] == 0 and fz["drawn"] == "standin", "a broken device the manager skips keeps its stand-in as it was, unposed, for 200 frames (%s)" % fz)
        hf = M["hf"]
        check(not hf["zero"] and not hf["two"] and hf["shown"].get("crowd") == 10 and hf["hidden"].get("live") == 10 and hf["back"].get("crowd") == 10,
              "a live woman at a far device the manager hides (past its far tier, a hidden deck) is drawn by her own model - never hidden for a "
              "crowd that draws nobody there; shown again, the crowd takes her: one figure every frame, the hand-overs included (%s)" % hf)
        g1, g2 = M["gone1"], M["gone2"]
        check(not g1["x"] and g1["y"] and not g2["x"] and not g2["y"] and not g2["yKeys"],
              "a device removed with hide() lets its stand-in go at once; one gone from the manager's map without a word, after two seconds (%s, %s)" % (g1, g2))

    print("\n%d checks failed" % len(FAILS) if FAILS else "\nALL OK", "in %.1f s" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
