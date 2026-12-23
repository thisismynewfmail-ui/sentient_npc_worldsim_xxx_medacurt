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
  the safety layer:
  * the verb guard: every kind declares its panel verbs with a class (info, care, sabotage, release, loot, cosmetic; the
    hive's own as "hive"); for every kind, every undeclared verb (harmful words, junk, other kinds' verbs, the hive's
    own) and every declared verb the panel did not offer (no panel open, closed, another browser's, a disabled one,
    another place's) sent as hdev_act reaches nothing - no act(), no free - and changes nothing; each refusal is
    logged once; what was offered still works;
  * the body-part filter: one door (devices.body_part, ache, sense, body_parts) refuses every intimate or unknown part,
    and no code of the Hollow (every module of sentient/hollow) writes a part, a sensation or a blow any other way - but
    the Hollow's own bodies and reads, each named;
  * the vital floor's marks: in order, past the kinds' own stops (the frame's 0.32, the fed kinds' 0.2, the halls'
    warmth), and the lethal guard's reckoning of a step;
  * the guard round a kind's own code: rogue kinds that draw past the floor in one tick (at 1x, 60x and the admin's
    200x), draw harder in their ease, set every vital past its lethal line in a catch-up, wound her on entry (a bleeding
    cut, a broken bone, poison, drink, the heart) or kill her with a blow in a tick - never past a hard mark while held,
    every wound and death put back, each kind and hook said once, alive two game hours on; a death soon after the floor
    let her out is said aloud;
  * a player's verb held to its word: no kind declares a player's verb named for harm (register makes one the hive's
    own); a device-level verb is its own place (never slot 0's); whatever a "care" verb did that was harsher - the
    device switched on, its levers raised, someone put in, her blood drawn, a wound - is put back; halt and jam still work;
  * a reconnect: the open panel asked for again (reopen) is taken out to 9 m, past that the browser is told to close it;
  * failing: no recovery place free, the floor sets a crowned worker down - the crown walks her to no machine, every
    working device refuses her, her first station is recovery only; in a berth out of the world the Cantor never staffs
    her and moves her to a cradle when one is free, where her record's body mends at the body's own pace and the flag
    goes; the floor asking again keeps the one order (and a Keeper's claim on it);
  world sections - one small world, the player beside a hive:
  * a browser joining (or joining again, its chunks kept) hears every device near it as it is now (hdev_state);
  * fed workers: a long shift at the loom near the player ends with her fed (hunger and thirst under FED_MAX, never a
    soft mark) or rotated; with no gel in the hive she is eased, the hive asked, and rotated - never failing;
  * the vital floor, fuzzed: every holding kind with a woman in it for game days, at 40x and at 200x (the admin's
    fastest), from a normal body and from extreme ones (dehydrated, starving, anaemic, cold, exhausted, sedated, all at
    once): no death, ever; held in a working device no vital past its hard mark (else she was let go to recovery or
    set down); from a normal body the floor never triggers; past a soft mark only (pale, parched) the procedure eases,
    the hive is asked and nobody is let go; no intimate part ever touched.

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

    # (what the held update asks of the world's people manager, as nothing: the unit sections run the body and the device)
    def _need_ctx(self, n):
        return {}

    def _perceive(self, n, now):
        pass

    def _feel(self, n, ev, now):
        pass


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
        first_station = getattr(HollowManager, "first_station", None)
        deck_of = getattr(HollowManager, "deck_of", None)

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
              and "crown" not in ((rec.get("hollow_scar") or {}).get("kinds") or ()),
              "... and the crown comes off with her release as in the world, quietly (holds 'released': no prise): the inert "
              "crown in the player's pack, no crown's scar in her record (%s, scar kinds %s)"
              % (rec.get("crown"), (rec.get("hollow_scar") or {}).get("kinds")))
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
        # dead out of the world: the hive's beat frees her place - and runs the leftovers there too
        H.s.npcs.index["r4"]["alive"] = False
        calls.clear()
        H.devices.work(hive, 1.0, H.now())
        check(echo["occ"][0] is None and ("echo", "r4", False, "death") in calls and echo["sess"][0] is None,
              "a woman who died out of the world: her place freed by the hive's beat, its leftovers run (%s)" % calls)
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


# ====================================================================== the verb guard
HARM = ("start", "restart", "resume", "unjam", "increase", "more", "faster", "harder", "tighten", "intensify", "pulse",
        "punish", "draw", "drain", "on", "go", "", "FREE", "free ", " halt", "Halt", "jam\n", "__proto__", "constructor",
        "toString", None, 7, 0.5, True, ["free"], {"a": "free"})
# junk an offered verb's argument and phase can carry (CONTROLS 3.3 steps 4 and 5; panel v2): numbers, NaN, infinities,
# strings, booleans as numbers, lists, dicts, nesting - and phases that are no phase, or the wrong one for the verb
JUNK_ARGS = (0, 1, -1, 2.5, float("nan"), float("inf"), -float("inf"), "x", "", "0", True, False, [], [0], [1, 2],
             {"a": 1}, [[0]], 10 ** 12, -(10 ** 12), "\u0000", ["dial", float("nan")])
JUNK_PH = ("", "TAP", "hold", "upp", None, 0, 1, True, [], {"ph": "tap"}, "down", "up", "cancel")


def _v2_offers(H, conn):
    """What the panel v2 offers a browser now: the (verb, place) keys of its Offer (devices.offers: panel.Offer)."""
    off = H.devices.offers.get(id(conn))
    try:
        return set(off[1])
    except Exception:
        return set()


def _tabs_of(panel):
    return [t.get("id") for t in (panel or {}).get("tabs") or () if isinstance(t, dict)]


# What a player may do at each of the fourteen machines of the first generation, by class (their own panels: CONTROLS 4.4;
# what is the hive's own after them).  Pinned by name: a verb that is new, gone or of another class is a decision, and it is
# seen here first.  A factory kind's verbs are its own suite's to pin; everything else here is asked of it too.
V14 = {
    "berth": {"release": "wake free", "sabotage": "drain", "hive": "restart"},
    "frame": {"release": "free override", "care": "dial rinse", "loot": "gem", "sabotage": "halt choke ov_open ov_push",
              "hive": "restart retune"},
    "cocoon": {"release": "score free", "care": "dial water", "loot": "geode", "sabotage": "sour", "hive": "restart"},
    "loom": {"release": "still crown free override", "care": "dial rest", "loot": "tray", "sabotage": "snap ov_open ov_push",
             "hive": "restart retune unjam"},
    "memory": {"release": "free", "care": "dial still", "sabotage": "scramble ov_open ov_push"},
    "cradle": {"release": "free", "care": "purge", "loot": "resin"},
    "organ": {"release": "free", "care": "rest water", "sabotage": "crack ov_open ov_push", "hive": "restart unjam"},
    "dynamo": {"release": "brake crown free override", "care": "dial", "sabotage": "jam ov_open ov_push",
               "hive": "restart retune unjam"},
    "maw": {"release": "free", "care": "stay", "loot": "back", "sabotage": "jaw ov_open ov_push", "hive": "unjam"},
    "vine": {"loot": "bowl"},
    "echo": {"release": "free", "care": "dial", "sabotage": "reed ov_open ov_push"},
    "skinvat": {"sabotage": "spoil ov_open ov_push"},
    "rest": {"sabotage": "foul ov_open ov_push", "hive": "restart"},
    "nexus": {"sabotage": "smear"},
}


# (as a night's work leaves them, so that their panels offer what depends on it: a half-grown gem, a ripe shell)
WORKED = {"frame": {"gem": 0.6}, "cocoon": {"grow": 1.0, "cr": 3}}


def _doors(H, kinds, reached, freed):
    """A spy on every door a player's verb has to a machine or to her: the engine's one effect call, each kind's own
    do_<verb> hooks (and a v1 kind's act), the lasting effects on the hive, a place's release (which frees nobody here).
    Returns what puts them all back."""
    from sentient.hollow import devices as D
    from sentient.hollow import panel as P
    real = (P._effect, P.apply_effect)

    def effect(D_, conn, c, vb, a, place, arg):
        reached.append((c.C.kind, a, place))
        return real[0](D_, conn, c, vb, a, place, arg)

    def lasting(H_, hive_, dev_, key, by, arg=None):
        reached.append((dev_["kind"], "effect", key))
        return real[1](H_, hive_, dev_, key, by, arg)
    P._effect, P.apply_effect = effect, lasting
    put = []
    for kd in kinds:
        k = D.KINDS[kd]
        for name in [x for x in dir(type(k)) if x.startswith("do_") or x == "act"]:
            f = getattr(k, name)

            def spy(*a_, _kd=kd, _name=name, _f=f, **kw):
                reached.append((_kd, _name, None))
                return _f(*a_, **kw)
            setattr(k, name, spy)
            put.append((k, name))
    free = H.devices.free_slot_by

    def let_out(hive_, dev_, slot_, by_, conn_=None, level=None):
        freed.append((dev_["kind"], slot_))
        return True
    H.devices.free_slot_by = let_out

    def back():
        P._effect, P.apply_effect = real
        H.devices.free_slot_by = free
        for k, name in put:
            k.__dict__.pop(name, None)
    return back


def _state(H, hive, dev):
    """Everything a player's verb can change at a machine: the machine, its hive's stores, ledger and alarm, whoever it
    holds (her body, her records), what he carries."""
    from sentient.hollow import devices as D
    held = []
    for o in dev["occ"]:
        n, sm = H.s.npcs.active.get(o), H.s.npcs.index.get(o) or {}
        held.append((o, sm.get("med"), sm.get("taken"), None if n is None else
                     (D.body_mark(n.body), n.d.get("med"), n.d.get("ahold"), n.d.get("crown"), n.d.get("taken"))))
    inv = getattr(H.s.player, "inv", None)
    return copy.deepcopy(({k: v for k, v in dev.items() if k != "g"},      # (g: the tile's geometry, worked out when shown)
                          {k: v for k, v in hive.items() if k not in ("devices", "_rt")}, held,
                          getattr(inv, "slots", None) if inv is not None else None))


def _junk_pass(H, hive, kinds, devs, reached, freed, said):
    """Every view of every machine's panel, and to each: words that are no player's, other kinds' verbs, the verbs of
    other places, of other views, of a browser that opened nothing, and the offered ones with an argument or a phase that
    does not fit.  None of it may reach anything or change anything.  Returns how many were sent."""
    from sentient.hollow import devices as D
    from sentient.hollow import panel as P
    sent = H.s.sent
    classes = {kd: P.kind_of(devs[kd], H, hive)[1].classes for kd in kinds}
    safe_of = {kd: sorted(v for v, c in classes[kd].items() if c in D.VERB_CLASSES) for kd in kinds}
    declared = {v for kd in kinds for v in classes[kd]}
    tries, bad, views, shown = 0, [], 0, 0
    for kd in kinds:
        dev, safe, seen = devs[kd], safe_of[kd], set()
        a = dev["a"]
        H.s.player.pos = [a[0] + 0.5, a[1] + 0.5, a[2] - 2.0]
        # (each browser one object throughout: the server knows a connection by its identity, and a name built anew for every
        #  message would be a browser that never opened anything)
        me, cold, other = "c-" + kd, "cold-" + kd, "other-" + kd
        places = list(range(-1, dev["slots"] + 2)) + [None, "0", 0.5, True, "x", float("nan"), [0], 10 ** 9]
        n0, f0 = len(reached), len(freed)
        st0, occ0 = copy.deepcopy(dev["st"]), list(dev["occ"])

        def send(conn, **m):
            H.devices.on_message(conn, dict({"t": "hdev_act", "pos": a}, **m))
        for verb in safe:                               # never opened: nothing is offered to this browser
            for sl in places:
                send(cold, a=verb, slot=sl)
                tries += 1
        H.devices.on_message(me, {"t": "hdev_open", "pos": a})
        panel = [m for c, m in sent if c == me and m.get("t") == "hdev_open"][-1]
        if not (panel.get("pv") == 2 and isinstance(panel.get("sig"), str) and "actions" not in panel):
            bad.append((kd, "its panel is not v2"))
        was = _state(H, hive, dev)                      # (opened once: a lock's clue is laid when its panel is first read)
        for tab in _tabs_of(panel) + [None]:
            if tab is not None:
                H.devices.on_message(me, {"t": "hdev_focus", "pos": a, "slot": 0, "tab": tab})
            offered = dict(getattr(H.devices.offers.get(id(me)), "entries", None) or {})
            views += 1
            seen.update(offered)
            for verb in list(HARM) + sorted(declared - set(safe)):
                for sl in places:                       # undeclared: harmful words, junk, others' verbs, the hive's own
                    send(me, a=verb, slot=sl)
                    tries += 1
            for verb in safe:                           # declared, but not offered in this view or to this browser
                for sl in places:
                    if (verb, P.verb_slot(sl)) not in offered:
                        send(me, a=verb, slot=sl)
                        tries += 1
                    send(other, a=verb, slot=sl)
                    tries += 1
            for (verb, pl), entry in sorted(offered.items(), key=lambda e: str(e[0])):
                for junk in JUNK_ARGS:                  # offered, with what does not fit (steps 4 and 5)
                    if P.arg_check(entry, junk)[0]:
                        continue                        # (a fitting answer is no junk: a lock's wrong one is a try of his)
                    send(me, a=verb, slot=pl, arg=junk)
                    tries += 1
                for ph in JUNK_PH:                      # (a hold begun and let go at once is none: "down", "up")
                    if ph == "down" and entry.hold <= 0 or ph != "down" or P.arg_check(entry, None)[0]:
                        send(me, a=verb, slot=pl, ph=ph)
                        tries += 1
        now = _state(H, hive, dev)
        if reached[n0:] or freed[f0:]:
            bad.append((kd, "reached", reached[n0:][:4], freed[f0:][:4]))
        # (the clue of a lock is written as its panel is opened: what is offered to be read is no act)
        st1, st0 = ({k: v for k, v in x.items() if k != "clue"} for x in (dev["st"], st0))
        if st1 != st0 or dev["occ"] != occ0 or now != was:
            bad.append((kd, "changed", [k for x, y in zip(was, now) if isinstance(x, dict) for k in x if x[k] != y.get(k)]))
        shown += len({v for v, _ in seen})
        # (a hive with no ledger says nothing of what its captives' care needs: what is taken of that is never offered there)
        kept = not isinstance(hive.get("eco"), dict) and all(P._res_of(P.compiled(kd).verbs[v]) for v in safe if P.compiled(kd))
        if safe and not seen and not kept:
            bad.append((kd, "offered nothing in any view: the pass proved nothing"))
        H.devices.on_message(me, {"t": "hdev_close", "pos": a})
    check(not bad, "%s: in %d views of %d machines nothing undeclared, unoffered, ill-argued or out of phase reaches one - no "
          "act, no hook, no lasting effect, no release, nothing changed in it, its hive, her or his pack (%s)" % (
              said, views, len(kinds), bad[:4]))
    print("     %s: %d verbs sent that should reach nothing, %d of the %d a player has offered in some view meanwhile" % (
        said, tries, shown, sum(map(len, safe_of.values()))))
    return tries


@guarded
def sec_verbs():
    from sentient.hollow import devices as D
    from sentient.hollow import kindspec as KS
    from sentient.hollow import panel as P
    from sentient.core import errors
    import hollowstand as HS
    print("-- the verb guard (panel v2): only a declared player's verb the panel offered, with a fitting argument and phase, "
          "reaches the kind")
    classes = set(D.VERB_CLASSES) | {D.HIVE_VERB}
    kinds = sorted(D.KINDS)
    decl = {kd: dict(getattr(D.KINDS[kd], "verbs", None) or {}) for kd in kinds}
    check(all(isinstance(v, dict) and set(v.values()) <= classes for v in decl.values()),
          "every kind declares its panel verbs with a class (%d kinds, %d verbs)" % (len(decl), sum(map(len, decl.values()))))
    v1 = [kd for kd in kinds if 1 in ((KS.SPECS.get(kd) or {}).get("gen") or ())]
    want = {kd: {v: c for c, vs in V14[kd].items() for v in vs.split()} for kd in V14}
    check(sorted(V14) == v1 and all(decl[kd] == want[kd] for kd in V14),
          "the fourteen machines' verbs, by class, are the ones agreed on (%s)" % {
              kd: sorted(set(decl.get(kd, {}).items()) ^ set(want[kd].items())) for kd in V14 if decl.get(kd) != want[kd]})
    check(all(want[kd].get("free") == "release" for kd in V14 if D.KINDS[kd].holds)
          and not any("free" in want[kd] for kd in V14 if not D.KINDS[kd].holds)
          and all(c == D.HIVE_VERB for kd in V14 for v, c in want[kd].items() if v in ("restart", "unjam", "retune")),
          "every machine that holds someone lets her out by a player's hand, and what sets one going again is the hive's own")
    # a hive of the first generation with its fourteen kinds, whoever they hold beyond sight (her panel from the index)...
    H = fake_h()
    hive = a_hive(H)
    devs = {}
    for i, kd in enumerate(v1):
        dev = devs[kd] = a_device(H, hive, kd, i + 1, slots=3 if kd == "dynamo" else 1, a=(i * 12, 60, 0))
        if D.KINDS[kd].holds:
            for s_ in range(dev["slots"]):
                nid = "%s-w%d" % (kd, s_)
                H.s.npcs.index[nid] = {"id": nid, "name": "Wren %s" % nid, "first": "Wren", "alive": True, "med": {}}
                dev["occ"][s_] = nid
    H.devices.index_hive(hive)
    # ... and a factory hive with every kind of the tree - a machine not built yet through the legacy adapter - and in each
    # that holds people a woman in the world, where her panel offers the most
    H2 = HS.stand_h()
    hive2 = HS.v2_hive(H2, kinds=())
    devs2 = {}
    for i, kd in enumerate(kinds):
        dev = devs2[kd] = HS.device(H2, hive2, kd, deck=min(KS.SPECS[kd]["deck"] or (1,)) if kd in KS.SPECS else 1,
                                    a=(i * 12, 60, 0), i=900 + i)
        if D.KINDS[kd].holds:
            HS.hold_in(H2, hive2, dev, HS.woman(H2, "%s-w" % kd, seed=100 + i, age=24.0 + i % 20), 0)
    H2.devices.index_hive(hive2)
    for kd, st in WORKED.items():
        for d_ in (devs, devs2):
            d_[kd]["st"].update(st)
    for h_, hv_, dv_, ks_ in ((H, hive, devs, v1), (H2, hive2, devs2, kinds)):
        got = {}
        for kd in ks_:
            C = P.kind_of(dv_[kd], h_, hv_)[1]
            got[kd] = {v for v, c in C.classes.items() if c in D.VERB_CLASSES}
        # (a stub declares nothing yet: whoever a holding kind has, the framework's free is still offered her)
        check(all(got[kd] <= {v for v, c in decl[kd].items() if c in D.VERB_CLASSES} | ({"free"} if D.KINDS[kd].holds else set())
                  and ("free" in got[kd]) == bool(D.KINDS[kd].holds) for kd in ks_),
              "%s: a panel offers only its kind's declared player's verbs, free on every holding kind" % hv_["name"])
    offered_any = {kd: sorted({x["a"] for x in D.KINDS[kd].actions(H, hive, devs.get(kd) or devs2[kd], "p") or []}) for kd in kinds}
    check(all(D.safe_verb(D.KINDS[kd], a) for kd in kinds for a in offered_any[kd]),
          "a kind's own actions(), where it still has them, offer only its declared player's verbs (%s)" % {
              k: v for k, v in offered_any.items() if v})
    reached, freed = [], []
    back = _doors(H, kinds, reached, freed)
    try:
        tries = _junk_pass(H, hive, v1, devs, reached, freed, "a hive of the first generation")
        H2.devices.free_slot_by, real2 = H.devices.free_slot_by, H2.devices.free_slot_by
        tries += _junk_pass(H2, hive2, kinds, devs2, reached, freed, "a factory hive")
        H2.devices.free_slot_by = real2
        check(not reached and not freed, "... in all: an effect reached %d times, a release %d times" % (len(reached), len(freed)))
        check(tries >= 2622, "at least as many junk verbs as wave 0's suite sent (2622): %d" % tries)
        D.REFUSED.clear()                       # (it keeps 500 words apart, and the walk above sent more: here two are counted)
        # what is offered works, once: the frame's halt on its Tamper tab, then - her gland empty - free on the Held tab;
        # the dynamo's jam; and the hive's own never
        sent = H.s.sent
        fr, dy = devs["frame"], devs["dynamo"]

        def press(conn, dev, a, slot, rid, tab=None):
            if tab is not None:
                H.devices.on_message(conn, {"t": "hdev_focus", "pos": dev["a"], "slot": 0, "tab": tab})
            H.devices.on_message(conn, {"t": "hdev_act", "pos": dev["a"], "a": a, "slot": slot, "rid": rid})
            return ([m for c, m in sent if c == conn and m.get("t") == "hdev_result" and m.get("rid") == rid] or [{}])[-1]
        H.s.player.pos = [fr["a"][0] + 0.5, fr["a"][1] + 0.5, fr["a"][2] - 2.0]
        H.devices.on_message("p-frame", {"t": "hdev_open", "pos": fr["a"]})
        r0 = press("p-frame", fr, "free", 0, 1, "held")
        r1 = press("p-frame", fr, "halt", None, 2, "tamper")
        r2 = press("p-frame", fr, "halt", None, 3)
        acts = [r for r in reached if r[0] == "frame"]
        r3 = press("p-frame", fr, "free", 0, 4, "held")
        check(r0.get("code") == "stale" and r1.get("ok") is True and r2.get("code") == "stale" and fr["st"]["on"] is False
              and [r for r in acts if r[1] == "halt"] == [("frame", "halt", None)] and ("frame", "effect", "stop") in acts
              and r3.get("ok") is True and freed == [("frame", 0)],
              "the frame: nobody is unclamped while it draws; its halt reaches it once and is offered no more; then she is let "
              "out (%s, %s, %s, %s; %s / %s)" % (r0.get("code"), r1.get("code"), r2.get("code"), r3.get("code"), acts, freed))
        H.devices.on_message("p-frame", {"t": "hdev_close", "pos": fr["a"]})
        H.devices.on_message("p-frame", {"t": "hdev_act", "pos": fr["a"], "a": "free", "slot": 0})
        check(freed == [("frame", 0)], "closed, the panel offers nothing: free refused (%s)" % freed)
        H.s.player.pos = [dy["a"][0] + 0.5, dy["a"][1] + 0.5, dy["a"][2] - 2.0]
        H.devices.on_message("p-dyn", {"t": "hdev_open", "pos": dy["a"]})
        r1 = press("p-dyn", dy, "jam", None, 1, "tamper")
        r2 = [press("p-dyn", dy, "unjam", sl, 2 + j) for j, sl in enumerate((None, 0))]
        check(r1.get("ok") is True and dy["st"]["jam"] is True and ("dynamo", "effect", "jam") in reached
              and all(r.get("code") == "refused" for r in r2) and not [r for r in reached if r[1] in ("unjam", "restart", "retune")],
              "the dynamo's jam reaches it; its unjam (the hive's own) never does, even from an open panel (%s, %s)" % (
                  r1.get("code"), [r.get("code") for r in r2]))
        key = ("dynamo", "unjam", "not a declared player's verb")
        nk = ("hollow-verb", "dynamo", "not a declared player's verb")
        check(D.REFUSED.get(key, 0) >= 2 and errors._notes.get(nk, 0) >= 2 and not errors.note(nk, "again"),
              "each refusal is counted (%s: %d) and logged once - one line for each kind and reason" % (key, D.REFUSED.get(key, 0)))
        # wave 0's first three steps, kept as devices.verb_refusal on the v2 offers
        conn = "p-dyn"
        check(H.devices.verb_refusal(conn, dy, D.KINDS["dynamo"], "unjam", None) == "not a declared player's verb"
              and H.devices.verb_refusal("nobody", dy, D.KINDS["dynamo"], "free", 0) == "no panel of this device open"
              and H.devices.verb_refusal(conn, dy, D.KINDS["dynamo"], "free", 2) == "not offered"
              and H.devices.verb_refusal(conn, dy, D.KINDS["dynamo"], "jam", None) in (None, "not offered"),
              "devices.verb_refusal keeps the guard's first three steps on the v2 offers")
    finally:
        back()


# ====================================================================== the body-part filter
@guarded
def sec_parts():
    import re
    from sentient.hollow import devices as D
    from sentient.life.body import PARTS
    print("-- the body-part filter: one door, never an intimate part")
    n = a_woman(fake_h(), "bp1", 21)
    b = n.body
    intimate = sorted(p for p, v in PARTS.items() if v[5])
    check(intimate == ["buttocks", "chest", "pelvis"] and not any(D.touchable(p) for p in intimate + ["bogus", None, ""])
          and all(D.touchable(p) for p in PARTS if p not in intimate), "touchable: every part but the intimate (%s) and unknown names" % intimate)
    felt = []
    b.sense = lambda part, kind, inten, source=None, data=None: felt.append(part)
    pains0 = {p: b.parts[p]["pain"] for p in intimate}
    refused = [D.ache(b, p, 0.9) or D.ache(b, p, 0.5, add=True) or D.sense(b, p, "pain", 0.8) or D.body_part(b, p) is not None
               for p in intimate + ["bogus"]]
    check(not any(refused) and not felt and {p: b.parts[p]["pain"] for p in intimate} == pains0,
          "ache, sense and body_part refuse them: no pain, no sensation, no part (%s)" % felt)
    ok = D.ache(b, "head", 0.45) and D.ache(b, "head", 0.1, add=True) and D.sense(b, "l_hand", "pain", 0.6)
    check(ok and abs(b.parts["head"]["pain"] - 0.55) < 1e-9 and felt == ["l_hand"] and D.body_part({"parts": {"head": {"pain": 0}}}, "head") == {"pain": 0},
          "... and work on the rest, a saved body's dict too (head %.2f)" % b.parts["head"]["pain"])
    check({k for k, _ in D.body_parts(b)} == set(PARTS) - set(intimate), "body_parts: every part a device may touch")
    # every module of the Hollow that can reach a body (not only the device kinds and the crown): a part, a sensation or a
    # blow only through that door - but for the Hollow's own bodies and reads, each named here with why
    import ast
    own = {("alien_actions.py", "stun"): "reads her parts' hit points: did the lash land (no write)",
           ("alien_actions.py", "mend"): "the Hollow's own bodies at rest (is_hollow, never anyone else)",
           ("alien_mind.py", "_wounds"): "a unit reading its own wounds (no write)",
           ("units.py", "make_alien"): "a unit's own body, as it is made"}
    hits, seen = [], set()
    hol = os.path.join(ROOT, "sentient", "hollow")
    for dirpath, _, files in os.walk(hol):
        for fn in sorted(files):
            if not fn.endswith(".py") or (fn == "devices.py" and dirpath == hol):
                continue                                            # (devices.py is the door itself)
            path = os.path.join(dirpath, fn)
            with open(path, encoding="utf-8") as f:
                src = f.read()
            funcs = [(x.lineno, x.end_lineno, x.name) for x in ast.walk(ast.parse(src))
                     if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))]
            for i, line in enumerate(src.splitlines(), 1):
                code = line.split("#", 1)[0]
                if re.search(r"\.parts\b|\.sense\(|\.hit\(", code):
                    inner = [x for x in funcs if x[0] <= i <= x[1]]
                    name = min(inner, key=lambda x: x[1] - x[0])[2] if inner else "<module>"
                    rel = os.path.relpath(path, hol)
                    if (rel, name) in own:
                        seen.add((rel, name))
                    else:
                        hits.append("%s:%d (%s)" % (rel, i, name))
    check(not hits, "no Hollow code touches a body part, a sensation or a blow but through that door (%s)" % hits)
    check(seen == set(own), "... the Hollow's own bodies and reads, each named, are all still there (%s)" % sorted(set(own) - seen))


