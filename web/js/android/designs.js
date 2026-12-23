// The design book: how every model of android looks.  The same hundred, in the same order, as the server's catalogue
// (sentient/androids/catalog.py - tests/test_androids.py holds the two together); parts.js builds a head, a torso, an arm or
// a leg from a design's lines here and the unit's own genes, hair.js the moulded hair, face.js the face.
//
// A design is a palette and, for each slot, which of the workshop's forms it takes.  Every model makes every part of its
// class, so there are twenty Fembot right legs (sleek, greaved, stockinged, finned, riveted, patched ...), and because any
// part goes on anybody (parts.py), each is drawn whole in itself: its own size, its own joint, its own shoe.
//
//   pal   s shell, s2 second shell, a accent, d what is under it, j joints, g light, h hair, e eyes, lip ...  (hex)
//   k     what the shell is: 'porc' 'poly' 'paint' 'chrome';  gloss 0..1
//
// parseLook() reads the server's one-string look of a part (parts.py look): "n.3.la.4.<12 digits>[.k<hex>...]", the limbs of a
// torso after a '+' each; genes() the twelve digits of the pattern (genome.py pattern): how this one differs from the next.

export const CLASSES = ['basic', 'fembot', 'nandroid', 'labor', 'tracked'];

export const DESIGNS = {
  basic: {
    abacus: { pal: { s: '#cfc4a6', s2: '#b3a888', a: '#7a6f58', g: '#57ff7a' }, head: 'crt', torso: 'cabinet', arm: 'box', leg: 'box', hand: 'block', foot: 'block', text: 'A86', glyph: 'bits' },
    ledger: { pal: { s: '#39342e', s2: '#cbbd9a', a: '#8a7c60', g: '#ffb238' }, head: 'wedge', torso: 'keys', arm: 'box', leg: 'box', hand: 'three', foot: 'block', text: '5150' },
    tanbark: { pal: { s: '#b48f62', s2: '#3a3430', a: '#d8c49a', g: '#ffd88a' }, head: 'lamps', torso: 'radio', arm: 'pipe', leg: 'pipe', hand: 'claw', foot: 'puck', text: 'T-1000' },
    vectrex: { pal: { s: '#24242a', s2: '#d8d2c2', a: '#c23a2e', g: '#bfe8ff' }, head: 'vector', torso: 'arcade', arm: 'tube', leg: 'tube', hand: 'three', foot: 'puck', text: 'VG-3' },
    clerkmate: { pal: { s: '#d9d0bb', s2: '#a09880', a: '#5f7d8c', g: '#a9c47e' }, head: 'lcd', torso: 'filing', arm: 'box', leg: 'tube', hand: 'three', foot: 'shoe', text: 'CM' },
    porter: { pal: { s: '#70452a', s2: '#ead9b4', a: '#c9a24a', g: '#ffe2a0' }, head: 'bellhop', torso: 'barrel', arm: 'tube', leg: 'tube', hand: 'mitt', foot: 'shoe', text: 'C' },
    tinman: { pal: { s: '#9aa0a4', s2: '#7c8286', a: '#a8743a', g: '#ff7a2a' }, k: 'chrome', gloss: 0.45, head: 'tin', torso: 'boiler', arm: 'pipe', leg: 'pipe', hand: 'mitt', foot: 'block', rivet: 1 },
    mimeo: { pal: { s: '#55a59e', s2: '#f0e8d4', a: '#d86a4a', g: '#cfe6ff' }, head: 'oval', torso: 'fridge', arm: 'tube', leg: 'tube', hand: 'mitt', foot: 'puck', gloss: 0.7, text: '40' },
    pylon: { pal: { s: '#ee6a1e', s2: '#f2efe6', a: '#2a2a2c', g: '#fff0b0' }, head: 'cone', torso: 'conical', arm: 'tube', leg: 'tube', hand: 'mitt', foot: 'block', band: 1 },
    plainface: { pal: { s: '#eef0f1', s2: '#dfe3e6', a: '#c3c9ce', g: '#ffffff' }, head: 'blank', torso: 'smooth', arm: 'smooth', leg: 'smooth', hand: 'mitt', foot: 'sock', gloss: 0.5 },
    stratus: { pal: { s: '#c9cfd6', s2: '#aab2bb', a: '#3a4048', g: '#dff2ff' }, head: 'glass', torso: 'smooth', arm: 'smooth', leg: 'smooth', hand: 'five', foot: 'sock', gloss: 0.6, seam: 1 },
    dressform: { pal: { s: '#d9c7a4', s2: '#8a5c34', a: '#c9a24a', g: '#ffe6b0' }, head: 'dummy', torso: 'form', arm: 'turned', leg: 'turned', hand: 'wood', foot: 'wood', cloth: 1 },
    helio: { pal: { s: '#f2f4f5', s2: '#d3dbe2', a: '#5ab8ff', g: '#5ab8ff' }, head: 'ring', torso: 'smooth', arm: 'smooth', leg: 'smooth', hand: 'five', foot: 'sock', gloss: 0.6, line: 1 },
    graphite: { pal: { s: '#2a2c30', s2: '#1a1b1e', a: '#4a4e55', g: '#e8f4ff' }, head: 'bar', torso: 'facet', arm: 'facet', leg: 'facet', hand: 'five', foot: 'sock', gloss: 0.25 },
    canton: { pal: { s: '#cf2f2b', s2: '#f4f1ea', a: '#f0c040', g: '#ffffff' }, head: 'dots', torso: 'egg', arm: 'tube', leg: 'tube', hand: 'mitt', foot: 'puck', gloss: 0.75, text: 'K' },
    loomhand: { pal: { s: '#e8dec6', s2: '#c9b88e', a: '#b98a3e', g: '#ffe9b8' }, head: 'loupe', torso: 'loom', arm: 'turned', leg: 'pipe', hand: 'brass', foot: 'puck', text: '7' },
    docent: { pal: { s: '#bba079', s2: '#8a6f4c', a: '#c9a24a', g: '#ffe0a0' }, head: 'bust', torso: 'waistcoat', arm: 'tube', leg: 'tube', hand: 'five', foot: 'shoe' },
    civitas: { pal: { s: '#3f6b4e', s2: '#d8d4c4', a: '#d8e23a', g: '#d8ffb0' }, head: 'slot', torso: 'box', arm: 'pipe', leg: 'box', hand: 'three', foot: 'block', text: '0417', band: 1 },
    kiosk: { pal: { s: '#e9ecef', s2: '#2f6fd8', a: '#ffb400', g: '#9fd0ff' }, head: 'panel', torso: 'screen', arm: 'thin', leg: 'tube', hand: 'three', foot: 'puck' },
    zero: { pal: { s: '#bcc1c7', s2: '#8a9098', a: '#c0562e', g: '#ff9a3a' }, k: 'chrome', gloss: 0.4, head: 'cage', torso: 'frame', arm: 'strut', leg: 'strut', hand: 'claw', foot: 'puck', text: '0' },
  },
  fembot: {
    aurora: { pal: { s: '#f3eeec', s2: '#d8a898', a: '#ffc2a4', e: '#ffb27a', lip: '#d98a86', h: '#ffb99c', g: '#ffc9a0' }, face: 'mask', hair: 'bob', torso: 'bodice', arm: 'sleek', leg: 'sleek', foot: 'heel', hand: 'fine', ear: 'disc' },
    celeste: { pal: { s: '#ecedf5', s2: '#b4c0dc', a: '#7fd4ff', e: '#7fd4ff', lip: '#c9a8b8', h: '#dfe4f2', g: '#7fd4ff' }, face: 'lens', hair: 'crest', torso: 'pearl', arm: 'bell', leg: 'greave', foot: 'wedge', hand: 'fine', ear: 'fin', gloss: 0.85 },
    vivienne: { pal: { s: '#f0e3d2', s2: '#1f1c20', a: '#b02a34', e: '#3a3440', lip: '#b02a34', h: '#1d1a1e', g: '#ffffff' }, face: 'manneq', hair: 'wave', torso: 'corset', arm: 'glove', leg: 'stocking', foot: 'heel', hand: 'glove', ear: 'pearl', gloss: 0.4 },
    chromia: { pal: { s: '#dfe3e8', s2: '#aab2bd', a: '#e8eef8', e: '#ffffff', lip: '#8d97a5', h: '#eef2f7', g: '#ffffff' }, k: 'chrome', gloss: 0.95, face: 'chrome', hair: 'swept', torso: 'bodice', arm: 'sleek', leg: 'sleek', foot: 'heel', hand: 'fine', ear: 'none' },
    solstice: { pal: { s: '#ba7c48', s2: '#8a5230', a: '#ffd27a', e: '#ffd27a', lip: '#8f4a34', h: '#4e2c1a', g: '#ffd27a' }, face: 'mask', hair: 'crop', torso: 'lined', arm: 'lined', leg: 'lined', foot: 'wedge', hand: 'fine', ear: 'disc', gloss: 0.6 },
    vesper: { pal: { s: '#262e5a', s2: '#151936', a: '#ff5ac8', e: '#ff5ac8', lip: '#a83a86', h: '#4a2f7a', g: '#ff5ac8' }, face: 'visor', hair: 'asym', torso: 'lined', arm: 'ring', leg: 'boot', foot: 'heel', hand: 'fine', ear: 'none', gloss: 0.8 },
    valkyr: { pal: { s: '#98a2ae', s2: '#c9b27a', a: '#e2cf94', e: '#7fe0ff', lip: '#a87a72', h: '#dcb95a', g: '#7fe0ff' }, k: 'chrome', gloss: 0.5, face: 'mask', hair: 'helm', torso: 'cuirass', arm: 'gauntlet', leg: 'greave', foot: 'boot', hand: 'steel', ear: 'wing' },
    onyx: { pal: { s: '#17171c', s2: '#0c0c10', a: '#3a3a44', e: '#ffffff', lip: '#17171c', h: '#17171c', g: '#ffffff' }, face: 'dots', hair: 'none', torso: 'pearl', arm: 'sleek', leg: 'sleek', foot: 'heel', hand: 'fine', ear: 'none', gloss: 1.0 },
    rosalind: { pal: { s: '#ead9c3', s2: '#3c7f84', a: '#d9b56a', e: '#6aa0d0', lip: '#c0565a', h: '#6e3c28', g: '#ffe0b0' }, face: 'manneq', hair: 'twist', torso: 'desk', arm: 'sleek', leg: 'stocking', foot: 'pump', hand: 'fine', ear: 'phone' },
    isolde: { pal: { s: '#eddcc3', s2: '#8a5a32', a: '#b98a3e', e: '#7fc08a', lip: '#b8605a', h: '#b7562a', g: '#ffe0b0' }, face: 'manneq', hair: 'long', torso: 'viol', arm: 'turned', leg: 'turned', foot: 'pump', hand: 'fine', ear: 'none' },
    marquise: { pal: { s: '#f5eeda', s2: '#c9a24a', a: '#e2c877', e: '#9ab0d8', lip: '#b83a50', h: '#f1ebdc', g: '#ffe6a8' }, face: 'manneq', hair: 'pompadour', torso: 'filigree', arm: 'filigree', leg: 'filigree', foot: 'heel', hand: 'lace', ear: 'pearl', spot: 1, gloss: 0.7 },
    peregrine: { pal: { s: '#f0ddc8', s2: '#6fb4d8', a: '#f4f4f0', e: '#3a6aa8', lip: '#d8545a', h: '#e6c27a', g: '#ffffff' }, face: 'manneq', hair: 'flip', torso: 'steward', arm: 'cuff', leg: 'boot', foot: 'gogo', hand: 'glove', ear: 'none', gloss: 0.75 },
    nova: { pal: { s: '#f5f7f5', s2: '#dfe5e0', a: '#a8f03a', e: '#a8f03a', lip: '#cfe0c8', h: '#c6ff6a', g: '#a8f03a' }, face: 'lens', hair: 'fiber', torso: 'lined', arm: 'lined', leg: 'boot', foot: 'skate', hand: 'fine', ear: 'disc', gloss: 0.7 },
    delphine: { pal: { s: '#6cb8a6', s2: '#2f6f78', a: '#c8f0e0', e: '#d8fff0', lip: '#3f8a86', h: '#1f5a5c', g: '#b0ffe8' }, face: 'mask', hair: 'wet', torso: 'scale', arm: 'fin', leg: 'fin', foot: 'flipper', hand: 'web', ear: 'fin', gloss: 0.9 },
    tempest: { pal: { s: '#dcd6cc', s2: '#e06a2a', a: '#2a2a2e', e: '#ffcf5a', lip: '#b87a68', h: '#2e2824', g: '#ffcf5a' }, face: 'mask', hair: 'crop', torso: 'patch', arm: 'patch', leg: 'patch', foot: 'trainer', hand: 'steel', ear: 'disc' },
    opaline: { pal: { s: '#dfe7f0', s2: '#c8b8f0', a: '#ffd0f0', e: '#d8b0ff', lip: '#d8a8c8', h: '#cfe0ff', g: '#c8a8ff' }, face: 'opal', hair: 'veil', torso: 'glow', arm: 'glow', leg: 'glow', foot: 'heel', hand: 'fine', ear: 'none', gloss: 0.95 },
    sable: { pal: { s: '#573a2b', s2: '#2c1c14', a: '#c9a24a', e: '#ffb04a', lip: '#8a3a34', h: '#1f1714', g: '#ffb04a' }, face: 'mask', hair: 'short', torso: 'studded', arm: 'stitch', leg: 'boot', foot: 'boot', hand: 'glove', ear: 'ring', leather: 1, gloss: 0.4 },
    juno: { pal: { s: '#efd9c0', s2: '#b5262a', a: '#d8b56a', e: '#4a6a8a', lip: '#a8202a', h: '#3a2018', g: '#ffe0a0' }, k: 'paint', face: 'manneq', hair: 'victory', torso: 'rivet', arm: 'rivet', leg: 'rivet', foot: 'boot', hand: 'glove', ear: 'none', gloss: 0.8 },
    harlow: { pal: { s: '#f1e5d6', s2: '#f2efe8', a: '#c8ccd4', e: '#7fb0e8', lip: '#a81f2e', h: '#efe6cc', g: '#ffffff' }, face: 'manneq', hair: 'stamped', torso: 'gown', arm: 'glove', leg: 'stocking', foot: 'heel', hand: 'glove', ear: 'pearl', spot: 1, gloss: 0.7 },
    mirelle: { pal: { s: '#bda49d', s2: '#8c7a78', a: '#a89088', e: '#c8d0d8', lip: '#a07a76', h: '#6e5a54', g: '#e0e6ea' }, face: 'mask', hair: 'cap', torso: 'plain', arm: 'sleek', leg: 'sleek', foot: 'flat', hand: 'steel', ear: 'disc', gloss: 0.3, text: 'M' },
  },
  // (porcelain: always a white or a cream, #d9d6d5 and its near relations; what tells them apart is everything else)
  nandroid: {
    clementine: { pal: { s: '#dedad4', e: '#8fa1ff', i: '#4b58b8', h: '#ef9d5c', a: '#3d479e', lip: '#5a3a34' }, hair: 'wavybob', shoe: 'point', joint: 'chrome', brow: 'soft', lash: 4 },
    marigold: { pal: { s: '#e4dccd', e: '#8492ff', i: '#4b54b0', h: '#eab14a', a: '#39439a', lip: '#4a2a26' }, hair: 'curls', shoe: 'point', joint: 'chrome', brow: 'high', lash: 4 },
    rosemary: { pal: { s: '#d9d6d5', e: '#7f93ff', i: '#4552ae', h: '#a64c2d', a: '#3d479e', lip: '#5a3a34' }, hair: 'flip', shoe: 'point', joint: 'chrome', brow: 'arch', lash: 3, lid: 0.34 },
    beatrix: { pal: { s: '#e2dacb', e: '#7d90ff', i: '#434f9e', h: '#e2b818', a: '#3a459f', lip: '#5a3a34' }, hair: 'updo', shoe: 'point', joint: 'chrome', brow: 'worry', lash: 4, ears: 1 },
    tabitha: { pal: { s: '#dcd8d6', e: '#6f86ff', i: '#3f4ba0', h: '#d4652f', a: '#3a459a', lip: '#6a4a40', lid: '#b7a58f' }, hair: 'highpony', shoe: 'point', joint: 'chrome', brow: 'cool', lash: 4, lid: 0.42, ears: 1 },
    winifred: { pal: { s: '#d3d3d6', e: '#a9c8e0', i: '#5a7690', h: '#9aa1aa', a: '#34343c', lip: '#6a4a48' }, hair: 'fingerwave', shoe: 'button', joint: 'steel', brow: 'stern', lash: 3, stock: ['seam', '#8f949c'], ears: 1 },
    odette: { pal: { s: '#e8e5e3', e: '#b6c8ff', i: '#6a80c8', h: '#f3f0e9', a: '#f0b6c2', lip: '#c06a78' }, hair: 'knot', shoe: 'ballet', joint: 'pearl', brow: 'soft', lash: 5, stock: ['plain', '#fbeef0'], ears: 2 },
    philippa: { pal: { s: '#e0d5c3', e: '#8fd0a0', i: '#3f7a56', h: '#7c4529', a: '#6e2f2e', lip: '#7a4a3c' }, hair: 'pageboy', shoe: 'mary', joint: 'brass', brow: 'high', lash: 3, freckles: 1, stock: ['sock', '#f4f0e6'] },
    cordelia: { pal: { s: '#dddadb', e: '#a294ff', i: '#5a489e', h: '#2b2529', a: '#8c2f4a', lip: '#b8324a' }, hair: 'ringlets', shoe: 'point', joint: 'chrome', brow: 'arch', lash: 4 },
    dorothea: { pal: { s: '#e6e2db', e: '#93c6ea', i: '#4a78a0', h: '#db8c68', a: '#eef1ef', lip: '#a85a52' }, hair: 'plaits', shoe: 'flat', joint: 'steel', brow: 'soft', lash: 3, glove: ['short', '#f6f8f7'], stock: ['plain', '#ffffff'], cross: 1 },
    henrietta: { pal: { s: '#dbd1c0', e: '#b7cc9a', i: '#5f7644', h: '#8c715a', a: '#4c3b31', lip: '#7a5146' }, hair: 'rolls', shoe: 'oxford', joint: 'brass', brow: 'flat', lash: 2, specs: 1, stock: ['wool', '#7a6a58'] },
    josephine: { pal: { s: '#dfd3be', e: '#f0ae52', i: '#9a5a20', h: '#4c2b1d', a: '#c22f2a', lip: '#b03a32' }, hair: 'kerchief', shoe: 'button', joint: 'steel', brow: 'cool', lash: 3, glove: ['work', '#b58d58'], freckles: 1 },
    lavinia: { pal: { s: '#dcd8de', e: '#b886ff', i: '#6a3fae', h: '#b9a2d8', a: '#6a4a9a', lip: '#9a4a7a' }, hair: 'longwaves', shoe: 'heel', joint: 'pearl', brow: 'arch', lash: 5, glove: ['lace', '#f3ecfa'], ears: 2 },
    millicent: { pal: { s: '#e1dbcf', e: '#9fbdf0', i: '#54709e', h: '#cfb285', a: '#8fb3c8', lip: '#8a5a50' }, hair: 'lowbun', shoe: 'slipper', joint: 'chrome', brow: 'soft', lash: 3 },
    ottilie: { pal: { s: '#e5dcc9', e: '#7cb0f0', i: '#3a62a0', h: '#e9d07c', a: '#7c4b2b', lip: '#a8504a' }, hair: 'crownbraid', shoe: 'clog', joint: 'brass', brow: 'high', lash: 3, key: 1, flower: 1, stock: ['plain', '#fbf8f0'] },
    prudence: { pal: { s: '#d5d3d1', e: '#98a2c4', i: '#4c5474', h: '#2d2521', a: '#24242d', lip: '#6a4440' }, hair: 'parted', shoe: 'point', joint: 'steel', brow: 'worry', lash: 2, ears: 1 },
    susannah: { pal: { s: '#e2d6c4', e: '#ffc870', i: '#9a5f20', h: '#6e3a20', a: '#2f7f78', lip: '#8a3f38', blush: '#d8705a', lid: '#c4a78c' }, hair: 'coils', shoe: 'heel', joint: 'gold', brow: 'high', lash: 4, ears: 2 },
    theodora: { pal: { s: '#dadcdc', e: '#8ff0cf', i: '#2f8a70', h: '#c9d3db', a: '#dfe8e6', lip: '#7a6a70' }, hair: 'sleekbob', shoe: 'flat', joint: 'chrome', brow: 'flat', lash: 3, stock: ['plain', '#ffffff'], ears: 1 },
    verity: { pal: { s: '#d9d4cb', e: '#8fa6de', i: '#465a94', h: '#6d4b33', a: '#3a3a45', lip: '#7a5048' }, hair: 'plainbob', shoe: 'oxford', joint: 'steel', brow: 'flat', lash: 3, clip: 1, ears: 1 },
    wilhelmina: { pal: { s: '#eae4d6', e: '#a8caf4', i: '#5a7cb0', h: '#f1e4b6', a: '#c9a24a', lip: '#a84a50' }, hair: 'tower', shoe: 'heel', joint: 'gold', brow: 'stern', lash: 5, choker: 1, filigree: 1, key: 1, ears: 2 },
  },
  labor: {
    hauler: { pal: { s: '#e8c42a', s2: '#6e7277', a: '#2a2c30', g: '#ff5a3a' }, head: 'visorbox', torso: 'hrp', arm: 'plate', leg: 'plate', hand: 'five', foot: 'slab', text: 'HR-2', pack: 'box' },
    pioneer: { pal: { s: '#e6e3d6', s2: '#c9c5b4', a: '#c8322a', g: '#8fd0ff' }, head: 'dome', torso: 'p3', arm: 'round', leg: 'round', hand: 'five', foot: 'slab', text: 'P-3', pack: 'tall', gloss: 0.55 },
    ironclad: { pal: { s: '#62676b', s2: '#484c50', a: '#b08a3e', g: '#ff8a3a' }, k: 'paint', head: 'grille', torso: 'boiler', arm: 'pipe', leg: 'pipe', hand: 'mitt', foot: 'block', rivet: 1, pack: 'stack' },
    stevedore: { pal: { s: '#2c4e74', s2: '#d8d0bc', a: '#c9762e', g: '#ffe0a0' }, head: 'porthole', torso: 'barrel', arm: 'pipe', leg: 'plate', hand: 'hook', foot: 'slab', text: 'HB', pack: 'rope' },
    girder: { pal: { s: '#a24430', s2: '#7a3324', a: '#d8b24a', g: '#ffd070' }, head: 'cab', torso: 'lattice', arm: 'lattice', leg: 'lattice', hand: 'clamp', foot: 'slab', text: 'MK4', pack: 'none' },
    mason: { pal: { s: '#a3a39c', s2: '#86867f', a: '#d8c23a', g: '#c8ff70' }, head: 'slab', torso: 'block', arm: 'plate', leg: 'block', hand: 'paddle', foot: 'block', pack: 'none', matte: 1 },
    warden: { pal: { s: '#2a3758', s2: '#c8ccd4', a: '#e0c040', g: '#4a8cff' }, head: 'periscope', torso: 'guard', arm: 'plate', leg: 'plate', hand: 'five', foot: 'boot', text: 'W-11', pack: 'radio' },
    bastion: { pal: { s: '#3c4148', s2: '#23262b', a: '#9aa4b0', g: '#a8d8ff' }, head: 'riot', torso: 'riot', arm: 'shield', leg: 'plate', hand: 'glove', foot: 'boot', text: 'BSTN', pack: 'none' },
    sentry: { pal: { s: '#626b46', s2: '#474e34', a: '#d8d4c0', g: '#ff5a2a' }, head: 'tri', torso: 'mil', arm: 'plate', leg: 'plate', hand: 'five', foot: 'boot', text: 'MIL-9', pack: 'radio', matte: 1 },
    grenadier: { pal: { s: '#525a44', s2: '#2c2f28', a: '#c8b84a', g: '#ff3a1e' }, head: 'sunk', torso: 'heavy', arm: 'heavy', leg: 'heavy', hand: 'glove', foot: 'boot', text: '12', pack: 'vents', size: 1.1, matte: 1 },
    foreman: { pal: { s: '#f0ede2', s2: '#e8742a', a: '#2a2a2e', g: '#fff0c0' }, head: 'hardhat', torso: 'harness', arm: 'round', leg: 'plate', hand: 'five', foot: 'boot', text: '01', pack: 'box' },
    driller: { pal: { s: '#cf9230', s2: '#4a4640', a: '#8a8e94', g: '#fff2b8' }, head: 'miner', torso: 'block', arm: 'pipe', leg: 'block', hand: 'drill', foot: 'slab', text: 'DX', pack: 'stack', lamps: 1 },
    welder: { pal: { s: '#51565b', s2: '#8a4a2a', a: '#c8a05a', g: '#9fe4ff' }, head: 'slit', torso: 'apron', arm: 'plate', leg: 'plate', hand: 'torch', foot: 'boot', pack: 'tanks', scorch: 1 },
    fireline: { pal: { s: '#ba2621', s2: '#c9ced4', a: '#e8c63a', g: '#fff0b0' }, head: 'firehelm', torso: 'guard', arm: 'round', leg: 'plate', hand: 'glove', foot: 'boot', text: 'F-7', pack: 'tanks', gloss: 0.6 },
    harvester: { pal: { s: '#427f38', s2: '#e4c632', a: '#2a2c26', g: '#ffe890' }, head: 'cab', torso: 'barrel', arm: 'pipe', leg: 'plate', hand: 'rake', foot: 'slab', text: 'PC', pack: 'hopper', straw: 1 },
    dockhand: { pal: { s: '#33807f', s2: '#235a5c', a: '#d8d4c0', g: '#ffe0a0' }, head: 'porthole', torso: 'block', arm: 'long', leg: 'pipe', hand: 'clamp', foot: 'slab', text: '80', pack: 'rope', barnacle: 1 },
    wrecker: { pal: { s: '#2b2b2e', s2: '#e6c229', a: '#8a8e94', g: '#ffb03a' }, head: 'barred', torso: 'heavy', arm: 'heavy', leg: 'plate', hand: 'maul', foot: 'slab', text: 'UC', pack: 'vents', hazard: 1 },
    paladin: { pal: { s: '#eef1f4', s2: '#6fb6e6', a: '#d8b85a', g: '#a8e0ff' }, head: 'knight', torso: 'p3', arm: 'shield', leg: 'round', hand: 'five', foot: 'boot', pack: 'none', laurel: 1, gloss: 0.6 },
    quarry: { pal: { s: '#7e7b72', s2: '#5f5c55', a: '#b06a34', g: '#ffd890' }, head: 'sunk', torso: 'block', arm: 'heavy', leg: 'block', hand: 'pick', foot: 'block', pack: 'hopper', matte: 1 },
    goliath: { pal: { s: '#d8d2c2', s2: '#d9622b', a: '#3a3e44', g: '#bfe8ff' }, head: 'visorbox', torso: 'heavy', arm: 'heavy', leg: 'heavy', hand: 'five', foot: 'slab', text: 'GOL', pack: 'tall', size: 1.24 },
  },
  tracked: {
    sweeper: { pal: { s: '#d9c24e', s2: '#e9e6da', a: '#2f5f4a', g: '#ffb03a' }, form: 'low', tool: 'brushes', deck: 'hopper', beacon: 1, arm: 'broom', lens: 1 },
    barrow: { pal: { s: '#4a6e90', s2: '#8a6a42', a: '#d8d0b8', g: '#ffe0a0' }, form: 'flat', tool: 'none', deck: 'bed', arm: 'fork', lens: 1 },
    mole: { pal: { s: '#7a6038', s2: '#4a4438', a: '#c98a2e', g: '#fff0b0' }, form: 'low', tool: 'scoop', deck: 'lamps', arm: 'claw', lens: 2 },
    scout: { pal: { s: '#7f7d58', s2: '#4c4c3a', a: '#d8d4b8', g: '#7fffa0' }, form: 'small', tool: 'camera', deck: 'antenna', arm: 'grip', lens: 3 },
    mower: { pal: { s: '#4c8f3c', s2: '#e2c22e', a: '#2a2e28', g: '#ffe890' }, form: 'low', tool: 'blades', deck: 'basket', arm: 'shears', lens: 1 },
    bellhop: { pal: { s: '#8e2b2c', s2: '#c9a24a', a: '#e8dcc0', g: '#ffe0a0' }, form: 'flat', tool: 'none', deck: 'rails', arm: 'white', lens: 1 },
    plough: { pal: { s: '#e0722a', s2: '#3a3d42', a: '#f0ede2', g: '#ffb03a' }, form: 'tall', tool: 'plough', deck: 'salt', beacon: 1, arm: 'claw', lens: 2 },
    washer: { pal: { s: '#d8e2e8', s2: '#3a7fb0', a: '#f0f4f4', g: '#8fe0ff' }, form: 'low', tool: 'squeegee', deck: 'tank', arm: 'hose', lens: 1 },
    kennel: { pal: { s: '#2a2c33', s2: '#14151a', a: '#5a6a80', g: '#ff4a3a' }, form: 'small', tool: 'muzzle', deck: 'spine', arm: 'grip', lens: 4 },
    mulcher: { pal: { s: '#5f7040', s2: '#3a4030', a: '#e0b02a', g: '#ffd060' }, form: 'tall', tool: 'jaws', deck: 'chute', arm: 'saw', lens: 1 },
    vendor: { pal: { s: '#c8302c', s2: '#f2efe6', a: '#e8c040', g: '#ffe8c0' }, form: 'tall', tool: 'hatch', deck: 'vending', arm: 'white', lens: 2 },
    patrol: { pal: { s: '#e8ebee', s2: '#243a6a', a: '#e0c040', g: '#4a8cff' }, form: 'small', tool: 'ticket', deck: 'lightbar', beacon: 2, arm: 'baton', lens: 2 },
    forkling: { pal: { s: '#e88a2a', s2: '#2e3034', a: '#d8d4c4', g: '#ffe0a0' }, form: 'tall', tool: 'forks', deck: 'mast', arm: 'fork', lens: 1 },
    gantry: { pal: { s: '#dcb62e', s2: '#4a4e54', a: '#a24430', g: '#ffe0a0' }, form: 'flat', tool: 'none', deck: 'crane', arm: 'hook', lens: 1 },
    scrubber: { pal: { s: '#8fa4b4', s2: '#e6e9ea', a: '#4a6a8a', g: '#a8f0ff' }, form: 'round', tool: 'pad', deck: 'tank', arm: 'broom', lens: 1 },
    courier: { pal: { s: '#3a5f9e', s2: '#e8e4d8', a: '#e0b03a', g: '#ffffff' }, form: 'tall', tool: 'none', deck: 'lockers', arm: 'white', lens: 2 },
    ragpicker: { pal: { s: '#6e5a48', s2: '#4a4038', a: '#a86a3a', g: '#ffc870' }, form: 'low', tool: 'rake', deck: 'cage', arm: 'claw', lens: 1 },
    breacher: { pal: { s: '#5a6066', s2: '#33373c', a: '#d8b83a', g: '#ff4a2a' }, form: 'tall', tool: 'ram', deck: 'armour', arm: 'grip', lens: 1 },
    treadle: { pal: { s: '#8a5f38', s2: '#5e6468', a: '#c9a24a', g: '#ffe6b0' }, form: 'flat', tool: 'drawers', deck: 'bench', arm: 'vice', lens: 2 },
    crawler: { pal: { s: '#b4b8bc', s2: '#7a7f86', a: '#c83a2e', g: '#fff0c0' }, form: 'quad', tool: 'none', deck: 'platform', arm: 'fork', lens: 1 },
  },
};

