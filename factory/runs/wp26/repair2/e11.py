P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub('''    solve(q, Q0, LO_A, HI_A, snap ? 16 : h > 0.05 ? 10 : 6);
''','''    for (let a = 0; a < 4; a++) QP[a] = q[a];
    solve(q, Q0, LO_A, HI_A, snap ? 16 : h > 0.05 ? 10 : 6);
    if (!snap && SA[5] * S > STUCK) {
      // (folded into a corner of its limits, the arm can be left there by small steps: solved afresh, and turned that way if it is much the better)
      const was = SA[5], lo = R ? LO_R : LO_L, hi = R ? HI_R : HI_L, most = QV * h;
      guess(QF, Q0, lo, hi);
      solve(QF, Q0, lo, hi, 10);
      if (SA[5] < 0.5 * was) for (let a = 0; a < 4; a++) { const d = QF[a] - QP[a]; q[a] = QP[a] + (d > most ? most : d < -most ? -most : d); }
    }
''')
sub("WE = new Float64Array(3), QR = new Float64Array(4),","WE = new Float64Array(3), QR = new Float64Array(4), QP = new Float64Array(4), QF = new Float64Array(4),")
sub("OVER = 0.3, QV = 9;","OVER = 0.3, QV = 9, STUCK = 0.05;")
sub("turns (radians a second); FOLD:","turns (radians a second); STUCK: an arm left this far from its hand's place is solved afresh; FOLD:")
open(P,'w',encoding='utf-8').write(s)
