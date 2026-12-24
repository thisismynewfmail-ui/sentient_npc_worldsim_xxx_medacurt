"""The Hollow's devices of the mind and of labour, its fixtures and its gallery (sentient/hollow/dev_loom.py,
dev_memory.py, dev_organ.py, dev_dynamo.py, dev_maw.py, dev_echo.py, dev_vine.py, dev_fixtures.py, gallery.py):

  1. unit checks on fake hives and crafted records, driving each kind's hooks with real NPCs (a few seconds):
     the Labor Loom's parts, tray and strain (and a game day in one beat); the Memory Loom reading a home town, the towns
     and places she knows, a guild's map, the women she loves (lure profiles: never a man, a child or someone the hive
     already has), a face, marking her read and leaving gaps that come back within days - its filaments resting on her
     hair, no needle, no nosebleed, no head-pain spike - in the world and out of it; the Sorting Maw's search, scan and
     band (a removable band round her left wrist, never a mark, no pain; an older save's glyph gives way to it and any
     glyph fades within three game days of her release, a "scar" read as faded), in the world and out of it;
     the Choir Organ's hoarseness, its chord and a broken chord; the Lumen Dynamo's spin, walkers, collapse and the jam
     (the player jams, only the hive restarts); the Echo Cistern's forced lines and the voice it keeps for the lures; the
     Nutrient Vine's meals and bowls; the Skin Vat remasking a Mask; the rest niche and the dais; the gallery's taste
     within the stand's own ranges and a still, neutral pose;
  2. their tables (CONTROLS 4.4.5-4.4.14): each kind's own panel in a stand-in factory hive, every verb pressed through
     the real guard as the player presses it (the fuzz suite's walker): what it does to the machine and to her, the
     reason it gives when it is not offered, its dials, its way out step by step, and the hive's own hand setting it
     right again;
  3. a smoke world (a 2048 world with hives): a captive walked through the Sorting Maw - her pockets emptied, banded,
     sent on to her first station; a rested captive set on a gallery stand through the stand's own enter_active; the
     devices at work near the player without an error from these modules.

    python tests/test_hollow_work_devices.py [seed] [--unit] [--only loom,...]
                                                  (about a minute; --unit: the unit checks and the tables only)
"""
import json
import os
import random
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

FAILS = []
MINE = {"dev_loom.py", "dev_memory.py", "dev_organ.py", "dev_dynamo.py", "dev_maw.py", "dev_echo.py", "dev_vine.py",
        "dev_fixtures.py", "gallery.py"}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def monitor():
    """What the panel's monotone-safety monitor had to undo or count (CONTROLS 3.10): any entry is a kind's bug."""
    from sentient.hollow import devices as D
    from sentient.hollow import panel as P
    check(not P.MONOTONE and not getattr(D, "GUARDED", None), "the panel's monitor undid nothing and the framework had to "
          "put no body back (%s %s)" % (dict(P.MONOTONE), dict(getattr(D, "GUARDED", None) or {})))


def section(name, t0):
    print("     [%s: %.2f s]" % (name, time.time() - t0))


# ====================================================================== fakes for the unit checks
class FakeApp:
    def __init__(self):
        self.sent = []
        self.settings = {}

    def broadcast(self, m):
        self.sent.append(m)

    def fx(self, kind):
        return [m for m in self.sent if m.get("t") == "fx" and m.get("kind") == kind]


class FakeClock:
    def __init__(self):
        self.t = 5000.0
        self.scale = 1.0


class FakeNPCs:
    def __init__(self):
        self.active, self.index, self.records = {}, {}, {}
        self.loads = 0
        self.said, self.noises = [], []

    def load_record(self, nid):
        if nid in self.active:
            return self.active[nid].to_json()
        self.loads += 1
        r = self.records.get(nid)
        return json.loads(json.dumps(r)) if r is not None else None

    def _write(self, d):
        self.records[d["id"]] = json.loads(json.dumps(d))

    def say(self, n, text):
        self.said.append((n.id, text))

    def hear_noise(self, pos, loud, kind, src):
        self.noises.append((kind, src, loud))

    def name_of(self, nid):
        return (self.index.get(nid) or {}).get("name", nid)


class FakeLogi:
    def __init__(self):
        self.stored = []

    def store(self, hive, items):
        self.stored.extend(items)


class FakeDevices:
    def __init__(self):
        self.touched = []

    def touch(self, dev, now=False):
        dev["v"] = int(dev.get("v", 1)) + 1
        self.touched.append(dev["id"])

    def devices_of(self, hive, kind=None, room=None):
        return [d for d in hive["devices"].values() if kind is None or d["kind"] == kind]


class FakePlayer:
    def __init__(self):
        self.id = "p1"
        self.pos = [0.0, 61.0, 0.0]


class FakeSession:
    def __init__(self):
        self.app = FakeApp()
        self.clock = FakeClock()
        self.npcs = FakeNPCs()
        self.town_by_id = {}
        self.towns = []
        self.explorers = None
        self.player = FakePlayer()
        self.seed = 4242
        self.tick_n = 0
        self.sent = []

    def send(self, conn, m):
        self.sent.append(m)


def fake_h():
    from sentient.hollow.manager import HollowManager

    class FakeH:
        learn_town = HollowManager.learn_town
        log = HollowManager.log
        town = HollowManager.town
        hive_of = HollowManager.hive_of

        def __init__(self):
            self.s = FakeSession()
            self.events = []
            self.hives = {}
            self.logi = FakeLogi()
            self.devices = FakeDevices()

        def now(self):
            return self.s.clock.t

        def deposit(self, hive, items, money=0.0, why="haul"):
            self.logi.store(hive, items)
    return FakeH()


def town(tid, name, x, z, culture="hearth"):
    return {"id": tid, "name": name, "x": x, "z": z, "r": 40, "culture": culture}


def hive_rec(H, hid="h1", **kw):
    h = {"id": hid, "name": "the hive under Ashford", "seed": 77, "x": 0, "z": 0, "y": 60, "rot": 0, "near": "t1",
         "devices": {}, "units": [], "captives": [], "known": {}, "known_places": {}, "lures": {}, "faces": 0,
         "power": 1.0, "reach": 0.6, "alarm": 0.0, "parts": 0, "stats": {"parts": 0}, "orders": [], "stands": [], "pens": []}
    h.update(kw)
    H.hives[hid] = h
    return h


def dev_rec(hive, kind, i=1, slots=1, a=(0, 60, 0)):
    from sentient.hollow import devices as D
    dev = {"id": "%s:%s:%d" % (hive["id"], kind, i), "kind": kind, "a": list(a), "f": 0, "stand": [a[0], a[1], a[2] + 1],
           "slots": slots, "occ": [None] * slots, "cfg": {}, "st": D.KINDS[kind].st0({"slots": slots}), "on": True, "v": 1}
    hive["devices"][dev["id"]] = dev
    return dev


def person(nid, sex="f", age=30.0, town_id=None, seed=1, first=None):
    from sentient.life.npc import make_npc
    d = make_npc(random.Random(seed), nid, None, None, sex=sex, age=age)
    d["town"] = town_id
    if first:
        d["first"] = first
        d["name"] = "%s %s" % (first, d["last"])
    return d


def index_of(d, **kw):
    sm = {"id": d["id"], "name": d["name"], "first": d["first"], "sex": d["sex"], "age": d["age"], "alive": True,
          "town": d.get("town"), "med": dict(d.get("med") or {})}
    sm.update(kw)
    return sm


def hold(H, hive, dev, d, slot=0, by="a1"):
    """Someone in the world held in a device, as the framework leaves her (the record, the device, the index)."""
    from sentient.life.npc import NPC
    n = NPC(d)
    ah = {"dev": dev["id"], "kind": dev["kind"], "slot": slot, "by": by, "hive": hive["id"], "t": H.now(), "last": H.now()}
    n.d["ahold"] = ah
    n.d.setdefault("taken", {"hive": hive["id"], "stage": "held", "mark": True})
    n.d.setdefault("med", {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "memgap": [], "mark": True})
    dev["occ"][slot] = n.id
    H.s.npcs.active[n.id] = n
    H.s.npcs.index[n.id] = index_of(n.d, ax="captive", taken={"hive": hive["id"], "stage": "held", "dev": dev["id"], "slot": slot})
    if n.id not in hive["captives"]:
        hive["captives"].append(n.id)
    return n, ah


def run_ticks(H, K, hive, dev, n, ah, secs, dtc=5.0, slot=0, before=None, real=None):
    """The kind's tick every `dtc` clock seconds for `secs` clock seconds (each tick `real` real seconds: dtc at 1x)."""
    evs = []
    t = 0.0
    while t < secs - 1e-9:
        H.s.clock.t += dtc
        H.s.tick_n += int(round((dtc if real is None else real) * 20))
        t += dtc
        if before:
            before()
        evs += K.tick(H, hive, dev, slot, n, ah, dtc, H.now()) or []
    return evs


# ====================================================================== 1. unit checks
def unit(t, nid, caste, seed=0):
    """One of the Hollow in the stand-in hive, in the world, at the machine: a real unit's record (units.make_alien)."""
    from sentient.hollow import units as U
    from sentient.life.npc import NPC
    H, dev = t.H, t.dev
    d = U.make_alien(random.Random(seed or len(nid)), nid, t.hive, caste, "hearth", None, H.s.seed)
    d["pos"] = [dev["a"][0] + 0.5, dev["a"][1] + 1.0, dev["a"][2] + 0.5]
    n = NPC(d)
    n.pos = list(d["pos"])
    H.s.npcs.records[nid] = d
    H.s.npcs.index[nid] = index_of(d, ax="unit", hcaste=caste)
    H.s.npcs.active[nid] = n
    t.hive.setdefault("units", []).append(nid)
    return n


def table_vine():
    from sentient.hollow import dev_vine as V
    from sentient.hollow import economy as ECO
    from sentient.life.memory import GAME_HOUR
    t = Table("vine")
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    hive["eco"]["stock"]["gel"] = 30.0
    v = t.vals()
    check(v["left"] == 5 and v["full"] == "they are full" and v["way"]["e"]["e2"] == 0.0 and K.lamp(H, hive, dev) is None and t.why("bowl") is None,
          "vine's panel: full pods, five meals hanging in them")
    s0 = ECO.stock_of(hive, "gel")
    check(t.press("bowl") == "ok" and t.pack() == {"hollow_gel": 1} and dev["st"]["pods"] == 0.8 and abs(s0 - ECO.stock_of(hive, "gel") - 0.2) < 1e-6,
          "vine: a pod squeezed into a bowl - out of the hive's own gel, a fifth of the pods (%s)" % t.said)
    # the herd first: never under the pods' own mark, never out of the hive's care reserve
    dev["st"]["pods"] = 0.39
    check(t.why("bowl") == "Too little left: the herd needs it.", "vine: under two meals the pods are the herd's alone")
    dev["st"]["pods"] = 1.0
    hive["eco"]["stock"]["gel"] = 0.1
    r = t.press("bowl")
    check(r != "ok" and dev["st"]["pods"] == 1.0 and t.pack() == {"hollow_gel": 1} and ECO.stock_of(hive, "gel") == 0.1,
          "vine: the hive's last gel stays its captives' (%s)" % r)
    # its pods fill as the ledger feeds it; the herd eats at it
    dev["st"]["pods"] = 0.0
    r0 = ECO.rate(hive, dev)
    K.work(H, hive, dev, GAME_HOUR, H.now())
    a = dev["st"]["pods"]
    dev["sat"] = {"water": 0.25}
    r1 = ECO.rate(hive, dev)
    K.work(H, hive, dev, GAME_HOUR, H.now())
    b = dev["st"]["pods"] - a
    check(abs(a - r0 / V.REFILL_H) < 1e-3 and abs(b - r1 / V.REFILL_H) < 1e-3 and b < 0.3 * a and K.lamp(H, hive, dev) == "fills",
          "vine, factory: its pods fill at the ledger's rate - %.2f in an hour, %.2f with its water at a quarter" % (a, b))
    dev["sat"] = {"water": 0.0}
    check(t.vals()["full"] == "never: nothing feeds it", "vine: with no water in its veins it says so")
    dev["sat"] = {}
    dev["st"]["pods"] = 0.3
    w = t.FZ.HS.woman(H, "eats", seed=31, age=30.0)
    w.body.hunger = 0.8
    n0 = t.vals()["drawn"]
    check(V.serve(H, hive, dev, w) and w.body.hunger < 0.8 and t.vals()["drawn"] == n0 + 1 and t.vals()["way"]["e"]["e3"] == 1.0
          and V.serve(H, hive, dev, w) is False and K.lamp(H, hive, dev) == "dry" and t.vals()["left"] == 0,
          "vine: a crowned worker eats at it, and the pods hang empty")
    for _ in range(30):
        K.work(H, hive, dev, GAME_HOUR / 5.0, H.now())
    check(dev["st"]["pods"] == 1.0 and K.lamp(H, hive, dev) is None, "vine: and hang full again")


def table_skinvat():
    from sentient.hollow import background as BG
    from sentient.hollow import dev_cradle as CR
    from sentient.hollow import dev_fixtures as F
    from sentient.life.memory import GAME_HOUR, GAME_DAY
    t = Table("skinvat")
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    H.s.towns = [town("t1", "Ashford", 300, 300, "frost"), town("t2", "Brightwater", 9000, 9000, "sun")]
    away = [dev["a"][0] + 300.0, 60.0, dev["a"][2]]
    here = list(H.s.player.pos)
    m = unit(t, "mk1", "mask", 3)
    m.d["hollow"]["mask"]["integrity"] = 0.1
    H.s.npcs.index["mk1"]["mask_i"] = 0.1
    unit(t, "mk2", "mask", 4)
    H.s.npcs.index["mk2"]["mask_i"] = 0.0
    v = t.vals()
    check(t.why("spoil") == "Nothing grows." and K.lamp(H, hive, dev) is None and v["face"] is None and [r["face"] for r in v["wait"]] ==
          ["all but gone", "none: it goes in its own"], "skinvat's panel: idle, and two Masks without a face to go out in")
    hive["faces"] = 2
    check(F.start(H, hive, dev, "mk1") and hive["faces"] == 1, "skinvat: a face begun")
    hours = 0.0
    while dev["st"]["grow"] < 0.6 and hours < 60.0:
        K.work(H, hive, dev, GAME_HOUR, H.now())
        H.s.clock.t += GAME_HOUR
        hours += 1.0
    v = t.vals()
    check(v["mask"] == "Mask " + m.d["hollow"]["desig"] and v["people"].endswith("as in Ashford") and v["old"] == "all but gone" and K.lamp(H, hive, dev) == "grows"
          and v["face"]["brow"] == 1.0 and 0.5 < v["face"]["eyes"] < 1.0 and 0.0 < v["face"]["mouth"] < 0.3 and v["left"].endswith(("h", "min"))
          and len(v["wait"]) == 1 and v["way"]["e"]["e1"] == 1.0,
          "skinvat's panel: for %s, in the likeness of %s, ready in %s - a brow, eyes, hardly a mouth (%s)" % (v["mask"], v["people"], v["left"], v["face"]))
    # spoilt: the Mask waits a day beside a clouded vat; the hive notices on its round, and grows it another
    hive["alarm"] = 0.0
    check(t.press("spoil") == "ok" and dev["st"]["grow"] == 0.0 and dev["mask"] == "mk1" and t.why("spoil") == "The fluid is clouded already."
          and K.lamp(H, hive, dev) == "clouded" and t.vals()["face"] is None and hive["alarm"] == 0.0 and "spoil" in dev["sab"],
          "skinvat: the face spoiled, and nobody knows (%s)" % t.said)
    check(F.start(H, hive, dev, "mk2") is False and hive["faces"] == 1, "skinvat: no other face is begun in a clouded vat")
    H.s.player.pos = away
    H.units_of = lambda hv, caste=None: ["w1"] if caste in (None, "wright") else []
    H.s.clock.t += CR.WRIGHT_S + 1.0
    K.work(H, hive, dev, CR.WRIGHT_S, H.now())
    check("spoil" not in dev.get("sab", {}) and abs(hive["alarm"] - 0.05) < 0.02 and dev["st"]["grow"] == 0.0 and F.spoilt(dev) is not None,
          "skinvat: a Wright smells it on its round (alarm %.2f); the fluid stays clouded" % hive["alarm"])
    H.s.clock.t += GAME_DAY - CR.WRIGHT_S
    K.work(H, hive, dev, 1.0, H.now())
    check(F.spoilt(dev) is None and dev["mask"] == "mk1" and hive["faces"] == 0 and K.lamp(H, hive, dev) == "grows" and "stale" not in dev["proc"],
          "skinvat: a game day later the fluid is clear and the same Mask's next face begins")
    # out of the world: grown, it lies ready until the background has the Mask's record; then the Mask wears it
    H.s.npcs.active.pop("mk1")
    old = H.s.npcs.records["mk1"]["name"]
    dev["st"]["grow"] = 0.999
    dev["sat"] = {}
    K.work(H, hive, dev, GAME_HOUR, H.now())
    ready = dev["st"]["grow"], dev.get("mask"), K.lamp(H, hive, dev), t.vals()["left"], H.s.npcs.records["mk1"]["name"] == old, BG.queued(hive)
    K.work(H, hive, dev, GAME_HOUR, H.now())
    check(ready == (1.0, "mk1", "ready", "it lies ready", True, 1) and BG.queued(hive, ("skinvat", dev["id"])) is True and BG.queued(hive) == 1,
          "skinvat, factory: grown for a Mask out of the world, the face lies ready - its record waits in the background's queue, once %s" % (ready,))
    BG.io_step(H, hive, H.now())
    rec = H.s.npcs.records["mk1"]
    check(rec["name"] != old and rec["hollow"]["form"] == "mask" and rec["hollow"]["mask"]["integrity"] == 1.0 and not dev.get("mask")
          and dev["st"]["grow"] == 0.0 and dev["proc"]["n"] == 1 and H.s.npcs.index["mk1"]["name"] == rec["name"] and BG.queued(hive) == 0,
          "skinvat, factory: the queue has written it: %s wears a new face" % rec["name"])
    # a spoiled vat never hands on a face queued before it was spoiled; a broken one has lost what grew in it
    hive["faces"] = 2
    check(F.start(H, hive, dev, "mk1") is True, "skinvat: another")
    dev["st"]["grow"] = 0.999
    K.work(H, hive, dev, GAME_HOUR, H.now())
    H.s.player.pos = here
    name = H.s.npcs.records["mk1"]["name"]
    check(t.press("spoil") == "ok", "skinvat: a ready face spoiled before it was put on")
    BG.io_step(H, hive, H.now())
    check(H.s.npcs.records["mk1"]["name"] == name and dev["mask"] == "mk1" and F.spoilt(dev) is not None, "skinvat: nobody puts that one on")
    dev["broken"] = True
    K.work(H, hive, dev, 1.0, H.now())
    check(not dev.get("mask") and F.spoilt(dev) is None and dev["st"]["grow"] == 0.0 and F.start(H, hive, dev, "mk1") is False,
          "skinvat: broken, it holds nothing and begins nothing")


