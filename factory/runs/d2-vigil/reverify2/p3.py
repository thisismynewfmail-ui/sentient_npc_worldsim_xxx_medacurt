import sys,os
sys.path.insert(0,os.getcwd())
from tests import kinds as K
from tests.kinds import vigil as TV
b=K.Ctx("vigil",5).bed(); TV._at(b,7.); h=b.put("calm"); 
for i in range(6):
    print({k:round(v,2) for k,v in h.n.mind.emotions.items() if v>0.02}, h.ah.get("m"), b.dev["st"]["lt"]); b.run(1 if i<3 else 20)
