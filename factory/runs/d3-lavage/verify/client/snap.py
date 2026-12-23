import sys,math; sys.dont_write_bytecode=True; sys.path[:0]=['.','tests']
from types import SimpleNamespace as NS
from sentient.hollow import devices as DV; DV.load_kinds()
from sentient.hollow.dev_lavage import Lavage
k=Lavage()
for p in (-2,1,3,5,9,12,13,15,17,18.9,20.2):
    dev={"path":[0]*20,"slots":4,"occ":["a",None,None,None],"proc":{"d":p+3,"v":0.5,"w":[{"id":"a","o":3.0,"out":None if p<20.2 else 1},None,None,None]}}
    a=k.arch_at(dev,p); sn=k.snap(None,dev,0,None,{})
    print("p %5.1f arch %2d (vapour 1-5, warm 6-8, -1 past)  server snap %s  -> pose sleeve k=min(1,1.6u)=%.2f"%(p,a,sn,min(1,1.6*sn["u"])))
