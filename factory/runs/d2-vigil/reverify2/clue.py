import sys,os
sys.path.insert(0,os.getcwd())
from tests import kinds as K
from tests.kinds import vigil as TV
from sentient.hollow import panel as P
for tag in ("as built","st0 without the key"):
    b=K.Ctx("vigil",5).bed(); TV._at(b,7.)
    if tag!="as built":
        b.dev["st"].pop("clue",None)
    b.put("calm"); b.run(30)
    t=b.D.state(b.hive,b.dev); t2=b.D.tile(b.hive,b.dev)
    print(tag,"| st in the record:",b.dev["st"].get("clue"),"| tile:",t["st"].get("clue"),t2["st"].get("clue"))
    b.run(3000,scale=20.) if tag=="as built" else None
    print("   much later:",b.D.state(b.hive,b.dev)["st"].get("clue"))
    if tag=="as built":
        try: print("   a verb used, panel message:",b.act("junction").ok,b.D.state(b.hive,b.dev)["st"].get("clue"))
        except Exception as x: print(repr(x))