export const KEYS = {};
for (const c of CLASSES) KEYS[c] = Object.keys(DESIGNS[c]);

const CODE = { b: 'basic', f: 'fembot', n: 'nandroid', l: 'labor', t: 'tracked' };
const SLOT = { h: 'head', t: 'torso', la: 'l_arm', ra: 'r_arm', ll: 'l_leg', rl: 'r_leg' };
export const SLOTS = ['head', 'torso', 'l_arm', 'r_arm', 'l_leg', 'r_leg'];
export const SLOT_NAMES = { head: 'head', torso: 'torso', l_arm: 'left arm', r_arm: 'right arm', l_leg: 'left leg', r_leg: 'right leg' };
export const Q_NAMES = ['broken', 'wrecked', 'failing', 'worn', 'sound', 'pristine'];
export const Q_WEAR = [0.97, 0.86, 0.6, 0.36, 0.15, 0];

// one part of a look: {c, m, key, d (its design), s (slot), q, g (its digits), col (a repaint), str (itself), on: {slot: part}}
function one(str) {
  const f = String(str || '').split('.'), c = CODE[f[0]] || 'basic', n = KEYS[c].length, m = ((parseInt(f[1], 10) || 0) % n + n) % n, key = KEYS[c][m];
  const col = {};
  for (const p of String(f[5] || '').split('-')) { const e = /^([a-z]+[0-9]?)([0-9a-fA-F]{6})$/.exec(p); if (e) col[e[1]] = '#' + e[2]; }
  const g = /^[0-9a-f]{12}$/.test(f[4] || '') ? f[4] : '777777700000', q = Math.max(0, Math.min(5, parseInt(f[3], 10)));
  return { c, m, key, d: DESIGNS[c][key], s: SLOT[f[2]] || 'torso', q: Number.isFinite(q) ? q : 5, g, col, str };
}
export function parseLook(look) {
  if (!look) return null;
  const [a, ...rest] = String(look).split('+'), p = one(a);
  if (p.s === 'torso') { p.on = {}; for (const r of rest) { const q = one(r); if (q.s !== 'torso' && q.s !== 'head') p.on[q.s] = q; } }
  return p;
}