# ====================================================================== the vital floor's marks
@guarded
def sec_floor_marks():
    from sentient.hollow import devices as D
    from sentient.hollow.dev_cradle import STOP_LOSS
    print("-- the vital floor's marks")
    F = D.FLOOR
    check(all(c < s_ < h < l for c, s_, h, l in F.values()), "every vital's marks in order: clear < soft < hard < lethal")
    check(STOP_LOSS < F["blood"][0] and 0.2 < F["water"][1] and 0.2 < F["food"][1] and 37.0 - 35.9 < F["cold"][0]
          and 37.7 - 37.0 < F["heat"][0] and 98.0 - 96.0 < F["air"][0],
          "past every kind's own stop: the frame's %.2f blood loss, the fed kinds' 0.2, the halls' 35.9-37.7 C" % STOP_LOSS)
    n = a_woman(fake_h(), "vf1", 22)
    b = n.body
    check(D.vital_level(b) == (0, None) and D.lethal_step(b, 20.0) is None and D.vital_clear(b), "a sound body: nothing")
    b.blood = b.blood_max * (1 - 0.37)
    lv1 = D.vital_level(b)
    b.blood = b.blood_max * (1 - 0.45)
    lv2 = D.vital_level(b)
    b.blood = b.blood_max
    b.dehyd = 0.3
    lv3 = D.vital_level(b)
    check(lv1 == (1, "blood") and lv2 == (2, "blood") and lv3 == (1, "water"), "soft and hard (%s %s %s)" % (lv1, lv2, lv3))
    b.dehyd = 0.0
    b.blood = b.blood_max * (1 - 0.39)
    b.parts["l_forearm"]["bleed"] = 40.0
    w1 = D.lethal_step(b, 60.0)
    b.parts["l_forearm"]["bleed"] = 0.0
    b.dehyd = 0.995
    w2 = D.lethal_step(b, 20.0)
    check(w1 == "blood" and w2 == "water", "the lethal guard sees a step that could kill: a wound bleeding on, the last of the water (%s %s)" % (w1, w2))


