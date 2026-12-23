"""The Hollow devices' shaders in a real browser (CLIENT 11.2; plan WP-10): headless Chromium on SwiftShader, the page
serving web/ as the galleries do, every device program compiled and drawn:

  * every kind of the tree through DeviceVisuals on materials v2 (occupied, near and far), the warm-up scene of every
    program form compiled with renderer.compileAsync, and every part of the library drawn with the material it is
    made for (lit, the BREATHE / PERI / SKIN / SWAY / GROW / BATCH variants, glass and membranes in both passes, fluids,
    veins, glyph bands and plaques, haze, corona, filaments, the crowd's boxes, points);
  * no shader fails to compile or link, gl.getError() is 0 after every phase, and every device material and variant
    makes at most 32 programs in all;
  * every kind covers pixels near (its group shown against hidden), its draws and triangles printed; each part covers
    pixels where it is drawn; a glyph plaque draws its own token (two tokens, two pictures); a vessel's fluid shows
    nothing above its level; a coral shows only what has grown; a stand-in's face darkens her head's front; a vein's
    travelling front keeps the light rule whatever it is asked (its strength and width clamped in the shader);
  * the world's terrain shader with the living-hall uniforms (world.js, CLIENT 3.9: WP-25): a lit face of chunk geometry
    on the chunk material compiles with them; inside the hive's box a deck's failing power darkens its block light - each
    deck by its own power (the bounds in uHiveY choose it) - the beat brightens the flesh layers' veins and leaves stone
    alone, the lamps breathe with the Lung (+/-5 %), nothing changes above the surface's band or with the effect off,
    and one frame's step of the effect (0.02) changes a pixel by at most a few levels.

    python tests/test_hollow_shaders.py [--kinds <key>[,<key>]]     (these kinds alone: near, far, compiled, covering pixels)
    (~ 40 s; Node.js and Playwright's Chromium, else a skip line)
"""
import json
import os
import shutil
import socket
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


