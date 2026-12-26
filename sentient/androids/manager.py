"""The androids of a world, day to day (Session.androids): where each one is and in what shape, and everything that moves one.

An android is always in exactly one of these places, and this file is what moves it between them:

  in the world, whole      an ordinary person: the NPC manager's update and the brain run it; this only adds what is an android's own
  in the world, a "thing"  a head on the ground, a body with no way to move: it rolls, lies, sees, hears, feels, talks (`_thing`)
  in a machine             fastened into a block (machines.py): the tile says who, the head says so too (android["at"])
  carried                  the item `android_head` in somebody's hands or pack is it: android["carried"] is whose ("box" in a chest)

The head item and the person are one: the item only points at them ("aid"), and is made afresh from them.  `reconcile` checks
once a second that every head that is an item is where its person thinks it is, however it got there (a chest, a corpse's
pockets, a gift), so nobody is ever in two places or in none.

Saved in androids.json: the machines (`fix`), the towns already given their androids, the works (works.py).
"""
import json
import math
import os
import random

from ..ai import nav
from ..core import errors
from ..core import turns as TURNS
from ..core.rng import clamp, hash64
from ..items import items as I
from ..persist import writer
from ..world import blocks as B
from . import HEAD, PART, LIMBS, SLOTS, SLOT_NAMES, YEAR0, is_android
from . import catalog as K
from . import genome as AG
from . import lines as X
from . import machines as MC
from . import maker as MK
from . import parts as P
from . import persona as AP
from . import pronoun as PN
from . import rounds as RD
from . import bond as BD
from . import lives as LV
from .still import StillBrain
from ..ai.brain import Brain

WAKE_R = 72.0                 # as the NPC manager's own ACTIVE_RADIUS
MAX_WHOLE, MAX_THINGS = 18, 26            # in the world at once, near the player, besides the party and what is carried
R = 0.2                       # a head as a ball, for rolling
CAUSE = ("androids", None)    # block edits the world need not keep: a town's own machines are laid again with their chunk
PICK_REACH = 5.0
KIND_NAME = {k: d["label"] for k, d in MC.KINDS.items()}


def _yaw_to(a, b):
    return math.atan2(-(b[0] - a[0]), -(b[2] - a[2]))


