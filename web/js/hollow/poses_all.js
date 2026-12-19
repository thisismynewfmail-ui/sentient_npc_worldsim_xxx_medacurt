// Every pose of the Hollow's holds in one import (plan 0.3): poses.js and each kind's pose module (pose_<key>.js, which
// imports nothing but ./poses.js and calls registerPose for its hold kinds). The hub (index.js) imports this for the
// browser, so person.js and the crowd find every registered pose; the Node suites import it to see them all.
//
// One line a kind, in the registry's order (WP-31 writes the list for the 33 kinds; a kind's package fills its module):
//   import './pose_carousel.js';
export * from './poses.js';
