def patch(s):
    a = "for (const e of R) { o.ends++; const d = standsOut(e, true); if (d > 0.02) o.out++;"
    assert a in s
    s = s.replace(a, "for (const e of R) { o.ends++; const d = standsOut(e, true); if (d > 0.02 || d !== d) { o.out++; (o.outs = o.outs || {}); const k = s.toFixed(1); (o.outs[k] = o.outs[k] || []).push(e.map((v) => +v.toFixed(2)).join() + ' ' + d.toFixed(2)); if (o.outs[k].length > 3) o.outs[k].length = 3; }")
    return s
