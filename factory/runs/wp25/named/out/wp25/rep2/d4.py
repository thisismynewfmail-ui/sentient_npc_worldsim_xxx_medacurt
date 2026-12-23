def patch(s):
    a = "const k = near.length - shows(near, m4, T); G.points += near.length;"
    s = s.replace(a, a + """
          if (Math.abs(s - 16.2) < 0.1 || Math.abs(s - 22.05) < 0.1 || Math.abs(s-34.65)<.1 || Math.abs(s-41.4)<.1) for (const e of c.grips) { const g = e.G; for (let q = 0; q < g.n; q++) { const X = g.base[q*3], Y = g.base[q*3+1], Z = g.base[q*3+2]; const P0=[[2001.22,57.64,2996.87],[2003.90,63.69,2997.05],[2013.35,66.14,2998.30],[2018.57,65.26,2996.15]].some(([a,b,cc])=>Math.hypot(a-X,b-Y,cc-Z)<.012); if (P0) { const o=(g.at+q)*3, w=e.w, z=q*7, m=w[z]; let j=0; while(j<c.rows.n-2&&c.rows.a[(j+1)*14]<=m) j++; v.set(g.pos.array[o],g.pos.array[o+1],g.pos.array[o+2]).applyMatrix4(m4);
             (r.pt = r.pt || []).push({s: +s.toFixed(2), m: +m.toFixed(2), wt: +w[z+4].toFixed(3), l0: +w[z+6].toFixed(3), wallMin: +(c.rows.a[j*14+10]/0.82).toFixed(3), rib: +c.rows.a[j*14+12].toFixed(3), moved: +Math.hypot(g.pos.array[o]-X,g.pos.array[o+1]-Y,g.pos.array[o+2]-Z).toFixed(3), carR: +Math.hypot(v.x,v.y).toFixed(3), carZ: +v.z.toFixed(2), hid: !shows([[v.x,v.y,v.z]],m4,T), dd: +(C2._swD[j-C2._ri[0]]||0).toFixed(3), rr: +(C2._swR[j-C2._ri[0]]||0).toFixed(3) }); } } }
""")
    return s
