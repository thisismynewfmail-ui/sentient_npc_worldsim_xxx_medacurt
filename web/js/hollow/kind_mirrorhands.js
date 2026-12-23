// The Mirror Hands (docs/hollow-kinds/mirrorhands.md; WP-D6.5, CLIENT 6.30): stubKind's placeholder over its anchor
// until the package draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('mirrorhands', { shape: 'stool', deck: 3, tier: 'standard', slots: 1, pose: 'mirrorhands' });
