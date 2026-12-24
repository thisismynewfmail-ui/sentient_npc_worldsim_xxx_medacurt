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

export const CLASSES = ['basic', 'fembot', 'nandroid', 'labor', 'tracked', 'errand'];

export const DESIGNS = {
  basic: {
    abacus: { pal: { s: '#d8c692', s2: '#8a7a58', a: '#2f86a0', g: '#57ff7a' }, head: 'crt', torso: 'cabinet', arm: 'box', leg: 'box', hand: 'block', foot: 'block', text: 'A86', glyph: 'bits', logo: 'bars' },
    ledger: { pal: { s: '#33415a', s2: '#d6c79c', a: '#e0a030', g: '#ffb238' }, head: 'wedge', torso: 'keys', arm: 'box', leg: 'box', hand: 'three', foot: 'block', text: '5150', logo: 'bars' },
    tanbark: { pal: { s: '#c46f2b', s2: '#33302e', a: '#ecd9ae', g: '#ffd88a' }, head: 'lamps', torso: 'radio', arm: 'pipe', leg: 'pipe', hand: 'claw', foot: 'puck', text: 'T-1000', logo: 'waves' },
    vectrex: { pal: { s: '#26262d', s2: '#e6dcc4', a: '#cf3a2c', g: '#bfe8ff' }, head: 'vector', torso: 'arcade', arm: 'tube', leg: 'tube', hand: 'three', foot: 'puck', text: 'VG-3', logo: 'tri' },
    clerkmate: { pal: { s: '#7c9f8b', s2: '#e6dcc0', a: '#c5533a', g: '#a9c47e' }, head: 'lcd', torso: 'filing', arm: 'box', leg: 'tube', hand: 'three', foot: 'shoe', text: 'CM', logo: 'clip' },
    porter: { pal: { s: '#7a4124', s2: '#ead9b4', a: '#d0a544', g: '#ffe2a0' }, head: 'bellhop', torso: 'barrel', arm: 'tube', leg: 'tube', hand: 'mitt', foot: 'shoe', text: 'C', logo: 'key' },
    tinman: { pal: { s: '#8c959c', s2: '#a5663a', a: '#c9762e', g: '#ff7a2a' }, k: 'chrome', gloss: 0.45, head: 'tin', torso: 'boiler', arm: 'pipe', leg: 'pipe', hand: 'mitt', foot: 'block', rivet: 1, logo: 'flame' },
    mimeo: { pal: { s: '#3f9c95', s2: '#f0e6cc', a: '#e0684a', g: '#cfe6ff' }, head: 'oval', torso: 'fridge', arm: 'tube', leg: 'tube', hand: 'mitt', foot: 'puck', gloss: 0.7, text: '40', logo: 'atom' },
    pylon: { pal: { s: '#ee6a1e', s2: '#f2efe6', a: '#2a2a2c', g: '#fff0b0' }, head: 'cone', torso: 'conical', arm: 'tube', leg: 'tube', hand: 'mitt', foot: 'block', band: 1, logo: 'road' },
    plainface: { pal: { s: '#efc42c', s2: '#2c2f35', a: '#f2efe6', g: '#ffffff' }, head: 'blank', torso: 'smooth', arm: 'smooth', leg: 'smooth', hand: 'mitt', foot: 'sock', gloss: 0.5, logo: 'null', text: 'P1' },
    stratus: { pal: { s: '#5f9fd6', s2: '#234a78', a: '#f2f4f4', g: '#dff2ff' }, head: 'glass', torso: 'smooth', arm: 'smooth', leg: 'smooth', hand: 'five', foot: 'sock', gloss: 0.6, seam: 1, logo: 'cloud', text: 'S' },
    dressform: { pal: { s: '#8b3a48', s2: '#8a5c34', a: '#e2c25a', g: '#ffe6b0' }, head: 'dummy', torso: 'form', arm: 'turned', leg: 'turned', hand: 'wood', foot: 'wood', cloth: 1, logo: 'hanger' },
    helio: { pal: { s: '#8fd0c8', s2: '#f1f3ee', a: '#3f8fd8', g: '#5ab8ff' }, head: 'ring', torso: 'smooth', arm: 'smooth', leg: 'smooth', hand: 'five', foot: 'sock', gloss: 0.6, line: 1, logo: 'cloud', text: 'H3' },
    graphite: { pal: { s: '#2b2d32', s2: '#191a1d', a: '#efb22a', g: '#e8f4ff' }, head: 'bar', torso: 'facet', arm: 'facet', leg: 'facet', hand: 'five', foot: 'sock', gloss: 0.25, logo: 'null' },
    canton: { pal: { s: '#cf2f2b', s2: '#f4f1ea', a: '#f0c040', g: '#ffffff' }, head: 'dots', torso: 'egg', arm: 'tube', leg: 'tube', hand: 'mitt', foot: 'puck', gloss: 0.75, text: 'K', logo: 'pearl' },
    loomhand: { pal: { s: '#46638f', s2: '#e6d8b4', a: '#c1923f', g: '#ffe9b8' }, head: 'loupe', torso: 'loom', arm: 'turned', leg: 'pipe', hand: 'brass', foot: 'puck', text: '7', logo: 'spool' },
    docent: { pal: { s: '#c39a5c', s2: '#2d3d5c', a: '#cda54a', g: '#ffe0a0' }, head: 'bust', torso: 'waistcoat', arm: 'tube', leg: 'tube', hand: 'five', foot: 'shoe', logo: 'laurel' },
    civitas: { pal: { s: '#3a7250', s2: '#d8d4c4', a: '#d8e23a', g: '#d8ffb0' }, head: 'slot', torso: 'box', arm: 'pipe', leg: 'box', hand: 'three', foot: 'block', text: '0417', band: 1, logo: 'recycle' },
    kiosk: { pal: { s: '#f2c02e', s2: '#2f6fd8', a: '#f4f1ea', g: '#9fd0ff' }, head: 'panel', torso: 'screen', arm: 'thin', leg: 'tube', hand: 'three', foot: 'puck', logo: 'smile' },
    zero: { pal: { s: '#b7bdc4', s2: '#868d96', a: '#d8602e', g: '#ff9a3a' }, k: 'chrome', gloss: 0.4, head: 'cage', torso: 'frame', arm: 'strut', leg: 'strut', hand: 'claw', foot: 'puck', text: '0', logo: 'atom' },
  },
  fembot: {
    aurora: { pal: { s: '#e39a86', s2: '#f7ebdf', a: '#b8604e', e: '#ffb27a', lip: '#b4564e', h: '#e98f6c', g: '#ffd0a0' }, faceOf: '#f1d6c4', face: 'mask', hair: 'bob', foot: 'heel', hand: 'fine', ear: 'disc', logo: 'bulb' },
    celeste: { pal: { s: '#c3d2ec', s2: '#3b5aa8', a: '#edbd45', e: '#6fd0ff', lip: '#8a7fae', h: '#dfe6f4', g: '#7fd4ff' }, face: 'lens', hair: 'crest', foot: 'wedge', hand: 'fine', ear: 'fin', gloss: 0.7, logo: 'rocket' },
    vivienne: { pal: { s: '#ead8c4', s2: '#232026', a: '#b3262f', e: '#4f6a52', lip: '#b3262f', h: '#1f1b20', g: '#ffffff' }, face: 'manneq', hair: 'wave', foot: 'heel', hand: 'glove', ear: 'pearl', gloss: 0.4, logo: 'vee' },
    chromia: { pal: { s: '#d3dae3', s2: '#1f8e98', a: '#f0704e', e: '#ffffff', lip: '#8d97a5', h: '#e6ecf4', g: '#ffffff' }, k: 'chrome', gloss: 0.9, face: 'chrome', hair: 'swept', foot: 'heel', hand: 'steel', ear: 'none', logo: 'hexh' },
    solstice: { pal: { s: '#b9773f', s2: '#5c2f1c', a: '#e8b64e', e: '#ffd27a', lip: '#7c3a28', h: '#3f2114', g: '#ffd27a' }, face: 'mask', hair: 'crop', foot: 'wedge', hand: 'fine', ear: 'disc', gloss: 0.6, logo: 'sun' },
    vesper: { pal: { s: '#2f3b70', s2: '#14162f', a: '#ff5ac8', e: '#ff5ac8', lip: '#c04a98', h: '#5a348c', g: '#ff5ac8' }, face: 'visor', hair: 'asym', foot: 'boot', hand: 'fine', ear: 'none', gloss: 0.7, logo: 'moon' },
    valkyr: { pal: { s: '#97a2b0', s2: '#2b3a5a', a: '#dcb75a', e: '#7fe0ff', lip: '#9a6a62', h: '#e2c05a', g: '#7fe0ff' }, faceOf: '#c9b6a6', hood: 1, k: 'chrome', gloss: 0.5, face: 'mask', hair: 'helm', foot: 'boot', hand: 'steel', ear: 'wing', logo: 'hexh' },
    onyx: { pal: { s: '#1b1b20', s2: '#2b2b33', a: '#e8e4dc', e: '#ffffff', lip: '#17171c', h: '#17171c', g: '#ffffff' }, face: 'dots', hair: 'none', foot: 'heel', hand: 'fine', ear: 'none', gloss: 0.95, logo: 'null' },
    rosalind: { pal: { s: '#ead6bf', s2: '#2c7a80', a: '#e0a83e', e: '#5a8fc0', lip: '#b8504e', h: '#5f3322', g: '#ffe0b0' }, face: 'manneq', hair: 'twist', foot: 'pump', hand: 'fine', ear: 'phone', logo: 'clip' },
    isolde: { pal: { s: '#eddac0', s2: '#6a3418', a: '#c89a48', e: '#5f9e6a', lip: '#b05a4c', h: '#b5522a', g: '#ffe0b0' }, face: 'manneq', hair: 'long', foot: 'pump', hand: 'fine', ear: 'none', logo: 'lyre' },
    marquise: { pal: { s: '#f0e6ce', s2: '#cba246', a: '#6a2a6c', e: '#7f98cc', lip: '#b02c44', h: '#efe8d6', g: '#ffe6a8' }, face: 'manneq', hair: 'pompadour', foot: 'heel', hand: 'lace', ear: 'pearl', spot: 1, gloss: 0.6, logo: 'vee' },
    peregrine: { pal: { s: '#efd6bd', s2: '#4f9fd4', a: '#f4f2ea', e: '#2f6fb0', lip: '#d2403a', h: '#e4bb66', g: '#ffffff' }, face: 'manneq', hair: 'flip', foot: 'gogo', hand: 'glove', ear: 'none', gloss: 0.6, logo: 'wings' },
    nova: { pal: { s: '#eef3ea', s2: '#2b2e33', a: '#9be22e', e: '#a8f03a', lip: '#8fae9a', h: '#b8f25a', g: '#a8f03a' }, face: 'lens', hair: 'fiber', foot: 'skate', hand: 'fine', ear: 'disc', gloss: 0.6, logo: 'cloud' },
    delphine: { pal: { s: '#62b3a2', s2: '#256a78', a: '#f0a24a', e: '#d8fff0', lip: '#2f7f7c', h: '#1c5558', g: '#b0ffe8' }, face: 'mask', hair: 'wet', foot: 'flipper', hand: 'web', ear: 'fin', gloss: 0.8, logo: 'fish' },
    tempest: { pal: { s: '#e2621f', s2: '#3a3d44', a: '#232327', e: '#ffcf5a', lip: '#8a4a3a', h: '#2a2522', g: '#ffcf5a' }, faceOf: '#d9b99c', face: 'mask', hair: 'crop', foot: 'trainer', hand: 'steel', ear: 'disc', logo: 'mask' },
    opaline: { pal: { s: '#cfc2f0', s2: '#8f7fd8', a: '#f7a8dc', e: '#b98aff', lip: '#c884b8', h: '#cfe0ff', g: '#c8a8ff' }, face: 'opal', hair: 'veil', foot: 'heel', hand: 'fine', ear: 'none', gloss: 0.9, logo: 'sun' },
    sable: { pal: { s: '#6a442e', s2: '#2c1c14', a: '#cba046', e: '#ffb04a', lip: '#7c3430', h: '#1d1512', g: '#ffb04a' }, face: 'mask', hair: 'short', foot: 'boot', hand: 'glove', ear: 'ring', leather: 1, gloss: 0.4, logo: 'moon' },
    juno: { pal: { s: '#dcbb92', s2: '#b9282b', a: '#3a2a22', e: '#3f5f86', lip: '#a8202a', h: '#3a2018', g: '#ffe0a0' }, k: 'paint', face: 'manneq', hair: 'victory', foot: 'boot', hand: 'glove', ear: 'none', gloss: 0.7, logo: 'flame' },
    harlow: { pal: { s: '#dcdde4', s2: '#f4efe4', a: '#c8ccd4', e: '#5f92d0', lip: '#b01e2c', h: '#f0e4c0', g: '#ffffff' }, faceOf: '#efe0cc', face: 'manneq', hair: 'stamped', foot: 'heel', hand: 'glove', ear: 'pearl', spot: 1, gloss: 0.6, logo: 'atom' },
    mirelle: { pal: { s: '#b3928e', s2: '#6d595c', a: '#8fc4b2', e: '#e0e6ea', lip: '#8f5f5c', h: '#5c4842', g: '#e0e6ea' }, face: 'mask', hair: 'cap', foot: 'flat', hand: 'steel', ear: 'disc', gloss: 0.3, logo: 'laurel' },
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
    hauler: { pal: { s: '#eabf22', s2: '#6e7277', a: '#2a2c30', g: '#ff5a3a' }, head: 'visorbox', torso: 'hrp', arm: 'plate', leg: 'plate', hand: 'five', foot: 'slab', text: 'HR-2', pack: 'box', logo: 'river' },
    pioneer: { pal: { s: '#e8e4d8', s2: '#c94634', a: '#2f5f9e', g: '#8fd0ff' }, head: 'dome', torso: 'p3', arm: 'round', leg: 'round', hand: 'five', foot: 'slab', text: 'P-3', pack: 'tall', gloss: 0.55, logo: 'flower' },
    ironclad: { pal: { s: '#5e646a', s2: '#8a4f34', a: '#c9973e', g: '#ff8a3a' }, k: 'paint', head: 'grille', torso: 'boiler', arm: 'pipe', leg: 'pipe', hand: 'mitt', foot: 'block', rivet: 1, pack: 'stack', logo: 'flame' },
    stevedore: { pal: { s: '#2a5280', s2: '#e2d9c2', a: '#d87c2e', g: '#ffe0a0' }, head: 'porthole', torso: 'barrel', arm: 'pipe', leg: 'plate', hand: 'hook', foot: 'slab', text: 'HB', pack: 'rope', logo: 'anchor' },
    girder: { pal: { s: '#b0452c', s2: '#7a3324', a: '#e2bb4a', g: '#ffd070' }, head: 'cab', torso: 'lattice', arm: 'lattice', leg: 'lattice', hand: 'clamp', foot: 'slab', text: 'MK4', pack: 'none', logo: 'beam' },
    mason: { pal: { s: '#9d9a8c', s2: '#e0b72e', a: '#33353a', g: '#c8ff70' }, head: 'slab', torso: 'block', arm: 'plate', leg: 'block', hand: 'paddle', foot: 'block', pack: 'none', matte: 1, logo: 'beam' },
    warden: { pal: { s: '#2a3a64', s2: '#cfd3da', a: '#e6c445', g: '#4a8cff' }, head: 'periscope', torso: 'guard', arm: 'plate', leg: 'plate', hand: 'five', foot: 'boot', text: 'W-11', pack: 'radio', logo: 'tower' },
    bastion: { pal: { s: '#30343c', s2: '#1d1f24', a: '#5a8fd0', g: '#a8d8ff' }, head: 'riot', torso: 'riot', arm: 'shield', leg: 'plate', hand: 'glove', foot: 'boot', text: 'BSTN', pack: 'none', logo: 'tower' },
    sentry: { pal: { s: '#667045', s2: '#474e34', a: '#d8d4c0', g: '#ff5a2a' }, head: 'tri', torso: 'mil', arm: 'plate', leg: 'plate', hand: 'five', foot: 'boot', text: 'MIL-9', pack: 'radio', matte: 1, logo: 'star' },
    grenadier: { pal: { s: '#565f43', s2: '#2c2f28', a: '#cdbb48', g: '#ff3a1e' }, head: 'sunk', torso: 'heavy', arm: 'heavy', leg: 'heavy', hand: 'glove', foot: 'boot', text: '12', pack: 'vents', size: 1.1, matte: 1, logo: 'star' },
    foreman: { pal: { s: '#ea8a2c', s2: '#27406a', a: '#f2efe6', g: '#fff0c0' }, head: 'hardhat', torso: 'harness', arm: 'round', leg: 'plate', hand: 'five', foot: 'boot', text: '01', pack: 'box', logo: 'river' },
    driller: { pal: { s: '#cf9230', s2: '#4a4640', a: '#8a8e94', g: '#fff2b8' }, head: 'miner', torso: 'block', arm: 'pipe', leg: 'block', hand: 'drill', foot: 'slab', text: 'DX', pack: 'stack', lamps: 1, logo: 'pick' },
    welder: { pal: { s: '#4d545c', s2: '#94502c', a: '#d0a552', g: '#9fe4ff' }, head: 'slit', torso: 'apron', arm: 'plate', leg: 'plate', hand: 'torch', foot: 'boot', pack: 'tanks', scorch: 1, logo: 'bolt' },
    fireline: { pal: { s: '#c22a22', s2: '#c9ced4', a: '#ecc93a', g: '#fff0b0' }, head: 'firehelm', torso: 'guard', arm: 'round', leg: 'plate', hand: 'glove', foot: 'boot', text: 'F-7', pack: 'tanks', gloss: 0.6, logo: 'maltese' },
    harvester: { pal: { s: '#41853a', s2: '#ebcb32', a: '#2a2c26', g: '#ffe890' }, head: 'cab', torso: 'barrel', arm: 'pipe', leg: 'plate', hand: 'rake', foot: 'slab', text: 'PC', pack: 'hopper', straw: 1, logo: 'wheat' },
    dockhand: { pal: { s: '#2f8583', s2: '#e06a44', a: '#e2d9c2', g: '#ffe0a0' }, head: 'porthole', torso: 'block', arm: 'long', leg: 'pipe', hand: 'clamp', foot: 'slab', text: '80', pack: 'rope', barnacle: 1, logo: 'anchor' },
    wrecker: { pal: { s: '#2d2d31', s2: '#ecc726', a: '#8a8e94', g: '#ffb03a' }, head: 'barred', torso: 'heavy', arm: 'heavy', leg: 'plate', hand: 'maul', foot: 'slab', text: 'UC', pack: 'vents', hazard: 1, logo: 'ball' },
    paladin: { pal: { s: '#66abdf', s2: '#f3f1ea', a: '#e2bd55', g: '#a8e0ff' }, head: 'knight', torso: 'p3', arm: 'shield', leg: 'round', hand: 'five', foot: 'boot', pack: 'none', laurel: 1, gloss: 0.6, logo: 'laurel' },
    quarry: { pal: { s: '#8b7a58', s2: '#5f5647', a: '#c9742e', g: '#ffd890' }, head: 'sunk', torso: 'block', arm: 'heavy', leg: 'block', hand: 'pick', foot: 'block', pack: 'hopper', matte: 1, logo: 'pick' },
    goliath: { pal: { s: '#dc6428', s2: '#e6decb', a: '#3a3e44', g: '#bfe8ff' }, head: 'visorbox', torso: 'heavy', arm: 'heavy', leg: 'heavy', hand: 'five', foot: 'slab', text: 'GOL', pack: 'tall', size: 1.24, logo: 'river' },
  },
  tracked: {
    sweeper: { pal: { s: '#d9c24e', s2: '#e9e6da', a: '#2f5f4a', g: '#ffb03a' }, form: 'low', tool: 'brushes', deck: 'hopper', beacon: 1, arm: 'broom', lens: 1, logo: 'recycle' },
    barrow: { pal: { s: '#4a6e90', s2: '#8a6a42', a: '#d8d0b8', g: '#ffe0a0' }, form: 'flat', tool: 'none', deck: 'bed', arm: 'fork', lens: 1, logo: 'anchor' },
    mole: { pal: { s: '#7a6038', s2: '#4a4438', a: '#c98a2e', g: '#fff0b0' }, form: 'low', tool: 'scoop', deck: 'lamps', arm: 'claw', lens: 2, logo: 'pick' },
    scout: { pal: { s: '#7f7d58', s2: '#4c4c3a', a: '#d8d4b8', g: '#7fffa0' }, form: 'small', tool: 'camera', deck: 'antenna', arm: 'grip', lens: 3, logo: 'star' },
    mower: { pal: { s: '#4c8f3c', s2: '#e2c22e', a: '#2a2e28', g: '#ffe890' }, form: 'low', tool: 'blades', deck: 'basket', arm: 'shears', lens: 1, logo: 'tree' },
    bellhop: { pal: { s: '#8e2b2c', s2: '#c9a24a', a: '#e8dcc0', g: '#ffe0a0' }, form: 'flat', tool: 'none', deck: 'rails', arm: 'white', lens: 1, logo: 'bell' },
    plough: { pal: { s: '#e0722a', s2: '#3a3d42', a: '#f0ede2', g: '#ffb03a' }, form: 'tall', tool: 'plough', deck: 'salt', beacon: 1, arm: 'claw', lens: 2, logo: 'snow' },
    washer: { pal: { s: '#d8e2e8', s2: '#3a7fb0', a: '#f0f4f4', g: '#8fe0ff' }, form: 'low', tool: 'squeegee', deck: 'tank', arm: 'hose', lens: 1, logo: 'drop' },
    kennel: { pal: { s: '#2a2c33', s2: '#14151a', a: '#5a6a80', g: '#ff4a3a' }, form: 'small', tool: 'muzzle', deck: 'spine', arm: 'grip', lens: 4, logo: 'paw' },
    mulcher: { pal: { s: '#5f7040', s2: '#3a4030', a: '#e0b02a', g: '#ffd060' }, form: 'tall', tool: 'jaws', deck: 'chute', arm: 'saw', lens: 1, logo: 'leaf' },
    vendor: { pal: { s: '#c8302c', s2: '#f2efe6', a: '#e8c040', g: '#ffe8c0' }, form: 'tall', tool: 'hatch', deck: 'vending', arm: 'white', lens: 2, logo: 'cup' },
    patrol: { pal: { s: '#e8ebee', s2: '#243a6a', a: '#e0c040', g: '#4a8cff' }, form: 'small', tool: 'ticket', deck: 'lightbar', beacon: 2, arm: 'baton', lens: 2, logo: 'tower' },
    forkling: { pal: { s: '#e88a2a', s2: '#2e3034', a: '#d8d4c4', g: '#ffe0a0' }, form: 'tall', tool: 'forks', deck: 'mast', arm: 'fork', lens: 1, logo: 'river' },
    gantry: { pal: { s: '#dcb62e', s2: '#4a4e54', a: '#a24430', g: '#ffe0a0' }, form: 'flat', tool: 'none', deck: 'crane', arm: 'hook', lens: 1, logo: 'beam' },
    scrubber: { pal: { s: '#8fa4b4', s2: '#e6e9ea', a: '#4a6a8a', g: '#a8f0ff' }, form: 'round', tool: 'pad', deck: 'tank', arm: 'broom', lens: 1, logo: 'clip' },
    courier: { pal: { s: '#3a5f9e', s2: '#e8e4d8', a: '#e0b03a', g: '#ffffff' }, form: 'tall', tool: 'none', deck: 'lockers', arm: 'white', lens: 2, logo: 'wings' },
    ragpicker: { pal: { s: '#6e5a48', s2: '#4a4038', a: '#a86a3a', g: '#ffc870' }, form: 'low', tool: 'rake', deck: 'cage', arm: 'claw', lens: 1, logo: 'recycle' },
    breacher: { pal: { s: '#5a6066', s2: '#33373c', a: '#d8b83a', g: '#ff4a2a' }, form: 'tall', tool: 'ram', deck: 'armour', arm: 'grip', lens: 1, logo: 'skull' },
    treadle: { pal: { s: '#8a5f38', s2: '#5e6468', a: '#c9a24a', g: '#ffe6b0' }, form: 'flat', tool: 'drawers', deck: 'bench', arm: 'vice', lens: 2, logo: 'spool' },
    crawler: { pal: { s: '#b4b8bc', s2: '#7a7f86', a: '#c83a2e', g: '#fff0c0' }, form: 'quad', tool: 'none', deck: 'platform', arm: 'fork', lens: 1, logo: 'rocket' },
  },
  // the yard machines: a frame each (errands.js), a head each (errand_heads.js), what looks out of it (yard_face.js), and what lights them
  errand: {
    gibbet: { pal: { s: '#3a3f3c', s2: '#5a5f58', a: '#8a6a34', g: '#ffb04a' }, form: 'gibbet', head: 'burnt', face: 'ember', arm: 'wick', lens: 2, logo: 'flame' },
    glazier: { pal: { s: '#4a5256', s2: '#7d868a', a: '#9a8a5a', g: '#bfe8f0' }, form: 'glazier', head: 'plate7', face: 'cluster', arm: 'cup', lens: 2, logo: 'eye' },
    scour: { pal: { s: '#4c5148', s2: '#6f7568', a: '#8a7c50', g: '#b8d8b0' }, form: 'scour', head: 'trunk', face: 'respirator', arm: 'scalp', lens: 2, logo: 'drop' },
    feeder: { pal: { s: '#5a4038', s2: '#84705c', a: '#8a6a3a', g: '#ffb868' }, form: 'feeder', head: 'funnel', face: 'ladle', arm: 'spoon', lens: 2, logo: 'cross' },
    courier: { pal: { s: '#4a2a28', s2: '#6a5a48', a: '#a88444', g: '#ffe0b0' }, form: 'courier', head: 'letterface', face: 'letterbox', arm: 'paper', lens: 2, logo: 'crown' },
    maw: { pal: { s: '#4e4a38', s2: '#6a6048', a: '#a08a30', g: '#ffb040' }, form: 'maw', head: 'crusher', face: 'teeth', arm: 'grabber', lens: 2, logo: 'recycle' },
    vigil: { pal: { s: '#3a3e44', s2: '#565c64', a: '#8a3a2c', g: '#dff2ff' }, form: 'vigil', head: 'turret', face: 'iris', arm: 'lens', lens: 2, logo: 'eye' },
    lung: { pal: { s: '#7a5548', s2: '#94705a', a: '#a5813c', g: '#ffd8a0' }, form: 'lung', head: 'bell', face: 'reed', arm: 'bell', lens: 2, logo: 'mask' },
    bearer: { pal: { s: '#1d1c21', s2: '#33313a', a: '#a5823c', g: '#cfe8d8' }, form: 'bearer', head: 'crape', face: 'coins', arm: 'glove', lens: 2, logo: 'laurel' },
    scaffold: { pal: { s: '#6a5230', s2: '#4a4034', a: '#a04a28', g: '#a8e4ff' }, form: 'scaffold', head: 'welder', face: 'slit', arms: 1, arm: 'clamp', lens: 2, logo: 'wrench' },
    gullet: { pal: { s: '#4a3430', s2: '#6a4a40', a: '#8a7a3a', g: '#d0ff70' }, form: 'gullet', head: 'mawring', face: 'throat', arm: 'ringmouth', lens: 2, logo: 'drop' },
    reaper: { pal: { s: '#4e5236', s2: '#6a5a38', a: '#a8552c', g: '#ff7a3a' }, form: 'reaper', head: 'wedge', face: 'slots', arm: 'scythe', lens: 2, logo: 'leaf' },
    knacker: { pal: { s: '#5a4034', s2: '#7a5a44', a: '#8c2f26', g: '#ffd890' }, form: 'knacker', head: 'sewn', face: 'hood', arm: 'saw', lens: 2, logo: 'skull' },
    pall: { pal: { s: '#6a4e44', s2: '#8a6a5a', a: '#7a6a48', g: '#ffe0c0' }, form: 'pall', head: 'stretched', face: 'under', arm: 'web', lens: 2, logo: 'umbrella' },
    larder: { pal: { s: '#7c8482', s2: '#5a6260', a: '#8a5a34', g: '#bfe4f4' }, form: 'larder', head: 'coldstore', face: 'hatch', arms: 1, arm: 'frost', lens: 2, logo: 'snow' },
    wheel: { pal: { s: '#3c3836', s2: '#5a4a40', a: '#8a5a30', g: '#ff9040' }, form: 'wheel', head: 'irons', face: 'bridle', arm: 'flail', lens: 2, logo: 'wheat' },
    clinker: { pal: { s: '#2e2b2a', s2: '#4a403a', a: '#8a4a24', g: '#ff6a20' }, form: 'clinker', head: 'charred', face: 'char', arms: 1, arm: 'wire', lens: 2, logo: 'flame' },
    choir: { pal: { s: '#4a2c2a', s2: '#7a6a50', a: '#a08040', g: '#ffdca0' }, form: 'choir', head: 'conductor', face: 'jaw', arm: 'baton', lens: 2, logo: 'note' },
    paviour: { pal: { s: '#5c5e5a', s2: '#44464a', a: '#b08a2c', g: '#ffc860' }, form: 'paviour', head: 'castblock', face: 'cast', arm: 'stamp', lens: 2, logo: 'cone' },
    courser: { pal: { s: '#4a4642', s2: '#6c665c', a: '#6a3a2a', g: '#e8f4ff' }, form: 'courser', head: 'bareskull', face: 'bare', arm: 'blade', lens: 2, logo: 'tower' },
    // (nowhere but in the great works of a metropolis: in the order catalog.py has them)
    overseer: { pal: { s: '#2e3a34', s2: '#4c5a50', a: '#a5813c', g: '#bfe6d8' }, form: 'overseer', head: 'greenshade', face: 'cluster', arm: 'glove', lens: 2, logo: 'eye' },
    stoker: { pal: { s: '#33302e', s2: '#4e3c30', a: '#8a3a1c', g: '#ffa640' }, form: 'stoker', head: 'firebox', face: 'ember', arm: 'wire', lens: 2, logo: 'flame' },
    gibbon: { pal: { s: '#4a3a34', s2: '#6a5648', a: '#a8803a', g: '#ffe2a8' }, form: 'gibbon', head: 'flatcap', face: 'iris', arm: 'web', lens: 2, logo: 'wrench' },
    shears: { pal: { s: '#3a3436', s2: '#5c3522', a: '#a97f36', g: '#e6eef4' }, form: 'shears', head: 'thimble', face: 'slots', arm: 'blade', lens: 2, logo: 'skull' },
    hod: { pal: { s: '#6a5a40', s2: '#4a3e30', a: '#8a5a34', g: '#ffd890' }, form: 'hod', head: 'sackcloth', face: 'hood', arm: 'grabber', lens: 2, logo: 'recycle' },
    looker: { pal: { s: '#4a2c1a', s2: '#6a5a48', a: '#a88444', g: '#a8d8ff' }, form: 'looker', head: 'eyepiece', face: 'iris', arm: 'lens', lens: 2, logo: 'eye' },
    scribe: { pal: { s: '#2e3036', s2: '#cfc4a6', a: '#a5823c', g: '#ffe8b8' }, form: 'scribe', head: 'blotter', face: 'letterbox', arm: 'paper', lens: 2, logo: 'crown' },
    mastiff: { pal: { s: '#3a2622', s2: '#55504a', a: '#a02a20', g: '#ff6a3a' }, form: 'mastiff', head: 'lodestone', face: 'teeth', arm: 'clamp', lens: 2, logo: 'tower' },
    maestro: { pal: { s: '#17161a', s2: '#5a1f1a', a: '#a88442', g: '#ffdca0' }, form: 'maestro', head: 'kapellkopf', face: 'jaw', arm: 'baton', lens: 2, logo: 'note' },
    gleaner: { pal: { s: '#c6bdae', s2: '#a07a63', a: '#a5813c', g: '#ffd27a' }, form: 'gleaner', head: 'marble', face: 'bare', arm: 'glove', lens: 2, logo: 'recycle' },
    milliner: { pal: { s: '#b9a98c', s2: '#5a1c28', a: '#a88444', g: '#ffd8c0' }, form: 'milliner', head: 'standhead', face: 'cast', arm: 'paper', lens: 2, logo: 'mask' },
    drayman: { pal: { s: '#4a4434', s2: '#5a3820', a: '#a07a2c', g: '#ffc86a' }, form: 'drayman', head: 'topper', face: 'bridle', arm: 'flail', lens: 2, logo: 'wheat' },
  },
};

export const KEYS = {};
for (const c of CLASSES) KEYS[c] = Object.keys(DESIGNS[c]);

const CODE = { b: 'basic', f: 'fembot', n: 'nandroid', l: 'labor', t: 'tracked', o: 'errand' };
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
export const bodyOf = (cls, m, q = 5, g) => lookOf(cls, m, 'torso', q, g) + (cls === 'errand' && !(DESIGNS.errand[typeof m === 'string' ? m : KEYS.errand[m]] || {}).arms ? [] : cls === 'tracked' || cls === 'errand' ? ['l_arm', 'r_arm'] : ['l_arm', 'r_arm', 'l_leg', 'r_leg']).map((s) => '+' + lookOf(cls, m, s, q, g)).join('');
