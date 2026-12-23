import sys,os; sys.path.insert(0,os.getcwd())
from sentient.hollow import devices as D
D.load_kinds(); K=D.KINDS["yoke"]; from sentient.world import blocks as B
print("N,E,S,W",B.N,B.E,B.S,B.W)
a={"a":[0,0,0],"f":B.N,"kind":"yoke"}; b=dict(a,sc=[[-6,0,0,B.E],[6,0,0,B.W]])
for s in (0,1): print(K.body_at(a,s),K.body_at(b,s))
