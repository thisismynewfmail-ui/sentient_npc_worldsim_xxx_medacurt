import sys,json
W="/tmp/claude-0/s/700943689241/scratchpad/factory/out/d3-tally-rv2/priv"
sys.path[:0]=[W+"/tests",W]
import kinds as K
from kinds import tally as TT
ctx=K.Ctx("tally",seed=5); b=ctx.bed(others=("cradle","berth","orchard"))
ws=[b.put("rested",dev=b.other("cradle")),b.put("rested",dev=b.other("berth"))]+[b.woman("rested") for _ in range(5)]
for w in ws: TT.band(b,w)
ws[2].n.body.hunger=.8; ws[3].med["hb"]=.7; ws[4].n.body.sedation=.7
b.far(5.0); TT.lost(ws[5]); b.far(100.0,steps=20)
p=b.panel(tab="find"); rows={}; msg=None
for w in ws:
    b.wait(2.0)
    for m in p._send({"t":"hdev_find","pos":list(b.dev["a"]),"q":w.sm["name"][:12],"by":"name","page":0,"rid":1}):
        if m.get("t")=="hdev_found":
            msg=m
            for r in m["rows"]: rows[r["band"]]=r
msg["rows"]=list(rows.values()); msg.pop("rid",None)
print(json.dumps({"msg":msg,"spec":b.H.devices.panel_spec(b.hive,b.dev,b.H.s.player.id)},default=str))