def table_rest():
    from sentient.hollow import cantor as CANTOR
    from sentient.hollow import dev_cradle as CR
    from sentient.hollow import dev_fixtures as F
    from sentient.hollow import economy as ECO
    from sentient.life.memory import GAME_HOUR
    t = Table("rest")
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    H.hive_of = lambda x: hive
    H.inside = lambda hv, pos, pad=0.0: True

    def hurt(n, share):
        arm = n.body.parts["l_forearm"]
        arm["hp"], arm["bleed"] = arm["max"] * share, 0.0
        n.body.blood = n.body.blood_max
        return arm
    kp = unit(t, "kp1", "keeper", 5)
    v = t.vals()
    check(v["who"] == "nobody" and v["ichor"] == "nothing" and K.lamp(H, hive, dev) is None and v["hurt"] == [], "rest's panel: nobody in it")
    arm = hurt(kp, 0.4)
    hive["eco"]["stock"]["ichor"] = 0.0
    a0 = arm["hp"]
    got = F.rest(H, kp, 5.0)
    v = t.vals()
    check(got > 0 and abs(arm["hp"] - a0 - arm["max"] * F.MEND_H * 0.1) < 1e-6 and v["who"] == "Keeper " + kp.d["hollow"]["desig"]
          and v["ichor"] == "nothing: the hive has no ichor to spare" and v["way"]["e"]["e1"] == 0.0 and K.lamp(H, hive, dev) == "mends"
          and v["left"] and v["n"] == 1 and v["whole"].endswith("%"),
          "rest's panel: %s mends in it, %s whole, whole again in %s; it drinks %s" % (v["who"], v["whole"], v["left"], v["ichor"]))
    hive["eco"]["stock"]["ichor"] = ECO.cap_of(hive, "ichor")
    v = t.vals()
    check(v["ichor"] == "%d ml of ichor an hour" % CANTOR.MEND_ICHOR and v["pace"] == "fast, on the hive's ichor" and v["way"]["e"]["e1"] == 1.0,
          "rest's panel: with ichor to spare it drinks %s and mends %s" % (v["ichor"], v["pace"]))
    s0 = ECO.stock_of(hive, "ichor")
    for _ in range(4):
        F.rest(H, kp, 5.0)
        t.vals()
    check(ECO.stock_of(hive, "ichor") == s0 and not dev.get("who") and "who" not in dev["st"] and ECO.workers(H, hive, dev, ECO.row("rest"), "ichor", {}) == 0.0,
          "rest: the ichor is the Cantor's to draw as it mends (cantor.mend) - the ledger never draws it a second time")
    d2 = unit(t, "dr1", "drone", 6)
    hurt(d2, 0.2)
    d2.body.parts["r_thigh"]["hp"] *= 0.3
    check([r["who"] for r in t.vals()["hurt"]] == ["Drone " + d2.d["hollow"]["desig"]], "rest's panel: the hive's other hurt, the worst first")
    H.s.clock.t += 60.0
    K.work(H, hive, dev, 2.0, H.now())
    check(t.vals()["who"] == "nobody" and "who" not in dev["proc"], "rest: it has stepped out")
    # fouled: nothing mends there; who comes to mend finds it so; a Drone cleans it and then mends
    hive["alarm"] = 0.0
    check(t.press("foul") == "ok" and t.why("foul") == "It is fouled." and K.lamp(H, hive, dev) == "fouled" and hive["alarm"] == 0.0
          and "foul" in dev["sab"], "rest: the niche fouled, and nobody knows (%s)" % t.said)
    a0 = arm["hp"]
    check(F.rest(H, kp, 40.0) == F.FOULED and arm["hp"] == a0 and "foul" not in dev.get("sab", {}) and abs(hive["alarm"] - 0.03) < 0.02 and F.fouled(dev),
          "rest: a Keeper comes to mend and nothing closes - and the hive knows now (alarm %.2f)" % hive["alarm"])
    arm2 = d2.body.parts["l_forearm"]
    b0 = arm2["hp"]
    for _ in range(3):
        F.rest(H, d2, 10.0)
    cleaned = not F.fouled(dev), arm2["hp"] == b0
    F.rest(H, d2, 10.0)
    check(cleaned == (True, True) and arm2["hp"] > b0, "rest: a Drone that comes to mend cleans it first, then mends")
    check(t.press("foul") == "ok" and K.restart(H, hive, dev, "p") is False and F.fouled(dev) and K.restart(H, hive, dev, "dr1") is True and not F.fouled(dev),
          "rest: cleaned by the hive's own hand, never by the player's")
    t.press("foul")
    H.units_of = lambda hv, caste=None: ["dr1"] if caste in (None, "drone") else []
    H.s.clock.t += CR.WRIGHT_S + 1.0
    K.work(H, hive, dev, 1.0, H.now())
    still = F.fouled(dev)
    H.s.player.pos = [dev["a"][0] + 300.0, 60.0, dev["a"][2]]
    K.work(H, hive, dev, 1.0, H.now())
    check(still and not F.fouled(dev) and "stopped" not in dev["proc"], "rest: with the player beside it it waits for a Drone; nobody looking, one has been")


def table_nexus():
    from sentient.hollow import cantor as CANTOR
    from sentient.hollow import dev_fixtures as F
    from sentient.hollow import economy as ECO
    from sentient.hollow import kindspec as KS
    from sentient.life.memory import GAME_HOUR
    t = Table("nexus")
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    left = [r for r in KS.STOCKS + KS.LINES + ("reflex", "anatomy", "mimic", "lexicon", "reckon", "hands", "gel_q", "ledger") if r not in F.RES]
    fam = [r for r in F.RES if r not in ("money", "hoard") and not any(r in f for _, _, f in F.FAMILIES)]
    check(not left and not fam, "nexus: everything the hive can lack has a plain name and a place among its needs %s %s" % (left, fam))
    # a whole factory's dais (the plan's hive): its needs, its decks, what stands short of hands
    # ... which a panel only reads: before the carriers' first round there is no count of its stores, and it starts none
    H2 = t.FZ.HS.stand_h()
    h2 = t.FZ.HS.v2_hive(H2)
    d2 = H2.devices.devices_of(h2, "nexus")[0]
    had = sorted(h2["eco"])
    v = K.vals(H2, h2, d2, None, None, None)
    check(v["wants"] == "its stores are not counted yet" and v["lacks"] == [] and sorted(h2["eco"]) == had and "logi" not in had,
          "nexus's panel, before a hive's first round: %s" % v["wants"])
    need = ECO.needs(H2, h2)
    v = K.vals(H2, h2, d2, None, None, None)
    # (what it lacks depends on the machines a hive is built with now: the panel says the ledger's own word on it)
    top = sorted((e for e in need.items() if e[1] >= 0.02), key=lambda e: (-e[1], e[0]))
    check(bool(top) and v["wants"] == "%s, %s" % (F._res_words(top[0][0]), K._how(top[0][1])) and [K._how(x) for x in (0.9, 0.7, 0.4, 0.1)] ==
          ["desperately", "badly", "soon", "a little"] and len(v["lacks"]) == min(6, len(top)) and v["b_calm"] == round(max(need[r] for r in need if r.split(":")[0] in F.FAMILIES[5][2]), 3)
          and len(v["decks"]) >= 2 and all(r["held"].startswith("0 of ") and r["power"] == "full" for r in v["decks"]) and v["doctrine"].startswith("labour")
          and v["short"].startswith("Labor Loom"),
          "nexus's panel: it wants %s; %s; minded to %s; hands wanted at %s" % (v["wants"], v["decks"], v["doctrine"], v["short"]))
    keeper = unit(t, "kp1", "keeper", 7)
    loom, cradle, frame = (sorted(H.devices.devices_of(hive, k), key=lambda d: d["id"]) or [t.FZ.HS.device(H, hive, k, deck=1, i=907)] for k in ("loom", "cradle", "frame"))
    ws = [t.FZ.HS.woman(H, "o%d" % i, seed=40 + i, age=25.0 + i) for i in range(4)]
    for w in ws:
        H.s.npcs.active[w.id] = w
    now = H.now()
    hive["orders"] = [{"id": "o0", "to": loom[0]["id"], "why": "need:loom", "t": now, "prio": 1},
                      {"id": "o1", "to": cradle[0]["id"], "why": "drained", "t": now, "prio": 1},
                      {"id": "o2", "to": frame[0]["id"], "why": "needed", "t": now, "prio": 1, "by": "kp1", "bt": now},
                      {"id": "o3", "to": "maw", "why": "intake", "t": now}]
    K.work(H, hive, dev, 1.0, H.now())
    v = t.vals()
    check([(r["to"], r["why"]) for r in v["alloc"]] == [("Labor Loom", "a place stands empty: Labor Loom"), ("Hush Cradle", "she is drained"),
                                                         ("Harvest Frame", "a place stands empty"), ("Sorting Maw", "newly taken in")]
          and v["alloc"][2]["when"] == "a Keeper has her in hand" and len(v["orders"]) == 4
          and [r["by"] for r in v["orders"]].count("Keeper " + keeper.d["hollow"]["desig"]) == 1,
          "nexus's panel: what it plans for whom, and why (%s)" % "; ".join("%s: %s, %s" % (r["who"], r["to"], r["why"]) for r in v["alloc"]))
    # smeared: the order to work that nobody carries is lost; to rest, in hand, to the Maw - they stand
    hive["alarm"] = 0.0
    check(t.press("smear") == "ok" and [o["id"] for o in hive["orders"]] == ["o1", "o2", "o3"] and hive["eco"]["stale_alloc"] is True
          and t.why("smear") == "It is smeared." and K.lamp(H, hive, dev) == "smeared" and "smear" in dev["sab"] and t.vals()["orders"][0]["by"] in
          ("carried out", "nobody yet", "Keeper " + keeper.d["hollow"]["desig"]),
          "nexus: the ring smeared: only the order to work is lost (%s)" % t.said)
    # ... and one decision goes out on blurred readings, no more
    hive["eco"]["cantor"] = dict(hive["eco"].get("cantor") or {})
    K.work(H, hive, dev, 1.0, H.now())
    blurred = CANTOR.snapshot(H, hive, H.now())["stale_alloc"]
    H.s.clock.t += 40.0
    CANTOR.decide_v2(H, hive, H.now())
    K.work(H, hive, dev, 40.0, H.now())
    check(blurred is True and not hive["eco"].get("stale_alloc") and CANTOR.snapshot(H, hive, H.now())["stale_alloc"] is False and F.smeared(dev, H.now()),
          "nexus: the next decision goes out on blurred readings, the one after it reads them true")
    # the Cantor before its ring sees it; after a game hour it is drawn anew
    hive["cantor"] = "kp1"
    check(F.speak(H, hive, dev, True) and dev["st"]["glyphs"] == F.SMEARED and "smear" not in dev.get("sab", {}) and abs(hive["alarm"] - 0.05) < 0.02,
          "nexus: the Cantor speaks before a ring that burns low, and knows (alarm %.2f)" % hive["alarm"])
    F.speak(H, hive, dev, False)
    H.s.clock.t += GAME_HOUR
    K.work(H, hive, dev, GAME_HOUR, H.now())
    check(t.why("smear") is None and K.lamp(H, hive, dev) == "listens" and "smear_t" not in dev["proc"] and F.speak(H, hive, dev, True)
          and dev["st"]["glyphs"] == 1.0 and K.lamp(H, hive, dev) == "speaks", "nexus: a game hour later the ring is drawn anew and burns clear")
    # a hive of the first kind: the same table, its few counters read
    v1 = t.FZ.HS.v1_hive(H, "h9", at=(900, 60, 0), power=0.2, lumen=0)
    d1 = t.FZ.HS.device(H, v1, "nexus", i=1)
    a = K.vals(H, v1, d1, None, None, None)
    check(a["wants"].endswith("desperately") and a["b_power"] == 1.0 and a["watch"] == "it keeps no watches" and a["orders"] == [] and a["sends"] == "nothing yet",
          "nexus, a hive of the first kind: it wants %s" % a["wants"])


def test_loom():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_loom as L
    from sentient.life.memory import GAME_HOUR, GAME_DAY
    H = fake_h()
    hive = hive_rec(H)
    K = D.KINDS["loom"]
    check(isinstance(K, L.Loom), "loom: the full kind is registered over the basic one")
    check("crowned, until the crown is prised off" in K.describe, "loom: the panel says she stays crowned when drawn free")
    # a worker out of the world: parts from the beat, strain from bg
    dev = dev_rec(hive, "loom")
    w = person("w1", town_id="t1", first="Brenna")
    w["med"] = {"strain": 0.0}
    H.s.npcs.records["w1"] = w
    H.s.npcs.index["w1"] = index_of(w, ax="captive")
    dev["occ"][0] = "w1"
    sm = H.s.npcs.index["w1"]
    for _ in range(10):
        H.s.clock.t += GAME_HOUR
        K.work(H, hive, dev, GAME_HOUR, H.now())
        K.bg(H, hive, dev, 0, "w1", sm, GAME_HOUR, H.now())
    strain = sm["med"]["strain"]
    check(abs(strain - 0.5) < 1e-6, "loom: med.strain rises 0.05 a game hour at the bench (10 h -> %.3f)" % strain)
    made = int(dev.get("made", 0))
    check(7 <= made <= 10, "loom: about a part a game hour, slower as she strains (%d in 10 h)" % made)
    stored = sum(int(it.get("n", 1)) for it in H.logi.stored)
    check(stored == hive["parts"] == hive["stats"]["parts"] and stored + dev["st"]["tray"] == made,
          "loom: full trays go to the stores and are counted (stored %d, tray %d, parts %d)" % (stored, dev["st"]["tray"], hive["parts"]))
    keys = {it["k"] for it in H.logi.stored}
    check(keys and keys <= {"lumen_cell", "chitin_plate", "neural_silk"}, "loom: the parts are lumen cells, chitin plates, neural silk %s" % sorted(keys))
    check(0 <= dev["st"]["tray"] < L.TRAY_MAX and dev["st"]["on"] is True, "loom: st {tray, on} %s" % dev["st"])
    # a game day in one far beat: stable, everything delivered
    before = hive["parts"]
    H.s.clock.t += GAME_DAY
    K.work(H, hive, dev, GAME_DAY, H.now())
    check(hive["parts"] - before >= 10 and dev["st"]["tray"] == 0, "loom: a game day in one beat makes and delivers its parts (%d)" % (hive["parts"] - before))
    # the tray left three game hours goes to the stores
    dev["st"]["tray"] = 1
    dev["tray_t"] = H.now()
    dev["occ"][0] = None
    H.s.clock.t += 3.1 * GAME_HOUR
    K.work(H, hive, dev, 1.0, H.now())
    check(dev["st"]["tray"] == 0, "loom: a tray left three game hours is emptied into the stores")
    # collect: a Drone carries the tray
    dev["st"]["tray"] = 3
    p0 = hive["parts"]
    items = L.collect(H, hive, dev)
    check(sum(int(i["n"]) for i in items) == 3 and dev["st"]["tray"] == 0 and hive["parts"] == p0 + 3,
          "loom: collect() hands over the tray's 3 parts as items and counts them")
    check(L.collect(H, hive, dev) == [], "loom: collect() on an empty tray gives nothing")
    # a crowned worker in the world
    dev2 = dev_rec(hive, "loom", 2)
    d = person("w2", town_id="t1", seed=2)
    n, ah = hold(H, hive, dev2, d)
    n.d["crown"] = {"hive": "h1", "by": "a1", "grip": 0.85, "pulse": 0.0}
    n.body.energy = 0.8
    K.on_enter(H, hive, dev2, 0, n, ah, H.now())
    e0 = n.body.energy
    evs = run_ticks(H, K, hive, dev2, n, ah, GAME_HOUR)
    med = n.d["med"]
    check(abs(med["strain"] - 0.05) < 0.002, "loom: an hour's work strains her 0.05 (%.3f)" % med["strain"])
    check(e0 - n.body.energy >= 0.039, "loom: the bench drains her energy (%.3f -> %.3f)" % (e0, n.body.energy))
    fa = n.body.parts["l_forearm"]["pain"]
    check(fa >= 0.08 + 0.45 * med["strain"] - 1e-6, "loom: her forearms ache with the strain (%.3f)" % fa)
    check("work" in evs and "pulse" not in evs, "loom: her mind hears 'work'")
    ah["resist"] = True
    evs = run_ticks(H, K, hive, dev2, n, ah, 5.0)
    check("pulse" in evs and n.d["crown"]["pulse"] == 1.0 and n.body.parts["head"]["pain"] >= 0.5,
          "loom: resisting, the crown punishes her (a pulse, pain in her head)")
    check(any(m.get("id") == n.id for m in H.s.app.fx("hollow_pulse")), "loom: fx hollow_pulse")
    ah["resist"] = True
    evs = run_ticks(H, K, hive, dev2, n, ah, 5.0)
    check("pulse" not in evs, "loom: not twice within %d clock seconds" % L.PULSE_GAP)
    n.body.energy = 0.1
    evs = run_ticks(H, K, hive, dev2, n, ah, 5.0)
    check("slump" in evs and ah["eff"] <= 0.5, "loom: spent, she slumps and her hands slow (eff %.2f)" % ah["eff"])


