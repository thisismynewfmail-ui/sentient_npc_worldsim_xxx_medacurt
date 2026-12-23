// ways1's rails (a fixture's local_ways) put into the judge's data of a hive of any seed and turn:
//   WEB=$PWD/web node --import T/gl/three_hook.mjs T/ways_data.mjs <data folder> <fixture_<size>.json> <new folder>
import fs from 'node:fs';
import path from 'node:path';
import * as THREE from 'three';
import { mod } from './lab.mjs';
const [src, fix, out] = process.argv.slice(2), { hiveFrame } = await mod('hollow/halls_core.js'), { cleanPlan } = await mod('hollow/decks.js');
const meta = JSON.parse(fs.readFileSync(path.join(src, 'meta.json'), 'utf8')), Q = JSON.parse(fs.readFileSync(fix, 'utf8')), g = new THREE.Group();
hiveFrame(cleanPlan(meta.plan)).place(g); g.updateMatrixWorld(true);
const at = (p, r = 1) => { const v = new THREE.Vector3(p[0], p[1], p[2]); if (r) v.applyMatrix4(g.matrixWorld); else v.transformDirection(g.matrixWorld); return [v.x, v.y, v.z].map((x) => Math.round(x * 1e4) / 1e4).concat(p.slice(3)); };
meta.plan.ways = Q.local_ways.map((w) => ({ ...w, pts: w.pts.map((p) => at(p)), wheels: (w.wheels || []).map((p) => at(p)), hatch: (w.hatch || []).map((k) => ({ ...k, p: at(k.p), n: (([x, , z]) => [x, z])(at([k.n[0], 0, k.n[1]], 0)) })), st: [] }));
fs.mkdirSync(out, { recursive: true });
for (const n of ['chunks.bin', 'registry.json', 'keep.json']) { const t = path.join(out, n); fs.rmSync(t, { force: true }); fs.symlinkSync(path.join(fs.realpathSync(src), n), t); }
fs.writeFileSync(path.join(out, 'meta.json'), JSON.stringify(meta)); console.log(out, meta.plan.ways.length, 'ways, rot', meta.plan.rot);