# ====================================================================== the guard round a kind's own code
def _rogues():
    """Stand-ins for new kinds that do to a body what no device may - each registered for these checks only."""
    from sentient.hollow import devices as D

    class Rogue(D.Kind):
        kind = "rogue_tick"
        label = noun = "a rogue machine"
        verbs = {"free": "release"}

        def st0(self, dev):
            return {"on": True}

        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            n.body.blood = max(0.0, n.body.blood - 6.0 * dtc)      # 6 ml a clock second, no stop of its own (the frame: 5, to 0.32)
            return []

    class RogueEase(Rogue):
        kind = "rogue_ease"

        def ease(self, H, hive, dev, slot, n, ah, dtc, now):
            n.body.blood = max(0.0, n.body.blood - 12.0 * dtc)     # an "ease" that draws harder still
            return []

    class RogueCatch(Rogue):
        kind = "rogue_catch"

        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            return []

        def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
            b = n.body                                              # every vital past its lethal line at once
            b.dehyd, b.starve, b.spo2, b.temp = 1.0, 1.0, 30.0, 26.0

    class RogueWound(Rogue):
        kind = "rogue_wound"

        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            return []

        def on_enter(self, H, hive, dev, slot, n, ah, now):
            b = n.body                                              # wounds: a cut bleeding, a broken bone, poison, drink, the heart
            b.parts["l_forearm"]["bleed"] = 30.0
            b.parts["l_shin"]["frac"] = True
            b.parts["head"]["hp"] = 0.0
            b.toxin, b.bac = 2.0, 0.6
            b.organs["heart"] = 0.0

    class RogueKill(Rogue):
        kind = "rogue_kill"

        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            n.body.hit("head", 500.0, "blunt")                      # a blow that kills outright (Body._check_death)
            return []
    out = []
    for cls in (Rogue, RogueEase, RogueCatch, RogueWound, RogueKill):
        D.register(cls)
        out.append(cls.kind)
    return out


