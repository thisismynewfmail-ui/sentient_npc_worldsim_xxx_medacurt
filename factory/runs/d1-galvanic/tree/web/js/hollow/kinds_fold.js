// The kinds of the Fold (deck 1): the aggregator of their kind modules (plan 0.3, Appendix B; CLIENT 3.1). Each kind
// lives in its own module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally `export function
// sound`), and this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1 kind is never
// replaced). Empty until WP-31 adds the 12 imports in one commit (carousel, tally, shelfward, censer, carillon, lavage,
// drover, consoler, mimic, lexicon, ignition, lung), for example:
//   import * as carousel from './kind_carousel.js';
//   const { KIND, SOUND } = collect({ carousel, ... });
import { collect } from './kinds_common.js';

const { KIND, SOUND } = collect({});
export { KIND, SOUND };
