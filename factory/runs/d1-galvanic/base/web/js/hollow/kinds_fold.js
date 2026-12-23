// The kinds of the Fold (deck 1): the aggregator of their kind modules (plan 0.3, Appendix B; CLIENT 3.1). Each kind
// lives in its own module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally `export function
// sound`), and this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1 kind is never
// replaced). A kind's package fills its own module and never edits this file.
import { collect } from './kinds_common.js';
import * as carousel from './kind_carousel.js';
import * as tally from './kind_tally.js';
import * as shelfward from './kind_shelfward.js';
import * as censer from './kind_censer.js';
import * as carillon from './kind_carillon.js';
import * as lavage from './kind_lavage.js';
import * as drover from './kind_drover.js';
import * as consoler from './kind_consoler.js';
import * as mimic from './kind_mimic.js';
import * as lexicon from './kind_lexicon.js';
import * as ignition from './kind_ignition.js';
import * as lung from './kind_lung.js';

const { KIND, SOUND } = collect({
  carousel, tally, shelfward, censer, carillon, lavage, drover, consoler, mimic, lexicon, ignition, lung,
});
export { KIND, SOUND };
