import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from sentient.hollow import panel_math as PM, kindspec as KS
for k in PM.IN:
    sp=PM.IN[k]; row=KS.SPECS.get(k) or {}
    flags=[n for n,v in sp.items() if v==PM.FLAG]
    base=PM.pace(k,{}); wk=max([(PM.pace(k,{f:True}),f) for f in flags] or [(0,'')])
    dials=row.get("dials") 
    # typical tired-but-healthy body
    b={n:v for n,v in dict(energy=.6,thirst=.35,hunger=.35,temp=36.7).items() if n in sp}
    print("%-12s load %.2f pace %.2f maxflag %s body %s usual-zero=%s dials=%s"%(k,PM.load(k,{}),base,wk,(PM.pace(k,b) if b else '-'),PM.load(k,{})==0 and not k in PM.NO_EXPOSURE,dials))
