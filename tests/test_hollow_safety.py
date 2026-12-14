"""The Hollow's device framework, made safe before the factory's new kinds come (docs/hollow.md "The safety layer"):

  unit sections - stand-in hives with real people (life/npc.py) and the real Devices, no world:
  * the Cantor's memory branch: a read woman is moved on from the Memory Loom - never ordered out of whatever other
    device she is in because she was read once;
  * device tiles: a chunk payload, a block edit and a resync carry a device's tile exactly as the devices push it;
  * restart is the kind's own hook: a Wright's "restart" starts a halted frame, writes nothing into any other kind, and
    every hive-only lever refuses the player (and anyone not the hive's);
  * every way out of a device runs the kind's leftovers (on_free) - in the world, out of it, put_record's move on - and a
    crowned worker freed out of sight has the crown prised off as in the world (the inert crown in the player's pack);
  * the pens: one capacity, three a pen, for the blueprint, the prefill, the Cantor's takings and the Keepers;
  world sections - one small world, the player beside a hive:
  * a browser joining (or joining again, its chunks kept) hears every device near it as it is now (hdev_state).

    python tests/test_hollow_safety.py [seed] [--unit]
"""
import copy
import json
import os
import random
import shutil
import sys
import tempfile
import time
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def guarded(fn):
    """A section that fails as a whole (an exception: old code without what it needs) is one FAIL, not a crash."""
    def run(*a, **kw):
        try:
            return fn(*a, **kw)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
    run.__name__ = fn.__name__
    return run


# ====================================================================== stand-ins: the session, the hive's manager
class App:
    def __init__(self):
        self.sent = []

    def broadcast(self, m):
        self.sent.append(m)


class Clock:
    def __init__(self):
        self.t = 5000.0
        self.scale = 1.0


class Inv:
    def __init__(self):
        self.slots = []

    def add(self, item):
        self.slots.append(dict(item))
        return None


class PBody:
    alive = True


class Player:
    def __init__(self):
        self.id = "p"
        self.pos = [0.5, 61.0, 0.5]
        self.body = PBody()
        self.inv = Inv()


class World:
    """Nothing loaded (the devices push nothing; the checks that need blocks use their own)."""
    def get(self, x, y, z):
        return None

    def get_meta(self, x, y, z):
        return 0

    def get_tile(self, x, y, z):
        return None

    def update_tile(self, *a, **kw):
        return False


class NPCs:
    def __init__(self):
        self.active, self.index, self.records = {}, {}, {}
        self.brains, self.engaged = {}, {}
        self.rng = random.Random(1)
        self.said = []

    def load_record(self, nid):
        if nid in self.active:
            return self.active[nid].d
        r = self.records.get(nid)
        return json.loads(json.dumps(r)) if r is not None else None

    def _write(self, d):
        self.records[d["id"]] = json.loads(json.dumps(d))

    def _note_loose(self, nid, pos):
        pass

    def sync_record(self, n):
        pass

    def _death(self, n, cause):
        n.state = "dead"
        n.body.alive = False
        n.body.cause_of_death = cause

    def say(self, n, text):
        self.said.append((n.id, text))

    def shout(self, n, text, kind="shout"):
        self.said.append((n.id, text))

    def hear_noise(self, *a, **kw):
        pass

    def name_of(self, nid):
        return (self.index.get(nid) or {}).get("name", nid)


class S:
    def __init__(self):
        self.app = App()
        self.clock = Clock()
        self.npcs = NPCs()
        self.player = Player()
        self.world = World()
        self.chunk_hooks = []
        self.tick_n = 0
        self.view_distance = 7
        self.sent = []
        self.pushed_inv = 0

    def send(self, conn, m):
        self.sent.append((conn, m))

    def push_inventory(self, conn=None):
        self.pushed_inv += 1


class Logi:
    def __init__(self):
        self.stored = []

    def store(self, hive, items):
        self.stored.extend(dict(i) for i in items)

    def drop_on_line(self, hive, item, near):
        self.stored.append(dict(item))
        return True