# ====================================================================== 2. the tables
class Table:
    """One work kind's panel in the fuzz suite's stand-in factory hive (tests/test_hollow_controls_fuzz.py Walker: a real
    Devices manager behind the real guard, the player beside the machine, its first place filled in the world)."""

    def __init__(self, kind, seed=11, crown=True):
        import test_hollow_controls_fuzz as FZ
        from sentient.hollow import devices as D
        from sentient.hollow import panel as P
        self.FZ, self.D, self.P = FZ, D, P
        self.W = FZ.Walker(kind, seed, witness=False)
        self.H, self.hive, self.dev, self.k = self.W.H, self.W.hive, self.W.dev, D.KINDS[kind]
        self.C = P.compiled(self.k)
        self.conn = FZ.Conn("table")
        self.rid = 0
        if crown and kind in D.CROWNED:
            for nid in self.dev["occ"]:
                n = self.H.s.npcs.active.get(nid)
                if n is not None:
                    n.d["crown"] = {"hive": self.hive["id"], "by": "a1", "t": self.H.now(), "grip": 0.85, "g0": 0.85,
                                    "will": 0.0, "pulse": 0.0, "n": 0}

    def long(self, hours=1000.0):
        """Her session's end far off (its clock is the framework's own suite's: tests/test_hollow_panel.py)."""
        for nid in self.dev["occ"]:
            n = self.H.s.npcs.active.get(nid)
            end = self.H.now() + hours * 50.0
            if n is not None:
                n.d["ahold"]["end_t"] = end
            if nid:
                self.H.s.npcs.index[nid]["taken"]["end_t"] = end
        return self

    def her(self, slot=0):
        occ = self.dev["occ"]
        return self.H.s.npcs.active.get(occ[slot]) if slot < len(occ) else None     # (a fixture has no place)

    def why(self, a, slot=0):
        """The reason the panel gives for not offering it now (None: it offers it)."""
        vb = self.C.verbs[a]
        c = self.P.Ctx(self.H, self.hive, self.dev, self.k, self.C, slot, self.H.devices)
        return self.P.why_not(c, vb, slot)

    def press(self, a, slot=0, arg=None):
        """The player's press, through every tab until the verb is offered: the engine's answer ("ok", or its code), or
        the reason it is not offered."""
        for tab in self.FZ.tabs_of(self.W, self.dev):
            ent = self.FZ.view(self.W, self.conn, self.dev, slot if self.dev["occ"] else None, tab)
            key = (a, slot) if (a, slot) in ent else (a, None) if (a, None) in ent else None
            if key is not None:
                self.rid += 1
                r = self.FZ.act(self.W, self.conn, self.dev, a, key[1], ent[key], arg, self.rid)
                self.said = (r or {}).get("text")
                return (r or {}).get("code")
        return self.why(a, slot) if a in self.C.verbs else "never offered"

    def dial(self, p, v, slot=0):
        return self.press("dial", slot, [p, v])

    def run(self, secs):
        self.W.advance(secs)

    def vals(self, slot=0):
        n = self.her(slot)
        nid = self.dev["occ"][slot] if self.dev["occ"] else None
        return self.k.vals(self.H, self.hive, self.dev, slot, n, self.H.s.npcs.index.get(nid) if nid and n is None else None)

    def pack(self):
        return {it["k"]: it.get("n", 1) for it in (x for x in self.H.s.player.inv.slots if x)}

    def empty(self, slot=0):
        """Whoever is in the place set down (the hive's own hand), the machine left as it is."""
        n = self.her(slot)
        self.H.devices.release(n, "transfer")
        return n

    def steps(self, seq="out", slot=0):
        c = self.P.Ctx(self.H, self.hive, self.dev, self.k, self.C, slot, self.H.devices)
        return [x[0] for x in self.P.seq_states(self.C.seqs[seq], c.v)]


def table_loom():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_loom as L
    from sentient.hollow import economy as ECO
    from sentient.life.memory import GAME_HOUR
    t = Table("loom").long()
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    n = t.her()
    n.body.energy = 0.9
    med = n.d["med"]
    v = t.vals()
    check(v["crowned"] and v["moving"] and v["hands"] == "worked by the sleeves" and v["next"] in L.NOUN.values(),
          "loom's panel: a crowned woman worked by the sleeves, %s in her hands" % v["next"])
    check(t.why("crown") == "Still the sleeves first." and t.why("free") == "Still the sleeves first."
          and t.why("snap") == "Still the sleeves first." and t.why("tray") == "The tray is empty.",
          "loom's panel: the crown, her arms and the shuttle wait for the sleeves to be still")
    # the factory's makes: into the bench's tray by the row's mix, at the ledger's rate, nothing to the v1 stores
    s0 = med["strain"]
    t.run(GAME_HOUR)
    up = med["strain"] - s0
    t.run(9 * GAME_HOUR)
    tray = {r: q for r, q in (dev.get("tray") or {}).items() if q}
    made = dev["made"]
    check(made >= 4 and sum(tray.values()) == dev["st"]["tray"] and set(tray) <= {"plates", "silk", "lumen"}
          and sum(tray.values()) + ((hive["eco"]["stats"].get("spill") or {}).get("plates", 0)) >= 1,
          "loom, factory: %d parts in ten hours, in its own tray (%s; st.tray %d)" % (made, tray, dev["st"]["tray"]))
    check(dev["st"]["on"] is True and abs(up - L.STRAIN_H) < 0.01, "loom: an hour at the hive's pace strains her %.3f" % up)
    # the dial: slower hands, strain and strength alike - and only ever down
    check(t.dial("pace", 0.4) == "ok" and D.KINDS["loom"].exposure(H, hive, dev, 0, n, None)["strain"] <= 0.4 * L.STRAIN_H + 1e-6,
          "loom's dial: the shuttle slowed to 0.4")
    s0 = med["strain"]
    n.body.energy = 0.9
    t.run(GAME_HOUR)
    check(abs(med["strain"] - s0 - 0.4 * L.STRAIN_H) < 0.004, "loom's dial: her strain slows with it (%.4f in an hour)" % (med["strain"] - s0))
    check(t.dial("pace", 0.9) != "ok" and t.P.dial(dev, "pace") == 0.4, "loom's dial: never back up by the player's hand")
    # her hands rested: nothing for an hour, then the sleeves take up again
    check(t.press("rest") == "ok" and t.why("rest") == "Her hands rest." and not t.vals()["moving"], "loom: her hands rested")
    s0, m0 = med["strain"], dev["made"]
    t.run(0.9 * GAME_HOUR)
    check(med["strain"] <= s0 + 1e-6 and dev["made"] == m0 and dev["st"]["on"] is False and ECO.usable(dev),
          "loom: at rest nothing strains her, nothing is made, and the sleeves lie still")
    t.run(0.6 * GAME_HOUR)
    check(t.vals()["moving"] and med["strain"] > s0, "loom: after the hour the sleeves take up again by themselves")
    # the tray emptied into the pack
    if t.why("tray") is None:
        want = dev["st"]["tray"]
        check(t.press("tray") == "ok" and sum(t.pack().values()) == want and dev["st"]["tray"] == 0
              and set(t.pack()) <= {"chitin_plate", "neural_silk", "lumen_cell"}, "loom: the tray emptied into the pack %s" % t.pack())
    # stilled, a Wright's service sets it going; the crown off, it crowns her again
    check(t.press("still") == "ok" and t.steps() == ["done", "ready", "locked"] and t.why("still") == "They are still.",
          "loom's way out: the sleeves stilled")
    s0 = med["strain"]
    t.run(2 * GAME_HOUR)
    check(med["strain"] <= s0 + 1e-6, "loom: stilled they stay still, the player beside them")
    head0 = n.body.parts["head"]["pain"]
    m0 = D.body_mark(n.body)
    check(t.press("crown") == "ok" and not n.d.get("crown") and t.pack().get("thrall_crown") == 1
          and n.body.parts["head"]["pain"] <= head0 + 1e-9 and not D.body_worse(m0, n.body),
          "loom's way out: the crown prised off with the sleeves still - inert, in the pack, no pain (%s)" % t.pack())
    check(t.steps() == ["done", "done", "ready"] and t.why("crown") == "Her head is bare.", "loom's way out: only her arms left")
    dev["p"]["pace"] = 0.4
    check(K.retune(H, hive, dev, "p") is False and t.vals()["still"], "loom: the player's hand is no Wright's")
    check(K.retune(H, hive, dev, "hive") and t.P.dial(dev, "pace") == 1.0 and t.vals()["moving"] and n.d.get("crown"),
          "loom: a Wright's service puts the shuttle back to the hive's pace, crowns her again and sets the sleeves going")
    # out: still, crown, free
    for a in ("still", "crown", "free"):
        check(t.press(a) == "ok", "loom's way out: %s (%s)" % (a, t.said))
    check(dev["occ"][0] is None and not n.d.get("ahold") and not n.d.get("crown") and not L.stay(dev, n.id)
          and not D.body_worse(m0, n.body), "loom's way out: she is out, her head bare, her body no worse")
    # the shuttle snapped: nothing made, nobody's hands worked, until a Wright mends it
    check(t.press("snap") == "ok" and dev["jam"] is True and dev["st"]["on"] is False and t.why("snap") == "It is snapped already.",
          "loom: the shuttle snapped")
    n2 = t.FZ.HS.woman(H, "loom_two", seed=9, age=33.0)
    t.FZ.hold_with_clock(H, hive, dev, n2, 0)
    n2.d["med"]["strain"], m0 = 0.0, dev["made"]
    t.run(GAME_HOUR)
    check(n2.d["med"]["strain"] == 0.0 and dev["made"] == m0, "loom: a snapped shuttle works nobody's hands")
    check(K.unjam(H, hive, dev, "p") is False and K.unjam(H, hive, dev, hive["units"][0] if hive["units"] else "hive") is True
          and not dev.get("jam") and dev["st"]["on"] is True and ECO.running(dev), "loom: only the hive's own hand mends it")
    # the override: sleeves and crown at once, the bench stopped until a Wright comes
    n2.d["crown"] = {"hive": hive["id"], "by": "a1", "t": H.now(), "grip": 0.85, "g0": 0.85, "will": 0.0, "pulse": 0.0, "n": 0}
    m0 = D.body_mark(n2.body)
    check(t.press("override") == "ok" and dev["occ"][0] is None and not n2.d.get("crown") and not D.body_worse(m0, n2.body)
          and L.halted(dev), "loom: her sleeves sprung - out, bareheaded, no worse, the bench stopped")
    check(K.restart(H, hive, dev, "hive") and not L.halted(dev), "loom: a Wright sets the stopped bench going")
    # out of the world: her session's end stops her hands within a long beat
    n3 = t.FZ.HS.woman(H, "loom_far", seed=10, age=33.0)
    t.FZ.hold_with_clock(H, hive, dev, n3, 0, in_world=False)
    sm = H.s.npcs.index["loom_far"]
    sm["taken"]["end_t"] = H.now() + 2.0 * GAME_HOUR
    dev["prog"], m0 = [0.0], dev["made"]
    H.s.clock.t += 12.0 * GAME_HOUR
    K.work(H, hive, dev, 12.0 * GAME_HOUR, H.now())
    check(dev["made"] - m0 <= 2, "loom, out of the world: nothing made past her session's end (%d in twelve hours)" % (dev["made"] - m0))
    # the racks: a new worker wears a crown off them
    c0 = ECO.stock_of(hive, "crowns")
    dev["occ"][0] = None
    K.work(H, hive, dev, 1.0, H.now())
    dev["occ"][0] = "loom_far"
    K.work(H, hive, dev, 1.0, H.now())
    check(0.99 <= c0 - ECO.stock_of(hive, "crowns") <= 1.01, "loom: a new worker wears a crown off the hive's racks (%.2f left)"
          % ECO.stock_of(hive, "crowns"))


def table_dynamo():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_dynamo as Y
    from sentient.hollow import economy as ECO
    from sentient.life.memory import GAME_HOUR
    t = Table("dynamo").long()
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    n = t.her()
    n.body.energy = 0.9
    t.run(60.0)
    v = t.vals()
    check(abs(dev["st"]["spin"] - 0.75) < 0.01 and v["crowned"] and v["afoot"] == "walking" and v["going"] == "3 of 3"
          and v["power"] > 0.5, "dynamo's panel: three crowned walkers turn it, %s turns a minute, %s"
          % (v["turns"], v["mine"]))
    check(t.why("crown") == "Brake the wheel first." and t.why("free") == "Brake the wheel first."
          and t.why("brake") is None and t.why("jam") is None, "dynamo's panel: nobody is stepped off a turning wheel")
    # the dial: slower steps for all of them, and the ledger's power by as much
    u = lambda: ECO.workers(H, hive, dev, ECO.row("dynamo"), "power", ECO.occ_of(H, dev))      # noqa: E731
    u1 = u()
    check(t.dial("pace", 0.4) == "ok", "dynamo's dial: the wheel eased to 0.4")
    s0 = n.d["med"]["strain"]
    t.run(GAME_HOUR)
    check(abs(dev["st"]["spin"] - 0.3) < 0.01 and abs(u() - 0.4 * u1) < 0.02 and u1 > 2.0
          and abs(n.d["med"]["strain"] - s0 - 0.4 * Y.STRAIN_H) < 0.004,
          "dynamo's dial: the wheel at %.2f rad/s, %.2f walkers' power of %.2f, her strain +%.3f an hour"
          % (dev["st"]["spin"], u(), u1, n.d["med"]["strain"] - s0))
    check(t.dial("pace", 0.8) != "ok", "dynamo's dial: never back up by the player's hand")
    # the brake: a smooth stop for all of them, and a wheel that waits for a Wright
    check(t.press("brake") == "ok" and t.steps()[0] == "run" and t.vals()["braking"] and t.steps()[1] == "locked",
          "dynamo's way out: the brake on, the wheel running down (%s)" % t.said)
    H.s.clock.t += 1.0
    sp = K.snap(H, dev, 0, n, n.d["ahold"])["sp"]
    H.s.clock.t += 2.1
    check(0.0 < sp < 0.6 and K.snap(H, dev, 0, n, n.d["ahold"])["sp"] == 0.0 and t.steps() == ["done", "ready", "locked"]
          and t.why("brake") == "The wheel is still.", "dynamo: her steps slow with the wheel (%.2f), and it stands" % sp)
    meds = [n.d["med"]] + [H.s.npcs.index[o]["med"] for o in dev["occ"][1:]]
    s0 = [m["strain"] for m in meds]
    t.run(2 * GAME_HOUR)
    check([m["strain"] for m in meds] == s0 and u() == 0.0 and not ECO.running(dev) and dev["st"]["spin"] == 0.0,
          "dynamo: braked, none of the three walks, nothing strains them, no power is made")
    check(K.restart(H, hive, dev, "p") is False and K.retune(H, hive, dev, "hive") and not Y.held(dev)
          and t.P.dial(dev, "pace") == 1.0, "dynamo: only the hive's hand lets it go again (its service)")
    t.run(60.0)
    check(abs(dev["st"]["spin"] - 0.75) < 0.01, "dynamo: ... and they walk again")
    # one of them out: the crown off with the wheel still, and the wheel never turns under a bare head
    t.press("brake")
    t.run(4.0)
    m0 = D.body_mark(n.body)
    check(t.press("crown") == "ok" and not n.d.get("crown") and t.pack().get("thrall_crown") == 1
          and not D.body_worse(m0, n.body), "dynamo's way out: her crown prised off, inert, no pain (%s)" % t.said)
    HOLDS = __import__("sentient.hollow.holds", fromlist=["crown_on"])
    on, HOLDS.crown_on = HOLDS.crown_on, lambda *a, **k: False
    try:
        check(K.restart(H, hive, dev, "hive") is False, "dynamo: no Wright lets it go under a bare head it cannot crown")
        t.run(20.0)
        check(Y.held(dev) and dev["st"]["spin"] == 0.0 and t.steps() == ["done", "done", "ready"],
              "dynamo: ... it stays still under her")
    finally:
        HOLDS.crown_on = on
    m0 = D.body_mark(n.body)                        # (as she stands on the still wheel: the time that passed is her own)
    check(t.press("free") == "ok" and dev["occ"][0] is None and not n.d.get("ahold") and not D.body_worse(m0, n.body)
          and Y.held(dev), "dynamo's way out: stepped off the wheel, no worse - and it waits, still, for the hive's hand (%s)"
          % t.said)
    check(K.restart(H, hive, dev, "hive") is True, "dynamo: ... which lets it go for the two left")
    t.run(30.0)
    check(abs(dev["st"]["spin"] - 0.5) < 0.01, "dynamo: ... at %.2f rad/s" % dev["st"]["spin"])
    # out of the world, the crown off her record; the axle jammed with walkers in it: their way out stays open (F6)
    check(t.press("jam") == "ok" and dev["st"]["jam"] is True and dev["jam"] is True and t.why("jam") == "The axle is already jammed."
          and hive["alarm"] >= 0.1, "dynamo: the axle jammed (%s)" % t.said)
    t.run(3.0)
    nid = dev["occ"][1]
    check(t.steps("out", 1) == ["done", "ready", "locked"] and t.press("crown", 1) == "ok"
          and not (H.s.npcs.records[nid] or {}).get("crown") and t.press("free", 1) == "ok" and dev["occ"][1] is None,
          "dynamo: on the jammed drum her way out stays open, step by step (%s)" % t.said)
    check(K.unjam(H, hive, dev, "p") is False and Y.unjam(H, hive, dev, "hive") is True and not Y.held(dev)
          and ECO.running(dev), "dynamo: only the hive's hand frees the axle")
    # sprung: the brake and the crown at once
    n2 = t.FZ.HS.woman(H, "wheel_two", seed=9, age=33.0)
    t.FZ.hold_with_clock(H, hive, dev, n2, 0)
    n2.d["crown"] = {"hive": hive["id"], "by": "a1", "t": H.now(), "grip": 0.85, "g0": 0.85, "will": 0.0, "pulse": 0.0, "n": 0}
    m0 = D.body_mark(n2.body)
    check(t.press("override") == "ok" and dev["occ"][0] is None and not n2.d.get("crown") and not D.body_worse(m0, n2.body)
          and Y.held(dev), "dynamo: sprung off - out, bareheaded, no worse; the wheel stands (%s)" % t.said)
    # nobody watching: the hive's Wright comes round after three game hours
    H.s.player.pos = [dev["a"][0] + 500.0, 60.0, dev["a"][2]]
    hive.setdefault("units", [])
    H.units_of = lambda hv, caste=None: ["w1"] if caste in (None, "wright") else []
    K.work(H, hive, dev, 2.0 * GAME_HOUR, H.now() + 2.0 * GAME_HOUR)
    was = Y.held(dev)
    K.work(H, hive, dev, 2.0 * GAME_HOUR, H.now() + 4.0 * GAME_HOUR)
    check(was and not Y.held(dev), "dynamo: unseen, a Wright has let it go within three game hours")


