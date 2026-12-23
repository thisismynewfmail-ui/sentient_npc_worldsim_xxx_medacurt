// The Replenishment Orchard (docs/hollow-kinds/orchard.md; WP-D2.4, CLIENT 6.18): stubKind's placeholder over its
// anchor until the package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('orchard', { shape: 'chair', deck: 2, tier: 'hero', slots: 6, pose: 'orchard' });
