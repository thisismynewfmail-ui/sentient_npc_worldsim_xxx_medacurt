// The Clot Spinneret (docs/hollow-kinds/spinneret.md; WP-D4.2, CLIENT 6.14): stubKind's placeholder over its anchor
// until the package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('spinneret', { shape: 'carpet', deck: 2, tier: 'standard', slots: 1, pose: 'spinneret' });
