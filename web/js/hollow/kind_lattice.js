// The Reckoning Lattice (docs/hollow-kinds/lattice.md; WP-D6.1, CLIENT 6.21): stubKind's placeholder over its anchor
// until the package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('lattice', { shape: 'chair', deck: 2, tier: 'hero', slots: 6, pose: 'lattice' });
