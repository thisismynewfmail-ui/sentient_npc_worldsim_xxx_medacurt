import sys,os,time
T=os.getcwd(); sys.path[:0]=[T,T+"/tests",os.environ["GD"]]
sys.argv=["gate.py","--kind","drover","--tree",T]
import gate as G, test_hollow_controls_fuzz as FZ
from sentient.hollow import panel as P
k=G.load(); W=G.world(pack=G.PACK); C=P.compiled("drover"); conn=FZ.Conn("p"); FZ.view(W,conn,W.dev,0,"held")
S=P.struct(C,6,None)
def t(f,n=1500):
    b=9
    for _ in range(4):
        a=time.process_time()
        for _ in range(n): f()
        b=min(b,(time.process_time()-a)/n)
    return b*1e3
mk=lambda: P.Ctx(W.H,W.hive,W.dev,k,C,0,W.H.devices)
print("ctx",t(mk))
print("vals0",t(lambda:k.vals(W.H,W.hive,W.dev,0,None,None)))
print("slotmap",t(lambda:P._v_slotmap(mk(),S.index['slots'])))
for i,e in S.index.items():
    if e.tab=="held" and callable(getattr(e,'src',None)): print(i, round(t(lambda:e.src(mk()),600)-0,4))
e=S.index['slots']; src=e.src; print(src.keys())
def ctxs():
    c=mk(); return [c if i==0 else c.at(i) for i in range(6)]
cs=ctxs
print("6 ctx",t(ctxs)); print("6 fail",t(lambda:[P._failing(x) for x in ctxs()]))
print("6 toll",t(lambda:[x.tollx() for x in ctxs()]))
print("6 load",t(lambda:[P.PM.load(C.toll_kind,x.tollx()) for x in ctxs()]))
print("6 src",t(lambda:[[fn(x) for fn in src.values()] for x in ctxs()]))
