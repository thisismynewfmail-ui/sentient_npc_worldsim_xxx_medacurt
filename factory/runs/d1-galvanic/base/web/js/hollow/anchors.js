// The Hollow devices' constants (CLIENT 0.5 and 12.1 C0a): numbers, colours and names with no import at all, so the
// device code (devices.js, and the kinds_*.js files to come), tether.js, chores.js, the panel and the Node tests can all
// read the same ones raw. Here: the colours the devices glow and grow (the hive's green, the gems, the geodes), the names
// of the memory panes, the four directions, and each v1 kind's anchors, sockets and profiles - the points where other code
// meets the device - in the kind's own frame (metres; origin at the anchor cell's centre on its floor, +x its side, -z
// the way it faces); and the Hollow's glyph script (GLYPHS: the strokes of its 216 composite glyphs and its numerals).

export const TAU = Math.PI * 2;
// the hive's own glow, its lumen green: every device's, unless its tile's cfg.glow names another
export const HIVE_GLOW = '#5dff8a';
// a direction 0..3 (a belt's meta & 3: north, east, south, west) as the step [dx, dz] it points along
export const DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
// the colour of a gem growing in a gland (st.gk, an item key)
export const GEM = { gem_ruby: '#ff2a3c', gem_sapphire: '#3a66ff', gem_emerald: '#22e070', gem_amethyst: '#a95cff', gem_topaz: '#ffad33',
  gem_quartz: '#f4f1ea', gem_diamond: '#cfeaff' };
// geode crystals budding on a cocoon (emerald, sapphire, ruby, diamond, amethyst)
export const GEODE = ['#28d070', '#3d6dff', '#ff3348', '#d8f0ff', '#b061ff'];
// what a memory loom draws out of her: the cells of the pane atlas, in its order (st.img names them; bmat.js draws them)
export const PANES = ['town', 'face', 'road', 'map', 'home', 'kin', 'river', 'blur'];

// ------------------------------------------------------------------------------------------------- each kind's anchors
// frame: the Lumen Gland over her head - its centre and radii (the feed tubes leave from under it)
export const GLAND_C = [0, 2.55, 0.10], GLAND_R = [0.27, 0.31, 0.27];
// cocoon: the resin shell's profile [radius, height], lathed round her (the crystals bud on it)
export const COCOON = [[0.0, 0.0], [0.36, 0.02], [0.44, 0.25], [0.47, 0.6], [0.47, 1.05], [0.46, 1.35], [0.4, 1.58], [0.35, 1.8], [0.29, 1.97],
  [0.17, 2.09], [0.0, 2.14]];
// loom: the roots of the three tendril-arms under the arch over the desk
export const LOOM_BASES = [[-0.24, 1.93, -0.88], [0, 2.02, -0.86], [0.24, 1.93, -0.88]];
// memory: the centre of the halo ring over her head
export const HALO_C = [0, 1.62, 0.05];
// cradle: the chrysalis's profile [radius, height] below its root in the ceiling
export const CHRYS = [[0.0, -1.98], [0.14, -2.02], [0.33, -2.25], [0.48, -2.6], [0.55, -3.0], [0.55, -3.35], [0.48, -3.75], [0.32, -4.08], [0.12, -4.32],
  [0.0, -4.4]];
// organ: the bone pipes rising behind her [x, top, radius]
export const PIPES = [[-0.5, 6.3, 0.07], [-0.26, 7.9, 0.09], [0, 9.0, 0.11], [0.26, 7.7, 0.09], [0.5, 6.0, 0.07]];
// dynamo: the wheel's radius and half-width, and its axle's centre
export const WHEEL_R = 3.5, WHEEL_W = 1.25, WHEEL_C = [0, 0.5, 0];
// maw: the line of one rib of the jaw's arch at depth z (k widens it)
export const ARCH = (z, k = 1) => [[-1.45, 0, z], [-1.52 * k, 1.3, z], [-1.25 * k, 2.7, z], [-0.62 * k, 3.7, z], [0, 4.0, z], [0.62 * k, 3.7, z], [1.25 * k, 2.7, z],
  [1.52 * k, 1.3, z], [1.45, 0, z]];