PAGE_JS = r"""
import * as THREE from 'three';
import * as B from '/js/hollow/biomech.js';
import * as M from '/js/hollow/bmat.js';
import { DeviceVisuals, DEVICE_KINDS, V1_KINDS, kindMeta } from '/js/hollow/devices.js';
import { glyphLine } from '/js/hollow/panel_math.js';
import { makeChunkMaterials } from '/js/world.js';

export async function run(reg, only) {
  const out = { errs: [], gl: [] };
  const canvas = document.getElementById('g');
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); renderer.setSize(320, 240, false);
  renderer.debug.checkShaderErrors = true;
  renderer.debug.onShaderError = (gl, program, vs, fs) => out.errs.push([gl.getProgramInfoLog(program), gl.getShaderInfoLog(vs), gl.getShaderInfoLog(fs)].filter(Boolean).join(' | ').slice(0, 900));
  const gl = renderer.getContext();
  const glErr = (phase) => { const e = gl.getError(); if (e) out.gl.push([phase, e]); };

  // ---------------------------------------------------------------- 1. every kind of the tree through DeviceVisuals
  const H = 128, idx = (x, y, z) => ((((x & 15) << 4) | (z & 15)) * H) + y;
  const chunks = new Map();
  const world = { chunks, listeners: [],
    ensure(x, z) { const k = (x >> 4) + ',' + (z >> 4); if (!chunks.has(k)) chunks.set(k, { cx: x >> 4, cz: z >> 4, ids: new Uint16Array(16 * 16 * H), meta: new Uint8Array(16 * 16 * H), tiles: {} }); return chunks.get(k); },
    chunk(cx, cz) { return chunks.get(cx + ',' + cz); },
    get(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.ids[idx(x, y, z)] : -1; },
    getMeta(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.meta[idx(x, y, z)] : 0; },
    getTile(x, y, z) { const c = chunks.get((x >> 4) + ',' + (z >> 4)); return c ? c.tiles[String(idx(x, y, z))] || null : null; },
    lightAt() { return [2, 12]; },
    put(x, y, z, id, meta = 0, tile = null) { const c = world.ensure(x, z), i = idx(x, y, z); c.ids[i] = id; c.meta[i] = meta; if (tile) c.tiles[String(i)] = tile; } };
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(60, 320 / 240, 0.05, 400);
  const game = { scene, camera, world, reg, renderer, entities: { map: new Map() }, admin: { cut: Infinity, cutAt() { return Infinity; } },
    ui: { find() { return null; } }, player: { pos: [0, 40, 0], dead: false }, link: { send() {} }, audio: null, on() { return () => {}; } };
  const idOf = (n) => reg.blocks.findIndex((b) => b && b.name === n);
  const ST = { berth: { fog: 0.7, on: 1 }, frame: { gem: 0.6, gk: 'gem_emerald', flow: 0.8, on: 1 }, cocoon: { grow: 0.7, cr: 7 }, cradle: { on: 1 }, organ: { hum: 0.75, n: 3 },
    dynamo: { spin: 0.6, n: 3 }, maw: { busy: 1 }, echo: { on: 1 }, memory: { on: 1, img: ['town', 'face'] }, vine: { pods: 0.8 }, skinvat: { grow: 0.6 }, loom: { on: 1 } };
  const placed = [], made = new Map();                       // (made: program -> the kind that first drew with it)
  // (the 14 of v1 4 m apart as ever; every other kind on the tree - a machine may be 20 m long - 40 m from the next, in its
  // own demo state; with --kinds those named and nothing else)
  let nx = 2;
  DEVICE_KINDS.filter((k) => !only || only.includes(k)).forEach((k) => {
    const M = kindMeta(k), old = V1_KINDS.includes(k), x = nx + (old ? 0 : 20), z = 4, y = k === 'cradle' || k === 'vine' ? 50 : 40;
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) world.put(x + dx, 39, z + dz, idOf('hollow_deck'));
    world.put(x, y, z, idOf('hdev_' + k), 1, { type: 'hdev', kind: k, dev: 'h1:' + k + ':1', v: 1, f: 1, occ: old ? ['n_' + k] : M.seats.map((_, s) => 'n_' + k + s), pw: 0.9, st: ST[k] || (old ? {} : (M.demo || {}).st || {}), g: old ? undefined : (M.demo || {}).g, cfg: { glow: '#5dff8a', fog: 0.5 } });
    placed.push([k, x, y, z]);
    nx += old ? 4 : 40;
  });
  let D = null;
  try {
    D = new DeviceVisuals(game, null);
    for (const c of chunks.values()) D.onChunk(c);
    // each kind near, drawn with its group shown and then hidden (CLIENT 11.2): the pixels it covers, its draws and triangles
    const kinds = {}, kpix = {}, pa = new Uint8Array(320 * 240 * 4), pb = new Uint8Array(320 * 240 * 4);
    for (const [k, x, y, z] of placed) {
      kinds[k] = 0;
      // (a big machine's middle is not its anchor: the camera on what it is, back as far as its pick boxes reach)
      const d0 = D.devAt(x, y, z), old = V1_KINDS.includes(k), M = kindMeta(k);
      const mx = old || !d0 ? x + 0.5 : d0.mid.x, my = old || !d0 ? y : d0.mid.y - 1, mz = old || !d0 ? z : d0.mid.z;
      const back = old ? 0 : Math.max(0, ...(M.pick || []).map((b) => Math.max(...b.map(Math.abs)))) * 0.8;
      for (const [dist, el] of [[4, 1.6], [40, 6]]) {
        camera.position.set(mx + dist * 0.5, my + el, mz + dist + back); camera.lookAt(mx, my + 1, mz + (old ? 0.5 : 0)); camera.updateMatrixWorld();
        for (let f = 0; f < 4; f++) { D.update(1 / 30, camera); renderer.render(scene, camera); }
        for (const p of renderer.info.programs) if (!made.has(p)) made.set(p, k);
        if (dist !== 4) continue;
        const d = D.devAt(x, y, z);
        kinds[k] = d && d.vis ? d.vis.grp.children.length : 0;
        if (!d || !d.vis) continue;
        renderer.render(scene, camera);
        const shown = { calls: renderer.info.render.calls, tris: renderer.info.render.triangles };
        gl.readPixels(0, 0, 320, 240, gl.RGBA, gl.UNSIGNED_BYTE, pa);
        d.vis.grp.visible = false;
        renderer.render(scene, camera);
        const hidden = { calls: renderer.info.render.calls, tris: renderer.info.render.triangles };
        gl.readPixels(0, 0, 320, 240, gl.RGBA, gl.UNSIGNED_BYTE, pb);
        d.vis.grp.visible = true;
        let n = 0;
        for (let i = 0; i < pa.length; i += 4) if (Math.abs(pa[i] - pb[i]) + Math.abs(pa[i + 1] - pb[i + 1]) + Math.abs(pa[i + 2] - pb[i + 2]) > 6) n++;
        kpix[k] = { px: n, draws: shown.calls - hidden.calls, tris: shown.tris - hidden.tris };
      }
    }
    out.kinds = kinds;
    out.stubs = DEVICE_KINDS.filter((k) => kindMeta(k).stub);
    out.kindPix = kpix;
    out.kindErrs = [...D._errs.keys()];
    // (what a factory kind draws with that no v1 kind does: [its key, the program's own words])
    out.added = [...made].filter(([, k]) => !V1_KINDS.includes(k)).map(([p, k]) => [k, String(p.cacheKey).split(',').filter((w) => /[A-Za-z]/.test(w) && !/^(false|true|srgb|highp|onBefore.*)$/.test(w)).join(' ') + ' #' + String(p.cacheKey).split(',').slice(-4, -2).join(' ')]);
  } catch (e) { out.kindsFatal = String(e.stack || e).slice(0, 900); }
  glErr('kinds');

  if (only) { out.only = only; out.programs = renderer.info.programs.length; out.finalGl = gl.getError(); return out; }

  // ---------------------------------------------------------------- 2. the warm-up scene: every program form, compiled
  const m = D ? D.S.m : M.makeMaterials(M.makeUniforms(), M.deviceTextures());
  const U = D ? D.U : null;
  const warm = M.warmScene(m, { all: true });
  try {
    if (renderer.compileAsync) await renderer.compileAsync(warm.scene, camera);
    camera.position.set(0, 0, 1); camera.lookAt(0, 0, 0); camera.updateMatrixWorld();
    renderer.render(warm.scene, camera);
  } catch (e) { out.warmFatal = String(e.stack || e).slice(0, 900); }
  out.warm = warm.made.length;
  glErr('warm');

  // ---------------------------------------------------------------- 3. every part, drawn alone: the pixels it covers
  const LL = new THREE.Vector3(0, 0.85, 1), green = new THREE.Color(0.36, 1, 0.54), white = new THREE.Color(1, 1, 1);
  if (U) { U.uDaylight.value = 0; U.uMinLight.value = 0.2; U.uFogNear.value = 200; U.uFogFar.value = 300; U.uHaze.value = 0; U.uCut.value = 9999; for (let k = 0; k < 6; k++) M.stepLamp(U, 0, 'cam', 2, 3, 4, 1, white); }
  const mat = (n) => (n.includes('+') ? m.mv(n.split('+')[0], n.split('+').slice(1).join('+')) : m[n]);
  const lit = (o = {}) => Object.assign({ uLL: LL, uGlowC: green, uGlowI: 0.3 }, o);
  const fl = (k, o = {}) => { const f = M.FLUIDS[k]; return Object.assign({ uLL: LL, uC0: new THREE.Color(...f[0]), uC1: new THREE.Color(...f[1]), uC2: new THREE.Color(...f[2]), uI: f[3], uLevel: 1, uSep: 0.6, uFlow: 0.3, uBub: 0.5, uMode: 0, uSeed: 1, uAlpha: 0.85 }, o); };
  const mb = (o = {}) => Object.assign({ uLL: LL, uTint: new THREE.Color(0.7, 0.6, 0.55), uAlpha: 0.7, uVeinC: new THREE.Color(0.5, 0.1, 0.1), uVein: 0.6, uInnerC: new THREE.Color(1, 0.5, 0.3), uInner: 0.4, uSeed: 2, uPh: 1, uAmp: 0.02, uK: 0 }, o);
  const gls = { uLL: LL, uTint: new THREE.Color(0.1, 0.3, 0.2), uAlpha: 0.3, uMistC: new THREE.Color(1, 0.6, 0.2), uMist: 0.4 };
  const glyphDv = (o = {}) => Object.assign({ uColor: green, uI: 1, uScroll: 0, uCells: 12, uTw: 0, uSeed: 3, uWordN: 0 }, o);
  const S = [[0, 0, 0], [0.4, 0.5, 0.2], [0.9, 0.3, -0.3], [1.3, 0.9, 0.1]];
  const one = (geo, matName, dv, how) => {
    const material = mat(matName);
    let obj;
    if (how === 'points') obj = new THREE.Points(geo, material);
    else if (how && how.startsWith('inst')) {
      obj = new THREE.InstancedMesh(geo, material, 3);
      const mm = new THREE.Matrix4();
      for (let i = 0; i < 3; i++) { obj.setMatrixAt(i, mm.makeTranslation(i * 0.35 - 0.35, 0, 0)); if (how === 'instc') obj.setColorAt(i, new THREE.Color(0.2 + i * 0.3, 1, 0.5)); }
    } else obj = new THREE.Mesh(geo, material);
    obj.userData.dv = dv; obj.onBeforeRender = M.APPLY; obj.frustumCulled = false;
    return obj;
  };
  const batchGeo = (g) => { g.setAttribute('iA', new THREE.InstancedBufferAttribute(new Float32Array([0, 0.85, 1, 0.5, 0, 0.85, 1, 0.5, 0, 0.85, 1, 0.5]), 4)); g.setAttribute('iC', new THREE.InstancedBufferAttribute(new Float32Array(9).fill(0.6), 3)); return g; };
  const skinDv = () => { const b = []; for (let i = 0; i < 24; i++) b.push(new THREE.Matrix4().makeRotationZ(i * 0.05)); return lit({ uBones: b }); };
  const crowdGeo = (face) => {
    const g = new THREE.BoxGeometry(1, 1, 1);
    g.setAttribute('iC0', new THREE.InstancedBufferAttribute(new Float32Array([0.85, 0.65, 0.55, 0.85, 0.65, 0.55, 0.85, 0.65, 0.55]), 3));
    g.setAttribute('iC1', new THREE.InstancedBufferAttribute(new Float32Array([0.3, 0.3, 0.4, 0.3, 0.3, 0.4, 0.3, 0.3, 0.4]), 3));
    g.setAttribute('iP', new THREE.InstancedBufferAttribute(new Float32Array([0, face, 0, 0.9, 0, face, 0, 0.9, 0, face, 0, 0.9]), 4));
    return g;
  };
  const ptsGeo = () => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 0, 0.3, 0.2, 0, -0.3, 0.1, 0], 3)); g.setAttribute('color', new THREE.Float32BufferAttribute([1, 1, 1, 1, 0.5, 0.5, 0.5, 1, 0.5], 3)); g.setAttribute('size', new THREE.Float32BufferAttribute([1, 2, 3], 1)); return g; };
  const PARTS = {
    sweep: () => one(B.sweep(S, 0.06, { cap: true }), 'chitin', lit()),
    ribTube: () => one(B.ribTube(S, 0.08), 'cart', lit()),
    vertebralArch: () => one(B.vertebralArch([[0, 0, 0], [0, 0.8, 0.05], [0, 1.6, 0]]), 'bone', lit()),
    ribCage: () => one(B.ribCage({}), 'bone', lit()),
    trough: () => one(B.seatGeo('trough').frame, 'bone', lit()),
    sacBreathe: () => one(B.sac({ veins: 0 }), 'membF+BREATHE', mb()),
    sacBack: () => one(B.sac({}), 'membB+BREATHE', mb()),
    sacVeins: () => one(B.sac({ veins: 6 }).veins, 'flesh', lit()),
    fluidSwirl: () => one(B.sac({}), 'fluid', fl('slurry', { uMode: 2 })),
    piston: () => one(B.piston({}).body, 'metal', lit()),
    bellows: () => one(B.bellowsGeo({}), 'flesh+BREATHE', lit({ uPh: 1, uAmp: 0.02, uK: 6 })),
    vesselGlass: () => one(B.vessel({}).glass, 'glassF', gls),
    vesselGlassBack: () => one(B.vessel({}).glass, 'glassB', gls),
    vesselFluid: () => one(B.vessel({}).fluid, 'fluid', fl('blood')),
    ringBands: () => one(B.ringTube(0.5, 0.06), 'fluid', fl('blood', { uMode: 1, uSep: 0.9 })),
    ringInst: () => one(B.ringTube(0.3, 0.05), 'fluid', fl('blood', { uMode: 1 }), 'inst'),
    fluidPeri: () => one(B.ribTube(S, 0.07), 'fluid+PERI', fl('sap', { uMode: 2, uBT: 0.5, uBT2: -1, uBA: 0.03, uBW: 0.1 })),
    glandBulb: () => one(B.gland({}).bulb, 'membF', mb()),
    duct: () => one(B.gland({}).duct, 'flesh+PERI', lit({ uBT: 0.4, uBT2: -1, uBA: 0.02, uBW: 0.1 })),
    tendrils: () => one(B.tendrilBundle([0, 0, 0], [[0.5, 1, 0], [-0.4, 0.9, 0.3], [0.1, 1.2, -0.5]]), 'sinew+SWAY', lit({ uPh: 0.5, uSw: 0.05 })),
    plates: () => one(B.plates(B.pathArc([0, 0, 0], 0.62, 0, Math.PI * 2, 36), { closed: true, n: 36 }), 'chitin', lit()),
    sparSkin: () => one(B.spar([0, 0, 0], [0.2, 1.2, 0]), 'bone+SKIN', skinDv()),
    coralGrow: () => one(B.coral({}), 'bone+GROW', lit({ uGrow: 1 })),
    cable: () => one(B.cable(S, { r: 0.05 }), 'sinew', lit()),
    veinCore: () => one(B.sweep(S, 0.05, { aT: 'metres' }), 'vein', { uColor: green, uI: 0.8, uSpeed: 0.5, uSpacing: 0.6, uWidth: 0.3, uAmp: 0.4, uFront: 0.5, uFrontW: 0.4, uInner: 0.5, uTyped: 0 }),
    veinTyped: () => one(B.sweep(S, 0.05, { aT: 'metres', aK: 3 }), 'vein', { uI: 0.8, uTyped: 1, uFront: -10, uFrontW: 1, uInner: 0 }),
    glyphBand: () => one(B.glyphBand(0.5, 0.25, { cells: 12 }), 'glyph', M.setWord(glyphDv(), glyphLine('stutter', [58]))),
    glyphFloor: () => one(B.glyphBand(0.5, 0.25, { cells: 12, flat: true }), 'glyph', glyphDv()),
    glyphPlaques: () => one(new THREE.PlaneGeometry(0.3, 0.3), 'glyph', glyphDv({ uCells: 1 }), 'instc'),
    lampCore: () => one(B.lamp({}).core, 'fluid', fl('lumen', { uMode: 2 })),
    lampCage: () => one(B.lamp({}).cage, 'bone', lit()),
    car: () => one(B.capsule({}).shell, 'chitin', lit()),
    iris: () => one(B.iris({}).blade, 'chitin', lit(), 'inst'),
    seat: () => one(B.seatGeo('throne').frame, 'bone', lit()),
    pad: () => one(B.seatGeo('throne').pad, 'flesh', lit()),
    filaments: () => one(B.filaments([[[0, 0, 0], [0.1, 0.4, 0], [0, 0.8, 0.1]]], { w: 0.02 }), 'filament', { uColor: green, uI: 1 }),
    horn: () => one(B.horn([[0, 0, 0], [0, 0.3, -0.1], [0, 0.4, -0.4]]), 'bone', lit()),
    ribArch: () => one(B.ribArch(1.4, 1.6, 0.8), 'bone', lit()),
    batchLit: () => one(batchGeo(B.sweep(S, 0.06, { cap: true })), 'chitin+BATCH', lit(), 'inst'),
    batchGlow: () => one(batchGeo(new THREE.PlaneGeometry(0.3, 0.3)), 'glow+BATCH', { uColor: green, uI: 1 }, 'inst'),
    glowInst: () => one(new THREE.PlaneGeometry(0.3, 0.3), 'glowSoft', { uColor: green, uI: 1 }, 'instc'),
    corona: () => one(new THREE.PlaneGeometry(0.8, 0.8), 'corona', { uColor: green, uI: 1 }),
    haze: () => one(new THREE.PlaneGeometry(0.8, 0.8), 'haze', { uColor: white, uI: 0.5 }, 'instc'),
    membInst: () => one(B.sac({ r: [0.12, 0.16, 0.12] }), 'membF', mb(), 'instc'),
    crowd: () => one(crowdGeo(0), 'crowd', {}, 'inst'),
    points: () => one(ptsGeo(), 'pts', { uColor: white, uI: 1, uSize: 0.3 }, 'points'),
    imp: () => one(ptsGeo(), 'imp', { uColor: white, uI: 1, uSize: 0.3 }, 'points'),
    // the forms (WP-10b): each drawn with the material it is made for
    conduit: () => one(B.conduit(S, 0.08, { flare: [0.6, 0] }).sheath, 'cart', lit()),
    conduitMemb: () => one(B.conduit(S, 0.08).sheath, 'membF', mb()),
    conduitPeri: () => one(B.conduit(S, 0.06, { collarEvery: 0 }).sheath, 'flesh+PERI', lit({ uBT: 1.2, uBT2: -1, uBA: 0.02, uBW: 0.2 })),
    collars: () => one(B.conduit(S, 0.08).collars, 'bone', lit()),
    longBone: () => one(B.longBone([0, 0, 0], [0.2, 1.2, 0]), 'bone', lit()),
    rootFlare: () => one(B.rootFlare([0, 0, 0], [0, 1, 0], 0.1), 'bone', lit()),
    spineDiscs: () => one(B.spineColumn([[0, 0, 0], [0, 1.2, 0]]).discs, 'cart', lit()),
    flaskGlass: () => one(B.flask({}).glass, 'glassF', gls),
    flaskFluid: () => one(B.flask({}).fluid, 'fluid', fl('ichor')),
    flaskClaws: () => one(B.flask({}).claws, 'bone', lit()),
    spinePiston: () => one(B.spinePiston({}).sleeve, 'bone', lit()),
    spinePistonBody: () => one(B.spinePiston({}).body, 'chitin', lit()),
    spinePistonFeed: () => one(B.spinePiston({}).feed, 'cart', lit()),
    ribBellows: () => one(B.ribBellows({}).pleats, 'flesh+BREATHE', lit({ uPh: 1, uAmp: 0.02, uK: 6 })),
    ribBellowsStraps: () => one(B.ribBellows({}).straps, 'sinew', lit()),
    plateX: () => one(B.plateX(0.6, 0.4).plate, 'chitin', lit()),
    cableBundle: () => one(B.cableBundle(S).strands, 'sinew', lit()),
    webbing: () => one(B.webbing([[0, 1, 0], [1, 1.2, 0]], [[0, 1, 1], [1, 1.2, 1]]), 'membF+BREATHE', mb()),
    carapace: () => one(B.carapace(S, 0.1, { n: 8 }), 'chitin', lit()),
    irisScales: () => one(B.iris({ style: 'scale' }).blade, 'chitin', lit(), 'inst'),
  };
  const box = new THREE.Box3(), sph = new THREE.Sphere(), pix = new Uint8Array(96 * 96 * 4);
  const cover = (obj, az = 0.7, el = 0.35) => {
    const sc = new THREE.Scene(); sc.add(obj);
    box.setFromObject(obj, true); box.getBoundingSphere(sph);
    if (!(sph.radius > 0) || !Number.isFinite(sph.radius)) { sph.center.set(0, 0, 0); sph.radius = 1; }
    const d = sph.radius * 2.6;
    camera.position.set(sph.center.x + Math.sin(az) * Math.cos(el) * d, sph.center.y + Math.sin(el) * d, sph.center.z - Math.cos(az) * Math.cos(el) * d);
    camera.lookAt(sph.center); camera.aspect = 1; camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    renderer.setScissorTest(true); renderer.setViewport(0, 0, 96, 96); renderer.setScissor(0, 0, 96, 96);
    renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(sc, camera);
    gl.readPixels(0, 0, 96, 96, gl.RGBA, gl.UNSIGNED_BYTE, pix);
    renderer.setScissorTest(false);
    let n = 0;
    for (let i = 0; i < pix.length; i += 4) if (pix[i] + pix[i + 1] + pix[i + 2] > 12) n++;
    return { n, sum: pix.reduce((a, v, i) => (i % 4 === 3 ? a : a + v), 0), copy: Uint8Array.from(pix) };
  };
  out.cover = {};
  for (const [name, make] of Object.entries(PARTS)) {
    try { const c = cover(make()); out.cover[name] = c.n; } catch (e) { out.cover[name] = 'error: ' + String(e.message || e).slice(0, 200); }
  }
  glErr('parts');

  // ---------------------------------------------------------------- 4. behaviour seen in pixels
  try {
    const plaque = (tok) => { const o = one(new THREE.PlaneGeometry(0.5, 0.5), 'glyph', glyphDv({ uCells: 1 }), 'instc'); o.count = 1; o.setMatrixAt(0, new THREE.Matrix4()); o.setColorAt(0, new THREE.Color(tok / 255, 1, 0)); return cover(o, 0, 0); };
    const p1 = plaque(37), p2 = plaque(81), p3 = plaque(37);
    let diff = 0, same = 0;
    for (let i = 0; i < p1.copy.length; i += 4) { if (Math.abs(p1.copy[i + 1] - p2.copy[i + 1]) > 40) diff++; if (Math.abs(p1.copy[i + 1] - p3.copy[i + 1]) > 3) same++; }
    out.plaques = { lit37: p1.n, lit81: p2.n, diff, same };
    const vg = B.vessel({}).fluid;
    const full = cover(one(vg, 'fluid', fl('blood', { uLevel: 1 })), 0.7, 0.1).n, low = cover(one(vg, 'fluid', fl('blood', { uLevel: 0.25 })), 0.7, 0.1).n;
    out.level = { full, low };
    const cg = B.coral({});
    const grown = cover(one(cg, 'bone+GROW', lit({ uGrow: 1 }))).n, young = cover(one(cg, 'bone+GROW', lit({ uGrow: 0.3 }))).n;
    out.grow = { grown, young };
    const vein = (o) => cover(one(B.sweep([[0, 0, 0], [1.2, 0, 0]], 0.05, { aT: 'metres' }), 'vein', Object.assign({ uColor: green, uI: 0.3, uSpeed: 0, uSpacing: 0.6, uWidth: 0.3, uAmp: 0, uFront: 0.6, uFrontW: 0.4, uInner: 1, uTyped: 0 }, o)), 0, 0);
    const vMax = vein({}), vHuge = vein({ uInner: 50, uFrontW: 10 }), vNone = vein({ uInner: 0 });
    let vDiff = 0;
    for (let i = 0; i < vMax.copy.length; i++) vDiff = Math.max(vDiff, Math.abs(vMax.copy[i] - vHuge.copy[i]));
    out.front = { max: vMax.sum, huge: vHuge.sum, none: vNone.sum, diff: vDiff };
    const face = (k) => { const o = one(crowdGeo(k), 'crowd', {}, 'inst'); o.count = 1; o.setMatrixAt(0, new THREE.Matrix4()); return cover(o, 0, 0).sum; };
    out.face = { plain: face(-1), afraid: face(3) };
    // the shared sheen and grade (WP-10b repair, finding 4): one frame of stepSheen / stepTone (0.05) changes a lit part a
    // little, the step down to 0 as little as any other (nothing switches at the cheap level), the whole way a lot
    const Us = m.bone.uniforms;
    if (Us.uSheen && Us.uTone) {
      const sp = () => one(B.sac({ r: [0.3, 0.4, 0.3], lobes: [[1.2, 0.5, 0.2, 0.4]] }), 'bone', lit());
      const shot = (sh, tn) => { Us.uSheen.value = sh; Us.uTone.value = tn; return cover(sp()).copy; };
      const dd = (a, b) => { let mx = 0, sum = 0, n = 0; for (let i = 0; i < a.length; i += 4) { const v = Math.max(Math.abs(a[i] - b[i]), Math.abs(a[i + 1] - b[i + 1]), Math.abs(a[i + 2] - b[i + 2])); mx = Math.max(mx, v); sum += v; n++; } return [mx, +(sum / n).toFixed(3)]; };
      const s1 = shot(1, 0.4), s95 = shot(0.95, 0.4), s05 = shot(0.05, 0.4), s0 = shot(0, 0.4), t35 = shot(1, 0.35);
      Us.uSheen.value = 1; Us.uTone.value = 0.4;
      out.sheen = { step1: dd(s1, s95), step0: dd(s05, s0), full: dd(s1, s0), tone: dd(s1, t35) };
    }
    // the paintings on a wall (WP-10b): 240 x 240 pixels of its brightness, seen square on, so many tiles across (v up it)
    const WP = 240, wpx = new Uint8Array(WP * WP * 4), wcam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 10);
    const wall = (k, tiles) => {
      const w = tiles / M.LIT[k][5], g = new THREE.PlaneGeometry(w, w), uv = g.attributes.uv, sc = new THREE.Scene(), L = new Float32Array(WP * WP);
      for (let i = 0; i < uv.count; i++) uv.setXY(i, uv.getX(i) * w, uv.getY(i) * w);
      sc.add(one(g, k, lit())); wcam.left = wcam.bottom = -w / 2; wcam.right = wcam.top = w / 2; wcam.position.set(0, 0, 2); wcam.updateProjectionMatrix(); wcam.updateMatrixWorld();
      renderer.setScissorTest(true); renderer.setViewport(0, 0, WP, WP); renderer.setScissor(0, 0, WP, WP); renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(sc, wcam);
      gl.readPixels(0, 0, WP, WP, gl.RGBA, gl.UNSIGNED_BYTE, wpx); renderer.setScissorTest(false); g.dispose();
      for (let i = 0; i < L.length; i++) L[i] = wpx[i * 4] * 0.299 + wpx[i * 4 + 1] * 0.587 + wpx[i * 4 + 2] * 0.114;
      return L;
    };
    // how much a wall repeats: its slopes against its slopes one tile (120 of its pixels) on, across it and up it (1: the same
    // picture again)
    const again = (L, dx, dy) => { let ab = 0, aa = 0, bb = 0; for (let y = 3; y < WP - 3 - dy; y++) for (let x = 3; x < WP - 3 - dx; x++) for (const d of [3, 3 * WP]) { const i = y * WP + x, j = i + dy * WP + dx, a = L[i + d] - L[i - d], b = L[j + d] - L[j - d]; ab += a * b; aa += a * a; bb += b * b; } return +(ab / Math.sqrt(aa * bb || 1)).toFixed(3); };
    const repeats = (k) => { const L = wall(k, 2); return [again(L, 120, 0), again(L, 0, 120)]; };
    out.again = { flesh: repeats('flesh') };
  } catch (e) { out.behaviourFatal = String(e.stack || e).slice(0, 900); }
  glErr('behaviour');
  out.programs = renderer.info.programs.length;
  out.programNames = renderer.info.programs.map((p) => (p.name || '') + ':' + p.usedTimes);

  // ---------------------------------------------------------------- 5. the world's terrain shader: the living hall
  try {
    // an atlas of 40 layers: 2 stone grey, 31 flesh (dark red with bright vein texels), 33 a lamp
    const L = 40, S2 = 16, px = new Uint8Array(S2 * S2 * 4 * L);
    for (let l = 0; l < L; l++) for (let i = 0; i < S2 * S2; i++) {
      const o = (l * S2 * S2 + i) * 4, vein = (i % 16) === 7 || Math.floor(i / 16) === 9;
      const c = l === 31 ? (vein ? [230, 120, 120] : [90, 30, 40]) : l === 33 ? [120, 255, 160] : [128, 128, 128];
      px[o] = c[0]; px[o + 1] = c[1]; px[o + 2] = c[2]; px[o + 3] = 255;
    }
    const atlas = new THREE.DataArrayTexture(px, S2, S2, L); atlas.needsUpdate = true;
    const mats = makeChunkMaterials(atlas), sh = mats.shared;
    sh.uDaylight.value = 0; sh.uMinLight.value = 0.0; sh.uFogNear.value = 900; sh.uFogFar.value = 1000; sh.uHaze.value = 0;
    // a face of chunk geometry toward the camera (the mesher's attributes: aNor, aUv in texels, aLayer, aTint, aLight)
    const face = (layer, x0) => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute([x0, -1, 0, x0 + 2, -1, 0, x0 + 2, 1, 0, x0, 1, 0], 3));
      g.setAttribute('aNor', new THREE.Float32BufferAttribute([0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 0], 4));
      g.setAttribute('aUv', new THREE.Float32BufferAttribute([0, 16, 16, 16, 16, 0, 0, 0], 2));
      g.setAttribute('aLayer', new THREE.Float32BufferAttribute([layer, layer, layer, layer], 1));
      g.setAttribute('aTint', new THREE.Float32BufferAttribute([128, 128, 128, 0, 128, 128, 128, 0, 128, 128, 128, 0, 128, 128, 128, 0], 4));
      g.setAttribute('aLight', new THREE.Float32BufferAttribute([0, 210, 3, 0, 0, 210, 3, 0, 0, 210, 3, 0, 0, 210, 3, 0], 4));
      g.setIndex([0, 1, 2, 0, 2, 3]);
      const m = new THREE.Mesh(g, mats.opaque); m.frustumCulled = false;
      return m;
    };
    const wsc = new THREE.Scene();
    wsc.add(face(31, -2.2), face(2, 0.2));
    const wcam = new THREE.PerspectiveCamera(50, 1, 0.1, 50); wcam.position.set(0, 0, 4); wcam.lookAt(0, 0, 0); wcam.updateMatrixWorld();
    const wpix = new Uint8Array(96 * 96 * 4);
    const shotW = () => {
      renderer.setScissorTest(true); renderer.setViewport(0, 0, 96, 96); renderer.setScissor(0, 0, 96, 96);
      renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(wsc, wcam);
      gl.readPixels(0, 0, 96, 96, gl.RGBA, gl.UNSIGNED_BYTE, wpix); renderer.setScissorTest(false);
      // the left half (flesh) and the right half (stone): their sums
      let a = 0, b = 0;
      for (let y = 0; y < 96; y++) for (let x = 0; x < 96; x++) { const o = (y * 96 + x) * 4, v = wpix[o] + wpix[o + 1] + wpix[o + 2]; if (x < 48) a += v; else b += v; }
      return { flesh: a, stone: b, copy: Uint8Array.from(wpix) };
    };
    const set = (on, breath, beat, pw) => {
      sh.uHiveBox.value.set(-10, -10, 10, 10); sh.uHiveY.value.set(-10, 10, 5, -5);
      sh.uHiveLive.value.set(breath, beat, pw, on); sh.uHivePw.value.set(pw, pw, pw);
      sh.uLive.value.set([31, 32, 33, 34, 35, 36, 37, -1]);
    };
    const maxDiff = (x, y) => { let m = 0; for (let i = 0; i < x.length; i++) if ((i & 3) !== 3) m = Math.max(m, Math.abs(x[i] - y[i])); return m; };
    set(1, 0, 0, 1); const full = shotW();
    set(1, 0, 0, 0.05); const dark = shotW();
    set(0, 0, 0, 1); const offFull = shotW();
    set(0, 0, 0, 0.05); const offDark = shotW();
    set(1, 0, 1, 1); const beat = shotW();
    set(0.5, 0, 0, 0.3); const half = shotW();
    set(0.52, 0, 0, 0.3); const step = shotW();
    out.world = { full: [full.flesh, full.stone], dark: [dark.flesh, dark.stone], offSame: maxDiff(offFull.copy, offDark.copy), beat: [beat.flesh, beat.stone],
      step: maxDiff(half.copy, step.copy), frag: mats.opaque.fragmentShader.includes('uniform vec4 uHiveLive') };
    // each deck its own power: the faces (y -1..1) stand between the bounds of decks 1/2 (y 5) and 2/3 (y -5), on deck 2 -
    // deck 2's failing power darkens them, the others' does not
    set(1, 0, 0, 1); sh.uHivePw.value.set(1, 0.05, 1); const deck2Dark = shotW();
    set(1, 0, 0, 1); sh.uHivePw.value.set(0.05, 1, 0.05); const othersDark = shotW();
    // the surface band: above it (the faces over uHiveY.y) the living hall changes nothing, whatever its power
    set(1, 0, 0, 0.05); sh.uHiveY.value.set(-10, -2, -3, -6); const aboveBand = shotW();
    set(0, 0, 0, 0.05); sh.uHiveY.value.set(-10, -2, -3, -6); const aboveOff = shotW();
    // the lamps breathe with the Lung: +/-5 % of their light (the lamp layer, 33, alone in the view)
    const lsc = new THREE.Scene(); lsc.add(face(33, -1));
    const shotL = () => {
      renderer.setScissorTest(true); renderer.setViewport(0, 0, 96, 96); renderer.setScissor(0, 0, 96, 96);
      renderer.setClearColor(0x000000, 1); renderer.clear(); renderer.render(lsc, wcam);
      gl.readPixels(0, 0, 96, 96, gl.RGBA, gl.UNSIGNED_BYTE, wpix); renderer.setScissorTest(false);
      let a = 0; for (let i = 0; i < wpix.length; i += 4) a += wpix[i] + wpix[i + 1] + wpix[i + 2];
      return a;
    };
    set(1, 0, 0, 1); const lamp0 = shotL(); set(1, 1, 0, 1); const lamp1 = shotL(); set(0, 1, 0, 1); const lampOff = shotL(); set(0, 0, 0, 1); const lampOff0 = shotL();
    out.world2 = { deck2Dark: [deck2Dark.flesh, deck2Dark.stone], othersDark: [othersDark.flesh, othersDark.stone], aboveSame: maxDiff(aboveBand.copy, aboveOff.copy),
      lamp: [lamp0, lamp1, lampOff, lampOff0] };
  } catch (e) { out.worldFatal = String(e.stack || e).slice(0, 900); }
  glErr('world');
  out.finalGl = gl.getError();
  return out;
}
"""