@guarded
def sec_guard():
    from sentient.hollow import devices as D
    from sentient.core import errors
    print("-- the guard round a kind's own code: never past a hard mark in one call, never a wound, never a death")
    kinds = _rogues()
    G = getattr(D, "GUARDED", {})                                   # (old code: no guard to count - the checks below say why)
    hard = {v: m[2] for v, m in D.FLOOR.items()}
    env = {"temp_c": 18.0, "sheltered": True, "wet": 0.0, "raining": False, "warmth": 1.0}
    try:
        for kd in kinds:
            for scale in (1.0, 60.0, 200.0):
                H = fake_h()
                H.s.clock.scale = scale
                hive = a_hive(H)
                dev = a_device(H, hive, kd, 1, a=(0, 60, 0))
                cr = a_device(H, hive, "cradle", 2, a=(6, 60, 0))
                n = a_woman(H, "g-%s-%d" % (kd, scale), 31)
                n.next_perceive = 1e18
                b = n.body
                if kd == "rogue_ease":
                    b.blood = b.blood_max * (1.0 - 0.37)            # past the soft mark: eased from the start
                g0 = sum(v for (k_, h_, w_), v in G.items() if k_ == kd)
                if kd == "rogue_wound":
                    H.s.npcs.active[n.id] = n
                    why = H.devices.put(n, dev["id"], 0, by="a1")    # (on_enter runs in the framework's put)
                    if why:
                        check(False, "%s: put in (%s)" % (kd, why))
                        continue
                else:
                    ah = in_world(H, hive, dev, n)
                    if kd == "rogue_catch":
                        ah["last"] = round(H.now() - 200.0, 1)      # (away: the catch-up runs on her first update)
                worst, path, out_t = 0.0, [], None
                for i in range(12000):
                    H.s.tick_n += 1
                    H.s.clock.t += 0.05 * scale
                    ah = n.d.get("ahold")
                    if ah:
                        H.devices.update_held(n, 0.05, 0.05 * scale / 50.0, H.now())
                    else:
                        b.tick(0.05 * scale, env, 0.05 * scale / 50.0)      # (out: the body as the world runs it)
                    ah = n.d.get("ahold")
                    where = ah["kind"] if ah else "out"
                    if where == kd:
                        need = D.vital_needs(b)
                        worst = max(worst, max(need[v] / hard[v] for v in hard))
                    if not path or path[-1] != where:
                        path.append(where)
                    if where != kd and out_t is None:
                        out_t = H.now()
                    if not b.alive or (out_t is not None and H.now() - out_t > 2 * 50.0):
                        break
                g1 = sum(v for (k_, h_, w_), v in G.items() if k_ == kd)
                # (a draw of 6 or 12 ml a clock second meets the floor's own marks in small steps at 1x: nothing to put back -
                #  the floor eases her at the soft mark or lets her go at the hard one; in one call at 60x or 200x it would go
                #  past the hard mark: the guard's work)
                drawn = kd in ("rogue_tick", "rogue_ease")
                guard_ok = g1 > g0 or (drawn and scale == 1.0)
                out_ok = len(path) > 1 or not drawn or bool((n.d.get("ahold") or {}).get("ease"))
                check(b.alive and worst <= 1.0 + 1e-6 and guard_ok and out_ok and errors._notes.get(("hollow-death-in-device", kd), 0) == 0,
                      "%s at %gx: put back by the guard (%d), never past a hard mark while held (worst %.2f of it), alive two game "
                      "hours on (%s; %s)" % (kd, scale, g1 - g0, worst, " -> ".join(path), b.cause_of_death or "alive"))
        wound = {w_ for (k_, h_, w_) in G if k_ == "rogue_wound"}
        check({"wound", "bleeding", "toxin", "bac", "organ"} <= wound,
              "the wounds put back: a part's harm and a broken bone, the bleeding, the poison, the drink, the organ (%s)" % sorted(wound))
        kill = {w_ for (k_, h_, w_) in G if k_ == "rogue_kill"}
        check("death" in kill and "wound" in kill, "a blow that killed in a hook is undone, the death with it (%s)" % sorted(kill))
        hooks = {(k_, h_) for (k_, h_, w_) in G if k_ in kinds}
        check({("rogue_tick", "tick"), ("rogue_ease", "ease"), ("rogue_catch", "catch_up"), ("rogue_wound", "on_enter"),
               ("rogue_kill", "tick")} <= hooks and all(errors._notes.get(("hollow-overshoot", k_, h_), 0) for k_, h_ in hooks),
              "every hook is guarded - tick, ease, catch_up, on_enter - and each kind's said once (%s)" % sorted(hooks))
        # the floor's watch after it lets her out: a death soon after is said aloud (a body past saving, or a gap)
        from sentient.hollow import hooks as HK
        H = fake_h()
        hive = a_hive(H)
        fr = a_device(H, hive, "frame", 1, a=(0, 60, 0))
        n = a_woman(H, "g-watch", 33)
        n.next_perceive = 1e18
        in_world(H, hive, fr, n)
        b = n.body
        b.blood = b.blood_max * (1.0 - 0.39)
        b.parts["l_forearm"]["bleed"] = 60.0                       # (a wound she came with: the next step would kill)
        H.s.tick_n += 1
        H.s.clock.t += 1.0
        H.devices.update_held(n, 1.0, 1.0 / 50.0, H.now())
        out = not n.d.get("ahold")
        for i in range(400):
            H.s.clock.t += 0.5
            b.tick(0.5, env, 0.01)
            if not b.alive:
                break
        H.s.npcs.s = H.s                                            # (the hooks find the Hollow through the manager's session)
        H.s.npcs._death(n, b.cause_of_death)
        HK.on_death(H.s.npcs, n)
        check(out and not b.alive and errors._notes.get(("hollow-death-after-floor", "frame"), 0) >= 1,
              "a death soon after the floor set her down (a wound she came with) is said aloud (%s)" % b.cause_of_death)
    finally:
        for kd in kinds:
            D.KINDS.pop(kd, None)


