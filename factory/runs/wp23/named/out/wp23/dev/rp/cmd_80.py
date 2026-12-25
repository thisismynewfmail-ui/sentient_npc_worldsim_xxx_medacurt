import types
from sentient.hollow import alien_actions as AA, chores as C
x.p = None
_t = T.ticks
def tr(x_, n, fn=None, every=5):
    last = {}
    H, h = x_.H, x_.h
    def f(i):
        if n == 5000:
            asks = [o for o in h["orders"] if AA.urgent(o)]
            for o in asks:
                now = H.now(); by = o.get("by")
                cur = T.act(x_, by) if by else None
                her = x_.mgr.active.get(o["id"])
                k = x_.mgr.active.get(by) if by else None
                key = (o["to"], by, dict(C.table(H, h, "floor")).__repr__(), getattr(cur, "name", None), getattr(cur, "phase", None))
                if last.get(o["id"]) != key or i % 200 == 0:
                    last[o["id"]] = key
                    print("  %5.1f %s her %s ah %s tether %s | by dist %s sp %s" % (now - o.get("t0", now), key, [round(v) for v in her.pos], (her.d.get("ahold") or {}).get("dev"), (her.d.get("tether") or {}).get("by"), k and [round(v,1) for v in k.pos], getattr(cur,"mover",None) is not None))
        return fn(i) if fn else None
    return _t(x_, n, f, every)
T.ticks = tr
try:
    for _ in range(4): T.w_floor(x, 777)
finally:
    T.ticks = _t
