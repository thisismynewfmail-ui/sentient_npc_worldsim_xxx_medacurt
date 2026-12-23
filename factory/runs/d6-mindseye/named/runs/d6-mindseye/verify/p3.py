import sys, os, json
T=os.getcwd(); sys.path[:0]=[T+"/tests",T]
import kinds as K
from kinds import *
from sentient.hollow import growth as GR, panel as P
def ctx(seed=5): return K.Ctx("mindseye", seed)
print("## far, real ledger; tools", ECO.DAY if hasattr(ECO,"DAY") else "")
for tools,ref in ((5,0),(0,1.0),(0,0.05),(5,0.05),(0,0)):
    row=[]
    for st in (1,2,5,15,150):
        b=ctx().bed(mind=False,nominal=False); b.bank(1e6) if False else None
        w=b.put("rested",out=True); b.stock("tools",float(tools)); b.eco["lumen"]=b.eco.get("lumen",0)
        try: b.bank(60.0)
        except Exception as e: pass
        b.dev["proc"]["ref"]=ref
        if ref: b.dev["proc"]["shelf"]=["compass"]; b.dev["pend"]={"tools":0.0}
        b.far(150,st); row.append((st,round(b.eco["study"]["designs_p"],4),round(b.dev["proc"].get("ref",0),4),round(float(tools)-ECO.stock_of(b.hive,"tools"),4),round((b.dev["proc"].get("s")or[{}])[0].get("ache",-1),4)))
    print(tools,ref,row)
print("## unseen shelf stock: hoard 1 tool")
for st in (1,5,150):
    b=ctx().bed(mind=False,nominal=False); w=b.put("rested",out=True); b.away(); b.unit("drone"); b.stock("tools",3.0); b.bank(60.0); b.far(150,st)
    print(st,"p",b.eco["study"]["designs_p"],"ref",b.dev["proc"].get("ref"),"hoard used",3-ECO.stock_of(b.hive,"tools"), "sum tool cost", 3-ECO.stock_of(b.hive,"tools")-b.dev["proc"].get("ref",0))
print("## put far, comes near: craft")
b=ctx().bed(mind=False); w=b.woman("rested"); w.n.skills["crafting"]=0.9; w.med["grade"]={"mind":.5}; b.try_put(w,out=True); b.far(10,2); b.come(w); b.run(20); print(w.n is not None, b.dev["proc"]["s"], w.n.skills["crafting"])
print("## flaw notes via real growth step after player's bend")
b=ctx().bed(mind=False,others=("loom",)); w=b.put("rested"); b.eco["study"]["designs_p"]=0.95; b.run(1)
w.pin(flaw=0.0); w.ah["flaw"]=0.0
print(b.act("bend",arg=P.clue_st(b.H,b.hive,b.dev)["frags"]).ok); b.run(GH); up=b.other("loom")
GR.upgrade(b.H,b.hive,up,b.unit("wright"),b.now); print(up.get("flaw"))
t=up["flaw"]["t"]; GR._fault(b.H,b.hive,up,t,flaw=True); print("notes",b.hive.get("notes"),"her will flaw was 0")
print("## bend by nobody, no occupant ever, empty finish? tray etc: 'lathe'")
print("## tool: take fresh from an almost worn one, repeatedly")
b=ctx().bed(mind=False); w=b.put("rested"); b.dev["proc"].update(ref=0.01,shelf=["spyglass"]); r=b.act("tool"); print(r.ok,r.text,getattr(b,"items",None))
print("## whiskers then rest expiry; session end not moved; restart with a player id")
b=ctx().bed(mind=False); w=b.put("rested"); b.run(5); print(b.act("root").ok, b.k.restart(b.H,b.hive,b.dev,"p"), b.dev["st"]["on"])
