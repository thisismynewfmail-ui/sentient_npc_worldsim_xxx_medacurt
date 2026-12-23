// Where a unit's hand goes at the fourteen machines of the first hives (decisions.md, Dec 19; CLIENT 7.3 "the 14";
// integration 2.4): each kind's `service` table {job: [style, [x, y, z], prop]} - devices.js gives it to the kind, the
// hub's serviceTarget (index.js) turns it into the world, chores.js brings the hand (or its tool's tip) there.
//
// Points are in the model's own frame, metres (the anchor's floor centre, -z the way it faces), and every one lies on the
// machine itself: a rail, a feed port, a rib, a band's track, a tray. The guiding jobs (put, take, round: a Keeper
// bringing her, taking her out, looking in on her) have the latch or the strut by which the machine is opened for her,
// never her: no point here is on a held woman, on her clothes or in the space she fills (tests/test_hollow_devices.py
// measures each against the built model, test_hollow_chores.py works each beside the women it holds).
// Import-free, frozen: read only.

const P = (t) => Object.freeze(Object.fromEntries(Object.entries(t).map(([j, r]) => [j, Object.freeze([r[0], Object.freeze(r[1]), ...r.slice(2)])])));
// the three generic hands: a fault mended, a dead machine regrown, its valves seen to
const all = (mend, grow, tune) => ({ repair: ['thread', mend], regrow: ['pour', grow, 'canister'], service: ['tap', tune] });

// the feeding vine's basin stands on whatever floor lies under it (floor: metres from the anchor, < 0): its rows by that
// floor - devices.js asks for them as it builds one
export function vineRows(floor) {
  const rim = [0, floor + 0.26, -0.5];
  return P({ collect: ['low', rim], bowl: ['low', rim], water: ['low', rim, 'canister'], repair: ['low', rim], regrow: ['low', rim, 'canister'], service: ['low', rim],
    inspect: ['low', rim, 'wand'], _: ['low', rim] });
}