// the pattern's digits: how long, how thick, how shaped ... -1..1; paint; and the variants: [which, which shade of it]
export function genes(g) {
  const h = [...(g || '777777700000')].map((x) => parseInt(x, 16) || 0), f = (i) => (h[i] - 7.5) / 7.5, v = (i) => [Math.floor(h[i] / 3), h[i] % 3];
  return { len: f(0), girth: f(1), figure: f(2), head: f(3), eye: f(4), hue: f(5), light: f(6), panel: v(7), decal: v(8), joint: v(9), hand: v(10), hair: v(11), seed: parseInt(g || '7', 16) % 2147483647 };
}

// a look string of a class, model and slot as a factory prints it (a shop window, a test)
export function lookOf(cls, m, slot, q = 5, g = '777777700000') {
  const c = Object.keys(CODE).find((k) => CODE[k] === cls), s = Object.keys(SLOT).find((k) => SLOT[k] === slot);
  return `${c}.${typeof m === 'string' ? KEYS[cls].indexOf(m) : m}.${s}.${q}.${g}`;
}
export const bodyOf = (cls, m, q = 5, g) => lookOf(cls, m, 'torso', q, g) + (cls === 'tracked' ? ['l_arm', 'r_arm'] : ['l_arm', 'r_arm', 'l_leg', 'r_leg']).map((s) => '+' + lookOf(cls, m, s, q, g)).join('');