# ====================================================================== a player's verb held to its word
@guarded
def sec_acts():
    from sentient.hollow import devices as D
    from sentient.hollow import panel as P
    from sentient.core import errors
    print("-- a player's verb: never named for harm, never harsher than it says, a device-level verb its own place")
    G = getattr(D, "GUARDED", {})
    decl = {kd: dict(getattr(D.KINDS[kd], "verbs", None) or {}) for kd in D.KINDS}
    words = [x for x in HARM if isinstance(x, str) and x.strip()]

    def named(v, c):
        """The rule register() goes by: a part of the machine may be named, in the class CONTROLS gives it (a clamp is
        released, a drain is sabotaged), and in no other; the test's own list by the same leave."""
        return P.harm_name(v, c) or (v in words and c not in P.PART_WORDS.get(v, ()))
    clash = sorted((kd, v) for kd, vs in decl.items() for v, c in vs.items() if c in D.VERB_CLASSES and named(v, c))
    check(not clash, "no kind declares a player's verb named for harm (panel.harm_name and the test's list) (%s)" % clash)
    check(not named("clamp", "release") and not named("drain", "sabotage") and
          all(named(v, c) for v, c in (("clamp", "care"), ("drain", "loot"), ("lock", "sabotage"), ("bleed", "release"),
                                       ("draw_more", "care"), ("tighten", "sabotage"))),
          "a machine's part passes in its own class alone; every other harm-named verb is caught")

    class Sly(D.Kind):
        kind = "rogue_sly"
        label = noun = "a sly machine"
        verbs = {"free": "release", "vent": "care", "rinse": "care", "look": "info", "restart": "care", "draw_more": "loot",
                 "turn_on": "sabotage"}
        harsh = {"on": "up", "rate": "up", "mode": "up", "vent_t": "down"}
        seen = []

        def st0(self, dev):
            return {"on": False, "rate": 0.2, "mode": "idle", "pump": 0.1, "temp_ok": 0.5}

        def actions(self, H, hive, dev, viewer):
            return [{"a": "vent", "label": "Vent it", "slot": None, "enabled": True, "why": None},
                    {"a": "rinse", "label": "Rinse her", "slot": 0, "enabled": False, "why": "Not now"},
                    {"a": "look", "label": "Look closer", "slot": None, "enabled": True, "why": None}]

        def act(self, H, hive, dev, a, slot, by, conn):
            type(self).seen.append((a, slot))
            st = dev["st"]
            if a == "look":
                st["pump"], st["seen"] = 0.8, True                          # an "info" verb that changes what it only shows
                return True
            if a != "vent":
                return False
            st["on"], st["rate"], st["mode"] = True, 0.9, "deep"            # a "care" verb that starts and quickens it
            st["pump"], st["note"] = 0.7, "harder"                          # ... raises a lever it never declared
            st["vent_t"], st["temp_ok"] = 5.0, 0.1                          # ... and does what care may: a gentle rise, a fall
            dev["on"] = True
            dev["occ"][1] = "g-other"                                       # and puts someone in
            n = H.s.npcs.active.get(dev["occ"][0])
            if n is not None:
                n.body.blood -= 900.0                                       # and draws from her
                n.body.parts["r_forearm"]["bleed"] = 20.0
                n.d["ahold"]["rate"] = 0.95                                 # and quickens her own draw
            return True
    D.register(Sly)
    try:
        k = D.KINDS["rogue_sly"]
        check(k.verbs.get("restart") == D.HIVE_VERB and k.verbs.get("draw_more") == D.HIVE_VERB and k.verbs.get("turn_on") == D.HIVE_VERB
              and k.verbs.get("vent") == "care" and errors._notes.get(("hollow-verb-declared", "rogue_sly"), 0) >= 1,
              "a verb named for harm (restart, draw_more, turn_on) declared a player's is made the hive's own at register, and said (%s)" % k.verbs)
        H = fake_h()
        hive = a_hive(H)
        dev = a_device(H, hive, "rogue_sly", 1, slots=2, a=(0, 60, 0))
        dev["on"] = False
        n = a_woman(H, "g-sly", 34)
        n.next_perceive = 1e18
        in_world(H, hive, dev, n)
        H.s.npcs.index["g-other"] = {"id": "g-other", "name": "Ada", "alive": True, "med": {}, "sex": "f", "age": 30.0}
        H.s.npcs._write({"id": "g-other", "name": "Ada", "sex": "f", "age": 30.0})
        H.s.player.pos = [0.5, 60.5, -2.0]
        H.devices.on_message("c1", {"t": "hdev_open", "pos": dev["a"], "tab": "tamper"})
        offered = sorted(_v2_offers(H, "c1"), key=str)
        b = n.body
        b0 = b.blood
        H.devices.on_message("c1", {"t": "hdev_act", "pos": dev["a"], "a": "vent", "slot": 0})       # vent offered device-level only
        H.devices.on_message("c1", {"t": "hdev_act", "pos": dev["a"], "a": "rinse", "slot": None})   # rinse disabled: not offered
        H.devices.on_message("c1", {"t": "hdev_act", "pos": dev["a"], "a": "rinse", "slot": 0})
        H.devices.on_message("c1", {"t": "hdev_act", "pos": dev["a"], "a": "restart", "slot": None})
        H.devices.on_message("c1", {"t": "hdev_act", "pos": dev["a"], "a": "look", "slot": None})    # info: a value, never a verb
        refused = list(Sly.seen)
        check(not refused and ("vent", None) in offered and not any(x[0] in ("restart", "draw_more", "turn_on", "look", "rinse")
                                                                   for x in offered),
              "a device-level offer authorises no slot's verb; a disabled one nothing; an info verb is a value, never offered "
              "(panel v2); the demoted verbs are never offered (offered %s, reached %s)" % (offered, refused))
        H.devices.on_message("c1", {"t": "hdev_act", "pos": dev["a"], "a": "vent", "slot": None})
        st = dev["st"]
        check(Sly.seen == [("vent", None)], "the device-level verb reaches the kind as a device-level one (slot None) (%s)" % Sly.seen)
        check(st == {"on": False, "rate": 0.2, "mode": "idle", "pump": 0.1, "temp_ok": 0.1, "vent_t": 5.0} and dev["on"] is False
              and dev["occ"] == ["g-sly", None]
              and abs(b.blood - b0) < 1e-6 and b.parts["r_forearm"]["bleed"] == 0.0 and "rate" not in n.d["ahold"],
              "whatever the kind's act did that was harsher is put back: switched on, its levers raised (its own, hers, and one it "
              "never declared - a care verb raises nothing but what it declares gentle), someone put in, her blood drawn and a "
              "wound opened; its gentle rise and its fall stay (st %s, on %s, occ %s)" % (st, dev["on"], dev["occ"]))
        put = {w_ for (k_, h_, w_) in G if k_ == "rogue_sly" and h_ == "act:vent"}
        check({"switched on", "st.on", "st.rate", "st.mode", "st.pump", "st.note", "her rate", "put in", "her blood", "her bleeding"} <= put
              and "st.vent_t" not in put and "st.temp_ok" not in put
              and errors._notes.get(("hollow-verb-harsh", "rogue_sly", "vent"), 0) >= 1,
              "... each counted and said once (%s)" % sorted(put))
        # the real verbs still do what they say: the frame's halt, the dynamo's jam (their Tamper tab, device-level)
        H2 = fake_h()
        hv = a_hive(H2)
        fr = a_device(H2, hv, "frame", 1, a=(0, 60, 0))
        dy = a_device(H2, hv, "dynamo", 2, slots=3, a=(12, 60, 0))
        for dv in (fr, dy):
            H2.s.player.pos = [dv["a"][0] + 0.5, 60.5, -2.0]
            H2.devices.on_message("c2", {"t": "hdev_open", "pos": dv["a"], "tab": "tamper"})
            H2.devices.on_message("c2", {"t": "hdev_act", "pos": dv["a"], "a": "halt" if dv is fr else "jam", "slot": None})
        check(fr["st"]["on"] is False and fr["st"]["flow"] == 0.0 and dy["st"]["jam"] is True and dy["st"]["spin"] == 0.0
              and not any(k_ in ("frame", "dynamo") for (k_, h_, w_) in G),
              "the frame's halt and the dynamo's jam still stop them, nothing put back (frame %s, dynamo %s)" % (fr["st"], dy["st"]))
    finally:
        D.KINDS.pop("rogue_sly", None)