def table_organ():
    from sentient.hollow import alien_mind as AM
    from sentient.hollow import devices as D
    from sentient.hollow import dev_organ as O
    from sentient.hollow import economy as ECO
    from sentient.life.memory import GAME_HOUR
    t = Table("organ").long()
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    n = t.her()
    med = n.d.setdefault("med", {})
    med["hoarse"] = 0.05
    organs = [d for d in hive["devices"].values() if d["kind"] == "organ"]
    t.run(60.0)
    v = t.vals()
    u = lambda: ECO.workers(H, hive, dev, ECO.row("organ"), "reach", ECO.occ_of(H, dev))      # noqa: E731
    u1 = u()
    check(v["humming"] and v["voice"] == "clear" and dev["st"]["n"] == 1 and v["n_of"] == "1 of %d alcoves" % len(organs)
          and abs(dev["st"]["hum"] - 1.0 / len(organs)) < 0.01 and v["hoarse_rate"] == O.HOARSE_H and u1 > 0.5,
          "organ's panel: %s, her voice %s, %s until they move her on" % (v["n_of"], v["voice"], v["eta"]))
    check(t.why("crack") == "Someone sings in it." and t.why("free") is None,
          "organ's panel: no pipe is cracked while someone sings in it; she can be unfastened at any time")
    # her voice let rest: an hour with no hum in her - nothing wears it, the chord a voice thinner, the reach with it
    n.body.thirst = 0.3
    ah = n.d["ahold"]
    ah["break"] = True
    check(t.press("rest") == "ok" and t.why("rest") == "She is silent." and "break" not in ah,
          "organ: her voice let rest (%s)" % t.said)
    ex = K.exposure(H, hive, dev, 0, n, None)
    check(ex == {"hoarse": 0.0, "thirst": 0.0} and t.vals()["resting"], "organ: nothing is taken of her voice in the hour ahead")
    h0, t0 = med["hoarse"], n.body.thirst
    t.run(0.9 * GAME_HOUR)
    check(med["hoarse"] <= h0 and dev["st"]["n"] == 0 and dev["st"]["hum"] < 0.02 and u() == 0.0 and O.voices_of(dev) == 0.0
          and n.body.thirst - t0 < 0.05, "organ: at rest - hoarse %.4f from %.4f, the chord %.2f, no reach made of her (%s)"
          % (med["hoarse"], h0, dev["st"]["hum"], t.vals()["voice"]))
    t.run(0.3 * GAME_HOUR)
    part = O.voices_of(dev)
    t.run(20.0)
    check(t.vals()["humming"] and dev["st"]["n"] == 1 and 0.0 < part < 1.0 and abs(u() - u1) < 0.01 and O.voices_of(dev) == 1.0,
          "organ: ... then the plate takes her voice up again (%.2f of the beat it did so in)" % part)
    # out of the world the same rest holds
    sm = {"med": {"hoarse": 0.2}}
    now = H.now()
    O.stay(dev, n.id, True)["rest_t"] = now + 30.0
    K.bg(H, hive, dev, 0, n.id, sm, GAME_HOUR, now + GAME_HOUR)
    check(abs(sm["med"]["hoarse"] - 0.2 - O.HOARSE_H * 20.0 / 50.0) < 1e-6,
          "organ (background): an hour with 30 of its 50 seconds at rest wears her voice by the other 20 (%.4f)" % sm["med"]["hoarse"])
    O.unstay(dev, n.id)
    # water: a third of her thirst, once in a game day
    n.body.thirst = 0.42
    check(t.press("water") == "ok" and abs(n.body.thirst - 0.12) < 1e-6 and t.press("water") not in ("ok", None),
          "organ: a drink takes %.2f of her thirst, once in a while (%s)" % (O.DRINK, t.said))
    # out: her voice torn out of the chord, which breaks; the Cantor hears it through the one alarm door
    calls = []
    orig, AM.on_alarm = AM.on_alarm, lambda H_, hv, why, nid, by, pos=None: calls.append((why, nid, by))
    try:
        hive["alarm"] = 0.0
        m0 = D.body_mark(n.body)
        check(t.press("free") == "ok" and dev["occ"][0] is None and not n.d.get("ahold") and not D.body_worse(m0, n.body),
              "organ: unfastened, no worse for it (%s)" % t.said)
        p = H.s.player.id
        check(calls == [("chord", n.id, p)] and (n.id, p) in H.freed and hive["alarm"] == 0.0,
              "organ: ... the hive's minds told of the chord once, no alarm but the release's own (%s)" % calls)
        check(all(d["st"]["brk"] >= 0.5 for d in organs) and not (dev.get("proc") or {}).get("stay"),
              "organ: ... and the chord breaks in every alcove (%.2f)" % dev["st"]["brk"])
        n2 = t.FZ.HS.woman(H, "voice_two", seed=9, age=29.0)
        t.FZ.hold_with_clock(H, hive, dev, n2, 0)
        del calls[:]
        t.empty()
        check(calls == [], "organ: a voice the hive itself moves on breaks nothing")
    finally:
        AM.on_alarm = orig
    # a cracked pipe: whoever is put in it gives the chord nothing, until a Wright has mended it
    hive["alarm"] = 0.0
    check(t.press("crack") == "ok" and dev["jam"] and not ECO.running(dev) and t.why("crack") == "It is cracked already.",
          "organ: a pipe cracked (%s)" % t.said)
    t.FZ.hold_with_clock(H, hive, dev, n2, 0)
    t.long()
    h0 = n2.d.setdefault("med", {}).get("hoarse", 0.0)
    t.run(GAME_HOUR)
    v = t.vals()
    check(n2.d["med"].get("hoarse", 0.0) <= h0 and dev["st"]["n"] == 0 and u() == 0.0 and v["voice"] == "silent: the pipe is cracked"
          and t.why("rest") == "She is silent." and t.why("free") is None, "organ: nobody's voice reaches the chord from it (%s)" % v["pipe"])
    check(K.unjam(H, hive, dev, "p") is False and K.unjam(H, hive, dev, "hive") is True and ECO.running(dev),
          "organ: only the hive's hand mends it")
    t.run(30.0)
    check(dev["st"]["n"] == 1 and t.vals()["humming"], "organ: ... and she sings again")
    t.empty()
    t.press("crack")
    H.s.player.pos = [dev["a"][0] + 500.0, 60.0, dev["a"][2]]
    H.units_of = lambda hv, caste=None: ["w1"] if caste in (None, "wright") else []
    K.work(H, hive, dev, 2.0 * GAME_HOUR, H.now() + 2.0 * GAME_HOUR)
    was = O.halted(dev)
    K.work(H, hive, dev, 2.0 * GAME_HOUR, H.now() + 4.0 * GAME_HOUR)
    check(was and not O.halted(dev), "organ: unseen, a Wright has mended it within three game hours")


def reader(t, n, kin="a_sister"):
    """The woman n with something to read: a town the hive does not know, a road seen, a sister in her town."""
    from types import MethodType
    from sentient.hollow.manager import HollowManager
    H = t.H
    H.town = lambda tid: {"id": "t1", "name": "Ashford", "x": 300, "z": 300} if tid == "t1" else None
    H.learn_town = MethodType(HollowManager.learn_town, H)
    n.d["town"], n.d["family"] = "t1", {"siblings": [kin]}
    n.mind.memories.append({"t": 1.0, "kind": "landmark", "text": "the Broken Tower on the skyline", "where": [520, 90, 60],
                            "tags": ["landmark", "site", "s9"], "place": "site:s9"})
    H.s.npcs.index[n.id]["town"] = "t1"
    H.s.npcs.index[kin] = {"id": kin, "name": "Lina Doe", "first": "Lina", "sex": "f", "age": 27.0, "alive": True, "town": "t1"}
    return n


def table_memory():
    from sentient.hollow import background as BG
    from sentient.hollow import devices as D
    from sentient.hollow import dev_memory as M
    from sentient.hollow import economy as ECO
    from sentient.life.memory import GAME_DAY, GAME_HOUR
    t = Table("memory")
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    n = reader(t, t.her())
    ah = n.d["ahold"]
    end0 = ah["end_t"]
    check(abs(end0 - H.now() - M.HOLD_H * GAME_HOUR) < 1.0 and t.steps() == ["ready", "locked"] and t.why("free") is None
          and t.why("scramble") == "Nothing read yet.", "memory's panel: a session of an hour and a half at most; the halo can be "
          "lifted at any time")

    def on(secs, shield=0.0):
        """The clock on a second at a time, her will held where the test wants it."""
        for _ in range(int(secs)):
            a = n.d.get("ahold")
            if a is not None:
                a["shield"] = shield
            t.run(1.0)
    on(10)
    v = t.vals()
    p1 = v["read"]
    check(0.19 <= p1 <= 0.21 and v["got_home"] == "Ashford" and v["got_kin"] == "not yet" and "t1" in hive["known"]
          and v["next"] == "the places she knows" and dev["st"]["on"] is True and dev["st"]["img"],
          "memory's panel: %.2f read, her home taken (%s), next %s %s; the cloud shows %s"
          % (p1, v["got_home"], v["next"], v["next_in"], v["cloud"]))
    # the dial: a slower reading, and not a moment longer under the halo (audit F4)
    ex0, held0 = K.exposure(H, hive, dev, 0, n, None), t.P.exposure(H, hive, dev, 0)["held_s"]
    check(t.dial("filaments", 0.5) == "ok" and ah["end_t"] <= end0 and t.P.exposure(H, hive, dev, 0)["held_s"] <= held0 + 1e-6
          and abs(K.exposure(H, hive, dev, 0, n, None)["reading"] - 0.5 * ex0["reading"]) < 0.01,
          "memory's dial: half the pace - %.2f of her in what is left, not %.2f, and her end no later (%.1f s on: where the "
          "reading would have been through)"
          % (K.exposure(H, hive, dev, 0, n, None)["reading"], ex0["reading"], ah["end_t"] - H.now()))
    on(4)
    check(abs(t.vals()["read"] - p1 - 0.5 * 4.0 / GAME_HOUR) < 0.004, "memory's dial: ... and so it reads (%.3f)" % t.vals()["read"])
    # stilled: the reading falls still over ten seconds and takes nothing more; the hive's service sets it going again
    p2 = t.vals()["read"]
    check(t.press("still") == "ok" and t.steps() == ["run", "locked"] and t.why("still") == "The filaments are still.",
          "memory's way out: the filaments stilled (%s)" % t.said)
    on(5)
    mid = t.vals()
    on(6)
    p3 = t.vals()["read"]
    on(4)
    check(p2 < mid["read"] < p3 and abs(p3 - p2 - 0.5 * 0.5 * M.FADE_S / GAME_HOUR) < 0.003 and t.vals()["read"] == p3
          and mid["fading"] and t.steps() == ["done", "ready"] and dev["st"]["img"] == [] and dev["st"]["on"] is False
          and K.exposure(H, hive, dev, 0, n, None)["reading"] == 0.0 and K.lamp(H, hive, dev) == "still",
          "memory: it falls still over %g s (%.3f, %.3f, %.3f) and reads no more; the cloud is dark"
          % (M.FADE_S, p2, mid["read"], p3))
    check(K.retune(H, hive, dev, "p") is False and "still" in dev["sess"][0] and K.retune(H, hive, dev, "hive") is True
          and t.P.dial(dev, "filaments") == 1.0 and t.vals()["reading"] and ah["end_t"] <= end0,
          "memory: only the hive's service takes the reading up again - and not for longer")
    # let be before it was through: it counts as done (audit F4), nothing past the thresholds it reached
    t.press("still")
    faces, k0 = hive.get("faces", 0), dev["sess"][0]["k"]
    on(max(1.0, ah["end_t"] - H.now() + 2.0))
    s = dev["sess"][0] or {}
    check(s.get("done") and s["k"] == k0 and s["p"] < 1.0 and n.d["taken"].get("read") is True and hive.get("faces", 0) == faces
          and ah.get("sdone") is not None, "memory: her session over with %.2f of her read - she counts as read, and is never sent back" % s.get("p", 0))
    m0 = D.body_mark(n.body)
    if n.d.get("ahold") is not None:
        check(t.press("free") == "ok" and dev["occ"][0] is None and not D.body_worse(m0, n.body), "memory: the halo lifted, she is no worse (%s)" % t.said)
    # whom she loves: gone from her a while - and less long when the filaments lay still first
    spans = {}
    for who, first in (("reader_soft", True), ("reader_torn", False)):
        w = reader(t, t.FZ.HS.woman(H, who, seed=9, age=31.0), kin="kin_" + who)
        t.FZ.hold_with_clock(H, hive, dev, w, 0)
        n = w
        on(36)
        got = t.vals()
        if first:
            t.press("still")
            on(12)
        m0 = D.body_mark(w.body)
        check(got["got_kin"] == "Lina" and got["got_places"] and t.press("free") == "ok" and not D.body_worse(m0, w.body),
              "memory: %s - %s; %s; the halo off, no worse" % (got["got_home"], got["got_places"], got["got_kin"]))
        gaps = M.gaps_now(w.d["med"], H.now())
        spans[who] = [(g["until"] - H.now()) / GAME_DAY for g in gaps]
    check(len(spans["reader_soft"]) == 1 and len(spans["reader_torn"]) == 1 and 0.39 <= spans["reader_soft"][0] <= 1.0
          and 1.0 <= spans["reader_torn"][0] <= 3.0, "memory: her sister's name is back in %.1f game days, the filaments still before "
          "she was lifted; in %.1f, lifted from under them" % (spans["reader_soft"][0], spans["reader_torn"][0]))
    # scrambled: the hive loses what it read of her here, and she keeps every name
    w = n = reader(t, t.FZ.HS.woman(H, "reader_noise", seed=12, age=26.0), kin="kin_noise")
    for book in ("known", "known_places", "lures"):
        hive[book] = {}
    hive["known"]["t9"] = {"x": 1, "z": 1, "t": 1.0, "how": "seen", "by": "a1", "name": "Elsewhere"}
    t.FZ.hold_with_clock(H, hive, dev, w, 0)
    on(34)
    had = (sorted(hive["known"]), len(hive["known_places"]), sorted(hive["lures"]))
    hive["alarm"] = 0.0
    check(t.press("scramble") == "ok" and had == (["t1", "t9"], 1, ["kin_noise"]) and sorted(hive["known"]) == ["t9"]
          and not hive["known_places"] and not hive["lures"] and hive["alarm"] == 0.0 and "scramble" in dev.get("sab", {}),
          "memory: scrambled - the hive has lost %s and what else it read of her, and does not know yet (%s)" % (had[0][0], t.said))
    faces = hive.get("faces", 0)
    t.run(1.0)
    check(dev["st"]["img"] == ["blur"] and t.why("scramble") == "It is noise already." and t.vals()["got_home"] == "lost in the noise",
          "memory: ... the cloud over her is noise")
    on(20)
    check(dev["sess"][0]["done"] and w.d["taken"].get("read") is True and hive.get("faces", 0) == faces and not hive["lures"]
          and sorted(hive["known"]) == ["t9"], "memory: read to its end, it takes nothing - and she is never sent back for it")
    if w.d.get("ahold") is not None:
        t.press("free")
    check(not M.gaps_now(w.d["med"], H.now()) and "stale" not in (dev.get("proc") or {}), "memory: ... she has lost no name to it")
    # out of the world, in a factory hive: her record read through the background's queue, a few a beat
    w = reader(t, t.FZ.HS.woman(H, "reader_out", seed=14, age=40.0), kin="kin_out")
    H.s.npcs._write(w.d)
    t.FZ.hold_with_clock(H, hive, dev, w, 0, in_world=False)
    sm = H.s.npcs.index[w.id]
    sm["taken"]["end_t"] = H.now() + 3.0 * GAME_HOUR
    H.s.npcs.records.setdefault(w.id, w.d)
    H.s.clock.t += 2.0 * GAME_HOUR
    K.bg(H, hive, dev, 0, w.id, sm, 2.0 * GAME_HOUR, H.now())
    waits = BG.queued(hive, ("memory", w.id)), sm["taken"].get("read"), "kin_out" in hive["lures"]
    K.bg(H, hive, dev, 0, w.id, sm, 1.0, H.now() + 1.0)
    again = BG.queued(hive)
    BG.io_step(H, hive, H.now())
    rec = H.s.npcs.records[w.id]
    check(waits == (True, None, False) and again == 1 and rec["taken"].get("read") is True and sm["taken"].get("read") is True
          and "kin_out" in hive["lures"] and len(M.gaps_now(rec["med"], H.now())) == 1 and dev["sess"][0]["done"]
          and BG.queued(hive) == 0, "memory (background): her record is read by the queue, once, and marked")
    check(ECO.usable(dev), "memory: the chair still stands ready for the next")


