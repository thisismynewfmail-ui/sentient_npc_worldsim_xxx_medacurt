import importlib.util, json, os, shutil, sys, tempfile
wt = sys.argv[1]
sys.path.insert(0, wt)
spec = importlib.util.spec_from_file_location("tp", os.path.join(wt, "tests", "test_hollow_people.py"))
tp = importlib.util.module_from_spec(spec); spec.loader.exec_module(tp)
node = shutil.which("node")
HEAD = tp.COCOON_JS.split("  // A: every height and look, four facings")[0]
BODY = r"""
  const app = Object.assign({}, woman, { h: 1.92, fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: -1.2, thighs: 1.5 }, outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } } });
  const e = place(4, 8, 0, app, 'endure', 0, 0, 'x1');
  const D = new DeviceVisuals(game, null);
  for (const ch of chunks.values()) D.onChunk(ch);
  const cam = new THREE.PerspectiveCamera(60, 1.5, 0.05, 500); cam.position.set(36, Y + 6, 46); cam.lookAt(36, Y + 1, 30); cam.updateMatrixWorld();
  for (let i = 0; i < 100; i++) { e.model.update(1 / 30, { anim: 'idle', pose: 'hold', expr: ['scared', 0.5], hold: e.last.hold }, { worldPos: e.obj.position, dist: 6 }); D.update(1 / 30, cam); }
  game.scene.updateMatrixWorld(true);
  const dev = D.devAt(4, Y, 8), V = new THREE.Vector3(), W2 = new THREE.Vector3();
  out.meshes = [];
  e.model.group.traverse((o) => {
    if (!o.isMesh) return;
    let p = o.parent; while (p && !p.name) p = p.parent;
    const pa = o.geometry.attributes.position, lo = [9, 9, 9], hi = [-9, -9, -9];
    for (let i = 0; i < pa.count; i++) { V.fromBufferAttribute(pa, i).applyMatrix4(o.matrixWorld); D._toLocal(dev, V, W2); const q = [W2.x, W2.y, W2.z]; for (let d = 0; d < 3; d++) { lo[d] = Math.min(lo[d], q[d]); hi[d] = Math.max(hi[d], q[d]); } }
    out.meshes.push({ parent: p ? p.name : '?', name: o.name, n: pa.count, vis: o.visible, mat: Array.isArray(o.material) ? o.material.map((m) => m.type + ':' + m.visible + ':' + m.opacity) : o.material.type + ':' + o.material.visible, lo: lo.map((v) => +v.toFixed(3)), hi: hi.map((v) => +v.toFixed(3)) });
  });
  out.s = e.model.s;
} catch (e) { out.error = String(e.stack || e); }
console.log(JSON.stringify(out));
"""
tmp = tempfile.mkdtemp(prefix="v1img_dbg_")
tp.copy_modules(tmp)
res = tp.node_run(node, tmp, "dbg.mjs", HEAD.replace("/*CLOTHES*/{}", json.dumps(tp.clothes_templates())) + BODY)
shutil.rmtree(tmp, ignore_errors=True)
if res.get("error"): print(res["error"])
for m in res.get("meshes", []): print(m)
print(res.get("s"))