export const SERVICE_V1 = Object.freeze({
  // the pod's foot end faces the aisle: the lid's rail there is its latch, the port over it feeds the charge
  berth: P({ put: ['guide', [0.43, 0.22, -1.5]], take: ['guide', [0.43, 0.22, -1.5]], round: ['guide', [-0.46, 0.8, -1.51]],
    restart: ['tap', [0, 0.46, -1.42]], ...all([0.4, 0.44, -1.49], [0.4, 0.44, -1.49], [0, 0.46, -1.42]),
    inspect: ['probe', [0.4, 0.44, -1.49], 'wand'], _: ['tap', [-0.46, 0.8, -1.51]] }),
  // the ribs carry the cuffs' struts; the spine behind her carries the feed up to the gland
  frame: P({ put: ['guide', [0.54, 1.26, -0.09]], take: ['guide', [0.54, 1.26, -0.09]], round: ['guide', [-0.51, 1.25, 0.07]],
    restart: ['tap', [0, 1.55, 0.44]], collect: ['lift', [0, 1.04, -0.81]], ...all([0, 1.19, 0.45], [0, 0.8, 0.45], [0, 1.55, 0.44]),
    inspect: ['probe', [0, 1.55, 0.44], 'wand'], _: ['tap', [0, 1.19, 0.45]] }),
  // the tracks her bands draw back into, on the shell's lips; the geodes bud on its flanks
  cocoon: P({ put: ['guide', [0.6, 1.12, 0.21]], take: ['guide', [0.6, 1.12, 0.21]], round: ['guide', [-0.57, 0.83, 0.23]],
    crack: ['scrape', [0.69, 1.38, 0.32], 'scraper'], restart: ['tap', [-0.57, 0.83, 0.23]], ...all([-0.57, 0.83, 0.23], [-0.66, 1.6, 0.3], [-0.57, 0.83, 0.23]),
    inspect: ['probe', [-0.66, 1.6, 0.3], 'wand'], _: ['tap', [-0.57, 0.83, 0.23]] }),
  // (hung from the ceiling: its floor is some five below) the long rail she is laid over, the canopy's post
  cradle: P({ put: ['guide', [-0.2, -3.47, -0.95]], take: ['guide', [-0.2, -3.47, -0.95]], round: ['guide', [-0.7, -3.48, -0.96]],
    scrape: ['scrape', [-0.68, -3.1, -0.94], 'scraper'], ...all([0.25, -3.7, -0.97], [-0.68, -3.1, -0.94], [-0.68, -3.1, -0.94]), inspect: ['probe', [0.54, -3.5, -0.3], 'wand'], _: ['tap', [0.54, -3.5, -0.3]] }),
  // the bench: the tray of parts at its far end, the shuttle's arch, the corner by which its sleeves are swung aside
  loom: P({ put: ['guide', [0.5, 0.86, -0.85]], take: ['guide', [0.5, 0.86, -0.85]], round: ['guide', [-0.5, 0.86, -0.85]],
    collect: ['lift', [0, 0.89, -1.29]], unjam: ['lever', [0, 0.95, -1.0]], restart: ['tap', [0.5, 0.86, -0.85]], crown: ['thread', [0.5, 1.3, -1.19]],
    ...all([0, 0.95, -1.0], [0.5, 1.3, -1.19], [0.5, 1.3, -1.19]), inspect: ['probe', [0.5, 1.3, -1.19], 'wand'], _: ['tap', [0.5, 0.86, -0.85]] }),
  // the chair's arms, and the feelers that carry what the halo reads (the halo itself is over a unit's reach)
  memory: P({ put: ['guide', [0.52, 1.04, -0.15]], take: ['guide', [0.52, 1.04, -0.15]], round: ['guide', [-0.42, 1.4, 0.2]],
    read: ['read', [0.42, 1.4, 0.2]], ...all([0.52, 1.04, -0.15], [-0.42, 1.4, 0.2], [-0.42, 1.4, 0.2]),
    inspect: ['probe', [0.42, 1.4, 0.2], 'wand'], _: ['tap', [-0.42, 1.4, 0.2]] }),
  // the wind chest's two ends, outside her arms; the pipes over it
  organ: P({ put: ['guide', [0.68, 1.6, 0.36]], take: ['guide', [0.68, 1.6, 0.36]], round: ['guide', [-0.68, 1.6, 0.36]],
    restart: ['tap', [0.68, 1.6, 0.36]], unjam: ['lever', [0.5, 1.9, 0.38]], ...all([0.5, 1.9, 0.38], [-0.68, 1.6, 0.36], [-0.68, 1.6, 0.36]),
    inspect: ['probe', [-0.68, 1.6, 0.36], 'wand'], _: ['tap', [-0.68, 1.6, 0.36]] }),
  // the rim of the wheel over the pit's edge, where the walkway comes to it: hauled free, held still while she steps off
  dynamo: P({ put: ['guide', [1.25, -1.69, 2.84]], take: ['guide', [1.25, -1.69, 2.84]], round: ['guide', [-1.25, -1.69, 2.84]],
    unjam: ['lever', [1.25, -1.69, 2.84]], restart: ['lever', [-1.25, -1.69, 2.84]], ...all([-1.25, -1.69, 2.84], [1.25, -1.96, 2.61], [1.25, -1.96, 2.61]),
    inspect: ['probe', [-1.25, -1.69, 2.84], 'wand'], _: ['tap', [-1.25, -1.69, 2.84]] }),
  // the arch's two columns; the crop's tray on its stalk
  maw: P({ put: ['guide', [-1.47, 1.06, 0.5]], take: ['guide', [-1.47, 1.06, 0.5]], round: ['guide', [-1.47, 1.06, 0.5]],
    collect: ['lift', [0.93, 0.93, -0.25]], unjam: ['lever', [1.55, 1.2, 0.5]], ...all([1.52, 0.9, 0.49], [-1.54, 1.35, 0.5], [1.52, 0.9, 0.49]),
    inspect: ['probe', [-1.54, 1.35, 0.5], 'wand'], _: ['tap', [1.52, 0.9, 0.49]] }),
  // the cage's ribs: the front one swings for her, the arm of the plate is reached from outside
  echo: P({ put: ['guide', [0.15, 1.05, -0.69]], take: ['guide', [0.15, 1.05, -0.69]], round: ['guide', [-0.37, 1.35, -0.57]],
    ...all([0.55, 1.84, 0.09], [-0.37, 1.35, -0.57], [0.53, 1.21, -0.38]), inspect: ['probe', [-0.37, 1.35, -0.57], 'wand'], _: ['tap', [0.53, 1.21, -0.38]] }),
  // (hung from the ceiling) its basin on the floor of the hall, some five below: vineRows
  vine: vineRows(-5),
  // the lip under the glass, where it is fed
  skinvat: P({ skin: ['pour', [0, 1.13, -0.54], 'canister'], ...all([0.28, 1.5, -0.45], [0, 1.13, -0.54], [0, 1.13, -0.54]),
    inspect: ['probe', [-0.28, 1.6, -0.44], 'wand'], _: ['tap', [0, 1.13, -0.54]] }),
  // the niche's outer ribs
  rest: P({ restart: ['scrape', [0.63, 1.2, 0.12], 'scraper'], ...all([-0.62, 1.3, 0.12], [-0.62, 1.3, 0.12], [0.63, 1.2, 0.12]),
    inspect: ['probe', [-0.62, 1.3, 0.12], 'wand'], _: ['tap', [0.63, 1.2, 0.12]] }),
  // the glyph ring round the dais, at its floor
  nexus: P({ read: ['read', [0, 0.29, 1.25]], study: ['read', [0, 0.29, 1.25]], wall: ['low', [0.6, 0.29, 1.1]], repair: ['low', [0.6, 0.29, 1.1]], regrow: ['low', [0.6, 0.29, 1.1], 'canister'],
    service: ['low', [0, 0.29, 1.25]], inspect: ['low', [0, 0.29, 1.25], 'wand'], _: ['low', [0, 0.29, 1.25]] }),
});
