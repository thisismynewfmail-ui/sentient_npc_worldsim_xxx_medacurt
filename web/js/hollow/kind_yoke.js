// The Twin Yoke (docs/hollow-kinds/yoke.md; WP-D2.1, CLIENT 6.26): stubKind's placeholder over its anchor until the
// package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('yoke', { shape: 'cube', deck: 3, tier: 'hero', slots: 2, pose: 'yoke' });
