// The kinds of the Sanguine Works (deck 2): the aggregator of their kind modules (plan 0.3, Appendix B; CLIENT 3.1).
// Each kind lives in its own module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally
// `export function sound`), and this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1
// kind is never replaced). Empty until WP-31 adds the 10 imports in one commit (orrery, spinneret, thorn, bellows,
// bloom, orchard, arbour, inmost, lattice, murmur), for example:
//   import * as orrery from './kind_orrery.js';
//   const { KIND, SOUND } = collect({ orrery, ... });
import { collect } from './kinds_common.js';

const { KIND, SOUND } = collect({});
export { KIND, SOUND };