def fake_h():
    from sentient.hollow.manager import HollowManager
    from sentient.hollow import devices as D

    class FakeH:
        mark_taken = HollowManager.mark_taken
        unhook = HollowManager.unhook
        log = HollowManager.log
        units_of = HollowManager.units_of
        captives_of = HollowManager.captives_of
        hive_of = HollowManager.hive_of
        capacity_of = getattr(HollowManager, "capacity_of", None)
        pen_capacity = getattr(HollowManager, "pen_capacity", None)
        pen_for = getattr(HollowManager, "pen_for", None)

        def __init__(self):
            self.s = S()
            self.s.hollow = self
            self.hives = {}
            self.events = []
            self.logi = Logi()
            self.freed = []
            self.devices = D.Devices(self)

        def now(self):
            return self.s.clock.t

        def name_of(self, nid):
            return self.s.npcs.name_of(nid)

        def strip(self, n, by=None, why="contact", hive=None):
            return 0

        def strip_record(self, rec):
            return [], 0.0

        def deposit(self, hive, items, money=0.0, why="haul"):
            self.logi.store(hive, items)

        def on_freed(self, hive, nid, by, dev=None):
            self.freed.append((nid, by))

        def town(self, tid):
            return None
    return FakeH()


def a_hive(H, hid="h1", doctrine="labor", **kw):
    h = {"id": hid, "name": "the test hive", "seed": 77, "doctrine": doctrine, "size": "small", "x": 0, "z": 0, "y": 60,
         "power": 1.0, "lumen": 10, "alarm": 0.0, "reach": 0.6, "devices": {}, "units": [], "captives": [], "orders": [],
         "pens": [], "stats": {"gems": 0, "geodes": 0, "parts": 0, "taken": 0, "freed": 0}, "lures": {}, "faces": 0,
         "known": {}, "known_places": {}, "missions": [], "a": {}}
    h.update(kw)
    H.hives[hid] = h
    return h


def a_device(H, hive, kind, i=1, slots=1, a=None):
    from sentient.hollow import devices as D
    a = list(a) if a else [i * 3, 60, 0]
    dev = {"id": "%s:%s:%d" % (hive["id"], kind, i), "kind": kind, "a": a, "f": 0, "stand": [a[0], a[1], a[2] - 1],
           "room": "hall", "slots": slots, "occ": [None] * slots, "cfg": {}, "st": {}, "on": True, "v": 1, "out": 0, "t": 0.0}
    k = D.KINDS.get(kind)
    if k is not None:
        dev["st"] = k.st0(dev)
        dev["body"] = [[a[0] + 0.5, a[1] + 0.06, a[2] + 0.5, 0.0] for _ in range(slots)]
    hive["devices"][dev["id"]] = dev
    H.devices.index_hive(hive)
    return dev


def a_woman(H, nid, seed=1, age=30.0, sex="f"):
    from sentient.life.npc import make_npc, NPC
    d = make_npc(random.Random(seed), nid, None, None, sex=sex, age=age)
    d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "memgap": [], "mark": True}
    n = NPC(d)
    n.state = "active"
    H.s.npcs.index[nid] = {"id": nid, "name": d["name"], "first": d["first"], "sex": d["sex"], "age": d["age"], "alive": True,
                           "med": dict(d["med"]), "pos": [0.5, 60.0, 0.5]}
    return n


def in_world(H, hive, dev, n, slot=0, **taken):
    """Held in the world, as the framework leaves her (record, device, index)."""
    now = H.now()
    n.d["ahold"] = {"dev": dev["id"], "kind": dev["kind"], "slot": slot, "by": "a1", "hive": hive["id"], "t": round(now, 1),
                    "last": round(now, 1), "how": "keeper", "at": [dev["a"][0] + 0.5, dev["a"][1] + 0.06, dev["a"][2] + 0.5],
                    "yaw": 0.0, "m": "enter"}
    tk = {"hive": hive["id"], "stage": "held", "mark": True, "t": now - 2400.0}
    tk.update(taken)
    n.d["taken"] = tk
    dev["occ"][slot] = n.id
    H.s.npcs.active[n.id] = n
    sm = H.s.npcs.index[n.id]
    sm.update({"ax": "captive", "pinned": True, "taken": dict(tk, dev=dev["id"], slot=slot)})
    if n.id not in hive["captives"]:
        hive["captives"].append(n.id)
    return n.d["ahold"]