def test_memory():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_memory as M
    from sentient.life.memory import GAME_HOUR, GAME_DAY
    from sentient.life.npc import NPC
    H = fake_h()
    s = H.s
    for t in (town("t1", "Ashford", 300, 300), town("t2", "Brightwater", -400, 200), town("t3", "Coldharbour", 900, -100),
              town("t4", "Veil", 1500, 1500)):
        s.town_by_id[t["id"]] = t
        s.towns.append(t)
    hive = hive_rec(H)
    K = D.KINDS["memory"]
    check(isinstance(K, M.Memory), "memory: the full kind is registered")
    check("filaments" in K.describe and "needle" not in K.describe and not hasattr(M, "BLEED_ML")
          and all(kind_ in ("pressure", "touch") and inten <= 0.1 for _, kind_, inten in K.touches)
          and all(part in ("head", "l_forearm", "r_forearm") for part, _, _ in K.touches),
          "memory: a halo of filaments resting on her hair - no needle, nothing that hurts (touches %s)" % (K.touches,))

    class FakeX:
        guilds = {"t1": {"members": ["cap1", "cap2"], "known": {
            "ht:t4": {"kind": "hidden_town", "id": "t4", "name": "Veil", "x": 1500, "z": 1500},
            "site:k1": {"kind": "site", "name": "the Old Spire", "x": 640, "y": 80, "z": 410},
            "res:iron:3,4": {"kind": "resource", "name": "iron in the hills", "x": 200, "y": 70, "z": 260}}}}

        def is_explorer(self, nid):
            return nid in self.guilds["t1"]["members"]
    s.explorers = FakeX()

    def craft(nid, seed, first):
        d = person(nid, town_id="t1", seed=seed, first=first)
        d["family"] = {"mother": "m1", "father": "f1", "children": ["c1"], "siblings": ["s1", "s2", "s3"], "spouse": None}
        d["knows_towns"] = ["t1", "t3"]
        d["mind"] = {"rel": {"fr1": {"like": 0.6}, "fr2": {"like": 0.6}, "fr3": {"like": 0.8}, "fr4": {"like": 0.2},
                             "ax1": {"like": 0.7}, "m1": {"like": 0.7, "kin": "mother"}},
                     "memories": [
                         {"t": 1.0, "kind": "landmark", "text": "I could see the roofs of Brightwater", "where": [-400, 70, 200],
                          "tags": ["landmark", "town", "t2"], "place": "town:t2"},
                         {"t": 2.0, "kind": "landmark", "text": "I saw the Broken Tower on the skyline", "where": [520, 90, 60],
                          "tags": ["landmark", "site", "s9"], "place": "site:s9"},
                         {"t": 3.0, "kind": "discovered", "text": "there's a new bakery in town", "where": [301, 65, 296],
                          "tags": ["shop", "bakery"], "place": "b:12"},
                         {"t": 4.0, "kind": "talk", "text": "we talked about the harvest", "where": [300, 65, 300], "tags": []},
                         {"t": 5.0, "kind": "landmark", "text": "a peak somewhere", "where": None, "tags": ["landmark", "peak"]}]}
        return d
    others = [("m1", "f", 55, "t1", "Marta"), ("f1", "m", 57, "t1", "Oswin"), ("c1", "f", 12, "t1", "Pip"),
              ("s1", "f", 26, "t1", "Lina"), ("s2", "m", 22, "t1", "Tam"), ("s3", "f", 24, "t3", "Juno"), ("fr1", "f", 31, "t1", "Odile"),
              ("fr2", "f", 29, "t2", "Wren"), ("fr3", "m", 30, "t1", "Gareth"), ("fr4", "f", 33, "t1", "Ilse"),
              ("ax1", "f", 30, "t1", "Nell")]
    for oid, sex, age, tid, first in others:
        s.npcs.index[oid] = {"id": oid, "name": first + " Doe", "first": first, "sex": sex, "age": age, "alive": True, "town": tid}
    s.npcs.index["ax1"]["ax"] = "captive"
    want = {"m1": "mother", "s1": "sister", "fr1": "friend"}
    # ---- in the world
    dev = dev_rec(hive, "memory")
    n, ah = hold(H, hive, dev, craft("cap1", 11, "Agnes"))
    K.on_enter(H, hive, dev, 0, n, ah, H.now())
    blood0 = n.body.blood
    head0 = n.body.parts["head"]["pain"]
    evs = run_ticks(H, K, hive, dev, n, ah, 0.5 * GAME_HOUR)
    K.work(H, hive, dev, 5.0, H.now())
    check(dev["st"]["on"] is True and dev["st"]["img"], "memory: while it reads, the light cloud shows %s" % dev["st"]["img"])
    evs += run_ticks(H, K, hive, dev, n, ah, 0.6 * GAME_HOUR)
    order = [e for e in evs if e.startswith("taken_")]
    check(order == ["taken_home", "taken_map", "taken_kin", "taken_face"], "memory: home, the map, kin, a face - in that order %s" % order)
    check("read" in evs and ah["read"] == 1.0, "memory: a session of about a game hour reads her out")
    known = hive["known"]
    check(set(known) >= {"t1", "t2", "t3", "t4"} and known["t1"]["how"] == "memory" and known["t1"]["by"] == "cap1",
          "memory: her home, the towns she saw and knows, the guild's hidden town are learned %s" % sorted(known))
    kp = hive["known_places"]
    check({"site:s9", "b:12", "site:k1", "res:iron:3,4"} <= set(kp) and kp["site:k1"].get("guild") == "t1",
          "memory: her places and the guild's whole map go to known_places %s" % sorted(kp))
    lures = hive["lures"]
    check({k: v["rel"] for k, v in lures.items()} == want and all(v["kin_of"] == "cap1" and v["voice"] is False for v in lures.values()),
          "memory: lure profiles for her mother, sister and close woman friend in her town only %s" % sorted(lures))
    check(lures["m1"]["name"] == "Marta", "memory: a profile carries the name she calls her by")
    check(hive["faces"] == 1, "memory: a face for a Mask")
    check(n.d["taken"].get("read") is True and s.npcs.index["cap1"]["taken"].get("read") is True, "memory: her record and the index are marked read")
    gaps = n.d["med"].get("memgap") or []
    now = H.now()
    check(sorted(g["who"] for g in gaps) == sorted(want) and all(now + GAME_DAY * 0.99 <= g["until"] <= now + 3.01 * GAME_DAY for g in gaps),
          "memory: she cannot recall their names for one to three game days")
    check(n.body.parts["head"]["pain"] <= head0 + 1e-9 and abs(blood0 - n.body.blood) < 1e-6,
          "memory: no nosebleed and no head-pain spike (blood %.0f -> %.0f ml, head pain %.2f -> %.2f)"
          % (blood0, n.body.blood, head0, n.body.parts["head"]["pain"]))
    check(not s.app.fx("hollow_bleed") and ah.get("dazed") is True, "memory: no fx hollow_bleed; she comes out dazed (ah)")
    check([g["who"] for g in M.gaps_now(n.d["med"], now)] == [g["who"] for g in gaps] and not M.gaps_now(n.d["med"], now + 3.01 * GAME_DAY)
          and M.MEMGAP_MAX_D <= 5.0, "memory: the gaps are bounded - every name back within three game days (never past %g)" % M.MEMGAP_MAX_D)
    K.work(H, hive, dev, 5.0, H.now())
    check(dev["st"]["on"] is False and dev["st"]["img"] == [], "memory: done, the halo goes dark")
    check(K.tick(H, hive, dev, 0, n, ah, 5.0, H.now()) == [], "memory: nothing more once read")
    # her shield slows the filaments (and her mind hears them press on it)
    dev3 = dev_rec(hive, "memory", 3)
    n3, ah3 = hold(H, hive, dev3, craft("cap3", 13, "Hedda"))
    ah3["shield"] = 1.0
    evs = run_ticks(H, K, hive, dev3, n3, ah3, GAME_HOUR)
    check(0.25 <= ah3["read"] <= 0.35 and "shield" in evs, "memory: a full shield slows the reading to %.2f an hour" % ah3["read"])
    # lifted early: the after-effects (the gaps alone), and the session is gone
    b3 = n3.body.blood
    h3 = n3.body.parts["head"]["pain"]
    K.on_free(H, hive, dev3, 0, "cap3", n3, "p1", "freed")
    check(abs(b3 - n3.body.blood) < 1e-6 and n3.body.parts["head"]["pain"] <= h3 + 1e-9 and dev3["sess"][0] is None
          and not s.app.fx("hollow_bleed"), "memory: lifted early, no bleeding and no head pain; the session ends")
    # ---- out of the world: the same on her record, loaded once
    dev2 = dev_rec(hive, "memory", 2)
    d2 = craft("cap2", 12, "Bea")
    d2["taken"] = {"hive": "h1", "stage": "held"}
    d2["med"] = {"strain": 0.1, "memgap": []}
    blood2 = d2["body"]["blood"] if isinstance(d2.get("body"), dict) else None
    if blood2 is None:
        d2["body"] = NPC(dict(d2)).body.to_json()
        blood2 = d2["body"]["blood"]
    s.npcs.records["cap2"] = json.loads(json.dumps(d2))
    # (her session's clock out of the world, F-1: a session long enough for a whole reading at the background's pace -
    #  her will still holding a little back, BG_SHIELD - the kind's bg runs only up to its end)
    sm2 = index_of(d2, ax="captive", taken={"hive": "h1", "stage": "held", "dev": dev2["id"], "slot": 0,
                                            "end_t": round(H.now() + 2.0 * GAME_HOUR, 1)})
    s.npcs.index["cap2"] = sm2
    dev2["occ"][0] = "cap2"
    for oid in want:
        hive["lures"].pop(oid, None)
    hive["known"].pop("t1", None)
    s.npcs.loads = 0
    K.bg(H, hive, dev2, 0, "cap2", sm2, 0.3 * GAME_HOUR, H.now())
    check("t1" in hive["known"] and s.npcs.loads == 0, "memory (background): her home town from the index, no record read yet")
    H.s.clock.t += GAME_DAY
    K.bg(H, hive, dev2, 0, "cap2", sm2, GAME_DAY, H.now())
    rec = s.npcs.records["cap2"]
    check(s.npcs.loads == 1, "memory (background): the record is loaded once, at the end")
    check(rec["taken"].get("read") is True and sm2["taken"].get("read") is True, "memory (background): marked read in the record and the index")
    check({k for k, v in hive["lures"].items() if v["kin_of"] == "cap2"} == set(want), "memory (background): her lure profiles")
    check(sorted(g["who"] for g in rec["med"]["memgap"]) == sorted(want) and sm2["med"]["memgap"], "memory (background): her gaps")
    head2 = ((d2.get("body") or {}).get("parts") or {}).get("head", {}).get("pain", 0.0)
    check(abs(blood2 - rec["body"]["blood"]) < 1e-6 and rec["body"]["parts"]["head"]["pain"] <= head2 + 1e-9,
          "memory (background): no nosebleed and no headache in her record")
    check(rec["med"].get("strain") == 0.1, "memory (background): her record keeps the index's med")
    # ---- out of the world, her session's end comes first (F-1): the reading stops there, nothing more is taken
    dev4 = dev_rec(hive, "memory", 4)
    d4 = craft("cap4", 14, "Ivy")
    d4["taken"] = {"hive": "h1", "stage": "held"}
    d4["med"] = {"memgap": []}
    if not isinstance(d4.get("body"), dict):
        d4["body"] = NPC(dict(d4)).body.to_json()
    s.npcs.records["cap4"] = json.loads(json.dumps(d4))
    sm4 = index_of(d4, ax="captive", taken={"hive": "h1", "stage": "held", "dev": dev4["id"], "slot": 0,
                                            "end_t": round(H.now() + 0.5 * GAME_HOUR, 1)})
    s.npcs.index["cap4"] = sm4
    dev4["occ"][0] = "cap4"
    s.npcs.loads = 0
    t4 = H.now()
    H.s.clock.t += GAME_DAY
    K.bg(H, hive, dev4, 0, "cap4", sm4, GAME_DAY, H.now())
    p4 = float((dev4.get("sess") or [{}])[0].get("p", 0.0)) if dev4.get("sess") and dev4["sess"][0] else 0.0
    want4 = 0.5 * (1.0 - M.SHIELD_K * M.BG_SHIELD) / M.READ_H
    check(abs(p4 - want4) < 1e-3 and s.npcs.loads == 0 and not (sm4["taken"].get("read")),
          "memory (background): a game day out of sight, her half-hour session ends first - the reading stops at its end "
          "(%.3f of the reading, %.3f wanted), her record never read, nothing more taken" % (p4, want4))


def test_maw():
    """The Sorting Maw (unit): its search, its scan and its band - a removable band round her left wrist, never a mark,
    nothing that hurts; an older save's glyph gives way to it; the band is hers only while she is the hive's; a glyph
    fades within three game days of her release and a "scar" reads as faded; the same out of the world."""
    from sentient.hollow import devices as D
    from sentient.hollow import dev_maw as MW
    from sentient.hollow import dev_cradle as DCR
    from sentient.life.memory import GAME_DAY
    H = fake_h()
    s = H.s
    taken = []
    H.strip = lambda n, by=None, why="contact", hive=None: taken.append((n.id, by, why)) or 0
    H.first_station = lambda hive, n: None
    hive = hive_rec(H)
    K = D.KINDS["maw"]
    check(isinstance(K, MW.Maw), "maw: the full kind is registered")
    words = K.describe + " " + K.label
    check("band" in words and "pockets" in words and not any(w in words.lower() for w in ("feeler", "strip", "burn", "mark", "brand")),
          "maw: it empties her pockets into its tray and bands her wrist - no feelers, nothing burned or marked: %r" % K.describe)
    check(K.touches and all(part in ("l_hand", "r_hand") and kind_ == "pressure" and inten <= 0.2 for part, kind_, inten in K.touches),
          "maw: it touches her hands only, lightly (<= 0.2; no tickle, no grab, nothing at the neck): %s" % (K.touches,))
    check(MW.PHASES == ("search", "scan", "band") and MW.TRAY == "What it took from her pockets", "maw: search / scan / band; its tray")
    dev = dev_rec(hive, "maw")
    n, ah = hold(H, hive, dev, person("cap9", town_id="t1", seed=19, first="Ilse"))
    check(n.d["med"].get("mark") is True, "maw: (she comes with an older save's glyph on her hand)")
    K.on_enter(H, hive, dev, 0, n, ah, H.now())
    hand0 = n.body.parts["l_hand"]["pain"]
    evs = run_ticks(H, K, hive, dev, n, ah, 6.5, dtc=0.5)
    band = MW.band_of(hive, n.id)
    med, tk, sm = n.d["med"], n.d["taken"], s.npcs.index[n.id]
    check(evs == ["search", "band", "through"] and taken == [(n.id, "a1", "maw")],
          "maw: the search (her pockets emptied by the Keeper's hand), the band, through - in that order (%s)" % evs)
    check(med.get("band") == band and tk.get("band") == band and tk.get("mark") is True and (sm.get("med") or {}).get("band") == band
          and MW.band_on(n.d), "maw: a band round her left wrist - her record, the hive's book, the index (%s)" % band)
    check(not med.get("mark") and not (sm.get("med") or {}).get("mark") and not DCR.mark_glows(n.d, H.now()),
          "maw: no mark - an older save's glyph gives way to the band")
    check(n.body.parts["l_hand"]["pain"] <= hand0 + 1e-9 and not s.app.fx("hollow_mark")
          and any(m.get("band") and m.get("id") == n.id for m in s.app.fx("hollow_maw")),
          "maw: nothing burns or hurts (left hand pain %.2f -> %.2f), no fx hollow_mark - the band's fx" % (hand0, n.body.parts["l_hand"]["pain"]))
    n.d.pop("taken", None)
    check(not MW.band_on(n.d), "maw: the band is hers only while she is the hive's - it comes off with her release")
    # a glyph from an older save fades within three game days of her release; a "scar" reads as faded
    now = H.now()
    fade = [DCR.mark_glows({"med": {"mark": True}, "taken": {"hive": "h1"}}, now),
            DCR.mark_glows({"med": {"mark": True}, "was_taken": {"back": now - 2.9 * GAME_DAY}}, now),
            not DCR.mark_glows({"med": {"mark": True}, "was_taken": {"back": now - 3.1 * GAME_DAY}}, now),
            not DCR.mark_glows({"med": {"mark": "scar"}, "was_taken": {"back": now - 10 * GAME_DAY}}, now),
            not DCR.mark_glows({"med": {"mark": "scar"}, "was_taken": {"back": now - 0.04 * GAME_DAY}}, now),
            not DCR.mark_glows({"med": {"mark": "scar"}}, now)]
    check(all(fade) and DCR.MARK_FADE_D <= 3.0, "maw: an older save's glyph glows while she is theirs and fades within three game days "
          "of her release; an old 'scar' reads as faded (%s)" % fade)
    # out of the world: the same band on her record and the index, never a mark
    dev2 = dev_rec(hive, "maw", 2)
    d2 = person("cap8", town_id="t1", seed=18, first="Nora")
    d2["taken"] = {"hive": "h1", "stage": "held", "mark": True}
    d2["med"] = {"mark": "scar"}
    s.npcs.records["cap8"] = json.loads(json.dumps(d2))
    sm2 = index_of(d2, ax="captive", taken={"hive": "h1", "stage": "held", "dev": dev2["id"], "slot": 0})
    s.npcs.index["cap8"] = sm2
    released = []
    H.devices.release_record = lambda nid, why: released.append((nid, why))
    H.pen_for = lambda hive: None
    K.bg(H, hive, dev2, 0, "cap8", sm2, 5.0, H.now())
    rec = s.npcs.records["cap8"]
    band2 = MW.band_of(hive, "cap8")
    check(sm2["med"].get("band") == band2 and rec["med"].get("band") == band2 and rec["taken"].get("band") == band2
          and not sm2["med"].get("mark") and not rec["med"].get("mark") and released == [("cap8", "intake")],
          "maw (background): banded in her record and the index - an old 'scar' gone - and on her way")


