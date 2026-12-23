import sys, re
root, V = sys.argv[1], sys.argv[2]
s = open(root + "/tools/v_shots.mjs").read()
a = s.index("    // sheet 1: parts, day"); b = s.index("    return res;\n  };\n", a)
new = r'''
    setLight(false); step(60);
    // the tendon wraps of the crown: CROWN ribs 1 and 4 (angles as the module makes them)
    from([2.9, 7.2, -1.6], [1.4, 6.2, -1.0], 35); step(20); add('crown side +x -z, day');
    from([-2.9, 7.2, 0.8], [-1.4, 6.2, 0.2], 35); step(20); add('crown side -x +z, day');
    from([2.9, 6.9, 1.2], [1.4, 6.2, 0.2], 35); step(20); add('crown side +x +z, day');
    from([-2.9, 6.9, -2.0], [-1.4, 6.2, -1.0], 35); step(20); add('crown side -x -z, day');
    from([0.2, 1.75, -0.2 + 1.2], [0, 1.1, 0.2], 60); step(20); add('bulb top, day');
    from([0.9, 1.3, -2.2], [0, 0.7, -0.84], 40); step(20); add('spine root, day');
    flush('w1_joins', 3);
    // the wedge from all round the hub
    setTile(ao, { st: Object.assign({}, st0, { on: false, wedge: 1 }) }); step(120);
    const W = v().M[21].elements; res.wedge = [W[12], W[13], W[14]];
    for (const [dx, dz] of [[1, 0], [0, 1], [-1, 0], [0, -1]]) { from([W[12] + dx * 1.1, W[13] + 0.35, W[14] + dz * 1.1], [W[12], W[13], W[14]], 45); step(2); add('wedge, 1.1 m, from ' + dx + ',' + dz); }
    from([2.9, 4.6, 2.9], [0, 5.3, -0.5], 45); step(20); add('wedged, from the balcony');
    setTile(ao, { st: st0 }); step(120); add('not wedged, from the balcony');
    flush('w2_wedge', 3);
    // the hand
    const H0 = v().M[20].elements;
    from([H0[12] + 0.9, H0[13] + 0.2, H0[14] + 0.6], [H0[12], H0[13], H0[14]], 40); step(1); add('hand at rest, 1 m');
    from([H0[12] - 0.5, H0[13] + 0.2, H0[14] - 0.9], [H0[12], H0[13], H0[14]], 40); step(1); add('hand at rest, other side');
    from([2.4, 3.2, 3.4], [0, 3.2, -0.5], 50); step(10); add('tubes, 4 m, day');
    flush('w3_hand', 3);
    // the far tier seen close (a lens of 6 degrees from 60 m)
    from([42, 6, 42], [0, 3.9, -0.5], 7); step(60); add('far tier, day'); from([42, 6, 42], [0, 1.4, 0], 3); step(5); add('far tier, drum'); from([42, 6, 42], [0, 5.9, -0.5], 3.4); step(5); add('far tier, ring');
    flush('w4_far', 3);
    // how near the hammer comes to each tube, at 60 frames a second
    from([3.4, 5.0, 4.0], [0, 4.7, -0.5], 50); step(60);
    const tg = v().grp.children.find((o) => o.isMesh && o.geometry && o.geometry.attributes.aK && o.geometry.attributes.position.count > 1500 && v().M && o.material);
    const P0 = D.S.g.carBone.attributes.position, K0 = D.S.g.carBone.attributes.aK, V3 = new THREE.Vector3(), gaps = {};
    const vs = {}; for (let i = 0; i < P0.count; i++) { const k = Math.round(K0.getX(i)); (vs[k] = vs[k] || []).push(i); }
    const gapOf = (tb) => { const A = vs[20].map((i) => new THREE.Vector3().fromBufferAttribute(P0, i).applyMatrix4(v().M[20])), M = v().M[tb];
      const q = new THREE.Quaternion(), inv = M.clone().invert(); let best = 9;
      // the tube's own surface: its triangles
      const ix = D.S.g.carBone.index, tri = new THREE.Triangle(), c = new THREE.Vector3();
      const pts = A.map((p) => p.clone().applyMatrix4(inv)).filter((p) => true);
      for (let t = 0; t < ix.count; t += 3) { if (Math.round(K0.getX(ix.getX(t))) !== tb) continue; tri.a.fromBufferAttribute(P0, ix.getX(t)); tri.b.fromBufferAttribute(P0, ix.getX(t + 1)); tri.c.fromBufferAttribute(P0, ix.getX(t + 2));
        if (Math.max(tri.a.y, tri.b.y, tri.c.y) < 4.2) continue; for (const p of pts) { tri.closestPointToPoint(p, c); { const dd = c.distanceTo(p); if (dd < best) best = dd; } } }
      return best; };
    for (const sq of [[0, 4, 8, 12], [2, 6, 10, 14], [1, 5, 9, 13], [3, 7, 11, 15]]) { peal(sq); let k0 = 0;
      for (let i = 0; i < 150; i++) { const near = v().k < v().n ? sq[v().k] : sq[v().n - 1], before = v().k; if (v().s.clock > before * 0.45 + 0.14 - 0.12 || before !== k0) { const g = gapOf(near); if (gaps[near] === undefined || g < gaps[near]) gaps[near] = +g.toFixed(4); } step(1, 1 / 60); if (v().k > before) { const g = gapOf(sq[before]); gaps['at' + sq[before]] = +g.toFixed(4); gaps[sq[before]] = Math.min(gaps[sq[before]] === undefined ? 9 : gaps[sq[before]], +g.toFixed(4)); } } step(120); }
    res.gaps = gaps;
    // a wedge driven in the middle of a peal; the count of triangles with every tube bound
    peal([0, 5, 10, 15, 3, 8, 1, 2]); step(20); const k1 = v().k; setTile(ao, { st: Object.assign({}, st0, { on: false, wedge: 1 }) }); step(60); res.midwedge = [k1, v().k, v().n]; 
    setTile(ao, { st: Object.assign({}, st0, { muf: 65535 }) }); step(60); look(midOf(so, 3.75), 9.8, 2.75, 0.02); step(20); res.muffled = Object.assign({}, D._drawStats(d()), { gpu: alone(d()) });
    setTile(ao, { st: st0 }); step(60); res.plain = Object.assign({}, D._drawStats(d()), { gpu: alone(d()) });
    // the drum's creep while its spindle is caught: the same tile as at rest (no key says it)
    const a0 = v().s.drum; step(90); res.creep = v().s.drum - a0;
'''
s = s[:a] + new + s[b:]
open(root + "/tools/v_shots2.mjs", "w").write(s)
