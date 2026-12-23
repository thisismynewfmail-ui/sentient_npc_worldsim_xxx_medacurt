"""split - WP-07 (CLIENT 12.1 C0a): cut web/js/hollow/devices.js (as at 2ace123) into devices.js, biomech.js, bmat.js and
anchors.js by moving its lines verbatim (only `export ` added to moved top-level declarations, and the material factory
taken out of DeviceVisuals._makeShared into bmat.js). Every anchor line is asserted first, so a drifted source stops it.

    PYTHONDONTWRITEBYTECODE=1 python3 -B split.py <original devices.js> <output folder>

Writes the four files into <output folder> (the package worktree's web/js/hollow when run for real).
"""
import os
import sys

SRC, OUT = sys.argv[1], sys.argv[2]
L = open(SRC, encoding="utf-8").read().split("\n")


def line(n):
    return L[n - 1]


def R(a, b):
    """lines a..b (1-based, inclusive)"""
    return L[a - 1:b]


def expect(n, start):
    assert line(n).startswith(start), "line %d: %r does not start with %r" % (n, line(n), start)


def exp(lines):
    """`export ` before every top-level const/function (column 0) of the moved lines"""
    return [("export " + s) if (s.startswith("const ") or s.startswith("function ")) else s for s in lines]


# ---- the anchors this cut is made at (2ace123)
for n, s in [(20, "// the chunk so a reload"), (21, "import * as THREE from 'three';"), (22, "import { clamp } from '../util.js';"),
             (23, "import * as DP from '../display_pose.js';"), (25, "const H = 128;"), (32, "const PANEL_KIND = 'hdev';"),
             (33, "const TAU = Math.PI * 2;"), (34, "const UP = new THREE.Vector3(0, 1, 0);"), (35, "const DIRS = "),
             (36, "const HIVE_GLOW = '#5dff8a';"), (37, "// the colour of a gem growing in a gland"), (38, "const GEM = {"),
             (40, "// geode crystals"), (41, "const GEODE = "), (43, "const keyOf = "), (44, "const vOf = "), (45, "const num = "),
             (46, "const c01 = "), (47, "const HEX = "), (48, "const NONE = [];"), (49, "// a value moved toward"), (50, "const toward = "),
             (52, "// '#rrggbb' as written"), (53, "function setHex("), (58, "const rawCol = "), (59, "const hexCol = "),
             (60, "// a small seeded random source"), (61, "function seeded(seed) {"), (65, "function hashKey(s) {"),
             (67, "// -------"), (68, "const GL_COMMON = "), (372, "}`;"), (374, "// Before each draw"), (376, "function APPLY("),
             (382, "}"), (384, "// -------"), (385, "const V3 = "), (491, "const pair = "), (493, "const ell = "),
             (495, "// -------"), (496, "const hasDoc = "), (497, "function canvasTex("), (508, "// what a memory loom draws"),
             (509, "const PANES = "), (510, "function paneAtlas() {"), (558, "}"), (559, "// the dais's glyphs"), (560, "function glyphStrip() {"),
             (575, "}"), (577, "// -------"), (582, "const KIND = Object.create(null);"),
             (667, "// --- frame:"), (668, "const GLAND_C = "), (669, "KIND.frame = {"),
             (773, "// --- cocoon:"), (774, "const COCOON = "), (775, "  [0.17, 2.09]"), (776, "KIND.cocoon = {"),
             (863, "// --- loom:"), (864, "const LOOM_BASES = "), (865, "KIND.loom = {"),
             (953, "// --- memory:"), (954, "const HALO_C = "), (955, "KIND.memory = {"),
             (1043, "// --- cradle:"), (1044, "const CHRYS = "), (1045, "  [0.0, -4.4]];"), (1046, "KIND.cradle = {"),
             (1090, "// --- organ:"), (1091, "const PIPES = "), (1092, "KIND.organ = {"),
             (1156, "// --- dynamo:"), (1157, "const WHEEL_R = 3.5, WHEEL_W = 1.25, WHEEL_C = [0, 0.5, 0];"), (1158, "KIND.dynamo = {"),
             (1256, "// --- maw:"), (1257, "const ARCH = "), (1258, "  [1.52 * k, 1.3, z], [1.45, 0, z]];"), (1259, "const archAt = "),
             (1260, "KIND.maw = {"),
             (1334, "// --- echo:"), (1335, "const BELL = "), (1336, "KIND.echo = {"),
             (1385, "// --- vine:"), (1386, "const VINE = "), (1387, "KIND.vine = {"),
             (1577, "export const DEVICE_KINDS = Object.keys(KIND);"),
             (1624, "  // -------"), (1625, "  _makeShared() {"), (1626, "    const S = this.S = { m: {}, g: {}, tex: {} };"),
             (1627, "    const U = this.U = { uTime: { value: 0 }"), (1630, "    const mk = (frag, per, o = {}) => {"), (1638, "    };"),
             (1639, "    const ll = () => new THREE.Vector3(1, 0, 1);"), (1640, "    const lit = "), (1642, "    S.m.chitin = "),
             (1664, "    S.m.tread = "), (1665, "    S.tex.panes = paneAtlas();"), (1666, "    S.tex.glyphs = glyphStrip();"),
             (1667, "    if (S.tex.glyphs) S.tex.glyphs.wrapS = THREE.RepeatWrapping;"), (1668, "    S.m.tex = mk(TEX_FRAG, { uTex: S.tex.panes,"),
             (1670, "    S.m.pts = mk(PTS_FRAG"), (1671, "    // shared shapes (unit sizes: scaled per use)"),
             (2378, "// -------"), (2380, "const SOUNDING = {")]:
    expect(n, s)