def out_of_world(H, hive, dev, n, slot=0, **extra):
    """Held out of the world: her record and the index only (put_record's way)."""
    n.d.pop("ahold", None)
    H.s.npcs.active.pop(n.id, None)
    H.s.npcs._write(n.d)
    r = H.devices.put_record(n.id, dev["id"], slot, by="a1", how="keeper")
    rec = H.s.npcs.records[n.id]
    rec.update(extra)
    return r


# ====================================================================== 1. the Cantor's memory branch
@guarded
def sec_cantor():
    from sentient.hollow import cantor as CANTOR
    print("-- the Cantor: a read woman is moved on from the Memory Loom only")
    H = fake_h()
    hive = a_hive(H, doctrine="labor")
    frame = a_device(H, hive, "frame", 1)
    memory = a_device(H, hive, "memory", 2)
    for i, kd in enumerate(("cradle", "berth", "loom", "dynamo", "frame", "organ"), 3):
        a_device(H, hive, kd, i)                                   # (free places the doctrine wants)
    a = a_woman(H, "w1", 1)
    in_world(H, hive, frame, a, read=True)                         # read by the Memory Loom once, now drawn in a frame
    a.d["med"]["plasma"] = 0.1                                     # (nowhere near the frame's own rotation at 0.55)
    b = a_woman(H, "w2", 2)
    in_world(H, hive, memory, b, read=True)                        # read, still under the halo
    c = a_woman(H, "w3", 3)
    in_world(H, hive, a_device(H, hive, "cocoon", 20), c, read=True)
    c.d["med"]["bone"] = 0.95
    for i in range(5):
        CANTOR._stock(H, hive, H.now() + 30.0 * i, random.Random(i))
    who = {o["id"]: o for o in hive.get("orders") or ()}
    check("w1" not in who and "w3" not in who,
          "a read woman in a frame or a cocoon, far from its own limits, is left where she is (orders: %s)" %
          sorted((o["id"], o["why"]) for o in who.values()))
    check(who.get("w2", {}).get("why") == "read", "a read woman under the Memory Loom's halo is moved on (%s)" % who.get("w2"))


# ====================================================================== 2. device tiles in payloads and edits
@guarded
def sec_tiles():
    import struct
    from sentient.world import blocks as B
    from sentient.world.chunk import Chunk, CS, H as HH, client_tile
    from sentient.sim.session import Session
    print("-- device tiles: chunk payloads, block edits and resyncs carry them as the devices push them")
    H = fake_h()
    hive = a_hive(H)
    dev = a_device(H, hive, "frame", 1, a=(3, 60, 5))
    dev["st"].update({"gem": 0.4, "gk": "gem_ruby", "flow": 0.6, "on": True})
    dev["cfg"] = {"glow": "#ff8800"}
    dev["occ"] = ["w1"]
    dev["v"] = 9
    pushed = H.devices.tile(hive, dev)
    ch = Chunk(0, 0)
    ch.set(3, 60, 5, B.HOLLOW_DEVICE["frame"], 1)
    ch.set_tile(3, 60, 5, pushed)
    data = ch.to_client()
    _, cx, cz, ver, tl = struct.unpack_from("<4siiII", data, 0)
    off = struct.calcsize("<4siiII") + CS * CS * HH * 3
    tiles = json.loads(data[off:off + tl].decode("utf-8"))
    got = tiles.get(str(((3 << 4) | 5) * HH + 60))
    check(got == json.loads(json.dumps(pushed)), "a chunk payload carries the device's tile, field for field (%s)" % got)
    ct = client_tile(pushed)
    check(ct == pushed and ct is not pushed and ct["st"] is not pushed["st"], "client_tile gives the pushed tile, copied (%s)" % ct)

    # a block edit and a resync: the tile goes with the device's block, never with another block
    class W2:
        def __init__(self):
            self.tiles = {(3, 60, 5): pushed, (4, 60, 5): pushed}
            self.ids = {(3, 60, 5): B.HOLLOW_DEVICE["frame"], (4, 60, 5): B.bid("stone")}     # (a stone over an old tile)

        def get_tile(self, x, y, z):
            return self.tiles.get((x, y, z))

        def get(self, x, y, z):
            return self.ids.get((x, y, z))

        def get_meta(self, x, y, z):
            return 1

        def client_tile(self, t):
            return client_tile(t) if t else None

    class Me:
        pass
    me = Me()
    me.world = W2()
    me.outbox_blocks = []
    me.player = type("P", (), {"waypoint": None})()
    me.sent = []
    me.send = lambda conn, m: me.sent.append(m)
    Session._on_block(me, 3, 60, 5, B.HOLLOW_DEVICE["frame"], 1, None)
    Session._on_block(me, 4, 60, 5, me.world.ids[(4, 60, 5)], 0, None)
    e1, e2 = me.outbox_blocks
    check(len(e1) == 6 and e1[5] == pushed and len(e2) == 5,
          "a block edit on a device's anchor carries its tile; another block's edit carries none (%s / %s)" % (e1[5:], e2[5:]))
    Session.resync_cells(me, "conn", [(3, 60, 5)])
    rs = (me.sent[-1] if me.sent else {}).get("list") or [[]]
    check(len(rs[0]) == 6 and rs[0][5] == pushed, "a resync of a device's anchor carries its tile (%s)" % rs[0][5:])


