// The kinds of the Engine Deck (deck 3): the aggregator of their kind modules (plan 0.3, Appendix B; CLIENT 3.1). Each
// kind lives in its own module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally `export
// function sound`), and this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1 kind is
// never replaced). A kind's package fills its own module and never edits this file.
import { collect } from './kinds_common.js';
import * as galvanic from './kind_galvanic.js';
import * as stepmill from './kind_stepmill.js';
import * as galley from './kind_galley.js';
import * as yoke from './kind_yoke.js';
import * as palate from './kind_palate.js';
import * as somnarium from './kind_somnarium.js';
import * as mindseye from './kind_mindseye.js';
import * as mirrorhands from './kind_mirrorhands.js';

const { KIND, SOUND } = collect({ galvanic, stepmill, galley, yoke, palate, somnarium, mindseye, mirrorhands });
export { KIND, SOUND };
