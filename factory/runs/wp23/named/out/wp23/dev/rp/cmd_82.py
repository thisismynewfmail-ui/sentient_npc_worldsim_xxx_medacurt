import json
for u in x.h["units"]:
    n=x.mgr.active.get(u); sm=x.mgr.index.get(u) or {}
    c=sm.get("hcaste")
    if n is None or not n.alive or c=="keeper": print(u,c,"active",n is not None,"alive",n and n.alive,sm.get("alive"),n and round(n.body.health(),2),n and [round(v) for v in n.pos], n and n.d.get("death"), n and getattr(n.body,"cause",None), n and getattr(n.body,"death_cause",None), sm.get("death"))
print(len(x.h["units"]), x.H.units_of(x.h,"keeper"))
print([str(m)[:300] for m in x.ws.sent if m.get("t") in ("combat","death","die")][-30:])
print(x.s.clock.hour, x.h.get("alarm"))
