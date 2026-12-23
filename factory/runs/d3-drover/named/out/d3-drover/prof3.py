import sys,os,cProfile,pstats
T=os.getcwd(); sys.path[:0]=[T,T+"/tests",os.environ["GD"]]
sys.argv=["gate.py","--kind","drover","--tree",T]
import gate as G, test_hollow_controls_fuzz as FZ
from sentient.hollow import panel as P
k=G.load(); W=G.world(pack=G.PACK); conn=FZ.Conn("p"); FZ.view(W,conn,W.dev,0,"held")
import inspect
print([n for n in dir(P) if "val" in n.lower()][:20])
pr=cProfile.Profile(); pr.enable()
for _ in range(1000): P.values(W.H,W.hive,W.dev,0,"held",W.H.devices)
pr.disable(); pstats.Stats(pr).strip_dirs().sort_stats('tottime').print_stats(26)