# ====================================================================== 5. restart: the kind's own, the hive's only
@guarded
def sec_restart():
    from sentient.hollow import alien_actions as AA, devices as D
    from sentient.hollow import dev_dynamo as DY
    print("-- restart: the kind's own hook, the hive's hand only")
    H = fake_h()
    hive = a_hive(H, units=["w9"])
    H.s.npcs.index["w9"] = {"id": "w9", "alive": True, "hcaste": "wright", "name": "Vel-Ka"}
    frame = a_device(H, hive, "frame", 1)
    loom = a_device(H, hive, "loom", 2)
    cradle = a_device(H, hive, "cradle", 3)
    dyn = a_device(H, hive, "dynamo", 4, slots=3)
    frame["st"]["on"] = False
    loom["st"]["on"] = False
    cradle["st"]["on"] = False
    st_loom, st_cradle = copy.deepcopy(loom["st"]), copy.deepcopy(cradle["st"])

    class Wright:
        id = "w9"
    think = AA.think
    AA.think = lambda *a, **kw: None
    try:
        for dev in (loom, cradle, frame):
            t = AA.HollowTend(job="restart", dev=dev["id"])
            t.H, t.hive, t.dev, t.job = H, hive, dev, "restart"
            t._do(Wright(), None)
    finally:
        AA.think = think
    check(loom["st"] == st_loom and cradle["st"] == st_cradle and "proc" not in loom and "proc" not in cradle,
          "a Wright's 'restart' writes nothing into a loom or a cradle (no frame state, st unchanged: %s / %s)" % (loom["st"], cradle["st"]))
    check(frame["st"]["on"] is True, "... and starts a halted frame, its own restart")
    k = D.KINDS["frame"]
    frame["st"]["on"] = False
    ok_p = k.restart(H, hive, frame, "p")
    ok_none = k.restart(H, hive, frame, None)
    ok_stranger = k.restart(H, hive, frame, "n77")
    check(not ok_p and not ok_none and not ok_stranger and frame["st"]["on"] is False,
          "Frame.restart refuses the player, nobody and a stranger (%s %s %s)" % (ok_p, ok_none, ok_stranger))
    check(k.restart(H, hive, frame, "hive") and frame["st"]["on"] is True, "... the hive's own unseen hand restarts it")
    check(D.KINDS["loom"].restart(H, hive, loom, "w9") is False and loom["st"] == st_loom,
          "a kind without a restart of its own is never restarted")
    dyn["st"]["jam"] = True
    check(DY.unjam(H, hive, dyn, "p") is False and dyn["st"]["jam"] is True and DY.unjam(H, hive, dyn, "w9") is True,
          "the dynamo's unjam: never the player's, the hive's Wright's")


