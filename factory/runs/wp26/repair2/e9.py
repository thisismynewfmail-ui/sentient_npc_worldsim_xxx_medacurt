P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub('''q[3])) guess(q, Q0, LO_A, HI_A);
''','''q[3])) guess(q, Q0, LO_A, HI_A);
    else {
      // (no joint turns faster than an arm does: folded close to the shoulder, a small step of the hand can ask for half a turn of it)
      const most = QV * h;
      for (let a = 0; a < 4; a++) { const l = q[a] - most, u1 = q[a] + most; if (l > LO_A[a]) LO_A[a] = l < HI_A[a] ? l : HI_A[a]; if (u1 < HI_A[a]) HI_A[a] = u1 > LO_A[a] ? u1 : LO_A[a]; }
    }
''')
sub("DIP = 0.15, OVER = 0.3;","DIP = 0.15, OVER = 0.3, QV = 9;")
sub("another point; FOLD:","another point; QV: the most a joint of the arm turns (radians a second); FOLD:")
open(P,'w',encoding='utf-8').write(s)
