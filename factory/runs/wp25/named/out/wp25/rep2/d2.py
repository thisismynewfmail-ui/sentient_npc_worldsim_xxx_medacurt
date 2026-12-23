def patch(s):
    # after the rides: W along each trip (instrumented), rows near it
    a = "  // the same goods trip in time, 60 frames"
    assert a in s
    s = s.replace(a, r"""
  { r.W = {};
    for (const [nm, f, t] of [['goods', 3, 1], ['hub', 5, 6], ['coil', 7, 4]]) {
      C2.caps.length = 0; h2.onFx({ kind: 'hollow_capsule', id: 'sw', from: st[f], to: st[t], dur: 10, cargo: 'goods' });
      const c = C2.caps[0], L = [];
      for (let s = 0; s <= c.path.len; s += 0.15) { c.t0 = C2.time - inv(s / c.path.len) * c.dur; c.amp = 1; tick(0); L.push(+C2._W.toFixed(3)); }
      r.W[nm] = L.map((v, i) => (i % 20 ? '' : '|' + (i * 0.15).toFixed(0) + ':') + v).join(' ');
    } }
""" + a)
    return s
