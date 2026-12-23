from h import *
import collections
print("== warm: share of modes over a session, cold woman")
for w in (0,1):
    tot=collections.Counter()
    for sd in range(6):
        c=ctx(sd+1); b=c.bed(); h=b.put("rested",hb=0.1,temp=35.8); b.run(5)
        if w: b.act("warm",0)
        def u(_):
            if h.held: tot[(h.ah.get("m"))]+=1
            return False
        b.run(200,until=u)
    print(w,dict(tot))
print("== events at 60x, in real seconds")
for sc in (1,60):
    c=ctx(2); b=c.bed(); h=b.put("rested"); h.ah; b.run(400,scale=float(sc))
    ev=[(e[0],e[2]) for e in b.events]; print(sc,ev[:40], "real gaps", [round((y[0]-x[0])/sc,2) for x,y in zip(ev,ev[1:])][:20])
print("== long absence and catch_up over the end; one game day")
c=ctx(2); b=c.bed(mind=False); h=b.put("rested"); b.run(60); b.leave(h); b.far(1200,1); print("held",h.held,h.sm.get("taken"),{k:h.med.get(k) for k in("hb","bl","draw_t")}, b.dev["occ"], rec(b))
b.come(h) ; b.run(5); print("held",h.held,loss(h,b),h.med.get("hb"))
print("== creative put/verbs: alarms via override, free, weight, delayed")
for v in ("override",):
    c=ctx(2); b=c.bed(mind=False); b.H.s.player.gamemode="creative"; h=b.put("rested"); b.run(30); print(b.act("override",0).ok,h.held,b.hive.get("alarm"),b.dev.get("sab"),b.eco["sab"])
print("== weight with bowl empty but lines still in; does she stay trapped?")
c=ctx(2); b=c.bed(mind=False); h=b.put("rested"); b.run(30); b.act("clamp",0); b.act("ret",0); b.run(21); print(b.act("weight").ok, "end",h.ah.get("end_t")); b.away(); b.run(250,every=5.0); print("held",h.held, b.now, b.dev["st"], b.dev.get("jam"))
