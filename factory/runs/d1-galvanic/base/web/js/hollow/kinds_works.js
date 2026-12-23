// The kinds of the Sanguine Works (deck 2): the aggregator of their kind modules (plan 0.3, Appendix B; CLIENT 3.1).
// Each kind lives in its own module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally
// `export function sound`), and this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1
// kind is never replaced). A kind's package fills its own module and never edits this file.
import { collect } from './kinds_common.js';
import * as orrery from './kind_orrery.js';
import * as spinneret from './kind_spinneret.js';
import * as thorn from './kind_thorn.js';
import * as bellows from './kind_bellows.js';
import * as bloom from './kind_bloom.js';
import * as orchard from './kind_orchard.js';
import * as arbour from './kind_arbour.js';
import * as inmost from './kind_inmost.js';
import * as lattice from './kind_lattice.js';
import * as murmur from './kind_murmur.js';

const { KIND, SOUND } = collect({ orrery, spinneret, thorn, bellows, bloom, orchard, arbour, inmost, lattice, murmur });
export { KIND, SOUND };
