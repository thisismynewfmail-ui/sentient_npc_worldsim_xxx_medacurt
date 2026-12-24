// What blocks give off, as the mesher reports it per chunk (ClientChunk.emit: x, y, z, kind, block id - five Int16
// per emitter, x and z local to the chunk).  particles.js turns these into steam, smoke, embers, falling leaves and
// petals; glow.js draws halos round the lamps.  A piece of the kit has its look and the way it faces packed above its
// kind (emitWord): a lamp glows in the colour of its glass, and where its glass is.
export const EK = {
  cup: 1,          // a coffee cup: a thread of steam
  kitchen: 2,      // stoves and cooking stations: steam from the top
  chimney: 3,      // a chimney pot: smoke
  campfire: 4,     // smoke and embers (and a glow)
  maple: 5,        // leaves that fall all year: red and orange maple,
  golden: 6,       //   golden leaves,
  autumn: 7,       //   autumn leaves
  blossom: 8,      // cherry blossom: pink petals
  deciduous: 9,    // oak, birch and the like: leaves fall in autumn only
  glow: 10,        // lamps, lanterns, neon, LED panels, rune lamps, torches...: a halo
  brazier: 11,     // embers and a glow
  fountain: 12,    // a spout: drops thrown up and out
};
export const EMIT_STRIDE = 5;
export const emitWord = (kind, meta) => kind | (meta >> 2 & 63) << 4 | (meta & 3) << 10;
export const kindOf = (w) => w & 15, lookOf = (w) => w >> 4 & 63, faceOf = (w) => w >> 10 & 3;
