P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub("const hu = 0.58 * Hh, du = 0.5 * Hh,","const hu = (cap < 9 ? 0.5 : 0.58) * Hh, du = (cap < 9 ? 0.46 : 0.5) * Hh,")
sub("(style === 'lift' ? 0.55 : 0.75) * Hh)","(style === 'lift' ? 0.5 : 0.75) * Hh)")
sub("  o.snap = false; if (!lowNow) o.anew = false;\n","  o.snap = false; if (!lowNow) o.anew = false;\n  if (!on) o.res = '';                                               // (left off: the same chore taken up again begins its cycle anew)\n")
sub("o.hR[OUT] = 0; o.hL[OUT] = 0; o.hR[HIGH] = 0;","o.hR[OUT] = 0; o.hL[OUT] = 0; o.hR[HIGH] = 0; o.res = '';")
open(P,'w',encoding='utf-8').write(s)
