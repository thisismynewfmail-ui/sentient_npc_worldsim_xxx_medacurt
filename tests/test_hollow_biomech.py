"""The Hollow devices' part library (web/js/hollow/biomech.js), their materials (bmat.js) and the bio texture layers
(web/js/textures.js), run in Node.js on the browser's own code (CLIENT 11.1 #2; plan WP-10):

  * every generator at full quality and at the far quality (0.45): finite positions, normals of unit length, finite uv,
    aT in 0..1 (metres, >= 0, where the generator says so), aW in 0..1, aR in -1..1 on tubes, indices in range, every
    triangle wound with its normals, vertex counts within 25 % of the counts pinned here and fewer at 0.45, the same
    geometry every time (nothing random but the seeds);
  * the sweep's frames on an S-curve never flip (successive normals' dot > 0.7) and a closed ring meets itself; mergeX
    keeps every custom attribute (0 where a part lacks it);
  * the transit car is opaque - a hull, a hatch sliding over its side opening, a seat, no glass (audit A4); the seats put
    their surface where the pose puts her (CLIENT 5.2's heights) and no membrane sling is a seat (audit A3);
  * the seat pads are the hive's own living material, never upholstery (package PADS): every one of them - near, far, in
    WP-10's style, in the car, through every merge - is hide, tendon or horn (its vertices' aP), its hide drawn over the
    ribs and hollow between them, no bone coming through it, and the shader draws those tissues matte, in dark bone, amber
    and ichor, nothing red, pink or glossy;
  * flex tubes and ribbons rewrite their own buffers in place: 600 frames of moving ends make no THREE object and no
    typed array (a counting three and counting typed arrays), nor do spanMatrix, ik2 and the lamps' stepLamp; ik2
    reaches what it can and keeps its bones' lengths;
  * the bio layers: 21 layers in the order bmat.js reads them (WP-10b added bio_env, the hall the glossy surfaces
    mirror, as the 21st), painted the same every time, the detail layers' mean brightness 0.45 and their height in
    alpha (the lit shader's relief and crevices), each zone glyph's field 255 on its stroke and 0 at its strip's edges
    (so a composite joins clean), the faces dark marks on nothing, the hall picture dark but for its lamps;
  * the materials, made in Node: every lit material and variant, a variant's defines and per-device defaults, an
    unknown define giving the material itself, the program forms within 32, the lamps' light rule (a strength moves
    at most 0.2 a frame; a slot changing lamps fades out before it moves).

    python tests/test_hollow_biomech.py
"""
import json
import os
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


# the vertex counts at full quality, pinned from the generators: they amend CLIENT 1.2's estimates (the doc delta's table,
# for the kinds' budgets: the ribbed tube keeps four rings a rib, the vertebra its processes, the bellows smooth folds,
# the lamp a full cage, the iris ring a lip, the transit car a cabin a woman sits upright in), so drift of more than 25 %
# from the amended table fails here; the suite prints every part's count at both qualities
# WP-10b (the art pass): the vertebra's default is the new one (rims and processes near; no heavier than WP-10's at any
# quality - vertebra 301 -> 288, vertebralArch 4816 -> 4608, ribArch 5900 -> 5469); the ribCage's ribs are ribBands by
# default (broad, flat, twisting, keeled; their rings follow the shape, not the length: 5155 -> 5442, and the lung's
# cage lighter than WP-10's). WP-10's shapes stay reachable exactly (WP10_FP below): vertebra({style: 'v1'})
# (vertebraV1, 301) and ribCage({style: 'tube'}) (ribCageTube, WP-10's 5526). The forms are pinned after them; the piston
# and the bellows re-pinned when they were reworked (a carapace body held by clamps and a feed hose; pleats quilted by
# sinew straps, knuckled plates); the repair re-pinned the knuckles (seeded tubercles of their own sizes and spacing, some
# fused), the flask's top (a ferrule, a short banded sleeve with a ring of scales, one feed tube down its side) and the
# parts that carry knuckles.
COUNTS = {
    "sweep": 386, "sweepClosed": 1150, "ribTube": 712, "vertebra": 288, "vertebralArch": 4608, "ribCage": 5442, "ribCageZ": 5442,
    "sac": 315, "sacVeins": 387, "pistonBody": 471, "pistonRod": 57, "pistonGasket": 119, "bellows": 759, "vesselGlass": 147,
    "vesselFluid": 189, "vesselCap": 85, "ringTube": 539, "glandBulb": 391, "glandDuct": 175, "tendril": 68, "tendrilBundle": 354,
    "plates": 2016, "spar": 152, "cable": 2864, "cableSheath": 198, "glyphBand": 130, "glyphFlat": 130, "lampBulb": 133,
    "lampCore": 117, "lampCage": 476, "capsuleShell": 1092, "capsuleHatch": 350, "capsulePad": 536, "capsuleFrame": 1767,
    "irisBlade": 54, "irisRing": 637, "filaments": 76, "coral": 1952, "horn": 345, "armSeg": 152, "ribArch": 5469,
    # the forms (WP-10b)
    "tubeGrid": 434, "longBone": 220, "vertebraV1": 301, "conduitSheath": 2200, "conduitCollars": 1792, "rootFlare": 640,
    "tendonWrap": 275, "boneClamp": 479, "boneKnot": 150, "spineDiscs": 975, "spineLigament": 164, "ribBand": 182,
    "ribCageTube": 5526, "ribArchBand": 6789, "flaskGlass": 693, "flaskFluid": 611, "flaskCap": 668, "flaskClaws": 1796,
    "flaskTubes": 222, "spinePistonBody": 1165, "spinePistonSleeve": 2610, "spinePistonRod": 925, "spinePistonGasket": 504,
    "spinePistonFeed": 484, "ribBellowsPleats": 2337, "ribBellowsRibs": 3072, "ribBellowsCaps": 1572, "ribBellowsStraps": 1095, "knuckles": 3462, "plateX": 200,
    "bundleStrands": 1690, "bundleBinds": 1398, "bundleClamps": 518, "webbing": 119, "carapace": 1200, "irisScaleBlade": 218,
    "irisScaleRing": 2436,
    # the pads (package PADS: the car's pad re-pinned with them, a hide over ribs where a rounded cushion was - 374 -> 536 -
    # and its frame 1809 -> 1767, whose hidden slats became the ribs the hides are drawn over; no seat costs more triangles
    # than it did, SEAT_COST below)
    "hide": 278, "hideWide": 221, "ribsHorn": 180, "seat_chair_pad": 764, "seat_bed_pad": 554, "seat_bench_pad": 510,
}

# CLIENT 5.2's SEATS, pinned (seat: surface height m, back angle from vertical rad or 'lying', arm rests (height, x) m, the
# head raised): the couch's back at the rest end of its recline (0.17 .. 0.61), the seatN's arm rests its plates; the
# hammock is gone (audit A3: the heart's chamber seats her on a couch) and the car's seat is low - she sits upright with
# her knees up, 0.11 m over the car's floor, its back 0.10 (audit A4, errata 5.3; the table had 0.42 and 'curled')
SEATS = {
    "chair": (0.46, 0.08, (0.66, 0.3), None), "throne": (0.62, 0.06, (0.82, 0.32), None), "stool": (0.48, None, None, None),
    "bench": (0.46, None, None, None), "seatN": (0.48, 0.02, (0.55, 0.34), None), "couch": (0.55, 0.17, (0.7, 0.33), None),
    "deep": (0.42, 0.45, (0.62, 0.34), None), "bed": (0.62, "lying", None, None), "trough": (0.5, "lying", None, None),
    "board": (0.62, "lying", None, 0.35), "capsule": (0.11, 0.1, None, None),
}

# WP-10's own shapes, reachable exactly (WP-10b's hard constraint: a default changed for the look keeps the old geometry
# by an option): the fingerprints (vertices, indices, then the plain and the weighted sum of every attribute, the index's
# weighted sum) of WP-10's parts made by WP-10's code at 8214747 - vertebra({style: 'v1'}), vertebralArch({style: 'v1'}),
# ribCage({style: 'tube'}), ribArch({style: 'v1'}) and seatGeo/seatRow({style: 'v1'}) must make them again
WP10_FP = {
    'vertebra': [301, 1242, 26.77, 107.7568, 30.8882, 145.1046, 61.4972, 247.0245, 150.5, 609.4667, 259, 1036, 0, 0, 0, 0, 510818],
    'vertebraFar': [136, 450, 12.3116, 48.3173, 18.3984, 68.5406, 26.2584, 106.3245, 68, 291.4667, 106, 424, 0, 0, 0, 0, 78427],
    'vertebralArch': [4816, 19872, 6469.5945, 25891.3886, 466.4332, 2204.5592, 1015.0603, 4078.4866, 2408, 9632.0002, 4144, 16576, 0, 0, 36120, 144480, 142755398],
    'ribCage': [5526, 23148, 6995.037, 27971.2231, 426.581, 1613.4146, 1689.3579, 6763.3383, 2763, 11048.0002, 4746, 18984, 0, 0, 60113, 240444, 188878504],
    'ribCageFar': [2336, 7704, 3030.692, 12128.0907, 258.4507, 1011.6361, 602.8916, 2413.392, 1168, 4666.2898, 1796, 7165, 0, 0, 26772, 107071, 26861718],
    'ribCageZ': [5675, 23832, 258.8665, 1022.0811, 342.2195, 1248.8227, 1802.8876, 7198.6326, 2837.5, 11347.0002, 4879, 19516, 0, 0, 61007, 244026, 199486229],
    'lungCage': [11838, 56340, 47806.3986, 191223.0728, 1053.1216, 4500.9746, 31392.9742, 125635.4561, 5919, 23673.0001, 11130, 44520, 0, 0, 78411, 313654, 965208415],
    'ribArch': [5599, 25272, 11352.641, 45422.7336, 558.739, 2657.3526, 8034.4765, 32161.5287, 2799.5, 11195.7322, 5099, 20399, 0, 0, 33165, 132653, 204119779],
    'ribArchFar': [1354, 4950, 3185.9883, 12734.4924, 214.5465, 871.6754, 1667.1593, 6675.9786, 677, 2699.8802, 1144, 4572, 0, 0, 4914, 19641, 9618635],
    'seat_throne_frame': [9140, 35754, 14651.5032, 58610.9157, 854.4368, 3419.0678, 2165.1723, 8661.6178, 4818.1775, 19276.2062, 7634, 30535, 0, 0, 117084, 468402, 491589142],
    'seat_throne_frameFar': [5194, 17028, 8715.7836, 34862.7651, 630.6309, 2470.7379, 1095.8176, 4384.851, 2753.9357, 11036.3524, 4054, 16216, 0, 0, 72849, 291519, 132949164],
    'seat_seatN_frame': [5280, 21186, 5105.0021, 20416.3126, 489.2533, 1977.6036, 1194.6718, 4777.9825, 2751.0991, 11003.7646, 4464, 17854, 0, 0, 26064, 104223, 169326914],
    'seat_trough_frame': [7187, 29478, 900.9402, 3597.9589, 419.365, 1632.1229, 1711.4214, 6836.0533, 3593.5, 14371.2501, 6061, 24245, 0, 0, 107268, 429058, 316075538],
    'seat_trough_frameFar': [3184, 10350, 386.1018, 1539.05, 251.5698, 1014.8558, 687.1752, 2749.0624, 1592, 6368.3889, 2414, 9654, 0, 0, 48192, 192743, 49595893],
    'seatRowThrone': [27420, 107262, 43954.3487, 175810.9657, 2562.9369, 10275.3706, 6495.3725, 25986.7187, 14454.5324, 57817.7921, 22902, 91609, 0, 0, 351252, 1404956, 4415863668],
}
# WP-10's triangles and vertices (full / far quality) for the parts the art pass changed by default, measured from
# WP-10's code at 8214747 (CLIENT 0.4's budgets are the kinds', built of these): no default of the art pass's may cost
# more at either quality - the Choir Lung's cage (CLIENT 6.12), the Root Bloom's trough (6.17), the Lavage's and the
# Galley's arches (6.6, 6.25), the throne and seatN (6.21, 6.33) among them
WP10_COST = {
    "vertebra": ((414, 150), (301, 136)), "vertebralArch": ((6624, 2400), (4816, 2176)), "ribCage": ((7716, 2568), (5526, 2336)),
    "ribArch": ((8424, 2526), (5599, 2102)), "throne": ((12558, 5816), (9514, 5290)), "seatN": ((7702, 3302), (5654, 2938)),
    "trough": ((10146, 3520), (7374, 3232)), "lungCage": ((18780, 4848), (11838, 3772)), "bloomTrough": ((8670, 3030), (6325, 2792)),
    "lavageArch": ((5544, 1650), (3649, 1354)), "galleyHull": ((42000, 12876), (27448, 10376)),
}

# the triangles of every whole seat (its frame, its pads and its hinged back; full / far quality) and of the car's inside
# before the seat pads were dressed as hide on ribs (factory-next at f43b66c): dressing them costs no seat more
SEAT_COST = {
    "chair": (3592, 1094), "throne": (12558, 5816), "stool": (1376, 436), "bench": (2018, 604), "seatN": (7702, 3302), "couch": (3648, 1094),
    "deep": (3742, 1124), "bed": (2092, 566), "trough": (9916, 3324), "board": (2092, 566), "capsule": (1320, 326), "car": (3068, 830),
}

