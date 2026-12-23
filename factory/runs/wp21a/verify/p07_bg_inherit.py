"""Probe P7: devices.register wraps only a bg defined in the registered class's own __dict__ (_session_bg): a kind whose
bg comes from an unregistered base class (a shared mixin, a family base) escapes the session clock out of the world -
its procedure runs past her end, no 'done' ask, no bound."""
import os, sys, json
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
from sentient.hollow import devices as DV
from sentient.life.memory import GAME_HOUR as GH

class _FamilyBase(DV.Kind):                 # never registered itself (a family's shared procedure)
    slots = 1
    def session_s(self, H, hive, dev, slot, med):
        return 1.0 * GH
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        sm.setdefault("med", {})["ran"] = round(sm["med"].get("ran", 0.0) + dtc, 3)

class TkChild(_FamilyBase):
    kind = "tk_child"
DV.register(TkChild)

class TkOwn(DV.Kind):
    kind = "tk_own"
    slots = 1
    def session_s(self, H, hive, dev, slot, med):
        return 1.0 * GH
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        sm.setdefault("med", {})["ran"] = round(sm["med"].get("ran", 0.0) + dtc, 3)
DV.register(TkOwn)

class FakeH:
    devices = None
for kd in ("tk_child", "tk_own"):
    k = DV.KINDS[kd]
    sm = {"taken": {"dev": "d1", "slot": 0, "end_t": 100.0, "stage": "held"}, "med": {}}
    dev = {"id": "d1", "kind": kd, "occ": ["w1"], "slots": 1}
    k.bg(FakeH(), {"id": "h"}, dev, 0, "w1", sm, 400.0, 400.0)       # 400 s of bg, her end at 100 s
    print(json.dumps({"kind": kd, "bg_wrapped": bool(getattr(type(k).bg, "_session", False)),
                      "bg_ran_s": sm["med"].get("ran"), "her_end_at": 100.0, "from": 0.0}))