def table_maw():
    from sentient.hollow import background as BG
    from sentient.hollow import dev_cradle as CR
    from sentient.hollow import dev_maw as MW
    from sentient.items import items as I
    from sentient.life.memory import GAME_HOUR
    t = Table("maw")
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    for i in (905, 906):
        t.FZ.HS.device(H, hive, "cradle", deck=1, i=i)                 # (where it sends the frightened first)
    at = dev["stand"] if dev.get("stand") else dev["a"]

    def someone(nid, seed, age):
        """Somebody in the world, her pockets empty."""
        x = t.FZ.HS.woman(H, nid, seed=seed, age=age)
        x.inv.slots[:] = [None] * len(x.inv.slots)
        H.s.npcs.active[nid] = x
        return x
    keeper = someone("a_keeper", 70, 40.0)                               # (a stand-in body for the unit that brings them)
    keeper.d["hollow"] = {"caste": "keeper", "haul": []}
    keeper.pos = [at[0] + 0.5, float(at[1]), at[2] + 0.5]
    hive["units"] = ["a_keeper"]
    stored = []
    H.deposit = lambda hv, items, money=0.0, why="haul": stored.extend(items)

    def strip(n, by=None, why="contact", hive=None):
        got = [it for it in n.inv.slots if it]
        n.inv.slots[:] = [None] * len(n.inv.slots)
        keeper.d["hollow"].setdefault("haul", []).extend(got)
        return len(got)
    H.strip = strip
    first = t.empty()
    first.inv.slots[:] = [None] * len(first.inv.slots)
    first.d["med"].pop("band", None)
    first.d["taken"].pop("band", None)
    first.d["taken"].pop("mark", None)
    check(K.intake(H, hive, dev, first, "a_keeper") is None and first.d["ahold"]["mw"]["ph"] == 0, "maw: a Keeper walks her in")
    t.run(0.5)
    v = t.vals()
    check(v["now"] == "searching her pockets" and v["home"] == "it does not know" and v["took"] == [] and K.lamp(H, hive, dev) == "search"
          and t.why("jaw") == "Someone is in it." and t.why("back") == "Its crop is empty.",
          "maw's panel: a woman in the arch, her pockets searched; its jaw cannot be jammed over anybody")
    # her band stayed: through without one
    t.run(2.2)
    v = t.vals()
    check(v["now"] == "the light goes over her" and v["way"]["n"] == {"scan": 1} and v["band"].endswith(" s") and t.why("stay") is None,
          "maw: two seconds in, the light goes over her; the band comes %s" % v["band"])
    check(t.press("stay") == "ok" and t.why("stay") == "The band stays open for her." and t.vals()["band"].startswith("held open"),
          "maw: the banding stayed, for her (%s)" % t.said)
    t.run(2.0)
    v = t.vals()
    check(v["late"] and v["now"] == "letting her by without a band" and v["way"]["e"]["e4"] == 1.0 and v["way"]["e"]["e2"] == 0.0
          and K.lamp(H, hive, dev) == "by" and t.why("free") is None, "maw: the light, and no band after it")
    t.run(2.0)
    t.run(0.2)                                                           # (moved on at the hive's next beat)
    tk = first.d.get("taken") or {}
    to = [b["to"] for b in dev["proc"]["book"]]
    check(dev["occ"][0] is None and first.d.get("ahold") is not None and not first.d["med"].get("band") and not tk.get("band")
          and not tk.get("mark") and to == ["Hush Cradle"], "maw: she went on without a band - nothing the hive could find her by (sent to %s)" % to)
    # the next one, with something in her pockets; the Keeper has more of hers in its haul
    w = someone("second", 71, 28.0)
    w.inv.slots[0] = I.make("bread", 2)
    keeper.d["hollow"]["haul"] = [dict(I.make("ring_gold", 1), name="Ilsa's ring"), I.make("bread", 1)]
    r = K.intake(H, hive, dev, w, "a_keeper")
    check(r is None and not keeper.d["hollow"].get("haul") and dev["occ"][0] == "second",
          "maw: a Keeper walks the next one in; its hands are empty after (%s)" % r)
    rows = t.vals()["took"]
    check([(r["k"], r["n"]) for r in rows] == [("ring_gold", 1), ("bread", 1), ("bread", 2)] and rows[0]["label"] == "Ilsa's ring"
          and len({r["i"] for r in rows}) == 3, "maw's crop: what it took off her on the way, and out of her pockets (%s)" % [r["label"] for r in rows])
    t.run(0.1)
    t.run(4.4)
    check(t.why("stay") == "Too late." and w.d["med"].get("band") == MW.band_of(hive, "second") and t.vals()["band"] == "round her left wrist"
          and t.vals()["banded"] >= 1, "maw: banded after four seconds; too late to stay it")
    check(t.press("back", arg="ring_gold.1") == "ok" and t.pack().get("ring_gold") == 1 and len(t.vals()["took"]) == 2,
          "maw: her ring taken back out of the crop (%s)" % t.said)
    check(t.press("back", arg="ring_gold.1") != "ok" and t.press("back", arg="anything") != "ok" and t.press("back", arg=0) != "ok"
          and len(t.vals()["took"]) == 2, "maw: only what lies in it")
    slots = H.s.player.inv.slots
    kept, slots[:] = list(slots), [I.make("stone", 64) for _ in slots]
    full = t.press("back", arg="bread.1")
    slots[:] = kept
    check(full == "full" and len(t.vals()["took"]) == 2, "maw: a full pack takes nothing out of the crop")
    check(t.press("free") == "ok" and dev["occ"][0] is None and w.d.get("ahold") is None, "maw: pulled out from under the ribs (%s)" % t.said)
    # an hour later a unit at the arch carries the rest down; unseen, it is simply done
    t.run(0.5 * GAME_HOUR)
    check(len(MW.crop(dev)) == 2 and not dev["proc"].get("due"), "maw's crop: half an hour later it lies there still")
    t.run(0.6 * GAME_HOUR)
    check(MW.crop(dev) == [] and [it["k"] for it in keeper.d["hollow"]["haul"]] == ["bread", "bread"] and not dev["proc"].get("due") and stored == [],
          "maw's crop: after the hour the hive's Keeper at the arch has it in its hands")
    dev["proc"].update(items=[I.make("bread", 1)], crop_t=H.now())
    keeper.pos = [at[0] + 40.0, float(at[1]), at[2] + 0.5]
    t.run(1.1 * GAME_HOUR)
    check(len(MW.crop(dev)) == 1 and dev["proc"].get("due") is True, "maw's crop: nobody at the arch and the player beside it - it waits there (a chore)")
    was = list(H.s.player.pos)
    H.s.player.pos = [dev["a"][0] + 300.0, 60.0, dev["a"][2]]
    t.run(1.0)
    check(MW.crop(dev) == [] and [it["k"] for it in stored] == ["bread"], "maw's crop: nobody looking, it was carried down to the stores")
    H.s.player.pos = was
    # the jaw jammed: nobody in, until the hive's own hand frees it
    check(t.press("jaw") == "ok" and dev["jam"] is True and t.why("jaw") == "It is jammed already." and "jaw" in dev["sab"]
          and t.vals()["now"].startswith("jammed"), "maw: the jaw jammed (%s)" % t.said)
    n3 = someone("third", 72, 36.0)
    check(K.intake(H, hive, dev, n3, "a_keeper") == "busy" and dev["occ"][0] is None and n3.d.get("ahold") is None,
          "maw: jammed it takes nobody in - her Keeper waits with her before it")
    check(K.unjam(H, hive, dev, "p") is False and dev["jam"] is True and K.unjam(H, hive, dev, "a_keeper") is True and not dev.get("jam")
          and K.intake(H, hive, dev, n3, "a_keeper") is None, "maw: only the hive's own hand frees it, and it takes her in")
    t.empty()
    t.press("jaw")
    H.s.player.pos = [dev["a"][0] + 300.0, 60.0, dev["a"][2]]
    H.units_of = lambda hv, caste=None: ["a_keeper"]
    H.s.clock.t += CR.WRIGHT_S + 1.0
    K.work(H, hive, dev, 1.0, H.now())
    check(not dev.get("jam"), "maw: nobody looking, a Wright has freed the jaw")
    # out of the world in a factory hive: through by the background's queue
    w = t.FZ.HS.woman(H, "maw_out", seed=73, age=45.0)
    t.FZ.hold_with_clock(H, hive, dev, w, 0, in_world=False)
    sm = H.s.npcs.index[w.id]
    K.bg(H, hive, dev, 0, w.id, sm, 5.0, H.now())
    was = BG.queued(hive, ("maw", w.id)), dev["occ"][0]
    BG.io_step(H, hive, H.now())
    rec = H.s.npcs.records[w.id]
    check(was == (True, w.id) and dev["occ"][0] is None and rec["med"].get("band") == MW.band_of(hive, w.id)
          and (sm.get("taken") or {}).get("dev", "").split(":")[1] != "maw" and dev["proc"]["book"][-1]["who"] == t.P.first_name(sm),
          "maw (background): banded and on her way by the queue (to %s)" % dev["proc"]["book"][-1]["to"])


def test_organ():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_organ as O
    from sentient.life.memory import GAME_HOUR
    H = fake_h()
    hive = hive_rec(H)
    K = D.KINDS["organ"]
    a1 = dev_rec(hive, "organ", 1, a=(10, 60, 0))
    a2 = dev_rec(hive, "organ", 2, a=(12, 60, 0))
    n, ah = hold(H, hive, a1, person("v1", seed=3))
    K.on_enter(H, hive, a1, 0, n, ah, H.now())
    evs = run_ticks(H, K, hive, a1, n, ah, GAME_HOUR)
    hz = n.d["med"]["hoarse"]
    check(abs(hz - 0.06) < 0.002, "organ: her voice wears 0.06 a game hour (%.3f)" % hz)
    check("hum" in evs and n.body.parts["neck"]["pain"] >= 0.06, "organ: she hums; her throat aches")
    t0 = n.body.thirst
    run_ticks(H, K, hive, a1, n, ah, GAME_HOUR)
    check(n.body.thirst > t0, "organ: humming makes her thirsty")
    for _ in range(40):
        H.s.clock.t += 1.0
        K.work(H, hive, a1, 1.0, H.now())
        K.work(H, hive, a2, 1.0, H.now())
    st = a1["st"]
    check(st["n"] == 1 and abs(st["hum"] - 0.5) < 0.051 and a2["st"]["hum"] == st["hum"],
          "organ: one voice in two alcoves - the chord hums at %.2f on every alcove" % st["hum"])
    chords = [m for m in H.s.app.fx("hollow_chord") if not m.get("broken")]
    check(len(chords) >= 1 and any(k == "chorus" and src is None for k, src, _ in H.s.npcs.noises),
          "organ: near the player the lead alcove sounds the chord (fx and a noise people hear)")
    check(len(chords) <= 3, "organ: ... about every %d clock seconds (%d in 40 s)" % (O.CHORD_EVERY, len(chords)))
    al0 = hive["alarm"]
    ah["break"] = True
    evs = run_ticks(H, K, hive, a1, n, ah, 5.0)
    check("break" in evs and a1["st"]["brk"] >= 0.5 and abs(hive["alarm"] - al0 - O.BREAK_ALARM) < 1e-6,
          "organ: she breaks the chord - st.brk %.2f, the hive's alarm +%.2f" % (a1["st"]["brk"], hive["alarm"] - al0))
    check(any(m.get("broken") for m in H.s.app.fx("hollow_chord")), "organ: a dissonance (fx hollow_chord broken)")
    for _ in range(40):
        H.s.clock.t += 1.0
        K.work(H, hive, a1, 1.0, H.now())
    check(a1["st"]["brk"] == 0.0, "organ: the broken chord heals")
    sm = {"med": {"hoarse": 0.2}}
    K.bg(H, hive, a1, 0, "x", sm, 2 * GAME_HOUR, H.now())
    check(abs(sm["med"]["hoarse"] - 0.32) < 1e-6, "organ (background): hoarse 0.2 -> %.2f in two game hours" % sm["med"]["hoarse"])
    from sentient.hollow import alien_mind as AM
    calls = []
    orig = AM.on_alarm
    AM.on_alarm = lambda H_, hive_, why, nid, by, pos=None: calls.append((why, nid, by))
    try:
        K.on_free(H, hive, a1, 0, "v1", n, "p1", "freed")
        K.on_free(H, hive, a1, 0, "v1", n, None, "transfer")
    finally:
        AM.on_alarm = orig
    check(calls == [("chord", "v1", "p1")], "organ: freeing an alcove - the Cantor screeches (alien_mind.on_alarm 'chord'), a transfer not")


def test_dynamo():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_dynamo as Y
    from sentient.life.memory import GAME_HOUR
    H = fake_h()
    hive = hive_rec(H, units=["a7"])
    K = D.KINDS["dynamo"]
    dev = dev_rec(hive, "dynamo", slots=3)
    for i in range(3):
        nid = "wk%d" % i
        H.s.npcs.index[nid] = {"id": nid, "alive": True, "med": {"strain": 0.1}}
        dev["occ"][i] = nid
    for _ in range(60):
        H.s.clock.t += 1.0
        K.work(H, hive, dev, 1.0, H.now())
    st = dev["st"]
    check(abs(st["spin"] - 0.75) < 0.01 and st["n"] == 3 and st["jam"] is False, "dynamo: three walkers turn the wheel at %.2f rad/s" % st["spin"])
    K.work(H, hive, dev, 1200.0, H.now())
    check(st["spin"] == 0.75, "dynamo: a long beat settles on the walkers' pace")
    sm = H.s.npcs.index["wk0"]
    K.bg(H, hive, dev, 0, "wk0", sm, GAME_HOUR, H.now())
    check(abs(sm["med"]["strain"] - 0.17) < 1e-6, "dynamo (background): strain +0.07 a game hour")
    al0 = hive["alarm"]
    H.s.player.pos = [dev["a"][0] + 1.5, dev["a"][1] + 0.0, dev["a"][2] + 0.5]
    check(K.jam(H, hive, dev, "p1") is True and st["jam"] is True and st["spin"] == 0.0, "dynamo: jammed - the wheel stops")
    sp = [Y.spin_now(dev, H.now() + t) for t in (0.0, 0.5, 1.0, 1.9, 2.0)]
    check(abs(sp[0] - 0.75) < 0.01 and all(b < a for a, b in zip(sp, sp[1:])) and sp[-1] == 0.0,
          "dynamo: ... grinding down over two seconds, never at once (%s)" % [round(x, 2) for x in sp])
    check(H.s.app.fx("hollow_crack") and hive["alarm"] > al0, "dynamo: the jam cracks (fx) and the hive is alarmed")
    check(K.jam(H, hive, dev, "p1") is False, "dynamo: ... and cannot be jammed twice")
    K.work(H, hive, dev, 5.0, H.now())
    check(st["spin"] == 0.0, "dynamo: a jammed wheel stays still")
    s1 = sm["med"]["strain"]
    K.bg(H, hive, dev, 0, "wk0", sm, GAME_HOUR, H.now())
    check(sm["med"]["strain"] == s1, "dynamo: nobody walks a jammed wheel")
    check(K.unjam(H, hive, dev, "p1") is False and K.restart(H, hive, dev, "p1") is False and st["jam"] is True,
          "dynamo: the player cannot restart it")
    check(Y.unjam(H, hive, dev, "a7") is True and st["jam"] is False, "dynamo: the hive's own Wright frees the axle")
    # a walker in the world
    for i in range(3):
        dev["occ"][i] = None
    n, ah = hold(H, hive, dev, person("wk9", seed=4), slot=1)
    n.d["crown"] = {"hive": "h1", "by": "a1", "grip": 0.85}
    n.body.energy = 0.9
    K.on_enter(H, hive, dev, 1, n, ah, H.now())
    evs = run_ticks(H, K, hive, dev, n, ah, GAME_HOUR, slot=1)
    check("walk" in evs and abs(n.d["med"]["strain"] - 0.07) < 0.003, "dynamo: she walks; strain +0.07 a game hour (%.3f)" % n.d["med"]["strain"])
    dev["p"] = {"pace": 0.4}
    s0, e0 = n.d["med"]["strain"], n.body.energy
    n2_ = run_ticks(H, K, hive, dev, n, ah, GAME_HOUR, slot=1)
    check("walk" in n2_ and abs(n.d["med"]["strain"] - s0 - 0.028) < 0.002 and e0 - n.body.energy < 0.03,
          "dynamo: the wheel eased to 0.4, her strain and her strength go at 0.4 (%.3f)" % (n.d["med"]["strain"] - s0))
    dev["p"] = {}
    check(n.body.parts["l_foot"]["pain"] >= 0.1 and n.body.energy <= 0.9 - 0.079, "dynamo: aching feet, energy drained")
    for _ in range(30):
        H.s.clock.t += 1.0
        K.work(H, hive, dev, 1.0, H.now())
    check(abs(st["spin"] - 0.25) < 0.02 and st["n"] == 1, "dynamo: one walker, 0.25 rad/s (%.2f)" % st["spin"])
    sp = K.snap(H, dev, 1, n, ah)["sp"]
    check(abs(sp - 0.5) < 0.05, "dynamo: snap sp, her step speed on the turning rim (%.2f)" % sp)
    n.body.energy = 0.07
    evs = run_ticks(H, K, hive, dev, n, ah, 5.0, slot=1)
    check("collapse" in evs and ah.get("spent") is True and ah["walking"] is False, "dynamo: spent, she collapses (ah spent)")
    s0 = n.d["med"]["strain"]
    run_ticks(H, K, hive, dev, n, ah, GAME_HOUR, slot=1)
    check(n.d["med"]["strain"] - s0 >= 0.2, "dynamo: hanging spent in the wheel, her strain climbs fast toward the Cantor's limit")
    check(K.snap(H, dev, 1, n, ah)["sp"] == 0.0, "dynamo: no steps while she hangs")
    n.body.energy = 0.5
    evs = run_ticks(H, K, hive, dev, n, ah, 5.0, slot=1)
    check(ah.get("spent") is None and "walk" in evs, "dynamo: with strength back the crown drives her on")