RUN_JS = r"""
// counting typed arrays, installed before anything is imported
const TA = { n: 0 };
for (const name of ['Float32Array', 'Float64Array', 'Uint16Array', 'Uint32Array', 'Int32Array', 'Uint8Array', 'Uint8ClampedArray']) {
  const Base = globalThis[name];
  globalThis[name] = class extends Base { constructor(...a) { super(...a); TA.n++; } };
}
const ROOTDIR = process.argv[2];
const THREE = await import(ROOTDIR + '/three_counted.mjs');
const B = await import(ROOTDIR + '/js/hollow/biomech.js');
const M = await import(ROOTDIR + '/js/hollow/bmat.js');
const TX = await import(ROOTDIR + '/js/textures.js');
const PM = await import(ROOTDIR + '/js/hollow/panel_math.js');
// person.js (the captives' figures, for the transit car's fit), imported with a page stub it can paint into, then removed
let PERSON = null;
{
  const doc = globalThis.document, idata = globalThis.ImageData;
  class Ctx2D { getImageData(x, y, w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
    createImageData(w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; } putImageData() {} fillRect() {} drawImage() {} }
  globalThis.ImageData = class { constructor(d, w, h) { this.data = d; this.width = w; this.height = h; } };
  globalThis.document = { createElement: () => ({ width: 1, height: 1, getContext() { return this._g || (this._g = new Ctx2D()); } }) };
  try { PERSON = await import(ROOTDIR + '/js/person.js'); } finally {
    if (doc === undefined) delete globalThis.document; else globalThis.document = doc;
    if (idata === undefined) delete globalThis.ImageData; else globalThis.ImageData = idata;
  }
}
const out = {};
const G = (fn) => { try { return fn(); } catch (e) { return { err: String(e.stack || e).slice(0, 900) }; } };

// ---------------------------------------------------------------------------------------------- 1. every generator
const S = [[0, 0, 0], [0.5, 0.6, 0.2], [1.0, 0.3, -0.4], [1.6, 1.0, 0.1], [2.2, 0.5, 0.6]];
const gens = {
  sweep: (q) => B.sweep(S, 0.05, { q, cap: true }),
  sweepClosed: (q) => B.sweep(B.pathArc([0, 1, 0], 0.6, 0, Math.PI * 2, 24), 0.05, { closed: true, q, profile: B.RIBBED(6, 0.2) }),
  ribTube: (q) => B.ribTube(S, 0.08, { q }),
  vertebra: (q) => B.vertebra({ q }),
  vertebralArch: (q) => B.vertebralArch([[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]], { q }),
  ribCage: (q) => B.ribCage({ q }), ribCageZ: (q) => B.ribCage({ q, axis: 'z' }),
  sac: (q) => B.sac({ q, r: [0.3, 0.5, 0.3], lobes: [[1.2, 0.5, 0.2, 0.4]], pinch: [[0.6, 0.2]] }),
  sacVeins: (q) => B.sac({ q, veins: 6 }).veins,
  pistonBody: (q) => B.piston({ q }).body, pistonRod: (q) => B.piston({ q }).rod, pistonGasket: (q) => B.piston({ q }).gasket,
  bellows: (q) => B.bellowsGeo({ q }),
  vesselGlass: (q) => B.vessel({ q }).glass, vesselFluid: (q) => B.vessel({ q }).fluid, vesselCap: (q) => B.vessel({ q }).cap,
  ringTube: (q) => B.ringTube(1, 0.042, { q }),
  glandBulb: (q) => B.gland({ q }).bulb, glandDuct: (q) => B.gland({ q }).duct,
  tendril: (q) => B.tendril({ q }),
  tendrilBundle: (q) => B.tendrilBundle([0, 0, 0], [[0.5, 1, 0], [-0.4, 0.9, 0.3], [0.1, 1.2, -0.5]], { q }),
  plates: (q) => B.plates(B.pathArc([0, 0.5, 0], 0.62, 0, Math.PI * 2, 36), { q, closed: true, n: 36, curl: 0.6 }),
  spar: (q) => B.spar([0, 0, 0], [0.3, 1.2, 0.1], { q }),
  cable: (q) => B.cable([[0, 0, 0], [1, 0.2, 0], [2, 0, 0.3]], { q }),
  cableSheath: (q) => B.cable([[0, 0, 0], [1, 0.2, 0], [2, 0, 0.3]], { q, sheath: 0.3 }).sheath,
  glyphBand: (q) => B.glyphBand(1.05, 0.3, { q }), glyphFlat: (q) => B.glyphBand(1.05, 0.3, { q, flat: true }),
  lampBulb: (q) => B.lamp({ q }).bulb, lampCore: (q) => B.lamp({ q }).core, lampCage: (q) => B.lamp({ q, stalk: 0.3 }).cage,
  capsuleShell: (q) => B.capsule({ q }).shell, capsuleHatch: (q) => B.capsule({ q }).hatch, capsulePad: (q) => B.capsule({ q }).pad, capsuleFrame: (q) => B.capsule({ q }).frame,
  irisBlade: (q) => B.iris({ q }).blade, irisRing: (q) => B.iris({ q }).ring,
  filaments: (q) => B.filaments([[[0, 0, 0], [0.1, 0.3, 0], [0, 0.6, 0.1]], [[0, 0, 0], [-0.1, 0.4, 0.05]]], { q }),
  coral: (q) => B.coral({ q }),
  horn: (q) => B.horn([[0, 0, 0], [0, 0.2, -0.1], [0, 0.3, -0.4]], { q }),
  armSeg: (q) => B.armChain(3, 1.2, { q }).seg,
  ribArch: (q) => B.ribArch(2.2, 2.6, 1.2, { q }),
};
for (const t of Object.keys(B.SEAT_DEFS)) { gens['seat_' + t + '_frame'] = (q) => B.seatGeo(t, { q }).frame; gens['seat_' + t + '_pad'] = (q) => B.seatGeo(t, { q }).pad; }
gens.seat_couch_back = (q) => B.seatGeo('couch', { q }).back; gens.seat_couch_backPad = (q) => B.seatGeo('couch', { q }).backPad;
gens.seatRow = (q) => B.seatRow('stool', 4, 0.7, { q }).frame;
// the pads (package PADS): a hide over five bent ribs with everything on it, one over straight ribs with its own columns, ribs of horn
const RIBS = Array.from({ length: 5 }, (_, i) => [[-0.3, 0.3, i * 0.11], [-0.24, 0.42, i * 0.11 + 0.01], [0, 0.45, i * 0.11 + 0.03], [0.24, 0.42, i * 0.11 + 0.01], [0.3, 0.3, i * 0.11]]);
const FLAT5 = Array.from({ length: 5 }, (_, i) => [[-0.3, 0.45, i * 0.11], [0, 0.45, i * 0.11], [0.3, 0.45, i * 0.11]]);
Object.assign(gens, {
  hide: (q) => B.hide(RIBS, { q, wrap: [true, true], straps: [-0.5, [0.4, 0.6]], tie: [[[-0.3, 0.3, 0], [-0.3, 0.3, 0.44]], [[0.3, 0.3, 0], [0.3, 0.3, 0.44]]] }),
  hideWide: (q) => B.hide(FLAT5, { q, across: q < 1 ? [-1, -0.3, 0.3, 1] : [-1, -0.8, -0.6, -0.3, 0, 0.3, 0.6, 0.8, 1], cover: (f) => 0.9 - 0.2 * f, sag: (x) => 0.1 + 0.1 * Math.abs(x), under: () => 0.462 }),
  ribsHorn: (q) => B.mergeX(B.ribsUnder(RIBS, { q, horn: true })),
});
// the forms (WP-10b)
Object.assign(gens, {
  tubeGrid: (q) => B.tubeGrid(S, (t, a) => 0.05 * (1 + 0.2 * Math.cos(3 * a)), { q, cap: true }),
  longBone: (q) => B.longBone([0, 0, 0], [0.3, 1.2, 0.1], { q }), vertebraV1: (q) => B.vertebra({ q, style: 'v1' }),
  conduitSheath: (q) => B.conduit(S, 0.08, { q, flare: [0.6, 0.4] }).sheath, conduitCollars: (q) => B.conduit(S, 0.08, { q }).collars,
  rootFlare: (q) => B.rootFlare([0, 0, 0], [0, 1, 0], 0.1, { q }), tendonWrap: (q) => B.tendonWrap(S, 0.4, 0.5, 0.08, { q }),
  boneClamp: (q) => B.boneClamp(S, 0.3, 0.08, { q, to: [0, 1.5, 0] }), boneKnot: (q) => B.boneKnot([0, 0, 0], 0.08, { q }),
  spineDiscs: (q) => B.spineColumn([[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]], { q }).discs,
  spineLigament: (q) => B.spineColumn([[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]], { q }).ligament,
  ribBand: (q) => B.ribBand(B.pathArc([0, 1, 0], 0.5, 0.2, 2.6, 12), 0.04, { q }),
  ribCageTube: (q) => B.ribCage({ q, style: 'tube' }), ribArchBand: (q) => B.ribArch(2.2, 2.6, 1.2, { q, style: 'band' }),
  flaskGlass: (q) => B.flask({ q }).glass, flaskFluid: (q) => B.flask({ q }).fluid, flaskCap: (q) => B.flask({ q }).cap,
  flaskClaws: (q) => B.flask({ q }).claws, flaskTubes: (q) => B.flask({ q }).tubes,
  spinePistonBody: (q) => B.spinePiston({ q }).body, spinePistonSleeve: (q) => B.spinePiston({ q }).sleeve,
  spinePistonRod: (q) => B.spinePiston({ q }).rod, spinePistonGasket: (q) => B.spinePiston({ q }).gasket, spinePistonFeed: (q) => B.spinePiston({ q }).feed,
  ribBellowsPleats: (q) => B.ribBellows({ q }).pleats, ribBellowsRibs: (q) => B.ribBellows({ q }).ribs, ribBellowsCaps: (q) => B.ribBellows({ q }).caps,
  ribBellowsStraps: (q) => B.ribBellows({ q }).straps,
  knuckles: (q) => B.knuckles(S, { q }), plateX: (q) => B.plateX(0.6, 0.4, { q }).plate,
  bundleStrands: (q) => B.cableBundle(S, { q }).strands, bundleBinds: (q) => B.cableBundle(S, { q }).binds, bundleClamps: (q) => B.cableBundle(S, { q }).clamps,
  webbing: (q) => B.webbing([[0, 2, 0], [1, 2.2, 0], [2, 2, 0]], [[0, 2, 1], [1, 2.3, 1], [2, 2, 1]], { q, ties: 3 }),
  carapace: (q) => B.carapace(S, 0.12, { q, n: 10 }),
  irisScaleBlade: (q) => B.iris({ q, style: 'scale' }).blade, irisScaleRing: (q) => B.iris({ q, style: 'scale' }).ring,
});
out.gens = {};
const A = new THREE.Vector3(), Bv = new THREE.Vector3(), C = new THREE.Vector3(), e1 = new THREE.Vector3(), e2 = new THREE.Vector3(), fn = new THREE.Vector3(), vn = new THREE.Vector3();
const METRES = new Set(['cable', 'cableSheath', 'conduitSheath', 'bundleStrands']);
for (const [name, make] of Object.entries(gens)) {
  const r = out.gens[name] = {};
  for (const q of [1, 0.45]) {
    const g = G(() => make(q));
    if (!g || g.err) { r['err' + q] = (g && g.err) || 'nothing made'; continue; }
    const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv, idx = g.index;
    const bad = [];
    for (let i = 0; i < p.array.length; i++) if (!Number.isFinite(p.array[i])) { bad.push('position'); break; }
    for (let i = 0; i < p.count; i++) if (Math.abs(Math.hypot(n.getX(i), n.getY(i), n.getZ(i)) - 1) > 1e-3) { bad.push('normal'); break; }
    for (let i = 0; i < uv.array.length; i++) if (!Number.isFinite(uv.array[i])) { bad.push('uv'); break; }
    const aT = g.attributes.aT, aW = g.attributes.aW, aR = g.attributes.aR;
    if (aT) for (const v of aT.array) if (!(v >= -1e-6) || (!METRES.has(name) && v > 1 + 1e-6)) { bad.push('aT ' + v); break; }
    if (aW) for (const v of aW.array) if (!(v >= -1e-6 && v <= 1 + 1e-6)) { bad.push('aW ' + v); break; }
    if (aR && (name === 'ringTube')) for (const v of aR.array) if (!(v >= -1 - 1e-6 && v <= 1 + 1e-6)) { bad.push('aR ' + v); break; }
    if (!idx) bad.push('no index');
    else for (const v of idx.array) if (v >= p.count) { bad.push('index'); break; }
    let agree = 0, tot = 0;
    if (idx) for (let t = 0; t < idx.count; t += 3) {
      const a = idx.array[t], b = idx.array[t + 1], c = idx.array[t + 2];
      A.fromBufferAttribute(p, a); Bv.fromBufferAttribute(p, b); C.fromBufferAttribute(p, c);
      fn.crossVectors(e1.subVectors(Bv, A), e2.subVectors(C, A));
      if (fn.lengthSq() < 1e-14) continue;
      vn.fromBufferAttribute(n, a).add(e1.fromBufferAttribute(n, b)).add(e2.fromBufferAttribute(n, c));
      tot++; if (fn.dot(vn) > 0) agree++;
    }
    r['v' + q] = p.count; r['bad' + q] = bad; r['wind' + q] = tot ? +(agree / tot).toFixed(4) : 1;
    r['attrs' + q] = ['aT', 'aW', 'aR', 'aK', 'aP'].filter((k) => g.attributes[k]);
    if (q === 1) { const g2 = make(1); r.same = g2.attributes.position.array.length === p.array.length && g2.attributes.position.array.every((v, i) => v === p.array[i]); }
  }
}

// ---------------------------------------------------------------------------------------------- 1b. WP-10's shapes and costs
out.v1 = G(() => {
  const fp = (g) => {
    const r = [g.attributes.position.count, g.index ? g.index.count : 0];
    for (const k of ['position', 'normal', 'uv', 'aT', 'aW', 'aR', 'aK']) {
      const a = g.attributes[k]; if (!a) { r.push(null); continue; }
      let s = 0, w = 0; const arr = a.array;
      for (let i = 0; i < arr.length; i++) { s += arr[i]; w += arr[i] * ((i % 7) + 1); }
      r.push(+s.toFixed(4), +w.toFixed(4));
    }
    let si = 0; if (g.index) for (let i = 0; i < g.index.count; i++) si += g.index.array[i] * ((i % 5) + 1);
    r.push(si);
    return r;
  };
  const S2 = [[0, 0, 0], [0, 1.2, 0.1], [0, 2.4, 0]], lung = { h: 7.8, w: 4.8, d: 4.0, n: 9, open: 0, r0: 0.11, r1: 0.05 };
  const fps = {};
  for (const [k, f] of Object.entries({
    vertebra: () => B.vertebra({ style: 'v1' }), vertebraFar: () => B.vertebra({ q: 0.45, style: 'v1' }), vertebralArch: () => B.vertebralArch(S2, { style: 'v1' }),
    ribCage: () => B.ribCage({ style: 'tube' }), ribCageFar: () => B.ribCage({ q: 0.45, style: 'tube' }), ribCageZ: () => B.ribCage({ axis: 'z', sternum: true, style: 'tube' }),
    lungCage: () => B.ribCage(Object.assign({ style: 'tube' }, lung)), ribArch: () => B.ribArch(2.2, 2.6, 1.2, { style: 'v1' }),
    ribArchFar: () => B.ribArch(2.4, 3.0, 0.5, { q: 0.45, style: 'v1' }), seat_throne_frame: () => B.seatGeo('throne', { style: 'v1' }).frame,
    seat_throne_frameFar: () => B.seatGeo('throne', { q: 0.45, style: 'v1' }).frame, seat_seatN_frame: () => B.seatGeo('seatN', { style: 'v1' }).frame,
    seat_trough_frame: () => B.seatGeo('trough', { style: 'v1' }).frame, seat_trough_frameFar: () => B.seatGeo('trough', { q: 0.45, style: 'v1' }).frame,
    seatRowThrone: () => B.seatRow('throne', 3, 0.9, { style: 'v1' }).frame,
  })) fps[k] = G(() => fp(f()));
  // the tube style and the new vertebrae mix (o.vert): a cage of round ribs on the art pass's spine is not WP-10's
  fps.mixed = G(() => fp(B.ribCage({ style: 'tube', vert: { style: 'x' } })))[0];
  const parts = (x) => (Array.isArray(x) ? x : [x]).filter(Boolean);
  const cost = {};
  for (const [k, f] of Object.entries({
    vertebra: (q) => B.vertebra({ q }), vertebralArch: (q) => B.vertebralArch(S2, { q }), ribCage: (q) => B.ribCage({ q }), ribArch: (q) => B.ribArch(2.2, 2.6, 1.2, { q }),
    throne: (q) => { const s = B.seatGeo('throne', { q }); return [s.frame, s.pad]; }, seatN: (q) => { const s = B.seatGeo('seatN', { q }); return [s.frame, s.pad]; },
    trough: (q) => { const s = B.seatGeo('trough', { q }); return [s.frame, s.pad]; }, lungCage: (q) => B.ribCage(Object.assign({ q }, lung)),
    bloomTrough: (q) => B.ribCage({ h: 2.2, w: 0.9, d: 0.5, n: 8, open: Math.PI, flare: 0.35, axis: 'z', q }),
    lavageArch: (q) => B.ribArch(2.4, 3.0, 0.5, { q }), galleyHull: (q) => B.ribArch(5.2, 4.2, 6, { q }),
  })) {
    cost[k] = G(() => {
      const r = [[0, 0], [0, 0]];
      [1, 0.45].forEach((q, i) => { for (const g of parts(f(q))) { r[0][i] += g.index.count / 3; r[1][i] += g.attributes.position.count; } });
      return r;
    });
  }
  return { fps, cost };
});

// ---------------------------------------------------------------------------------------------- 2. frames, mergeX
out.frames = G(() => {
  const ts = []; for (let i = 0; i <= 64; i++) ts.push(i / 64);
  const F = B.frames([[0, 0, 0], [1, 1, 0], [2, 0, 0], [3, -1, 0.2], [4, 0, 0.4], [5, 1.2, 0]], ts);
  let worst = 1;
  for (let i = 1; i < F.N.length; i++) worst = Math.min(worst, F.N[i].dot(F.N[i - 1]));
  const R = B.frames(B.pathArc([0, 0, 0], 1, 0, Math.PI * 2, 32), ts, { closed: true, up: [0, 0, 1] });
  const tilted = B.frames([[0, 0, 0], [0.3, 1, 0.2], [0.1, 2, -0.3], [0.6, 2.8, 0.1]], ts);
  let tw = 1; for (let i = 1; i < tilted.N.length; i++) tw = Math.min(tw, tilted.N[i].dot(tilted.N[i - 1]));
  return { worst: +worst.toFixed(4), closedMeets: +R.N[R.N.length - 1].dot(R.N[0]).toFixed(5), orthogonal: F.N.every((v, i) => Math.abs(v.dot(F.T[i])) < 1e-4), tilted: +tw.toFixed(4) };
});
out.merge = G(() => {
  const a = B.sweep([[0, 0, 0], [0, 1, 0]], 0.1, { aK: 3 }), b = new THREE.BoxGeometry(0.2, 0.2, 0.2), c = B.ringTube(0.5, 0.05);
  const na = a.attributes.position.count, nb = b.attributes.position.count;
  const g = B.mergeX([a, b, c]);
  const k = g.attributes.aK.array, r = g.attributes.aR.array;
  // a pad's tissue (aP) goes with it through mergeX and through merge (position, normal, uv - and that), 0 on what is no pad
  const h = B.hide(FLAT5, {}), nh = h.attributes.position.count, kept = (m) => { const p = m.attributes.aP; return !!p && p.count === na + nh + nb && h.attributes.aP.array.every((v, i) => v === p.array[na + i]) && p.array[0] === 0 && p.array[na + nh] === 0; };
  return { attrs: ['aT', 'aW', 'aR', 'aK', 'aP'].filter((x) => g.attributes[x]), count: g.attributes.position.count, parts: na + nb + c.attributes.position.count,
    kKept: k[0] === 3, zeroWhereLacking: k[na] === 0 && r[0] === 0 && r[na] === 0, rKept: r[na + nb] !== 0 || r[na + nb + 1] !== 0, sphere: !!g.boundingSphere,
    tissue: kept(B.mergeX([a, h, b])) && kept(B.merge([a, h, b])), bare: !B.merge([a, b]).attributes.aP };
});

// ---------------------------------------------------------------------------------------------- 3. the car and the seats
out.car = G(() => {
  const c = B.capsule({}), d = c.dims, keys = Object.keys(c).sort(), ay = d.axis[1], oz = d.opening.z, ha = Math.asin((d.opening.y[1] - ay) / d.R);
  const angOf = (x, y) => Math.atan2(y, x);
  // the hull: rings round its axis (each a circle: one radius), none of its triangles over the opening, some beside it
  const p = c.shell.attributes.position, ix = c.shell.index.array, rings = new Map();
  for (let i = 0; i < p.count; i++) {
    const z = +p.getZ(i).toFixed(5), r = Math.hypot(p.getX(i) - d.axis[0], p.getY(i) - ay), e = rings.get(z);
    if (e) { e[0] = Math.min(e[0], r); e[1] = Math.max(e[1], r); } else rings.set(z, [r, r]);
  }
  const RZ = [...rings.entries()].sort((a, b) => a[0] - b[0]);
  let spread = 0;
  for (const [, e] of RZ) spread = Math.max(spread, e[1] - e[0]);
  const ringR = (z) => { for (let i = 0; i + 1 < RZ.length; i++) if (z >= RZ[i][0] && z <= RZ[i + 1][0]) return Math.min(RZ[i][1][0], RZ[i + 1][1][0]); return 0; };
  let inWindow = 0, beside = 0;
  for (let t = 0; t < ix.length; t += 3) {
    let x = 0, y = 0, z = 0;
    for (let k = 0; k < 3; k++) { x += p.getX(ix[t + k]); y += p.getY(ix[t + k]); z += p.getZ(ix[t + k]); }
    x /= 3; y /= 3; z /= 3;
    const a = angOf(x, y - ay);
    if (z > oz[0] + 0.01 && z < oz[1] - 0.01 && Math.abs(a) < ha - 0.01) inWindow++;
    if (z > oz[0] && z < oz[1] && Math.abs(a) > ha + 0.01 && Math.abs(a) < ha + 0.3) beside++;
  }
  // the hatch: over the opening at rest (its own origin the car's axis), clear of it slid open by dims.slide
  const h = c.hatch.attributes.position;
  let covers = [9, -9, 9, -9], overAfter = 0, offSide = 0;
  for (let i = 0; i < h.count; i++) {
    const x = h.getX(i), y = h.getY(i), z = h.getZ(i), a = angOf(x, y);
    covers = [Math.min(covers[0], a), Math.max(covers[1], a), Math.min(covers[2], z), Math.max(covers[3], z)];
    if (x < 0.05) offSide++;
    const a2 = a + d.slide;                                     // turned round the axis (rotation.z = slide)
    if (z > oz[0] + 0.02 && z < oz[1] - 0.02 && Math.abs(Math.atan2(Math.sin(a2), Math.cos(a2))) < ha - 0.02) overAfter++;
  }
  // nothing of it reaches farther from its axis than dims.passR, the hatch at rest or slid open (round the axis)
  let far = 0;
  for (const [g, oy] of [[c.shell, ay], [c.frame, ay], [c.hatch, 0], [c.pad, ay]]) {
    const a = g.attributes.position.array;
    for (let i = 0; i < a.length; i += 3) far = Math.max(far, Math.hypot(a[i], a[i + 1] - oy));
  }
  // the seat's hide: its top under her origin
  const pp = c.pad.attributes.position;
  let padTop = -9;
  for (let i = 0; i < pp.count; i++) if (Math.abs(pp.getX(i) - d.seat[0]) < 0.1 && Math.abs(pp.getZ(i) - d.seat[2]) < 0.1) padTop = Math.max(padTop, pp.getY(i));
  // captives seated in it (person.js's figures, measured, not estimated): 1.50, 1.67 and 1.85 m, the tallest hair (a top
  // bun), the widest (two buns) and a braid hanging back; seated upright on the seat (the model's origin is the seat: a
  // 'loom' hold) with her torso and head straight, her arms hanging at her sides and her knees up (hips 2.0 rad, knees
  // -2.05: her feet on the floor). Every vertex of her keeps 3 cm from the hull; her feet rest on the floor's slats.
  const fig = [];
  const doc = globalThis.document, idata = globalThis.ImageData;
  class Ctx2D { getImageData(x, y, w, hh) { return { data: new Uint8ClampedArray(w * hh * 4), width: w, height: hh }; }
    createImageData(w, hh) { return { data: new Uint8ClampedArray(w * hh * 4), width: w, height: hh }; } putImageData() {} fillRect() {} drawImage() {} }
  class Canvas { constructor() { this.width = 1; this.height = 1; } getContext() { return this._g || (this._g = new Ctx2D()); } }
  globalThis.ImageData = class { constructor(dd, w, hh) { this.data = dd; this.width = w; this.height = hh; } };
  globalThis.document = { createElement: () => new Canvas() };
  try {
    const run = (m, s, n) => { const wp = { x: 0, y: 0, z: 0, clone() { return { x: 0, y: 0, z: 0 }; } }; for (let i = 0; i < n; i++) { m.update(1 / 30, s, { worldPos: wp, dist: 4 }); m.holdPlace(s.hold, 1 / 30); } };
    const fp = c.frame.attributes.position;
    for (const ht of [1.5, 1.67, 1.85]) for (const style of ['updo', 'space_buns', 'braid']) {
      const m = new PERSON.HumanModel({ sex: 'f', age: 30, h: ht, w: 60, fat: 0.24, skin: '#d8a888', eye: '#5a7a40', hair: '#4a3020', hairstyle: { style }, face: {}, outfit: {}, seed: 77, form: 'slim' });
      run(m, { anim: 'idle', pose: 'hold', hold: { k: 'loom', m: 'work' } }, 30);
      const j = m.j;
      for (const k of ['spine', 'chest', 'neck', 'head']) j[k].rotation.set(0, 0, 0);
      for (const sd of ['L', 'R']) { j['shoulder' + sd].rotation.set(0.05, 0, sd === 'L' ? -0.06 : 0.06); j['elbow' + sd].rotation.x = 0.1; j['hip' + sd].rotation.x = 2.0; j['knee' + sd].rotation.x = -2.05; j['ankle' + sd].rotation.x = 0.05; }
      m.group.position.set(d.seat[0], d.seat[1], d.seat[2]); m.group.rotation.set(0, d.seat[3], 0); m.group.updateMatrixWorld(true);
      let worst = 9, at = null, low = 9, lowZ = 0, crown = -9, n = 0;
      m.group.traverse((o) => {
        if (!o.isMesh) return;
        for (let q = o; q; q = q.parent) if (q.visible === false) return;
        const pa = o.geometry.attributes.position, e = o.matrixWorld.elements;
        for (let i = 0; i < pa.count; i++) {
          const x0 = pa.getX(i), y0 = pa.getY(i), z0 = pa.getZ(i);
          const x = e[0] * x0 + e[4] * y0 + e[8] * z0 + e[12], y = e[1] * x0 + e[5] * y0 + e[9] * z0 + e[13], z = e[2] * x0 + e[6] * y0 + e[10] * z0 + e[14];
          const cl = ringR(z) - Math.hypot(x - d.axis[0], y - ay);
          n++;
          if (cl < worst) { worst = cl; at = (o.parent && o.parent.name) || o.name; }
          if (y < low) { low = y; lowZ = z; }
          crown = Math.max(crown, y);
        }
      });
      let slat = false;                                         // a slat or a stringer of the floor under her lowest point
      for (let i = 0; i < fp.count; i++) if (Math.abs(fp.getZ(i) - lowZ) < 0.12 && Math.abs(fp.getX(i)) < 0.3 && fp.getY(i) <= d.floor + 0.002 && fp.getY(i) > d.floor - 0.05) { slat = true; break; }
      fig.push({ h: ht, style, n, worst: +worst.toFixed(3), at, low: +low.toFixed(3), crown: +crown.toFixed(3), slat });
    }
  } finally {
    if (doc === undefined) delete globalThis.document; else globalThis.document = doc;
    if (idata === undefined) delete globalThis.ImageData; else globalThis.ImageData = idata;
  }
  return { keys, dims: d, rings: RZ.length, spread: +spread.toExponential(2), inWindow, beside, covers: covers.map((v) => +v.toFixed(3)), ha: +ha.toFixed(3),
    offSide, overAfter, far: +far.toFixed(4), padTop: +padTop.toFixed(3), fig };
});
out.seats = G(() => {
  // each seat measured from its geometry: its hide's top over the seat's middle, the back's angle from vertical (the
  // slope of its side struts between a quarter and four fifths of its height: no offset of the generator's in it), the arm
  // rests' top and their distance out from the middle
  const res = {};
  const slab = (g, lo, hi, xa, xb) => {                 // the mean point (y, z) of a part's vertices in a band of heights
    const p = g.attributes.position; let sy = 0, sz = 0, n = 0;
    for (let i = 0; i < p.count; i++) { const y = p.getY(i), ax = Math.abs(p.getX(i)); if (y >= lo && y <= hi && ax >= xa && ax <= xb) { sy += y; sz += p.getZ(i); n++; } }
    return n ? [sy / n, sz / n] : [NaN, NaN];
  };
  for (const [t, d] of Object.entries(B.SEAT_DEFS)) {
    const s = B.seatGeo(t, {}), p = s.pad.attributes.position, W = d.w || 0.52;
    let top = -1e9;
    for (let i = 0; i < p.count; i++) if (Math.abs(p.getX(i)) < 0.12 && Math.abs(p.getZ(i)) < 0.12) top = Math.max(top, p.getY(i));
    const r = res[t] = { h: d.h, back: d.back === undefined ? null : d.back, arm: d.arm || null, raise: d.raise || null, lying: !!d.lying, top: +top.toFixed(3), hinged: !!s.back };
    if (d.back !== undefined && !d.lying) {
      const g = d.hinge ? s.back : s.frame, base = d.hinge ? 0 : d.h - (d.low ? 0.02 : 0.04), tall = d.tall || 0.75;
      const y1 = base + tall * 0.25, y2 = base + tall * 0.8, hw = Math.max(0.05, tall * 0.1);
      const a = slab(g, y1 - hw, y1 + hw, W * 0.3, W * 0.5), b = slab(g, y2 - hw, y2 + hw, W * 0.3, W * 0.5);
      r.backAt = +Math.atan2(b[1] - a[1], b[0] - a[0]).toFixed(3);
    }
    if (d.arm) {
      const f = s.frame.attributes.position; let at = -1e9;
      const D = d.d || 0.5, near = (i) => { const ax = Math.abs(f.getX(i)); return ax >= d.arm[1] - 0.03 && ax <= d.arm[1] + 0.05 && f.getZ(i) < D * 0.2; };   // (ahead of the back)
      for (let i = 0; i < f.count; i++) { const y = f.getY(i); if (near(i) && y >= d.h + 0.03 && y <= d.arm[0] + 0.1) at = Math.max(at, y); }
      let sx = 0, n = 0;
      for (let i = 0; i < f.count; i++) { const y = f.getY(i); if (near(i) && y >= at - 0.03 && y <= at) { sx += Math.abs(f.getX(i)); n++; } }
      r.armAt = [+at.toFixed(3), n ? +(sx / n).toFixed(3) : null];
    }
  }
  // the couch's hinged back: its bone and its hide apart (a pad's tissue is in aP), and a row of couches puts each back's
  // bone into the frame and its hide into the pads
  const cs = B.seatGeo('couch', {}), row = B.seatRow('couch', 3, 0.8, {}), nv = (g) => (g ? g.attributes.position.count : 0);
  const couch = { back: nv(cs.back), backPad: nv(cs.backPad), boneOnly: !!cs.back && !cs.back.attributes.aP, hide: !!cs.backPad && !!cs.backPad.attributes.aP,
    rowFrame: nv(row.frame), rowPad: nv(row.pad), wantFrame: 3 * (nv(cs.frame) + nv(cs.back)), wantPad: 3 * (nv(cs.pad) + nv(cs.backPad)) };
  return { res, couch, hammock: 'hammock' in B.SEAT_DEFS, fallback: B.seatGeo('hammock', {}).frame.attributes.position.count === B.seatGeo('couch', {}).frame.attributes.position.count };
});

// ---------------------------------------------------------------------------------------------- 3a. the pads (package PADS)
// Each pad of each seat (and the car's), at both qualities, by default and in WP-10's style: its tissues, how its hide lies,
// whether bone comes through it, what the whole seat costs
out.pads = G(() => {
  const res = {}, cost = {}, W = new THREE.Vector3(), code = (v) => Math.floor(v * 0.5), taut = (v) => v - 2 * code(v) - 0.5;
  // the triangles of a part (its hide's alone: code 1) as corner points
  const tris = (g, only, keep) => {
    const p = g.attributes.position, a = g.attributes.aP, ix = g.index.array, list = [];
    for (let t = 0; t < ix.length; t += 3) {
      if (only && code(a.getX(ix[t])) !== only) continue;
      const T = [0, 1, 2].map((k) => [p.getX(ix[t + k]), p.getY(ix[t + k]), p.getZ(ix[t + k])]);
      if (!keep || T.every(keep)) list.push(T);
    }
    return list;
  };
  // bone through a hide: every bone triangle (its corners, edges' middles and centre), where the hide lies less than 3 cm
  // behind it and no hide lies before it; `o` the way the pad faces. The hide's triangles in a grid across that way
  const through = (bone, hideT, o) => {
    const u = Math.abs(o[1]) > 0.9 ? [1, 0, 0] : [0, 1, 0], dt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    let e1 = cr(u, o); const l = Math.hypot(...e1); e1 = e1.map((v) => v / l); const e2 = cr(o, e1), S0 = 0.03, grid = new Map();
    const F = hideT.map((T) => T.map((p) => [dt(p, e1), dt(p, e2), dt(p, o)]));
    F.forEach((T, i) => {
      const lo = [0, 1].map((k) => Math.floor(Math.min(T[0][k], T[1][k], T[2][k]) / S0)), hi = [0, 1].map((k) => Math.floor(Math.max(T[0][k], T[1][k], T[2][k]) / S0));
      for (let a = lo[0]; a <= hi[0]; a++) for (let b = lo[1]; b <= hi[1]; b++) { const k = a + ',' + b; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(i); }
    });
    let n = 0, worst = 0, seen = 0;
    for (const B3 of bone) for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1 / 3, 1 / 3], [0.5, 0], [0, 0.5], [0.5, 0.5]]) {
      const p = [0, 1, 2].map((k) => B3[0][k] * (1 - a - b) + B3[1][k] * a + B3[2][k] * b), x = dt(p, e1), y = dt(p, e2), z = dt(p, o);
      let under = -9, before = false;
      for (const i of grid.get(Math.floor(x / S0) + ',' + Math.floor(y / S0)) || []) {
        const [P, Q, R] = F[i], det = (Q[0] - P[0]) * (R[1] - P[1]) - (R[0] - P[0]) * (Q[1] - P[1]); if (Math.abs(det) < 1e-10) continue;
        const s = ((x - P[0]) * (R[1] - P[1]) - (R[0] - P[0]) * (y - P[1])) / det, t = ((Q[0] - P[0]) * (y - P[1]) - (x - P[0]) * (Q[1] - P[1])) / det;
        if (s < 0 || t < 0 || s + t > 1) continue;
        const h = P[2] + (Q[2] - P[2]) * s + (R[2] - P[2]) * t;
        if (h > z && h < z + 0.09) before = true; else if (h <= z) under = Math.max(under, h);
      }
      if (under > z - 0.03 || before) seen++;
      if (!before && under > z - 0.03 && z - under > 1e-5) { n++; worst = Math.max(worst, z - under); }
    }
    return [n, +(worst * 1000).toFixed(1), seen];
  };
  const seat = (name, parts, q, style, o) => {
    const r = res[name + (style || '') + q] = { bare: 0, codes: [0, 0, 0, 0], loose: 0, frameTissue: 0, hollow: null, through: null };
    for (const [frame, pad, face, keepB, keepH] of parts) {
      const a = pad.attributes.aP, w = pad.attributes.aW, p = pad.attributes.position;
      if (!a) { r.bare += p.count; continue; }
      for (let i = 0; i < p.count; i++) {
        const v = a.getX(i), c = code(v);
        if (!(v >= 2 && c >= 1 && c <= 3)) { r.bare++; continue; }
        r.codes[c]++;
        if (!(taut(v) >= -1e-3 && taut(v) < 1)) r.loose++;
      }
      if (frame.attributes.aP) for (const v of frame.attributes.aP.array) if (v) r.frameTissue++;
      // a hide is hollow between its ribs, never full: each point of it halfway from one rib to the next lies under the
      // straight way between them (its place on the pad is in its uv: across, along), the way the pad faces
      if (!style) {
        const uv = pad.attributes.uv, at = (i) => [p.getX(i), p.getY(i), p.getZ(i)], up = (i) => at(i).reduce((n, v, k) => n + v * face[k], 0), ribs = [], mids = [];
        for (let i = 0; i < p.count; i++) if (code(a.getX(i)) === 1 && (!keepH || keepH(at(i)))) { if (taut(a.getX(i)) > 0.98) ribs.push(i); else if (w.getX(i) > 0.7) mids.push(i); }
        let sunk = mids.length ? 9 : NaN;
        for (const i of mids) {
          let lo = -1, hi = -1;
          for (const j of ribs) { const d = uv.getY(j) - uv.getY(i); if (Math.abs(uv.getX(j) - uv.getX(i)) > 0.06) continue; if (d < 0 && (lo < 0 || uv.getY(j) > uv.getY(lo))) lo = j; if (d > 0 && (hi < 0 || uv.getY(j) < uv.getY(hi))) hi = j; }
          if (lo < 0 || hi < 0) continue;
          const f = (uv.getY(i) - uv.getY(lo)) / (uv.getY(hi) - uv.getY(lo));
          sunk = Math.min(sunk, up(lo) * (1 - f) + up(hi) * f - up(i));
        }
        r.hollow = r.hollow === null ? +(sunk * 1000).toFixed(1) : Math.min(r.hollow, +(sunk * 1000).toFixed(1));
        const [n, mm, seen] = through(tris(frame, 0, keepB), tris(pad, 1, keepH), face);
        r.through = r.through ? [r.through[0] + n, Math.max(r.through[1], mm), Math.min(r.through[2], seen)] : [n, mm, seen];
      }
    }
  };
  for (const q of [1, 0.45]) for (const style of [undefined, 'v1']) {
    for (const [t, d] of Object.entries(B.SEAT_DEFS)) {
      const s = B.seatGeo(t, { q, style }), up = [0, 1, 0], back = d.back === undefined ? null : [0, Math.sin(d.back), -Math.cos(d.back)], dz = (d.d || 0.5) / 2;
      // (a seat's hide and its back's in one part: told apart by their height)
      const lower = (m) => (back && !s.back ? ([, y, z]) => y < d.h + m && z < dz + 0.03 && z > -dz - 0.05 : null), high = ([, y]) => y > d.h + 0.03;
      const parts = [[s.frame, s.pad, up, lower(0.004), lower(0.02)]];
      if (s.back) parts.push([s.back, s.backPad, back, null, null]); else if (back) parts.push([s.frame, s.pad, back, high, high]);
      seat(t, parts, q, style);
      if (!style) { const c = cost[t] || (cost[t] = []); c.push([s.frame, s.pad, s.back, s.backPad].reduce((n, g) => n + (g ? g.index.count / 3 : 0), 0)); }
    }
    if (style) continue;
    const c = B.capsule({ q }), p = c.pad.attributes.position; let lowest = 9;
    for (let i = 0; i < p.count; i++) lowest = Math.min(lowest, p.getY(i));
    seat('car', [[c.frame, c.pad, [0, 1, 0], ([, y]) => y < c.dims.seat[1] + 0.004 && y > c.dims.floor, ([, y]) => y < c.dims.seat[1] + 0.02]], q);
    res['car' + q].floor = +(lowest - c.dims.floor).toFixed(4);
    (cost.car || (cost.car = [])).push((c.frame.index.count + c.pad.index.count) / 3);
  }
  // however its ribs happen to stand (each seat grows its own from its seed): still none through, still hollow
  const grown = [0, 0, 9, []];                                       // (pads, points of bone proud, the least hollow (mm), which)
  for (const q of [1, 0.45]) for (const [t, d] of Object.entries(B.SEAT_DEFS)) for (let sd = 1; sd <= 12; sd++) {
    const s = B.seatGeo(t, { q, seed: sd * 37 }), back = d.back === undefined ? null : [0, Math.sin(d.back), -Math.cos(d.back)], dz = (d.d || 0.5) / 2;
    const lower = (m) => (back && !s.back ? ([, y, z]) => y < d.h + m && z < dz + 0.03 && z > -dz - 0.05 : null), high = ([, y]) => y > d.h + 0.03;
    const parts = [[s.frame, s.pad, [0, 1, 0], lower(0.004), lower(0.02)]];
    if (s.back) parts.push([s.back, s.backPad, back, null, null]); else if (back) parts.push([s.frame, s.pad, back, high, high]);
    seat('grown', parts, q);
    const r = res['grown' + q]; delete res['grown' + q];
    grown[0]++; grown[1] += r.through[0]; grown[2] = Math.min(grown[2], r.hollow); if (r.through[0]) grown[3].push([t, q, sd * 37, r.through]);
  }
  // the hide's own promises: it never rises over what lies on it (o.under), its tendons and rim no more than TENDON over it;
  // over more ribs than it can carry, or none, it still makes a skin
  const g = B.hide(FLAT5, { under: () => 0.46, straps: [0] }), gp = g.attributes.position, ga = g.attributes.aP; let hi = [-9, -9];
  for (let i = 0; i < gp.count; i++) { const c = code(ga.getX(i)) - 1; hi[c] = Math.max(hi[c], gp.getY(i)); }
  // the shader's half: what the tissues look like
  const lin = (c) => c.map((v) => (v <= 0.0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - 0.055));
  const looks = {};
  for (const [k, P] of Object.entries(M.PADS)) for (const [n, c] of Object.entries(P)) if (Array.isArray(c)) {
    const [R, Gr, Bl] = lin(c), mx = Math.max(R, Gr, Bl), mn = Math.min(R, Gr, Bl), h = mx === mn ? 0 : mx === R ? ((Gr - Bl) / (mx - mn) * 60 + 360) % 360 : mx === Gr ? 120 + (Bl - R) / (mx - mn) * 60 : 240 + (R - Gr) / (mx - mn) * 60;
    looks[k + '.' + n] = [+h.toFixed(0), +((mx - mn) / Math.max(mx, 1e-6)).toFixed(2), +mx.toFixed(2)];
  }
  const F = M.LIT_FRAG, glf = (x) => 'vec3(' + x.map((v) => v.toFixed(4)).join(', ') + ')';
  const U = M.makeUniforms(), m = M.makeMaterials(U, M.deviceTextures());
  // the depth a tissue is drawn at: the vertex program's own lines, run on numbers - how much nearer than it stands (m), for
  // aP `a` seen from `l` metres, `c` the cosine between the side it lies on and the way to the eye (-1: from underneath)
  const body = (M.VERT2.match(/if \(aP > [\s\S]*?\n {2}\}/) || ['throw 0'])[0].replace(/float /g, 'let ').replace(/length\(m\.xyz\)/g, 'L').replace(/dot\(vN, cameraPosition - w\.xyz\)/g, 'c * L')
    .replace(/\b(min|max)\(/g, 'Math.$1(').replace(/clamp\(/g, 'cl(').replace(/gl_Position\.z/g, 'z').replace(/projectionMatrix\[3\]\[2\]/g, 'P32');
  const nearer = (a, l, c) => { const n = 0.05, f = 1200, P22 = (f + n) / (n - f), P32 = 2 * f * n / (n - f), z = new Function('aP', 'L', 'c', 'z', 'P32', 'cl', body + '; return z;')(a, l, c, -P22 * l + P32, P32, THREE.MathUtils.clamp); return +(l - P32 / (z / l + P22)).toFixed(5); };
  const depth = [0.3, 1, 3, 10, 30].map((l) => [nearer(B.TISSUE.hide, l, 1), nearer(B.TISSUE.tendon + 0.5, l, 0.9), nearer(B.TISSUE.hide + 0.98, l, -1), nearer(B.TISSUE.tendon, l, -0.4), nearer(B.TISSUE.horn, l, 1), nearer(0, l, 1)]);
  return { res, cost, grown, depth, under: hi.map((v) => +v.toFixed(5)), hide: B.HIDE, tendon: B.TENDON, tissue: B.TISSUE, looks,
    surface: Object.fromEntries(Object.entries(M.PADS).map(([k, P]) => [k, [P.gloss, P.rough, P.f0]])),
    read: Object.values(M.PADS).every((P) => Object.values(P).filter(Array.isArray).every((c) => F.includes(glf(c)))) && ['gloss', 'rough', 'f0'].every((n) => Object.values(M.PADS).every((P) => F.includes(P[n].toFixed(4)))),
    // the codes the shader tells a tissue by are the geometry's; a vertex of no pad (0), or a stale constant 0 or 1, is none
    decode: /float pad = floor\(vP \* 0\.5\), taut = clamp\(vP - 2\.0 \* pad - 0\.5, 0\.0, 1\.0\)/.test(F) && [0, 1, 1.99].every((v) => code(v) === 0) && Object.values(B.TISSUE).every((v, i) => code(v) === i + 1 && Math.abs(taut(v)) < 1e-9 && code(v + 0.99) === i + 1),
    matte: /\} else \{[^}]*a pad's hide, tendon or horn[^}]*envK = 0\.0;\s*cav = 0\.0;\s*\}/.test(F), handed: M.VERT2.includes('vP = aP;'),
    every: Object.keys(M.LIT).every((k) => (m[k].defaultAttributeValues || {}).aP && m[k].defaultAttributeValues.aP[0] === 0) };
});

// ---------------------------------------------------------------------------------------------- 3b. odd inputs stay finite
out.edges = G(() => {
  const fin = (g) => { for (const k of ['position', 'normal', 'aT', 'aW', 'aR']) { const a = g && g.attributes[k]; if (a) for (const v of a.array) if (!Number.isFinite(v)) return false; } return !!g; };
  const r = {};
  r.sacPoint = fin(B.sac({ r: [0, 0, 0] })); r.sacJunk = fin(B.sac({ r: [NaN, 'x', -1] }));
  try { const v = B.vessel({ neck: 5 }); r.deepNeck = fin(v.fluid) && fin(v.glass) && v.fluid.attributes.position.count > 0; } catch (e) { r.deepNeck = 'throws: ' + String(e.message || e).slice(0, 120); }
  // a ribbon with no camera standing upright, and one seen straight along its length, keep their width
  const rib = B.ribbonStrips(2, 4), pts = new Float32Array(15), pts2 = new Float32Array(15), p = rib.geometry.attributes.position.array;
  for (let k = 0; k <= 4; k++) { pts[k * 3 + 1] = k * 0.2; pts2[k * 3 + 2] = -k * 0.2; }
  rib.set(0, pts, 0.1, 1); rib.set(1, pts2, 0.1, 1, new THREE.Vector3(0, 0, 5));
  const wid = (i, pt) => Math.hypot(p[(i * 10 + pt * 2) * 3] - p[(i * 10 + pt * 2 + 1) * 3], p[(i * 10 + pt * 2) * 3 + 1] - p[(i * 10 + pt * 2 + 1) * 3 + 1], p[(i * 10 + pt * 2) * 3 + 2] - p[(i * 10 + pt * 2 + 1) * 3 + 2]);
  r.ribbonNoCam = +wid(0, 2).toFixed(4); r.ribbonAlong = +wid(1, 2).toFixed(4);
  r.skinClamped = /uBones\[clamp\(int\(aK \+ 0\.5\), 0, 23\)\]/.test(M.VERT2);
  // the art pass's forms fed junk (WP-10b repair, finding 8): paths of no length, one point, none or a NaN point, sizes of
  // 0, NaN, negative or a string - each makes finite geometry (or numbers) and never throws
  const Pz = [[0, 0, 0], [0, 0, 0]], P1 = [[0, 0, 0]], P0 = [], Pn = [[0, 0, 0], [NaN, 1, 0], [0, 2, 0]], J = 'x', S3 = [[0, 0, 0], [0.5, 0.6, 0.2], [1.0, 0.3, -0.4]];
  const odd = {};
  for (const [pn, P] of Object.entries({ Pz, P1, P0, Pn })) Object.assign(odd, {
    ['tubeGrid ' + pn]: () => B.tubeGrid(P, () => 0.05, { cap: true }), ['conduit ' + pn]: () => B.conduit(P, 0.08), ['collarAt ' + pn]: () => B.collarAt(P, 0.5, 0.08),
    ['tendonWrap ' + pn]: () => B.tendonWrap(P, 0.2, 0.4, 0.08), ['boneClamp ' + pn]: () => B.boneClamp(P, 0.5, 0.08, { to: [0, 1, 0] }), ['spineColumn ' + pn]: () => B.spineColumn(P),
    ['ribBand ' + pn]: () => B.ribBand(P, 0.04), ['knuckles ' + pn]: () => B.knuckles(P), ['cableBundle ' + pn]: () => B.cableBundle(P), ['carapace ' + pn]: () => B.carapace(P, 0.1),
    ['webbing ' + pn]: () => B.webbing(P, S3), ['frameAt ' + pn]: () => { const f = B.frameAt(P, 0.5); return [f.P.x, f.T.y, f.N.z, f.B.x]; }, ['pathLength ' + pn]: () => [B.pathLength(P)],
    ['hide ' + pn]: () => B.hide([P, P, S3], { straps: [0], tie: [P, P], wrap: [true, true] }), ['ribsUnder ' + pn]: () => ({ ...B.ribsUnder([P, S3], { horn: true }) }),
  });
  Object.assign(odd, {
    'longBone same': () => B.longBone([1, 1, 1], [1, 1, 1]), 'longBone NaN': () => B.longBone([0, 0, 0], [NaN, 1, 0]), 'rootFlare 0': () => B.rootFlare([0, 0, 0], [0, 0, 0], 0),
    'rootFlare NaN': () => B.rootFlare([NaN, 0, 0], [0, 1, NaN], NaN), 'boneKnot NaN': () => B.boneKnot([NaN, 0, 0], NaN), 'tendonWrap junk': () => B.tendonWrap(S3, NaN, J, NaN, { turns: J }),
    'collarAt junk': () => B.collarAt(S3, NaN, NaN, { spines: J }), 'boneClamp junk': () => B.boneClamp(S3, J, NaN, { to: [NaN, 0, 0] }), 'conduit r NaN': () => B.conduit(S3, NaN, { collarEvery: J, ribs: J, flare: [NaN, J] }),
    'conduit r(t) NaN': () => B.conduit(S3, () => NaN), 'ribBand junk': () => B.ribBand(S3, NaN, { k: J, head: NaN, tip: J, twist: NaN, width: () => NaN }),
    'spineColumn junk': () => B.spineColumn(S3, { pitch: -1, scale: () => NaN, discs: J }), 'flask junk': () => B.flask({ h: J, r: -0.1, neck: -1, lean: NaN, lobes: J, claws: -2, tubes: J, fill: 5, wall: 9 }),
    'spinePiston 0': () => B.spinePiston({ r: 0, len: 0, stroke: -1, ribs: J }), 'ribBellows junk': () => B.ribBellows({ r0: 0.5, r1: 0.2, h: -1, folds: -3, straps: J, pinch: NaN }),
    'knuckles junk': () => B.knuckles(S3, { r: -0.03, pitch: -1 }), 'plateX 0.5 0': () => B.plateX(0.5, 0), 'plateX junk': () => B.plateX(NaN, J, { th: NaN, bevel: J, seams: [J, -1] }),
    'cableBundle junk': () => B.cableBundle(S3, { n: J, r: NaN, twist: NaN, bindEvery: -1, clampEvery: J }), 'webbing junk': () => B.webbing(S3, S3, { nu: J, nv: NaN, sag: NaN, ties: J }),
    'carapace junk': () => B.carapace(S3, NaN, { n: J, flare: NaN, keel: J }), 'iris scale junk': () => B.iris({ style: 'scale', R: NaN, blades: J, th: NaN }),
    'hide junk': () => B.hide([S3, Pn, 7, null], { r: NaN, out: [J, 0, NaN], cover: J, across: [NaN, J], sag: () => NaN, scallop: J, wrap: J, straps: [J, [NaN, 2], null], tie: [S3, Pn], seed: J }),
    'hide flat': () => B.hide([S3, S3, S3], { wrap: [true, true], straps: [0], tie: [Pz, P0] }), 'hide under NaN': () => B.hide([S3, [[0, 0, 0.1], [1, 0.3, -0.3]]], { under: () => NaN, r: () => NaN, cover: () => NaN }),
    'ribsUnder junk': () => ({ ...B.ribsUnder([S3, Pn, P0], { r: J, cover: NaN, across: J, tip: J, radial: NaN, horn: true, up: J }) }),
    'ribCage junk': () => B.ribCage({ h: NaN, r0: NaN, r1: J, n: J }), 'vertebra junk': () => B.vertebra({ r: NaN, h: J }), 'seatGeo junk': () => B.seatGeo('throne', { h: NaN, w: J, tall: J }),
  });
  const oddBad = {};
  for (const [k, f] of Object.entries(odd)) {
    try {
      const v = f(), gs = Array.isArray(v) ? null : (v && v.isBufferGeometry ? [v] : Object.values(v || {}).filter((x) => x && x.isBufferGeometry));
      if (!gs) { if (!v.every(Number.isFinite)) oddBad[k] = 'not finite'; continue; }
      if (!gs.length || !gs.every(fin)) oddBad[k] = 'not finite';
    } catch (e) { oddBad[k] = 'throws: ' + String(e.message || e).slice(0, 80); }
  }
  r.forms = { n: Object.keys(odd).length, bad: oddBad };
  return r;
});

// ---------------------------------------------------------------------------------------------- 4. nothing made per frame
out.alloc = G(() => {
  const flex = B.flexTubes(4, 10, 6), rib = B.ribbonStrips(3, 12);
  const a = new THREE.Vector3(0, 1, 0), b = new THREE.Vector3(1, 0.5, 0.3), up = new THREE.Vector3(0, 1, 0), cam = new THREE.Vector3(3, 2, 4);
  const pts = new Float32Array(13 * 3), m4 = new THREE.Matrix4(), el = new THREE.Vector3(), end = new THREE.Vector3(), tg = new THREE.Vector3(), pole = new THREE.Vector3(0, 0, -1);
  const U = M.makeUniforms(), col = new THREE.Color(1, 1, 1);
  const posArr = flex.geometry.attributes.position.array, root = new THREE.Vector3(0, 1, 0);
  const t0 = THREE.COUNT.n, a0 = TA.n;
  let reach = 1, lenErr = 0;
  for (let f = 0; f < 600; f++) {
    for (let i = 0; i < 4; i++) { a.set(Math.sin(f * 0.01 + i), 1, 0); b.set(1, 0.5 + 0.1 * Math.cos(f * 0.02), i * 0.1); flex.set(i, a, b, 0.2, 0.015, up); }
    if (f % 50 === 7) flex.hide(2);
    flex.commit();
    for (let k = 0; k <= 12; k++) { pts[k * 3] = k * 0.1; pts[k * 3 + 1] = Math.sin(k + f * 0.1) * 0.05; pts[k * 3 + 2] = 0; }
    for (let i = 0; i < 3; i++) rib.set(i, pts, 0.03, 0.5, cam);
    rib.commit();
    B.spanMatrix(a, b, 0.05, m4);
    tg.set(0.4 + 0.3 * Math.sin(f * 0.05), 0.6, 0.3);                  // (always within reach of the root: at most 0.86 m)
    reach = Math.min(reach, B.ik2(root, tg, 0.6, 0.5, pole, el, end));
    lenErr = Math.max(lenErr, Math.abs(el.distanceTo(root) - 0.6), Math.abs(el.distanceTo(end) - 0.5), end.distanceTo(tg));
    M.stepLamp(U, f % 6, 'v' + (f % 6), f * 0.01, 2, 0, 1, col);
  }
  const made = THREE.COUNT.n - t0, arrays = TA.n - a0;
  // a target beyond reach: the limb stretches toward it, its bones' lengths kept
  tg.set(5, 0, 0);
  const far = B.ik2(new THREE.Vector3(0, 0, 0), tg, 0.6, 0.5, pole, el, end);
  let finite = true;
  for (const v of posArr) if (!Number.isFinite(v)) { finite = false; break; }
  return { made, arrays, reach: +reach.toFixed(4), lenErr: +lenErr.toExponential(2), far: +far.toFixed(4), farEnd: +end.x.toFixed(3), finite, samePos: flex.geometry.attributes.position.array === posArr };
});

// ---------------------------------------------------------------------------------------------- 5. the bio layers
out.bio = G(() => {
  const L1 = TX.bioLayers({ glyphs: PM.GLYPHS }), L2 = TX.bioLayers({ glyphs: PM.GLYPHS });
  const N = 32 * 32, layer = (i) => L1.data.subarray(i * N * 4, (i + 1) * N * 4);
  const meanLum = (i) => { const d = layer(i); let s = 0; for (let k = 0; k < N; k++) s += d[k * 4] * 0.299 + d[k * 4 + 1] * 0.587 + d[k * 4 + 2] * 0.114; return s / N / 255; };
  const detail = {};
  for (const n of ['bio_chitin', 'bio_bone', 'bio_flesh', 'bio_resin', 'bio_sinew', 'bio_cart', 'bio_scale', 'bio_vein', 'bio_conduit']) detail[n] = +meanLum(L1.index.get(n)).toFixed(3);
  // the 18 zone glyphs: a stroke's line at 255, nothing at the strip's edges
  const g = TX.GLYPH_TEX, zones = [];
  for (let slot = 0; slot < 18; slot++) {
    const d = layer(g.L0 + (slot >> 3)), strip = (slot >> 2) & 1, ch = slot & 3;
    let max = 0, edge = 0;
    for (let y = 0; y < g.STRIP; y++) for (let x = 0; x < 32; x++) {
      const v = d[((strip * g.STRIP + y) * 32 + x) * 4 + ch];
      max = Math.max(max, v);
      if (y === 0 || y === g.STRIP - 1 || x === 0 || x === 31) edge = Math.max(edge, v);
    }
    zones.push([max, edge]);
  }
  const face = (k) => { const d = layer(L1.index.get('bio_face' + k)); let dark = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 200) dark++; return { corner: d[3], dark }; };
  const memb = layer(L1.index.get('bio_memb'));
  let mLo = 0, mHi = 0;
  for (let i = 3; i < memb.length; i += 4) { if (memb[i] < 20) mLo++; if (memb[i] > 240) mHi++; }
  const plain = TX.bioLayers({});
  let plainGlyph = 0;
  for (const v of plain.data.subarray(g.L0 * N * 4, (g.L0 + 3) * N * 4)) plainGlyph = Math.max(plainGlyph, v);
  const relief = {};                                                   // the height a lit detail layer carries in alpha
  for (const n of ['bio_chitin', 'bio_bone', 'bio_flesh', 'bio_sinew', 'bio_cart']) {
    const d = layer(L1.index.get(n)); let lo = 255, hi = 0;
    for (let i = 3; i < d.length; i += 4) { lo = Math.min(lo, d[i]); hi = Math.max(hi, d[i]); }
    relief[n] = hi - lo;
  }
  const ev = layer(L1.index.get('bio_env'));
  let eMean = 0, eMax = 0;
  for (let k = 0; k < N; k++) { const l = ev[k * 4] * 0.299 + ev[k * 4 + 1] * 0.587 + ev[k * 4 + 2] * 0.114; eMean += l / N / 255; eMax = Math.max(eMax, l / 255); }
  return { names: L1.names, count: L1.count, size: L1.size, same: L1.data.every((v, i) => v === L2.data[i]), detail, zones, faces: [0, 1, 2, 3].map(face), memb: [mLo, mHi], plainGlyph,
    relief, env: [+eMean.toFixed(3), +eMax.toFixed(3)] };
});

// ---------------------------------------------------------------------------------------------- 6. the materials in Node
out.mats = G(() => {
  const U = M.makeUniforms(), tex = M.deviceTextures(), m = M.makeMaterials(U, tex);
  const names = Object.keys(m);
  const v = m.mv('flesh', 'BREATHE'), v2 = m.mv('flesh', 'BREATHE'), sk = m.mv('bone', 'SKIN'), bad = m.mv('glassF', 'BREATHE'), mb = m.mv('membF', 'BREATHE');
  const w = M.warmScene(m, { all: true });
  // the lamps: a strength moves at most 0.2 a frame; a slot given another lamp fades out where it was, then moves
  const U2 = M.makeUniforms(), L = U2.uLamps.value[0], seq = [];
  let jump = 0, prev = L.w;
  for (let f = 0; f < 10; f++) { M.stepLamp(U2, 0, 'a', 1, 2, 3, 1, null); jump = Math.max(jump, Math.abs(L.w - prev)); prev = L.w; }
  const atA = L.w;
  for (let f = 0; f < 12; f++) { M.stepLamp(U2, 0, 'b', 9, 9, 9, 1, null); jump = Math.max(jump, Math.abs(L.w - prev)); prev = L.w; seq.push([+L.w.toFixed(2), L.x]); }
  const fadeFirst = seq.findIndex((e) => e[1] === 9) >= seq.findIndex((e) => e[0] === 0);
  // junk from a tile never breaks the lamps every lit surface reads (CLIENT 0.2 #5): strengths stay in 0..1 and places and
  // colours finite, a strength still moves at most 0.2 a frame, and a slot fed junk - or poisoned from outside - lights
  // again when it is given a good lamp
  const U3 = M.makeUniforms(), L3 = U3.uLamps.value, C3 = U3.uLampC.value;
  const junk = [NaN, Infinity, -Infinity, 'x', '0.5', undefined, null, {}, [], -3, 7, 1e308];
  let junkOk = true, junkJump = 0;
  for (let f = 0; f < 120; f++) {
    const before = L3.map((v) => v.w), j = junk[f % junk.length];
    M.stepLamp(U3, 0, 'a', 1, 2, 3, j, null);                                            // a junk strength
    M.stepLamp(U3, 1, 'b', j, 2, 3, 1, null);                                            // a junk place
    M.stepLamp(U3, 2, j, 1, j, 3, 1, { isColor: true, r: NaN, g: 1, b: 1 });             // a junk id and place, a junk colour
    M.stepLamp(U3, 3, 'd', 4, 5, 6, f % 2 ? 1 : j, new THREE.Color(NaN, 0, 1));          // a good lamp, every other want junk
    M.stepLamp(U3, 4, 'e', 1, 1, 1, j, j);
    M.stepLamp(U3, j, 'k', 0, 0, 0, 1);                                                  // a junk slot
    M.stepLamp(null, 0, 'a', 1, 2, 3, 1); M.stepLamp({}, 0, 'a', 1, 2, 3, 1);            // no uniforms at all
    L3.forEach((v, i) => { junkJump = Math.max(junkJump, Math.abs(v.w - before[i])); if (![v.x, v.y, v.z, v.w].every(Number.isFinite) || v.w < 0 || v.w > 1) junkOk = false; });
    for (const c of C3) if (![c.r, c.g, c.b].every(Number.isFinite)) junkOk = false;
  }
  L3[5].set(NaN, NaN, NaN, NaN);                                                         // poisoned from outside
  for (let f = 0; f < 6; f++) M.stepLamp(U3, 5, 'good', 1, 2, 3, 1, null);
  for (let f = 0; f < 9; f++) M.stepLamp(U3, 1, 'b', 9, 2, 3, 1, null);
  const healed = L3[5].w === 1 && L3[5].x === 1 && L3[1].w === 1 && L3[1].x === 9;
  return { lit: Object.keys(M.LIT).every((k) => m[k] && m[k].isShaderMaterial), names, variant: !!v && v === v2 && 'BREATHE' in v.defines && v.userData.per.uAmp === 0.02,
    skin: !!sk && 'SKIN' in sk.defines && sk.userData.per.uBones.length === 24, sameUniforms: v.uniforms.uTime === m.flesh.uniforms.uTime && v.uniforms.uTime === U.uTime,
    unknown: bad === m.glassF, memb: !!mb && 'BREATHE' in mb.defines, bio: !!tex.bio && tex.bio.image.depth === 21 && U.uBio.value === tex.bio,
    forms: M.PROGRAM_FORMS.length, warm: w.scene.children.length, warmForms: w.made.length, jump: +jump.toFixed(3), atA: +atA.toFixed(2), fadeFirst, litAgain: seq[seq.length - 1][0] > 0 && seq[seq.length - 1][1] === 9,
    junkOk, junkJump: +junkJump.toFixed(3), healed, lampsNow: L3.map((v) => +v.w.toFixed(2)),
    hidden: !Object.keys(m).includes('mv') && typeof m.mv === 'function',
    // the art pass's surface (WP-10b): every lit material its fixed uSurf (F0, roughness, crease, translucency, each in
    // 0..1), the contact darkness off until a device names its floor (uFloorY -1e4), the glass's etching off (uEtch 0),
    // the shared grade (uTone 0.4: the factory's look) and the cheap level's switch (uSheen 1: the full surface); the hall
    // picture is the env layer the shaders read
    surf: Object.keys(M.LIT).every((k) => { const u = m[k].uniforms.uSurf, v = u && u.value; return !!v && v.isVector4 && [v.x, v.y, v.z, v.w].every((x) => x >= 0 && x <= 1); }),
    floorOff: Object.keys(M.LIT).every((k) => m[k].userData.per.uFloorY === -1e4), etchOff: m.glassF.userData.per.uEtch === 0 && m.glassB.userData.per.uEtch === 0,
    tone: U.uTone && U.uTone.value, sheen: U.uSheen && U.uSheen.value, envLayer: M.ENV_LAYER, envName: TX.BIO_LAYERS[M.ENV_LAYER],
    envRead: M.LIT_FRAG.includes('envAt(') && M.GLASS_FRAG.includes('envSky(') && M.MEMB_FRAG.includes('envSky(') && M.FLUID_FRAG.includes('envSky(') };
});
// ---------------------------------------------------------------------------------------------- 7. the shared grade and sheen
// (WP-10b repair, finding 4) uTone and uSheen change every lit surface at once: the hub moves them only through stepTone
// and stepSheen, at most SURF_STEP a frame, junk wants counting as the default and a poisoned value set back; the shaders
// read the reflection at one level a material (no level boundary on a surface) and scale uSheen's terms (no switch at 0)
out.surf = G(() => {
  const U = M.makeUniforms(), seq = [];
  let jump = 0, prev = U.uSheen.value;
  for (let f = 0; f < 30; f++) { M.stepSheen(U, 0); jump = Math.max(jump, Math.abs(U.uSheen.value - prev)); prev = U.uSheen.value; seq.push(+U.uSheen.value.toFixed(3)); }
  const sheenFrames = seq.indexOf(0) + 1;
  let tj = 0, tp = U.uTone.value;
  for (let f = 0; f < 30; f++) { M.stepTone(U, 1); tj = Math.max(tj, Math.abs(U.uTone.value - tp)); tp = U.uTone.value; }
  const toneTop = U.uTone.value;
  const junk = [];
  for (const j of [NaN, Infinity, 'x', null, undefined, {}, -3, 7]) { const before = U.uSheen.value; M.stepSheen(U, j); junk.push(Math.abs(U.uSheen.value - before) <= M.SURF_STEP + 1e-9 && U.uSheen.value >= 0 && U.uSheen.value <= 1); }
  U.uTone.value = NaN; M.stepTone(U, 0.4); const healed = U.uTone.value === 0.4;
  let quiet = true; try { M.stepSheen(null, 0); M.stepSheen({}, 0); M.stepTone({ uTone: null }, 0); } catch (e) { quiet = false; }
  return { step: M.SURF_STEP, jump: +jump.toFixed(4), sheenFrames, toneJump: +tj.toFixed(4), toneTop, junkOk: junk.every(Boolean), healed, quiet,
    fracLod: /envSky\(reflect\(-V, N\), floor\(1\.0 \+ uSurf\.y \* 4\.0\)/.test(M.LIT_FRAG) && !/envSky\(reflect\(-V, N\), [^,]*\bro\b/.test(M.LIT_FRAG),
    scaled: /curv \*= ks/.test(M.LIT_FRAG) && /near \* ks;/.test(M.LIT_FRAG) && /mix\(0\.3, smoothstep/.test(M.LIT_FRAG) };
});
console.log(JSON.stringify(out));
"""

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


