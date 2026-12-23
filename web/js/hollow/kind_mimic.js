// The Mimic Glass (docs/hollow-kinds/mimic.md; WP-D6.2, CLIENT 6.9): stubKind's placeholder over its anchor until the
// package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('mimic', { shape: 'stool', deck: 1, tier: 'standard', slots: 1, pose: 'mimic' });