def table_echo():
    from sentient.hollow import alloc as A
    from sentient.hollow import background as BG
    from sentient.hollow import cantor as CANTOR
    from sentient.hollow import dev_echo as E
    from sentient.hollow import dev_cradle as CR
    from sentient.life.memory import GAME_HOUR
    t = Table("echo")
    H, hive, dev, K = t.H, t.hive, t.dev, t.k
    n = t.her()
    ah = n.d["ahold"]
    H.s.npcs.index["kin1"] = {"id": "kin1", "name": "Marta Doe", "first": "Marta", "sex": "f", "age": 50.0, "alive": True}

    def on(secs, silence=0.0):
        for _ in range(int(secs)):
            a = n.d.get("ahold")
            if a is not None:
                a["silence"] = silence
            t.run(1.0)

    def lure(nid):
        hive["lures"]["kin1"] = {"kin_of": nid, "name": "Marta", "rel": "mother", "voice": False, "t": H.now(), "town": "t1"}
    lure(n.id)
    end0 = ah["end_t"]
    check(abs(end0 - H.now() - E.HOLD_H * GAME_HOUR) < 1.0 and t.why("free") is None and t.why("reed") is None
          and t.vals()["does"] == "drawing words out of her",
          "echo's panel: under the bell for an hour and a half at most; it can be lifted at any time")
    # one voice: a word of hers just said holds the plate back
    from sentient.hollow import captive_mind as CM
    on(30)
    CM._cm(n)["line_t"] = H.now()
    s0 = len(t.vals()["said"])
    on(2)
    held = len(t.vals()["said"])
    on(10)
    v = t.vals()
    check(s0 == held == 0 and len(v["said"]) == 1 and v["lines"] == 1 and v["said"][0]["line"],
          "echo: the plate waits while her own word is in the air, then draws its line out of her: %r" % v["said"][0]["line"])
    check(0.80 <= v["voice"] <= 0.86 and v["every"] == "36 min", "echo's panel: her voice %.2f learned; a line every %s" % (v["voice"], v["every"]))
    # learned to its end: the voice is kept, and what it can call with it is on the panel; she is still made to speak
    on(9)
    v = t.vals()
    idx = H.s.npcs.index[n.id]
    check(v["through"] and n.d["med"].get("voice") is True and idx["taken"].get("voice") is True and v["calls"] == [{"to": "Marta", "who": t.P.first_name(n)}]
          and dev["st"]["on"] is True and K.lamp(H, hive, dev) == "kept" and t.why("reed") == "Nothing to spoil.",
          "echo: her voice kept: it can call %s in the voice of %s - and the bell still makes her speak" % (v["calls"][0]["to"], v["calls"][0]["who"]))
    if n.d.get("ahold") is not None:
        check(t.press("free") == "ok" and dev["occ"][0] is None and dev["sess"][0] is None, "echo: the bell lifted (%s)" % t.said)
    # muffled: fewer lines, her voice learned more slowly, not a moment longer - and never kept, never a second session
    n = w = t.FZ.HS.woman(H, "muffled", seed=21, age=33.0)
    t.FZ.hold_with_clock(H, hive, dev, w, 0)
    lure(w.id)
    on(5)
    w.d["ahold"]["silence"] = 0.0
    end0, ex0, held0 = w.d["ahold"]["end_t"], K.exposure(H, hive, dev, 0, w, None)["voice"], t.P.exposure(H, hive, dev, 0)["held_s"]
    check(t.dial("bell", 0.3) == "ok" and w.d["ahold"]["end_t"] <= end0 and t.P.exposure(H, hive, dev, 0)["held_s"] <= held0 + 1e-6
          and K.exposure(H, hive, dev, 0, w, None)["voice"] <= 0.31 * ex0 + 0.01 and t.vals()["every"] == "2 h",
          "echo's dial: muffled to 0.3 - %.2f of her voice by its end, not %.2f; a line every %s; her end where it was"
          % (K.exposure(H, hive, dev, 0, w, None)["voice"], ex0, t.vals()["every"]))
    on(max(1.0, w.d["ahold"]["end_t"] - H.now() + 2.0))
    s = dev["sess"][0] or {}
    ix = H.s.npcs.index[w.id]
    check(s.get("done") and s["p"] < 0.5 and s.get("n", 0) == 0 and w.d["taken"].get("voice") == "part" and ix["taken"].get("voice") == "part"
          and not w.d["med"].get("voice") and not (ix.get("med") or {}).get("voice") and hive["lures"]["kin1"]["voice"] is False,
          "echo: her session over with %.2f of her voice learned: none is kept, no lure calls with it; she counts as heard" % s.get("p", 0.0))
    hive["doctrine"] = "archive"
    other = t.FZ.HS.device(H, hive, "echo", deck=1, i=902)
    snap = CANTOR.snapshot(H, hive, H.now())
    for c in snap["cands"]:
        # (what the hive knows of her - her taken mirror, the rules' idx.* and taken.*: alloc's snapshot contract)
        c.setdefault("idx", dict(H.s.npcs.index[c["nid"]]["taken"]))
    outs = [e for e in A.exits(snap) if e[1] == w.id]
    moves = [m for m in A.allocate(snap) if m[0] == w.id]
    check(len(outs) == 1 and outs[0][3] == "heard" and all(m[1] != other["id"] for m in moves),
          "echo: the Cantor moves her on (%s) - never to another bell (%s)" % (outs[0][3] if outs else None, [m[1] for m in moves]))
    if w.d.get("ahold") is not None:
        t.empty()
    K.retune(H, hive, dev, "hive")
    # the reed cracked: what it learns is a rattle; the hive hears it, and its Wright sets a new reed
    n = w = t.FZ.HS.woman(H, "rattle", seed=22, age=24.0)
    t.FZ.hold_with_clock(H, hive, dev, w, 0)
    lure(w.id)
    on(10)
    hive["alarm"] = 0.0
    check(t.press("reed") == "ok" and t.why("reed") == "It is cracked already." and K.exposure(H, hive, dev, 0, w, None)["voice"] == 0.0
          and K.lamp(H, hive, dev) == "rattle" and hive["alarm"] == 0.0 and "reed" in dev["sab"], "echo: the reed cracked, and nobody knows (%s)" % t.said)
    on(41)
    check(not w.d["med"].get("voice") and w.d["taken"].get("voice") == "part" and hive["lures"]["kin1"]["voice"] is False
          and "reed" not in dev.get("sab", {}) and abs(hive["alarm"] - 0.05) < 0.02 and E.cracked(dev),
          "echo: learned through it, her voice comes back a rattle - the hive hears that now (alarm %.2f), and nobody's voice is kept" % hive["alarm"])
    if w.d.get("ahold") is not None:
        t.press("free")
    check(K.retune(H, hive, dev, "p") is False and E.cracked(dev), "echo: a new reed is the hive's to set, never the player's")
    H.s.player.pos = [dev["a"][0] + 300.0, 60.0, dev["a"][2]]
    H.units_of = lambda hv, caste=None: ["u1"]
    H.s.clock.t += CR.WRIGHT_S + 1.0
    K.work(H, hive, dev, 1.0, H.now())
    check(not E.cracked(dev) and "stale" not in dev.get("proc", {}), "echo: nobody looking, a Wright has set a new reed in the bell")
    # out of the world, in a factory hive: her record marked by the background's queue
    w = t.FZ.HS.woman(H, "echo_out", seed=23, age=45.0)
    t.FZ.hold_with_clock(H, hive, dev, w, 0, in_world=False)
    lure(w.id)
    sm = H.s.npcs.index[w.id]
    K.bg(H, hive, dev, 0, w.id, sm, 2.0 * GAME_HOUR, H.now())
    rec = H.s.npcs.records[w.id]
    was = (rec.get("med") or {}).get("voice"), BG.queued(hive, ("echo", w.id))
    BG.io_step(H, hive, H.now())
    rec = H.s.npcs.records[w.id]
    check(was[1] is True and sm["med"].get("voice") is True and hive["lures"]["kin1"]["voice"] is True and rec["med"].get("voice") is True
          and rec["taken"].get("voice") is True and BG.queued(hive) == 0 and "owe" not in dev["sess"][0],
          "echo (background): her voice kept in the index at once, in her record by the queue")


def test_echo():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_echo as E
    from sentient.life.memory import GAME_HOUR, GAME_DAY
    H = fake_h()
    hive = hive_rec(H)
    hive["lures"] = {"m1": {"kin_of": "e1", "name": "Marta", "rel": "mother", "voice": False},
                     "s1": {"kin_of": "e1", "name": "Lina", "rel": "sister", "voice": False},
                     "x9": {"kin_of": "zz", "name": "Kit", "rel": "sister", "voice": False}}
    K = D.KINDS["echo"]
    dev = dev_rec(hive, "echo")
    n, ah = hold(H, hive, dev, person("e1", seed=5))
    K.on_enter(H, hive, dev, 0, n, ah, H.now())
    evs = run_ticks(H, K, hive, dev, n, ah, 0.7 * GAME_HOUR)
    K.work(H, hive, dev, 1.0, H.now())
    check(dev["st"]["on"] is True, "echo: st.on while the probe works")
    said = [t for nid, t in H.s.npcs.said if nid == "e1"]
    check(len(said) == evs.count("speak") == 1 and all(isinstance(t, str) and t for t in said),
          "echo: a line is forced out of her aloud every %d clock seconds (%d in 35 s)" % (E.SPEAK_EVERY, len(said)))
    check(E.kin_name(H, hive, n) in ("Marta", "Lina"), "echo: the lines name a woman read from her (%s): %r" % (E.kin_name(H, hive, n), said[:1]))
    evs += run_ticks(H, K, hive, dev, n, ah, 0.4 * GAME_HOUR)
    check("voice" in evs and n.d["med"].get("voice") is True and n.d["taken"].get("voice") is True,
          "echo: after about a game hour her voice is kept (med.voice, taken.voice)")
    check(hive["lures"]["m1"]["voice"] and hive["lures"]["s1"]["voice"] and not hive["lures"]["x9"]["voice"],
          "echo: every lure read from her can be called in her voice, nobody else's")
    K.work(H, hive, dev, 1.0, H.now())
    check(dev["st"]["on"] is False, "echo: the voice kept, the bell's work is done (st.on off)")
    k0 = len(H.s.npcs.said)
    evs = run_ticks(H, K, hive, dev, n, ah, 2 * E.SPEAK_EVERY)
    check(len(H.s.npcs.said) > k0 and "voice" not in evs, "echo: under the bell she is still made to speak")
    # a fast clock (60x: a minute of clock time each real second) does not make her speak every second
    n.ahold_rt = {}
    k0 = len(H.s.npcs.said)
    run_ticks(H, K, hive, dev, n, ah, 600.0, dtc=60.0, real=1.0)
    k1 = len(H.s.npcs.said) - k0
    check(1 <= k1 <= 2, "echo: at a 60x clock the forced lines keep a real-time floor (%d in 10 real s)" % k1)
    # holding her voice back
    dev2 = dev_rec(hive, "echo", 2)
    n2, ah2 = hold(H, hive, dev2, person("e2", seed=6))
    ah2["silence"] = 1.0
    run_ticks(H, K, hive, dev2, n2, ah2, GAME_HOUR)
    check(0.25 <= ah2["voice_p"] <= 0.35 and not n2.d["med"].get("voice"), "echo: silence held slows it (%.2f an hour)" % ah2["voice_p"])
    # out of the world
    dev3 = dev_rec(hive, "echo", 3)
    d3 = person("e3", seed=7)
    d3["taken"] = {"hive": "h1", "stage": "held"}
    d3["med"] = {}
    H.s.npcs.records["e3"] = d3
    sm3 = index_of(d3, ax="captive", taken={"hive": "h1", "stage": "held"})
    H.s.npcs.index["e3"] = sm3
    hive["lures"]["s3"] = {"kin_of": "e3", "name": "Ros", "rel": "sister", "voice": False}
    dev3["occ"][0] = "e3"
    K.bg(H, hive, dev3, 0, "e3", sm3, GAME_DAY, H.now())
    rec = H.s.npcs.records["e3"]
    check(sm3["med"].get("voice") is True and rec["med"].get("voice") is True and rec["taken"].get("voice") is True
          and hive["lures"]["s3"]["voice"], "echo (background): her voice kept in the index, her record and the lures")


def test_vine():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_vine as V
    from sentient.life.npc import NPC
    from sentient.life.memory import GAME_HOUR
    from sentient.items import items as I
    H = fake_h()
    hive = hive_rec(H)
    K = D.KINDS["vine"]
    check(K.holds is False and K.capacity is False, "vine: holds nobody, no capacity")
    dev = dev_rec(hive, "vine")
    n = NPC(person("f1", seed=8))
    n.body.hunger, n.body.thirst = 0.6, 0.6
    food = I.get("hollow_gel")["food"]
    check(V.serve(H, hive, dev, n) is True, "vine: she eats at the basin")
    check(abs(n.body.hunger - (0.6 - food["nutrition"] * 0.035)) < 1e-9 and abs(n.body.thirst - (0.6 - food["hydration"] * 0.025)) < 1e-9,
          "vine: hunger and thirst fall as a bowl of gel would (%.3f, %.3f)" % (n.body.hunger, n.body.thirst))
    check(abs(dev["st"]["pods"] - 0.8) < 1e-9, "vine: a meal takes a fifth of the pods")
    b = V.bowl(H, hive, dev)
    check(isinstance(b, dict) and b.get("k") == "hollow_gel" and b.get("n") == 1, "vine: a bowl of gel to carry into a pen")
    while V.serve(H, hive, dev, n):
        pass
    check(dev["st"]["pods"] < 0.2 and V.bowl(H, hive, dev) is None and V.serve(H, hive, dev, n) is False, "vine: dry pods give nothing")
    for _ in range(20):
        H.s.clock.t += GAME_HOUR / 10.0
        K.work(H, hive, dev, GAME_HOUR / 10.0, H.now())
    check(dev["st"]["pods"] == 1.0, "vine: the pods fill again in two game hours")


def test_fixtures():
    from sentient.hollow import devices as D
    from sentient.hollow import dev_fixtures as F
    from sentient.hollow import units as U
    from sentient.life.npc import NPC
    from sentient.life.memory import GAME_HOUR, GAME_DAY
    H = fake_h()
    for t in (town("t1", "Ashford", 300, 300, "frost"), town("t2", "Brightwater", 5000, 5000, "sun")):
        H.s.town_by_id[t["id"]] = t
        H.s.towns.append(t)
    hive = hive_rec(H, units=["mk1", "mk2", "kp1"])
    rng = random.Random(9)
    for nid, caste in (("mk1", "mask"), ("mk2", "mask"), ("kp1", "keeper")):
        d = U.make_alien(rng, nid, hive, caste, "hearth", None, 4242)
        d["pos"] = [0.5, 61.0, 0.5]
        H.s.npcs.records[nid] = d
        H.s.npcs.index[nid] = index_of(d, ax="unit", hcaste=caste)
    vat = dev_rec(hive, "skinvat")
    K = D.KINDS["skinvat"]
    check(F.start(H, hive, vat, "mk1") is False, "skinvat: no face read out, nothing to grow")
    hive["faces"] = 1
    check(F.start(H, hive, vat, "kp1") is False, "skinvat: only a Mask wears a face")
    check(F.start(H, hive, vat, "mk1") is True and hive["faces"] == 0 and vat["st"]["grow"] == 0.0, "skinvat: a face begins to grow (one used up)")
    hive["faces"] = 1
    check(F.start(H, hive, vat, "mk2") is False and hive["faces"] == 1, "skinvat: one face at a time")
    old = H.s.npcs.records["mk1"]["name"]
    H.s.npcs.records["mk1"]["hollow"]["form"] = "true"
    H.s.npcs.records["mk1"]["hollow"]["mask"]["integrity"] = 0.1
    for _ in range(12):
        H.s.clock.t += GAME_DAY / 24.0
        K.work(H, hive, vat, GAME_DAY / 24.0, H.now())
    check(0.45 <= vat["st"]["grow"] <= 0.55, "skinvat: half grown in half a game day (%.2f)" % vat["st"]["grow"])
    for _ in range(13):
        H.s.clock.t += GAME_DAY / 24.0
        K.work(H, hive, vat, GAME_DAY / 24.0, H.now())
    rec = H.s.npcs.records["mk1"]
    check(rec["name"] != old and rec["hollow"]["form"] == "mask" and rec["hollow"]["mask"]["integrity"] == 1.0,
          "skinvat: grown, the Mask wears a new face (%s -> %s)" % (old, rec["name"]))
    check(H.s.npcs.index["mk1"]["name"] == rec["name"] and H.s.app.fx("hollow_mask") and vat["st"]["grow"] == 0.0 and not vat.get("mask"),
          "skinvat: the index knows the new name; fx hollow_mask; the vat is empty again")
    # a Mask in the world
    H.s.npcs.active["mk2"] = NPC(H.s.npcs.records["mk2"])
    old2 = H.s.npcs.active["mk2"].name
    check(F.start(H, hive, vat, "mk2") is True, "skinvat: a second face for a Mask in the world")
    H.s.clock.t += GAME_DAY
    K.work(H, hive, vat, GAME_DAY, H.now())
    m2 = H.s.npcs.active["mk2"]
    check(m2.name != old2 and any(m.get("t") == "npc_look" and m.get("id") == "mk2" for m in H.s.app.sent),
          "skinvat: the Mask in the world changes face before everyone's eyes (npc_look)")
    # rest niches
    rest = dev_rec(hive, "rest", a=(0, 60, 0))
    kp = NPC(H.s.npcs.records["kp1"])
    kp.pos = [0.5, 61.0, 0.5]
    H.s.npcs.active["kp1"] = kp
    arm = kp.body.parts["l_forearm"]
    arm["hp"] = arm["max"] * 0.4
    healed = F.rest(H, kp, GAME_HOUR)
    check(healed > 0 and abs(arm["hp"] - arm["max"] * 0.65) < 1e-6, "rest: an alien at a niche mends (%.0f%% of a part in a game hour)" % (F.MEND_H * 100))
    kp.pos = [30.5, 61.0, 30.5]
    check(F.rest(H, kp, GAME_HOUR) == 0.0, "rest: not away from a niche")
    hum = NPC(person("hu1", seed=10))
    hum.pos = [0.5, 61.0, 0.5]
    check(F.rest(H, hum, GAME_HOUR) == 0.0, "rest: a niche mends none but the Hollow")
    nx = dev_rec(hive, "nexus")
    check(F.speak(H, hive, nx, True) is True and nx["st"]["glyphs"] == 1.0, "nexus: the glyphs light while the Cantor speaks")
    check(F.speak(H, hive, nx, False) is True and nx["st"]["glyphs"] == 0.0, "nexus: and go dark")


