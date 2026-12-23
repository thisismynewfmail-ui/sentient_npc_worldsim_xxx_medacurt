// Repair tool (WP-V1IMG): the shell's own front, from devices.js as it is: for each cell of the probes' 2 cm grid (x, y), the
// smallest z any sample of the cocoon's static body (every part of the near model, and its crystals at full growth) reaches,
// with the part's material. Run from a directory copy_modules() made (tests/test_hollow_people.py). Prints JSON.
globalThis.document = globalThis.document || undefined;
const out = {};
try {
  const THREE = await import(process.argv[2]);
  const dv = await import('./hollow/devices.js');
  out.keys = Object.keys(dv).slice(0, 40);
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
