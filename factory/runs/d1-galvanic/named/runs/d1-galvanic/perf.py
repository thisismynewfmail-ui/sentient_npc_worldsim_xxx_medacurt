import sys; sys.path[:0]=[sys.argv[1], sys.argv[1]+"/tests"]
import test_hollow_controls_fuzz as FZ, cProfile, pstats, time
from sentient.hollow import panel as P
W=FZ.Walker("galvanic",5,witness=False)
for tab in ("held","machine"):
    P.values(W.H,W.hive,W.dev,0,tab,W.H.devices)
    b=min((lambda t:([P.values(W.H,W.hive,W.dev,0,tab,W.H.devices) for _ in range(50)],time.process_time()-t)[1])(time.process_time())/50*1e3 for _ in range(6)); print(tab,round(b,3))
pr=cProfile.Profile(); pr.enable()
for _ in range(200): P.values(W.H,W.hive,W.dev,0,"machine",W.H.devices)
pr.disable(); pstats.Stats(pr).sort_stats("tottime").print_stats(16)
