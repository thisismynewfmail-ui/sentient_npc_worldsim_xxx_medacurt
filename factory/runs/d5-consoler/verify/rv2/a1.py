import sys, json, copy, math, random
E='/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv2-d5-consoler'
sys.path[:0]=[E+"/tests",E]
import kinds as K
from kinds import *
from sentient.core import errors
import importlib
C=importlib.import_module("kinds.consoler")
GH=50.0
with K.as_live("consoler"):
    x=K.Ctx("consoler",77); k=x.k
    def fearof(b,h):
        n=h.n; return round(n.mind.emotions.get("fear",0),3), round(n.mind.stress,3), round((n.d.get("med") or {}).get("hush",0),4)
    print("== out of the world, then let out / moved out there, then back")
    for way in ("stay","record","bound","transfer","dark","freed"):
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); h.n.mind.stress=0.8; b.run(2)
        f0=fearof(b,h); b.leave(h); b.far(2*GH-5)
        cf=(b.dev["proc"].get("s") or {}).get("cf")
        try:
            if way!="stay": b.let_out(h,way)
        except Exception as e: print(way,"EXC",type(e).__name__,e)
        b.come(h)
        if way=="stay": b.run(1)
        print(way,"held",h.held,"before",f0,"cf due",cf,"after",fearof(b,h),"proc",{q:v for q,v in b.dev["proc"].items() if q in("s","vo")})
    print("== steps: 1x vs many, both turns; near then far then near")
    for steps in (1,7,200):
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); h.n.mind.stress=0.8; b.run(5); b.leave(h); b.far(GH,steps); b.come(h); b.run(1); print(steps,fearof(b,h))
    print("== json round trip while away")
    b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(5); b.leave(h); b.far(GH); b.dev["proc"]=json.loads(json.dumps(b.dev["proc"])); b.come(h); b.run(1); print(fearof(b,h))
    print("== player eases (silence) while she's away; cf keeps right rate; junk cf")
    for bad in (float("nan"),"x",-5,1e9,None):
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(5); b.leave(h); b.far(10); b.dev["proc"]["s"]["cf"]=bad; b.come(h); b.run(1); print(repr(bad),fearof(b,h))
    for bad in ({"nid":None,"asked":0,"knew":0,"lean":"x","turn":None,"cf":0,"sil":0,"song":"q"},):
        b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(5); bad=dict(bad,nid=h.nid); b.dev["proc"]["s"]=bad
        try: b.run(3); k.session_done(b.H,b.hive,b.dev,0,h.nid,h.n,h.sm,b.now); print("junk sitting ok",b.dev["proc"]["s"])
        except Exception as e: print("junk sitting EXC",type(e).__name__,e)
    print("== failing out of world: bg gives nothing")
    b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(12); b.leave(h); h.sm["failing"]={"v":"blood","t":b.now}; m=dict(h.sm["med"]); b.far(GH); print(b.dev["proc"]["s"]["cf"],m.get("hush"),h.sm["med"].get("hush"),b.dev["st"])
    print("== who is easing: all rates; end over")
    b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(12); h.ah["end_t"]=b.now-1; m=h.med["hush"]; f=h.feel("fear"); b.run(8); 
    if h.held: print(b.dev["st"],h.med["hush"]-m, f-h.feel("fear"),k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["word"],"calm",ECO.made(b.H,b.hive,b.dev,"calm",1.0))
    print("== reed: 3 women alternate, bank conservation; reed stolen; bank full")
    b=x.bed(mind=False); b.stock("voices",3.0); tot=b.stock("voices")+b.dev.setdefault("tray",{}).get("voices",0)
    for nm in ("Anna","Bertha","Cora","Anna"):
        h=b.put("rested",fear=0.9); a=C._kin_voice(b,h,name=nm); b.run(20); print(nm,b.dev["st"]["vc"],b.dev["tray"],b.stock("voices"),"sum",b.stock("voices")+b.dev["tray"]["voices"],b.dev["proc"].get("reed_of")==a.nid); b.let_out(h,"freed"); b.run(2)
    print("reserve",ECO.reserve_of(b.hive,"voices"))
    h=b.put("rested",fear=0.9); a=C._kin_voice(b,h,name="Dora"); b.stock("voices",0.4); s0=b.stock("voices")+b.dev["tray"]["voices"]; b.run(5); print("bank .4",b.dev["st"]["vc"],s0,b.stock("voices")+b.dev["tray"]["voices"])
    print("== old save: reed in tray, no reed_of")
    b=x.bed(mind=False); b.dev.setdefault("tray",{})["voices"]=1.0; h=b.put("rested",fear=0.9); a=C._kin_voice(b,h,name="Dora"); b.stock("voices",0.0); b.run(20); print(b.dev["st"]["vc"],k.vals(b.H,b.hive,b.dev,0,h.n,h.sm)["voice_of"])
    print("== song record: sab, tries failing, alarm"); 
    b=x.bed(mind=False); h=b.put("rested",fear=0.9); b.run(5)
    for i in range(3): r=b.act("song",None,C._tune(b,0.3)); print(r.ok,r.text,b.dev.get("sab"),b.hive.get("alarm"))
    b.run(200); r=b.act("song",None,C._tune(b)); print(r.ok,r.text,b.dev.get("sab"),b.hive.get("alarm")); b.let_out(h,"freed"); b.run(5); w=b.unit("wright"); print("attune",k.attune(b.H,b.hive,b.dev,w),b.dev.get("sab"),b.hive.get("alarm"),b.dev["proc"])
print("errors",{q:v for q,v in vars(errors).items() if q.lower() in("counts","recent","log","seen","last")})
