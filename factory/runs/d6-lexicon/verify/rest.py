import sys,os; sys.path[:0]=[os.getcwd(),os.getcwd()+'/tests']
import hollowstand as HS, collections
from sentient.hollow import devices as D, panel as P
H=HS.stand_h(); hive=HS.v1_hive(H); dev=HS.device(H,hive,'lexicon'); w=HS.woman(H,'w1',seed=3,age=30.0); HS.hold_in(H,hive,dev,w,0)
K=D.KINDS['lexicon']; k=K() if isinstance(K,type) else K
print('snap', H.devices.snap(w))
k.do_rest(H,hive,dev,0,None,None,None)
print('snap resting', H.devices.snap(w), 'st', dev['st'])
P.ensure_clues(H,hive,dev); print('clue', dev['st'].get('clue'))
