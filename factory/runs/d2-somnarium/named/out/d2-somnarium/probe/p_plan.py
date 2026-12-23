from common import *
p=A.plan_of(None)
print("live",[k for k in KS.SPECS if KS.SPECS[k]["live"]])
print("holding",p.holding,"beds",p.beds)
for k in ("somnarium","loom","dynamo","memory","organ","berth","cradle","frame"): print(k,"rest_for",p.rest_for(k))
print("resolve",p.resolve_to(("@wants","shelfward"),"labor"), "recovery None",p.recovery_for(None),"blood",p.recovery_for("blood"), [ (v,KS.recovery_for(v,2)) for v in KS.NEEDS])
