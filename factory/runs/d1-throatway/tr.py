import sys; X='/tmp/claude-0/s/700943689241/scratchpad/factory/out/d1-throatway/tree'
sys.path[:0]=[X,X+'/tests']
import kinds, kinds.throatway as K
c=kinds.Ctx('throatway',2)
for w in ('angry','rested','calm'):
    n=K.Net(c); h=n.bed.put(w); n.order(h); out=[]
    for i in range(45):
        n.bed.run(1.0); out.append((n.ph(h),h.mode,h.m))
    p=None
    for i,x in enumerate(out):
        if x!=p: print(i,x,end=' ')
        p=x
    print(); print([t for t in h.said]); print(h.events, h.n.ahold_rt)
