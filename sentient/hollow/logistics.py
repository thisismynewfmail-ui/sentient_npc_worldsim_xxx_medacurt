"""The Hollow's logistics: conveyor belts, the gullet (the collector at the end of the line) and the ossuary vaults.

* Belts (hollow_belt, full blocks; meta & 3 = the direction they carry) move the item entities lying on top of them -
  every tick their velocity is set along the belt (an item's own friction would stop it otherwise).
* The gullet (hollow_gullet, a container) swallows whatever a belt brings onto it and passes it on into a vault.
* Vaults (hollow_vault, 27-slot chests) hold the hive's goods: stolen items, gems, geodes, parts.  When a vault's chunk is
  not loaded the goods wait in the hive's vault queue (hive["vault_q"]) and are put away when it is.

Gems from the Harvest Frames (dev_frame.py) come down the line when the player is near enough to watch; far away they
go straight to the vaults.  Captives are never let near the vaults: a vault in the hive is the hive's (plot "hive:<id>").
"""
import math

from ..core import errors
from ..world import blocks as B
from ..items.inventory import Inventory

BELT = B.bid("hollow_belt")
GULLET = B.bid("hollow_gullet")
VAULT = B.bid("hollow_vault")
DIRS = B.DIRS
BELT_SPEED = 1.1               # blocks per second along a belt
WATCH_R = 96.0                 # a gem comes down the line when the player is this near its hive (else: straight to a vault);
                               # a v2 hive's reach + 30 when that is farther
Q_MAX = 400                    # the vault queue keeps at most this many stacks (the oldest are lost: eaten by the hive)


class Logistics:
    def __init__(self, H):
        self.H = H
        self.s = H.s
        self._t1 = -1e9

    def to_json(self):
        return {}

    def from_json(self, d):
        pass

    # ------------------------------------------------------------------ storing
    def store(self, hive, items):
        """Put items in the hive's vaults (the loaded ones), the rest in the queue."""
        left = [dict(it) for it in items if it]
        if not left:
            return
        left = self._into_vaults(hive, left)
        if left:
            q = hive.setdefault("vault_q", [])
            q.extend(left)
            if len(q) > Q_MAX:
                del q[:len(q) - Q_MAX]

    def _into_vaults(self, hive, items):
        w = self.s.world
        for c in (hive.get("a") or {}).get("vaults") or ():
            if not items:
                break
            if not c or w.get(c[0], c[1], c[2]) != VAULT:
                continue
            t = w.get_tile(c[0], c[1], c[2])
            if not t or t.get("type") != "chest":
                t = {"type": "chest", "inv": [None] * 27, "owner": None, "plot": "hive:" + hive["id"]}
            inv = Inventory(27, [dict(s) if s else None for s in (t.get("inv") or [None] * 27)][:27])
            rest = []
            changed = False
            for it in items:
                lo = inv.add(it)
                if lo is None or lo.get("n", 0) < it.get("n", 1):
                    changed = True
                if lo:
                    rest.append(lo)
            if changed:
                nt = dict(t)
                nt["inv"] = inv.slots
                w.update_tile(c[0], c[1], c[2], nt, notify=False)
            items = rest
        return items

    def flush(self, hive):
        q = hive.get("vault_q")
        if q:
            hive["vault_q"] = self._into_vaults(hive, list(q))

    @staticmethod
    def watch_r(hive):
        return max(WATCH_R, float(hive.get("r", 0.0) or 0.0) + 30.0)

    @staticmethod
    def sweeps(hive):
        """Where items on the hive's belts are looked for: (centre, radius) - v1 60 round the surface centre; v2 every belt
        line's box + 4 (its lines lie on decks 2 and 3, far from the surface centre)."""
        lines = (hive.get("a") or {}).get("belt_lines")
        if not lines:
            return [((hive["x"], hive["y"], hive["z"]), 60.0)]
        out = []
        for ln in lines:
            cs = ln.get("cells") or ()
            if not cs:
                continue
            lo = [min(c[k] for c in cs) for k in range(3)]
            hi = [max(c[k] for c in cs) + 1 for k in range(3)]
            ctr = tuple((lo[k] + hi[k]) / 2.0 for k in range(3))
            out.append((ctr, math.dist(lo, hi) / 2.0 + 4.0))
        return out or [((hive["x"], hive["y"], hive["z"]), 60.0)]

    # ------------------------------------------------------------------ the line
    def drop_on_line(self, hive, item, near):
        """A made thing (a gem from a gland) put on the belt nearest `near` (a cell) - watched near the player - or straight
        into a vault."""
        p = self.s.player
        belts = (hive.get("a") or {}).get("belts") or ()
        w = self.s.world
        if belts and math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) < self.watch_r(hive):
            best = None
            for b in belts:
                d = (b[0] - near[0]) ** 2 + (b[2] - near[2]) ** 2 + (b[1] - near[1]) ** 2 * 4
                if best is None or d < best[0]:
                    best = (d, b)
            if best is not None and best[0] < 36 and w.get(best[1][0], best[1][1], best[1][2]) == BELT:
                b = best[1]
                self.s.entities.drop(dict(item), (b[0] + 0.5, b[1] + 1.05, b[2] + 0.5), (0.0, 0.5, 0.0), owner="hive:" + hive["id"],
                                     delay=3.0)
                return True
        self.store(hive, [item])
        return False

    def step(self, dt):
        H = self.H
        if not H.hives:
            return
        w = self.s.world
        p = self.s.player
        ents = self.s.entities
        for hive in H.hives.values():
            if hive.get("dead") or math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) > self.watch_r(hive) + 40:
                continue
            a = hive.get("a") or {}
            g = a.get("gullet")
            sw = self.sweeps(hive)
            found = sw[0] if len(sw) == 1 else None
            if found is not None:
                lst = ents.near(found[0], found[1])
            else:
                seen = {}
                for ctr, rad in sw:
                    for e in ents.near(ctr, rad):
                        seen[e.id] = e
                lst = list(seen.values())
            for e in lst:
                x, y, z = int(math.floor(e.pos[0])), int(math.floor(e.pos[1] - 0.05)), int(math.floor(e.pos[2]))
                bid = w.get(x, y, z)
                if bid == BELT:
                    f = w.get_meta(x, y, z) & 3
                    dx, dz = DIRS[f]
                    e.rest = False
                    e.vel[0] = dx * BELT_SPEED
                    e.vel[2] = dz * BELT_SPEED
                    # keep it centred across the belt
                    if dx == 0:
                        e.vel[0] += (x + 0.5 - e.pos[0]) * 2.0
                    if dz == 0:
                        e.vel[2] += (z + 0.5 - e.pos[2]) * 2.0
                elif bid == GULLET or (g and abs(e.pos[0] - (g[0] + 0.5)) < 0.9 and abs(e.pos[2] - (g[2] + 0.5)) < 0.9
                                       and abs(e.pos[1] - (g[1] + 1.0)) < 1.2):
                    ents.remove(e.id)
                    self.store(hive, [e.item])
                    self.s.app.broadcast({"t": "fx", "kind": "hollow_gulp", "pos": [x + 0.5, y + 1.0, z + 0.5]})
        tt = self.s.tick_n * 0.05
        if tt - self._t1 >= 5.0:
            self._t1 = tt
            for hive in H.hives.values():
                try:
                    if hive.get("vault_q"):
                        self.flush(hive)
                except Exception:
                    errors.report("the Hollow: the vault queue", who=hive.get("id"))
