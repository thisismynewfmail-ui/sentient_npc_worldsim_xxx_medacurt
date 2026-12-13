"""Harrow-ships: the Hollow's UFOs (docs/hollow.md "The harrow-ship").

Interface (manager.py calls these):
    Ships(H)                    made by the manager
    .launch(hive, mission)      send a ship on a mission {"kind": "abduct"|"fly"|"raid", "target": nid, "tx", "tz", "by"};
                                returns the ship record or None (no ship ready)
    .after(nid)                 is a ship already on its way for this person?
    .alive(uid)                 is that ship still flying its mission?
    .step(dt)                   every tick: flights near the player in full, far away in the abstract
    .snapshots(ppos)            ents entries (type "ufo") within 700 blocks
    .api_list()                 /api/hollow/ufos list
    .to_json() / .from_json(d)  in hollow.json
Baseline: no flights (launch refuses); the full ships replace it.
"""


class Ships:
    def __init__(self, H):
        self.H = H
        self.s = H.s
        self.ships = {}

    def launch(self, hive, mission):
        return None

    def after(self, nid):
        return False

    def alive(self, uid):
        return uid in self.ships

    def step(self, dt):
        pass

    def snapshots(self, ppos):
        return []

    def api_list(self):
        return []

    def to_json(self):
        return {"ships": self.ships}

    def from_json(self, d):
        self.ships = dict((d or {}).get("ships") or {})
