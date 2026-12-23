import sys,os,cProfile,pstats
T=os.getcwd(); sys.path[:0]=[T,T+"/tests",os.environ["GD"]]
sys.argv=["gate.py","--kind","drover","--tree",T]
import gate as G, test_hollow_controls_fuzz as FZ
from sentient.hollow import panel as P
k=G.load(); W=G.world(pack=G.PACK); C=P.compiled("drover"); conn=FZ.Conn("p"); 
for tab in ("held",):
    FZ.view(W,conn,W.dev,0,tab)
    S=P.struct(C,6,None)
    import inspect
    def run():
        for _ in range(500):
            c=P.Ctx(W.H,W.hive,W.dev,k,C,0,W.H.devices)
            for e in S.index.values():
                if e.tab==tab and callable(getattr(e,'src',None)): e.src(c)
            if tab=='held': P._v_slotmap(c,S.index['slots'])
    pr=cProfile.Profile(); pr.enable(); run(); pr.disable()
    print(tab); pstats.Stats(pr).sort_stats('cumtime').print_stats(60)
