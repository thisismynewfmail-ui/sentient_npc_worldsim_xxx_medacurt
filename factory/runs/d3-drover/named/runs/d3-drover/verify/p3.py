import sys,copy,json
sys.path[:0]=[sys.argv[1]+"/tests",sys.argv[1]]
import kinds as K
from sentient.core import errors
from sentient.hollow import dev_drover as DR, economy as ECO, alarm as AL, panel as P
GH=50.0
seen=[]; _r=errors.report
def rep(*a,**k):
    import traceback; seen.append((a,traceback.format_exc()[-300:]))
errors.report=rep
ctx=K.Ctx("drover",int(sys.argv[2]) if len(sys.argv)>2 else 7)
def flat(b): 
    pr={k:v for k,v in b.dev["proc"].items()}
    return json.loads(json.dumps({"st":b.dev["st"],"pr":pr,"cfg":b.dev.get("cfg"),"alarm":b.hive.get("alarm"),"jam":b.dev.get("jam"),"on":b.dev.get("on"),"broken":b.dev.get("broken"),"stale":(b.eco or {}).get("stale"),"inv":len(b.H.s.player.inv.slots) if hasattr(b.H.s.player.inv,"slots") else None},default=str))
def diff(a,b,p=""):
    o=[]
    if isinstance(a,dict) and isinstance(b,dict):
        for k in sorted(set(a)|set(b)): o+=diff(a.get(k),b.get(k),p+"."+k)
    elif isinstance(a,list) and isinstance(b,list) and len(a)==len(b):
        for i,(x,y) in enumerate(zip(a,b)): o+=diff(x,y,p+"[%d]"%i)
    elif a!=b: o.append("%s: %s -> %s"%(p,str(a)[:50],str(b)[:50]))
    return o
print("== each verb, survival and hidden")
for hid in (False,True):
    was=AL.player_hidden
    if hid: AL.player_hidden=lambda s:True
    for v,pre,emp in (("pad",[],0),("bar",[],0),("ease",[],0),("salve",[],0),("louvre",[],0),("speak",[],0),("tap",[],0),("miscount",[],0),("cell",[],0),("dial",[],0),("lock",[],0),("pin",["lock"],0),("free",["lock","pin"],0),("all",["lock","pin"],0),("override",[],0),("ov_open",[],0),("jam",[],1),("jam",[],0),("ov_open",[],1),("ov_push",["ov_open"],1)):
        b=ctx.bed(mind=False); b.equip(); hs=[] if emp else [b.put("rested",energy=.6,tone=.4) for _ in range(3)]; b.run(6)
        if hs: b.k.place(b.dev,0)["trip"]=.5
        for p in pre: b.act(p,None)
        s=hs[0].slot if hs else None; f0=flat(b); al0=b.hive.get("alarm"); ends=[h.ah.get("end_t") for h in hs]
        d=b.act(v,s if v in("pad","bar","ease","salve","speak","tap","free") else None,["pace",.3] if v=="dial" else None)
        f1=flat(b); b.run(1)
        print("hidden" if hid else "seen  ",v,"empty" if emp else "",d.ok,d.code,"|",(d.text or "")[:90],"|",diff(f0,f1)[:7],"ends",ends[:2],[h.ah.get("end_t") for h in hs if h.held][:2])
        b.run(60); al=b.hive.get("alarm")
        if hid and (al not in (None,0,0.0,al0)): print("   HIDDEN BUT ALARM",al0,al)
        if hid: 
            fx=[k for k in b.hive if "miss" in k or "census" in k]; 
    AL.player_hidden=was
print("errors",len(seen),seen[:2])
print("== hurt, unconscious, eased")
seen.clear()
b=ctx.bed(mind=False); h=b.put("hurt",frac="l_shin",energy=.9,tone=.4); b.run(5)
p=b.panel(slot=h.slot,tab="held"); print("fractured shin: boom",b.dev["st"]["w"]*4,"legs panel",p.vals.get("legs"),"injuries",[ (i.get("part"),i.get("kind"),i.get("type")) for i in getattr(h.body,"injuries",[]) if isinstance(i,dict)] or [str(vars(i))[:120] for i in getattr(h.body,"injuries",[])]);
b=ctx.bed(mind=False); h=b.put("rested",tone=.4); h.pin(consciousness=.05,sedation=.9); b.run(10); print("unconscious: boom",b.dev["st"]["w"]*4,"rest",b.k.look(b.dev,h.slot)["rest"],"ease",h.ah.get("ease"),"tone",h.med["tone"],"con",h.body.consciousness)
b=ctx.bed(mind=False); h=b.put("rested",tone=.4); g=b.put("rested",tone=.4); b.run(3); h.ah["ease"]="blood"; b.k.ease(b.H,b.hive,b.dev,h.slot,h.n,h.ah,1,b.now); b.run(3); print("eased rest",b.k.look(b.dev,h.slot)["rest"],"others",b.dev["st"]["w"]*4)
print("errors",len(seen),seen[:1])
