// The Marrow Hoist (docs/hollow-kinds/hoist.md; package d7-hoist): stubKind's placeholder over its anchor until the
// package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('hoist', { shape: 'cube', deck: 3, tier: 'hero', slots: 0, pose: null });
