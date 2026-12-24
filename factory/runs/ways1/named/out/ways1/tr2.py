from vp import *
v,wid=int(sys.argv[1]),sys.argv[2]
h=pickle.load(open('%s/%s_harvest_%d.pkl'%(O,sys.argv[3] if len(sys.argv)>3 else 'small',v),'rb')); W.place(h); sp=h.way_space
def cost():
    try: H=[q for q in W._halls(h) if q[0]==wid][0]
    except Exception as x: return 999
    pts=[[round(a,3) for a in p] for p in H[4]]; P=WP.fillet(pts,True)
    w={'id':wid,'m':'rack','loop':True,'pts':pts,'len':P['len'],'rock':[],'k':.9}
    w['rock']=W.bore(sp,w,P); w['hatch']=W.hatches(sp,w,P)
    return len(W.prove(sp,w,P)+W.prove_rock(sp,w,P))
W.TRIAL={}; print(v,wid,h.var.sector,h.form('meander'),cost(),W.TRIAL)
D=30.0*0+[90*k for k in range(4)][0]
base=dict(W.TRIAL)
at=h.form('meander')[int(wid[1])]
for key in [k for k in base]:
    if abs((90*key[0]-at+180)%360-180)>50: continue
    r=[]
    for e in (0.5,1.0):
        for i in range(8,41):
            W.TRIAL.clear(); W.TRIAL.update(base); W.TRIAL[key]=(i/4.,e); r.append((cost(),i/4.,e))
    r.sort(); W.TRIAL.clear(); W.TRIAL.update(base); W.TRIAL[key]=r[0][1:]
    base=dict(W.TRIAL)
    m=r[0][0]; print(key,m,[x[1:] for x in r if x[0]==m],'next',[x for x in r if x[0]>m][:3],flush=True)
