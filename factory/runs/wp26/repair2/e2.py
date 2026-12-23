P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub('''  chestOf(c, B);
  HV[8] = S;''','''  // (the shoulder drawn back from a point too near for a long tool stays back until the tool is in from it)
  { const g = o.hR; if (g[OUT] === 1 && g[TL] > 0 && g[X] > 0.02 && (!on || swap || g[IN] === 1)) { if (fin(o.cy)) c.chestY = o.cy; } else o.cy = num(c.chestY); }
  chestOf(c, B);
  HV[8] = S;''')
sub("o.over = 0.5; o.tip = 0;","o.over = 0.5; o.cy = 0.5; o.tip = 0;")
open(P,'w',encoding='utf-8').write(s)
