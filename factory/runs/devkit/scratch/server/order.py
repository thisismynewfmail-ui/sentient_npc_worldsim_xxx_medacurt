"""The order of calls, traced."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import CM, D, ECO, HS, KS, P, errors
mod = M.mount(); base = D.KINDS["demo"]; LOG = []
HOOKS = ("st0", "body_at", "on_enter", "tick", "ease", "catch_up", "bg", "work", "session_s", "session_done", "give_back", "on_free", "emergency", "restart", "snap", "vals", "vitals", "exposure", "exit_t", "eco_units")
def wrap(name, f):
    def g(self, *a, **kw):
        extra = ""
        if name in ("tick", "ease", "catch_up"): extra = "(dtc %.2f)" % a[6]
        if name in ("bg",): extra = "(dtc %.0f)" % a[6]
        if name == "work": extra = "(dtc %.0f)" % a[3]
        if name in ("on_free",): extra = "(how %r, n %s, ahold %s, occ %s)" % (a[7], "None" if a[5] is None else "NPC", None if a[5] is None else (a[5].d.get("ahold") and "there" or "gone"), a[2]["occ"][a[3]])
        if name == "give_back": extra = "(n %s, occ %s)" % ("None" if a[5] is None else "NPC", a[2]["occ"][a[3]])
        if name == "session_done": extra = "(n %s)" % ("None" if a[5] is None else "NPC")
        LOG.append("k." + name + extra)
        return f(self, *a, **kw)
    if name == "bg": g._session = True
    return g
D.KINDS["demo"] = type("Demo", (type(base),), {h: wrap(h, getattr(type(base), h)) for h in HOOKS})()
def spy(obj, name, tag):
    f = getattr(obj, name)
    def g(*a, **kw):
        LOG.append(tag); return f(*a, **kw)
    setattr(obj, name, g)
for nm in ("on_enter", "tick", "on_release", "on_transfer", "on_return", "on_release_record"): spy(CM, nm, "CM." + nm)
spy(D.Devices, "_floor", "floor"); spy(D.Devices, "_ask_done", "ask Cantor"); spy(D.Devices, "touch", "touch")
def show(what):
    out, last, n = [], None, 0
    for x in LOG + [None]:
        if x == last: n += 1; continue
        if last: out.append(last + (" x%d" % n if n > 1 else ""))
        last, n = x, 1
    print("%-34s %s" % (what, " > ".join(out))); LOG.clear()
H, hive, dev = M.stand(others=("cradle",)); show("make")
n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); show("put (in the world)")
M.ticks(H, 1.2, 1.0, work=False); show("1.2 real s at 1x")
H.devices.work(hive, 1.0, H.now()); show("Devices.work, one in the world")
n.body.blood *= .62; M.ticks(H, 1.2, 1.0, work=False); show("failing (soft mark)")
n.body.blood = n.body.blood_max; n.d["ahold"].pop("ease", None); n.d.pop("failing", None); H.s.npcs.index["w"].pop("failing", None); M.ticks(H, 1.1, 1.0, work=False); LOG.clear()
e = H.now() + 0.4; n.d["ahold"]["end_t"] = H.s.npcs.index["w"]["taken"]["end_t"] = e; M.ticks(H, 1.05, 1.0, work=False); show("the step over her session's end")
M.ticks(H, 1.05, 1.0, work=False); show("the next")
H.s.clock.t = e + 26; M.ticks(H, 1.1, 1.0, work=False); show("end + 25 s")
H, hive, dev = M.stand(others=("cradle",)); LOG.clear(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); M.ticks(H, 1.2, 1.0, work=False); LOG.clear()
H.devices.release(n, "freed", by="p"); show("release freed")
H.devices.put(n, dev["id"]); M.ticks(H, 1.2, 1.0, work=False); LOG.clear(); cr = next(d for d in hive["devices"].values() if d["kind"] == "cradle"); H.devices.transfer(n, cr["id"], by="hive"); show("transfer to a cradle")
H, hive, dev = M.stand(); LOG.clear(); n = M.person(H, "w", seed=3); H.devices.put(n, dev["id"]); M.ticks(H, 1.2, 1.0, work=False); LOG.clear()
M.leave(H, n)
for _ in range(1): H.s.clock.t += 20; H.devices.work(hive, 20.0, H.now())
show("a beat of 20 s, out of the world"); w = M.come(H, "w"); M.ticks(H, 1.2, 1.0, work=False); show("back after 20 s")
M.leave(H, w)
for _ in range(3): H.s.clock.t += 20; H.devices.work(hive, 20.0, H.now())
LOG.clear(); w = M.come(H, "w"); M.ticks(H, 1.2, 1.0, work=False); show("back after 60 s"); M.leave(H, w); LOG.clear()
end = H.s.npcs.index["w"]["taken"]["end_t"]; H.s.clock.t = end + 5; H.devices.work(hive, 20.0, H.now()); show("a beat across her end (far)")
H.s.clock.t = end + 26; H.devices.work(hive, 21.0, H.now()); show("end + 25 s (far)")
o = M.person(H, "o", seed=5, world=False); LOG.clear(); print(HS.hold_out(H, hive, dev, o)); show("put_record"); H.s.clock.t += 10; H.devices.work(hive, 10.0, H.now()); LOG.clear(); H.devices.release_record("o", "freed", by="p"); show("release_record")
print(errors.counts())
