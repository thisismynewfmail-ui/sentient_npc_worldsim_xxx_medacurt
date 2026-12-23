# makes shots.mjs: the devices gallery with camera shots of my own, in the model's frame, with the real hall's g
import os
W="/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d1-lung"; R=os.path.dirname(os.path.abspath(__file__))
s=open(W+"/tools/hollow_devices_gallery.mjs").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r("const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');","const ROOT = '%s';\nconst SH = JSON.parse(fs.readFileSync(process.env.SHOTS, 'utf8'));"%W)
r("  const anchorMesh = (kind, x, y, z) => {","  const anchorMesh = (kind, x, y, z) => {\n    if (kind === 'lung') return;")
r("    podium(x, z);\n    if (hangs","    podium(x, z, 13);\n    if (hangs")
r("async function pageSetup({ data, opt }) {","async function pageSetup({ data, opt }) {\n  const SH = opt.SH;")
r("chores: fs.existsSync(","SH, chores: fs.existsSync(")
r("    put(x, y, z, 'hdev_' + kind, 0, t);\n    anchorMesh(kind, x, y, z);\n    return { x, y, z, tile: t };","    Object.assign(t, SH.tile || {});\n    put(x, y, z, 'hdev_' + kind, 0, t);\n    return { x, y, z, tile: t };")
r("  G.summary = () =>","""  G.shots = async (kind) => {
    const so = sites[kind].occ, se = sites[kind].emp, cells = [];
    for (const q of SH.shots) {
      const s = q.empty ? se : so, p = [s.x, s.y, s.z], dev = devAt(p);
      if (q.tile) setTile(p, q.tile);
      if (q.st) setTile(p, { st: Object.assign({}, dev.st, q.st) });
      if (q.cfg) setTile(p, { cfg: Object.assign({}, dev.cfg, q.cfg) });
      if (q.light !== undefined) setLight(!!q.light);
      if (q.modes) people.forEach((e) => { if (e.raw && e.raw.at[0] === s.x && e.raw.at[2] === s.z) { const m = q.modes[e.raw.s]; if (m) e.raw.m = m; } });
      hideAll(!!q.nobody);
      const E = D._toWorld(dev, new THREE.Vector3(...q.eye)), A = D._toWorld(dev, new THREE.Vector3(...q.at));
      cam.fov = q.fov || 45; cam.updateProjectionMatrix();
      cam.position.copy(E); cam.lookAt(A); cam.updateMatrixWorld();
      step(q.n || 25);
      // breath to a wanted phase
      if (q.ph !== undefined && dev.vis && dev.vis.s) { for (let i = 0; i < 900 && Math.abs(dev.vis.s.b - q.ph) > 0.03; i++) step(1); }
      if (q.at_ph !== undefined && dev.vis && dev.vis.s) { for (let i = 0; i < 900 && Math.abs(dev.vis.s.ph - q.at_ph) > 0.02; i++) step(1); }
      renderer.render(scene, cam);
      const a = q.count ? alone(dev) : null;
      cells.push({ c: grab(), label: (q.label || '') + (a ? ' draws ' + a.draws + ' tris ' + a.tris : '') + (D._errs.size ? ' ERR' : ''), bad: D._errs.size > 0 });
      hideAll(false);
    }
    return { png: sheet(cells, SH.cols || 3), errs: [...D._errs.entries()].map((x) => String(x[0]) + ' ' + String(x[1] && x[1].stack || x[1])) };
  };
  G.summary = () =>""")
i=s.index("  for (const k of setup.kinds) {\n    if (wantSheet('device')) {")
s=s[:i]+"""  const rs = await page.evaluate(() => window.__G.shots('lung'));
  write(process.env.NAME || 'shots.png', rs.png);
  const sm = await page.evaluate(() => window.__G.summary());
  console.log(JSON.stringify({ errs: rs.errs, shader: sm.shaderErrors, page: errors.slice(0, 6), s: (Date.now() - t0) / 1000 }));
  await browser.close(); srv.close(); process.exit(0);
"""+s[i:]
open(R+"/shots.mjs","w").write(s)