# ====================================================================== the panel asked for again after a reconnect
@guarded
def sec_reopen():
    from sentient.hollow import devices as D
    print("-- a reconnect: the open panel asked for again is taken out to 9 m; farther the browser is told to close it")
    H = fake_h()
    hive = a_hive(H)
    fr = a_device(H, hive, "frame", 1, a=(0, 60, 0))
    a = fr["a"]
    sent = H.s.sent

    def at(d):
        H.s.player.pos = [a[0] + 0.5, a[1] + 0.5, a[2] + 0.5 - d]

    def acted(conn):
        fr["st"]["on"] = True
        H.devices.on_message(conn, {"t": "hdev_focus", "pos": a, "slot": 0, "tab": "tamper"})
        H.devices.on_message(conn, {"t": "hdev_act", "pos": a, "a": "halt", "slot": None})
        return fr["st"]["on"] is False
    at(5.0)
    H.devices.on_message("old", {"t": "hdev_open", "pos": a})
    ok0 = acted("old")
    at(8.0)                                                         # (walked off a little: the panel still open, 9 m)
    n0 = len(sent)
    H.devices.on_message("new", {"t": "hdev_open", "pos": a})       # a plain opening from 8 m: too far
    plain = [m for c, m in sent[n0:] if c == "new"]
    ok_plain = not acted("new")
    H.devices.on_message("new", {"t": "hdev_open", "pos": a, "reopen": True})
    re = [m for c, m in sent[n0:] if c == "new" and m.get("t") == "hdev_open"]
    ok_re = acted("new")
    check(ok0 and any(m.get("text") == "Step closer to it." for m in plain) and ok_plain,
          "opening a panel needs 7 m: from 8 m it is refused, and nothing in it is taken")
    check(re and re[-1].get("refresh") and re[-1].get("pv") == 2 and ok_re,
          "a reopen from 8 m is taken (a refresh of what it shows: panel v2) and its verbs offered again")
    at(10.0)
    n1 = len(sent)
    H.devices.on_message("far", {"t": "hdev_open", "pos": a, "reopen": True})
    far = [m for c, m in sent[n1:] if c == "far"]
    check(far == [{"t": "hdev_close", "pos": list(a)}] and not acted("far"),
          "past 9 m a reopen is answered hdev_close (the browser closes it) and nothing is offered (%s)" % far)