assert len(L) == 2451 and L[-1] == "", len(L)

KIT = ["UP", "V3", "num", "c01", "toward", "setHex", "rawCol", "hexCol", "seeded", "hashKey", "xf", "uvm", "box", "cyl", "sph",
       "torus", "lathe", "tube", "merge", "pair", "ell"]
MATS = ["APPLY", "makeUniforms", "makeMaterials", "deviceTextures"]
CONSTS = ["TAU", "HIVE_GLOW", "DIRS", "GEM", "GEODE", "PANES", "GLAND_C", "GLAND_R", "COCOON", "LOOM_BASES", "HALO_C", "CHRYS",
          "PIPES", "WHEEL_R", "WHEEL_W", "WHEEL_C", "ARCH", "BELL", "VINE"]


def import_line(names, frm, width=150):
    """`import { a, b, ... } from 'x';` wrapped at `width` (continuation lines indented two spaces)"""
    out, cur = [], "import { "
    for i, n in enumerate(names):
        tok = n + (", " if i < len(names) - 1 else " } from '%s';" % frm)
        if len(cur) + len(tok.rstrip()) > width:
            out.append(cur.rstrip())
            cur = "  "
        cur += tok
    out.append(cur)
    return out


# =========================================================================================================== anchors.js
anchors = [
    "// The Hollow devices' constants (CLIENT 0.5 and 12.1 C0a): numbers, colours and names with no import at all, so the",
    "// device code (devices.js, and the kinds_*.js files to come), tether.js, chores.js, the panel and the Node tests can all",
    "// read the same ones raw. Here: the colours the devices glow and grow (the hive's green, the gems, the geodes), the names",
    "// of the memory panes, the four directions, and each v1 kind's anchors, sockets and profiles - the points where other code",
    "// meets the device - in the kind's own frame (metres; origin at the anchor cell's centre on its floor, +x its side, -z",
    "// the way it faces).",
    "",
    "export const TAU = Math.PI * 2;",
    "// the hive's own glow, its lumen green: every device's, unless its tile's cfg.glow names another",
    "export const HIVE_GLOW = '#5dff8a';",
    "// a direction 0..3 (a belt's meta & 3: north, east, south, west) as the step [dx, dz] it points along",
    "export const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];",
] + exp(R(37, 41)) + [
    "// what a memory loom draws out of her: the cells of the pane atlas, in its order (st.img names them; bmat.js draws them)",
] + exp([line(509)]) + [
    "",
    "// ------------------------------------------------------------------------------------------------- each kind's anchors",
    "// frame: the Lumen Gland over her head - its centre and radii (the feed tubes leave from under it)",
] + exp([line(668)]) + [
    "// cocoon: the resin shell's profile [radius, height], lathed round her (the crystals bud on it)",
] + exp(R(774, 775)) + [
    "// loom: the roots of the three tendril-arms under the arch over the desk",
] + exp([line(864)]) + [
    "// memory: the centre of the halo ring over her head",
] + exp([line(954)]) + [
    "// cradle: the chrysalis's profile [radius, height] below its root in the ceiling",
] + exp(R(1044, 1045)) + [
    "// organ: the bone pipes rising behind her [x, top, radius]",
] + exp([line(1091)]) + [
    "// dynamo: the wheel's radius and half-width, and its axle's centre",
] + exp([line(1157)]) + [
    "// maw: the line of one rib of the jaw's arch at depth z (k widens it)",
] + exp(R(1257, 1258)) + [
    "// echo: the bell's profile [radius, height]",
] + exp([line(1335)]) + [
    "// vine: its line down from the ceiling",
] + exp([line(1386)]) + [""]

