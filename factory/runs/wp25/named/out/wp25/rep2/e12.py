p='tests/test_hollow_decks.py'
t=open(p,encoding='utf-8').read()
def sub(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
sub("for (const [k, v] of now) if (prev.has(k)) big = Math.max(big, Math.abs(v - prev.get(k)));",
"""// (a ring's change, less what the swell's own slope passing by makes of it: at most 1.2 m a metre the car has gone)
      const c = C2.caps[0]; if (c) CD.capPos(c, C2.time, p2);
      const went = c && f && f !== 390 ? p2.distanceTo(p3) : 0; p3.copy(p2);
      for (const [k, v] of now) if (prev.has(k)) { const d = Math.abs(v - prev.get(k)); big = Math.max(big, d); jump = Math.max(jump, d - 1.2 * went); }""")
sub("p1 = new THREE.Vector3();\n    let prev = rings(), had = false, big = 0,","p1 = new THREE.Vector3(), p2 = new THREE.Vector3(), p3 = new THREE.Vector3();\n    let prev = rings(), had = false, big = 0, jump = 0,")
sub("r.time = { grow: +big.toFixed(3),","r.time = { grow: +big.toFixed(3), jump: +jump.toFixed(3),")
sub('check(tm["grow"] <= 0.12 and tm["open"] <= 0.12 and','check(tm["jump"] <= 0.03 and tm["grow"] <= 0.15 and tm["open"] <= 0.12 and')
sub('frame by frame no ring of it jumps, nor what grips the tube, and the car never snaps round a bend (at most %s m, %s m, %s degrees, %s m a frame)" % (tm["grow"], ','frame by frame no ring of it jumps - its size changes only as the swell\'s slope goes by - nor what grips the tube, and the car never snaps round a bend (at most %s m, %s m more than the slope makes, %s m, %s degrees, %s m a frame)" % (tm["grow"], tm["jump"], ')
open(p,'w',encoding='utf-8').write(t)