NODE_JS = r"""
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { createRequire } from 'node:module';
const [ROOT, PORT, REGFILE, ONLY] = process.argv.slice(2);
let chromium;
try { ({ chromium } = createRequire(import.meta.url)('playwright')); } catch (e) { console.log(JSON.stringify({ skip: 'Playwright is not installed for Node' })); process.exit(0); }
const PAGE = '<!DOCTYPE html><html><head><meta charset="utf-8"><script type="importmap">{"imports": {"three": "/lib/three.module.min.js"}}</script></head>'
  + '<body style="margin:0;background:#000"><canvas id="g" width="320" height="240"></canvas></body></html>';
const web = path.join(ROOT, 'web');
const pageJs = fs.readFileSync(path.join(path.dirname(new URL(import.meta.url).pathname), 'page.mjs'));
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (u === '/') { res.writeHead(200, { 'content-type': 'text/html' }); res.end(PAGE); return; }
  if (u === '/__shaders.mjs') { res.writeHead(200, { 'content-type': 'text/javascript' }); res.end(pageJs); return; }
  const f = path.normalize(path.join(web, u));
  if (!f.startsWith(web) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': f.endsWith('.js') || f.endsWith('.mjs') ? 'text/javascript' : 'application/octet-stream' });
  fs.createReadStream(f).pipe(res);
});
await new Promise((ok) => srv.listen(+PORT, '127.0.0.1', ok));
const out = { console: [] };
let browser;
try {
  browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 320, height: 240 } });
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') out.console.push(m.type() + ': ' + m.text().slice(0, 400)); });
  page.on('pageerror', (e) => out.console.push('pageerror: ' + String(e.message).slice(0, 400)));
  await page.goto('http://127.0.0.1:' + PORT + '/');
  const reg = JSON.parse(fs.readFileSync(REGFILE, 'utf8'));
  out.res = await page.evaluate(async ([r, only]) => { const mod = await import('/__shaders.mjs'); return mod.run(r, only); }, [reg, ONLY ? ONLY.split(',') : null]);
} catch (e) { out.fatal = String(e.stack || e).slice(0, 1500); }
if (browser) await browser.close();
srv.close();
out.console = out.console.filter((l) => !/GPU stall|swiftshader|Automatic fallback|WebGL warning: texImage|GroupMarkerNotSet/i.test(l));
console.log(JSON.stringify(out));
"""