def main():
    t0 = time.time()
    node = shutil.which("node") or ("/opt/node22/bin/node" if os.path.exists("/opt/node22/bin/node") else None)
    if not node:
        print("     (Node.js not installed: nothing to run)")
        return 0
    tmp = tempfile.mkdtemp(prefix="hollow_biomech_")
    try:
        three = "file://" + os.path.join(ROOT, "web", "lib", "three.module.min.js").replace("\\", "/")
        counted = "file://" + os.path.join(tmp, "three_counted.mjs").replace("\\", "/")
        for sub in [""] + sorted(d for d in os.listdir(os.path.join(ROOT, "web", "js")) if os.path.isdir(os.path.join(ROOT, "web", "js", d))):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            src = os.path.join(ROOT, "web", "js", sub)
            for name in os.listdir(src):
                if not name.endswith(".js"):
                    continue
                with open(os.path.join(src, name), "r", encoding="utf-8") as f:
                    txt = f.read().replace("from 'three'", "from '%s'" % counted)
                with open(os.path.join(tmp, "js", sub, name), "w", encoding="utf-8") as f:
                    f.write(txt)
        with open(os.path.join(tmp, "three_counted.mjs"), "w", encoding="utf-8") as f:
            f.write(COUNTED_THREE % (three, three))
        with open(os.path.join(tmp, "package.json"), "w") as f:
            f.write('{"type": "module"}')
        with open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8") as f:
            f.write(RUN_JS)
        r = subprocess.run([node, os.path.join(tmp, "run.mjs"), "file://" + tmp.replace("\\", "/")], capture_output=True, text=True, timeout=120, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            check(False, "the part library ran in Node (%s)" % (r.stderr.strip()[-1500:] or r.stdout.strip()[-1500:]))
            return 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 1. every generator
    gens = res["gens"]
    errs = {k: (v.get("err1") or v.get("err0.45")) for k, v in gens.items() if v.get("err1") or v.get("err0.45")}
    check(not errs, "every generator runs at both qualities (%d generators; %s)" % (len(gens), errs or "no error"))
    bad = {k: v["bad1"] + v["bad0.45"] for k, v in gens.items() if not errs.get(k) and (v["bad1"] or v["bad0.45"])}
    check(not bad, "finite positions and uv, unit normals, aT and aW in range, indices in range, at both qualities (%s)" % (bad or "all"))
    wind = {k: (v["wind1"], v["wind0.45"]) for k, v in gens.items() if not errs.get(k) and min(v["wind1"], v["wind0.45"]) < 0.97}
    check(not wind, "every triangle is wound with its normals (>= 97 %% of each part's; %s)" % (wind or "all"))
    off = {k: (gens[k]["v1"], n) for k, n in COUNTS.items() if k in gens and not errs.get(k) and not (0.75 * n <= gens[k]["v1"] <= 1.25 * n)}
    check(not off and all(k in gens for k in COUNTS), "vertex counts at full quality within 25 %% of their pinned counts (%s)" % (off or "%d pinned" % len(COUNTS)))
    print("     vertex counts (full / far quality): %s" % ", ".join("%s %d/%d" % (k, v["v1"], v["v0.45"]) for k, v in gens.items() if not errs.get(k)))
    nofewer = {k: (v["v1"], v["v0.45"]) for k, v in gens.items() if not errs.get(k) and v["v0.45"] > v["v1"] * 0.8}
    check(not nofewer, "the far quality makes each part lighter (at most 80 %% of its vertices; %s)" % (nofewer or "all"))
    seeded = [k for k, v in gens.items() if not errs.get(k) and not v.get("same")]
    check(not seeded, "every part is the same each time it is made (seeded: %s)" % (seeded or "all"))
    need = {"ribTube": "aW", "sac": "aW", "bellows": "aW", "ringTube": "aR", "vesselFluid": "aT", "cable": "aT", "coral": "aT", "plates": "aK", "vertebralArch": "aK", "tendrilBundle": "aW",
            "conduitSheath": "aW", "ribBellowsPleats": "aW", "flaskFluid": "aT", "webbing": "aW", "bundleStrands": "aT", "hide": "aP", "hideWide": "aP",
            "ribsHorn": "aP", "capsulePad": "aP", "seat_couch_backPad": "aP"}
    lack = [k for k, a in need.items() if a not in gens.get(k, {}).get("attrs1", [])]
    check(not lack, "the animated parts carry the attributes their shaders read (%s)" % (lack or need))

    # 1b. WP-10's shapes stay reachable exactly, and the art pass's defaults cost no more than WP-10's
    v1 = res.get("v1") or {}
    fps = v1.get("fps") or {}

    def same_fp(a, b):
        if not isinstance(a, list) or not isinstance(b, list) or len(a) != len(b):
            return False
        for x, y in zip(a, b):
            if x is None or y is None:
                if x is not y:
                    return False
            elif abs(x - y) > 1e-3 + 1e-7 * abs(y):
                return False
        return True
    differ = {k: (fps.get(k) or [None])[0] for k, want in WP10_FP.items() if not same_fp(fps.get(k), want)}
    check(not v1.get("err") and not differ and fps.get("mixed") not in (None, WP10_FP["ribCage"][0]),
          "WP-10's shapes stay reachable exactly: vertebra and vertebralArch {style: 'v1'}, ribCage {style: 'tube'} (its round ribs on WP-10's "
          "spine, axis z and the lung's cage too), ribArch {style: 'v1'} and seatGeo / seatRow {style: 'v1'} (the throne's, seatN's and "
          "trough's frames) make WP-10's geometry again, every attribute (%d fingerprints from 8214747; %s)" % (len(WP10_FP), differ or "all equal"))
    cost = v1.get("cost") or {}
    heavier = {}
    for k, (tris, verts) in WP10_COST.items():
        c = cost.get(k)
        if not isinstance(c, list) or c[0][0] > tris[0] or c[0][1] > tris[1] or c[1][0] > verts[0] or c[1][1] > verts[1]:
            heavier[k] = (c, (tris, verts))
    check(not heavier, "the art pass's defaults cost no more than WP-10's at either quality - triangles and vertices of the new vertebra, "
          "spines, band-ribbed cages (the Choir Lung's, the Root Bloom's trough), arches and spined seats (%s)"
          % (heavier or ", ".join("%s %d/%d tris (WP-10 %d/%d)" % (k, cost[k][0][0], cost[k][0][1], t[0], t[1]) for k, (t, _) in WP10_COST.items())))

    # 2. frames and mergeX
    fr = res["frames"]
    check(not fr.get("err") and fr["worst"] > 0.7 and fr["tilted"] > 0.7 and fr["orthogonal"], "the sweep's frames never flip along an S-curve (worst dot %s, a tilted climb %s)" % (fr.get("worst"), fr.get("tilted")))
    check(not fr.get("err") and fr["closedMeets"] > 0.999, "a closed ring's last frame meets its first (%s)" % fr.get("closedMeets"))
    mg = res["merge"]
    check(not mg.get("err") and mg["attrs"] == ["aT", "aW", "aR", "aK"] and mg["count"] == mg["parts"] and mg["kKept"] and mg["zeroWhereLacking"] and mg["rKept"] and mg["sphere"],
          "mergeX keeps every custom attribute, 0 where a part lacks it (%s)" % mg)
    check(not mg.get("err") and mg.get("tissue") and mg.get("bare"),
          "a pad's tissue goes with it through mergeX and merge into any other part - a far pad joins the bone and stays hide - and what is no pad has none (%s, %s)"
          % (mg.get("tissue"), mg.get("bare")))

    # 3. the car and the seats
    car = res["car"]
    if car.get("err"):
        check(False, "the transit car is made and measured (%s)" % car["err"])
    else:
        d, op, ha = car["dims"], car["dims"]["opening"], car["ha"]
        check(car["keys"] == ["dims", "frame", "hatch", "pad", "shell"] and car["inWindow"] == 0 and car["beside"] > 20 and car["spread"] < 2e-3 and car["offSide"] == 0,
              "the transit car is an opaque round hull open on its right side under a hatch - no glass, no seam to split (audit A4; %d rings round its "
              "axis, %d hull triangles over the opening, %d beside it)" % (car["rings"], car["inWindow"], car["beside"]))
        cv = car["covers"]
        check(car["overAfter"] == 0 and cv[0] <= -ha + 0.02 and cv[1] >= ha - 0.02 and cv[2] <= op["z"][0] + 0.01 and cv[3] >= op["z"][1] - 0.01,
              "its hatch covers the opening at rest and, slid round the hull over the roof by dims.slide (%.2f rad), leaves it clear (%s)" % (d["slide"], cv))
        zl, yh, sill = op["z"][1] - op["z"][0], op["y"][1] - d["floor"], op["y"][0] - d["floor"]
        check(zl >= 0.9 and yh >= 1.35 and sill <= 0.1 and op["z"][0] + 0.3 <= d["seat"][2] <= op["z"][1] - 0.3,
              "she can step out sideways from her seat: the opening is %.2f m long, its top %.2f m over the floor, its sill %.2f m (errata 5.3)" % (zl, yh, sill))
        check(car["far"] <= d["passR"] + 1e-4 and d["passR"] <= 0.95,
              "nothing of the car reaches farther from its axis than dims.passR (%.3f m), within the station's 0.95 m tube (CLIENT 6.31)" % d["passR"])
        figs = car["fig"]
        bad = [f for f in figs if f["worst"] < 0.03 or f["low"] < d["floor"] - 0.015 or not f["slat"] or f["n"] < 500]
        worst = min(figs, key=lambda f: f["worst"]) if figs else {}
        check(len(figs) == 9 and not bad,
              "every captive of 1.50 - 1.85 m (a top bun, two buns, a braid) sits upright in it, knees up, at least 3 cm from the hull and her feet on "
              "the floor (audit A4; the closest %s m at the %s of the %s m woman; crowns %s; %s)"
              % (worst.get("worst"), worst.get("at"), worst.get("h"), sorted({f["crown"] for f in figs})[-3:], bad or "all fit"))
        check(abs(car["padTop"] - d["seat"][1]) <= 0.02 and abs(d["seat"][1] - d["floor"] - 0.11) < 1e-6,
              "her seat's hide is 0.11 m over the car's floor, its top under her origin (pad top %s, seat %.3f)" % (car["padTop"], d["seat"][1]))
    se = res["seats"]
    sres = se.get("res") or {}
    # the table, pinned here as literals: surface height, back angle from vertical, arm rests (height, x)
    defs = {t: (v["h"], "lying" if v["lying"] else v["back"], tuple(v["arm"]) if v["arm"] else None, v["raise"]) for t, v in sres.items()}
    check(not se.get("err") and defs == SEATS,
          "the seats' table is CLIENT 5.2's (surface heights, back angles, arm rests; the board's head raised 0.35; the hammock "
          "gone - audit A3; the car's seat low, knees up - errata 5.3; %s)" % ({t: (defs.get(t), SEATS.get(t)) for t in set(defs) | set(SEATS) if defs.get(t) != SEATS.get(t)} or "as pinned"))
    badseat = {}
    for t, (h, back, arm, raise_) in SEATS.items():
        m = sres.get(t) or {}
        lo, hi = (h - 0.06, h + 0.08) if back == "lying" else (h - 0.02, h + 0.05)
        if not (lo <= m.get("top", -9) <= hi):
            badseat[t] = ("surface", h, m.get("top"))
        if back not in (None, "lying") and not abs((m.get("backAt") if m.get("backAt") is not None else 9) - back) <= 0.05:
            badseat[t] = ("back", back, m.get("backAt"))
        if arm and not (arm[0] <= m.get("armAt", [-9, 0])[0] <= arm[0] + 0.06 and abs((m.get("armAt", [0, -9])[1] or -9) - arm[1]) <= 0.02):
            badseat[t] = ("arms", arm, m.get("armAt"))
    check(not se.get("err") and not badseat and sres.get("couch", {}).get("hinged"),
          "every seat's geometry is where CLIENT 5.2 puts her: its hide's top at the surface height, the back at its angle, the arm "
          "rests at their height and width (%s)" % (badseat or {t: (m["top"], m.get("backAt"), m.get("armAt")) for t, m in sres.items()}))
    check(not se.get("err") and not se["hammock"] and se["fallback"], "no membrane sling is a seat; asked for one, a couch is made (audit A3)")
    co = se.get("couch") or {}
    check(not se.get("err") and co.get("boneOnly") and co.get("hide") and co["backPad"] > 100 and co["rowFrame"] == co["wantFrame"] and co["rowPad"] == co["wantPad"],
          "a couch's hinged back is its bone (back) and its hide (backPad) on one hinge, and a row of couches puts each back's hide "
          "with the pads, its bone with the frame (CLIENT 5.2's couch for five kinds; %s)" % co)

    # 3a. the pads: living material, near and far, in every seat (package PADS)
    pa = res.get("pads") or {}
    if pa.get("err") or not pa:
        check(False, "the seats' pads are made and measured (%s)" % (pa.get("err") or "nothing came back"))
    else:
        R = pa["res"]
        wantpads = {t + st + q for t in SEATS for st in ("", "v1") for q in ("1", "0.45")} | {"car1", "car0.45"}
        soft = {k: (v["bare"], v["loose"], v["frameTissue"]) for k, v in R.items() if v["bare"] or v["loose"] or v["frameTissue"]}
        check(set(R) == wantpads and not soft,
              "every pad is living tissue at every vertex - hide, tendon or horn, 0..0.99 taut (aP) - near and far, by default, in WP-10's style and in "
              "the car, and no bone is (%d pads; %s)" % (len(R), soft or "all"))
        strung = {k: v["codes"] for k, v in R.items() if "v1" not in k and (v["codes"][1] < 40 or (not k.endswith("0.45") and v["codes"][2] < 60))}
        check(not strung, "... each a hide (near, with its tendons strained over it and bound into its edge; hide / tendon vertices: %s)"
              % (strung or ", ".join("%s %d/%d" % (k[:-1], v["codes"][1], v["codes"][2]) for k, v in R.items() if k.endswith("1") and "v1" not in k)))
        full = {k: v["hollow"] for k, v in R.items() if "v1" not in k and not (v["hollow"] is not None and v["hollow"] > 2)}
        check(not full, "... drawn over its ribs and hollow between them, never full like a cushion or a quilt (mm its middles lie under its ribs: %s)"
              % (full or {k: v["hollow"] for k, v in R.items() if "v1" not in k}))
        # (a trough's far hide has no ribs drawn under it)
        poke = {k: v["through"] for k, v in R.items() if "v1" not in k and not (v["through"] and v["through"][0] == 0 and v["through"][2] > (0 if k == "trough0.45" else 30))}
        check(not poke, "... and no bone comes through it, near or far (points of bone proud of a hide, by mm, of how many near one: %s)"
              % (poke or "none of %d" % sum(v["through"][2] for k, v in R.items() if "v1" not in k)))
        gr = pa["grown"]
        check(gr[0] == 24 * len(SEATS) and gr[1] == 0 and gr[2] > 2,
              "... whatever its seed: over %d more pads no bone comes through and every hide is hollow (least by %s mm; %s)" % (gr[0], gr[2], gr[3][:8] or "none"))
        check(R["car1"]["floor"] >= 0 and R["car0.45"]["floor"] >= 0, "the car's pad stays over the car's floor (%s, %s m)" % (R["car1"]["floor"], R["car0.45"]["floor"]))
        dear = {t: (pa["cost"].get(t), list(w)) for t, w in SEAT_COST.items() if not pa["cost"].get(t) or any(c > m for c, m in zip(pa["cost"][t], w))}
        check(not dear, "dressing the pads costs no seat a triangle more, near or far (%s)"
              % (dear or ", ".join("%s %d/%d of %d/%d" % ((t,) + tuple(pa["cost"][t]) + w) for t, w in SEAT_COST.items())))
        un = pa["under"]
        check(un[0] <= 0.46 + 1e-6 and un[1] <= 0.46 + pa["tendon"] + 1e-6,
              "a hide never rises over the height it is told to lie under, its tendons no more than TENDON over it (%s; HIDE %s, TENDON %s)" % (un, pa["hide"], pa["tendon"]))
        # colour: hue 25 .. 70 (amber, bone, umber) or, for veins and gaps, up to 170 (ichor's green); never red, pink or magenta
        hues = {k: v for k, v in pa["looks"].items() if not (25 <= v[0] <= (170 if k.endswith("dark") or k.endswith("ichor") else 70)) or v[1] > 0.75}
        check(len(pa["looks"]) == 10 and not hues, "the pads' colours are dark bone, amber and ichor: none red, pink or magenta (hue, saturation, value: %s)" % (hues or pa["looks"]))
        shiny = {k: v for k, v in pa["surface"].items() if v[0] > 0.25 or v[1] < 0.7 or v[2] > 0.03}
        check(set(pa["surface"]) == {"hide", "tendon", "horn"} and not shiny, "... and matte: gloss at most 0.25, roughness at least 0.7, reflectance at most 0.03 (%s)" % (shiny or pa["surface"]))
        check(pa["read"] and pa["decode"] and pa["matte"] and pa["handed"] and pa["every"],
              "the lit shader reads them so in every lit material: a tissue's code from aP as biomech.js writes it (0, and a stale 0 or 1, no pad), its colours and "
              "surface from PADS, nothing of the hall mirrored in it (%s)" % {k: pa[k] for k in ("read", "decode", "matte", "handed", "every", "tissue")})
        # hide, tendon, hide from underneath, tendon from underneath, horn, no pad: how much nearer (m) each is drawn, the eye 0.3 .. 30 m off
        de = pa["depth"]
        check(len(de) == 5 and all(0.004 < d[0] < d[1] < 0.06 and d[2:] == [0, 0, 0, 0] for d in de) and all(a[0] < b[0] for a, b in zip(de, de[1:])),
              "a hide is drawn over the ribs it lies on, its tendons over the hide, however far off the eye - never so far over them that they show through her - "
              "and from underneath the ribs come first (nearer by, m: %s)" % (de,))

    ed = res.get("edges") or {}
    check(not ed.get("err") and ed.get("sacPoint") is True and ed.get("sacJunk") is True and ed.get("deepNeck") is True and ed.get("ribbonNoCam", 0) > 0.09
          and ed.get("ribbonAlong", 0) > 0.09 and ed.get("skinClamped"),
          "odd inputs stay finite: a sac of size 0 or junk, a vessel whose neck is deeper than itself, a ribbon with no camera standing "
          "upright or seen along its length (its width kept), SKIN's bone index clamped to the 24 bones (%s)" % ed)
    fo = ed.get("forms") or {}
    check(not ed.get("err") and fo.get("n", 0) >= 86 and not fo.get("bad"),
          "the art pass's forms fail soft (CLIENT 0.2 #5): fed paths of no length, one point, none or a NaN point, and sizes of 0, NaN, "
          "negative or a string, every one of %s cases makes finite geometry and none throws (%s)" % (fo.get("n"), fo.get("bad") or "all finite"))

    # 4. nothing made per frame
    al = res["alloc"]
    check(not al.get("err") and al["made"] == 0 and al["arrays"] == 0 and al["finite"] and al["samePos"],
          "600 frames of flex tubes, ribbons, spans, reaches and lamps make no THREE object and no typed array (%s)" % al)
    check(not al.get("err") and al["reach"] == 1 and float(al["lenErr"]) < 1e-4 and al["far"] < 1 and abs(al["farEnd"] - 1.1) < 0.01,
          "ik2 reaches what it can with its bones' lengths kept, and stretches toward what it cannot (%s)" % al)

    # 5. the bio layers
    bio = res["bio"]
    names = ["bio_chitin", "bio_bone", "bio_flesh", "bio_resin", "bio_memb", "bio_sinew", "bio_cart", "bio_scale", "bio_coral", "bio_glyph0",
             "bio_glyph1", "bio_glyph2", "bio_glyph3", "bio_face0", "bio_face1", "bio_face2", "bio_face3", "bio_vein", "bio_conduit", "bio_noise",
             "bio_env"]
    check(not bio.get("err") and bio["names"] == names and bio["count"] == 21 and bio["size"] == 32 and bio["same"],
          "21 bio layers of 32 x 32 in the order the materials read them, painted the same every time (%s)" % (bio.get("err") or bio["names"][:4]))
    flat = {k: v for k, v in (bio.get("relief") or {}).items() if v < 120}
    check(not bio.get("err") and bio.get("relief") and not flat,
          "the lit detail layers carry their height in alpha, a relief of at least 120 of 255 (%s)" % (flat or bio.get("relief")))
    env = bio.get("env") or [1, 0]
    check(not bio.get("err") and env[0] < 0.2 and env[1] > 0.4, "the hall the glossy surfaces mirror is dark but for its lamps (mean %s, brightest %s)" % tuple(env))
    far = {k: v for k, v in (bio.get("detail") or {}).items() if not 0.38 <= v <= 0.5}
    check(not bio.get("err") and not far, "the detail layers' mean brightness is 0.45, so a material keeps its colour (%s)" % (far or bio.get("detail")))
    zones = bio.get("zones") or []
    check(len(zones) == 18 and all(mx >= 225 for mx, _ in zones) and all(e == 0 for _, e in zones),
          "each of the 18 zone glyphs is a distance field peaking on its stroke (within half a texel) and 0 at its strip's edges (%s)"
          % ([z for z in zones if z[0] < 225 or z[1]][:4] or "18 fields"))
    faces = bio.get("faces") or []
    check(len(faces) == 4 and all(f["corner"] == 0 and f["dark"] >= 6 for f in faces), "the stand-ins' four faces are dark marks on nothing (%s)" % faces)
    check(bio.get("memb") and bio["memb"][0] > 100 and bio["memb"][1] > 20 and bio["plainGlyph"] == 0,
          "the membrane layer is veins on clear skin; without the glyph table the glyph fields are empty (%s, %s)" % (bio.get("memb"), bio.get("plainGlyph")))

    # 6. the materials
    ma = res["mats"]
    check(not ma.get("err") and ma["lit"] and ma["bio"] and ma["hidden"], "every lit material is made, the bio array is the materials' (uBio), mv is no material (%s)"
          % (ma.get("err") or ma["names"]))
    check(not ma.get("err") and ma.get("surf") and ma.get("floorOff") and ma.get("etchOff") and ma.get("tone") == 0.4 and ma.get("sheen") == 1
          and ma.get("envName") == "bio_env" and ma.get("envRead"),
          "the art pass's surface: every lit material's uSurf in 0..1, contact darkness off until a device names its floor, etching off, "
          "the grade 0.4 and the full surface by default, the hall picture (%s, layer %s) mirrored by lit, glass, membrane and fluid" % (ma.get("envName"), ma.get("envLayer")))
    check(not ma.get("err") and ma["variant"] and ma["skin"] and ma["memb"] and ma["sameUniforms"] and ma["unknown"],
          "a variant is made once, with its define and its per-device defaults, sharing the hub's uniforms; an unknown define is the material itself")
    check(not ma.get("err") and ma["forms"] <= 32 and ma["warmForms"] >= ma["forms"], "the program forms are at most 32, and the warm-up scene holds each (%s forms, %s objects)"
          % (ma.get("forms"), ma.get("warm")))
    check(not ma.get("err") and ma["jump"] <= 0.2 + 1e-9 and ma["atA"] == 1 and ma["fadeFirst"] and ma["litAgain"],
          "a lamp's strength moves at most 0.2 a frame; a slot fades out before it moves, then lights its new lamp (%s)"
          % {k: ma.get(k) for k in ("jump", "atA", "fadeFirst", "litAgain")})
    check(not ma.get("err") and ma["junkOk"] and ma["junkJump"] <= 0.2 + 1e-9 and ma["healed"],
          "junk lamp values from a tile (NaN, infinities, strings, null, a junk place, colour or slot) never break the lamps: strengths "
          "stay in 0..1, places and colours finite, at most 0.2 a frame, and a slot fed junk or poisoned lights again (fail-soft; %s)"
          % {k: ma.get(k) for k in ("junkOk", "junkJump", "healed", "lampsNow")})

    # 7. the shared grade and sheen (finding 4)
    su = res.get("surf") or {}
    check(not su.get("err") and su.get("step") == 0.05 and su.get("jump", 1) <= 0.05 + 1e-9 and su.get("sheenFrames") == 20 and su.get("toneJump", 1) <= 0.05 + 1e-9
          and su.get("toneTop") == 1 and su.get("junkOk") and su.get("healed") and su.get("quiet"),
          "the shared grade and sheen keep the light rule: stepSheen and stepTone move them at most 0.05 a frame (the cheap level reached "
          "over 20 frames, never switched), junk wants count as the default, a poisoned value is set back, no uniforms no throw (%s)" % su)
    check(not su.get("err") and su.get("fracLod") and su.get("scaled"),
          "the mirrored hall is read at one level a material (from its base roughness, never the pixel's: no level boundary, no blotches) and the "
          "lit shader scales its curvature, veins and bone age by uSheen (no switch as it reaches 0) (%s)" % {k: su.get(k) for k in ("fracLod", "scaled")})
    print("\n%s in %.1fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
