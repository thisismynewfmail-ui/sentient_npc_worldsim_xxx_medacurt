// The Drover's Ring (docs/hollow-kinds/drover.md; WP-D3.6, CLIENT 6.7): stubKind's placeholder over its anchor until
// the package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('drover', { shape: 'cube', deck: 1, tier: 'hero', slots: 6, pose: 'drover' });
