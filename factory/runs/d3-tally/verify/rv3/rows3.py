import sys,json,os
W=os.environ["TREE"]; sys.path[:0]=[W+"/tests",W]
import kinds as K
from kinds import tally as TT
ctx=K.Ctx("tally",seed=5); b=ctx.bed(others=("cradle","berth","orchard"))
ws=[b.put("rested",dev=b.other("cradle")),b.put("rested",dev=b.other("berth"))]+[b.woman("rested") for _ in range(6)]
for w in ws: TT.band(b,w)
ws[2].n.body.hunger=.8; ws[3].med["hb"]=.7; ws[4].n.body.sedation=.7
idx=b.H.s.npcs.index
idx[ws[0].nid].setdefault("kin",[]).append(ws[1].nid)
b.far(5.0); TT.lost(ws[5]); b.far(100.0,steps=20)
c=b.hive["census"]; bk=[x for x in c]
c[ws[6].med["band"]].update(hall="tally_room",deck=1); c[ws[7].med["band"]].update(hall="throat2",deck=2) 
p=b.panel(tab="find"); rows={}; msg=None; towns={}
def ask(q,by):
    global msg
    b.wait(2.0)
    for m in p._send({"t":"hdev_find","pos":list(b.dev["a"]),"q":q[:32],"by":by,"page":0,"rid":1}):
        if m.get("t")=="hdev_found":
            msg=m; yield from m["rows"]
for w in ws:
    for r in ask(w.sm["name"][:12],"name"): rows[r["band"]]=r
kin=list(ask(idx[ws[1].nid]["name"],"kin"))
for r in rows.values(): print(json.dumps(r),file=sys.stderr)
print("KIN",json.dumps(kin),file=sys.stderr)
msg["rows"]=list(rows.values())[:9]+[dict(k,band="k",id="k") for k in kin[:1]]; msg.pop("rid",None)
print(json.dumps({"msg":msg,"spec":b.H.devices.panel_spec(b.hive,b.dev,b.H.s.player.id)},default=str))
