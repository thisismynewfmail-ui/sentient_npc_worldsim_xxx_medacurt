// The Tally Spindle (docs/hollow-kinds/tally.md; WP-D3.2, CLIENT 6.2): stubKind's placeholder over its anchor until the
// package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('tally', { shape: 'cube', deck: 1, tier: 'fixture', slots: 0, pose: null });
