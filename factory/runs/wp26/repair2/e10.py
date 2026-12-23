P='web/js/hollow/chores.js'; s=open(P,encoding='utf-8').read()
def sub(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
sub("QV = 7;","QV = 9;")
sub("  o.over = o.hR[OUT] === 1 ? ease(o.hR[X]) : 0;\n","  o.over = o.hR[OUT] === 1 ? over : 0;\n")
sub("let bits = 0, there = true, any = false, worst = 0,","let bits = 0, there = true, any = false, over = 0, worst = 0,")
sub("    for (let a = 0; a < 4; a++) {\n      const g = a === 1","    if (R) over = hb > xb ? hb : xb;\n    for (let a = 0; a < 4; a++) {\n      const g = a === 1")
sub('''out.tip and out.over (0..1: how far what the hands hold is tipped, how
//       far the right hand is out)''','''out.tip and out.over (0..1: how far what the hands hold is tipped, how
//       far the right hand is on its way: up from hanging, or out)''')
sub('''// the right hand is out over the point: both 0..1)''','''// the right hand is raised or out: both 0..1)''')
open(P,'w',encoding='utf-8').write(s)
P='web/js/person.js'; s=open(P,encoding='utf-8').read()
sub("st = 12 * Math.max(0, dt);","st = 5 * Math.max(0, dt);")
sub("a hand to either side of it; the canister upright in the fist once it is over the port (turned there and back, never at\n  // once).","a hand to either side of it; the canister upright in the fist as it is raised to the port (turned there and back, never at\n  // once).")
open(P,'w',encoding='utf-8').write(s)
