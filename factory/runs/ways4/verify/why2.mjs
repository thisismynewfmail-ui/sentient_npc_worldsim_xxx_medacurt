import { JS } from './head.mjs';
const ARM = await import(JS + 'ways_arms.js'), DV = await import(JS + 'devices.js');
console.log('inmost', JSON.stringify(ARM.OUT.inmost), JSON.stringify(DV.kindDef('inmost').seats), DV.kindDef('inmost').out);
