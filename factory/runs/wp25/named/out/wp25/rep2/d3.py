def patch(s):
    a = "const k = near.length - shows(near, m4, T); G.points += near.length;"
    assert a in s
    s = s.replace(a, a + """
          if (k) { for (const [a, i, x, y, z] of grips) { v.set(a[i], a[i + 1], a[i + 2]).applyMatrix4(m4); if (Math.abs(v.z) < 1 && Math.hypot(v.x, v.y) < 1.9 && !shows([[v.x, v.y, v.z]], m4, T)) {
             let own = null; for (const g of net.grips) if (g.pos.array === a && i / 3 >= g.at && i / 3 < g.at + g.n) own = g;
             const kk = [x, y, z].map((q) => q.toFixed(2)).join(); (r.cov = r.cov || {}); const q = r.cov[kk] = r.cov[kk] || { n: 0, own: own ? own.run + ':' + own.n + ' r' + own.r.toFixed(2) + ' at ' + own.mid.toArray().map((q) => q.toFixed(1)).join() : null, off: +standsOut([x, y, z]).toFixed(3), l: +nearest(spine, [x, y, z])[0].toFixed(3), s: [] }; q.n++; q.s.push(+s.toFixed(1)); } } }
""")
    return s