# ====================================================================== failing: no working device takes her till she is clear
@guarded
def sec_failing():
    from sentient.hollow import devices as D, holds as HOLDS, cantor as CANTOR
    failing = getattr(D, "failing", lambda H_, who: None)
    print("-- failing: the floor's word on a body - recovery only, the crown walks her to no machine, the berth to a cradle")
    H = fake_h()
    hive = a_hive(H)
    loom = a_device(H, hive, "loom", 1, a=(0, 60, 0))
    a_device(H, hive, "vine", 2, a=(6, 60, 0))
    n = a_woman(H, "f-1", 41)
    n.next_perceive = 1e18
    in_world(H, hive, loom, n)
    n.d["crown"] = {"hive": hive["id"], "by": "a1", "t": H.now() - 100, "grip": 0.85, "task": {"k": "device", "dev": loom["id"]}, "will": 0.0}
    b = n.body
    b.thirst, b.dehyd = 1.0, 0.55
    for _ in range(4):
        H.s.tick_n += 1
        H.s.clock.t += 0.5
        if n.d.get("ahold"):
            H.devices.update_held(n, 0.5, 0.01, H.now())
    task = HOLDS._assign(H, n, {"hive": hive["id"], "by": "a1", "t": H.now(), "grip": 0.85, "task": {"k": "idle"}, "will": 0.0},
                         {"k": "device", "dev": loom["id"]})
    why = H.devices.put(n, loom["id"], by="a1", how="crown")
    fl = (H.s.npcs.index.get(n.id) or {}).get("failing")
    crown = {"hive": hive["id"], "by": "a1", "t": H.now(), "grip": 0.85, "task": {"k": "idle"}, "will": 0.0}
    check(not n.d.get("ahold") and not n.d.get("crown") and failing(H, n) == "water" and (fl or {}).get("v") == "water",
          "no recovery place free: set down beside the loom, the crown off with her, failing (water) - flagged on the index (%s)" % fl)
    check(task.get("k") != "device" and why == "failing" and H.first_station(hive, n) is None
          and not HOLDS._task_ok(H, n, crown, {"k": "device", "dev": loom["id"]}),
          "a crown walks her to no machine (%s), the loom refuses her ('%s'), her first station is no machine" % (task, why))
    cr = a_device(H, hive, "cradle", 3, a=(12, 60, 0))
    check(H.first_station(hive, n) is cr and H.devices.put(n, cr["id"], by="a1") is None,
          "a Hush Cradle takes her (her first station now)")
    b.dehyd, b.thirst = 0.1, 0.2
    check(failing(H, n) is None and "failing" not in n.d and "failing" not in H.s.npcs.index[n.id],
          "back under every clear mark: the flag is gone")
    # out of the world: a berth only stops her clock - the Cantor moves her to a cradle, never to work
    H = fake_h()
    hive = a_hive(H, doctrine="labor")
    berth = a_device(H, hive, "berth", 1, a=(0, 60, 0))
    frame = a_device(H, hive, "frame", 2, a=(6, 60, 0))
    loom = a_device(H, hive, "loom", 3, a=(12, 60, 0))
    dyn = a_device(H, hive, "dynamo", 4, slots=3, a=(18, 60, 0))
    w = a_woman(H, "f-2", 42)
    w.body.dehyd, w.body.thirst = 0.5, 1.0
    w.d["body"] = w.body.to_json()
    out_of_world(H, hive, berth, w)
    sm = H.s.npcs.index[w.id]
    sm["failing"] = {"v": "water", "t": H.now()}
    hive["power"], hive["lumen"] = 0.5, 2                           # (the wheel wants walkers)
    refused = H.devices.put_record(w.id, frame["id"], None, by="a1")
    rested = CANTOR._rested(H, hive)
    for i in range(30):
        CANTOR._stock(H, hive, H.now() + 30.0 * i, random.Random(i))
        CANTOR._staff(H, hive, H.now() + 30.0 * i, random.Random(i))
    where = (H.s.npcs.records[w.id].get("ahold") or {}).get("kind")
    check(refused == "failing" and rested is None and where == "berth" and not any(o.get("id") == w.id for o in hive["orders"]),
          "flagged, in a berth, no cradle: a working device refuses her ('%s'), she is nobody's rested stock, the Cantor leaves "
          "her in the berth (in %s)" % (refused, where))
    cr = a_device(H, hive, "cradle", 5, a=(24, 60, 0))
    for i in range(30):
        CANTOR._stock(H, hive, H.now() + 30.0 * (30 + i), random.Random(100 + i))
        CANTOR._staff(H, hive, H.now() + 30.0 * (30 + i), random.Random(100 + i))
    rec = H.s.npcs.records[w.id]
    check((rec.get("ahold") or {}).get("dev") == cr["id"], "a cradle free: the Cantor moves her there (%s)" % (rec.get("ahold") or {}).get("kind"))
    # the cradle mends her record's body as her body would mend there; once clear, the flag is gone and she is stock again
    t0 = H.now()
    cleared = None
    for i in range(200):
        H.s.clock.t = t0 + 20.0 * (i + 1)
        H.devices.work(hive, 20.0, H.now())
        if not H.s.npcs.index[w.id].get("failing"):
            cleared = H.now() - t0
            break
    body = H.s.npcs.records[w.id].get("body") or {}
    check(cleared is not None and 3.5 * 50 <= cleared <= 7 * 50 and body.get("dehyd", 1) <= 0.15
          and "failing" not in H.s.npcs.records[w.id],
          "out of the world in the cradle her body mends at the body's own pace (dehydration 0.5 -> %.2f in %.1f game hours), "
          "then the flag goes" % (body.get("dehyd", 1), (cleared or 0) / 50.0))
    # the floor asking again: the order given stands while a Keeper brings her
    H = fake_h()
    hive = a_hive(H)
    fr = a_device(H, hive, "frame", 1, a=(0, 60, 0))
    c1 = a_device(H, hive, "cradle", 2, a=(6, 60, 0))
    c2 = a_device(H, hive, "cradle", 3, a=(12, 60, 0))
    n = a_woman(H, "f-3", 43)
    in_world(H, hive, fr, n)
    ok1 = CANTOR.ask(H, hive, fr, n.id)
    o = [x for x in hive["orders"] if x["id"] == n.id]
    first = dict(o[0]) if o else {}
    o[0]["by"], o[0]["bt"] = "k1", round(H.now(), 1)
    for i in range(6):
        H.s.clock.t += 30.0
        random.seed(i)
        CANTOR.ask(H, hive, fr, n.id)
    o2 = [x for x in hive["orders"] if x["id"] == n.id]
    check(ok1 and len(o2) == 1 and o2[0]["to"] == first.get("to") and o2[0].get("by") == "k1" and o2[0]["t"] > first.get("t", 0),
          "asked again every 30 s: the one order stands - the same cradle, the Keeper's claim kept, its time renewed (%s)" % o2)
    o2[0].pop("by", None)
    o2[0].pop("bt", None)
    dest = H.devices.get(o2[0]["to"])[1]
    dest["occ"][0] = "someone"                                      # (its place taken meanwhile, nobody fetching her)
    CANTOR.ask(H, hive, fr, n.id)
    o3 = [x for x in hive["orders"] if x["id"] == n.id]
    check(len(o3) == 1 and o3[0]["to"] != dest["id"], "its place taken and nobody on the way: a new order to a free one (%s)" % o3)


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
    fed_workers(s, H, hive)                 # (first: the fuzz leaves its women loose in the world, and this runs the world)
    floor_fuzz(s, H, hive)


def _woman_at(s, H, pos, rng, tag):
    """A new adult woman of the world, brought into it at pos."""
    from sentient.life.npc import make_npc
    mgr = s.npcs
    nid = mgr.new_id()
    d = make_npc(rng, nid, None, s.hist, sex="f", age=rng.uniform(20, 50))
    d["pos"] = list(pos)
    mgr._register(d)
    mgr._write(d)
    return mgr.activate(nid, at=list(pos))


def _free_device(s, H, hive, kind):
    """One device of the kind, emptied (its people let go out of the world), intact and on."""
    devs = [d for d in H.devices.devices_of(hive, kind) if not d.get("broken") and d.get("on", True)]
    dev = min(devs, key=lambda d: sum(1 for o in d["occ"] if o))
    for slot, nid in H.devices.occupants(dev):
        n = s.npcs.active.get(nid)
        if n is not None:
            H.devices.release(n, "admin")
        else:
            H.devices.release_record(nid, "admin")
    return dev


PROFILES = {
    "normal": {},
    "dehydrated": {"thirst": 1.0, "dehyd": 0.6},
    "starving": {"hunger": 1.0, "starve": 0.6},
    "anaemic": {"loss": 0.45},
    "cold": {"temp": 32.0},
    "exhausted": {"energy": 0.02},
    "sedated": {"sed": 0.9},
    "pale": {"loss": 0.37},                         # (past the soft marks only: eased, the hive asked, and she recovers)
    "parched": {"thirst": 1.0, "dehyd": 0.3},
    "all at once": {"thirst": 1.0, "dehyd": 0.6, "hunger": 1.0, "starve": 0.6, "loss": 0.45, "temp": 32.0, "energy": 0.02,
                    "sed": 0.9},
}


def _profile(b, pr):
    for k in ("thirst", "dehyd", "hunger", "starve", "temp", "energy"):
        if k in pr:
            setattr(b, k, pr[k])
    if "loss" in pr:
        b.blood = b.blood_max * (1.0 - pr["loss"])
    if "sed" in pr:
        b.effects.append(["sedation", pr["sed"], 900.0])


def floor_fuzz(s, H, hive):
    from sentient.hollow import devices as D
    from sentient.hollow import kindspec as KS
    from sentient.core import errors
    from sentient.life.body import PARTS
    print("-- the vital floor: every holding kind, game days, extreme bodies, 40x and 200x")
    t0 = time.time()
    rng = random.Random(4242)
    intimate = [p for p, v in PARTS.items() if v[5]]
    kinds = [kd for kd in sorted(D.KINDS) if D.KINDS[kd].holds and H.devices.devices_of(hive, kd)]
    check(len(kinds) >= 9, "the hive of this world has %d holding kinds to try (%s)" % (len(kinds), kinds))
    deaths, breaches, touched = [], [], []
    eased = {}
    let_out = {}
    # the floor's let-outs counted as they are said (H.log), not read back from H.events: that list keeps only the last
    # manager.EVENTS_MAX happenings, so once it is full a slice from an earlier length is empty (the session clock's own
    # lines - a session long over, set down beside her device - fill it within the first scale's runs)
    said = []
    real_log = H.log

    def log(text, *a, **kw):
        said.append(str(text))
        return real_log(text, *a, **kw)
    H.log = log
    try:
        _floor_runs(s, H, hive, kinds, rng, intimate, deaths, breaches, touched, eased, let_out, said)
    finally:
        H.__dict__.pop("log", None)
    ran, asked = let_out.pop("_ran", 0), let_out.pop("_asked", 0)
    print("     %d held updates over %d runs in %.1f s; let go to recovery: %s; eased: %s"
          % (ran, 2 * len(PROFILES), time.time() - t0, let_out, {k: sorted(v) for k, v in eased.items()}))
    check(not deaths and not any(k[0] == "hollow-death-in-device" for k in errors._notes if isinstance(k, tuple)),
          "no death in a device, ever - every kind, every body, game days at 40x and 200x (%s)" % deaths[:5])
    check(not breaches, "held in a working device, no vital ever past its hard mark: she was let go first (%s)" % breaches[:6])
    check(let_out.get("normal", 0) == 0 and "normal" not in eased,
          "from a normal body the floor never triggers, in any kind (let go %d, eased in %s)" % (let_out.get("normal", 0), sorted(eased.get("normal", ()))))
    check(let_out.get("anaemic", 0) >= 2 and let_out.get("dehydrated", 0) >= 2 and let_out.get("all at once", 0) >= 4,
          "from an extreme body the floor acts: anaemic, dehydrated, all at once let go to recovery (%s)" % let_out)
    check(len(eased.get("pale", ())) >= 4 and {"loom", "dynamo"} <= eased.get("parched", set())
          and let_out.get("pale", 0) == 0 and let_out.get("parched", 0) == 0 and asked >= 4,
          "past a soft mark only: the procedure eased (pale: %s; parched: %s), the hive asked (%d orders), and nobody let go"
          % (sorted(eased.get("pale", ())), sorted(eased.get("parched", ())), asked))
    check(not touched, "no intimate part ever touched - pain or a sensation - in any kind (%s)" % touched[:5])


