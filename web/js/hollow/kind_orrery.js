// The Haem Orrery (docs/hollow-kinds/orrery.md; WP-D4.1, CLIENT 6.13): stubKind's placeholder over its anchor until the
// package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('orrery', { shape: 'carpet', deck: 2, tier: 'standard', slots: 1, pose: 'orrery' });