# ====================================================================== 6. every way out runs the leftovers
@guarded
def sec_release():
    from sentient.hollow import devices as D
    print("-- every way out of a device: the kind's leftovers, and the crown off with a worker freed out of sight")
    calls = []
    saved = {}
    for kd in ("frame", "loom", "memory", "echo", "cradle", "dynamo", "organ", "cocoon", "berth"):
        k = D.KINDS[kd]
        saved[kd] = k.on_free

        def spy(H_, hive_, dev_, slot_, nid_, n_, by_, how_, _kd=kd, _f=k.on_free):
            calls.append((_kd, nid_, n_ is not None, how_))
            return _f(H_, hive_, dev_, slot_, nid_, n_, by_, how_)
        k.on_free = spy
    try:
        H = fake_h()
        hive = a_hive(H, units=["k1"])
        frame = a_device(H, hive, "frame", 1)
        cradle = a_device(H, hive, "cradle", 2)
        loom = a_device(H, hive, "loom", 3)
        echo = a_device(H, hive, "echo", 4)
        # out of the world: moved on by put_record from a frame to a cradle
        a = a_woman(H, "r1", 11)
        check(out_of_world(H, hive, frame, a) is None and frame["occ"][0] == "r1", "out of the world, in a frame (put_record)")
        frame.setdefault("proc", {}).update({"who": "r1", "ml": 120.0, "fill": 200.0, "done": False})
        sm = H.s.npcs.index["r1"]
        sm["med"].update({"bl": 0.2, "bl_t": H.now(), "bmax": 4000.0, "mt": H.now()})
        calls.clear()
        check(H.devices.put_record("r1", cradle["id"], None, by="k1") is None and frame["occ"][0] is None and cradle["occ"][0] == "r1",
              "put_record moves her on to a cradle")
        check(("frame", "r1", False, "transfer") in calls, "... and the frame's leftovers ran, out of the world (%s)" % calls)
        check(frame["proc"].get("who") is None and frame["proc"].get("fill") == 0.0 and sm["med"].get("bl", 1) < 0.2,
              "... its gland's blood back on her blood clock (loss %.3f)" % sm["med"].get("bl", 1))
        # out of the world: freed from a loom by the player's panel (a woman beyond sight) - on_free, the crown prised off
        b = a_woman(H, "r2", 12)
        out_of_world(H, hive, loom, b)
        rec = H.s.npcs.records["r2"]
        check(bool(rec.get("crown")), "a worker put to a loom out of the world wears a crown (her record)")
        loom["prog"] = [0.7]
        calls.clear()
        inv0 = len(H.s.player.inv.slots)
        check(H.devices.free_slot_by(hive, loom, 0, "p", "conn") and loom["occ"][0] is None, "the player's panel frees her")
        rec = H.s.npcs.records["r2"]
        check(("loom", "r2", False, "freed") in calls and loom["prog"][0] == 0.0, "... the loom's leftovers ran (%s)" % calls)
        check(not rec.get("crown") and len(H.s.player.inv.slots) == inv0 + 1 and H.s.player.inv.slots[-1].get("k") == "thrall_crown"
              and "crown" in ((rec.get("hollow_scar") or {}).get("kinds") or ()),
              "... and the crown is prised off as in the world: the inert crown in the player's pack, its scar in her record (%s)"
              % (rec.get("crown"),))
        # out of the world: released (the device gone) from the Echo Cistern - its session cleared
        c = a_woman(H, "r3", 13)
        out_of_world(H, hive, echo, c)
        echo["sess"] = [{"nid": "r3", "p": 0.4, "t": H.now(), "say_t": H.now(), "done": False}]
        calls.clear()
        H.devices.release_record("r3", "gone")
        check(("echo", "r3", False, "gone") in calls and echo["sess"][0] is None, "a release out of the world runs the leftovers (%s)" % calls)
        # never someone else's place: a stale hold on a slot another woman holds now runs nothing there
        d = a_woman(H, "r4", 14)
        out_of_world(H, hive, echo, d)
        echo["sess"] = [{"nid": "r4", "p": 0.5, "t": H.now(), "say_t": H.now(), "done": False}]
        e = a_woman(H, "r5", 15)
        H.s.npcs._write(dict(e.d, ahold={"dev": echo["id"], "kind": "echo", "slot": 0, "hive": "h1", "t": H.now()}))
        calls.clear()
        H.devices.release_record("r5", "gone")
        check(echo["occ"][0] == "r4" and echo["sess"][0]["nid"] == "r4" and not calls,
              "a stale hold on another woman's place frees nothing of hers (%s)" % calls)
    finally:
        for kd, f in saved.items():
            D.KINDS[kd].on_free = f


