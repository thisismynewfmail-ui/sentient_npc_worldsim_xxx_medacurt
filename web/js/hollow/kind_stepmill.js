// The Endless Stair (docs/hollow-kinds/stepmill.md; WP-D1.4, CLIENT 6.24): stubKind's placeholder over its anchor until
// the package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('stepmill', { shape: 'cube', deck: 3, tier: 'hero', slots: 6, pose: 'stepmill' });
