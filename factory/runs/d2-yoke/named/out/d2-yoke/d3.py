import sys,os
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import kinds as K
b=K.Ctx("yoke",seed=3).bed(mind=False); print("before", "clue" in b.dev["st"]); p=b.panel(None); print("after open", "clue" in b.dev["st"])
