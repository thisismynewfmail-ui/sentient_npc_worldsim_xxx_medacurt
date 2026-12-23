from vp import *
s,_,d=sys.argv[1].partition(':')
for v in range(1,16):
    h=pickle.load(open('%s/%s_%s_%d.pkl'%(O,s,d or 'harvest',v),'rb'))
    W.place(h); H=W._halls
    res=[]
    for T in (None,3,3.5,4,4.5,5,5.5,6,6.4,7,7.5,8,8.5,9,10):
        W.TRIAL=T
        for wid in ('d2.ring','d3.ring'):
            W._halls=lambda h:[e for e in H(h) if e[0]==wid]
            W.place(h); w=h.ways[0]; f=W.prove(h.way_space,w)+W.prove_rock(h.way_space,w)
            res.append((T,wid,len(f)))
    W._halls=H; W.TRIAL=None
    print(s,d,v,h.var.forms.get('meander'),h.var.sector,{wid:[(T,n) for T,q,n in res if q==wid] for wid in ('d2.ring','d3.ring')} ,flush=True)
