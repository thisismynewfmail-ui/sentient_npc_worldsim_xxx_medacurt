// The kinds of every deck: the aggregator of their kind modules (plan 0.3, Appendix B; CLIENT 3.1). Each kind lives in
// its own module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally `export function sound`),
// and this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1 kind is never replaced). A
// kind's package fills its own module and never edits this file.
import { collect } from './kinds_common.js';
import * as throatway from './kind_throatway.js';
import * as vigil from './kind_vigil.js';
import * as ganglion from './kind_ganglion.js';

const { KIND, SOUND } = collect({ throatway, vigil, ganglion });
export { KIND, SOUND };