# =========================================================================================================== biomech.js
biomech = [
    "// The Hollow devices' geometry kit (CLIENT 1 and 12.1 C0a): pure helpers that make a device's parts in metres, in the",
    "// kind's own frame - boxes, cylinders, spheres, tori, lathes and tubes, their texture coordinates in metres (the rib",
    "// patterns keep one pitch on every part), placed by xf and merged into one geometry per part and material - and the small",
    "// value helpers the kinds share: numbers read safely, a glow moved toward its target by at most a step, colours as the",
    "// device shaders take them, a seeded random source and a string hash (a device looks the same in every browser).",
    "// Nothing here makes a scene object or reads the world.",
    "import * as THREE from 'three';",
    "import { clamp } from '../util.js';",
    "import { TAU, HIVE_GLOW } from './anchors.js';",
    "",
    "// ------------------------------------------------------------------------------------------------- values and colours",
    "// world up (read only: what spans and turns are measured from)",
    "export const UP = new THREE.Vector3(0, 1, 0);",
    "// a number from a tile or a state (d when it is not a finite one), and the same clamped to 0..1",
] + exp(R(45, 46)) + R(47, 47) + exp(R(49, 50)) + [""] + exp(R(52, 65)) + [""] + R(384, 384) + exp(R(385, 493)) + [""]

# =========================================================================================================== bmat.js
mat_lines = []
for s in R(1639, 1664) + R(1668, 1670):
    assert s.startswith("    "), s
    s = s[2:]
    s = s.replace("S.m.", "m.").replace("S.tex.panes", "tex.panes")
    mat_lines.append(s)
assert not any("S." in s for s in mat_lines), [s for s in mat_lines if "S." in s]

u_lines = R(1627, 1629)
assert u_lines[0].startswith("    const U = this.U = { ")
u_lines = ["  return { " + u_lines[0][len("    const U = this.U = { "):]] + [s[2:] for s in u_lines[1:]]

mk_body = R(1631, 1637)          # the factory's body (uniforms ... return m)
mk_body = [s[4:] for s in mk_body]

