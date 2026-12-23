import sys,os
exec(open(os.path.dirname(os.path.abspath(__file__))+"/probe1.py").read().split('@P_("P1')[0])
@P_("log texts")
def _():
    b=bed(mind=False); b.equip(); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(8)
    b.H.s.npcs.index["wA1"]={"id":"wA1","first":"Ada","name":"Ada","alive":True}
    for i in range(3): b.act("take",None,0); b.wait(2)
    LG.hoard_add(b.hive,[{"k":"apple","n":1}],"haul")
    for e in list(b.H.devices.logs.get(b.dev["id"]) or ())[-12:]: print(e.get("text"))
    v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); print(v["word"],v["queue"][:3])
@P_("a silent hour: words listed, log")
def _():
    b=bed(mind=False); h=b.put("rested"); b.dev["proc"]["load"]=12; h.pin(silence=1.0); b.run(30)
    for e in list(b.H.devices.logs.get(b.dev["id"]) or ())[-4:]: print(e.get("text"))
    print(len(b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["answers"]),"answers listed")
@P_("salt the kitchen's salt: product on the tray, what it says and what happens")
def _():
    b=ctx().bed(mind=False); LG.hoard_add(b.hive,[{"k":"salt","n":1,"owner":"wA"}],"haul"); h=b.put("rested"); b.dev["proc"]["load"]=12; b.run(1); s0=ECO.stock_of(b.hive,"salt")
    v=b.k.vals(b.H,b.hive,b.dev,0,h.n,h.sm); print(v["queue"]); b.run(6); print(b.dev["proc"].get("tot"),"salt stock",s0,ECO.stock_of(b.hive,"salt"),[e["text"] for e in b.H.devices.logs.get(b.dev["id"]) or ()], b.hive["vault_q"])
@P_("despair, panic: does she name things aloud?")
def _():
    b=bed(mind=True); h=b.put("rested"); b.dev["proc"]["load"]=12
    for i in range(80):
        h.set(sadness=1.0,hopeless=1.0) if False else h.set(sadness=1.0,fear=0.95); b.run(1)
        if i%16==0: print(h.mode,h.ah.get("silence"),h.ah.get("lie"))
    print(h.said if not callable(h.said) else h.said())
