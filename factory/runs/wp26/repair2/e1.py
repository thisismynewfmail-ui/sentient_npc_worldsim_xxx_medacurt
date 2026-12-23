P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub('''    if (n2 > 0 && d * d < n2) d = d > 0 ? Math.sqrt(n2) : -Math.sqrt(n2);
''','''    if (n2 > 0 && d * d < n2) d = -HV[5] * Math.sqrt(n2);            // (before the chest, never out past the point beside it)
''')
sub('''// the point as the hand can have it: one nearer the shoulder than the folded arm reaches is worked at its height, at most OFF past it, the
// rest to its side of the shoulder
''','''// the point as the hand can have it: one nearer the shoulder than the folded arm reaches is worked at most OFF past it and DIP over or under
// it (away from the shoulder), the rest to its side of the shoulder
''')
sub('''  const m2 = r * r - b * b;
  if (a2 * a2 > m2) a2 = Math.sqrt(m2);
''','''  // (b2: how high it would have to be)
  let b2 = Math.sqrt(Math.max(0, r * r - a2 * a2 - s * s)) * HV[9];
  b2 = b2 > b + DIP ? b + DIP : b2 < b - DIP ? b - DIP : b2;
  if (b2 * HV[9] < b * HV[9]) b2 = b;
  EP[1] = HV[1] + b2;
  const m2 = Math.max(0, r * r - b2 * b2);
  if (a2 * a2 > m2) a2 = Math.sqrt(m2);
''')
sub("OFF = 0.08, OVER = 0.3;","OFF = 0.06, DIP = 0.15, OVER = 0.3;")
sub("furthest bend counted on; OFF: the furthest past its point a tip is held when the folded arm cannot bring it nearer","furthest bend counted on; OFF, DIP: the furthest past its point, over or under it, a tip is held when the folded arm cannot bring it nearer")
open(P,'w',encoding='utf-8').write(s)
