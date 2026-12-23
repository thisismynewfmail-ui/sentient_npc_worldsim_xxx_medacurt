P='tests/test_hollow_chores.py'; s=open(P,encoding='utf-8').read()
a=s.index("        if (!on && !k._hands) return; "); b=s.index("\n",a)+1; s=s[:a]+s[b:]
open(P,'w',encoding='utf-8').write(s)
P='web/js/person.js'; s=open(P,encoding='utf-8').read()
a='''    j.hips.position.y = lerp(c.hipsY, px(this.dims.H * 0.09), c.lie);
'''
assert s.count(a)==1
s=s.replace(a,'''    // (no idle fidget - a scratch, a stretch of the arms - for a while after a chore: it stands beside a captive still)
    if (choreOn || this._hands) this.fidgetT = Math.max(this.fidgetT || 0, 6);
'''+a)
open(P,'w',encoding='utf-8').write(s)
w=s
s=open('tests/test_hollow_chores.py').read()
i=s.index("G('way', () => {"); j=s.index("// ================================================================== L. a named point"); w=s[i:j]
w=w.replace("for (const [pn, p] of PL)","for (const [pn, p] of [])").replace("let best = 9, deep = -9, past = -9;","let best = 9, deep = -9, past = -9; const log=[];",1)
w=w.replace("(k, r, l) => { for (const x of [r, l]) {","(k, r, l, i) => { const pp=(x)=>(x.x - ux) * d.x + (x.z - uz) * d.z - L; log.push([i,k.toolKey,'past',pp(r).toFixed(3),pp(l).toFixed(3),'inR',(0.65-Math.hypot(r.x,r.z)).toFixed(3),'R',r.toArray().map(x=>x.toFixed(2)).join(' '),'L',l.toArray().map(x=>x.toFixed(2)).join(' '),'X',k._co.hR[2].toFixed(2),k._co.hL[2].toFixed(2),'U',k._co.hR[0].toFixed(2),'k',k._co.k.toFixed(2),'q',k.cur.shRX.toFixed(2),k.cur.shRY.toFixed(2),k.cur.shRZ.toFixed(2),k.cur.elR.toFixed(2),'cy',k.cur.chestY.toFixed(2),k._co.turn,[...k._co.tg].map(x=>x.toFixed(2)).join(' ')].join(' ')); for (const x of [r, l]) {",1)
w=w.replace("if (past > 0.1) G2.past","if (past>0.1||deep>0.1) { console.log('==',id.join('|'),past.toFixed(3),deep.toFixed(3)); log.forEach((x,n)=>{ const y=x.split(' '); if (+y[3]>0.07||+y[4]>0.07||+y[6]>0.07) if(n%2==0) console.log(x); }); }\n if (past > 0.1) G2.past")
w=w.replace("R.close = {","return R; R.close = {")
open('/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp26/repair2/glass2.js','w').write(w)
