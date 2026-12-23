import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan as S
for size in ("small", "medium", "large"):
    c = time.process_time(); h, sp = S.structure(0, size); a = time.process_time() - c
    c = time.process_time(); h2, pl2, sp2 = S.V.build(0, size); b = time.process_time() - c
    c = time.process_time(); S.graph_of(S.planlike(h, size), sp); d = time.process_time() - c
    c = time.process_time(); S.V.separation(S.planlike(h, size)); e = time.process_time() - c
    print(size, "structure %.2f full %.2f contacts %.2f separation %.2f (CPU s)" % (a, b, d, e))
