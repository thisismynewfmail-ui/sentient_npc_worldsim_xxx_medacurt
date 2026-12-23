// The Root Bloom (docs/hollow-kinds/bloom.md; WP-D4.5, CLIENT 6.17): stubKind's placeholder over its anchor until the
// package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('bloom', { shape: 'carpet', deck: 2, tier: 'standard', slots: 1, pose: 'bloom' });
