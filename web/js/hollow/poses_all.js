// Every pose of the Hollow's holds in one import (plan 0.3): poses.js and each kind's pose module (pose_<key>.js, which
// imports nothing but ./poses.js and calls registerPose for its hold kinds). The hub (index.js) imports this for the
// browser, so person.js and the crowd find every registered pose; the Node suites import it to see them all.
//
// One line a kind that holds anyone, in the registry's order (the Tally Spindle, the Lull Censer and the Calling
// Carillon hold nobody, nor do the Works' eight machines). A kind's package fills its own module and never edits this
// file.
import './pose_carousel.js';
import './pose_shelfward.js';
import './pose_lavage.js';
import './pose_drover.js';
import './pose_consoler.js';
import './pose_mimic.js';
import './pose_lexicon.js';
import './pose_ignition.js';
import './pose_lung.js';
import './pose_orrery.js';
import './pose_spinneret.js';
import './pose_thorn.js';
import './pose_bellows.js';
import './pose_bloom.js';
import './pose_orchard.js';
import './pose_arbour.js';
import './pose_inmost.js';
import './pose_lattice.js';
import './pose_murmur.js';
import './pose_galvanic.js';
import './pose_stepmill.js';
import './pose_galley.js';
import './pose_yoke.js';
import './pose_palate.js';
import './pose_somnarium.js';
import './pose_mindseye.js';
import './pose_mirrorhands.js';
import './pose_throatway.js';
import './pose_vigil.js';
import './pose_ganglion.js';
import './pose_litter.js';

export * from './poses.js';
