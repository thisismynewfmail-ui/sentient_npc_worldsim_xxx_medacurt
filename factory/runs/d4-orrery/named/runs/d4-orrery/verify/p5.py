from h import *
GH=50.0
def show(t,b,h): 
    r=rec(b); print("  %-28s now %.0f held %s ml %.1f bowl %.1f flow %s stop %s hb %.4f loss %.4f end %s haem %.3f pend %.2f st %s"%(t,b.now,h.held,r["ml"],r["bowl"],r["flow"],r["stop"],h.med.get("hb") or 0,loss(h,b),(h.sm.get("taken") or {}).get("end_t"),b.tray("haem"),b.dev["proc"].get("pend",0),{k:v for k,v in b.dev["st"].items() if k!='clue'}))
print("== leave and come vs stay")
for mode in ("stay","away","json"):
    c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(60); 
    if mode!="stay":
        b.leave(h)
        if mode=="json":
            i=b.hive["devices"]; k=b.dev["id"]; nd=json.loads(json.dumps(b.dev)); b.dev.clear(); b.dev.update(nd)
        b.far(60,6); 
        show("in record",b,h); b.come(h)
    else: b.run(60)
    show(mode,b,h); b.run(40); show(mode+" +40",b,h)
print("== dark deck mid-session then power back")
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); show("before",b,h)
b.bank(0.0); b.band("failed") ; b.run(30); show("failed",b,h)
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40)
b.effect("stop"); b.run(30); show("device stopped 30 s",b,h); print("  proj",b.panel(0,"held").vals.get("proj")); 
print("  restart",b.do("restart")); b.run(40); show("restarted",b,h)
print("== ease (floor) mid session")
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); h.ah["ease"]="blood"; 
b.run(1); print(h.ah.get("ease")); show("ease",b,h)
print("== salt out")
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.stock("salt",0.0); b.run(50); show("no salt",b,h); print("sat",b.dev.get("sat"), "eats", b.used("salt"))
print("== overload with her in it, and break")
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(30); print("ov_open held",b.act("ov_open").ok,"push",b.act("ov_push").ok); b.act("override",0); show("override",b,h); print("on",b.dev["st"].get("on"), b.dev["proc"].get("stopped"), "alarm",b.hive["alarm"], "open",b.open_chores())
print(b.act("ov_open").ok,b.act("ov_push").ok); 
b.run(8); print("broken",b.dev.get("broken"), b.dev["st"])
print("== after clamp, does anything restart the draw? all verbs, hive levers, retune, power cycle")
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); b.act("clamp",0); ml=rec(b)["ml"]
for v in ("dial","warm","speak","ret","flask","withdraw","weight","unseat"): 
    b.act(v,0); b.act(v); b.run(3); 
for f in ("restart","unjam","rebalance","retune","rekey"):
    g=getattr(b.k,f,None); u=b.unit("wright")
    try: print(f, g(b.H,b.hive,b.dev,u) if g else P.__dict__.get(f))
    except Exception as e: print(f,repr(e))
    b.run(5)
print("ml",ml,rec(b)["ml"]); show("end",b,h)
print("== end_t after ret; how long she stays"); 
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); show("",b,h); b.act("ret",0); show("ret",b,h)
c=ctx(3); b=c.bed(mind=False); h=b.put("rested"); b.run(40); b.act("clamp",0); show("clamp only",b,h); b.run(120); show("clamp +120",b,h)
