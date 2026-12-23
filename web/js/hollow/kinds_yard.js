// The kinds of the Works (the transport of the factory: the eight machines that work the ways, most of them in the
// Marshalling Yard, and the Litters): the aggregator of their kind modules (CLIENT 3.1). Each kind lives in its own
// module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally `export function sound`), and
// this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1 kind is never replaced). A
// kind's package fills its own module and never edits this file.
import { collect } from './kinds_common.js';
import * as shunt from './kind_shunt.js';
import * as hoist from './kind_hoist.js';
import * as reacher from './kind_reacher.js';
import * as stacks from './kind_stacks.js';
import * as decanter from './kind_decanter.js';
import * as sorter from './kind_sorter.js';
import * as packer from './kind_packer.js';
import * as press from './kind_press.js';
import * as litter from './kind_litter.js';

const { KIND, SOUND } = collect({ shunt, hoist, reacher, stacks, decanter, sorter, packer, press, litter });
export { KIND, SOUND };