bmat = [
    "// The Hollow devices' shaders, materials and canvas pictures (CLIENT 2 and 12.1 C0a). One set of materials serves every",
    "// device: GLSL3 ShaderMaterials lit as the terrain's blocks are (the sky's light with the sun, and the hive's green lumen",
    "// nodes, failing with its power), fogged and hazed like it, and cut by the F6 cutaway per fragment. A material's",
    "// per-device values (the light where the device stands, its glow, the face to leave open...) are written just before each",
    "// draw by APPLY from the mesh's userData.dv, the material's own defaults (userData.per) standing for whatever a device",
    "// leaves out. devices.js makes the shared uniforms (makeUniforms) and writes them every frame, and makes the pictures",
    "// (deviceTextures) and the materials (makeMaterials) once.",
    "import * as THREE from 'three';",
    "import { TAU, HIVE_GLOW } from './anchors.js';",
    "import { rawCol, hexCol, seeded } from './biomech.js';",
    "",
] + R(67, 67) + exp(R(68, 373)) + exp(R(374, 382)) + [
    "",
    "// ------------------------------------------------------------------------------------------------- the materials",
    "// the uniforms every device material shares (GL_COMMON's, and uPx for the size of points): devices.js writes them each",
    "// frame from the terrain's own",
    "export function makeUniforms() {",
] + u_lines + [
    "}",
    "",
    "// a material of one of the shaders: the shared uniforms, the fixed ones (o.fixed) and the per-device ones with their",
    "// defaults (per: APPLY writes each mesh's own over them before it is drawn)",
    "export function shaderMaterial(U, frag, per, o = {}) {",
] + mk_body + [
    "}",
    "",
    "// every device material by name (U: makeUniforms; tex: deviceTextures)",
    "export function makeMaterials(U, tex) {",
    "  const m = {};",
    "  const mk = (frag, per, o = {}) => shaderMaterial(U, frag, per, o);",
] + mat_lines + [
    "  return m;",
    "}",
    "",
] + R(495, 508) + ["// (its cells in the order of PANES, anchors.js)"] + R(510, 575) + [
    "// the pictures the materials draw (null without a page, as in Node: nothing depends on them): the memory panes, and the",
    "// dais's glyphs (a strip wrapped round its band)",
    "export function deviceTextures() {",
    "  const panes = paneAtlas(), glyphs = glyphStrip();",
    "  if (glyphs) glyphs.wrapS = THREE.RepeatWrapping;",
    "  return { panes, glyphs };",
    "}",
    "",
]
# =========================================================================================================== devices.js
header = R(1, 20) + [
    "//",
    "// Made of three modules beside it (CLIENT 12.1 C0a): biomech.js, the geometry kit the kinds' parts are built with;",
    "// bmat.js, the shaders, the materials and the canvas pictures; anchors.js, the import-free constants - colours, names and",
    "// each kind's anchors and profiles - that tether.js, the panel and the tests can read as well.",
]
IMPORTS = [
    "import { UP, V3, num, c01, toward, setHex, rawCol, hexCol, seeded, hashKey,",
    "  xf, uvm, box, cyl, sph, torus, lathe, tube, merge, pair, ell } from './biomech.js';",
    "import { APPLY, makeUniforms, makeMaterials, deviceTextures } from './bmat.js';",
    "import { TAU, HIVE_GLOW, DIRS, GEM, GEODE, PANES,",
    "  GLAND_C, GLAND_R, COCOON, LOOM_BASES, HALO_C, CHRYS, PIPES, WHEEL_R, WHEEL_W, WHEEL_C, ARCH, BELL, VINE } from './anchors.js';",
]
_names = " ".join(IMPORTS).replace(",", " ").split()
for n in KIT + MATS + CONSTS:
    assert n in _names, n
devices = header + R(21, 23) + IMPORTS + [
    ""] + R(25, 32) + [""] + R(43, 44) + R(48, 48) + [""]
devices += R(577, 667) + R(669, 773) + R(776, 863) + R(865, 953) + R(955, 1043) + R(1046, 1090) + R(1092, 1156) + R(1158, 1256)
devices += R(1259, 1334) + R(1336, 1385) + R(1387, 1625)
devices += [
    "    const S = this.S = { m: {}, g: {}, tex: deviceTextures() };",
    "    this.U = makeUniforms();",
    "    S.m = makeMaterials(this.U, S.tex);",
]
devices += R(1671, 2451)

for name, lines in [("anchors.js", anchors), ("biomech.js", biomech), ("bmat.js", bmat), ("devices.js", devices)]:
    text = "\n".join(lines)
    if not text.endswith("\n"):
        text += "\n"
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote %-11s %5d lines" % (name, text.count("\n")))
