import re
s=open('tools/hollow_devices_gallery.mjs').read()
a=s.index("    // 1-3 occupied: day, night, another side at night")
extra='''
    { const base = JSON.parse(JSON.stringify(M.demo.st)), put=(st,pw,cfg,n)=>{ const p={ st: Object.assign({}, base, st||{}), pw: pw===undefined?0.85:pw }; if (cfg) p.cfg=cfg; setTile(ao,p); step(n||300); };
      const C = midOf(so, up);
      setLight(false); step(240);
      add(shot(C, 9.5, 0.55, 0.2, 20), 'running day');
      add(shot([C[0],so.y+4.3,C[2]], 3.2, 0.5, 0.1, 5), 'crown');
      add(shot([C[0],so.y+0.7,C[2]], 4.6, 0.25, 0.7, 5), 'disc from above');
      for (let i=0;i<6;i++){ const a=-0.0+i*Math.PI/3; const p=[so.x+0.5+2.6*Math.cos(a), so.y+1.45, so.z+0.5+2.6*Math.sin(a)]; 
        const face=[so.x+0.5+4.9*Math.cos(a+0.33), so.y+1.95, so.z+0.5+4.9*Math.sin(a+0.33)];
        cam.position.set(...face); cam.lookAt(...p); cam.updateMatrixWorld(); step(5); renderer.render(scene,cam); add(grab(), 'station '+i+' front');
        cam.position.set(so.x+0.5+2.6*Math.cos(a)-2.2*Math.sin(a), so.y+1.6, so.z+0.5+2.6*Math.sin(a)+2.2*Math.cos(a)); cam.lookAt(...p); cam.updateMatrixWorld(); step(5); renderer.render(scene,cam); add(grab(), 'station '+i+' side'); }
      setLight(true); put({},0.85); add(shot(C, 9.5, 0.55, 0.2, 5), 'night');
      put({},0); add(shot(C, 9.5, 0.55, 0.2, 5), 'night pw 0');
      put({on:false,act:0}); add(shot(C, 9.5, 0.55, 0.2, 5), 'night on false');
      put({jam:1,act:0}); add(shot(C, 9.5, 0.55, 0.2, 5), 'night jam');
      put({lock:1,act:0}); add(shot(C, 9.5, 0.55, 0.2, 5), 'night lock');
      const pw=[so.x+0.5+0.74, so.y+0.75, so.z+0.5-0.51]; 
      const cl=(l)=>{ cam.position.set(so.x+0.5+3.3, so.y+2.4, so.z+0.5-2.3); cam.lookAt(...pw); cam.updateMatrixWorld(); step(3); renderer.render(scene,cam); add(grab(), l); };
      cl('lock at the pawl, night'); put({jam:1,act:0}); cl('jam at the pawl, night'); put({mute:1}); cl('mute');
      put({},0.85,{pane:'#7fe0d0',arms:0}); add(shot(C, 9.5, 0.55, 0.2, 5), 'cfg arms 0 pane default');
      put({},0.85,{pane:'#ff2020',arms:1}); add(shot(C, 9.5, 0.55, 0.2, 5), 'cfg arms 1 pane red');
      return { png: sheet(cells, 3), info, cols: 3, rows: Math.ceil(cells.length / 3), cw: W, ch: Hh, labels: cells.map((c) => c.label) }; }
'''
s=s[:a]+extra+s[a:]
s=s.replace("for (const v of ['full', 'failing', 'empty', 'seq', 'lock', 'hold'])","for (const v of ['held2','machine', 'machine2', 'hive', 'tamper', 'looks', 'compact'])")
s=s.replace("      if (variant === 'seq') {","""      const tb = String(variant).replace('2','');
      if (['held','machine','hive','tamper','looks'].includes(tb)) { P.setTab(tb); await frames(10); if (variant !== tb) for (const e of P.el.querySelectorAll('*')) if (e.scrollHeight > e.clientHeight + 40 && getComputedStyle(e).overflowY !== 'visible') e.scrollTop = 560; }
      else if (variant === 'seq') {""",1)
s=s.replace("'./","'./").replace("info.near = Object","info.near = Object")
open('tools/zz_gallery.mjs','w').write(s)
