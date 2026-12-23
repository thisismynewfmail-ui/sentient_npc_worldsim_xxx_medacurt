import sys, os
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import dev_mindseye as M, captive_mind as CM
# is craft ever in her context?
seen={}
o=M.Mindseye.scores
def spy(self,c,d,cm,now): seen.update({k:(k in c) for k in("craft","head","strain")}); return o(self,c,d,cm,now)
M.Mindseye.scores=spy
b=K.Ctx("mindseye",5).bed(); w=b.put("rested"); w.n.skills["crafting"]=1.0; b.run(30); print("in the mind's context:",seen)
