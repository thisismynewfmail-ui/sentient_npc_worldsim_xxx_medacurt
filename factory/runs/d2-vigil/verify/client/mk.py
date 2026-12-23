import sys,re
src=open('tools/hollow_devices_gallery.mjs').read()
anchor="    // 1-3 occupied: day, night, another side at night\n"
assert src.count(anchor)==1
inj=r'''
    {
      const P0 = people.find((e) => e.raw && e.raw.at[0] === so.x && e.raw.at[2] === so.z), base = JSON.parse(JSON.stringify(M.demo.st));
      const LK = { slim: { outfit: { inner_top: { k: 'clothes:blouse', col: '#7a4a90' }, outer_bottom: { k: 'clothes:work_trousers', col: '#2c3550' } } }, broad: { outfit: { inner_top: { k: 'clothes:blouse', col: '#7a4a90' }, outer_bottom: { k: 'clothes:trousers', col: '#2c3550' } }, fat: 0.6, form: 'classic', face: { hips: 1.8, bust: 1.5, waist: 0 }, hairstyle: { style: 'long_straight' } },
        skirt: { outfit: { outer_bottom: { k: 'clothes:long_skirt', col: '#5a3a48' }, inner_top: { k: 'clothes:blouse', col: '#d8d0c0' } }, hairstyle: { style: 'twin_tails' } },
        dress: { outfit: { outer_top: { k: 'clothes:work_dress', col: '#4a5a3a' } }, hairstyle: { style: 'high_ponytail' } } };
      const who = (h, l) => { P0.obj.clear(); const a = Object.assign({ sex: 'f', age: 28, h, w: 60, fat: 0.2, skin: '#e2b896', eye: '#5a7a40', hair: '#5a3a22', hairstyle: { style: 'braid' }, face: {}, outfit: { inner_top: { k: 'clothes:blouse', col: '#7a4a90' }, outer_bottom: { k: 'clothes:work_trousers', col: '#2c3550' } }, seed: 909, form: 'slim' }, LK[l]); P0.model = new PM.HumanModel(a); P0.obj.add(P0.model.group); };
      const orig = P0.model, SC = __SC__;
      for (const c of SC) {
        if (c.who) who(c.who[0], c.who[1]);
        Object.assign(P0.raw, { m: 'watch', sg: 0, sa: 0.15 }, c.h || {});
        P0.last.expr = c.expr || ['neutral', 0.3];
        setTile(ao, Object.assign({ st: Object.assign({}, base, c.st || {}), pw: 0.85, cfg: { glow: '#5dff8a' } }, c.tile || {}, c.empty ? { occ: [null], lk: [null] } : { occ: [P0.id] }));
        if (c.empty) hideAll(true);
        setLight(!!c.night);
        const cam = c.cam || [up, dist, az, el];
        if (c.fx) { step(20); hub.onFx({ t: 'fx', kind: 'hollow_seen', pos: [so.x + .5, so.y + 2.2, so.z + .5] }); }
        add((c.st && c.st.clue ? (step(60), (function(){let b=0; for(let i=0;i<72;i++){step(1); const q=devAt(ao).vis.s.clue; if(q>0.485){break;} }})()) : 0, shot)([so.x + .5 + (cam[4] || 0), so.y + cam[0], so.z + .5 + (cam[5] || 0)], cam[1], cam[2], cam[3], c.st && c.st.clue ? 0 : (c.n || 90)), c.l);
        if (c.empty) hideAll(false);
      }
      return { info, png: sheet(cells, 4) };
    }
'''
sc=open(sys.argv[1]).read()
src=src.replace(anchor,inj.replace('__SC__',sc)+anchor)
open('tools/zz_v.mjs','w').write(src)