def registry():
    try:
        from sentient.world import blocks as B
        return {"blocks": B.client_registry()}
    except Exception as e:                       # (a broken server package must not hide the browser's own checks)
        print("     (no server registry: %r; using the device names alone)" % (e,))
        names = ["air", "stone", "hollow_deck", "hollow_belt", "hollow_gullet"] + ["hdev_" + k for k in (
            "berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat", "rest", "nexus")]
        return {"blocks": [{"id": i, "name": n, "solid": n not in ("air", "hdev_cradle", "hdev_vine"), "shape": "cube"} for i, n in enumerate(names)]}


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def main():
    t0 = time.time()
    from hollowstand import kinds_asked
    keys = kinds_asked()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("skipped: Node.js is not installed")
        return 0
    tmp = tempfile.mkdtemp(prefix="hollow_shaders_")
    try:
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(NODE_JS)
        with open(os.path.join(tmp, "page.mjs"), "w", encoding="utf-8") as f:
            f.write(PAGE_JS)
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "reg.json"), "w") as f:
            json.dump(registry(), f)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), ROOT, str(free_port()), os.path.join(tmp, "reg.json")]
                           + ([",".join(keys)] if keys else []),
                           capture_output=True, text=True, timeout=600, cwd=ROOT)
        try:
            out = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the browser ran (%s)" % (r.stderr.strip()[-1500:] or r.stdout.strip()[-1500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    if out.get("skip"):
        print("skipped: %s" % out["skip"])
        return 0
    if out.get("fatal") or not out.get("res"):
        check(False, "the page ran (%s)" % (out.get("fatal") or out)[:1500])
        return 1
    res = out["res"]

    # 1. compiled, linked, no GL error
    check(not res["errs"], "no device shader fails to compile or link (%s)" % (res["errs"][:3] or "none"))
    check(not res["gl"] and res["finalGl"] == 0, "gl.getError() is 0 after every phase (%s)" % (res["gl"] or "0"))
    shader_console = [l for l in out["console"] if ("shader" in l.lower() or "program" in l.lower() or "glsl" in l.lower())
                      and "KHR_parallel_shader_compile" not in l]                  # (SwiftShader compiles in turn: a note, no fault)
    check(not shader_console, "nothing about a shader or a program in the console (%s)" % shader_console[:3])
    check(res["programs"] <= 32, "every device material and variant makes at most 32 programs (%d, over %s)"
          % (res["programs"], ", ".join(keys) if keys else "every kind of the tree, the warm-up scene and every part"))
    if res.get("added"):
        print("     programs first drawn by a factory kind: %s" % ", ".join("%s (%s)" % tuple(x) for x in res["added"]))
    print("     programs: %s" % ", ".join(res.get("programNames") or []))

    # 2. every kind on materials v2 (the 14 of v1 and the factory's 33; a client stub draws its placeholder)
    kinds = res.get("kinds") or {}
    least = len(keys) if keys else 14
    check(not res.get("kindsFatal") and len(kinds) >= least and all(v > 0 for v in kinds.values()) and not res.get("kindErrs"),
          "%s build and draw through materials v2, near and far (%s)" % (", ".join(keys) if keys else "the %d kinds of the tree" % len(kinds), res.get("kindsFatal") or res.get("kindErrs") or kinds))
    kp = res.get("kindPix") or {}
    dark = {k: v for k, v in kp.items() if v["px"] < 200 or v["draws"] <= 0 or v["tris"] <= 0}
    check(len(kp) >= least and not dark, "every kind covers pixels near: its group shown against hidden changes the picture (CLIENT 11.2; %s)"
          % (dark or "least %d px" % min(v["px"] for v in kp.values())))
    print("     per kind near (pixels covered of 320 x 240, draws, triangles): %s"
          % ", ".join("%s %d/%d/%d" % (k, v["px"], v["draws"], v["tris"]) for k, v in sorted(kp.items())))
    if [k for k in kinds if k in (res.get("stubs") or [])]:
        print("     (still a client stub, its placeholder drawn: %s)" % ", ".join(k for k in kinds if k in res["stubs"]))
    if keys:
        print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.0fs (--kinds: these kinds alone)" % (time.time() - t0))
        return 1 if FAILS else 0
    check(not res.get("warmFatal") and res.get("warm", 0) >= 28, "the warm-up scene of every program form compiles with compileAsync (%s objects%s)"
          % (res.get("warm"), "; " + res["warmFatal"] if res.get("warmFatal") else ""))

    # 3. every part covers pixels
    cov = res.get("cover") or {}
    bad = {k: v for k, v in cov.items() if not isinstance(v, int) or v <= 0}
    check(len(cov) >= 45 and not bad, "every part of the library covers pixels with the material it is made for (%d parts; %s)" % (len(cov), bad or "all drawn"))

    # 4. behaviour
    if res.get("behaviourFatal"):
        check(False, "the behaviour checks ran (%s)" % res["behaviourFatal"])
    else:
        pl = res["plaques"]
        check(pl["lit37"] > 20 and pl["lit81"] > 20 and pl["diff"] > 20 and pl["same"] == 0,
              "a glyph plaque draws its own token: two tokens, two pictures; the same token, the same picture (%s)" % pl)
        lv = res["level"]
        check(lv["low"] < lv["full"] * 0.7 and lv["low"] > 0, "a vessel's fluid shows nothing above its level (%s)" % lv)
        gr = res["grow"]
        check(0 < gr["young"] < gr["grown"] * 0.8, "a coral shows only what has grown (%s)" % gr)
        fc = res["face"]
        check(fc["afraid"] < fc["plain"], "a stand-in's face darkens the front of her head (%s)" % fc)
        sh = res.get("sheen") or {}
        check(sh and sh["full"][1] > 4 * max(sh["step1"][1], sh["step0"][1], 0.05) and sh["step1"][0] <= 24 and sh["step0"][0] <= 24 and sh["tone"][0] <= 24,
              "the shared sheen and grade never switch a lit surface: one stepper frame (0.05) changes a bone sac by at most 24 of 255 a "
              "channel - the step down to the cheap level too - while the whole way changes it far more (max, mean: %s)" % sh)
        ag = res.get("again") or {}
        check(max(ag.get("flesh") or [1]) <= 0.78,
              "a wall of flesh does not stand in rows: one tile of its painting on, across it or up it, it is not the same picture again (likeness %s; "
              "1 is a stamp, a second, larger, shifted reading of the painting keeps it under 0.78)" % ag.get("flesh"))
        fr = res.get("front") or {}
        check(fr.get("diff", 99) <= 1 and fr.get("max", 0) > fr.get("none", 0),
              "a vein's travelling front keeps the light rule whatever it is asked: 50 strong and 10 m wide draws as 1 strong and 0.4 m "
              "wide, and it shows (pixel sums %s)" % fr)
    # 5. the world's terrain shader with the living-hall uniforms (world.js; WP-25)
    wr = res.get("world")
    if res.get("worldFatal") or not wr:
        check(False, "the world's terrain shader with the living-hall uniforms ran (%s)" % (res.get("worldFatal") or "no result"))
    else:
        check(wr["frag"] and not res["errs"], "the world's terrain shader compiles with the living-hall uniforms (no shader error)")
        check(wr["dark"][0] < wr["full"][0] * 0.7 and wr["dark"][1] < wr["full"][1] * 0.7 and wr["dark"][1] > 0,
              "inside the hive's box a deck's failing power darkens its block light (sums full %s, power 0.05 %s)" % (wr["full"], wr["dark"]))
        check(wr["offSame"] == 0, "the living hall off: the power changes nothing (max channel change %s)" % wr["offSame"])
        check(wr["beat"][0] > wr["full"][0] and abs(wr["beat"][1] - wr["full"][1]) <= wr["full"][1] * 0.002,
              "the beat brightens the flesh layer's veins and leaves stone alone (flesh %s -> %s, stone %s -> %s)" % (wr["full"][0], wr["beat"][0], wr["full"][1], wr["beat"][1]))
        check(wr["step"] <= 6, "one frame's step of the living hall (0.02) changes a pixel by at most a few levels (%s of 255)" % wr["step"])
        w2 = res.get("world2") or {}
        near = lambda a, b: abs(a - b) <= max(1, b) * 0.02
        d2, od = w2.get("deck2Dark", [0, 0]), w2.get("othersDark", [0, 0])
        check(near(d2[0], wr["dark"][0]) and near(d2[1], wr["dark"][1]) and near(od[0], wr["full"][0]) and near(od[1], wr["full"][1]),
              "each deck its own power: deck 2's failing power darkens a face on deck 2, the other decks' does not (deck 2 at 0.05: %s; decks 1 and 3 at 0.05: %s)" % (d2, od))
        check(w2.get("aboveSame") == 0, "above the surface's band the living hall changes nothing (max channel change %s)" % w2.get("aboveSame"))
        lp = w2.get("lamp") or [0, 0, 0, 0]
        check(lp[0] > 0 and 1.04 <= lp[1] / lp[0] <= 1.2 and lp[2] == lp[3],
              "the lamps breathe with the Lung (+/-5 %%: exhaled %s, inhaled %s), and not with the living hall off (%s, %s)" % (lp[0], lp[1], lp[2], lp[3]))
    print("\n%s in %.0f s" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
