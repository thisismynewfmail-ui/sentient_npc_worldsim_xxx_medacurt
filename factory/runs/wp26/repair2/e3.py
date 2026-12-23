P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub('''      cy -= 0.1;
    }
  }
''','''      cy -= 0.1;
    }
    // (turned so, the other shoulder is the nearer one: its hand hangs, it would have to go past the point)
    o.turn = cy < (o.turn ? -0.25 : -0.4);
    if (o.turn) H.nL = 0;
  } else o.turn = false;
''')
sub("o.regrip = false; o.high = false; o.tip = 0.5;","o.regrip = false; o.high = false; o.turn = false; o.tip = 0.5;")
sub('''  EP[0] = HV[0] + a2; EP[2] = HV[2] + (s < 0 ? -s2 : s2);
''','''  EP[0] = HV[0] + a2;
  // (to the side it is on; a long tool's away from the way out to the point - never past it)
  EP[2] = HV[2] + (HV[6] > 0 && s * s < s2 * s2 ? (st[PT + 2] > 0 ? -s2 : s2) : s < 0 ? -s2 : s2);
''')
open(P,'w',encoding='utf-8').write(s)
