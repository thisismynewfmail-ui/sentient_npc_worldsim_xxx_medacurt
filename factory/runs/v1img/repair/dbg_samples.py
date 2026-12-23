import importlib.util, json, os, shutil, sys, tempfile
wt = sys.argv[1]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
node = shutil.which("node")
src = tp.COCOON_JS
pre = src.split("  // A: every height and look, four facings")[0]
JS = pre + r"""
  const e = place(4, 8, 0, dress(woman, 1.92, 'dress', 'braid'), 'endure', 0, 0, 'x1');
  const D = new DeviceVisuals(game, null);
  for (const c of chunks.values()) D.onChunk(c);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500); cam.position.set(4, Y + 3, 14); cam.lookAt(4, Y + 1, 8); cam.updateMatrixWorld();
  for (let i = 0; i < 30; i++) { e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: e.last.hold }, { worldPos: e.obj.position, dist: 6 }); D.update(1 / 30, cam); }
  game.scene.updateMatrixWorld(true);
  const V = new THREE.Vector3();
  out.meshes = [];
  e.model.group.traverse((o) => {
    if (!o.isMesh || !o.geometry) return;
    let vis = true; for (let q = o; q; q = q.parent) if (q.visible === false) vis = false;
    const pa = o.geometry.attributes.position, ix = o.geometry.index, nt = ix ? ix.count / 3 : pa.count / 3;
    let area = 0, samples = 0;
    const P = (i) => V.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld).clone();
    for (let t = 0; t < nt; t++) {
      const a = P(ix ? ix.getX(t * 3) : t * 3), b = P(ix ? ix.getX(t * 3 + 1) : t * 3 + 1), c = P(ix ? ix.getX(t * 3 + 2) : t * 3 + 2);
      area += b.clone().sub(a).cross(c.clone().sub(a)).length() / 2;
      const N = Math.max(1, Math.min(120, Math.ceil(Math.max(a.distanceTo(b), a.distanceTo(c), b.distanceTo(c)) / 0.008)));
      samples += (N + 1) * (N + 2) / 2;
    }
    let p = o.parent; while (p && !p.name) p = p.parent;
    out.meshes.push({ part: p ? p.name : '?', vis, nt, area: +area.toFixed(3), samples, mat: (Array.isArray(o.material) ? o.material.map((m) => m.type) : [o.material.type]).join('+') });
  });
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
tmp = tempfile.mkdtemp(prefix="v1img_dbg_")
tp.copy_modules(tmp)
res = tp.node_run(node, tmp, "dbg.mjs", JS.replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())).replace("/*COCOON_MODES*/[]", "[]"))
shutil.rmtree(tmp, ignore_errors=True)
if res.get("error"): print(res["error"][:2000])
tot = 0
for m in sorted(res.get("meshes", []), key=lambda m: -m["samples"]):
    tot += m["samples"]; print(m)
print("total samples", tot)
