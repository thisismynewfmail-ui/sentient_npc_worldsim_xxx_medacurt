import sys,os,re
sys.path.insert(0,os.getcwd())
from sentient.items import items as I
from sentient.hollow import dev_lexicon as LX
n=[(k,LX.thing_name(k)) for k in I.ITEMS]
bad=[x for x in n if re.match(r"(the|a|an|my|your|our|\d)\b",x[1])]
print(len(n),"items;",len(bad),"start with article:",bad[:40])
for k,_ in bad[:3]:
    print("tags",I.get(k).get("cat"),I.get(k).get("tags"), LX.route_of({"k":k}), LX.said_aloud(LX.NAMING[0],LX.thing_name(k),LX.town_word("t1",k)))
