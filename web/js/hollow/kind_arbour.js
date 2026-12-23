// The Mending Arbour (docs/hollow-kinds/arbour.md; WP-D2.5, CLIENT 6.19): stubKind's placeholder over its anchor until
// the package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('arbour', { shape: 'carpet', deck: 2, tier: 'standard', slots: 2, pose: ['arbour', 'healer'] });
