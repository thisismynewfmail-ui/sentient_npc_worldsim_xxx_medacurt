// The Packer (docs/hollow-kinds/packer.md; package d7-packer): stubKind's placeholder over its anchor until the package
// draws it. No hive builds one while its row is not live.
import { stubKind } from './kinds_common.js';

export default stubKind('packer', { shape: 'cube', deck: 3, tier: 'fixture', slots: 0, pose: null });
