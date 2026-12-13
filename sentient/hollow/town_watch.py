"""What people make of the Hollow (docs/hollow.md "The human side"): terror at the true form, suspicion of a Mask, lights
in the sky, the missing and the families who search for them, the town's alert and its curfew, the rescued coming home.

Interface (manager.py and the hooks in ai/ and sim/ call these; every call guarded):
    TownWatch(H)
    .step(dt)
    .on_taken(n, hive, by, how)            someone taken in the world (witnesses, kin)
    .on_taken_record(nid, rec, hive, how)  someone taken out of the world (missed at home later)
    .missing_old(tid, nid, days)           a woman taken on the road before the hive was found (an old disappearance)
    .on_back(nid, hive, why)               she got away / was rescued and is free
    .alert(tid) -> 0..1                    the town's alert (lures fail more, curfew at night)
    .to_json() / .from_json(d)
Baseline: bookkeeping only; the full town watch replaces it.
"""
from ..core.rng import clamp


class TownWatch:
    def __init__(self, H):
        self.H = H
        self.s = H.s
        self.towns = {}

    def _t(self, tid):
        t = self.towns.get(tid)
        if t is None:
            t = self.towns[tid] = {"alert": 0.0, "aware": False, "missing": [], "sightings": [], "t": 0.0}
        return t

    def step(self, dt):
        pass

    def on_taken(self, n, hive, by, how):
        if n.town:
            self._t(n.town)["missing"].append({"id": n.id, "t": round(self.H.now(), 1), "seen": False, "how": how, "back": None})

    def on_taken_record(self, nid, rec, hive, how):
        tid = rec.get("town")
        if tid:
            self._t(tid)["missing"].append({"id": nid, "t": round(self.H.now(), 1), "seen": False, "how": how, "back": None})

    def missing_old(self, tid, nid, days):
        if tid:
            self._t(tid)["missing"].append({"id": nid, "t": round(self.H.now() - days * 1200.0, 1), "seen": False, "how": "road",
                                            "back": None})

    def on_back(self, nid, hive, why):
        for t in self.towns.values():
            for m in t["missing"]:
                if m["id"] == nid and m.get("back") is None:
                    m["back"] = round(self.H.now(), 1)

    def alert(self, tid):
        return clamp((self.towns.get(tid) or {}).get("alert", 0.0))

    def to_json(self):
        return {"towns": self.towns}

    def from_json(self, d):
        self.towns = dict((d or {}).get("towns") or {})
