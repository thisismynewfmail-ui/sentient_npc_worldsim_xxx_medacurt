import { JS } from './head.mjs';
const DV = await import(JS + 'devices.js'), ARM = await import(JS + 'ways_arms.js');
const all = new Set([...Object.keys(ARM.OUT), ...Object.keys(ARM.IN)]); if (process.env.ONLY) for (const k of [...all]) if (!process.env.ONLY.split(",").includes(k)) all.delete(k);
for (const k of all) { const K = DV.kindDef(k); if (!K) { console.log(k, 'NO KIND'); continue; }
  const s = K.service || {}; console.log(k, 'OUT', JSON.stringify(ARM.OUT[k] && ARM.OUT[k].p), 'IN', JSON.stringify(ARM.IN[k] && ARM.IN[k].p), 'own', JSON.stringify([K.out, K.in]), 'origin', JSON.stringify(K.origin), 'pick', JSON.stringify(K.pick)); console.log('     svc', JSON.stringify(s).slice(0, 900)); }