def test_gallery_cfg():
    from sentient.hollow import gallery as G
    from sentient.sim import display_cfg as DC
    hives = [{"id": "h%d" % i, "seed": 1000 + i * 7919, "rot": i % 4} for i in range(40)]
    ok_range = True
    ok_pose = True
    tastes = set()
    for h in hives:
        tastes.add(G.taste(h))
        for cfg in [G.aesthetic(h)] + [G.variation(h, (40 + j * 4, 30, 7)) for j in range(4)]:
            if DC.clean_cfg(cfg)[0] != cfg or set(cfg) != set(DC.SPEC):
                ok_range = False
            for k, sp in DC.SPEC.items():
                if sp[0] == "f" and not (sp[1] <= cfg[k] <= sp[2]):
                    ok_range = False
            raw, felt = DC.strain(cfg)
            if not (cfg["arm"] <= 0.2 and cfg["leg"] <= 0.08 and 0.0 <= cfg["hip"] <= 8.0 and cfg["tilt"] == 0.0
                    and cfg["waist"] is False and raw < 0.15 and abs(cfg["rot"]) <= 15.0):
                ok_pose = False
            if not (cfg["scan"] is True and 0.2 <= cfg["veil"] <= 0.75 and cfg["hum"] <= 0.3):
                ok_pose = False
    check(ok_range, "gallery: every hive's taste and every stand's settings are clean display_cfg within its ranges")
    check(ok_pose, "gallery: still, neutral poses (arms in, legs together, no tilt, no strain), the scan on, a veil, a low hum")
    check(tastes == {"violet", "green", "cold"}, "gallery: violet, green and cold-white tastes %s" % sorted(tastes))
    h = hives[3]
    check(G.aesthetic(h) == G.aesthetic(dict(h)), "gallery: a hive's taste is its own, from its seed")
    v1, v2 = G.variation(h, (1, 2, 3)), G.variation(h, (5, 2, 3))
    check(v1 != v2 and all(v1[k] == v2[k] for k in ("arm", "leg", "hip", "tilt", "color", "field", "scan", "face")),
          "gallery: each stand a little different, the pose and colours the hive's")
    check(G.aesthetic({"seed": 5, "rot": 1})["face"] == 270.0 and G.aesthetic({"seed": 5, "rot": 0})["face"] == 180.0,
          "gallery: the stands face the gallery's walk however the hive is turned")


# ====================================================================== 2. the smoke world
class FakeWS:
    def __init__(self):
        self.out = []

    def send_json(self, m):
        self.out.append(m)
        if len(self.out) > 6000:
            del self.out[:3000]

    def send_text(self, t):
        try:
            self.send_json(json.loads(t))
        except Exception:
            pass


def smoke(seed):
    from sentient.app import App
    from sentient.core import errors
    from sentient.items import items as I
    from sentient.hollow import gallery as G
    from sentient.hollow import dev_maw as MW
    from sentient.hollow import devices as D
    t0 = time.time()
    data = tempfile.mkdtemp(prefix="hollow_work_")
    app = App(ROOT, data)
    try:
        app.settings["llm"]["enabled"] = False
        ok, d = app.new_world({"name": "Hollow work", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        check(ok and not app.job.get("error"), "smoke: a 2048 world with hives (%.1f s)" % (time.time() - t0))
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H = s.hollow
        for i in range(800):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and H.hives and i > 40:
                break
        check(bool(H.hives), "smoke: hives founded (%d)" % len(H.hives))
        if not H.hives:
            return
        hive = next(iter(H.hives.values()))
        maw = next(dv for dv in hive["devices"].values() if dv["kind"] == "maw")
        p = s.player
        a = maw["stand"]
        p.pos = [a[0] + 0.5, a[1] + 0.01, a[2] - 2.5]
        w = s.world
        cx, cz = int(hive["x"]) >> 4, int(hive["z"]) >> 4
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                w.request(cx + dx, cz + dz)
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                w.wait_chunk(cx + dx, cz + dz, 60)
        t1 = time.time()
        for i in range(120):
            s._tick(0.05)
        mgr = s.npcs
        act = [nid for nid in hive["captives"] if nid in mgr.active]
        check(len(act) >= 2, "smoke: the hive's captives come into the world near the player (%d)" % len(act))
        section("world and hive", t0)
        # ---------------------------------------------------------------- the Maw, end to end
        keepers = H.units_of(hive, "keeper")
        by = keepers[0] if keepers else (hive.get("cantor") or hive["units"][0])
        cands = [mgr.active[nid] for nid in act if (mgr.active[nid].d.get("ahold") or {}).get("kind") in ("berth", "frame", "cocoon", "cradle")]
        n = cands[0] if cands else mgr.active[act[0]]
        if n.d.get("ahold"):
            H.devices.release(n, "transfer", by)
        n.inv.add(I.make("bread", 2))
        n.d["med"]["mark"] = True                   # (an older save's glyph on her hand: the band takes its place)
        (n.d.get("taken") or {})["mark"] = False
        hand0 = n.body.parts["l_hand"]["pain"]
        sent0 = len(ws.out)
        tm = time.time()
        why = MW.intake(H, hive, maw, n, by)
        check(why is None and (n.d.get("ahold") or {}).get("kind") == "maw", "maw: a Keeper walks her into the Maw (%s)" % why)
        check(maw["st"].get("busy") is True, "maw: st.busy while it works")
        moved_at = None
        for i in range(260):
            s._tick(0.05)
            if moved_at is None and (n.d.get("ahold") or {}).get("kind") != "maw":
                moved_at = (i + 1) * 0.05
        fx = [m for m in ws.out[sent0:] if m.get("t") == "fx"]
        check(any(m.get("kind") == "hollow_maw" and m.get("id") == n.id for m in fx), "maw: the ribs close round her (fx hollow_maw)")
        check(not n.inv.count("bread") and float(n.wallet or 0.0) == 0.0, "maw: nothing is left on her (items and purse)")
        band = MW.band_of(hive, n.id)
        check(n.d["med"].get("band") == band and n.d["taken"].get("band") == band and not n.d["med"].get("mark")
              and n.body.parts["l_hand"]["pain"] <= hand0 + 1e-9,
              "maw: a band closed round her left wrist (med.band, taken.band) - no mark on her, no pain (%s)" % band)
        check(not any(m.get("kind") == "hollow_mark" and m.get("id") == n.id for m in fx)
              and any(m.get("kind") == "hollow_maw" and m.get("band") and m.get("id") == n.id for m in fx),
              "maw: no fx hollow_mark (nothing is burned) - the band's fx")
        check(moved_at is not None and 6.0 <= moved_at <= 9.5, "maw: through in six to eight real seconds or so (%s s)" % moved_at)
        ah = n.d.get("ahold") or {}
        orders = [o for o in hive.get("orders") or () if o.get("id") == n.id and o.get("to") == "pen"]
        check((ah.get("kind") not in (None, "maw") and ah.get("how")) or (not ah and orders),
              "maw: on to her first station (%s) or out with an order for a pen" % (ah.get("kind") or "none"))
        check(not any(maw["occ"]) and maw["st"].get("busy") is False, "maw: empty and at rest again")
        section("maw (%.1f s)" % (time.time() - tm), t0)
        # the player under the arch: only a twitch
        p.pos = [maw["a"][0] + 0.5, maw["a"][1] + 0.01, maw["a"][2] + 0.5]
        sent0 = len(ws.out)
        for i in range(80):                       # (the hive's beat: about every second or two near the player)
            s._tick(0.05)
        tw = [m for m in ws.out[sent0:] if m.get("t") == "fx" and m.get("kind") == "hollow_maw" and m.get("twitch")]
        check(bool(tw) and not any(maw["occ"]), "maw: under the arch its ribs twitch after the player, nothing more")
        # ---------------------------------------------------------------- the gallery
        tg = time.time()
        ds = s.displays
        cell = tuple(hive["stands"][0])
        p.pos = [cell[0] + 0.5, cell[1] + 0.01, cell[2] + 3.5]
        for i in range(60):
            s._tick(0.05)
        tile = ds.tile(cell)
        check(tile is not None and not tile.get("occ"), "gallery: the hive's stand is loaded and empty")
        act = [nid for nid in hive["captives"] if nid in mgr.active and nid != n.id]
        berth = [mgr.active[nid] for nid in act if (mgr.active[nid].d.get("ahold") or {}).get("kind") == "berth"]
        free = [mgr.active[nid] for nid in act if not (mgr.active[nid].d.get("crown") or mgr.active[nid].d.get("tether") or mgr.active[nid].d.get("beam"))]      # (nobody a unit has in hand)
        g = berth[0] if berth else (free or [mgr.active[act[0]]])[0]
        g.d["med"].update({"plasma": 0.0, "strain": 0.0, "hoarse": 0.0, "bone": 1.0})
        orders = G.stock(H, hive)
        # (the hive's own beat stocks the gallery while the player is near: the orders may be there already)
        gal = [o for o in hive.get("orders") or () if o.get("why") == "gallery"]
        check(all(o["to"].startswith("stand:") and o["why"] == "gallery" for o in orders + gal) and (gal or not berth),
              "gallery: stock() leaves orders for the empty stands (%d)" % len(gal))
        wrights = H.units_of(hive, "wright") or [by]
        old_dev = (g.d.get("ahold") or {}).get("dev")
        got, why = G.place(H, hive, g, cell, wrights[0])
        check(got is g and why is None and (g.d.get("display") or {}).get("at") == list(cell), "gallery: placed on the stand through enter_active (%s)" % why)
        tile = ds.tile(cell)
        want = G.variation(hive, cell)
        from sentient.sim import display_cfg as DC
        check(tile.get("occ") == g.id and DC.clean_cfg(tile.get("cfg"))[0] == want, "gallery: the stand holds her with its own variation of the hive's taste")
        od = H.devices.get(old_dev)[1] if old_dev else None
        check(not g.d.get("ahold") and (od is None or g.id not in od["occ"]), "gallery: out of her device first")
        check((mgr.index[g.id].get("taken") or {}).get("stage") == "gallery" and g.d["taken"]["stage"] == "gallery",
              "gallery: she is the gallery's now (taken.stage), no device's")
        check(H.devices.held_count(hive) == sum(1 for dv in hive["devices"].values() for o in dv["occ"] if o)
              and g.id not in [o for dv in hive["devices"].values() for o in dv["occ"]], "gallery: no device slot is hers (the stand's hold)")
        check(G.study(H, hive, wrights[0], cell) is True and G.study(H, hive, wrights[0], cell) is False,
              "gallery: a Wright adjusts the stand through its own settings, now and then")
        cfg = DC.clean_cfg(ds.tile(cell).get("cfg"))[0]
        check(cfg["scan"] is True and cfg["arm"] == want["arm"] and cfg["leg"] == want["leg"] and cfg["hip"] == want["hip"],
              "gallery: ... the scan, the turn, the veil - never the pose")
        got2, why2 = G.place(H, hive, mgr.active[act[-1]], cell, wrights[0])
        check(got2 is None and why2, "gallery: an occupied stand refuses another (%s)" % why2)
        # a stand that refuses once she is out of her device: back into it she goes
        cell2 = tuple(hive["stands"][1]) if len(hive["stands"]) > 1 else None
        other = [mgr.active[nid] for nid in act if nid != g.id and (mgr.active[nid].d.get("ahold") or {}).get("kind") == "berth"]
        blocker = next((mgr.active[u] for u in hive["units"] if u in mgr.active and u != wrights[0]), None)
        if cell2 is not None and other and blocker is not None and ds.tile(cell2) is not None and not ds.tile(cell2).get("occ"):
            o = other[0]
            was = dict(o.d["ahold"])
            bpos = list(blocker.pos)
            blocker.pos = [cell2[0] + 0.5, cell2[1] + 0.3, cell2[2] + 0.5]
            got3, why3 = G.place(H, hive, o, cell2, wrights[0])
            blocker.pos = bpos
            back = o.d.get("ahold") or {}
            check(got3 is None and why3 and back.get("dev") == was["dev"] and back.get("slot") == was["slot"] and not o.d.get("display"),
                  "gallery: a stand that refuses her (%s) - she is put back in her berth" % why3)
        ds.release(g, "menu", by=p.id)
        G.tidy(H, hive)
        check(not g.d.get("display") and (mgr.index[g.id].get("taken") or {}).get("stage") == "loose",
              "gallery: let down from the stand she is loose in the hive again")
        section("gallery (%.1f s)" % (time.time() - tg), t0)
        # ---------------------------------------------------------------- the panels: the player jams the wheel, reads a loom
        from sentient.hollow import dev_dynamo as DY
        dyn = next((dv for dv in hive["devices"].values() if dv["kind"] == "dynamo"), None)
        if dyn is not None:
            sd = dyn["stand"]
            p.pos = [sd[0] + 0.5, sd[1] + 0.01, sd[2] + 0.5]
            sent0 = len(ws.out)
            # (its jam a device-level verb on the Tamper tab)
            s._handle(conn, {"t": "hdev_open", "pos": dyn["a"], "tab": "tamper"})
            panel = [m for m in ws.out[sent0:] if m.get("t") == "hdev_open"]
            tamper = [t for t in (panel[-1].get("tabs") or ()) if t.get("id") == "tamper"] if panel else []
            check(panel and panel[-1].get("pv") == 2 and tamper
                  and any(w.get("a") == "jam" for w in tamper[0].get("kids") or ())
                  and ((panel[-1].get("vals") or {}).get("a.jam") or {}).get("en") is True,
                  "dynamo: the player's panel offers 'Jam the axle'")
            s._handle(conn, {"t": "hdev_act", "pos": dyn["a"], "a": "jam", "slot": None})
            check(dyn["st"].get("jam") is True and dyn["st"].get("spin") == 0.0, "dynamo: jammed from the panel - the wheel stops dead")
            s._handle(conn, {"t": "hdev_act", "pos": dyn["a"], "a": "unjam", "slot": None})
            s._handle(conn, {"t": "hdev_act", "pos": dyn["a"], "a": "unjam", "slot": 0})
            check(dyn["st"].get("jam") is True, "dynamo: the panel cannot restart it")
            for i in range(40):
                s._tick(0.05)
            check(dyn["st"].get("spin") == 0.0, "dynamo: the jammed wheel stays still in the hive's beat")
            check(DY.unjam(H, hive, dyn, hive["units"][0]) is True and not dyn["st"].get("jam"), "dynamo: the hive's own unjam it")
            s._handle(conn, {"t": "hdev_close", "pos": dyn["a"]})
        loom = next((dv for dv in hive["devices"].values() if dv["kind"] == "loom" and any(dv["occ"])), None)
        if loom is not None:
            sd = loom["stand"]
            p.pos = [sd[0] + 0.5, sd[1] + 0.01, sd[2] + 0.5]
            sent0 = len(ws.out)
            slot_l = next(i for i, o in enumerate(loom["occ"]) if o)
            for tab in ("held", "machine"):
                s._handle(conn, {"t": "hdev_open", "pos": loom["a"], "focus": slot_l, "tab": tab})
            panel = [m for m in ws.out[sent0:] if m.get("t") == "hdev_open"]
            held, bench = [m.get("vals") or {} for m in panel[-2:]] if len(panel) >= 2 else ({}, {})
            check(isinstance(held.get("strain"), (int, float)) and held.get("grip") is not None and bench.get("bench") is not None
                  and "crowned" in panel[-1].get("describe", ""),
                  "loom: its panel shows her strain, her crown's grip and the parts made, and says she stays crowned (%s; %s)" % (
                      held.get("strain"), bench.get("bench")))
            s._handle(conn, {"t": "hdev_close", "pos": loom["a"]})
        # ---------------------------------------------------------------- the devices at work near the player
        tw0 = time.time()
        p.pos = [hive["x"] + 0.5, hive["y"] + 1.01, hive["z"] + 0.5]
        for i in range(400):
            s._tick(0.05)
        kinds = {}
        for dv in hive["devices"].values():
            kinds.setdefault(dv["kind"], []).append(dv)
        dyn = [dv for dv in kinds.get("dynamo", []) if any(dv["occ"])]
        if dyn:
            check(any(dv["st"].get("spin", 0) > 0 or dv["st"].get("jam") for dv in dyn), "work: the dynamo turns with walkers on it %s" % [dv["st"] for dv in dyn])
        orgs = kinds.get("organ", [])
        if any(o for dv in orgs for o in dv["occ"]):
            check(all(dv["st"].get("n", 0) >= 1 for dv in orgs), "work: the organ's alcoves know the chord's voices")
        looms = [dv for dv in kinds.get("loom", []) if any(dv["occ"])]
        if looms:
            check(all("tray" in dv["st"] for dv in looms), "work: the looms keep their trays %s" % [dv["st"] for dv in looms][:3])
        mine = []
        for sig, rec in errors._seen.items():
            if any(isinstance(f, tuple) and f and f[0] in MINE for f in sig[1:]):
                mine.append((sig, rec.get("total")))
        check(not mine, "smoke: no error from these modules %s" % mine[:3])
        section("devices at work (%.1f s)" % (time.time() - tw0), t0)
    finally:
        try:
            app.unload()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    t0 = time.time()
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    args = [a for a in args if only is None or a != ",".join(only)]
    seed = int(args[0]) if args else 777
    for name, fn in (("loom", test_loom), ("memory", test_memory), ("maw", test_maw), ("organ", test_organ), ("dynamo", test_dynamo),
                     ("echo", test_echo), ("vine", test_vine), ("fixtures", test_fixtures), ("gallery cfg", test_gallery_cfg),
                     ("loom's table", table_loom), ("dynamo's table", table_dynamo), ("organ's table", table_organ),
                     ("memory's table", table_memory), ("echo's table", table_echo), ("maw's table", table_maw),
                     ("vine's table", table_vine), ("skinvat's table", table_skinvat), ("rest's table", table_rest),
                     ("nexus's table", table_nexus)):
        if only is not None and name.split("'")[0] not in only:
            continue
        t = time.time()
        try:
            fn()
        except Exception:
            import traceback
            traceback.print_exc()
            check(False, "%s: ran without an exception" % name)
        section(name, t)
    monitor()
    section("unit checks", t0)
    if "--unit" not in sys.argv and only is None:
        smoke(seed)
    section("all", t0)
    print("ALL OK" if not FAILS else "%d FAILED" % len(FAILS))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
