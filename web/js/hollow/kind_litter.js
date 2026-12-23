// The Litter (docs/hollow-kinds/litter.md; package d7-litter): stubKind's placeholder over its anchor until the package
// draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('litter', { shape: 'carpet', deck: null, tier: 'standard', slots: 1, pose: 'litter' });