# ====================================================================== 7. the pens: one capacity
@guarded
def sec_pens():
    import sentient.hollow as HL
    from sentient.hollow import cantor as CANTOR, hive_gen as HG, alien_actions as AA
    print("-- the pens: three a pen, for everyone who reads it")
    H = fake_h()
    cells = [[x, 1, z] for x in range(3) for z in range(3)]
    hive = a_hive(H, pens=[{"id": "h1:pen:%d" % i, "cells": [list(c) for c in cells], "occ": []} for i in range(4)])
    a_device(H, hive, "berth", 1)
    a_device(H, hive, "frame", 2)
    a_device(H, hive, "dynamo", 3, slots=3)
    dev_cap = H.devices.capacity(hive)
    plan = HG.build_hive(4242, "labor", "small")
    pen_specs = [d for d in plan["devices"] if d["kind"] == "pen"]
    check(getattr(HL, "PEN_ROOM", None) == HG.SLOTS["pen"] == getattr(AA, "PEN_ROOM", None) == 3
          and all(d["slots"] == 3 and len(p["cells"]) == 9 for d, p in zip(pen_specs, plan["pens"])),
          "the blueprint's pens (3 x 3 cells) hold three each, and the Keepers' PEN_ROOM is the same three")
    left = CANTOR._capacity_left(H, hive)
    check(left == dev_cap + 3 * 4, "the Cantor's takings: %d devices + 4 pens of 3 = %d room (it says %d)" % (dev_cap, dev_cap + 12, left))
    check(H.capacity_of(hive) == dev_cap + 12, "the prefill's capacity is the same number (%s)" % H.capacity_of(hive))
    for i in range(3):
        hive["pens"][0]["occ"].append("x%d" % i)
    check(H.pen_for(hive)["id"] != "h1:pen:0" and len(H.pen_for(hive)["occ"]) < 3, "a full pen (three) is passed over for one with room")
    for p in hive["pens"]:
        p["occ"] = ["y1", "y2", "y3"]
    check(H.pen_for(hive) is not None, "every pen full: nobody is left nowhere (the emptiest still takes her)")


# ====================================================================== world: a browser joining hears the devices
@guarded
def sec_world(seed):
    from sentient.app import App
    from sentient.persist import writer
    from sentient.world import blocks as B
    print("-- a world with a hive (the player beside it)")
    data = tempfile.mkdtemp(prefix="hollow_safety_")
    app = App(ROOT, data)
    try:
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        t0 = time.time()
        app.new_world({"name": "HollowSafety", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s = app.session
        s.stop()

        class WS:
            def __init__(self):
                self.out = []

            def send_json(self, m):
                self.out.append(m)

            def send_text(self, t):
                try:
                    self.out.append(json.loads(t))
                except ValueError:
                    pass
                if len(self.out) > 6000:
                    del self.out[:3000]
        ws = WS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H = s.hollow
        for _ in range(60):
            s._tick(0.05)
        hive = None
        for t in s.towns[:14]:
            hive = H.found_hive(t, random.Random(1), "labor", "small")
            if hive:
                break
        check(hive is not None, "a small labour hive is founded (%.1f s)" % (time.time() - t0))
        if hive is None:
            return
        p = s.player
        p.body.immortal = True
        p.pos = [hive["x"] + 0.5, hive["y"] - 14.0 + 0.01, hive["z"] + 0.5]
        cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                s.world.request(cx + dx, cz + dz)
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                s.world.wait_chunk(cx + dx, cz + dz, 60)
        for _ in range(100):
            s._tick(0.05)
        near = [d for d in hive["devices"].values() if s.world.get(*d["a"]) == B.HOLLOW_DEVICE.get(d["kind"])]
        # a browser joining again (its chunks kept over a dropped connection): every device near it, as it is now
        ws.out.clear()
        s._handle(conn, {"t": "join", "mature": True})
        st = {tuple(m["pos"]): m["tile"] for m in ws.out if m.get("t") == "hdev_state"}
        same = [d for d in near if st.get(tuple(d["a"])) == json.loads(json.dumps(H.devices.tile(hive, d)))]
        check(len(near) >= 10 and len(same) == len(near),
              "a browser joining again hears every device near it as it is now: %d of %d (hdev_state)" % (len(same), len(near)))
        world_checks(s, H, hive, ws, conn)
    finally:
        try:
            app.unload()
        except Exception:
            pass
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)


def world_checks(s, H, hive, ws, conn):
    """(the safety layer's world sections are added here)"""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    random.seed(seed)
    t0 = time.time()
    sec_cantor()
    sec_tiles()
    sec_restart()
    sec_release()
    sec_pens()
    if "--unit" not in sys.argv:
        sec_world(seed)
    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.0fs" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