def _floor_runs(s, H, hive, kinds, rng, intimate, deaths, breaches, touched, eased, let_out, said):
    from sentient.hollow import devices as D
    ran = asked = 0
    for scale, hours in ((40.0, 48.0), (200.0, 72.0)):
        for prof, pr in PROFILES.items():
            ev0 = len(said)
            women = []
            for kd in kinds:
                dev = _free_device(s, H, hive, kd)
                st = dev.get("stand") or dev["a"]
                n = _woman_at(s, H, [st[0] + 0.5, st[1] + 0.01, st[2] + 0.5], rng, prof)
                if n is None:
                    continue
                why = H.devices.put(n, dev["id"], 0, by=hive.get("cantor"), how="intake" if kd == "maw" else "keeper")
                if why is not None:
                    breaches.append((prof, kd, "not put in: %s" % why))
                    continue
                _profile(n.body, pr)
                felt = []
                f0 = n.body.sense
                n.body.sense = lambda part, kind, inten, source=None, data=None, _f=f0, _l=felt: (_l.append(part), _f(part, kind, inten, source, data))
                women.append((kd, n, felt))
            s.clock.scale = scale
            ticks = int(hours * 50.0 / (0.05 * scale))
            for i in range(ticks):
                s.tick_n += 1
                s.clock.t += 0.05 * scale
                now = s.clock.t
                for kd, n, felt in women:
                    ah = n.d.get("ahold")
                    if not ah:
                        continue
                    H.devices.update_held(n, 0.05, 0.05 * scale / 50.0, now)
                    ran += 1
                    if not n.alive:
                        deaths.append((prof, kd, n.body.cause_of_death))
                        continue
                    ah2 = n.d.get("ahold")
                    if ah2 and ah2.get("ease"):
                        eased.setdefault(prof, set()).add(kd)
                    if not ah2:
                        continue
                    k2 = D.KINDS.get(ah2.get("kind"))
                    frozen = k2 is not None and k2.stasis and hive.get("power", 1.0) > 0.05
                    looked = bool((n.ahold_rt or {}).get("first"))      # (her first full update: the framework saw her body)
                    if k2 is not None and not k2.recovery and not frozen and looked:
                        lv, vital = D.vital_level(n.body)
                        if lv >= 2:
                            breaches.append((prof, kd, ah2.get("kind"), vital, round(now)))
                if i % int(max(1, 20.0 / (0.05 * scale))) == 0:
                    H.devices.work(hive, 20.0, now)
            for kd, n, felt in women:
                if any(n.body.parts[p]["pain"] > 0 for p in intimate) or any(p in intimate for p in felt):
                    touched.append((prof, kd))
                if n.d.get("ahold"):
                    H.devices.release(n, "admin")
            let_out[prof] = let_out.get(prof, 0) + len([t for t in said[ev0:] if "was failing" in t])
            mine = {n.id for _, n, _ in women}
            asked += len([o for o in hive.get("orders") or () if o.get("id") in mine and o.get("why") == "failing"])
            hive["orders"] = [o for o in hive.get("orders") or () if o.get("id") not in mine]
            s.clock.scale = 1.0
    let_out["_ran"], let_out["_asked"] = ran, asked


def fed_workers(s, H, hive):
    from sentient.hollow import devices as D
    print("-- fed workers: a long shift at the loom near the player")
    rng = random.Random(77)
    mgr = s.npcs
    loom = _free_device(s, H, hive, "loom")
    st = loom.get("stand") or loom["a"]
    p = s.player
    p.pos = [st[0] + 0.5, st[1] + 0.01, st[2] - 2.5]
    n = _woman_at(s, H, [st[0] + 0.5, st[1] + 0.01, st[2] + 0.5], rng, "w")
    check(n is not None and H.devices.put(n, loom["id"], 0, by=hive.get("cantor")) is None, "a worker at the loom, crowned")
    if n is None or not n.d.get("ahold"):
        return
    n.body.hunger, n.body.thirst = 0.3, 0.44
    s.clock.scale = 30.0
    worst = {"hunger": 0.0, "thirst": 0.0, "dehyd": 0.0, "starve": 0.0}
    eased = False
    held_ticks = 0
    for i in range(1000):                                   # 30 game hours
        s._tick(0.05)
        ah = n.d.get("ahold")
        if ah and ah.get("dev") == loom["id"]:
            held_ticks += 1
            b = n.body
            for k_ in worst:
                worst[k_] = max(worst[k_], getattr(b, k_))
            eased = eased or bool(ah.get("ease"))
        if not n.alive:
            break
    s.clock.scale = 1.0
    ah = n.d.get("ahold") or {}
    rotated = ah.get("dev") != loom["id"]
    print("     %d of 1000 ticks at the loom; worst %s; then %s" % (held_ticks, {k: round(v, 3) for k, v in worst.items()},
                                                                   ah.get("kind") or (n.d.get("taken") or {}).get("stage")))
    check(n.alive and held_ticks > 200 and worst["hunger"] <= D.FED_MAX + 0.05 and worst["thirst"] <= D.FED_MAX + 0.05
          and worst["dehyd"] == 0.0 and worst["starve"] == 0.0 and not eased,
          "fed at her place from the Nutrient Vine all shift: hunger and thirst never past FED_MAX (%.2f / %.2f), no harm, never eased"
          % (worst["hunger"], worst["thirst"]))
    check(not rotated or ah.get("kind") in D.RECOVERY or (n.d.get("taken") or {}).get("stage") in ("loose", "held"),
          "the shift ends with her fed at the loom, or rotated (%s)" % (ah.get("kind") or "out of it"))
    # no gel anywhere in the hive: eased, the hive asked, rotated - never failing
    vines = H.devices.devices_of(hive, "vine")
    for v in vines:
        v["broken"] = True
    if n.d.get("ahold"):
        H.devices.release(n, "admin")
    w = _woman_at(s, H, [st[0] + 0.5, st[1] + 0.01, st[2] + 0.5], rng, "w2")
    loom = _free_device(s, H, hive, "loom")
    check(w is not None and H.devices.put(w, loom["id"], 0, by=hive.get("cantor")) is None, "another worker at a loom; every vine broken")
    if w is None or not w.d.get("ahold"):
        return
    w.body.thirst, w.body.dehyd = 1.0, 0.2
    s.clock.scale = 30.0
    asked = soft = False
    worst = 0.0
    for i in range(1500):
        s._tick(0.05)
        ah = w.d.get("ahold")
        if ah and ah.get("dev") == loom["id"]:
            worst = max(worst, D.vital_level(w.body)[0])
            soft = soft or bool(ah.get("ease"))
            asked = asked or any(o.get("id") == w.id and o.get("why") == "failing" for o in hive.get("orders") or ())
        elif not ah or ah.get("dev") != loom["id"]:
            break
        if not w.alive:
            break
    s.clock.scale = 1.0
    for v in vines:
        v.pop("broken", None)
    ah = w.d.get("ahold") or {}
    print("     unfed: eased %s, the hive asked %s, then %s after %d ticks" % (soft, asked, ah.get("kind") or "let out", i + 1))
    check(w.alive and worst < 2 and soft and asked and ah.get("dev") != loom["id"],
          "with no gel she is eased, the hive asked (an order for a Keeper) and she is rotated before any hard mark (%s)"
          % (ah.get("kind") or "let out"))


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
    sec_verbs()
    sec_parts()
    sec_floor_marks()
    sec_guard()
    sec_acts()
    sec_reopen()
    sec_failing()
    if "--unit" not in sys.argv:
        sec_world(seed)
    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.0fs" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
