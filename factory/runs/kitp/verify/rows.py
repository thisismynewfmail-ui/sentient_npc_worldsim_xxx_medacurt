import sys,os
sys.path[:0]=[os.getcwd(),os.getcwd()+"/tests"]
from sentient.hollow import devices as D, kindspec as KS, panel as P
for k in KS.FACTORY_KEYS:
    row=KS.SPECS[k]; K=D.KINDS.get(k)
    cv=dict(getattr(K,"verbs",{}) or {}) if K else {}
    ce=dict(getattr(K,"effects",{}) or {}) if K else {}
    jobs=[c["job"] for c in KS.chores_for(k,2)]
    need=("dial" in cv or "sabotage" in cv.values())
    print("%-12s live=%s service=%s need=%s missing_verbs=%s missing_eff=%s"%(k,row["live"],"service" in jobs,need,sorted(set(cv)-set(row["verbs"])),sorted(set(ce)-set(row["effects"]))), "<<<" if need and "service" not in jobs else "")
