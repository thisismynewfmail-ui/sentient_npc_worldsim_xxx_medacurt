// The kinds of every deck: the aggregator of their kind modules (plan 0.3, Appendix B; CLIENT 3.1). Each kind lives in
// its own module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally `export function sound`),
// and this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1 kind is never replaced).
// Empty until WP-31 adds the 3 imports in one commit (throatway, vigil, ganglion), for example:
//   import * as throatway from './kind_throatway.js';
//   const { KIND, SOUND } = collect({ throatway, ... });
import { collect } from './kinds_common.js';

const { KIND, SOUND } = collect({});
export { KIND, SOUND };