// echo: the bell's profile [radius, height]
export const BELL = [[0.7, 0.04], [0.69, 0.5], [0.64, 1.3], [0.56, 1.75], [0.42, 2.02], [0.24, 2.16], [0.0, 2.2]];
// vine: its line down from the ceiling
export const VINE = [[0, 0, 0], [0.09, -0.5, 0.05], [-0.07, -1.0, -0.04], [0.08, -1.6, 0.03], [-0.03, -2.1, -0.02], [0, -2.42, 0]];

// ------------------------------------------------------------------------------------------------- the glyph script
// The Hollow's script (CONTROLS 2.13, integration P-6): the strokes every glyph is drawn with - the device panel's
// glyph lines and lock clues (widgets.js), the devices' glyph strips and the lintel clues in the world. A token 0..215
// is a composite of a top-band glyph (rows 0-1), a middle-band glyph (row 2) and a bottom-band glyph (rows 3-4) of a
// 5 x 5 grid (y down), so a composite splits back into its three parts by eye - what makes a match lock solvable;
// 216..221 are the numerals 0-5 (a ring holding 0-5 dots on a pentagon: the Hollow count in sixes), 222 a gap between
// words, 223 a minus sign. A stroke is a polyline [[x, y], ..], {ring: [cx, cy, r]} or {dot: [cx, cy, r]}.
// The same table as panel_math.js's GLYPHS (tests/test_hollow_panel_client.py holds them equal): this one is import-
// free, for the code that may import nothing but anchors.js.
const PENT = [[2.0, 1.1], [2.856, 1.722], [2.529, 2.728], [1.471, 2.728], [1.144, 1.722]];
const freezeAll = (o) => { if (o && typeof o === 'object') { Object.freeze(o); for (const k of Object.keys(o)) freezeAll(o[k]); } return o; };
export const GLYPHS = freezeAll({
  grid: 5,
  top: [
    [[[0, 0], [4, 0]]],
    [[[0, 1], [2, 0], [4, 1]]],
    [[[0, 0], [1, 1], [3, 1], [4, 0]]],
    [[[1, 0], [1, 1]], [[3, 0], [3, 1]]],
    [[[0, 1], [4, 1]], [[2, 0], [2, 1]]],
    [[[0, 0], [4, 1]]],
  ],
  mid: [
    [[[0, 2], [4, 2]]],
    [[[0, 2], [1.5, 2]], [[2.5, 2], [4, 2]]],
    [[[0, 2], [2, 2]], [[2, 1.6], [2, 2.4]]],
    [{ ring: [2, 2, 0.5] }],
    [[[1, 1.6], [3, 2.4]]],
    [[[0, 2], [4, 2]], [[2, 1.6], [2, 2.4]]],
  ],
  bot: [
    [[[0, 4], [4, 4]]],
    [[[0, 3], [2, 4], [4, 3]]],
    [[[0, 4], [1, 3], [3, 3], [4, 4]]],
    [[[1, 3], [1, 4]], [[3, 3], [3, 4]]],
    [[[0, 3], [4, 3]], [[2, 3], [2, 4]]],
    [[[4, 3], [0, 4]]],
  ],
  num: [0, 1, 2, 3, 4, 5].map((d) => [{ ring: [2, 2, 1.6] }].concat(PENT.slice(0, d).map(([x, y]) => ({ dot: [x, y, 0.25] })))),
  minus: [[[1, 2], [3, 2]]],
});
// the token of a numeral (0-5), a gap and a minus sign; a composite token's three zone glyphs
export const GLYPH_NUM0 = 216, GLYPH_GAP = 222, GLYPH_MINUS = 223;
export function glyphZones(t) {
  return Number.isInteger(t) && t >= 0 && t < 216 ? [Math.floor(t / 36), Math.floor(t / 6) % 6, t % 6] : null;
}
// the strokes of a token ([] for a gap or junk)
export function glyphOf(t) {
  const z = glyphZones(t);
  if (z) return [...GLYPHS.top[z[0]], ...GLYPHS.mid[z[1]], ...GLYPHS.bot[z[2]]];
  if (Number.isInteger(t) && t >= GLYPH_NUM0 && t < GLYPH_NUM0 + 6) return [...GLYPHS.num[t - GLYPH_NUM0]];
  if (t === GLYPH_MINUS) return [...GLYPHS.minus];
  return [];
}
