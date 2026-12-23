"""Who books a row's `makes` and `eats`: the settle alone, for one game hour, with a kind whose work() does nothing -
then the same with a work() that puts everything (what counts twice)."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import D, ECO, HS, KS, errors
from sentient.hollow import logistics as LOGI
M.mount()
MAKES = {"salt": 0.5, "haem": 0.3, "gel": 0.4, "serum": 0.1, "anatomy": 0.01, "reflex": 0.02, "pneuma": 0.02, "sap": 0.02, "flow": 0.1, "water": 0.5}
EATS = {"ichor": 0.2}

class Idle(D.Kind):
    def st0(self, dev): return {"on": True}
    def work(self, H, hive, dev, dtc, now): return False

class Puts(Idle):
    def work(self, H, hive, dev, dtc, now):
        for res in MAKES:
            LOGI.put(hive, res, ECO.made(H, hive, dev, res, dtc / 50.0), dev)
        for res, r in EATS.items():
            ECO.draw(hive, res, r * 2 * dtc / 50.0)
        return False

def level(hive, dev, res):
    e = hive["eco"]
    if res in KS.KNOWLEDGE: return ECO.study(hive, res)
    if res in KS.LINES and res != "water": return ECO.level(hive, res, dev)
    return ECO.stock_of(hive, res) + float((dev.get("tray") or {}).get(res, 0.0))

def go(cls):
    cls.slots, cls.holds, cls.pose, cls.capacity = 2, True, "demo", True
    HS.standin_kind("standin", cls, slots=2, holds=True, capacity=True, pose="demo", deck=(2,), hall=("sanguine",),
                    makes=dict(MAKES), eats=dict(EATS), st={"on": 0}, tray={"salt": 9, "serum": 9}, verbs={"free": "release"})
    H, hive, dev = M.stand(spec={"kind": "standin", "id": "si0"})
    ECO.invalidate(hive)
    for res in ("haem", "gel", "salt", "serum", "ichor"): hive["eco"]["stock"][res] = 5.0
    for ln in ("pneuma", "sap"): hive["eco"]["line"][ln] = 0.3
    hive["eco"]["water_u"] = 5.0
    for i in range(2):
        H.devices.put(M.person(H, "w%d" % i, seed=i + 3), dev["id"])
    ECO.settle(H, hive, 0.0, H.now())
    before = {r: level(hive, dev, r) for r in list(MAKES) + list(EATS)}
    H.s.clock.t += 50.0
    ECO.settle(H, hive, 50.0, H.now()); H.devices.work(hive, 50.0, H.now())
    after = {r: level(hive, dev, r) for r in before}
    HS.forget_kind("standin")
    return {r: after[r] - before[r] for r in before}
a, b = go(Idle), go(Puts)
print("%-9s %8s %14s %16s" % ("resource", "row x 2", "settle alone", "settle + work()"))
for r in a:
    want = MAKES.get(r, -EATS.get(r, 0)) * 2
    print("%-9s %8.3f %14.4f %16.4f" % (r, want, a[r], b[r]))
print(errors.counts())