class AndroidManager:
    def __init__(self, session):
        self.s = session
        self.rng = random.Random(hash64(session.seed, "androids"))
        self.ids = set()                      # every android there is, alive (index flag "andr")
        self.fix = {}                         # (x, y, z) -> {"k", "f", "aid", "own", "plant": put up by its town, "posts"}
        self.by_chunk = {}                    # (cx, cz) -> [plants waiting for their ground: {"x", "z", "k", "f", "aid", "own", "posts"}]
        self.towns = {}                       # town id -> {"n": how many, "t": when}
        self.open = None                      # the android window open at the player: {"id", "t"}
        self.timer, self.t2 = TURNS.start(0.75), TURNS.start(0.2)       # (core/turns.py: not in the step the people are seen to in)
        self.job, self.few = None, False                                # (of the rounds: one that takes several steps, and whether there are any to share it out among)
        self.rounds = []             # what is due of the things seen to every second
        self.box_t = {}
        self.counts = {"picked": 0, "kicked": 0, "mounted": 0, "fitted": 0, "taken": 0}
        self._bins = {}                       # (x, y, z) -> signature of what a bin shows, for browsers
        from .works import Works
        self.works = Works(self)
        from .menu import Menu
        self.menu = Menu(self)
        from .places import Places
        self.places = Places(self)            # what each place they keep has in it, and how it stands
        from .wits import Wits
        self.wits = Wits(self)                # ... and what they make of what they did not expect
        from .devices import Devices
        self.devices = Devices(self)          # what the machines do, each with the mind that is in it
        from .errand import Errands
        self.errands = Errands(self)          # ... and the yard machines: on eight hands, on two backs, under a pair of lungs
        from .rigs import Rigs
        self.rigs = Rigs(self)                # ... and what one carries: a lantern, a shield, something on the shoulder
        from .kin import Kin
        self.kin = Kin(self)                  # ... and what they are to each other
        from .plant.manager import Plants
        self.plants = Plants(self)            # ... and the works they end in (plant/)
        self.claims = {}                      # who is standing there asking for one back: its id -> [their id, until] (recall.py)
        session.chunk_hooks.append(self.on_chunk)

    # ------------------------------------------------------------------ small helpers
    @property
    def mgr(self):
        return self.s.npcs

    def now(self):
        return self.s.clock.t

    def notify(self, conn, text, kind="info"):
        if conn is not None:
            self.s.send(conn, {"t": "notify", "kind": kind, "text": text})
        else:
            self.s.notify(kind, text)

    def person(self, aid):
        n = self.mgr.active.get(aid)
        return n if n is not None and is_android(n) else None

    def year(self):
        return self.s.clock.year

    def things(self):
        return [n for n in self.mgr.active.values() if is_android(n) and n.thing]

    def look_changed(self, n):
        """Everybody who can see it hears what it looks like now; and its machine's tile, its item."""
        n.d["app_v"] = n.d.get("app_v", 0) + 1
        self.s.app.broadcast({"t": "npc_look", "id": n.id, "app": n.appearance()})
        at = n.ad.get("at")
        if at:
            self._tile_show(tuple(at["p"]), n)
        self._item_show(n)

    # ------------------------------------------------------------------ records
    def register(self, d, pos, yaw=0.0):
        """A new one into the world's books, at a place (nobody has to be near)."""
        d["pos"] = [round(float(v), 3) for v in pos]
        d["yaw"] = round(float(yaw), 3)
        self.mgr._register(d)
        sm = self.mgr.index[d["id"]]
        sm["andr"] = 1
        sm["pos"], sm["pos_valid"] = list(d["pos"]), True
        self.ids.add(d["id"])
        self.mgr._write(d)
        return d

    def create(self, cls, mdl=None, town=None, role="shop", pos=None, own=None, q=5, rng=None, form="whole", yaw=0.0):
        """A new unit, straight into the books (a factory's order, a blank head waking up, a test)."""
        rng = rng or self.rng
        d = MK.unit(rng, self.mgr.new_id(), town, self.s.hist, cls, mdl, role=role, own=own, year=self.year(), q=q)
        if form != "whole":
            MK.strip(rng, d, form)
        d["backstory"] = MK.story(rng, d, town, self.s.hist, role)
        return self.register(d, pos or self.s.player.pos, yaw)

    def bring(self, aid, at=None):
        """Into the world (its chunk must be there): exactly where it was, whatever that was."""
        mgr = self.mgr
        if aid in mgr.active:
            return mgr.active[aid]
        sm = mgr.index.get(aid)
        if sm is None or not sm.get("alive") or sm.get("state") == "capsule" or sm.get("unlaid"):
            return None                                   # (unlaid: in a street machine whose ground nobody has seen yet: _lay_plants)
        sm["pos_valid"] = True
        pos = list(at or sm.get("pos") or self.s.player.pos)
        n = mgr.activate(aid, at=pos if at is not None else None)
        if n is None:
            return None
        if n.thing or at is None and self._free(pos):
            n.pos = pos
        n.vel = [0.0, 0.0, 0.0]
        self.settle(n)
        if not n.d.get("amem"):
            self._remember_life(n)
        if (n.d.get("amem") or 0) < 2:
            n.d["amem"] = 2
            LV.remember(n)                                    # (a few afternoons of its own from before: lives.py)
        return n

    def _free(self, pos):
        return not nav.embedded(self.s.world, pos)

    def _remember_life(self, n):
        """What its record says happened to it, it remembers (from before the player came)."""
        now = self.now()
        for h in (n.ad.get("hist") or [])[-6:]:
            bad = not any(w in h[1] for w in ("mended", "repaired", "bought", "freed", "taken out"))
            n.mind.remember(float(h[0]), "life", "my " + h[1] if h[1].split(" ")[0] in ("left", "right", "torso", "head") else h[1], None, None,
                            -0.6 if bad else 0.4, 0.75, tags=["body", "android", "past"], src="past")
        at = n.ad.get("at")
        if at:
            n.mind.remember(float(at.get("t", now)), "mounted", "they fastened me into %s" % MC.art(at["m"]), None, None, -0.8, 0.9,
                            tags=["android", "captive", "past"], src="past")

    def settle(self, n):
        """Make what the NPC manager runs of it fit the shape it is in: a thing's brain lies still; one with legs has the use of it."""
        mgr = self.mgr
        n.retune()
        if n.thing:
            br = mgr.brains.get(n.id)
            if not isinstance(br, StillBrain):
                if br is not None and br.current is not None:
                    try:
                        br.finish(mgr, interrupted=True)
                    except Exception:
                        pass
                if br is not None:
                    n.d["habits"] = br.to_json()
                if n.id in mgr.active:
                    mgr.brains[n.id] = StillBrain(n)
            n.anim, n.pose, n.held, n.crouch, n.duck = "head", None, None, False, False
            n.sitting, n.sleeping, n.combat = None, False, None
            n.d.pop("kd", None)
            mgr.engaged.pop(n.id, None)
            at = n.ad.get("at")
            if at:
                n.pos, n.yaw = MC.neck(at["m"], at["p"], at["f"]), MC.yaw_of(at["f"])
                n.vel = [0.0, 0.0, 0.0]
            elif n.ad.get("pl"):
                self.plants.settle(n)
            p = self.s.player
            if n.id in p.party:
                p.party.remove(n.id)
            n.d["party"] = False
            if mgr.index.get(n.id):
                mgr.index[n.id]["party"] = False
        elif n.alive and n.id in mgr.active and (n.id not in mgr.brains or isinstance(mgr.brains[n.id], StillBrain)):
            mgr.brains[n.id] = Brain(n)
            n.anim = "idle"
            n.next_think = self.now() + 0.8
        n._form = n.form()

    # ------------------------------------------------------------------ restore / save
    def _file(self):
        return os.path.join(self.s.dir, "androids.json")

    def save(self):
        writer.write_json(self._file(), self._books())

    def save_steps(self):
        """... a little at a time (Session._autosave)"""
        yield from writer.write_json_steps(self._file(), self._books())

    def _books(self):
        return {"v": 1, "fix": [[list(k), v] for k, v in self.fix.items()], "plants": [v for l in self.by_chunk.values() for v in l],
               "towns": self.towns, "works": self.works.to_json(), "counts": self.counts, "places": self.places.to_json(), "errands": self.errands.to_json(),
               "reclaim": self.plants.to_json()}

    def restore(self):
        writer.flush()
        try:
            with open(self._file(), "r", encoding="utf-8") as f:
                d = json.load(f)
        except (OSError, ValueError):
            d = {}
        self.fix = {tuple(int(c) for c in k): v for k, v in d.get("fix", [])}
        self.by_chunk = {}
        for pl in d.get("plants", []):
            self._plant(pl)
        self.towns = d.get("towns", {})
        self.counts.update(d.get("counts", {}))
        self.works.load(d.get("works"))
        self.places.load(d.get("places"))
        self.errands.load(d.get("errands"))
        self.ids = {nid for nid, sm in self.mgr.index.items() if sm.get("andr") and sm.get("alive")}
        self.plants.load(d.get("reclaim"))
        self.devices.proxy = next((c for c, f in self.fix.items() if f.get("k") == "head_proxy" and f.get("for") == self.s.player.id), None)

    def on_join(self, conn):
        self.open = None
        self.plants.on_join(conn)

    # ------------------------------------------------------------------ the machines
    def _plant(self, pl):
        self.by_chunk.setdefault((int(pl["x"]) >> 4, int(pl["z"]) >> 4), []).append(pl)
        ch = self.s.world.get_chunk(int(pl["x"]) >> 4, int(pl["z"]) >> 4)
        if ch is not None:
            self._lay_plants(ch)

    def new_tile(self, bid, actor, meta):
        """The tile of a machine somebody sets down (Session.place_block)."""
        k = MC.KIND_OF.get(bid)
        if k is not None:
            return MC.tile(k, meta & 3, actor[1] if actor else None)
        if B.CONTAINER[bid]:
            return {"type": "chest", "bin": B.BLOCKS[bid]["name"], "inv": [None] * B.CONTAINER[bid], "owner": actor[1] if actor else None, "f": meta & 3}
        return {"type": "amount", "k": B.BLOCKS[bid]["name"], "f": meta & 3, "own": actor[1] if actor else None, "on": True}

    def machine_at(self, x, y, z):
        """(kind, tile) of the head machine in a cell, or (None, None)."""
        k = MC.KIND_OF.get(self.s.world.get(x, y, z) or 0)
        if k is None:
            return None, None
        t = self.s.world.get_tile(x, y, z)
        if not t or t.get("type") != "amount":
            t = MC.tile(k, self.s.world.get_meta(x, y, z) & 3)
        return k, t

    def _tile_show(self, c, n, own=None, quiet=False):
        """A machine's tile as it is with n in it (or with nobody): saved, and sent to the browsers."""
        k, t = self.machine_at(*c)
        if k is None:
            return False
        t = dict(t, k=k)
        t.update({"occ": n.id if n is not None else None, "look": P.look(n.part("head")) if n is not None else None,
                  "name": n.d["first"] if n is not None else None})
        if own is not None:
            t["own"] = own
        f = self.fix.get(c)
        if quiet or (f and f.get("plant") and not f.get("moved")):
            # one its town put up: laid again with its chunk whenever that is made afresh, so nothing here needs keeping
            self.s.world.set(c[0], c[1], c[2], MC.BLOCK[k], self.s.world.get_meta(*c), CAUSE, tile=t)
        else:
            self.s.world.update_tile(c[0], c[1], c[2], t)
        return True

    def tile_set(self, c, **kw):
        """Something about a machine that is to be seen (its plate, its gauge): in its tile, as it stands."""
        k, t = self.machine_at(*c)
        if k is None:
            return
        t = dict(t, k=k, **kw)
        f = self.fix.get(tuple(c))
        if f and f.get("plant") and not f.get("moved"):
            self.s.world.set(c[0], c[1], c[2], MC.BLOCK[k], self.s.world.get_meta(*c), CAUSE, tile=t)
        else:
            self.s.world.update_tile(c[0], c[1], c[2], t)

    def mount(self, n, cell, kind=None, by=None, willing=False, conn=None):
        """A head into a machine.  Returns "" or why not."""
        c = tuple(int(v) for v in cell)
        k, t = self.machine_at(*c)
        if k is None:
            return "There is nothing there to fasten a head into."
        if n.form() == "cube":
            return "%s is a cube now. Nothing here takes a cube." % n.d["first"]
        if n.form() != "head":
            return "Only a head goes in there. Take the rest off first."
        if n.ad.get("rig"):
            if by == self.s.player.id:
                return "Take %s out of the %s first." % (n.d["first"], self.rigs.label(n))
            self.rigs.fall_out(n)
        if t.get("occ") and t["occ"] != n.id and self.mgr.index.get(t["occ"], {}).get("alive"):
            return "%s is in there already." % self.mgr.name_of(t["occ"])
        now = self.now()
        f = self.s.world.get_meta(*c) & 3
        n.ad["carried"] = None
        n.ad.pop("dark", None)
        n.ad.pop("box", None)
        kd = MC.KINDS[k]
        n.ad["at"] = {"m": k, "p": list(c), "f": f, "t": round(now, 1), "by": by}
        n.ad["against"] = not willing
        n.ad["wired"] = bool(kd["wired"])
        n.ad["work_heat"] = kd["heat"]
        n.tilt = [0.0, 0.0]
        fx = self.fix.setdefault(c, {"k": k, "own": t.get("own")})
        fx.update({"k": k, "f": f, "aid": n.id, "moved": True})
        self.settle(n)
        self._tile_show(c, n)
        self.look_changed(n)
        AP.mounted(self.mgr, n, k, by, now, willing)
        if by and not willing:
            self.wits.kin(n, by, now, "strapping %s into that" % n.d["first"])
        self.mgr.hear_noise(n.pos, 0.35, "work", by)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "mount", "id": n.id, "pos": [round(v, 2) for v in n.pos], "k": k})
        self.devices.ops.tell(c, k, "mount", n.id, by)
        self.counts["mounted"] += 1
        n.ad["was_role"] = n.ad.get("role") if n.ad.get("role") in BD.X_ROLES else n.ad.get("was_role")
        self._sync(n)
        return ""

    def unmount(self, n):
        """Out of its machine (into somebody's hands, or falling).  The machine stands empty."""
        at = n.ad.get("at")
        if not at:
            return
        c = tuple(at["p"])
        self.devices.ops.stop(c)
        n.ad["at"] = None
        n.ad["wired"] = False
        n.ad["work_heat"] = 0.0
        n.ad.pop("against", None)
        f = self.fix.get(c)
        if f:
            f["aid"] = None
            f["moved"] = True
        self._tile_show(c, None)

    def on_block_broken(self, x, y, z, bid, meta, tile, cause):
        c = (x, y, z)
        self._bins.pop(c, None)
        try:
            self.wits.broke(c, bid, meta, tile, cause, self.now())
            self.errands.on_broken(c, bid, meta, self.now())
        except Exception:
            errors.report("androids: a block broken")
        if "plant" in B.BLOCKS[bid]["tags"]:
            self.plants.on_broken(c, bid, meta, cause)
        if bid not in MC.KIND_OF:
            return
        f = self.fix.pop(c, None)
        occ = (tile or {}).get("occ") or (f or {}).get("aid")
        n = self.person(occ) if occ else None
        if n is None and occ and occ in self.ids:
            n = self.bring(occ)
        if n is not None and (n.ad.get("at") or {}).get("p") == [x, y, z]:
            n.ad["at"] = None
            n.ad["wired"] = False
            n.ad["work_heat"] = 0.0
            self.put(n, [x + 0.5, y + 0.5, z + 0.5], [self.rng.uniform(-1, 1), 2.0, self.rng.uniform(-1, 1)], by=cause[1] if cause else None, how="broken")

    def on_block_placed(self, x, y, z, bid, meta, actor):
        try:
            self.wits.put((x, y, z), bid, actor, self.now())
        except Exception:
            errors.report("androids: a block placed")
        k = MC.KIND_OF.get(bid)
        if k is not None:
            self.fix[(x, y, z)] = {"k": k, "f": meta & 3, "aid": None, "own": actor[1] if actor else None, "moved": True}

    def on_chunk(self, ch):
        """A chunk came in: the machines its town put up there go up again, and whoever is in one shows in its tile."""
        self._lay_plants(ch)
        for c, f in list(self.fix.items()):
            if c[0] >> 4 != ch.cx or c[2] >> 4 != ch.cz:
                continue
            bid = MC.BLOCK.get(f["k"])
            here = self.s.world.get(*c)
            if here != bid:
                if f.get("plant") and not f.get("moved") and (here == 0 or (here and B.REPLACEABLE[here])):
                    self._stand(c, f)
                else:
                    # the machine is gone (built over, burnt, dug away while nobody looked): whoever was in it lies there
                    self.fix.pop(c, None)
                    sm = self.mgr.index.get(f.get("aid") or "")
                    if sm is not None and sm.get("alive"):
                        self._fell_out(f["aid"], c)
                    continue
            aid = f.get("aid")
            t = self.s.world.get_tile(*c) or {}
            if aid and t.get("occ") != aid:
                d = self.mgr.load_record(aid)
                if d and d.get("android") and d["android"].get("at"):
                    t = MC.tile(f["k"], self.s.world.get_meta(*c) & 3, f.get("own"))
                    t.update({"occ": aid, "look": P.look(d["android"]["parts"]["head"]), "name": d["first"]})
                    self.s.world.set(c[0], c[1], c[2], bid, self.s.world.get_meta(*c), CAUSE, tile=t)
                else:
                    f["aid"] = None
        self.works.on_chunk(ch)
        self.plants.on_chunk(ch)

    def _fell_out(self, aid, c):
        d = self.mgr.load_record(aid)
        if not d or not d.get("android"):
            return
        d["android"]["at"] = None
        d["android"]["wired"] = False
        d["pos"] = [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5]
        self.mgr.index[aid]["pos"] = list(d["pos"])
        self.mgr.index[aid].pop("unlaid", None)
        if aid in self.mgr.active:
            n = self.mgr.active[aid]
            n.ad["at"] = None
            self.put(n, d["pos"], how="broken")
        else:
            self.mgr._write(d)

    def _stand(self, c, f):
        """A town's machine set up at c (its posts under it)."""
        w = self.s.world
        for k in range(int(f.get("posts") or 0)):
            y = c[1] - 1 - k
            here = w.get(c[0], y, c[2])
            if here == 0 or (here and B.REPLACEABLE[here]):
                w.set(c[0], y, c[2], B.IRON_POST, 0, CAUSE)
        t = MC.tile(f["k"], f.get("f", 2), f.get("own"))
        w.set(c[0], c[1], c[2], MC.BLOCK[f["k"]], f.get("f", 2) & 3, CAUSE, tile=t)

    def _lay_plants(self, ch):
        pls = self.by_chunk.pop((ch.cx, ch.cz), None)
        for pl in pls or ():
            c = self._ground_for(pl)
            aid = pl.get("aid")
            if c is None:
                if aid:                                   # (no room for it here after all: they lie where it would have stood)
                    y = self.s.world.surface_y(int(pl["x"]), int(pl["z"])) or 64
                    self._fell_out(aid, (int(pl["x"]), y + 1, int(pl["z"])))
                continue
            f = {"k": pl["k"], "f": pl.get("f", 2), "aid": aid, "own": pl.get("own"), "plant": True, "posts": pl.get("posts", 0)}
            self.fix[c] = f
            self._stand(c, f)
            if aid:
                d = self.mgr.load_record(aid)
                sm = self.mgr.index.get(aid)
                if d and sm:
                    at = d["android"].get("at") or {}
                    d["android"]["at"] = {"m": pl["k"], "p": list(c), "f": f["f"], "t": at.get("t", 0.0), "by": at.get("by")}
                    d["android"]["wired"] = bool(MC.KINDS[pl["k"]]["wired"])
                    d["android"]["work_heat"] = MC.KINDS[pl["k"]]["heat"]
                    d["pos"] = MC.neck(pl["k"], c, f["f"])
                    sm["pos"], sm["pos_valid"] = list(d["pos"]), True
                    sm.pop("unlaid", None)
                    self.mgr._write(d)

    def _ground_for(self, pl):
        """The cell a town's machine goes in: on the ground at its spot, or the nearest free one beside it."""
        w = self.s.world
        posts = int(pl.get("posts") or 0)
        lvl = pl.get("lvl")                               # (how high the street is there: under an awning or an arch, it is not the top of things)
        for r in range(0, 6):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if max(abs(dx), abs(dz)) != r:
                        continue
                    x, z = int(pl["x"]) + dx, int(pl["z"]) + dz
                    e = self.s.townreg.building_at(x, z)
                    if e is not None and e.get("kind") not in ("plaza", "field", "graveyard", "garden") and e["x0"] <= x <= e["x1"] and e["z0"] <= z <= e["z1"]:
                        continue                          # (in the street, not in somebody's house, nor on its roof)
                    y = pl.get("y")
                    if y is None and lvl is not None:
                        y = next((q for q in (lvl, lvl - 1, lvl + 1, lvl - 2, lvl + 2, lvl - 3) if w.get(x, q - 1, z) and B.SOLID[w.get(x, q - 1, z)]
                                  and (w.get(x, q, z) == 0 or w.get(x, q, z) and B.REPLACEABLE[w.get(x, q, z)])), None)
                        if y is None:
                            continue
                    elif y is None:
                        y = w.surface_y(x, z)
                        if y is None:
                            continue
                        while y > 2 and (w.get(x, y, z) or 0) and B.REPLACEABLE[w.get(x, y, z)] and not B.IS_LIQUID[w.get(x, y, z)]:
                            y -= 1
                        y += 1
                    under = w.get(x, y - 1, z)
                    if not under or not B.SOLID[under] or B.SHAPE[under] not in ("cube", "slab", "farmland", "carpet", "layer") or B.IS_LEAVES[under]:
                        continue
                    col = [w.get(x, y + k, z) for k in range(posts + 2)]
                    if any(b is None or (b != 0 and not B.REPLACEABLE[b]) or (b and B.IS_LIQUID[b]) for b in col):
                        continue
                    if r == 0 or not self.mgr.occupies(x, y, z):
                        return (x, y + posts, z)
        return None

    # ------------------------------------------------------------------ carried
    def item_of(self, n):
        """The android as something to hold: its head, and the body still on it if it has one."""
        cube = n.ad.get("cube")
        it = P.item(n.part("head"), n.id, "%s (%s)" % (n.d["first"], "a cube" if cube else "head" if n.part("torso") is None else "head and body"))
        if cube:
            it["cube"] = cube
        t = n.part("torso")
        it["value"] = round(P.value(n.part("head")) + (P.value(t) if t else 0.0), 1)
        rig = n.ad.get("rig")
        if rig and t is None:
            from .rigs import RIGS, art
            it["rig"], it["name"], it["value"] = rig, "%s, %s" % (n.d["first"], art(rig)), round(it["value"] + RIGS[rig]["value"], 1)
            st = {k: 1 for k, on in (("hood", n.ad.get("hood")), ("lit", (n.ad.get("lit") or 0) > self.now()), ("up", n.ad.get("up")), ("set", n.ad.get("set")), ("sprung", n.ad.get("sprung"))) if on}
            if st:
                it["rs"] = st
        if t and not cube:
            it["body"] = P.look(t)
        if n.body.unconscious:
            it["dark"] = 1
        return it

    def _item_show(self, n):
        """Its item, wherever it is carried, looks as it does now."""
        if n.ad.get("carried") != self.s.player.id:
            return
        p = self.s.player
        for lst in (p.inv.slots, p.grid):
            for i, it in enumerate(lst):
                if it and it.get("k") == HEAD and it.get("aid") == n.id:
                    new = self.item_of(n)
                    if any(it.get(k) != new.get(k) for k in ("look", "body", "name", "value", "dark", "rig", "rs")):
                        for k in ("dark", "body", "rig", "rs"):
                            it.pop(k, None)
                        it.update(new)
                        self.s.push_inventory()
                    return

    def pick_up(self, conn, n, willing=None):
        """Into the player's hands: what was in them goes into the pack to make room."""
        p, mgr = self.s.player, self.mgr
        if not p.body.alive or n is None or not n.alive:
            return False
        if n.ad.get("carried"):
            if n.ad["carried"] != p.id:
                self.notify(conn, "%s has %s." % (mgr.name_of(n.ad["carried"]), n.d["first"]))
            return False
        if not n.carryable():
            self.notify(conn, PN.say("There's too much of %s to carry. (Take the limbs off, or ask [them] to walk.)", n) % n.d["first"])
            return False
        if math.dist(n.pos, p.pos) > PICK_REACH:
            self.notify(conn, "Too far away.")
            return False
        if n.ad.get("pl") and not self.plants.may_take(conn, n):
            return False
        if n.ad.get("at") and self.devices.ops.busy(n):
            self.notify(conn, "Not while it is running.")
            return False
        inst = self.item_of(n)
        slot = p.hotbar
        if p.inv.slots[slot] is not None:
            free = next((i for i in list(range(9, p.inv.size)) + list(range(9)) if p.inv.slots[i] is None), None)
            if free is None:
                self.notify(conn, "Your hands and your pack are full.")
                return False
            p.inv.slots[free], p.inv.slots[slot] = p.inv.slots[slot], None
        now = self.now()
        own = n.ad.get("own")
        if willing is None:
            willing = n.ad.pop("willing", None) == p.id or own == p.id or AP.trusts(n, p.id)
        where = [round(v, 2) for v in n.pos]
        was_at = (n.ad.get("at") or {}).get("m")
        AP.picked_up(mgr, n, p.id, now, willing, quiet=own != p.id)
        self.unmount(n)
        off_the_line = bool(n.ad.get("pl"))
        if off_the_line:
            self.plants.let_go(n, p.id)
        p.inv.slots[slot] = inst
        n.ad["carried"] = p.id
        n.ad["c_t"] = round(now, 1)
        self.take_over(n, p.id, own, where, inst, how="won" if willing and own is not None else None, was_at=was_at)
        self.settle(n)
        self.look_changed(n)
        self.s.push_inventory(conn)
        if slot != p.hotbar and slot < 9:
            self.s.send(conn, {"t": "hotbar", "i": slot})
            p.hotbar = slot
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "pickup", "id": n.id, "pos": where})
        mgr.hear_noise(p.pos, 0.2, "work", p.id)
        self.counts["picked"] += 1
        self._sync(n)
        return True

    def take_over(self, n, who, own, pos, inst=None, how=None, was_at=None):
        """Whoever has it now: one that belonged to somebody else is stolen, if anybody saw; one that was nobody's is theirs.  And
        whichever it is, it is theirs whether it likes it or not (bond.py: what it makes of that).  how: "won", when it was asked."""
        if own == who:
            return
        now, me = self.now(), who == self.s.player.id
        if own is None:
            n.ad["own"] = who
            AP.hist(n, now, "taken in by %s" % self.mgr.name_of(who))
            if me:
                BD.take(self, n, who, None, how or "found", now, was_at)
                self._word_on_it(n)
            else:
                BD.given_up(n, who, now)
            return
        n.ad["stolen"] = [own, round(now, 1)]
        n.ad["own"] = who
        self.counts["taken"] += 1
        if me:
            BD.take(self, n, who, own, how or "stolen", now, was_at)
            self._word_on_it(n)
        else:
            BD.given_up(n, who, now)
            AP.hist(n, now, "carried off by %s" % self.mgr.name_of(who))
        if who == self.s.player.id:
            owner = own if str(own) in self.mgr.index else None
            self.mgr.witness_theft(who, owner, inst or {"k": HEAD, "n": 1, "name": n.d["first"]}, list(pos))

    def _word_on_it(self, n):
        """What it has to say about being somebody else's from now on."""
        b = n.ad.get("bond") or {}
        if b.get("how") in ("stolen", "found") and not n.body.unconscious:
            AP.say(self.mgr, n, BD.said_when_taken(n) if b["how"] == "stolen" or b["sore"] < 0.2 else "taken_sore", force=True, was=b.get("fromw"), Was=str(b.get("fromw") or "").capitalize())

    def set_owner(self, n, own, how=None):
        before = n.ad.get("own")
        n.ad["own"] = own
        n.ad.pop("stolen", None)
        if own == self.s.player.id and before != own:
            BD.take(self, n, own, before, "made" if how and how.startswith("made") else "bought" if how and "bought" in how else "found", self.now(), (n.ad.get("at") or {}).get("m"))
        elif own != before:
            BD.given_up(n, own, self.now())
        if own is None:
            n.ad["gov"] = min(n.ad.get("gov", .5), 0.1)
            n.mind.feel("joy", 0.9, self.s.player.id, "nobody owns me", None, self.now())
            n.mind.feel("hope", 0.8, self.s.player.id, "I can go where I like", None, self.now())
            n.mind.adjust(self.s.player.id, like=0.35, trust=0.35)
            n.mind.remember(self.now(), "freed", "%s set me free" % self.s.player.name, self.s.player.id, None, 1.0, 1.0, tags=["android", "help"])
            AP.hist(n, self.now(), "set free")
            n.d["job"] = None
            n.retune()
        elif how:
            AP.hist(n, self.now(), how)
        self._sync(n)

    def dropped(self, item, pos, vel=None, owner=None, thrown_by=None):
        """An android_head item let go of into the world, by anybody and for any reason (EntityManager.drop hands it here)."""
        n = self.wake_item(item, pos)
        if n is None:
            return None
        hard = vel is not None and math.hypot(vel[0], vel[2]) > 2.5
        self.put(n, pos, vel, by=thrown_by, how="thrown" if hard and thrown_by else "dropped")
        return n

    def wake_item(self, item, pos=None):
        """The person a head item is (made on the spot for a blank one - the creative palette's, a recipe's)."""
        if not P.ok(item.get("ap")):
            cls = self.rng.choice(("basic", "basic", "fembot", "fembot", "nandroid", "nandroid", "labor", "tracked", "errand"))
            aid = None
        else:
            cls, aid = item["ap"]["c"], item.get("aid")
        if aid is None or aid not in self.mgr.index:
            town = self.s.townreg.town_at(self.s.player.pos[0], self.s.player.pos[2])
            d = self.create(cls, (item.get("ap") or {}).get("m"), town, "stray", pos or self.s.player.pos, own=self.s.player.id, form="head")
            aid = d["id"]
            d["android"]["carried"] = self.s.player.id
            self.mgr._write(d)
            item["aid"] = aid
        n = self.person(aid) or self.bring(aid, at=pos or self.s.player.pos)
        if n is None:
            return None
        return n

    def put(self, n, pos, vel=None, by=None, how="placed", yaw=None, upright=False):
        """Into the world: on the ground, off a table, through the air."""
        now = self.now()
        n.ad["carried"] = None
        if n.ad.get("pl"):
            self.plants.let_go(n)
        for k in ("dark", "box", "c_t"):
            n.ad.pop(k, None)
        n.pos = [float(v) for v in pos]
        n.vel = [float(v) for v in (vel or (0.0, 0.0, 0.0))]
        n.on_ground = False
        n._roll_d = 0.0
        n._still = now if upright else None
        n._by = by
        if upright:
            n.tilt = [0.0, 0.0]
        if yaw is not None:
            n.yaw = yaw
        self.settle(n)
        if how == "thrown":
            AP.say(self.mgr, n, "thrown", force=True)
            n.mind.feel("fear", 0.4, by, "I'm in the air", None, now)
            n.mind.adjust(by, like=-0.08, trust=-0.12) if by else None
        elif how == "placed" and by:
            AP.say(self.mgr, n, "set_down", 0.75, force=True)
        self.look_changed(n)
        self._sync(n)

    def place(self, conn, msg):
        """The head in the player's hand set down where they point: into a machine, or on whatever is there."""
        p = self.s.player
        held = p.held()
        if not held or held["k"] != HEAD or not p.body.alive:
            return
        try:
            c = (int(msg["x"]), int(msg["y"]), int(msg["z"]))
            face = int(msg.get("face", 1))
            hit = [float(v) for v in (msg.get("hit") or (c[0] + 0.5, c[1] + 1.0, c[2] + 0.5))]
        except (KeyError, TypeError, ValueError):
            return
        if len(hit) != 3 or not all(math.isfinite(v) for v in hit) or not self.s._reach_ok(*c):
            return
        n = self.wake_item(held, p.pos)
        if n is None:
            return
        k = MC.KIND_OF.get(self.s.world.get(*c) or 0)
        if k is not None and not n.ad.get("rig"):
            own = (self.machine_at(*c)[1] or {}).get("own")
            why = self.mount(n, c, k, by=p.id, willing=k in ("android_rack",) and AP.trusts(n, p.id))
            if why:
                return self.notify(conn, why)
            if own and own != p.id and n.ad.get("own") == p.id:
                n.ad["own"] = p.id                       # (still theirs, in somebody else's machine)
        else:
            nrm = [(0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1), (-1, 0, 0), (1, 0, 0)][face if 0 <= face < 6 else 1]
            at = [hit[i] + nrm[i] * (0.26 if nrm[1] == 0 else 0.02) for i in range(3)]
            if nrm[1] < 0:
                at[1] = hit[1] - 0.5
            if nav.embedded(self.s.world, at) and self._solid(at):
                return self.notify(conn, "There's no room there.")
            self.put(n, at, by=p.id, how="placed", yaw=_yaw_to(at, p.pos), upright=nrm[1] > 0)
        i = p.hotbar
        if p.inv.slots[i] is held or (p.inv.slots[i] or {}).get("aid") == n.id:
            p.inv.slots[i] = None
        self.s.push_inventory(conn)

    def _solid(self, at):
        b = self.s.world.get(int(math.floor(at[0])), int(math.floor(at[1])), int(math.floor(at[2])))
        return bool(b) and B.SOLID[b] and B.SHAPE[b] in ("cube", "station")

    def reconcile(self, now):
        """Every head that is an item is where its person thinks it is - and every part and head that came from nowhere in
        particular (the palette, a recipe) becomes something in particular."""
        p, mgr = self.s.player, self.mgr
        have, dirty = {}, False
        for lst in (p.inv.slots, p.grid):
            for i, it in enumerate(lst):
                if not it or it.get("k") not in (HEAD, PART):
                    continue
                if it["k"] == PART:
                    if not P.ok(it.get("ap")):
                        new = P.item(MK.loose_part(self.rng, wealth=0.9, year=self.year()))
                        lst[i], dirty = new, True
                    continue
                n = self.wake_item(it, p.pos)
                if n is None:
                    continue
                if n.id in have or not n.ad.get("carried"):
                    lst[i], dirty = None, True             # (a copy, or a leftover: there is only one of anybody, and they are elsewhere)
                    continue
                have[n.id] = (lst, i)
                if n.ad.get("carried") != p.id:
                    n.ad["carried"] = p.id
                    n.ad["c_t"] = round(now, 1)
                    n.ad.pop("box", None)
                    self.settle(n)
                    dirty = True
                if "look" not in it or not P.ok(it.get("ap")):
                    lst[i], dirty = self.item_of(n), True
        for n in [x for x in mgr.active.values() if is_android(x) and x.ad.get("carried")]:
            who = n.ad["carried"]
            if who == p.id and n.id not in have:
                self._where_did_it_go(n, now)
            elif who == "box":
                self._check_box(n, now)
            elif who not in (p.id, "box"):
                o = mgr.active.get(who)
                if o is not None and not any(it and it.get("aid") == n.id for it in o.inv.slots):
                    self._where_did_it_go(n, now)
                elif o is None and not (mgr.index.get(who) or {}).get("alive"):
                    self.put(n, n.pos, how="dropped")
        # ...and what the people near the player have about them
        for o in list(mgr.active.values()):
            if o.inv is None or is_android(o) and o.thing:
                continue
            for i, it in enumerate(o.inv.slots):
                if it and it.get("k") == HEAD:
                    n = self.wake_item(it, o.pos)
                    if n is not None and n.ad.get("carried") != o.id and not n.ad.get("at"):
                        n.ad["carried"] = o.id
                        n.ad["c_t"] = round(now, 1)
                        self.settle(n)
        if dirty:
            self.s.push_inventory()

    def _where_did_it_go(self, n, now):
        """Its item left the player's hands some way this file did not see: a chest, somebody's arms - or nowhere."""
        p, mgr = self.s.player, self.mgr
        op = p.open or {}
        if op.get("kind") == "container":
            t = self.s.world.get_tile(*op["pos"])
            if t and any(it and it.get("aid") == n.id for it in t.get("inv") or ()):
                n.ad["carried"], n.ad["box"] = "box", list(op["pos"])
                n.pos = [op["pos"][0] + 0.5, op["pos"][1] + 0.3, op["pos"][2] + 0.5]
                self.settle(n)
                AP.say(mgr, n, "in_bag", force=True)
                n.mind.feel("fear", 0.5 * (1.2 - n.stats.get("courage", .5)), p.id, "it's dark and the lid is shut", None, now)
                self._sync(n)
                return
        for o in mgr.active.values():
            if o is not n and any(it and it.get("aid") == n.id for it in o.inv.slots):
                n.ad["carried"] = o.id
                self.settle(n)
                return
        self.put(n, [p.pos[0], p.pos[1] + 0.4, p.pos[2]], how="dropped")

    def _check_box(self, n, now):
        c = n.ad.get("box")
        if not c:
            return self.put(n, n.pos, how="dropped")
        if self.s.world.get_chunk(c[0] >> 4, c[2] >> 4) is None:
            return
        t = self.s.world.get_tile(*c)
        if t and any(it and it.get("aid") == n.id for it in t.get("inv") or ()):
            return
        self.put(n, [c[0] + 0.5, c[1] + 0.6, c[2] + 0.5], how="dropped")

    def _carry(self, now):
        """Whoever is carried goes where their carrier goes."""
        from . import hooks as AH
        p, mgr = self.s.player, self.mgr
        hand = p.held()
        for n in list(mgr.active.values()):
            if not is_android(n) or not n.ad.get("carried"):
                continue
            who = n.ad["carried"]
            if who == p.id:
                fx, fz = -math.sin(p.yaw), -math.cos(p.yaw)
                n.pos = [p.pos[0] + fx * 0.45, p.pos[1] + 1.05, p.pos[2] + fz * 0.45]
                n.yaw = p.yaw
                dark = not (hand and hand.get("aid") == n.id)      # (what is not in the hand is in the bag, a lantern like the rest)
                was = bool(n.ad.get("dark"))
                if dark != was:
                    n.ad["dark"] = dark
                    if dark:
                        n.ad.pop("up", None)                      # (nobody has hold of the string)
                    if now - n.ad.get("c_t", 0) > 2.0 and self.rng.random() < 0.8:
                        AP.say(mgr, n, "in_bag" if dark else "out_bag")
                    n.d["aware"] = {}
            elif who != "box":
                o = mgr.active.get(who)
                if o is None:
                    continue
                fx, fz = -math.sin(o.yaw), -math.cos(o.yaw)
                n.pos = [o.pos[0] + fx * 0.4, o.pos[1] + 1.0, o.pos[2] + fz * 0.4]
                n.yaw = o.yaw
                n.ad["dark"] = not AH.shown(mgr, o, n)

    # ------------------------------------------------------------------ kicked, thrown, rolling
    def kick(self, by, n, power=1.0, yaw=None, line=True):
        """Sent along the ground (or into the air) by somebody's foot."""
        if n.ad.get("at") or n.ad.get("carried") or n.ad.get("pl") or not n.thing:
            return False
        m = 1.0 if n.form() == "head" else 0.4 if n.form() != "cube" else 0.25
        m *= {"labor": 0.6, "tracked": 0.7, "nandroid": 1.15, "errand": 1.2}.get(n.ad["cls"], 1.0)
        yaw = self.s.player.yaw if yaw is None else yaw
        a = yaw + self.rng.gauss(0.0, 0.12)
        sp = (3.0 + 7.0 * power) * m
        n.vel = [-math.sin(a) * sp, (1.2 + 3.4 * power) * m, -math.cos(a) * sp]
        n.on_ground = False
        n._still = None
        now = self.now()
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "kick", "id": n.id, "pos": [round(v, 2) for v in n.pos], "k": round(power, 2),
                              "cls": n.part("head")["c"]})
        self.mgr.hear_noise(n.pos, 0.3 + 0.4 * power, "work", by)
        self.counts["kicked"] += 1
        if power > 0.3:
            ev = n.body.hit("head", 2.0 + 4.0 * power, "blunt", by, self.rng, now=now)
            n.body.sensations = []
            if "spark" in ev:
                self.look_changed(n)
            if "dark" in ev:
                self.went_dark(n)
        if line and not n.body.unconscious:
            AP.kicked(self.mgr, n, by, power, now)
            self.wits.kin(n, by, now, "kicking somebody's head")
        return True

    def boot(self, tid, now):
        """The player's bare-handed attack on a head lying there: a kick.  False: it is nothing to kick."""
        n = self.person(tid)
        p = self.s.player
        if n is None or not n.thing or n.ad.get("at") or n.ad.get("carried") or n.ad.get("pl") or math.dist(n.pos, p.pos) > 3.2:
            return False
        own = n.ad.get("own")
        if n.ad.get("rig") and self.rigs.kicked(n, now):
            return True
        self.kick(p.id, n, 0.95 if p.sprint else 0.7 if not p.crouch else 0.3)
        if own not in (None, p.id) or K.CLASS[n.ad["cls"]]["feel"] > 0.8:
            self.mgr.witness(n.pos, "cruelty", p.id, n.id)
        return True

    def _roll(self, n, dt, now):
        """A head is a ball that would rather not be: it bounces, rolls, slows and comes to rest on some side of its face."""
        sp = math.hypot(n.vel[0], n.vel[2])
        head = n.form() == "head" and not n.ad.get("rig")              # (in a lantern it does not roll)
        if n.on_ground and sp < 0.02 and getattr(n, "_still", None) is not None:
            if int(now * 2) % 4 == 0:                    # (the ground may have been taken away)
                p, v, og, _ = nav.move_entity(self.s.world, n.pos, [0.0, -0.5, 0.0], dt, w=R, h=2 * R)
                if not og:
                    n.on_ground, n._still = False, None
            return
        old = list(n.vel)
        pos, vel, og, hit = nav.move_entity(self.s.world, n.pos, n.vel, dt, w=R if head else 0.24, h=2 * R if head else 0.62, step=0.13 if sp > 1.2 else 0.0)
        for ax in (0, 2):
            if hit and vel[ax] == 0.0 and abs(old[ax]) > 0.4:
                vel[ax] = -0.42 * old[ax]
                if abs(old[ax]) > 3.0:
                    self._knock(n, abs(old[ax]), now)
        if og and old[1] < -2.2:
            vel[1] = -0.34 * old[1] if head else 0.0
            if old[1] < -6.5:
                self._knock(n, abs(old[1]), now)
            og = vel[1] <= 0.6
            if og:
                vel[1] = 0.0
        if og:
            f = (2.6 if head else 9.0) * dt
            s2 = math.hypot(vel[0], vel[2])
            k = max(0.0, s2 - f) / s2 if s2 > 1e-4 else 0.0
            vel[0] *= k
            vel[2] *= k
        n.pos, n.vel, n.on_ground = pos, vel, og
        moved = math.hypot(vel[0], vel[2])
        n._roll_d = getattr(n, "_roll_d", 0.0) + moved * dt
        if og and moved < 0.12:
            n.vel = [0.0, 0.0, 0.0]
            if getattr(n, "_still", None) is None:
                n._still = now
                if n._roll_d > 0.35 and head:
                    # which way up is luck
                    r = self.rng.random()
                    n.tilt = [0.0, 0.0] if r < 0.24 else [0.0, self.rng.choice((-1.5, 1.5))] if r < 0.66 else [-1.35, self.rng.uniform(-.3, .3)] if r < 0.9 \
                        else [1.35, self.rng.uniform(-.3, .3)]
                    n.yaw += self.rng.uniform(-math.pi, math.pi)
                elif not head and n._roll_d > 0.2 and not n.ad.get("rig"):
                    n.tilt = [self.rng.choice((-1.45, 1.45)), 0.0]
                n._roll_d = 0.0
                n.retune()
                self._sync(n)

    def _knock(self, n, v, now):
        """It came down, or up against something, hard enough to hear."""
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "clonk", "id": n.id, "pos": [round(x, 2) for x in n.pos], "k": round(min(1.0, v / 12.0), 2),
                              "cls": n.part("head")["c"]})
        self.mgr.hear_noise(n.pos, min(0.6, v / 16.0), "work", n.id)
        if v > 9.0:
            ev = n.body.hit("head", (v - 7.0) * 1.6, "fall", getattr(n, "_by", None), self.rng, now=now)
            if "spark" in ev:
                self.look_changed(n)
            if "dark" in ev:
                self.went_dark(n)

    def went_dark(self, n):
        """Its head is broken: nobody answers until a factory has opened it up."""
        n.ad["off"] = False
        self.s.notify("death", PN.say("%s has gone dark. The head is broken; a factory might bring [them] back.", n) % n.d["first"])
        self.look_changed(n)
        self._sync(n)

    def nudge(self, dt):
        """The player's feet: a loose head they walk into goes ahead of them."""
        p = self.s.player
        last = getattr(self, "_p_last", None)
        self._p_last = list(p.pos)
        if last is None or not p.body.alive or p.flying:
            return
        vx, vz = (p.pos[0] - last[0]) / dt, (p.pos[2] - last[2]) / dt
        sp = math.hypot(vx, vz)
        if sp < 0.6 or sp > 30.0:
            return
        now = self.now()
        for n in self.mgr.active.values():
            if not is_android(n) or not n.thing or n.ad.get("at") or n.ad.get("carried") or abs(n.pos[1] - p.pos[1]) > 0.7:
                continue
            dx, dz = n.pos[0] - p.pos[0], n.pos[2] - p.pos[2]
            d = math.hypot(dx, dz)
            if d > 0.52 or (dx * vx + dz * vz) <= 0 or now < getattr(n, "_nudge_t", 0.0):
                continue
            n._nudge_t = now + 0.35
            if n.ad.get("rig"):
                self.rigs.trodden(n, now)
                continue
            run = p.sprint and sp > 4.5
            if run:
                self.kick(p.id, n, 0.45, math.atan2(-vx, -vz))
            elif n.form() == "head":
                k = 1.15 if not p.crouch else 0.6
                n.vel = [vx * k, 0.6, vz * k]
                n.on_ground, n._still = False, None
                if self.rng.random() < 0.3:
                    AP.kicked(self.mgr, n, p.id, 0.1, now)

    # ------------------------------------------------------------------ every tick
    def step(self, dt):
        now = self.now()
        self.timer += dt
        self.t2 += dt
        try:
            self._carry(now)
            self.nudge(dt)
        except Exception:
            errors.report("androids: carried and kicked")
        if self.timer >= 1.0:
            self.timer = 0.0
            self.rounds += [("where every head is", lambda: self.reconcile(self.now())), ("bringing androids into the world", self._activate_steps),
                            ("a town's androids", self._people_towns), ("bins", self._bins_step), ("what runs out of them", lambda: self._drip(self.now()))]
        self.few = TURNS.few(dt)
        while self.job or self.rounds:
            what, fn = self.job or self.rounds.pop(0)
            try:
                if self.job is None:
                    fn = fn()
                if fn is not None and hasattr(fn, "__next__"):               # (one that takes several steps)
                    self.job = (what, fn)
                    if next(fn, self) is self:
                        self.job = None
            except Exception:
                self.job = None
                errors.report("androids: " + what)
            if self.few:
                break                                                        # (one of them a step)
        if self.t2 >= 0.5:
            self.t2 = 0.0
            try:
                self.menu.refresh()
            except Exception:
                errors.report("androids: the open window")
        for what, fn in (("the works", lambda: self.works.step(dt)), ("the plants", lambda: self.plants.step(dt)), ("the places they keep", lambda: self.places.step(dt, now)), ("what they notice", lambda: self.wits.step(dt, now)),
                         ("what the machines do by themselves", lambda: self.devices.step(dt, now)), ("the yard machines", lambda: self.errands.step(dt, now)),
                         ("what is carried", lambda: self.rigs.step(dt, now)), ("the two of them", lambda: self.kin.step(dt, now))):
            try:
                fn()
            except Exception:
                errors.report("androids: " + what)

    def _drip(self, now):
        """A line that has been cut: coolant on the floor wherever they go, until it is crimped (sim/stains.py keeps it)."""
        from ..sim import stains as ST
        for n in self.mgr.active.values():
            if is_android(n) and n.body.leak > 0.12 and n.body.coolant > 0.05 and not n.ad.get("carried") and self.mgr.rng.random() < 0.25 + 0.4 * n.body.leak:
                a = self.mgr.rng.uniform(0.0, 6.28)
                self.s.stains._put(ST.DROPS, n.pos[0] + math.sin(a) * 0.18, n.pos[1], n.pos[2] + math.cos(a) * 0.18, now, ST.COOLANT, n.id, ml=2.0 + 5.0 * n.body.leak, r=0.12 + 0.05 * n.body.leak, a=a)

    def _activate(self):
        few, self.few = self.few, False
        for _ in self._activate_steps():
            pass
        self.few = few

    def _activate_steps(self):
        """Who has come near enough to be there: into the world with them.  (yield: here the rest may wait for the next step.)"""
        p, mgr = self.s.player, self.mgr
        near, whole, things, lined = [], 0, 0, 0
        for n in mgr.active.values():
            if is_android(n) and not n.d.get("party") and n.ad.get("carried") != p.id:
                if n.ad.get("pl"):
                    lined += 1
                elif n.thing:
                    things += 1
                else:
                    whole += 1
        px, pz, index, active = p.pos[0], p.pos[2], mgr.index, mgr.active
        for k, aid in enumerate(list(self.ids), 1):
            if self.few and k % 900 == 0:
                yield
            sm = index.get(aid)
            pos = sm.get("pos") if sm is not None else None
            if not pos or not -WAKE_R < pos[0] - px < WAKE_R:         # (thousands of them in the world, a few dozen of them here)
                continue
            if aid in active or not sm.get("alive") or sm.get("state") == "capsule" or sm.get("unlaid"):
                continue
            d = math.hypot(pos[0] - px, pos[2] - pz)
            if d < WAKE_R:
                near.append((d, aid, bool(sm.get("thing"))))
        near.sort()
        brought = 0
        for d, aid, th in near:
            if self.few and (brought >= 2 or aid in active or aid not in index):
                if brought >= 2:
                    brought = 0
                    yield
                if aid in active or aid not in index:
                    continue
            line = (mgr.index[aid] or {}).get("inp")
            if line:
                if lined >= self.plants.MAX_AWAKE or d > 46.0:
                    continue
            elif (things if th else whole) >= (MAX_THINGS if th else MAX_WHOLE):
                continue
            cr = (mgr.index[aid] or {}).get("carrier")
            if cr and cr != p.id and cr != "box" and cr not in mgr.active:
                continue                                  # (they come into view with whoever has them)
            at = None
            if (mgr.index[aid] or {}).get("beat"):
                at = self._on_its_round(aid)
            if self.bring(aid, at=at) is not None:
                brought += 1
                if line:
                    lined += 1
                elif th:
                    things += 1
                else:
                    whole += 1

    def _on_its_round(self, aid):
        """One with a round of its own (rounds.py) is somewhere along it when it comes into view, not where it was last seen: out of
        sight of the player, or where it was."""
        rec = self.mgr.load_record(aid)
        if rec and self.mgr.now() - float((rec.get("android") or {}).get("seen", -1e9)) < 30.0:
            return None                                                      # (it was in sight a moment ago - or the game was saved and opened again: where it stood)
        q = RD.where(rec, self.mgr.now()) if rec else None
        p = self.s.player.pos
        if q is None or math.hypot(q[0] - p[0], q[2] - p[2]) < 18.0 or math.hypot(q[0] - p[0], q[2] - p[2]) > WAKE_R + 24.0 or (int(q[0]) >> 4, int(q[2]) >> 4) not in self.s.world.chunks:
            return None
        c = RD.on_its_ground(self.s.world, q, RD.WORKS[rec["android"].get("round", "sweep")][2])
        return [c[0] + 0.5, c[1] + 0.02, c[2] + 0.5] if c else None

    def _people_towns(self):
        """A town that is to have androids and has not been given them yet (its buildings must have been planned): one a second."""
        from . import populate
        reg = self.s.townreg
        for t in self.s.towns:
            if not t.get("androids") or t["id"] in self.towns or t.get("ruin") or t["id"] not in reg.buildings:
                continue
            if not any(e.get("status") == "built" for e in reg.buildings.get(t["id"], ())):
                self.towns[t["id"]] = {"n": 0, "t": round(self.now(), 1)}
                continue
            populate.town(self, t)
            break

    def genesis(self, only=None):
        """World creation: every town that has any gets its androids (towns not woken yet get theirs when they are)."""
        from . import populate
        for t in self.s.towns:
            if t.get("androids") and t["id"] not in self.towns and (only is None or t["id"] in only) and t["id"] in self.s.townreg.buildings:
                try:
                    populate.town(self, t)
                except Exception:
                    errors.report("androids: peopling %s" % t.get("name"))
                    self.towns.setdefault(t["id"], {"n": 0, "t": 0.0})

    def _sync(self, n):
        """Its line in the index now (where, what shape), and its record."""
        sm = self.mgr.index.get(n.id)
        if sm is None:
            return
        self.mgr.sync_record(n)
        self._flag(sm, n)

    def _flag(self, sm, n):
        sm["andr"] = 1
        sm["thing"] = bool(n.thing)
        c = n.ad.get("carried")
        if c:
            sm["carrier"] = c
        else:
            sm.pop("carrier", None)
        sm["pos"], sm["pos_valid"] = [round(v, 3) for v in n.pos], True

    def _bins_step(self):
        """What a bin, a rail or a heap near the player shows changes as things go in and out of it."""
        p = self.s.player
        w = self.s.world
        for c in list(self._bins):
            if abs(c[0] - p.pos[0]) > 48 or abs(c[2] - p.pos[2]) > 48:
                continue
            t = w.get_tile(*c)
            if not t or not t.get("bin"):
                self._bins.pop(c, None)
                continue
            sig = bin_looks(t)
            if sig != self._bins[c]:
                self._bins[c] = sig
                w.update_tile(c[0], c[1], c[2], t)

    def bin_seen(self, c, t):
        self._bins[tuple(c)] = bin_looks(t)

    # ------------------------------------------------------------------ somebody who is a thing for now
    def update(self, n, dt, gh, now):
        """Called first thing in every android's update (hooks.py).  True: that was all of it; False: it is on its feet, and the
        NPC manager and its brain carry on."""
        if n.speech and (now - n.speech_t > 6.0 or n.body.unconscious and now - n.speech_t > 2.0 or now < n.speech_t - 3.0):
            n.speech = None                                       # (the last thing it said goes, with the lights on or off)
        if n.thing:
            self._thing(n, dt, gh, now)
            return True
        # whole: the ordinary update runs it; this adds what is an android's own
        if now >= getattr(n, "next_self", 0.0):
            last = getattr(n, "self_t", now)
            n.self_t, n.next_self = now, now + 5.0 + self.rng.random() * 2.0
            AP.tick_self(self.mgr, n, now, now - last)
            if self.rng.random() < 0.1:
                AP.muse(self.mgr, n, self.rng, now)
            self._warn_low(n, now)
            dock = self._dock_near(n)
            if bool(n.ad.get("wired")) != dock:
                n.ad["wired"] = dock
        was = getattr(n, "_dark", False)
        dark = n.body.unconscious
        if dark != was:
            n._dark = dark
            if dark and n.body.charge <= 0.01:
                AP.say(self.mgr, n, "dark", force=True)
            if not dark:
                self.menu.came_back(n, now)
            self._sync(n)
        return False

    def _dock_near(self, n):
        x, y, z = int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2]))
        w = self.s.world
        return any(w.get(x, y + k, z) in (B.CHARGE_DOCK, B.ANDROID_POD) for k in (0, -1))

    def _warn_low(self, n, now):
        if n.body.charge < 0.14 and not n.ad.get("wired") and now - getattr(n, "_low_t", -1e9) > 120.0:
            n._low_t = now
            AP.say(self.mgr, n, "low")

    def _thing(self, n, dt, gh, now):
        mgr, b = self.mgr, n.body
        loose = not n.ad.get("at") and not n.ad.get("carried") and not n.ad.get("pl")
        dt_in = TURNS.inside(n, dt, self.s.tick_n, not (b.effects or b.pain > 0.02 or b.reboot > 0 or b.leak > 0 or b.glitch > 0.3 or b.heat > 0.8 or b.charge < 0.02))
        if dt_in:
            env = getattr(n, "_env", None)
            if env is None or now >= getattr(n, "_env_t", 0.0):
                env = n._env = dict(self.s.weather.env_at(n.pos))
                n._env_t = now + 2.0
                if n.ad.get("dark") or n.ad.get("carried") == "box":
                    env["wet"] = 0.0
            env["exertion"] = 0.0
        for e in b.tick(dt_in * self.s.clock.scale, env, gh if dt_in == dt else gh * (dt_in / dt)) if dt_in else ():
            if e == "faint":
                if b.charge <= 0.01:
                    AP.say(mgr, n, "dark", force=True)
                n.speech = None
                self._item_show(n)
            elif e == "wake":
                AP.say(mgr, n, "wake", force=True)
                self.menu.came_back(n, now)
                self._item_show(n)
        if dt_in:
            n.mind.decay(dt_in)
        if loose:
            self._roll(n, dt, now)
        n.anim = "head"
        if b.unconscious:
            n.expression, n.look = ("neutral", 0.0), None
            b.sensations = []
            return
        if now >= getattr(n, "next_self", 0.0):
            last = getattr(n, "self_t", now)
            n.self_t, n.next_self = now, now + 5.0 + self.rng.random() * 2.0
            AP.tick_self(mgr, n, now, now - last)
            alone = not any(pc.get("kind") == "person" for pc in n.percepts)
            n.mind.tick_needs(max(0.0, now - last) * self.s.clock.scale / 50.0, {"extravert": n.tags.get("outgoing", 0) > .4, "socialising": not alone})
            n.mind.intents.tick(now, max(0.0, now - last) * self.s.clock.scale / 50.0)
            if self.rng.random() < 0.13:
                AP.muse(mgr, n, self.rng, now)
            self._warn_low(n, now)
        blind = n.ad.get("dark") or n.ad.get("carried") == "box" or n.tilt[0] > 1.0 or bool(n.ad.get("blind"))
        if now >= n.next_perceive and (mgr.looks > 0 or now - n.next_perceive > 0.4):
            n.next_perceive = now + 1.0
            if n.moment is None:
                n.moment = mgr._moment(n)
                n.next_perceive += n.moment % 1.0          # (not all of the heads on a shelf at once: npcs._moment)
            if blind:
                n.percepts, n.d["aware"] = [], {}
            else:
                mgr._perceive(n, now)
            self._gaze(n, now, blind)
        mgr._feel_all(n, now)
        if now >= getattr(n, "next_word", now + 1.0):
            n.next_word = now + self._chatter(n, now, blind)
        elif not hasattr(n, "next_word"):
            n.next_word = now + self.rng.uniform(2.0, 9.0)
        n.expression = n.mind.expression()
        if n.speech and now - n.speech_t > 6:
            n.speech = None

    def _gaze(self, n, now, blind):
        """Only the eyes move: to whoever is nearest, whoever spoke, a noise - or off, at nothing."""
        if blind:
            n.look = None
            return
        ppl = [pc for pc in n.percepts if pc.get("kind") in ("person", "weapon_aimed") and pc["dist"] < 10.0]
        if n.ad.get("carried") == self.s.player.id:
            n.look = ("ent", self.s.player.id) if self.rng.random() < 0.6 else ("yaw", n.yaw + self.rng.uniform(-0.8, 0.8))
        elif ppl and self.rng.random() < 0.85:
            pc = min(ppl, key=lambda q: q["dist"])
            n.look = ("ent", pc["id"])
        elif self.rng.random() < 0.5:
            n.look = ("yaw", n.yaw + self.rng.uniform(-0.9, 0.9))
        n.look_t = now

    PITCH = {"head_sign": (9.0, 22.0), "head_jukebox": (24.0, 60.0), "head_vendor": (18.0, 45.0), "head_turnstile": (10.0, 30.0), "head_teller": (12.0, 30.0), "head_arcade": (14.0, 36.0), "head_striker": (12.0, 28.0),
             "head_beer": (20.0, 50.0), "head_press": (18.0, 44.0), "head_cradle": (30.0, 70.0), "head_vane": (30.0, 80.0)}
    MOUNT_KEY = {"head_lamp": "lamp", "cortex_terminal": "terminal", "cortex_server": "terminal", "head_turnstile": "gate", "head_intercom": "gate",
                 "head_jukebox": "jukebox", "head_scarecrow": "scarecrow", "head_plinth": "trophy", "head_harness": "trophy", "head_vendor": "vendor",
                 "head_sign": "vendor", "android_rack": "rack"}

    def _mount_key(self, m):
        return "m_" + m if "m_" + m in X.L else self.MOUNT_KEY.get(m, "greet_mount")

    def _mount_kw(self, n, m):
        if m == "head_clock":
            from .devices import hour_words
            h = hour_words(self.mgr.hour())
            return {"hour": h, "Hour": h[:1].upper() + h[1:]}
        if m == "head_vane":
            from .devices import way
            w = self.s.weather.sample(n.pos[0], n.pos[2])["wind"]
            return {"wind": way(-w[0], -w[1])}
        if m == "head_understudy":
            a = (n.ad.get("as") or {}).get("first") or "nobody in particular"
            return {"as": a, "As": a}
        if m == "head_numbers":
            return {"num": self.devices.spoken(self.devices.number_of(n, self.now())[0])}
        if m == "head_litany":
            from .dark import num
            return {"n": num(len(self.devices.beads(n)))}
        if m == "head_overseer":
            return {"n": str(int((self.fix.get(tuple(n.ad["at"]["p"])) or {}).get("made", 0)))}
        if m == "head_pawn":
            return {"n": str(max(4, 260 - int(20 * ((self.fix.get(tuple(n.ad["at"]["p"])) or {}).get("notch") or 0))))}
        return {}

    def _chatter(self, n, now, blind):
        """What it says of its own accord, and how long until the next time it might (seconds)."""
        mgr, rng = self.mgr, self.rng
        p = self.s.player
        if n.speech or mgr.engaged.get(n.id, 0) > now:
            return rng.uniform(4.0, 9.0)
        if n.ad.get("pl"):
            return self.plants.chatter(n, now, blind)
        if n.form() == "cube" and rng.random() < 0.7:
            AP.say(mgr, n, "p_cube")
            return rng.uniform(16.0, 50.0)
        talky = 0.5 + n.tags.get("outgoing", 0) * 0.6 - n.tags.get("shy", 0) * 0.25 + K.CLASS[n.ad["cls"]]["show"] * 0.3
        if n.ad.get("carried"):
            if blind:
                AP.say(mgr, n, "in_bag", 0.7)
                return rng.uniform(45.0, 130.0) / talky
            AP.say(mgr, n, "carried", 0.8, steps=rng.randint(40, 900), dir=("north", "west", "south", "east")[int(((p.yaw + math.pi / 4) % math.tau) / (math.pi / 2)) % 4])
            return rng.uniform(22.0, 70.0) / talky
        near = sorted((pc for pc in n.percepts if pc.get("kind") == "person" and pc["dist"] < 9.0), key=lambda pc: pc["dist"])
        seen = n.d.setdefault("called", {})
        at = n.ad.get("at")
        if near:
            pc = near[0]
            fresh = now - seen.get(pc["id"], -1e9) > 180.0
            if fresh and pc["dist"] < 6.5:
                seen[pc["id"]] = round(now, 1)
                if len(seen) > 20:
                    for k in sorted(seen, key=seen.get)[:10]:
                        seen.pop(k, None)
                n.look = ("ent", pc["id"])
                who = mgr.name_of(pc["id"]) if n.mind.rel.get(pc["id"], {}).get("familiarity", 0) > 0.15 else "you"
                if at:
                    key = "shelf" if at["m"] == "android_rack" and n.ad.get("role") == "sale" else self._mount_key(at["m"])
                    AP.say(mgr, n, key if rng.random() < 0.7 else "greet_mount", 0.9, who=who, place=KIND_NAME.get(at["m"], "machine").lower(), **self._mount_kw(n, at["m"]))
                    if at["m"] in ("head_turnstile", "head_intercom"):
                        self._log_visitor(at, pc, now)
                else:
                    AP.say(mgr, n, "call_out" if rng.random() < 0.65 else "greet_head", 0.95, who=who)
                return rng.uniform(7.0, 18.0) / talky
        if at and at["m"] in self.PITCH and near:
            lo, hi = self.PITCH[at["m"]]
            AP.say(mgr, n, self._mount_key(at["m"]), 0.8, place=KIND_NAME.get(at["m"], "machine").lower(), **self._mount_kw(n, at["m"]))
            if at["m"] == "head_jukebox":
                self.menu.sing(n, None)
            return rng.uniform(lo, hi) / talky
        # nobody about: the others on the shelf, or itself
        o = next((x for x in mgr.active.values() if x is not n and is_android(x) and x.thing and not x.body.unconscious and not x.ad.get("dark")
                  and math.dist(x.pos, n.pos) < 4.0), None)
        if o is not None and rng.random() < 0.6 * talky:
            AP.say(mgr, n, rng.choice(("idle", "kin_hurt" if o.body.health() < 0.5 else "idle", "about_work" if at else "idle")))
            o.next_word = min(getattr(o, "next_word", now + 9.0), now + rng.uniform(3.0, 5.0))
            n.mind.needs["social"] = min(1.0, n.mind.needs["social"] + 0.03)
            return rng.uniform(25.0, 80.0) / talky
        if rng.random() < 0.25 * talky:
            AP.say(mgr, n, "idle")
        return rng.uniform(30.0, 90.0) / talky

    def _log_visitor(self, at, pc, now):
        c = tuple(at["p"])
        k, t = self.machine_at(*c)
        if k is None:
            return
        f = self.fix.get(c)
        if f is not None:
            f.setdefault("log", []).append([round(now, 1), self.mgr.name_of(pc["id"])])
            del f["log"][:-12]

    # ------------------------------------------------------------------ parts on and off (menu.py asks; people.py too)
    def _spill(self, n):
        """A head on its own keeps two small things; the rest was in the body."""
        out = [it for it in n.inv.slots[2:] if it]
        n.inv.slots[2:] = [None] * (n.inv.size - 2)
        for it in out:
            self.s.entities.drop(it, (n.pos[0], n.pos[1] + 0.5, n.pos[2]), owner=None if n.ad.get("own") == self.s.player.id else n.id)

    def take_off(self, n, slot, by=None, consent=True, quiet=False):
        """A limb off the torso (the limb loses a quality), or the torso off the head (the torso does, and keeps its limbs).
        Returns the part, or None."""
        now = self.now()
        t = n.part("torso")
        if n.ad.get("cube"):
            return None                                       # (what is a cube has no joints left to turn)
        if slot == "torso":
            if t is None:
                return None
            P.degrade(t)
            n.ad["parts"]["torso"] = None
            part = t
            self._spill(n)
            if not n.can_wear():
                keep = n._hat_only()
                for s, it in list((n.outfit or {}).items()):
                    if s not in keep:
                        self.s.entities.drop(it, (n.pos[0], n.pos[1] + 0.5, n.pos[2]), owner=None)
                n.outfit = keep
        elif slot in LIMBS and t is not None:
            part = P.detach(t, slot)
        else:
            return None
        if part is None:
            return None
        n.body.last_react = None
        self.rebuilt(n)
        if not quiet:
            AP.removed(self.mgr, n, slot, part, by, consent, now)
            if not consent:
                self.wits.kin(n, by, now, "taking %s to pieces" % n.d["first"])
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "off", "id": n.id, "slot": slot, "pos": [round(v, 2) for v in n.pos], "cls": part["c"]})
        self.mgr.hear_noise(n.pos, 0.35, "work", by)
        return part

    def fit(self, n, slot, part, by=None, quiet=False):
        """A part on.  Returns "" or why not."""
        if not P.ok(part) or part["s"] != slot:
            return "That doesn't go there."
        if n.ad.get("cube"):
            return "There is nowhere on a cube to fasten it."
        if part["q"] <= 0:
            return "It is broken: a factory has to mend it before it will hold."
        if n.ad.get("rig"):
            return "Take %s out of the %s first." % (n.d["first"], self.rigs.label(n))
        t = n.part("torso")
        if slot == "torso":
            if t is not None:
                return "There is a body there already."
            n.ad["parts"]["torso"] = part
        else:
            if t is None:
                return "There is no body to fasten it to."
            why = P.attach(t, slot, part)
            if why:
                return why
        self.rebuilt(n)
        AP.fitted(self.mgr, n, slot, by, self.now(), quiet)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "on", "id": n.id, "slot": slot, "pos": [round(v, 2) for v in n.pos], "cls": part["c"]})
        self.mgr.hear_noise(n.pos, 0.35, "work", by)
        self.counts["fitted"] += 1
        return ""

    def rebuilt(self, n):
        """After anything went on or came off: the shape it is in now decides what it can be - carried, walking, lying there."""
        p = self.s.player
        was = getattr(n, "_form", None)
        n.retune()
        n._form = n.form()
        if n.ad.get("carried") == p.id and not n.carryable():
            # too much of them to hold now: down on their own feet (or their side) in front of whoever was holding them
            for lst in (p.inv.slots, p.grid):
                for i, it in enumerate(lst):
                    if it and it.get("aid") == n.id:
                        lst[i] = None
            fx, fz = -math.sin(p.yaw), -math.cos(p.yaw)
            self.stand(n, [p.pos[0] + fx * 1.1, p.pos[1] + 0.05, p.pos[2] + fz * 1.1])
            self.s.push_inventory()
        elif n.ad.get("at") and n.form() != "head":
            self.unmount(n)
            self.stand(n, n.pos)
        elif n.form() == "whole" and was != "whole" and not n.thing:
            self.stand(n, n.pos)
        else:
            if n.thing and was == "whole":
                n._still, n.on_ground = None, False
                n.vel = [self.rng.uniform(-.6, .6), 1.2, self.rng.uniform(-.6, .6)]
                n.pos = [n.pos[0], n.pos[1] + (0.9 if n.form() == "head" else 0.3), n.pos[2]]
                n._roll_d = 0.5
            self.settle(n)
        self.look_changed(n)
        self._sync(n)

    def stand(self, n, pos):
        """On its own two feet (or one, or its hands, or tracks) at the nearest place there is room."""
        n.ad["carried"] = None
        if n.ad.get("pl"):
            self.plants.let_go(n)
        for k in ("dark", "box", "c_t"):
            n.ad.pop(k, None)
        w = self.s.world
        c = nav.nearest_standable(w, int(math.floor(pos[0])), int(math.floor(pos[1])), int(math.floor(pos[2])), 3)
        if c:
            n.pos = [c[0] + 0.5, (nav.surface(w, *c) or c[1]) + 0.01, c[2] + 0.5]
        else:
            n.pos = list(pos)
        n.vel, n.fall_start, n.tilt = [0.0, 0.0, 0.0], None, [0.0, 0.0]
        self.settle(n)
        self.look_changed(n)
        self._sync(n)

    def sever(self, n, slot, by=None):
        """A limb struck off (or shaken loose): it lies where it fell, a quality the worse, and is nobody's until picked up."""
        now = self.now()
        t = n.part("torso")
        part = P.detach(t, slot) if t is not None else None
        if part is None:
            return None
        self.rebuilt(n)
        a = self.rng.uniform(0, math.tau)
        self.s.entities.drop(P.item(part), (n.pos[0], n.pos[1] + 0.9, n.pos[2]), (math.cos(a) * 2.4, 3.2, math.sin(a) * 2.4),
                             owner=None if n.ad.get("own") in (None, self.s.player.id) else n.id, delay=0.8)
        self.s.app.broadcast({"t": "fx", "kind": "andr", "a": "sever", "id": n.id, "slot": slot, "pos": [round(v, 2) for v in n.pos], "cls": part["c"]})
        self.mgr.hear_noise(n.pos, 0.6, "work", by)
        AP.severed(self.mgr, n, slot, part, by, now)
        if by:
            self.wits.kin(n, by, now, "breaking %s" % n.d["first"])
        return part

    def unmake(self, n, how="broken up", by=None, quiet=False):
        """The end of one: the lattice itself is gone (a press, a plant's teeth and fire; nothing else does it)."""
        mgr, now = self.mgr, self.now()
        self.unmount(n)
        p = self.s.player
        for lst in (p.inv.slots, p.grid):
            for i, it in enumerate(lst):
                if it and it.get("aid") == n.id:
                    lst[i] = None
        for o in mgr.active.values():
            r = o.mind.rel.get(n.id)
            if o is not n and r and (r.get("like", 0) > 0.4 or is_android(o) and math.dist(o.pos, n.pos) < 12.0):
                o.mind.feel("grief", 0.8 if r.get("like", 0) > 0.4 else 0.5, by, "%s is gone" % n.d["first"], None, now)
                o.mind.remember(now, "death", "%s was %s" % (n.d["first"], how), n.id, None, -1.0, 1.0)
        n.state, n.body.alive, n.body.cause_of_death = "dead", False, how
        AP.hist(n, now, how)
        sm = mgr.index.get(n.id)
        if sm:
            sm.update({"alive": False, "state": "dead", "corpse": None})
        self.ids.discard(n.id)
        mgr.active.pop(n.id, None)
        mgr.brains.pop(n.id, None)
        mgr._write(n.to_json())
        if not quiet:
            self.s.notify("death", "%s is no more: %s." % (n.name, how))
        self.s.hist.log(self.s.clock.year, "death", "%s, an android of %s, was %s." % (n.name, mgr.town_name(n), how), towns=[n.town] if n.town else [], imp=0)

    # ------------------------------------------------------------------ messages
    def on_message(self, conn, msg):
        t = msg.get("t")
        if t == "android_place":
            self.place(conn, msg)
            return True
        if t == "android_held":
            # the head in hand, spoken to: its window (right-click at nothing)
            it = self.s.player.held()
            n = self.person(it.get("aid")) if it and it.get("k") == HEAD else None
            if n is not None:
                self.menu.show(conn, n)
            return True
        if t in ("android_op", "android_close"):
            self.menu.on_message(conn, msg)
            return True
        if t and str(t).startswith("andw_"):
            return self.works.on_message(conn, msg)
        if t and str(t).startswith(("plant_", "intake_", "store_")):
            return self.plants.on_message(conn, msg)
        return False

    def use_item(self, conn, inst, msg=None):
        """A cell, coolant, polish or a shunt used on the android in front of the player."""
        if inst.get("k") in ("memory_vial", "graft", "saints_tear"):
            return self._swallow(conn, inst)
        if inst.get("k") not in ("power_cell", "coolant", "shell_polish", "governor_shunt"):
            return False
        p = self.s.player
        best = None
        for n in self.mgr.active.values():
            if is_android(n) and n.alive:
                d = math.dist(n.pos, p.pos)
                fx, fz = -math.sin(p.yaw), -math.cos(p.yaw)
                dx, dz = n.pos[0] - p.pos[0], n.pos[2] - p.pos[2]
                if n.ad.get("carried") == p.id:
                    d = 0.5 if not n.ad.get("dark") else 9.0
                elif d > 0.7 and (dx * fx + dz * fz) / max(0.01, math.hypot(dx, dz)) < 0.5:
                    continue
                if d < 3.2 and (best is None or d < best[0]):
                    best = (d, n)
        if best is None:
            self.notify(conn, "There's no android near enough to use that on.")
            return True
        self.menu.tend(conn, best[1], inst["k"])
        return True

    def _swallow(self, conn, inst):
        """What comes out of the darker machines, used on oneself (dark.py)."""
        p, k = self.s.player, inst["k"]
        if k == "memory_vial":
            ok = self.devices.drink_memory(conn, inst)
        elif k == "graft":
            ok = self.devices.graft_on(conn, inst)
        else:
            for q in p.body.parts.values():
                q["pain"] *= 0.7
                q["bleed"] *= 0.6
            ok = True
            self.notify(conn, "It tastes of salt and a little of machine oil. You feel looked after. You could not say by whom.")
        if ok:
            for i, it in enumerate(p.inv.slots):
                if it is inst or it and it["k"] == k and (it is inst or it == inst):
                    it["n"] = int(it.get("n", 1)) - 1
                    if it["n"] <= 0:
                        p.inv.slots[i] = None
                    break
            self.s.push_inventory(conn)
        return True

    def http_get(self, path, q):
        if path == "androids":
            idx = self.mgr.index
            return 200, {"n": len(self.ids), "towns": self.towns, "machines": len(self.fix), "active": sum(1 for n in self.mgr.active.values() if is_android(n)),
                         "list": [{"id": a, "name": idx[a]["name"], "town": idx[a].get("town"), "pos": idx[a].get("pos"), "thing": idx[a].get("thing")}
                                  for a in sorted(self.ids) if a in idx][:400], "counts": self.counts}, "json"
        return None


def bin_looks(t):
    """What a bin shows of what is in it."""
    return [it["look"] for it in t.get("inv") or () if it and it.get("look")]


__all__ = ["AndroidManager", "bin_looks", "SLOTS", "SLOT_NAMES", "YEAR0", "AG", "I", "X", "clamp"]
