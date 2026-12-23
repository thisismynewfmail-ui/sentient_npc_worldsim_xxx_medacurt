P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub('''// both hands at the point, w to either side (offset df forward, du up)
function two(f, u, sd, w, df, du) { H.rf = f + df; H.ru = u + du; H.rs = sd + w; H.lf = f + df; H.lu = u + du; H.ls = sd - w; }
''','''// both hands at the point, w to either side of the way to it (df along it, du up): a point aside is worked square to it, no hand past it
function two(f, u, sd, w, df, du) {
  const d = Math.sqrt(f * f + sd * sd), c = d > 0.05 ? f / d : 1, s = d > 0.05 ? sd / d : 0, a = f + df * c, b = sd + df * s;
  H.rf = a - w * s; H.ru = u + du; H.rs = b + w * c; H.lf = a + w * s; H.lu = u + du; H.ls = b - w * c;
}
''')
sub('''  if (H.nL === 2) { const b = BRACED[style] || BRACED.lever; tg[3] = f + b[2]; tg[4] = u + b[1]; tg[5] = sd + b[0]; }
''','''  if (H.nL === 2) {
    const b = BRACED[style] || BRACED.lever, d = Math.sqrt(f * f + sd * sd), c = d > 0.05 ? f / d : 1, s1 = d > 0.05 ? sd / d : 0;
    tg[3] = f + b[2] * c - b[0] * s1; tg[4] = u + b[1]; tg[5] = sd + b[2] * s1 + b[0] * c;                 // (beside it, square to the way to it: never past it)
  }
''')
sub("OFF = 0.06,","OFF = 0.045,")
open(P,'w',encoding='utf-8').write(s)
