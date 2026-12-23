// The Inmost Heart (docs/hollow-kinds/inmost.md; WP-D1.1, CLIENT 6.20): stubKind's placeholder over its anchor until
// the package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('inmost', { shape: 'cube', deck: 2, tier: 'hero', slots: 1, pose: 'inmost' });
