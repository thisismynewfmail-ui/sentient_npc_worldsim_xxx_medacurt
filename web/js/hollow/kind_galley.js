// The Galley (docs/hollow-kinds/galley.md; WP-D1.5, CLIENT 6.25): stubKind's placeholder over its anchor until the
// package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('galley', { shape: 'stool', deck: 3, tier: 'hero', slots: 8, pose: 'galley' });
