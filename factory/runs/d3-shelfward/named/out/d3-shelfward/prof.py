import sys
sys.path[:0]=["tests","."]
sys.argv=["x"]
import cProfile,pstats
import test_hollow_controls_fuzz as FZ
from sentient.hollow import devices as DV,panel as P
DV.load_kinds()
W=FZ.Walker("shelfward",7)
P.values(W.H,W.hive,W.dev,0,"held",W.H.devices)
pr=cProfile.Profile();pr.enable()
for _ in range(300):P.values(W.H,W.hive,W.dev,0,"held",W.H.devices)
pr.disable();pstats.Stats(pr).sort_stats("tottime").print_stats(16)
