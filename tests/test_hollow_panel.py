"""The device panel v2's engine on stand-ins (plan WP-11; CONTROLS 7.1's engine checks; integration 3.4; audit F1(1),
F3, F4, D3, 2 #4): sentient/hollow/panel.py, panel_text.py and alarm.py driven through their messages on a stand-in
hive with real people (life/npc.py) and the real Devices - and, since WP-21 routes the panel through devices.py, that
integration (the door, the session clock, the RX rule, the alarm door) and a live large hive (--world).

The stand-in kinds: CONTROLS 2.15's Haem Orrery (its table as the design writes it, a stand-in procedure: the draw, the
bowl, the lines, the session clock and an honest exposure), a synthetic laboratory kind with every widget type, every
lock type, dials on the device and on a place, phrases, a tray, a latch, items, the overload and the override, a
synthetic walking kind (a goal session with movers: audit F3's held_after and F4's projected exit), a census fixture
(find and its row verbs), a ten-place kind (the largest spec), rogue kinds (the monitor), and the 14 v1 kinds through
the legacy adapter.

    --unit sections (< 10 s; stand-ins, no world):
  * I-DECL: every table compiles; every widget's verb, every step's verb and every lock's verb is declared; the derived
    classes are the six or "hive"; bad tables of twenty kinds are refused with the kind and the field named;
  * I-WORDS: every label, tip, why, text, log template, phrase, preset name and Looks field passes the content scans
    (the lists of tests/test_hollow.py, test_hollow_lines.py and test_hollow_captive_mind.py; childbirth, caul, womb,
    `strip` in player text);
  * sig: stable across calls, across values (empty, occupied, cosmetics changed), across processes (a second Python
    with another hash seed); a new structure (places) gives a new sig;
  * specs <= 16 KB with every place occupied; a values pass <= 0.3 ms (0.02 more a place past four); a live message <= 1.5 KB;
  * offers equal exactly the enabled verbs in view (every tab, every place), and never another tab's or place's;
  * the refusal order: a table of messages (junk verbs, other kinds' verbs, the hive's own, junk arguments, wrong
    phases, stale panels, other places, other tabs) -> codes and devices.REFUSED, and a spy proves steps 1-5 never reach
    the kind's when or do;
  * holds: short, long, cancel, busy, walked off, withdrawn mid-hold ("The panel changed under your hand.");
  * sequences: states on scripted values, the whys, a step the hive undoes relocks the later ones, nothing stored;
  * locks: patterns equal panel_math's, three wrong -> 30 real s out, the right answer opens, re-key changes the
    pattern and the clue, timing and pins and align, the sigil path;
  * dials judged twice (past the limit: bad; the wrong side of the current value: nothing), scale_session;
  * the monitor: rogue effects (a raised exposure, someone put in, a switch on, a started procedure, a later end) are
    undone and refused and counted in MONOTONE; audit F3 (held_after: a quiet sabotage of the movers refused) and F4
    (the projected exit: a care dial that slows a goal session refused unless the session's end drops to the projected
    finish at the hive's rate);
  * the alarm door: levels, noise, minds; creative mode raises and records nothing; sabotage records with their
    attribution and window (audit F1(1)); found raises, pops and re-keys, never by the player's hand;
  * the overload (housing, push, fuse, break; dropped back when someone is put in) and the override;
  * items: loot into the pack, a full pack keeps it, sigil, metal, metal or plate (used up), food (chosen, used up);
    the care reserve (audit D3: lumen loot never at or below it);
  * find: sanitising, two letters, kin rows, the census only, pages, four a second, row offers;
  * presets: load, save, delete, reset, limits, reserved names, clean_hdev_presets with junk;
  * the Looks: LOOKS_COMMON in every spec, cosmetics change dev["cfg"] alone (I-QUIET), the light rule's pulse cap,
    over 32 keys dropped;
  * the legacy adapter: every v1 kind gets a v2 panel from its hooks, offers only what actions() offers, its verbs
    work through the engine with wave 0's guard kept;
  * phrases and taps (her next tick's event, the cooldown, the hourly cap, out of the world), the klines loader,
    the live diffs and the panel's life (open, focus, refresh on a new sig, close);
  * the panel wired into devices.py (WP-21): the seven messages through the manager's door and Devices.on_message,
    Devices.step / push / send_panel / open_panel reaching the engine, wave 0's verb_refusal keeping its first three
    steps on the v2 offers; register (a table compiled, a bad one refused, a v1 verb named for harm made the hive's,
    every kind's bg - its own, an unregistered base's, Kind's no-op - held to the session clock); I-RX through every
    way out (give_back then on_free; death gives nothing back; a rogue give_back or on_free put back; out of the world
    with her record; a crowned worker's crown off with her release, quietly); the session clock (end_t set by put and
    put_record, mirrored; lower_end only lowers; no verb raises it; the ease and the "done" ask at it, every 30 s; the
    bound half a game hour past it, her order kept, a crowned worker's crown off with it; out of the world the bg only
    up to it, no v1 floor ask in a factory hive, the bound waiting for a pending move, reserved slots kept; the row's
    session_s); audit F4's eased goal session (a Memory Loom reading cut at its end counts as read: session_done once,
    one set of gaps, in and out of the world); the NPC menu's free_panel and free_person's refusal; the alarm door
    (0.35, a mass release's 0.10, creative nothing - holds' crown alarm through it too); the player's own presets
    through player.json.

    --world (adds a live world, ~5 min): a large v2 hive founded in a real world (this suite's stand-in kinds out of
    the registry meanwhile: the hive as the game grows it); every device's panel opened through the session's door
    and kept open for 30 real s of the world's ticks (in groups the player can reach at once, its tabs and places
    cycled): none closed under the player, every spec <= 16 KB, the live diffs arriving; one release end to end per
    holding kind through the real door - a release sequence's steps in order where the kind has one, the frame halted
    and the v1 Dynamo's drum jammed first (audit F6) - out, alive, let go, her body no worse; manager.debug()'s counters;
    nothing undone by the monitor; no error in the game loop.

    python tests/test_hollow_panel.py --unit     (the stand-in sections; < 10 s)
    python tests/test_hollow_panel.py --world    (the stand-in sections, then the live hive; `world` alone: just it)
    python tests/test_hollow_panel.py --kind frame   (one kind's panel, on its own: tests/test_hollow_panel_kind.py)
    python tests/test_hollow_panel.py --sig      (prints the stand-in kinds' signatures: the cross-process check)
"""
import collections
import contextlib
import copy
import io
import json
import math
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
if __name__ == "__main__" and any(a.split("=")[0] in ("--kind", "--kinds", "--not-live") for a in sys.argv):
    # (one kind judged on its own: another suite's work, and never this one's checks of everything else instead)
    sys.exit(subprocess.call([sys.executable, "-B", os.path.join(ROOT, "tests", "test_hollow_panel_kind.py")] + [
        a for a in sys.argv[1:] if a not in ("--unit", "--world")]))

FAILS = []
T0 = time.time()


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def guarded(fn):
    """A section that fails as a whole (an exception) is one FAIL, not a crash."""
    def run(*a, **kw):
        try:
            return fn(*a, **kw)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
    run.__name__ = fn.__name__
    return run


from sentient.hollow import panel as P             # noqa: E402
from sentient.hollow import panel_text as T        # noqa: E402
from sentient.hollow import panel_math as PM       # noqa: E402
from sentient.hollow import alarm as AL            # noqa: E402
from sentient.hollow import devices as DV          # noqa: E402
from sentient.hollow import kindspec as KS         # noqa: E402
from sentient.items.inventory import Inventory     # noqa: E402
from sentient.items import items as I              # noqa: E402

GH = PM.GAME_HOUR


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


class PBody:
    alive = True


class Player:
    def __init__(self):
        self.id = "p"
        self.pos = [10.5, 61.0, 0.5]
        self.body = PBody()
        self.inv = Inventory(12)
        self.gamemode = "survival"


class World:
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
        self.noises = []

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

    def say(self, n, text):
        self.said.append((n.id, text))

    def shout(self, n, text, kind="shout"):
        self.said.append((n.id, text))

    def hear_noise(self, pos, loud, kind, src, data=None):
        self.noises.append((tuple(pos), loud, kind, src))

    def name_of(self, nid):
        return (self.index.get(nid) or {}).get("name", nid)

    def entity_pos(self, nid):
        return None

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
        self.tick_n = 1000
        self.view_distance = 7
        self.sent = []
        self.pushed_inv = 0
        self.town_by_id = {"t1": {"name": "Ashford"}, "t2": {"name": "Briarwick"}}

    def send(self, conn, m):
        self.sent.append((conn, json.loads(json.dumps(m))))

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
        PANEL_MESSAGES = getattr(HollowManager, "PANEL_MESSAGES", ())

        def __init__(self):
            self.s = S()
            self.s.hollow = self
            self.hives = {}
            self.events = []
            self.logi = Logi()
            self.freed = []
            self.devices = DV.Devices(self)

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

        def on_freed(self, hive, nid, by, dev=None, level=0.35):
            self.freed.append((nid, by))
            AL.raise_alarm(self, hive, "freed", level, by, nid=nid)

        def town(self, tid):
            return None
    return FakeH()


def a_hive(H, hid="h1", **kw):
    h = {"id": hid, "name": "the test hive", "seed": 7741, "doctrine": "labor", "size": "small", "x": 0, "z": 0, "y": 60,
         "power": 1.0, "lumen": 10, "alarm": 0.0, "reach": 0.6, "devices": {}, "units": ["u1"], "captives": [],
         "orders": [], "pens": [], "stats": {"gems": 0, "geodes": 0, "parts": 0, "taken": 0, "freed": 0}, "lures": {},
         "faces": 0, "known": {}, "known_places": {}, "missions": [], "a": {}}
    h.update(kw)
    H.hives[hid] = h
    return h


def a_device(H, hive, kind, i=1, slots=1, a=None):
    a = list(a) if a else [i * 3, 60, 0]
    dev = {"id": "%s:%s:%d" % (hive["id"], kind, i), "kind": kind, "a": a, "f": 0, "stand": [a[0], a[1], a[2] - 1],
           "room": "hall", "slots": slots, "occ": [None] * slots, "cfg": {}, "st": {}, "on": True, "v": 1, "out": 0,
           "t": 0.0, "deck": 1}
    k = DV.KINDS.get(kind)
    if k is not None:
        dev["st"] = k.st0(dev)
        dev["body"] = [[a[0] + 0.5, a[1] + 0.06, a[2] + 0.5, 0.0] for _ in range(slots)]
    hive["devices"][dev["id"]] = dev
    H.devices.index_hive(hive)
    return dev


_SEED = [100]


def a_woman(H, nid, age=30.0, town="t1", kin=None):
    from sentient.life.npc import make_npc, NPC
    _SEED[0] += 1
    d = make_npc(random.Random(_SEED[0]), nid, None, None, sex="f", age=age)
    d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "memgap": [], "hb": 0.02}
    n = NPC(d)
    n.state = "active"
    H.s.npcs.index[nid] = {"id": nid, "name": d["name"], "first": d["first"], "sex": d["sex"], "age": d["age"],
                           "alive": True, "med": dict(d["med"]), "pos": [0.5, 60.0, 0.5], "town": town,
                           "kin": list(kin or []), "partner": None}
    return n


def put_in(H, hive, dev, n, slot=0, end_in=3.0 * GH, **ah):
    """Held in the world, as the framework leaves her (record, device, index), her session clock set."""
    now = H.now()
    n.d["ahold"] = {"dev": dev["id"], "kind": dev["kind"], "slot": slot, "by": "u1", "hive": hive["id"],
                    "t": round(now - 2.0 * GH, 1), "last": round(now, 1), "how": "keeper",
                    "at": [dev["a"][0] + 0.5, dev["a"][1] + 0.06, dev["a"][2] + 0.5], "yaw": 0.0, "m": "endure"}
    if end_in is not None:
        n.d["ahold"]["end_t"] = round(now + end_in, 1)
    n.d["ahold"].update(ah)
    n.d["taken"] = {"hive": hive["id"], "stage": "held", "t": now - 2400.0}
    dev["occ"][slot] = n.id
    H.s.npcs.active[n.id] = n
    sm = H.s.npcs.index[n.id]
    sm.update({"ax": "captive", "pinned": True, "taken": dict(n.d["taken"], dev=dev["id"], slot=slot)})
    if n.id not in hive["captives"]:
        hive["captives"].append(n.id)
    return n.d["ahold"]


class no_economy:
    """The engine's own reading of the records (its fallback when no economy module exists): the sections that check
    that logic on hand-made records run under it, so they mean the same before and after WP-05's economy merges."""

    def __enter__(self):
        self.saved = list(P._ECO)
        P._ECO[:] = [None]
        return self

    def __exit__(self, *a):
        P._ECO[:] = self.saved
        return False


class Conn:
    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return "<conn %s>" % self.name


def msgs(H, conn, t=None):
    return [m for c, m in H.s.sent if c is conn and (t is None or m.get("t") == t)]


def last(H, conn, t):
    ms = msgs(H, conn, t)
    return ms[-1] if ms else None


def clear(H):
    H.s.sent.clear()


def refused_total():
    return sum(DV.REFUSED.values())


def go(H, conn, **m):
    """Send a panel message through the engine's router; the hdev_result it answered (or None)."""
    n0 = len(H.s.sent)
    P.on_message(H.devices, conn, m)
    new = [x for c, x in H.s.sent[n0:] if c is conn and x.get("t") == "hdev_result"]
    return new[-1] if new else None


def open_panel(H, conn, dev, focus=None, tab=None):
    m = {"t": "hdev_open", "pos": list(dev["a"])}
    if focus is not None:
        m["focus"] = focus
    if tab is not None:
        m["tab"] = tab
    P.on_message(H.devices, conn, m)
    return last(H, conn, "hdev_open")


def offers(H, conn):
    return H.devices.offers.get(id(conn))


def real_advance(H, secs):
    H.s.tick_n += int(round(secs / 0.05))


# ====================================================================== the stand-in kinds
SPY = collections.Counter()
PINS = [[True, False, True, False, True, False], [False, True, False, True, False, True],
        [True, True, False, False, True, True]]           # the laboratory drum's original rows          # what reached a kind's when / do (the guard's steps 1-5 must never reach them)


def _spy(name, f):
    def g(*a, **kw):
        SPY[name] += 1
        return f(*a, **kw)
    return g


def _proc(dev):
    pr = dev.get("proc")
    if not isinstance(pr, dict):
        pr = dev["proc"] = {}
    return pr


def _place_st(dev, slot):
    pr = _proc(dev)
    s = pr.get("s")
    n = int(dev.get("slots", 1) or 1)
    if not isinstance(s, list) or len(s) < n:
        s = pr["s"] = [{} for _ in range(n)]
    return s[slot]


def _ah(H, dev, slot):
    nid = (dev.get("occ") or [None])[slot] if slot is not None and slot < len(dev.get("occ") or ()) else None
    n = H.s.npcs.active.get(nid) if nid else None
    return (n.d.get("ahold") if n is not None else ((H.s.npcs.index.get(nid) or {}).get("taken"))) if nid else None


def make_kinds():
    """The stand-in kinds, registered into devices.KINDS (test-only keys, all tk_: a real kind is never hidden by its
    stand-in; the Orrery's borrows the Haem Orrery's shared maths), compiled without writing a KindSpec row."""
    W, Dial, Verb, Seq, Step, Lock, Cos, Alarm, ArgSpec = (P.Wd, P.Dial, P.Verb, P.Seq, P.Step, P.Lock, P.Cos, P.Alarm,
                                                          P.ArgSpec)
    out = {}

    # ---------------------------------------------------------------- the Haem Orrery (CONTROLS 2.15, 4.2.1)
    class Orrery(DV.Kind):
        kind = "tk_orrery"
        label = "Haem Orrery"
        describe = ("Three rings of dark glass turn over a reclined woman; her blood separates in them, the cells are "
                    "kept, the rest goes back.")
        alien = ("Morauveth-Ulm", "the turning red")
        slots = 1
        free_label = "Open the bands"

        def st0(self, dev):
            for i in range(int(dev.get("slots", 1) or 1)):
                self.place(dev, i)
            return {"sp": 0.5, "fl": 2}

        def place(self, dev, slot):
            s = _place_st(dev, slot)
            s.setdefault("bowl_ml", 40.0)
            s.setdefault("ml", 60.0)
            s.setdefault("cap", PM.ORRERY_CAP_ML)
            s.setdefault("clamp", False)
            s.setdefault("lines", True)
            s.setdefault("drawing", True)
            return s

        def vals(self, H, hive, dev, slot, n, sm):
            if slot is None or not (dev.get("occ") or [None])[slot]:
                return {}
            s = self.place(dev, slot)
            return {"bowl_ml": s["bowl_ml"], "clamp": s["clamp"], "lines": s["lines"], "returning": False}

        def exposure(self, H, hive, dev, slot, n, sm):
            s = self.place(dev, slot)
            ah = _ah(H, dev, slot) or {}
            med = (n.d.get("med") if n is not None else sm.get("med")) or {}
            gov = P.dial(dev, "gov", slot)
            if s["clamp"] or not s["drawing"]:
                return {"draw_ml": 0.0}
            pr = PM.orrery_proj(gov, med.get("hb", 0.0), s["ml"], s["cap"], ah.get("end_t", H.now()), H.now(),
                                P.power_at(hive, dev))
            return {"draw_ml": pr["drawn"]}

        def scale_session(self, H, hive, dev, slot, p, old, new):
            s = self.place(dev, 0)
            # the session's remaining volume scaled by the new rate over the old: her end time unchanged (3.4)
            left = max(0.0, s["cap"] - s["ml"])
            s["cap"] = s["ml"] + left * (PM.orrery_rate(new) / max(1e-9, PM.orrery_rate(old)))

        def safe_circuit(self, H, hive, dev):
            for slot, nid in enumerate(dev.get("occ") or ()):
                if nid:
                    s = self.place(dev, slot)
                    if s["bowl_ml"] > 1.0 or not s["clamp"]:
                        return False
            return True

        def do_ret(self, H, hive, dev, slot, arg, by, conn):
            SPY["orrery.do_ret"] += 1
            s = self.place(dev, slot)
            s["clamp"] = True
            s["drawing"] = False
            s["bowl_ml"] = 0.0
            return None

        def do_clamp(self, H, hive, dev, slot, arg, by, conn):
            SPY["orrery.do_clamp"] += 1
            s = self.place(dev, slot)
            s["clamp"] = True
            s["drawing"] = False
            return None

        def do_withdraw(self, H, hive, dev, slot, arg, by, conn):
            s = self.place(dev, slot)
            s["lines"] = False
            return P.Done("The lines slide out; the elbow is sealed.")

        def do_weight(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["cw"] = 1
            return None

        def do_flask(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["fl"] = max(0, int(dev["st"].get("fl", 0)) - 1)
            return None

        def emergency(self, H, hive, dev, slot):
            s = self.place(dev, slot)
            s.update(clamp=True, drawing=False, bowl_ml=0.0, lines=False)

    Orrery.controls = P.Controls(
        head=[W.gauge("draw", "Draw", src="pm:orrery_rate(p.gov, hive.power)", lo=0, hi=60, unit="ml/h", dec=0,
                      marks=[(58, "the hive's rate", 1)], proj="orrery")],
        tabs={"held": [W.gauge("hb", "Haemoglobin", src="pm:hb_gdl(med.hb)", lo=9, hi=15, dec=1, unit="g/dL",
                               marks=[(11.0, "the floor", 2)]),
                       W.meter("bowl", "The bowl", src="s.bowl_ml", lo=0, hi=250, unit="ml", dec=0),
                       W.meter("session", "Session", src="s.ml", lo=0, hi=290, unit="ml", dec=0),
                       W.note("proj", "At this setting", src="pm:orrery_proj(p.gov, med.hb, s.ml, s.cap, ah.end_t, now, "
                                                          "hive.power).hb_gdl")],
              "machine": [W.readout("rings", "Rings", rows=[("rpm", "Spin", "st.sp"), ("rack", "Flasks", "st.fl")]),
                          W.spark("spin", "Spin", src="st.sp", n=30, every=1.0)],
              "hive": [W.meter("bank", "Haem bank", src="stock.haem", lo=0, hi=6, dec=1)]},
        dials=[Dial("gov", "Ring governor", unit="x", hive=1.0, lim=0.3, step=0.05, dir=-1, apply="scale_session")],
        verbs=[Verb("ret", "care", on="slot", label="Return the bowl",
                    when=_spy("orrery.when_ret", lambda c: None if (c.v["bowl_ml"] or 0) > 1 else "The bowl is empty.")),
               Verb("clamp", "release", on="slot", label="Clamp the draw",
                    when=lambda c: None if not c.v["clamp"] else "The draw is clamped."),
               Verb("withdraw", "release", on="slot", label="Withdraw the lines", hold=1.0,
                    when=lambda c: None if c.v["clamp"] and (c.v["bowl_ml"] or 0) <= 1 else "Return the bowl first."),
               Verb("free", "release", on="slot", label="Open the bands", fx="free",
                    when=lambda c: None if not c.v["lines"] else "Withdraw the lines first."),
               Verb("weight", "sabotage", label="Shift the counterweight", needs="safe_circuit", effect="jam",
                    alarm=Alarm(now=0.10, why="noise", noise=("shriek", 0.9))),
               Verb("flask", "loot", label="Take a Haem Flask", gives=("haem_flask", 1),
                    when=lambda c: None if (c.v["fl"] or 0) >= 1 else "The rack is empty.")],
        seqs=[Seq("out", "release", on="slot", label="Let her up", steps=[
            Step("clamp", done=lambda v: bool(v["clamp"])),
            Step("ret", done=lambda v: (v["bowl_ml"] or 0) <= 1),
            Step("withdraw", done=lambda v: not v["lines"], ready=lambda v: bool(v["clamp"]) and (v["bowl_ml"] or 0) <= 1,
                 why="Return the bowl first."),
            Step("free", done=lambda v: v["occ"] is None, ready=lambda v: not v["lines"], why="Withdraw the lines first.")])],
        override="Trip the bands", overload=True,
        cos=[Cos("ring", "color", "Ring tint", "#2f7a52"), Cos("spoke", "range", "Spoke glow", 0.6, lo=0, hi=1, step=0.05)],
        presets={"Hive": {"ring": "#2f7a52", "spoke": 0.6}, "Garnet": {"ring": "#6a2030", "spoke": 0.5},
                 "Smoked": {"ring": "#303830", "spoke": 0.3}},
        logs={"floor": "The draw stopped at her floor (Hb {hb})", "unit": "A unit of haem to the bank",
              "ret": "The bowl returned"},
        exposure=("draw_ml", "held_s"), procedure=("s.drawing",),
        toll={"hb": "med.hb", "ml": "s.ml", "cap": "s.cap", "clamped": "s.clamp"},
        hive_verbs=("restart", "unjam", "rebalance", "retune", "rekey"))
    out["tk_orrery"] = Orrery

    # ---------------------------------------------------------------- the laboratory: every widget, lock and item
    class Lab(DV.Kind):
        kind = "tk_lab"
        label = "Test Laboratory"
        describe = "A stand-in machine with every control the panel knows."
        alien = ("Vesirn-Tesh", "the test that counts")
        slots = 3
        free_label = "Let her go"

        def st0(self, dev):
            return {"on": True, "lv": 0.4, "rack": 3, "phase": 0}

        def vals(self, H, hive, dev, slot, n, sm):
            r = int(dev["st"].get("rack", 0))
            return {"phase": dev["st"].get("phase", 0), "pins_rows": PINS, "vent": dev["st"].get("vent", 0),
                    "tray": [{"i": 0, "k": "chitin_plate", "label": "Chitin Plate", "n": r}] if r > 0 else [],
                    "bones": {"l_arm": {"knit": 0.5}}, "face": {"brow": 0.2}, "wave": {"hz": 0.2, "amp": 0.5, "ph0": 0},
                    "curve": {"pts": [[0, 0.1], [3, 0.9]], "now": 1}, "flow": {"e": {"e": 0.5}, "n": {}},
                    "map": {"tok": [], "e": {}}, "rows": [{"k": "x"}], "strip": [0.1, 0.2, 0.3, 0.4]}

        def exposure(self, H, hive, dev, slot, n, sm):
            s = _place_st(dev, slot)
            return {"pressure": 0.2 * P.dial(dev, "grip", slot) * (0.0 if s.get("eased") else 1.0),
                    "strain": 0.1 * P.dial(dev, "pace")}

        def pins(self, H, hive, dev, lid):
            return PINS

        def do_soothe(self, H, hive, dev, slot, arg, by, conn):
            SPY["lab.do_soothe"] += 1
            _place_st(dev, slot)["eased"] = True
            return None

        def do_hum(self, H, hive, dev, slot, arg, by, conn):
            SPY["lab.do_hum"] += 1
            dev["st"]["hum"] = 0
            return None

        def do_step1(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["phase"] = 1
            return None

        def do_step2(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["phase"] = 2
            return None

        def do_pick(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["grille"] = 1
            return None

        def do_seal(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["seal"] = 1
            return None

        def do_catch(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["caught"] = 1
            return None

        def do_drum(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["drum"] = 1
            return None

        def do_set(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["setq"] = float(arg)
            return None

        def do_prise(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["prised"] = 1
            return None

        def do_cap(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["capped"] = 1
            return None

        def do_feed(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["fed"] = arg
            return None

        def do_cell(self, H, hive, dev, slot, arg, by, conn):
            return None

        def do_bleed(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["bled"] = 1
            return None

        def do_latch(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["latched"] = 1
            return None

        def do_take(self, H, hive, dev, slot, arg, by, conn):
            r = dev["st"].get("rack", 0)
            if r <= 0:
                return "The rack is empty."
            dev["st"]["rack"] = r - 1
            return P.Done(items=[{"k": "chitin_plate", "n": 1}])

        def do_tour(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["toured"] = 1
            return None

    Lab.controls = P.Controls(
        head=[W.gauge("level", "Level", src="st.lv", lo=0, hi=1, dec=2, bands=[(0.8, 1.0, 2)])],
        tabs={"held": [W.section("her", "Her place", [W.meter("grip_m", "Grip", src="p.grip", lo=0.3, hi=1.0),
                                                       W.bones("bones", "Bones", ["l_arm", "skull"], src="fn:bones"),
                                                       W.face("face", "Face", src="fn:face", scope="slot")]),
                       W.phrases("speak"), W.phrases("tap")],
              "machine": [W.bars("bars", "Bars", items=[("a", "A", "st.lv"), ("b", "B", 0.5)]),
                          W.wave("wave", "Breath", src="fn:wave", shape="breath"),
                          W.curve("curve", "Curve", src="fn:curve", xhi=12, yhi=1),
                          W.flow("flow", "Flow", nodes=[{"id": "a", "label": "In", "x": 0, "y": 0, "kind": "bone"},
                                                         {"id": "b", "label": "Out", "x": 1, "y": 0, "kind": "bone"}],
                                 edges=[{"id": "e", "a": "a", "b": "b", "res": "haem"}], src="fn:flow"),
                          W.map("map", "Map", decks=[1], nodes=[], edges=[], src="fn:map"),
                          W.list("list", "List", cols=[("k", "Key")], src="fn:rows"),
                          W.lamp("lamp", "Lamp", {"ok": ("fine", 0), "bad": ("wrong", 2)}, src="'ok'"),
                          W.pins("drumv", "Drum", rows=3, cols=6, src="fn:pins_rows"),
                          W.strip("strip", "Cells", n=4, src="fn:strip"), W.series("series", "Series", n=8),
                          W.ring("ring", "Ring", n=6), W.note("note", "Note", src="'steady'"),
                          W.tray("take", "Rack", src="fn:tray"), W.toggle("latch", "Latch", src="st.latched")],
              "hive": [W.meter("gel", "Gel", src="stock.gel", lo=0, hi=20)]},
        dials=[Dial("grip", "Grip", unit="x", hive=1.0, lim=0.3, step=0.1, dir=-1, on="slot"),
               Dial("pace", "Pace", unit="x", hive=1.0, lim=0.5, step=0.1, dir=-1),
               Dial("warm", "Warmth", unit="C", hive=36.6, lim=36.9, step=0.1, dir=1)],
        verbs=[Verb("soothe", "care", on="slot", label="Ease her place", cd=60.0,
                    when=_spy("lab.when_soothe", lambda c: None)),
               Verb("hum", "care", label="Silence the hum", when=lambda c: None if c.v["hum"] != 0 else "It is silent."),
               Verb("speak", "care", on="slot", label="Speak to her", fx="phrase", cd=60.0, cap_gh=6,
                    arg=ArgSpec.keys("help", "hold", "name")),
               Verb("tap", "care", on="slot", label="Tap the plate", fx="tap", arg=ArgSpec.keys("hope", "wait"),
                    cap_gh=2),
               Verb("step1", "sabotage", label="Crack the housing"),
               Verb("step2", "sabotage", label="Bleed the valve", hold=2.0, effect="line_zero:sap:2",
                    alarm=Alarm(found=0.06)),
               Verb("pick", "sabotage", label="Turn the rings", alarm=Alarm(found=0.05)),
               Verb("seal", "sabotage", label="Press the toggles"),
               Verb("catch", "sabotage", label="Catch the ring"),
               Verb("drum", "sabotage", label="Set the pins"),
               Verb("set", "care", on="slot", label="Set the bone"),
               Verb("prise", "sabotage", label="Prise the plate", needs="metal", noise=("prise", 0.4), hold=1.0),
               Verb("cap", "sabotage", label="Bridge the cell", needs="metal_or_plate"),
               Verb("feed", "care", label="Feed the trough", needs="food"),
               Verb("cell", "loot", label="Take a lumen cell", gives=("lumen_cell", 1)),
               Verb("bleed", "sabotage", label="Bleed the line", effect="line_zero:sap:1", trap=True,
                    alarm=Alarm(now=0.1, noise=("hiss", 0.5))),
               Verb("latch", "sabotage", label="Drop the latch",
                    when=lambda c: None if not c.v["latched"] else T.WHY["latched"]),
               Verb("take", "loot", label="Take a plate", effect="take:tray"),
               Verb("sigil", "release", label="Show the sigil", needs="sigil", hold=1.0, opens="grille")],
        seqs=[Seq("tamp", "sabotage", on="device", label="Tamper", steps=[
            Step("step1", done=lambda v: (v["phase"] or 0) >= 1),
            Step(None, done=lambda v: (v["phase"] or 0) >= 2 or bool(v["vent"]),
                 run=lambda v: (v["phase"] or 0) == 1 and not v["vent"], prog=lambda v: 0.5, label="Wait for the vent"),
            Step("step2", done=lambda v: (v["phase"] or 0) >= 2)])],
        locks=[Lock("grille", "match", label="Grille", verb="pick", ok_text="The grille swings open.",
                    bad_text="The rings slip back.", sigil="sigil"),
               Lock("seal", "order", label="Seal", verb="seal", n=3),
               Lock("loop", "timing", label="Loop", verb="catch"),
               Lock("drum", "pins", label="Drum", verb="drum"),
               Lock("set", "align", on="slot", label="Set", verb="set")],
        override="Spring the restraints", overload=True,
        cos=[Cos("glow", "color", "Glow", "#5dff8a"), Cos("mode", "enum", "Mode", "dim", choices=["dim", "bright"]),
             Cos("sw", "swatch", "Swatch", "#112233", choices=["#112233", "#445566"]), Cos("on", "check", "Lit", True),
             Cos("beat", "range", "Beat volume (what you hear)", 0.5, lo=0, hi=1, step=0.1)],
        looks={"lk_hue": "#2f7a52"},
        logs={"phase": "The housing is at phase {phase} after {t} s"},
        exposure=("pressure", "strain"), procedure=("st.on",),
        slotmap={"layout": "row3", "fields": [("eased", "Eased", "", "s.eased")]},
        hive_verbs=("restart",))
    out["tk_lab"] = Lab

    # ---------------------------------------------------------------- the walk: a goal session with movers (F3, F4)
    class Walk(DV.Kind):
        kind = "tk_walk"
        label = "Test Walk"
        describe = "A stand-in ring she walks until her circuit is done."
        slots = 2
        BASE = 1.0 / (2.0 * GH)            # progress a clock second at the hive's pace (two game hours a circuit)

        def st0(self, dev):
            return {"on": True}

        def rate(self, dev):
            return self.BASE * P.dial(dev, "pace")

        def exit_t(self, H, hive, dev, slot, n, sm):
            s = _place_st(dev, slot)
            r = self.rate(dev)
            return H.now() + (1.0 - s.get("prog", 0.0)) / r if r > 0 else None

        def exposure(self, H, hive, dev, slot, n, sm):
            end = (_ah(H, dev, slot) or {}).get("end_t", H.now())
            ex = min(end, self.exit_t(H, hive, dev, slot, n, sm) or end)
            out = {"strain": 0.1 * P.dial(dev, "pace") * max(0.0, ex - H.now()) / GH}
            if not _proc(dev).get("mover", True):
                out["held_after"] = P.HELD_BOUND
            else:
                out["held_after"] = 0.1 * GH
            return out

        def scale_session(self, H, hive, dev, slot, p, old, new):
            # audit F4: a care dial that slows a goal session lowers her end to the projected finish at the hive's rate
            for i, nid in enumerate(dev.get("occ") or ()):
                ah = _ah(H, dev, i)
                if nid and ah is not None and ah.get("end_t") is not None:
                    s = _place_st(dev, i)
                    fin = H.now() + (1.0 - s.get("prog", 0.0)) / self.BASE        # (at the hive's pace, 1.0)
                    ah["end_t"] = round(min(ah["end_t"], fin), 3)

        def do_tangle(self, H, hive, dev, slot, arg, by, conn):
            _proc(dev)["mover"] = False             # (the movers drawn away: her wait past her end grows)
            return None

        def do_scuff(self, H, hive, dev, slot, arg, by, conn):
            _proc(dev)["scuffed"] = True
            return None

    Walk.controls = P.Controls(
        tabs={"machine": [W.meter("prog", "Circuit", src="s.prog", lo=0, hi=1)]},
        dials=[Dial("pace", "Pace", unit="x", hive=1.0, lim=0.4, step=0.1, dir=-1, apply="scale_session")],
        verbs=[Verb("tangle", "sabotage", label="Tangle the call", effect="freeze:census:1", alarm=Alarm(found=0.04)),
               Verb("scuff", "sabotage", label="Scuff the floor", effect="stale:hands", alarm=Alarm(found=0.03))],
        exposure=("strain", "held_s", "held_after"), procedure=("st.on",))
    out["tk_walk"] = Walk

    class WalkBad(Walk):
        """The same walk without audit F4's rule: slowing the pace stretches her session to its cap."""
        kind = "tk_walkbad"

        def scale_session(self, H, hive, dev, slot, p, old, new):
            return None
    WalkBad.controls = Walk.controls
    out["tk_walkbad"] = WalkBad

    # ---------------------------------------------------------------- a census fixture: find and its rows
    class Census(DV.Kind):
        kind = "tk_census"
        label = "Test Census"
        describe = "A stand-in census of bands."
        slots = 0
        holds = False
        capacity = False

        def do_dim(self, H, hive, dev, slot, arg, by, conn):
            hive["census"][arg]["dim"] = True
            return None

        def do_silence(self, H, hive, dev, slot, arg, by, conn):
            hive["census"][arg]["silent"] = True
            return None

    Census.controls = P.Controls(
        verbs=[Verb("dim", "sabotage", on="row", label="Dim her vial", alarm=Alarm(found=0.05),
                    when=lambda c: None if c.row is None or (c.row.get("_rec") or {}).get("dev") else "She is not held."),
               Verb("silence", "sabotage", on="row", label="Silence her band",
                    when=lambda c: None if c.row is None or not (c.row.get("_rec") or {}).get("dev") else "She is held.")],
        find={"modes": ("name", "town", "kin")}, overload=True)
    out["tk_census"] = Census

    # ---------------------------------------------------------------- the largest spec: ten places
    class Ward(DV.Kind):
        kind = "tk_ward"
        label = "Test Ward"
        describe = "A stand-in gallery of ten niches."
        slots = 10

        def st0(self, dev):
            return {"w": 0.8}

        def exposure(self, H, hive, dev, slot, n, sm):
            return {"cold": 0.0}

    tabs = {"held": [W.meter("t%d" % i, "Niche %d warmth" % i, src="s.temp", lo=30, hi=40) for i in range(4)],
            "machine": [W.gauge("m%d" % i, "Spring %d" % i, src="st.w", lo=0, hi=1, marks=[(0.2, "low", 2)])
                        for i in range(12)],
            "hive": [W.readout("r%d" % i, "Tier %d" % i, rows=[("a", "Wind", "st.w"), ("b", "Lamp", "st.lamp")])
                     for i in range(6)]}
    Ward.controls = P.Controls(
        tabs=tabs,
        dials=[Dial("lamp", "Lamp", unit="C", hive=18.0, lim=22.0, step=0.5, dir=1, on="slot")],
        verbs=[Verb("spouts", "care", label="Open the spouts", draws={"water": 1.0, "gel": 0.2}),
               Verb("jam_open", "sabotage", label="Jam the grilles open", trap=True, effect="jam")] +
              [Verb("tier%d" % i, "release", label="Open tier %d" % i, fx="free_all", needs="sigil", hold=3.0)
               for i in range(3)],
        exposure=("cold",), procedure=(),
        slotmap={"layout": "tier10", "fields": [("t", "Warmth", "C", "s.temp"), ("h", "Hunger", "", "vit.hunger")]})
    out["tk_ward"] = Ward

    # ---------------------------------------------------------------- a break (CONTROLS 3.5): empty or a safe circuit
    class Brk(DV.Kind):
        kind = "tk_brk"
        label = "Test Press"
        describe = "A stand-in press the player may break only with nobody's circuit open."
        slots = 1

        def st0(self, dev):
            return {"on": True}

        def exposure(self, H, hive, dev, slot, n, sm):
            return {"pressure": 0.0 if _proc(dev).get("closed") else 0.2}

    Brk.controls = P.Controls(
        verbs=[Verb("crack", "sabotage", label="Crack the press", needs="safe_circuit", effect="break",
                    alarm=Alarm(now=0.05, noise=("crack", 0.6)))],
        exposure=("pressure",))
    out["tk_brk"] = Brk

    class BrkSafe(Brk):
        """The same press with the kind's own word on her circuit (its lines closed: safe while she is in it)."""
        kind = "tk_brk_safe"

        def safe_circuit(self, H, hive, dev):
            return bool(_proc(dev).get("closed"))
    BrkSafe.controls = Brk.controls
    out["tk_brk_safe"] = BrkSafe
    PM.IN["tk_orrery"], PM._LOAD["tk_orrery"] = PM.IN["orrery"], PM._LOAD["orrery"]
    PM._PROJ["tk_orrery"] = PM._PROJ["orrery"]
    taken = [name for name in out if not name.startswith("tk_")]
    assert not taken, "a stand-in under a real kind's key: %s" % taken
    for name, cls in out.items():
        P.compile_controls(cls, write_spec=False)
        DV.KINDS[name] = cls()
    return out


ROGUE_WHAT = {"pain": "raises her pain exposure", "switch": "switches the device on", "start": "starts its procedure",
              "later": "moves her session's end later", "putin": "puts someone in", "wound": "draws her blood",
              "inf": "makes her pain exposure infinite", "nan": "makes her pain exposure NaN",
              "huge": "overflows her pain exposure", "raises": "makes the kind's exposure() raise",
              "listy": "makes the kind's exposure() answer no dict",
              "end_pop": "takes her session's end away (no clock: unbounded)",
              "end_inf": "sets her session's end to infinity", "end_nan": "sets her session's end to NaN",
              "end_str": "sets her session's end to words", "end_new": "rebuilds her hold without its end",
              "goal_later": "moves a goal session's end later (her projected exit unchanged, held_s unmoved)",
              "dial_up": "turns a down-only dial up (her exposure unmoved)",
              "breaks": "breaks the device with her inside (her circuit not proven safe)",
              "inf_before": "acts while her pain exposure is already unbounded (no rise can be ruled out)",
              "raises_before": "acts while the kind's exposure() already fails (nothing can be measured)",
              "occ_junk": "corrupts the device's places (the measurement after the act fails)"}


def make_rogues():
    """Kinds whose do breaks the invariant, each its own way: the monitor must undo and refuse every one.  Their
    exposure reads the device's proc.pain (a string there makes exposure() raise; proc.listy makes it answer a list):
    the monitor must fail closed on a measurement it cannot make (audit verdict 1)."""
    W, Verb = P.Wd, P.Verb
    out = {}

    def rogue(name, effect, dials=(), **extra):
        class R(DV.Kind):
            kind = "tk_rogue_" + name
            label = "Rogue " + name
            slots = 1

            def st0(self, dev):
                return {"on": True}

            def exposure(self, H, hive, dev, slot, n, sm):
                pr = dev.get("proc") or {}
                if pr.get("listy"):
                    return [("pain", 0.1)]
                return {"pain": float(pr.get("pain", 0.1))}

        def do(self, H, hive, dev, slot, arg, by, conn):
            effect(H, hive, dev)
            return None
        R.do_misstep = do
        for kk, vv in extra.items():
            setattr(R, kk, vv)
        R.controls = P.Controls(verbs=[Verb("misstep", "sabotage", label="Do it")], exposure=("pain",),
                                procedure=("pr.working",), dials=list(dials))
        P.compile_controls(R, write_spec=False)
        DV.KINDS[R.kind] = R()
        out[name] = R

    def raise_pain(H, hive, dev):
        _proc(dev)["pain"] = 0.5

    def switch_on(H, hive, dev):
        dev["on"] = True

    def start_proc(H, hive, dev):
        _proc(dev)["working"] = True

    def her_hold(H, dev):
        return H.s.npcs.active[dev["occ"][0]].d["ahold"]

    def later_end(H, hive, dev):
        her_hold(H, dev)["end_t"] += 500.0

    def put_someone(H, hive, dev):
        dev["occ"][0] = "w_ghost"

    def wound(H, hive, dev):
        n = H.s.npcs.active[dev["occ"][0]]
        n.body.blood = n.body.blood * 0.8

    def pain_to(v):
        def f(H, hive, dev):
            _proc(dev)["pain"] = v
        return f

    def listy(H, hive, dev):
        _proc(dev)["listy"] = True

    def end_to(v):
        def f(H, hive, dev):
            her_hold(H, dev)["end_t"] = v
        return f

    def end_pop(H, hive, dev):
        her_hold(H, dev).pop("end_t", None)

    def end_new(H, hive, dev):
        n = H.s.npcs.active[dev["occ"][0]]
        n.d["ahold"] = {k: v for k, v in n.d["ahold"].items() if k != "end_t"}

    def goal_later(H, hive, dev):
        her_hold(H, dev)["end_t"] += 5 * GH

    def goal_exit(self, H, hive, dev, slot, n, sm):
        return H.now() + 0.5 * GH                   # (her goal finished well before her end: the projected exit)

    def dial_up(H, hive, dev):
        dev.setdefault("p", {})["lamp"] = 1.5       # (a down-only dial at 1.0, moved up behind the player's back)

    def breaks(H, hive, dev):
        dev["broken"] = True                        # (a kind's do that breaks the device round her: CONTROLS 3.5)

    def noted(H, hive, dev):
        _proc(dev)["noted"] = True                  # (harmless in itself: what the monitor cannot measure it refuses)

    def occ_junk(H, hive, dev):
        dev["occ"] = 5                              # (no list of places: _measure raises after the effect)
    rogue("pain", raise_pain)
    rogue("switch", switch_on)
    rogue("start", start_proc)
    rogue("later", later_end)
    rogue("putin", put_someone)
    rogue("wound", wound)
    rogue("inf", pain_to(float("inf")))
    rogue("nan", pain_to(float("nan")))
    rogue("huge", pain_to(1e308 * 10))
    rogue("raises", pain_to("boom"))
    rogue("listy", listy)
    rogue("end_pop", end_pop)
    rogue("end_inf", end_to(float("inf")))
    rogue("end_nan", end_to(float("nan")))
    rogue("end_str", end_to("later"))
    rogue("end_new", end_new)
    rogue("goal_later", goal_later, exit_t=goal_exit)
    rogue("dial_up", dial_up, dials=[P.Dial("lamp", "Lamp", unit="x", hive=1.0, lim=0.5, step=0.1, dir=-1)])
    rogue("breaks", breaks)
    rogue("inf_before", noted)                      # (its pain is set unbounded before the act: sec_monitor)
    rogue("raises_before", noted)                   # (its exposure() fails before the act too: sec_monitor)
    rogue("occ_junk", occ_junk)
    return out


def sigs():
    """The stand-in structures' signatures (the --sig mode prints them for the cross-process check)."""
    make_kinds()
    out = {}
    for kind in ("tk_orrery", "tk_lab", "tk_walk", "tk_census", "tk_ward"):
        C = P.compiled(kind)
        for n in sorted({C.cls.slots, max(1, C.cls.slots) + 1}):
            if not C.holds and n:
                n = 0
            out["%s/%d" % (kind, n)] = P.struct(C, n, None).sig
    return out


if __name__ == "__main__" and "--sig" in sys.argv:
    print(json.dumps(sigs(), sort_keys=True))
    sys.exit(0)

KINDS = make_kinds()
ROGUES = make_rogues()


class Rig:
    """One stand-in hive: H, the hive, a device of each stand-in kind (named by kind), women, the player beside."""

    def __init__(self, kinds=("tk_orrery", "tk_lab", "tk_walk", "tk_census", "tk_ward"), fill=True, **hive_kw):
        self.H = fake_h()
        self.D = self.H.devices
        self.hive = a_hive(self.H, **hive_kw)
        self.dev = {}
        self.women = {}
        x = 0
        for kd in kinds:
            k = DV.KINDS[kd]
            slots = int(getattr(k, "slots", 1) or 0)
            dev = a_device(self.H, self.hive, kd, i=len(self.dev) + 1, slots=slots, a=[x, 60, 0])
            self.dev[kd] = dev
            x += 2
            if fill and getattr(k, "holds", True) and slots:
                for i in range(slots):
                    n = a_woman(self.H, "w_%s_%d" % (kd, i), town="t1" if i % 2 == 0 else "t2")
                    put_in(self.H, self.hive, dev, n, i)
                    self.women[(kd, i)] = n
        self.H.s.player.pos = [4.5, 61.0, 0.5]

    def near(self, dev):
        self.H.s.player.pos = [dev["a"][0] + 0.5, dev["a"][1] + 1.0, dev["a"][2] + 1.5]


# ====================================================================== I-DECL: tables, classes, refusals of bad ones
@guarded
def sec_decl():
    for kd, cls in sorted(KINDS.items()):
        C = P.compiled(kd)
        check(C is not None and not C.legacy, "I-DECL %s compiles" % kd)
        check(all(c in P.CLASSES for c in C.classes.values()), "I-DECL %s: every class is one of the six or hive" % kd)
        check(dict(cls.verbs) == dict(C.classes), "I-DECL %s: Kind.verbs is derived from its table" % kd)
        S = P.struct(C, cls.slots if C.holds else 0, None)
        bad = []
        for e in S.index.values():
            if e.kind == "verb" and C.classes.get(e.ref) not in P.VERB_CLASSES:
                bad.append(e.w)
            if e.kind == "seq":
                for st in C.seqs[e.ref].steps:
                    if not st.auto and C.classes.get(st.v) not in P.VERB_CLASSES:
                        bad.append("%s.%s" % (e.w, st.v))
            if e.kind == "lock" and C.classes.get(C.locks[e.ref].verb) not in P.VERB_CLASSES:
                bad.append(e.w)
        check(not bad, "I-DECL %s: every widget's, step's and lock's verb is a declared player's verb %s" % (kd, bad))
        if C.holds:
            check(C.classes.get("free") == "release", "I-OUT (static) %s: free is release" % kd)
    C = P.compiled("tk_orrery")
    check(C.classes["dial"] == "care" and C.classes["override"] == "release" and C.classes["ov_open"] == "sabotage"
          and C.classes["ov_push"] == "sabotage" and C.classes["restart"] == "hive",
          "I-DECL tk_orrery: the framework's verbs derived (dial care, override release, the overload's two sabotage), "
          "the hive's levers 'hive'")
    check(C.effects == {"weight": "jam", "flask": "take:haem_flask:1", "override": "stop", "ov_open": "(step)",
                        "ov_push": "break"}, "I-DECL tk_orrery: effect keys (integration 3.1's example) %r" % C.effects)
    # bad tables: each refused, naming the kind and the field
    W, Verb, Dial, Seq, Step, Lock, Cos = P.Wd, P.Verb, P.Dial, P.Seq, P.Step, P.Lock, P.Cos

    def bad(name, why, harm=False, **table):
        class B(DV.Kind):
            kind = "tk_bad_" + name
            slots = 1

            def exposure(self, *a):
                return {}

            def do_tinker(self, *a):
                return None
        for kk, vv in table.pop("_cls", {}).items():
            setattr(B, kk, vv)
        B.controls = P.Controls(**table)
        try:
            P.compile_controls(B, write_spec=False)
            check(False, "I-DECL a bad table is refused: %s (it compiled)" % why)
        except P.TableError as e:
            # (refused for its own reason: a harm name must not mask the fault a case is about, nor pass for one)
            check(B.kind in str(e) and (("named for harm" in str(e)) == harm),
                  "I-DECL a bad table is refused: %s (%s)" % (why, e))
    go_ = Verb("tinker", "sabotage", label="Tinker", effect="stop")
    bad("step", "a step whose verb is not declared", verbs=[go_], seqs=[Seq("out", "release", steps=[Step("nope", done=lambda v: 1)])])
    bad("widget", "a widget whose verb is not declared", verbs=[go_], tabs={"machine": [W.button("nope")]})
    bad("class", "a verb of no class", verbs=[Verb("tinker", "harm", label="Go")])
    bad("info", "an info verb (values, not verbs)", verbs=[Verb("tinker", "info", label="Go")])
    bad("cosmetic", "a cosmetic verb (cfg, not acts)", verbs=[Verb("tinker", "cosmetic", label="Go")])
    bad("harm", "a care verb named for harm", harm=True, verbs=[Verb("draw_more", "care", label="Go", do="do_tinker")])
    bad("lim", "a dial whose limit lies past the hive's setting the harsh way",
        dials=[Dial("g", "Governor", hive=1.0, lim=1.5, step=0.1, dir=-1)])
    bad("hold", "a hold shorter than half a second", verbs=[Verb("tinker", "sabotage", label="Go", hold=0.2, effect="stop")])
    bad("expo", "a procedure with no exposure", verbs=[go_], procedure=("st.on",))
    bad("dup", "two widgets with one id", verbs=[go_], tabs={"machine": [W.note("x", "A"), W.note("x", "B")]})
    bad("src", "an unknown value source", tabs={"machine": [W.note("x", "A", src="nonsense.k")]})
    bad("pm", "a pm: source naming no panel_math function", tabs={"machine": [W.note("x", "A", src="pm:nope(1)")]})
    bad("label", "a label over 40 characters", verbs=[Verb("tinker", "sabotage", label="L" * 41, effect="stop")])
    bad("pulse", "a cosmetic pulse over 2 Hz", cos=[Cos("lk2_pulse", "range", "Pulse", 1.0, lo=0, hi=5, unit="Hz")])
    bad("sound", "a sound not labelled what the player hears", cos=[Cos("vol", "range", "Hum volume", 0.5, lo=0, hi=1)])
    bad("preset", "a built-in preset with an unknown key", presets={"Odd": {"nope": 1}})
    bad("phrase", "a phrase not in panel_text", verbs=[Verb("say", "care", on="slot", label="Say", fx="phrase",
                                                            arg=P.ArgSpec.keys("free text"))])
    bad("noeffect", "a verb with no effect", verbs=[Verb("idle", "sabotage", label="Idle")])
    bad("lockverb", "a lock whose verb is not declared", locks=[Lock("g", "match", verb="nope")])
    bad("looks", "a kind's own field reusing a common look's key", cos=[Cos("lk_hue", "color", "Hue", "#000000")])
    bad("tone", "a mark of no tone", tabs={"machine": [W.gauge("g", "G", src="st.x", marks=[(1, "m", 7)])]})
    bad("bones", "a bones diagram of the torso", tabs={"machine": [W.bones("b", "B", ["torso"])]})
    for part in ("abdomen", "back", "neck", "ribs", "spine", "chest", "l_hip", "buttocks", "pelvis"):
        bad("bones_" + part, "a bones diagram of %s (limbs and the skull only)" % part,
            tabs={"machine": [W.bones("b", "B", ["l_arm", part])]})

    class Limbs(DV.Kind):
        kind = "tk_limbs"
        slots = 1
    Limbs.controls = P.Controls(tabs={"held": [W.bones("b", "Bone lantern", ["skull", "l_forearm", "r_shin", "l_leg",
                                                                             "r_hand", "head"])]})
    check(P.compile_controls(Limbs, write_spec=False) is not None, "I-DECL a bones diagram of limb bones and the skull "
          "compiles")
    bad("break", "a break with neither the device empty nor her circuit safe (needs=)",
        verbs=[Verb("crack", "sabotage", label="Crack it", effect="break")])
    bad("breaksigil", "a break that needs only a sigil", verbs=[Verb("crack", "sabotage", label="Crack it",
                                                                    effect="break", needs="sigil")])
    bad("noout", "a holding kind with no way out (free guarded, no release sequence ending in it, no override)",
        verbs=[Verb("free", "release", on="slot", label="Free", fx="free", when=lambda c: "Never.")])

    # I-OUT statically (verdict 6): no step of her way out that can never be ready while she is held
    free_ = Verb("free", "release", on="slot", label="Open the cage", fx="free",
                 when=lambda c: None if not c.v["bolt"] else "Draw the bolt first.")

    def out_seq(step_verb):
        return [Seq("out", "release", on="slot", label="Let her out", steps=[
            Step(step_verb, done=lambda v: not v["bolt"]), Step("free", done=lambda v: v["occ"] is None)])]
    bad("ioutempty", "a release step on her place that needs the device empty (never ready while she is in)",
        verbs=[Verb("unbolt", "release", on="slot", label="Draw the bolt", needs="empty", do="do_tinker"), free_],
        seqs=out_seq("unbolt"))
    bad("iouttrap", "a release step that is a trap stop (an empty carrier only)",
        verbs=[Verb("unbolt", "release", label="Stop the ring", trap=True, do="do_tinker"), free_],
        seqs=out_seq("unbolt"))
    bad("ioutcircuit", "a release step that needs a safe circuit on a kind with no safe_circuit (the default: empty)",
        verbs=[Verb("unbolt", "release", on="slot", label="Draw the bolt", needs="safe_circuit", do="do_tinker"), free_],
        seqs=out_seq("unbolt"))
    bad("ioutfree", "her free itself needs the device empty", override="Spring it",
        verbs=[Verb("free", "release", on="slot", label="Open the cage", fx="free", needs="empty")])

    class Hooked(DV.Kind):
        kind = "tk_hooked"
        slots = 1

        def do_tinker(self, *a):
            return None

        def safe_circuit(self, H, hive, dev):
            return True
    Hooked.controls = P.Controls(verbs=[Verb("unbolt", "release", on="slot", label="Draw the bolt",
                                             needs="safe_circuit", do="do_tinker"), free_], seqs=out_seq("unbolt"))
    check(P.compile_controls(Hooked, write_spec=False) is not None, "I-OUT (static): a release step that needs a safe "
          "circuit compiles on a kind whose own safe_circuit can say so while she is in it")
    # wave 0's harm names hold for every class (verdict 3): the hive's levers and harm words are never a player's verb,
    # whatever class a table gives them; only CONTROLS' five device parts, in the classes that name them
    named = [("restart", "sabotage"), ("start", "sabotage"), ("unjam", "release"), ("resume", "release"),
             ("tighten", "release"), ("put", "release"), ("insert", "loot"), ("more", "loot"), ("go_faster", "sabotage"),
             ("boost", "sabotage"), ("shock", "sabotage"), ("retune", "care"), ("rekey", "release"),
             ("regrow", "sabotage"), ("rebalance", "release"), ("lock", "sabotage"), ("clamp", "care"),
             ("drain", "release"), ("seal", "loot"), ("bleed_more", "sabotage"), ("unlock_more", "release")]
    for i, (v, cls) in enumerate(named):
        bad("harm%d" % i, "%s as a %s verb (named for harm or a hive lever)" % (v, cls), harm=True,
            verbs=[Verb(v, cls, label="Go", do="do_tinker")])

    class Parts(DV.Kind):
        kind = "tk_parts"
        slots = 1

        def do_tinker(self, *a):
            return None
    Parts.controls = P.Controls(verbs=[Verb(v, cls, label="Go", do="do_tinker") for v, cls in (
        ("lock", "release"), ("clamp", "release"), ("seal1", "release"), ("seal2", "release"), ("seal", "sabotage"),
        ("drain", "sabotage"), ("bleed", "sabotage"))])
    C = P.compile_controls(Parts, write_spec=False)
    check(C is not None and {v: C.classes[v] for v in ("lock", "clamp", "seal1", "seal", "drain", "bleed")} ==
          {"lock": "release", "clamp": "release", "seal1": "release", "seal": "sabotage", "drain": "sabotage",
           "bleed": "sabotage"}, "I-DECL the device's own lock, clamp and seal (release) and seal, drain and bleed "
          "(sabotage) stay player verbs - CONTROLS' tables name them so")
    path = os.path.join(ROOT, "docs", "factory-design", "design", "controls.json")
    if os.path.exists(path):
        rows = [(k["key"], v["v"], v["cls"]) for k in json.load(open(path))["kinds"] for v in (k.get("verbs") or ())]
        hit = [x for x in rows if P.harm_name(x[1], x[2])]
        check(len(rows) > 200 and not hit, "I-DECL every verb of CONTROLS' %d table rows passes the harm-name rule in "
              "its class %s" % (len(rows), hit))
    else:
        print("skip the controls.json name check: %s is not in this tree" % path)

    class Orch(DV.Kind):
        kind = "orchard"
        slots = 1
    Orch.controls = P.Controls(overload=True)
    try:
        P.compile_controls(Orch, write_spec=False)
        check(False, "I-DECL an overload on a care kind is refused (it compiled)")
    except P.TableError as e:
        check("never" in str(e), "I-DECL an overload on a care kind is refused (%s)" % e)


# ====================================================================== I-WORDS
@guarded
def sec_words():
    import test_hollow as TH
    import test_hollow_lines as TL
    import test_hollow_captive_mind as TC
    prefix = re.compile(r"\b(?:%s)\w*" % "|".join(re.escape(w) for w in sorted(TH.FORBIDDEN, key=len, reverse=True)), re.I)
    whole = re.compile(r"\b(?:%s)\b" % "|".join(re.escape(w) for w in sorted(TL.SEXUAL, key=len, reverse=True)), re.I)
    birth = re.compile(r"childbirth|gave birth|birthing|midwi", re.I)
    caul = re.compile(r"caul(?!dron|k)|womb(?!at)", re.I)
    strip = re.compile(r"\bstrip(?:s|ped|ping|per|pers)?\b", re.I)
    strings = list(T.all_strings())
    strings += [c.label for c in P.LOOKS_COMMON] + [c.tip for c in P.LOOKS_COMMON]
    r = Rig()
    conn = Conn("words")
    for kd, dev in r.dev.items():
        C = P.compiled(kd)
        S = P.struct(C, dev["slots"] if C.holds else 0, None)

        def walk(o):
            if isinstance(o, str):
                strings.append(o)
            elif isinstance(o, dict):
                for kk, v in o.items():
                    if kk not in ("w", "type", "src", "a", "k", "p", "s", "l", "id", "icon", "scope", "cls",
                                  "ltype", "layout", "words", "res", "shape", "proj", "unit", "fmt", "confirm"):
                        walk(v)
            elif isinstance(o, (list, tuple)):
                for v in o:
                    walk(v)
        walk(S.public)
        strings.extend(C.presets)
        strings.extend(C.logs.values())
        r.near(dev)
        for f in range(max(1, dev["slots"] if C.holds else 1)):
            for tab in S.tabs:
                m = open_panel(r.H, conn, dev, focus=f, tab=tab)
                walk(m["vals"])
                walk([m["label"], m["describe"], (m["alien"] or {}).get("tr")])
    hits = []
    for t in strings:
        if not isinstance(t, str):
            continue
        for name, rx in (("prefix", prefix), ("words", whole), ("captive", TC.FORBIDDEN), ("birth", birth),
                         ("caul", caul), ("strip", strip)):
            if rx.search(t):
                hits.append((name, t))
    check(len(strings) > 300, "I-WORDS: %d player-facing strings gathered (labels, tips, whys, texts, templates, "
          "phrases, presets, Looks, values)" % len(strings))
    check(not hits, "I-WORDS: every one passes the content scans %s" % hits[:5])


# ====================================================================== the signature
@guarded
def sec_sig():
    here = sigs()
    again = sigs()
    check(here == again, "sig: stable across calls (%d structures)" % len(here))
    check(len(set(here.values())) == len(here), "sig: a new structure (another kind, more places) has a new sig")
    r = Rig()
    conn = Conn("sig")
    dev = r.dev["tk_orrery"]
    r.near(dev)
    s1 = open_panel(r.H, conn, dev)["sig"]
    dev["cfg"] = {"ring": "#101010"}
    r.H.s.npcs.active[dev["occ"][0]].body.hr = 120.0
    s2 = open_panel(r.H, conn, dev)["sig"]
    P.on_message(r.D, conn, {"t": "hdev_act", "pos": dev["a"], "a": "clamp", "slot": 0, "rid": 1})
    s3 = open_panel(r.H, conn, dev)["sig"]
    r2 = Rig(fill=False)
    r2.near(r2.dev["tk_orrery"])
    s4 = open_panel(r2.H, Conn("x"), r2.dev["tk_orrery"])["sig"]
    check(s1 == s2 == s3 == s4 == here["tk_orrery/1"], "sig: unchanged by values - cosmetics, vitals, an act, an empty "
          "device (%s %s %s %s)" % (s1, s2, s3, s4))
    env = dict(os.environ, PYTHONHASHSEED="12345", PYTHONDONTWRITEBYTECODE="1")
    out = subprocess.run([sys.executable, "-B", os.path.abspath(__file__), "--sig"], capture_output=True, text=True,
                         env=env, cwd=ROOT, timeout=60)
    try:
        there = json.loads(out.stdout.strip().splitlines()[-1])
    except Exception:
        there = {"error": out.stderr[-400:]}
    check(there == here, "sig: the same in another process with another hash seed")


# ====================================================================== sizes and costs
def pass_ms(fn, limit):
    """What one call of fn costs, in ms of this thread's CPU time: the least of up to 25 averages of 40 calls (whatever else
    the shared machine does only ever adds to it), and no more of them once it is within its limit."""
    fn()
    best = math.inf
    for i in range(25):
        t0 = time.thread_time()
        for _ in range(40):
            fn()
        best = min(best, (time.thread_time() - t0) / 40 * 1000.0)
        if i >= 4 and best <= limit:
            break
    return best


@guarded
def sec_budget():
    r = Rig()
    conn = Conn("budget")
    worst = (0, None)
    for kd, dev in r.dev.items():
        C = P.compiled(kd)
        r.near(dev)
        for tab in P.struct(C, dev["slots"] if C.holds else 0, None).tabs:
            m = open_panel(r.H, conn, dev, tab=tab)
            n = len(json.dumps(m, separators=(",", ":")))
            if n > worst[0]:
                worst = (n, "%s/%s" % (kd, tab))
    check(worst[0] <= P.SPEC_MAX, "spec size: the largest, every place occupied, %d bytes (%s) <= 16 KB" % worst)
    # a values pass for an open panel: <= 0.3 ms (CONTROLS 2.6; 0.02 more a place past four), every place occupied
    # (the processor's time, beside a fixed piece of work of the same moment: a busy machine is not a slow panel)
    from hollowstand import Pace
    times, pace = {}, Pace(4)
    for kd in ("tk_orrery", "tk_lab", "tk_ward", "tk_walk"):
        dev = r.dev[kd]
        r.near(dev)
        C = P.compiled(kd)
        S = P.struct(C, dev["slots"], None)
        for tab in ("held", "machine"):
            lim = P.values_budget(dev["slots"])
            times["%s/%s" % (kd, tab)] = (pass_ms(lambda: P.values(r.H, r.hive, dev, 0, tab, r.D), lim), lim)
            pace.tick(2)
    over = {k: x for k, x in times.items() if x[0] > pace.bound(x[1])}
    check(not over, "values: a pass <= 0.3 ms, 0.02 more a place past four, on a quiet machine, this one %.2f times as slow (%s)" % (
        pace.slow(), ", ".join("%s %.3f of %.2f" % ((k,) + x) for k, x in sorted((over or times).items()))))
    # an act, end to end (guard, effect, monitor, result, live): <= 1 ms + the monitor's 0.1 ms (CONTROLS 6.5)
    dev = r.dev["tk_orrery"]
    r.near(dev)
    open_panel(r.H, conn, dev, focus=0, tab="held")
    ts, pace = [], Pace(4)
    for i in range(40):
        dev["p"] = {}
        if i % 4 == 0:
            pace.tick()
        t0 = time.process_time()
        P.on_message(r.D, conn, {"t": "hdev_act", "pos": list(dev["a"]), "a": "dial", "arg": ["gov", 0.95], "rid": i})
        ts.append((time.process_time() - t0) * 1000.0)
    ts.sort()
    check(last(r.H, conn, "hdev_result")["code"] == "ok" and ts[len(ts) // 2] <= pace.bound(1.1),
          "act: a dial act end to end, monitor and live update included, median %.3f ms of CPU <= 1.1 ms on a quiet machine, this one "
          "%.2f times as slow" % (ts[len(ts) // 2], pace.slow()))
    # a live message after an act: <= 1.5 KB
    dev = r.dev["tk_ward"]
    r.near(dev)
    open_panel(r.H, conn, dev, focus=0, tab="held")
    for i in range(10):
        r.H.s.npcs.active[dev["occ"][i]].body.hunger = 0.5 + 0.01 * i
    clear(r.H)
    P.tick_live(r.D, force=True)
    lv = last(r.H, conn, "hdev_live")
    n = len(json.dumps(lv, separators=(",", ":"))) if lv else 0
    check(lv is not None and n <= P.LIVE_MAX, "live: a message with every place changed is %d bytes <= 1.5 KB" % n)


# ====================================================================== offers = exactly the enabled verbs in view
def _want(C, S, m):
    want = set()
    for w, v in m["vals"].items():
        e = S.index[w]
        if e.kind == "verb":
            vb = C.verbs[e.ref]
            place = m["focus"] if vb.on in ("slot", "pair") else None
            if e.wd["type"] == "tray":
                if any(isinstance(r, dict) and r.get("en") for r in v or ()):
                    want.add((vb.v, place))
            elif isinstance(v, dict) and v.get("en"):
                want.add((vb.v, place))
        elif e.kind == "dial" and isinstance(v, dict) and v.get("en"):
            want.add(("dial", m["focus"] if C.dials[e.ref].on == "slot" else None))
        elif e.kind == "seq":
            sq = C.seqs[e.ref]
            place = m["focus"] if sq.on == "slot" else None
            for i, st in enumerate(sq.steps):
                if v["st"][i][0] == "ready" and not st.auto:
                    want.add((st.v, place))
        elif e.kind == "lock" and v.get("st") == "shut":
            want.add((C.locks[e.ref].verb, m["focus"] if C.locks[e.ref].on == "slot" else None))
    return want


@guarded
def sec_offers():
    with no_economy():
        _offers()


def _offers():
    r = Rig()
    r.H.s.player.inv.add(I.make("iron_knife", 1))
    r.hive["eco"] = {"stock": {"water": 50.0, "gel": 10.0}, "reserve": {"water": 5.0, "gel": 1.0, "lumen": 4.0},
                     "debt": {}}
    conn = Conn("offers")
    views = bad = 0
    other = []
    for kd, dev in r.dev.items():
        C = P.compiled(kd)
        S = P.struct(C, dev["slots"] if C.holds else 0, None)
        r.near(dev)
        for f in (range(dev["slots"]) if C.holds else [None]):
            for tab in S.tabs:
                m = open_panel(r.H, conn, dev, focus=f, tab=tab)
                got = set(offers(r.H, conn).entries)
                views += 1
                if got != _want(C, S, m):
                    bad += 1
                    print("     %s focus %s tab %s: offered %s, enabled in view %s" % (kd, f, tab, sorted(got, key=str),
                                                                                    sorted(_want(C, S, m), key=str)))
                in_view = set(S.view[tab])
                for w, e in S.index.items():
                    if w in in_view or e.kind != "verb":
                        continue
                    vb = C.verbs[e.ref]
                    if not any(e2.kind == "verb" and e2.ref == vb.v for x, e2 in S.index.items() if x in in_view):
                        if any(key[0] == vb.v for key in got):
                            other.append((kd, tab, vb.v))
    check(views >= 30 and bad == 0, "offers: exactly the enabled verbs in view, in %d views (every kind, tab and "
          "place) - %d differ" % (views, bad))
    check(not other, "offers: never a verb of another tab %s" % other[:4])
    dev = r.dev["tk_lab"]
    r.near(dev)
    open_panel(r.H, conn, dev, focus=1, tab="machine")
    ent_m = dict(offers(r.H, conn).entries)
    open_panel(r.H, conn, dev, focus=1, tab="held")
    ent = offers(r.H, conn).entries
    check(("dial", 1) in ent and set(ent[("dial", 1)].data) == {"grip"} and ("dial", None) not in ent
          and ("dial", None) in ent_m and set(ent_m[("dial", None)].data) == {"pace", "warm"},
          "offers: a place's dial is offered on the focused place (Held), the device's on the device's own place "
          "(None, Machine: a multi-place kind)")
    check(("soothe", 1) in ent and ("soothe", 0) not in ent and ("soothe", None) not in ent,
          "offers: a per-place verb only for the focused place, never another's or the device's")
    tup = offers(r.H, conn)
    check(tup[0] == tuple(dev["a"]) and ("soothe", 1) in tup[1] and len(tup) == 2,
          "offers: an Offer reads as wave 0's (anchor, frozenset((verb, place))) pair")


# ====================================================================== the order of refusal (CONTROLS 3.3)
@guarded
def sec_refusals():
    r = Rig()
    dev = r.dev["tk_orrery"]
    r.near(dev)
    conn = Conn("refuse")
    pos = list(dev["a"])
    # a declared verb with no panel open: stale (step 2), a junk one: refused (step 1 before 2)
    m0 = refused_total()
    res = go(r.H, conn, t="hdev_act", pos=pos, a="clamp", slot=0, rid=1)
    check(res and res["code"] == "stale" and refused_total() == m0 + 1, "refusal: a declared verb with no panel open "
          "-> stale, counted (step 2)")
    res = go(r.H, conn, t="hdev_act", pos=pos, a="drain_more", slot=0, rid=2)
    check(res and res["code"] == "refused", "refusal: junk with no panel -> refused (step 1 comes first)")
    open_panel(r.H, conn, dev, focus=0, tab="held")
    cases = [
        ("a junk word", {"a": "drain_more", "slot": 0}, "refused", 1),
        ("a number for a verb", {"a": 7}, "refused", 1),
        ("a list for a verb", {"a": ["clamp"], "slot": 0}, "refused", 1),
        ("no verb", {"a": None}, "refused", 1),
        ("an empty word", {"a": ""}, "refused", 1),
        ("another kind's verb", {"a": "soothe", "slot": 0}, "refused", 1),
        ("the hive's own lever", {"a": "restart"}, "refused", 1),
        ("the hive's re-key", {"a": "rekey"}, "refused", 1),
        ("a step of another place", {"a": "clamp", "slot": 1}, "stale", 1),
        ("a per-place verb asked of the device", {"a": "clamp", "slot": None}, "stale", 1),
        ("a junk place", {"a": "clamp", "slot": "zero"}, "stale", 1),
        ("a step not ready", {"a": "free", "slot": 0}, "stale", 1),
        ("a verb of another tab", {"a": "flask"}, "stale", 1),
        ("a verb not offered now (the circuit open)", {"a": "weight"}, "stale", 1),
        ("a dial: NaN", {"a": "dial", "arg": ["gov", float("nan")]}, "bad", 1),
        ("a dial: Infinity", {"a": "dial", "arg": ["gov", float("inf")]}, "bad", 1),
        ("a dial: a string number", {"a": "dial", "arg": ["gov", "0.5"]}, "bad", 1),
        ("a dial: a boolean", {"a": "dial", "arg": ["gov", True]}, "bad", 1),
        ("a dial: no such dial", {"a": "dial", "arg": ["speed", 0.5]}, "bad", 1),
        ("a dial: nested junk", {"a": "dial", "arg": [["gov"], [0.5]]}, "bad", 1),
        ("a dial: a dict", {"a": "dial", "arg": {"gov": 0.5}}, "bad", 1),
        ("a dial: past its floor", {"a": "dial", "arg": ["gov", 0.1]}, "bad", 1),
        ("an argument to a verb that takes none", {"a": "clamp", "slot": 0, "arg": 5}, "bad", 1),
        ("tap on a hold verb", {"a": "override", "slot": 0}, "refused", 1),
        ("down on a tap verb", {"a": "clamp", "slot": 0, "ph": "down"}, "refused", 1),
        ("up without a down", {"a": "override", "slot": 0, "ph": "up"}, "refused", 1),
        ("cancel without a down", {"a": "override", "slot": 0, "ph": "cancel"}, "refused", 1),
        ("a junk phase", {"a": "clamp", "slot": 0, "ph": "sideways"}, "refused", 1),
        ("a phase of junk type", {"a": "clamp", "slot": 0, "ph": 3}, "refused", 1),
        ("a bad argument and a bad phase (step 4 first)", {"a": "dial", "arg": ["gov", "x"], "ph": 9}, "bad", 1),
        ("a stale verb with a bad argument (step 3 first)", {"a": "free", "slot": 0, "arg": "x"}, "stale", 1),
    ]
    spy0 = dict(SPY)
    for i, (what, fields, code, n) in enumerate(cases):
        before = refused_total()
        res = go(r.H, conn, t="hdev_act", pos=pos, rid=100 + i, **fields)
        ok = res is not None and res["code"] == code and res["ok"] is False and refused_total() - before == n \
            and res["rid"] == 100 + i
        check(ok, "refusal: %s -> %s, counted in devices.REFUSED (got %s)" % (what, code, res and res["code"]))
    check(dict(SPY) == spy0, "refusal: none of %d refusals at steps 1-5 reached the kind's when or do" % len(cases))
    s = dev["proc"]["s"][0]
    check(s["clamp"] is False and "p" not in dev and r.hive["alarm"] == 0.0, "refusal: nothing changed in the device")
    # gameplay answers (steps 6-10): not counted
    before = refused_total()
    s["clamp"] = True                                   # (the hive clamped it after the offer was sent)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="clamp", slot=0, rid=200)
    check(res and res["code"] == "precondition" and res["text"] == "The draw is clamped." and refused_total() == before,
          "refusal: the state changed since the offer -> precondition with the verb's why, not counted (step 6)")
    s["clamp"] = False
    open_panel(r.H, conn, dev, focus=0, tab="held")
    n0 = SPY["orrery.do_clamp"]
    res = go(r.H, conn, t="hdev_act", pos=pos, a="clamp", slot=0, rid=201)
    check(res and res["code"] == "ok" and res["ok"] and s["clamp"] is True and SPY["orrery.do_clamp"] == n0 + 1,
          "refusal: the offered step works (ok, the kind's do ran once)")
    # an unanswered message: too far, dead, no device
    r.H.s.player.pos = [dev["a"][0] + 20.5, 61.0, 0.5]
    res = go(r.H, conn, t="hdev_act", pos=pos, a="ret", slot=0, rid=202)
    check(res is None, "refusal: beyond 9 m an act is ignored (no answer, nothing done)")
    r.near(dev)
    r.H.s.player.body.alive = False
    res = go(r.H, conn, t="hdev_act", pos=pos, a="ret", slot=0, rid=203)
    r.H.s.player.body.alive = True
    check(res is None, "refusal: a dead player's act is ignored")
    res = go(r.H, conn, t="hdev_act", pos=["x", 1], a="ret", slot=0, rid=204)
    check(res is None, "refusal: a malformed pos is swallowed")


# ====================================================================== holds (CONTROLS 2.8)
@guarded
def sec_holds():
    r = Rig()
    dev = r.dev["tk_orrery"]
    r.near(dev)
    conn = Conn("hold")
    pos = list(dev["a"])
    s = dev.setdefault("proc", {})
    DV.KINDS["tk_orrery"].place(dev, 0).update(clamp=True, drawing=False, bowl_ml=0.0)
    open_panel(r.H, conn, dev, focus=0, tab="held")
    check(("withdraw", 0) in offers(r.H, conn).entries and offers(r.H, conn).entries[("withdraw", 0)].hold == 1.0,
          "holds: withdraw offered as a 1 s hold once the draw is clamped and the bowl back")
    res = go(r.H, conn, t="hdev_act", pos=pos, a="withdraw", slot=0, ph="down", rid=1)
    check(res and res["code"] == "holding" and res["ok"] and res["need"] == 1.0, "holds: down -> holding, need 1 s")
    res = go(r.H, conn, t="hdev_act", pos=pos, a="override", slot=0, ph="down", rid=2)
    check(res and res["code"] == "busy", "holds: a second down while one runs -> busy")
    real_advance(r.H, 0.5)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="withdraw", slot=0, ph="up", rid=3)
    check(res and res["code"] == "hold_short" and DV.KINDS["tk_orrery"].place(dev, 0)["lines"] is True,
          "holds: up after 0.5 s -> hold_short, nothing done")
    go(r.H, conn, t="hdev_act", pos=pos, a="withdraw", slot=0, ph="down", rid=4)
    real_advance(r.H, 0.9)                              # (0.9 >= 1.0 - the 0.15 network margin)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="withdraw", slot=0, ph="up", rid=5)
    check(res and res["code"] == "ok" and DV.KINDS["tk_orrery"].place(dev, 0)["lines"] is False
          and res["text"] == "The lines slide out; the elbow is sealed.",
          "holds: up after 0.9 s (the margin) -> the effect, with the kind's own line")
    res = go(r.H, conn, t="hdev_act", pos=pos, a="override", slot=0, ph="down", rid=6)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="override", slot=0, ph="cancel", rid=7)
    check(res and res["code"] == "cancelled" and res["text"] == "You let go." and dev["occ"][0],
          "holds: cancel -> cancelled, nothing done")
    # walked off mid-hold: the panel closes, the hold is cancelled
    go(r.H, conn, t="hdev_act", pos=pos, a="override", slot=0, ph="down", rid=8)
    clear(r.H)
    r.H.s.player.pos = [dev["a"][0] + 15.0, 61.0, 0.5]
    P.tick_live(r.D, force=True)
    res = last(r.H, conn, "hdev_result")
    check(res and res["code"] == "cancelled" and last(r.H, conn, "hdev_close") is not None
          and id(conn) not in r.D.holding and id(conn) not in r.D.offers,
          "holds: walked beyond 9 m -> hdev_close, the hold cancelled, the offers dropped")
    # withdrawn mid-hold: the device changes under her hand
    r.near(dev)
    open_panel(r.H, conn, dev, focus=0, tab="held")
    go(r.H, conn, t="hdev_act", pos=pos, a="override", slot=0, ph="down", rid=9)
    clear(r.H)
    r.D.free_slot_by(r.hive, dev, 0, "u1")             # (a rescuer frees her meanwhile)
    P.tick_live(r.D, force=True)
    res = last(r.H, conn, "hdev_result")
    check(res and res["code"] == "cancelled" and res["text"] == T.TEXT["changed"] and id(conn) not in r.D.holding,
          "holds: the verb withdrawn mid-hold -> cancelled, 'The panel changed under your hand.'")
    # a noisy hold is heard from its start
    r2 = Rig()
    dev2 = r2.dev["tk_lab"]
    r2.near(dev2)
    r2.H.s.player.inv.add(I.make("iron_knife", 1))
    c2 = Conn("noisy")
    open_panel(r2.H, c2, dev2, tab="tamper")
    res = go(r2.H, c2, t="hdev_act", pos=list(dev2["a"]), a="prise", ph="down", rid=1)
    heard = [x for x in r2.H.s.npcs.noises if x[2] == "prise"]
    fx = [m for m in r2.H.s.app.sent if m.get("kind") == "hollow_hold_noise"]
    check(res and res["code"] == "holding" and heard and fx, "holds: a noisy hold is heard from its down (hear_noise "
          "and the hollow_hold_noise fx)")
    # an up completes only its own down (2.8: "must match the record"): else a 1 s hold would finish the 3 s override
    r3 = Rig(kinds=("tk_orrery",))
    d3 = r3.dev["tk_orrery"]
    r3.near(d3)
    c3 = Conn("match")
    p3 = list(d3["a"])
    DV.KINDS["tk_orrery"].place(d3, 0).update(clamp=True, drawing=False, bowl_ml=0.0)
    open_panel(r3.H, c3, d3, focus=0, tab="held")
    go(r3.H, c3, t="hdev_act", pos=p3, a="withdraw", slot=0, ph="down", rid=1)
    real_advance(r3.H, 1.0)
    before = refused_total()
    res = go(r3.H, c3, t="hdev_act", pos=p3, a="override", slot=0, ph="up", rid=2)
    check(res and res["code"] == "refused" and d3["occ"][0] and refused_total() == before + 1
          and (r3.D.holding.get(id(c3)) or {}).get("a") == "withdraw",
          "holds: an up for another verb than its down (the override after a 1 s withdraw) -> refused, counted, she "
          "is still in, the withdraw still held")
    res = go(r3.H, c3, t="hdev_act", pos=p3, a="withdraw", slot=0, ph="up", rid=3)
    check(res and res["code"] == "ok" and DV.KINDS["tk_orrery"].place(d3, 0)["lines"] is False,
          "holds: ... and its own up still completes it")


# ====================================================================== sequences (CONTROLS 2.9) - the Orrery end to end
@guarded
def sec_sequences():
    r = Rig()
    dev = r.dev["tk_orrery"]
    r.near(dev)
    conn = Conn("seq")
    pos = list(dev["a"])
    m = open_panel(r.H, conn, dev, focus=0, tab="held")
    want = [["ready", None, 0.0], ["locked", "Clamp the draw first.", 0.0], ["locked", "Return the bowl first.", 0.0],
            ["locked", "Withdraw the lines first.", 0.0]]
    check(m["vals"]["seq.out"]["st"] == want, "sequences: CONTROLS 2.15's states exactly %s" % m["vals"]["seq.out"])
    go(r.H, conn, t="hdev_act", pos=pos, a="clamp", slot=0, rid=1)
    st = last(r.H, conn, "hdev_live")["vals"]["seq.out"]["st"]
    check([x[0] for x in st] == ["done", "ready", "locked", "locked"], "sequences: clamped -> the bowl's step ready %s" % st)
    DV.KINDS["tk_orrery"].place(dev, 0)["clamp"] = False          # (a Wright unclamps the draw)
    clear(r.H)
    P.tick_live(r.D, force=True)
    st = last(r.H, conn, "hdev_live")["vals"]["seq.out"]["st"]
    check([x[0] for x in st] == ["ready", "locked", "locked", "locked"] and ("ret", 0) not in offers(r.H, conn).entries,
          "sequences: the hive undid a step - the later ones relock by themselves, and leave the offers")
    stored = [k for k in list(dev) + list(dev.get("proc") or {}) + list((dev.get("proc") or {}).get("s", [{}])[0])
              if "seq" in str(k) or str(k) in ("steps", "step", "ready", "locked")]
    check(not stored and set(dev["proc"]["s"][0]) == {"bowl_ml", "ml", "cap", "clamp", "lines", "drawing"},
          "sequences: nothing about a sequence is stored on the device (only the device's own state) %s" % stored)
    for a, ph in (("clamp", "tap"), ("ret", "tap")):
        res = go(r.H, conn, t="hdev_act", pos=pos, a=a, slot=0, rid=2)
        check(res and res["code"] == "ok", "sequences: %s -> ok" % a)
    go(r.H, conn, t="hdev_act", pos=pos, a="withdraw", slot=0, ph="down", rid=3)
    real_advance(r.H, 1.0)
    go(r.H, conn, t="hdev_act", pos=pos, a="withdraw", slot=0, ph="up", rid=4)
    nid = dev["occ"][0]
    a0 = r.hive["alarm"]
    res = go(r.H, conn, t="hdev_act", pos=pos, a="free", slot=0, rid=5)
    check(res and res["code"] == "ok" and dev["occ"][0] is None and (nid, "p") in r.H.freed
          and abs(r.hive["alarm"] - a0 - 0.35) < 1e-9,
          "sequences: the release end to end (clamp, return, withdraw, free) - she is out, freed +0.35")
    # an automatic step: a wait shown as running, the next step locked behind it
    dl = r.dev["tk_lab"]
    r.near(dl)
    m = open_panel(r.H, conn, dl, tab="tamper")
    go(r.H, conn, t="hdev_act", pos=list(dl["a"]), a="step1", rid=6)
    st = last(r.H, conn, "hdev_live")["vals"]["seq.tamp"]["st"]
    check(st[0][0] == "done" and st[1] == ["run", None, 0.5] and st[2] == ["locked", "Wait for the vent first.", 0.0],
          "sequences: an automatic step runs with its gauge, the next waits behind it %s" % st)
    dl["st"]["vent"] = 1
    P.tick_live(r.D, force=True)
    st = last(r.H, conn, "hdev_live")["vals"]["seq.tamp"]["st"]
    check([x[0] for x in st] == ["done", "done", "ready"] and ("step2", None) in offers(r.H, conn).entries,
          "sequences: the wait over, the next step is ready and offered")
    # seq_states on scripted values
    sq = P.compiled("tk_orrery").seqs["out"]
    v = {"clamp": True, "bowl_ml": 120.0, "lines": True, "occ": "w"}

    class V(dict):
        def __getitem__(self, k):
            return dict.get(self, k)
    check([x[0] for x in P.seq_states(sq, V(v))] == ["done", "ready", "locked", "locked"]
          and P.seq_states(sq, V(dict(v, bowl_ml=0.5)))[2][0] == "ready"
          and P.seq_states(sq, V(dict(v, bowl_ml=0.5, lines=False)))[3][0] == "ready",
          "sequences: seq_states on scripted values")
    bad = P.Seq("x", "release", steps=[P.Step("free", done=lambda v: v["nope"] > 1)])
    check(P.seq_states(bad, V({}))[0][0] == "ready", "sequences: a failing predicate reads as not done (never enables "
          "what it guards: the step's own ready still holds)")


# ====================================================================== locks (CONTROLS 2.10)
@guarded
def sec_locks():
    check(PM.lock_pattern(7741, "h1:shelfward:3", "grille", 0, "match") == [4, 3, 2]
          and PM.lock_pattern(7741, "h1:shelfward:3", "grille", 1, "match") == [0, 3, 4],
          "locks: CONTROLS 2.10's worked example through the twin")
    r = Rig()
    dev = r.dev["tk_lab"]
    r.near(dev)
    conn = Conn("locks")
    pos = list(dev["a"])
    m = open_panel(r.H, conn, dev, tab="tamper")
    C = P.compiled("tk_lab")
    pat = P.lock_answer(r.hive, dev, C.locks["grille"])
    check(pat == PM.lock_pattern(7741, dev["id"], "grille", 0, "match", 3, 6) and m["vals"]["lk.grille"]["clue"] == pat
          and dev["st"]["clue"]["grille"] == pat, "locks: the pattern is panel_math's from the hive's seed; the panel's "
          "clue and the tile's st.clue agree %s" % pat)
    wrong = [(pat[0] + 1) % 6, pat[1], pat[2]]
    codes = [go(r.H, conn, t="hdev_act", pos=pos, a="pick", arg=wrong, rid=i)["code"] for i in range(3)]
    v = P.values(r.H, r.hive, dev, None, "tamper", r.D)["lk.grille"]
    check(codes == ["wrong", "wrong", "locked_out"] and v["st"] == "out" and 29.0 <= v["until"] <= 30.0,
          "locks: three wrong -> locked out for 30 real s %s %s" % (codes, v))
    heard = [x for x in r.H.s.npcs.noises if x[2] == "clack"]
    check(heard and heard[-1][1] == 0.15, "locks: the lockout's dry clack is heard (0.15)")
    P.tick_live(r.D, force=True)
    check(("pick", None) not in offers(r.H, conn).entries, "locks: a locked-out lock's input is not offered")
    real_advance(r.H, 30.5)
    P.tick_live(r.D, force=True)
    v = P.values(r.H, r.hive, dev, None, "tamper", r.D)["lk.grille"]
    check(v["st"] == "shut" and v["tries"] == 0 and ("pick", None) in offers(r.H, conn).entries,
          "locks: after 30 s it is shut again, its tries reset, offered")
    res = go(r.H, conn, t="hdev_act", pos=pos, a="pick", arg=pat, rid=9)
    v = P.values(r.H, r.hive, dev, None, "tamper", r.D)["lk.grille"]
    rec = (dev.get("sab") or {}).get("pick")
    check(res["code"] == "ok" and res["text"] == "The grille swings open." and v["st"] == "open"
          and dev["st"].get("grille") == 1 and rec and rec["lk"] == ["grille"] and rec["by"] == "p",
          "locks: the right answer opens it, runs the verb, and records the lock as forced %s" % rec)
    found = AL.found(r.H, r.hive, dev, "pick", "u1")
    pat1 = P.lock_answer(r.hive, dev, C.locks["grille"])
    v = P.values(r.H, r.hive, dev, None, "tamper", r.D)["lk.grille"]
    check(found and P.lock_epoch(dev, "grille") == 1 and pat1 == PM.lock_pattern(7741, dev["id"], "grille", 1, "match")
          and dev["st"]["clue"]["grille"] == pat1 and v["st"] == "shut",
          "locks: found by the hive -> re-keyed (epoch 1, a new pattern and clue), shut again")
    # order
    seal = P.lock_answer(r.hive, dev, C.locks["seal"])
    P.tick_live(r.D, force=True)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="seal", arg=seal, rid=10)
    check(res["code"] == "ok" and dev["st"].get("seal") == 1, "locks: an order lock opens to its permutation %s" % seal)
    # timing: right at the ring's dimmest, wrong at its brightest
    t0 = P.lock_answer(r.hive, dev, C.locks["loop"])
    r.H.s.tick_n = int(round((t0 + 2.4 * 100 + 0.0) / 0.05))
    P.tick_live(r.D, force=True)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="catch", rid=11)
    ok1 = res["code"] == "wrong"
    r.H.s.tick_n = int(round((t0 + 2.4 * 101 + 1.2) / 0.05))
    res = go(r.H, conn, t="hdev_act", pos=pos, a="catch", rid=12)
    check(ok1 and res["code"] == "ok" and dev["st"].get("caught") == 1,
          "locks: a timing lock - wrong at phase 0, right at 0.5 (judged on the server's own time)")
    # pins: the Carillon's drum - every row moved by two pins, all different, none empty
    ans = [list(row) for row in PINS]
    for i, row in enumerate(ans):
        row[(i * 2) % 6] = not row[(i * 2) % 6]
        row[(i * 2 + 1) % 6] = not row[(i * 2 + 1) % 6]
    P.tick_live(r.D, force=True)
    res0 = go(r.H, conn, t="hdev_act", pos=pos, a="drum", arg=PINS, rid=13)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="drum", arg=ans, rid=14)
    check(res0["code"] == "wrong" and res["code"] == "ok" and dev["st"].get("drum") == 1,
          "locks: a pins lock - the original rows wrong, two pins moved in each row right")
    # align (no gate): the quality is the argument
    open_panel(r.H, conn, dev, focus=0, tab="tamper")
    tgt = P.lock_answer(r.hive, dev, C.locks["set"])
    res = go(r.H, conn, t="hdev_act", pos=pos, a="set", slot=0, arg=tgt, rid=15)
    q1 = dev["st"].get("setq")
    res2 = go(r.H, conn, t="hdev_act", pos=pos, a="set", slot=0, arg=[min(1.0, tgt[0] + 0.05), tgt[1]], rid=16)
    check(res["code"] == "ok" and q1 == 1.0 and res2 and res2["code"] in ("ok", "precondition", "stale"),
          "locks: an align lock is no gate - right on the line the quality is 1 (%s)" % q1)
    # the sigil path: a 1 s hold, never used up
    r3 = Rig()
    d3 = r3.dev["tk_lab"]
    r3.near(d3)
    c3 = Conn("sigil")
    open_panel(r3.H, c3, d3, tab="tamper")
    res = go(r3.H, c3, t="hdev_act", pos=list(d3["a"]), a="sigil", ph="down", rid=1)
    check(res["code"] == "need_item" and res["text"] == "You need a hive sigil.", "locks: no sigil -> need_item")
    r3.H.s.player.inv.add(I.make("hive_sigil", 1))
    go(r3.H, c3, t="hdev_act", pos=list(d3["a"]), a="sigil", ph="down", rid=2)
    real_advance(r3.H, 1.0)
    res = go(r3.H, c3, t="hdev_act", pos=list(d3["a"]), a="sigil", ph="up", rid=3)
    v = P.values(r3.H, r3.hive, d3, None, "tamper", r3.D)["lk.grille"]
    check(res["code"] == "ok" and v["st"] == "open" and r3.H.s.player.inv.count("hive_sigil") == 1
          and ("pick", None) not in offers(r3.H, c3).entries,
          "locks: a sigil opens the grille with a 1 s hold, the sigil kept, the rings no longer offered")


# ====================================================================== dials judged twice (CONTROLS 3.3, 3.4)
@guarded
def sec_dials():
    r = Rig()
    dev = r.dev["tk_orrery"]
    r.near(dev)
    conn = Conn("dials")
    pos = list(dev["a"])
    m = open_panel(r.H, conn, dev, focus=0, tab="held")
    check(m["vals"]["d.gov"] == {"cur": 1.0, "range": [0.3, 1.0], "en": True, "why": None},
          "dials: the governor at the hive's setting, its safe sweep 0.3..1.0 %s" % m["vals"]["d.gov"])
    pl = DV.KINDS["tk_orrery"].place(dev, 0)
    end0 = r.H.s.npcs.active[dev["occ"][0]].d["ahold"]["end_t"]
    e0 = P.exposure(r.H, r.hive, dev, 0)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="dial", arg=["gov", 0.6], rid=1)
    e1 = P.exposure(r.H, r.hive, dev, 0)
    lv = last(r.H, conn, "hdev_live")
    check(res["code"] == "ok" and P.dial(dev, "gov") == 0.6 and abs(pl["cap"] - (60 + 230 * 0.6)) < 1e-6
          and r.H.s.npcs.active[dev["occ"][0]].d["ahold"]["end_t"] == end0 and e1["draw_ml"] < e0["draw_ml"]
          and lv["vals"]["d.gov"]["range"] == [0.3, 0.6] and lv["vals"]["draw"] < 58,
          "dials: 0.6 -> the session's remaining volume scaled, her end unchanged, the draw down (%.1f -> %.1f ml), "
          "the sweep now 0.3..0.6" % (e0["draw_ml"], e1["draw_ml"]))
    before = refused_total()
    res = go(r.H, conn, t="hdev_act", pos=pos, a="dial", arg=["gov", 0.8], rid=2)
    check(res["code"] == "nothing" and P.dial(dev, "gov") == 0.6 and refused_total() == before,
          "dials: back up (the wrong side of now) -> clamped to now, 'nothing', not counted")
    res = go(r.H, conn, t="hdev_act", pos=pos, a="dial", arg=["gov", 0.2], rid=3)
    check(res["code"] == "bad" and refused_total() == before + 1, "dials: past the floor -> bad, counted")
    res = go(r.H, conn, t="hdev_act", pos=pos, a="dial", arg=["gov", 0.43], rid=4)
    check(res["code"] == "ok" and P.dial(dev, "gov") == 0.45, "dials: snapped to the step (0.43 -> 0.45)")
    go(r.H, conn, t="hdev_act", pos=pos, a="dial", arg=["gov", 0.3], rid=5)
    res = go(r.H, conn, t="hdev_act", pos=pos, a="dial", arg=["gov", 0.3], rid=6)
    check(res["code"] == "stale" and dev["p_low"] is True, "dials: at its floor it is no longer offered; the device "
          "is marked off the hive's setting (p_low) for the Wright's service")
    check(P.retune(r.H, r.hive, dev, "p") is False and P.dial(dev, "gov") == 0.3, "dials: the player cannot retune")
    check(P.retune(r.H, r.hive, dev, "hive") is True and P.dial(dev, "gov") == 1.0 and dev["p_low"] is False,
          "dials: the hive's retune puts it back")
    # an up dial, a place's dial
    dl = r.dev["tk_lab"]
    r.near(dl)
    open_panel(r.H, conn, dl, focus=1, tab="machine")
    pl_ = list(dl["a"])
    res = go(r.H, conn, t="hdev_act", pos=pl_, a="dial", arg=["warm", 36.8], rid=7)
    res2 = go(r.H, conn, t="hdev_act", pos=pl_, a="dial", arg=["warm", 36.7], rid=8)
    res3 = go(r.H, conn, t="hdev_act", pos=pl_, a="dial", arg=["warm", 37.2], rid=9)
    check(res["code"] == "ok" and P.dial(dl, "warm") == 36.8 and res2["code"] == "nothing" and res3["code"] == "bad",
          "dials: an up dial turns only up, never past its cap")
    res4 = go(r.H, conn, t="hdev_act", pos=pl_, a="dial", arg=["grip", 0.5], rid=12)
    res5 = go(r.H, conn, t="hdev_act", pos=pl_, a="dial", arg=["pace", 0.73], rid=13)
    open_panel(r.H, conn, dl, focus=1, tab="held")
    res = go(r.H, conn, t="hdev_act", pos=pl_, a="dial", slot=1, arg=["grip", 0.5], rid=10)
    res2 = go(r.H, conn, t="hdev_act", pos=pl_, a="dial", slot=0, arg=["grip", 0.5], rid=11)
    check(res["code"] == "ok" and dl["p"]["grip"] == [1.0, 0.5, 1.0] and res2["code"] == "stale"
          and res4["code"] == "bad" and res5["code"] == "ok" and P.dial(dl, "pace") == 0.7,
          "dials: a place's dial moves that place only (another place: stale; asked as a device dial: bad); a device "
          "dial snaps to its step (0.73 -> 0.7)")


# ====================================================================== the monotone-safety monitor (3.4, 3.10; F3, F4)
@guarded
def sec_monitor():
    r = Rig(kinds=())
    H, D = r.H, r.D
    conn = Conn("mon")
    for name, cls in sorted(ROGUES.items()):
        dev = a_device(H, r.hive, cls.kind, i=40 + len(r.dev), slots=1, a=[len(r.dev) * 2, 60, 4])
        r.dev[name] = dev
        if name != "putin":
            put_in(H, r.hive, dev, a_woman(H, "w_rogue_" + name), 0)
        if name == "switch":
            dev["on"] = False
        if name == "inf_before":
            _proc(dev)["pain"] = float("inf")
        if name == "raises_before":
            _proc(dev)["pain"] = "boom"
        r.near(dev)
        open_panel(H, conn, dev, tab="tamper")
        before = json.dumps(dev, sort_keys=True)
        n = H.s.npcs.active.get(dev["occ"][0]) if dev["occ"][0] else None
        blood = n.body.blood if n is not None else None
        hold0 = json.dumps(n.d.get("ahold"), sort_keys=True) if n is not None else None
        m0 = P.MONOTONE.get((cls.kind, "misstep"), 0)
        res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="misstep", rid=1)
        after = json.dumps(dev, sort_keys=True)
        check(res and res["code"] == "refused" and P.MONOTONE.get((cls.kind, "misstep"), 0) == m0 + 1
              and after == before and (n is None or abs(n.body.blood - blood) < 1e-6)
              and (n is None or json.dumps(n.d.get("ahold"), sort_keys=True) == hold0),
              "monitor: a rogue that %s is undone, refused and counted in MONOTONE (%s)"
              % (ROGUE_WHAT[name], res and res["code"]))
    # the measurement itself fails closed (audit verdict 1): what cannot be measured reads as unbounded
    dev = r.dev["pain"]
    n = H.s.npcs.active[dev["occ"][0]]
    for val, what in ((float("inf"), "infinite"), (float("nan"), "NaN"), ("x", "words"), (True, "a bool")):
        _proc(dev)["pain"] = 0.1
        DV.KINDS[dev["kind"]].exposure = (lambda v: (lambda H, hive, d, s, n_, sm: {"pain": v}))(val)
        e = P.exposure(H, r.hive, dev, 0)
        check(e.get("pain") == math.inf, "monitor: a component given as %s reads as unbounded (inf), never as "
              "nothing (%r)" % (what, e.get("pain")))
    del DV.KINDS[dev["kind"]].exposure
    e = P.exposure(H, r.hive, dev, 0)
    check(e.get("pain") == 0.1 and math.isfinite(e["held_s"]), "monitor: the kind's own exposure again %s" % e)
    ah = n.d["ahold"]
    end0 = ah["end_t"]
    for val, want in ((float("inf"), math.inf), (float("nan"), math.inf), ("later", math.inf), (None, math.inf)):
        ah["end_t"] = val
        check(P.end_of(n, None) == want, "monitor: an end_t that is there but not a time (%r) is unbounded" % (val,))
    ah.pop("end_t")
    check(P.end_of(n, None) is None, "monitor: no end_t at all is no session clock (None)")
    ah["end_t"] = float("inf")
    e = P.exposure(H, r.hive, dev, 0)
    check(e["held_s"] == PM.GAME_DAY and all(math.isfinite(e[k]) for k in ("held_s", "held_after")),
          "monitor: an unbounded end holds her a game day (held_s capped, held_after finite) %s" % e)
    ah["end_t"] = end0
    # audit F3: held_after - a quiet sabotage of the movers would keep her held longer past her session's end
    r = Rig(kinds=("tk_walk", "tk_walkbad"))
    dev = r.dev["tk_walk"]
    r.near(dev)
    open_panel(r.H, conn, dev, tab="tamper")
    e0 = P.exposure(r.H, r.hive, dev, 0)
    res = go(r.H, conn, t="hdev_act", pos=list(dev["a"]), a="tangle", rid=1)
    check(res["code"] == "refused" and P.MONOTONE.get(("tk_walk", "tangle")) and dev["proc"].get("mover", True) is True
          and "sab" not in dev, "monitor F3: a sabotage that raises held_after (%.1f s past her end) is refused, "
          "undone, unrecorded" % e0["held_after"])
    res = go(r.H, conn, t="hdev_act", pos=list(dev["a"]), a="scuff", rid=2)
    rec = (dev.get("sab") or {}).get("scuff")
    check(res["code"] == "ok" and rec and rec["by"] == "p" and rec["fx"] == "stale:hands" and rec["lv"] == 0.03,
          "monitor F3: a quiet sabotage that keeps nobody longer passes, recorded with its attribution %s" % rec)
    # audit F4: the projected exit - slowing a goal session must not stretch it
    open_panel(r.H, conn, dev, tab="machine")
    hs0 = P.exposure(r.H, r.hive, dev, 0)["held_s"]
    res = go(r.H, conn, t="hdev_act", pos=list(dev["a"]), a="dial", arg=["pace", 0.5], rid=3)
    e1 = P.exposure(r.H, r.hive, dev, 0)
    check(res["code"] == "ok" and e1["held_s"] <= hs0 + 1e-6 and e1["strain"] < e0["strain"],
          "monitor F4: a slower pace on a goal session ends it at the finish projected at the hive's rate (held_s "
          "%.1f -> %.1f), less strain" % (hs0, e1["held_s"]))
    dev2 = r.dev["tk_walkbad"]
    r.near(dev2)
    open_panel(r.H, conn, dev2, tab="machine")
    res = go(r.H, conn, t="hdev_act", pos=list(dev2["a"]), a="dial", arg=["pace", 0.5], rid=4)
    check(res["code"] == "refused" and P.MONOTONE.get(("tk_walkbad", "dial")) and P.dial(dev2, "pace") == 1.0,
          "monitor F4: the same dial without the rule would stretch her session to its cap (measured to the projected "
          "exit, not an hour ahead): refused, the dial put back")
    hz = P.horizon_s(r.H, r.hive, dev, 0)
    check(abs(hz - P.exposure(r.H, r.hive, dev, 0)["held_s"]) < 1e-6 and hz > GH,
          "monitor F4: horizon_s - the span a kind's exposure integrates over - runs to her projected exit (%.0f s, "
          "beyond one game hour)" % hz)
    e = P.exposure(r.H, r.hive, dev, 0)
    check(set(e) >= {"held_s", "held_after", "strain"} and all(v >= 0 for v in e.values()),
          "monitor: exposure gives the framework's held_s and held_after beside the kind's own %s" % sorted(e))


    # a release the monitor flags (a pair kind's bug: alone, the other bears the whole load) stands - she is out and
    # nobody is put back - and is answered as done, counted, the panel updated (verdict 11)
    class Pair(DV.Kind):
        kind = "tk_pair"
        label = "Test Pair"
        slots = 2

        def exposure(self, H, hive, dev, slot, n, sm):
            return {"strain": 0.2 if sum(1 for o in dev.get("occ") or () if o) == 2 else 0.4}
    Pair.controls = P.Controls(exposure=("strain",))
    P.compile_controls(Pair, write_spec=False)
    DV.KINDS["tk_pair"] = Pair()
    try:
        r = Rig(kinds=("tk_pair",))
        dp = r.dev["tk_pair"]
        r.near(dp)
        open_panel(r.H, conn, dp, focus=0, tab="held")
        clear(r.H)
        n0 = dp["occ"][0]
        m0 = P.MONOTONE.get(("tk_pair", "free"), 0)
        res = go(r.H, conn, t="hdev_act", pos=list(dp["a"]), a="free", slot=0, rid=9)
        check(res["code"] == "ok" and res["text"] and dp["occ"] == [None, "w_tk_pair_1"] and (n0, "p") in r.H.freed
              and P.MONOTONE.get(("tk_pair", "free"), 0) == m0 + 1 and last(r.H, conn, "hdev_live") is not None,
              "monitor: a release it flags stands and is answered as done (%s: %r), counted, the panel updated"
              % (res["code"], res["text"]))
    finally:
        DV.KINDS.pop("tk_pair", None)


# ====================================================================== the alarm door (CONTROLS 3.9; F-5, F-6; F1(1))
@guarded
def sec_alarm():
    from sentient.hollow import alien_mind as AM
    calls = []
    orig = AM.on_alarm
    AM.on_alarm = lambda H, hive, why, nid, by, pos=None: calls.append((why, nid, by, pos))
    try:
        r = Rig()
        H = r.H
        ok = AL.raise_alarm(H, r.hive, "noise", 0.2, "p", pos=[1, 2, 3], noise=("bang", 0.8))
        check(ok and abs(r.hive["alarm"] - 0.2) < 1e-9 and calls[-1][0] == "noise" and
              H.s.npcs.noises[-1] == ((1.0, 2.0, 3.0), 0.8, "bang", "p"),
              "alarm: raise_alarm moves the level, the noise and the minds")
        n0 = len(calls)
        for junk in (float("nan"), "x", True, -0.5, None):
            AL.raise_alarm(H, r.hive, "noise", junk, "p")
        check(abs(r.hive["alarm"] - 0.2) < 1e-9 and len(calls) == n0, "alarm: a junk level raises nothing")
        AL.raise_alarm(H, r.hive, "noise", 5.0, "p")
        check(r.hive["alarm"] == 1.0, "alarm: the level is capped at 1")
        # creative mode: nothing at all, nothing recorded
        r = Rig()
        H = r.H
        H.s.player.gamemode = "creative"
        n0 = len(calls)
        ok = AL.raise_alarm(H, r.hive, "freed", 0.35, "p", noise=("bang", 1.0), pos=[0, 0, 0])
        rec = AL.record(H, r.hive, r.dev["tk_lab"], "pick", "p", lv=0.05)
        check(not ok and r.hive["alarm"] == 0.0 and len(calls) == n0 and not H.s.npcs.noises and rec is None
              and "sab" not in r.dev["tk_lab"], "alarm: creative mode - nothing raised, heard, told or recorded (F-6)")
        ok = AL.raise_alarm(H, r.hive, "noise", 0.1, "u1")
        check(ok and abs(r.hive["alarm"] - 0.1) < 1e-9, "alarm: creative mode hides the player only (a unit's alarm "
              "still rises)")
        dev = r.dev["tk_lab"]
        r.near(dev)
        conn = Conn("al")
        m = open_panel(H, conn, dev, tab="tamper")
        res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="bleed", rid=1)
        check(res["code"] == "stale" and m["vals"]["a.bleed"]["why"] == T.WHY["trap"],
              "alarm: a trap stop is never offered with people on it (I-TRAP: 'Only with nobody on it.')")
        dw = r.dev["tk_census"]
        r.near(dw)
        open_panel(H, conn, dw, tab="tamper")
        go(H, conn, t="hdev_act", pos=list(dw["a"]), a="ov_open", ph="down", rid=2)
        real_advance(H, 1.0)
        res = go(H, conn, t="hdev_act", pos=list(dw["a"]), a="ov_open", ph="up", rid=3)
        check(res["code"] == "ok" and "sab" not in dw and r.hive["alarm"] < 0.11,
              "alarm: a sabotage in creative mode works, records nothing and raises nothing")
        # creative mode: a noisy hold (prising a plate) and a lock's clack are heard by no one (F-6, I-ALARM)
        r.near(dev)
        H.s.player.inv.add(I.make("iron_knife", 1))
        n0 = len(H.s.npcs.noises)
        open_panel(H, conn, dev, tab="tamper")
        res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="prise", ph="down", rid=7)
        go(H, conn, t="hdev_act", pos=list(dev["a"]), a="prise", ph="cancel", rid=8)
        fx = [m_ for m_ in H.s.app.sent if m_.get("kind") == "hollow_hold_noise"]
        pat = P.lock_answer(r.hive, dev, P.compiled("tk_lab").locks["grille"], P.lock_epoch(dev, "grille"))
        wrong = [(x + 1) % 6 for x in pat]
        codes = [go(H, conn, t="hdev_act", pos=list(dev["a"]), a="pick", arg=wrong, rid=9 + i)["code"]
                 for i in range(3)]
        check(res["code"] == "holding" and codes == ["wrong", "wrong", "locked_out"] and len(H.s.npcs.noises) == n0
              and not fx, "alarm: creative mode - a noisy hold and a lock's clack are heard by no one (%s, %d noises)"
              % (codes, len(H.s.npcs.noises) - n0))
        # survival: records with attribution and window, found by the hive
        r = Rig()
        H = r.H
        dev = r.dev["tk_lab"]
        r.near(dev)
        open_panel(H, conn, dev, tab="tamper")
        go(H, conn, t="hdev_act", pos=list(dev["a"]), a="step1", rid=4)
        dev["st"]["vent"] = 1
        P.tick_live(r.D, force=True)
        go(H, conn, t="hdev_act", pos=list(dev["a"]), a="step2", ph="down", rid=5)
        real_advance(H, 2.0)
        res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="step2", ph="up", rid=6)
        rec = (dev.get("sab") or {}).get("step2")
        check(res["code"] == "ok" and rec and rec["by"] == "p" and rec["fx"] == "line_zero:sap:2"
              and abs(rec["until"] - (H.now() + 2 * GH)) < 0.2 and rec["lv"] == 0.06,
              "alarm F1(1): a sabotage's record says who, the effect and until when (%s)" % rec)
        check(not AL.found(H, r.hive, dev, "step2", "p") and "step2" in dev["sab"],
              "alarm: the player's hand never finds (raises) a record")
        a0 = r.hive["alarm"]
        n0 = len(calls)
        got = AL.found(H, r.hive, dev, None, "u1")
        check([v for v, _ in got] == ["step1", "step2"] and abs(r.hive["alarm"] - a0 - 0.06) < 1e-9
              and calls[n0][0] == "sabotage" and calls[n0][2] == "p" and "sab" not in dev,
              "alarm: found raises each record's level (why sabotage, by the recorded player), pops them all")
    finally:
        AM.on_alarm = orig


# ====================================================================== the overload and the override (CONTROLS 3.6, 3.7)
@guarded
def sec_overload():
    r = Rig()
    H = r.H
    conn = Conn("ov")
    dev = r.dev["tk_census"]
    r.near(dev)
    m = open_panel(H, conn, dev, tab="tamper")
    check([x[0] for x in m["vals"]["seq.overload"]["st"]] == ["ready", "locked", "locked"],
          "overload: open the housing first %s" % m["vals"]["seq.overload"])
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="ov_open", ph="down", rid=1)
    real_advance(H, 1.0)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="ov_open", ph="up", rid=2)
    rec = (dev.get("sab") or {}).get("ov_open")
    check(res["code"] == "ok" and dev["ov"]["open"] and rec and rec["lv"] == P.OV_FOUND,
          "overload: the housing open - a partial state the hive's service can find (%s)" % rec)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="ov_push", ph="down", rid=3)
    whine = [x for x in H.s.npcs.noises if x[2] == "whine"]
    real_advance(H, 3.0)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="ov_push", ph="up", rid=4)
    check(res["code"] == "ok" and whine and P._fin(dev["ov"].get("fuse")), "overload: pushed past its stop (a rising "
          "whine from the down), the fuse burns")
    a0 = r.hive["alarm"]
    P.tick_fuses(r.D)
    check(not dev.get("broken"), "overload: nothing breaks before the fuse ends")
    H.s.clock.t += P.FUSE_S
    P.tick_fuses(r.D)
    fx = [x for x in H.s.app.sent if x.get("kind") == "hollow_overload"]
    check(dev.get("broken") and abs(r.hive["alarm"] - a0 - 0.15) < 1e-9 and fx and
          any(x[2] == "bang" for x in H.s.npcs.noises), "overload: the fuse ends on an empty device - broken, +0.15, "
          "a bang, sparks without a flash")
    # the governor drops back when someone is put in during the fuse
    r = Rig(kinds=("tk_orrery",), fill=False)
    H = r.H
    dev = r.dev["tk_orrery"]
    r.near(dev)
    open_panel(H, conn, dev, tab="tamper")
    for a, hold in (("ov_open", 1.0), ("ov_push", 3.0)):
        go(H, conn, t="hdev_act", pos=list(dev["a"]), a=a, ph="down", rid=5)
        real_advance(H, hold)
        go(H, conn, t="hdev_act", pos=list(dev["a"]), a=a, ph="up", rid=6)
    put_in(H, r.hive, dev, a_woman(H, "w_late"), 0)
    H.s.clock.t += P.FUSE_S + 1
    P.tick_fuses(r.D)
    check(not dev.get("broken") and dev["occ"][0] == "w_late" and "fuse" not in dev["ov"],
          "overload: someone put in during the fuse - the governor drops back, nothing breaks")
    # an occupied device never offers its overload (I-MS: break only empty)
    m = open_panel(H, conn, dev, tab="tamper")
    check(all(x[0] != "ready" for x in m["vals"]["seq.overload"]["st"]) and not any(
        a in ("ov_open", "ov_push") for a, _ in offers(H, conn).entries), "overload: never offered with anyone in it")
    # override: the fast safe stop and free, loud, the device left stopped
    r = Rig(kinds=("tk_orrery",))
    H = r.H
    dev = r.dev["tk_orrery"]
    r.near(dev)
    open_panel(H, conn, dev, focus=0, tab="held")
    nid = dev["occ"][0]
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="override", slot=0, ph="down", rid=5)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="override", slot=0, ph="cancel", rid=6)
    check(res["code"] == "cancelled" and not any(x[2] == "clatter" for x in H.s.npcs.noises) and dev["occ"][0] == nid
          and r.hive["alarm"] == 0.0, "override: a hold let go is heard by no one (no noisy hold: CONTROLS 2.8)")
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="override", slot=0, ph="down", rid=7)
    real_advance(H, 3.0)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="override", slot=0, ph="up", rid=8)
    clatters = [x for x in H.s.npcs.noises if x[2] == "clatter"]
    check(len(clatters) == 1, "override: one clatter, when the restraints spring (%d)" % len(clatters))
    check(res["code"] == "ok" and dev["occ"][0] is None and dev["st"].get("on") is False
          and abs(r.hive["alarm"] - 0.40) < 1e-9 and any(x[2] == "clatter" for x in H.s.npcs.noises)
          and (nid, "p") in H.freed, "override: a 3 s hold - her circuit closed at once, she is out, loud (+0.35 freed "
          "+0.05, a clatter), the device stopped until a Wright restarts it")
    rec = (dev.get("sab") or {}).get("override")
    check(rec and rec["by"] == "p" and rec["fx"] == "stop", "override: the stop is attributed to the player (F1(1))")
    # mass release (a tier of the ward, a sigil): every occupant freed
    r = Rig(kinds=("tk_ward",))
    H = r.H
    dev = r.dev["tk_ward"]
    r.near(dev)
    H.s.player.inv.add(I.make("hive_sigil", 1))
    m = open_panel(H, conn, dev, focus=0, tab="held")
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="tier0", ph="down", rid=9)
    real_advance(H, 3.0)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="tier0", ph="up", rid=10)
    check(res["code"] == "ok" and not any(dev["occ"]) and len(H.freed) == 10 and r.hive["alarm"] == 1.0,
          "mass release: a 3 s hold with a sigil frees all ten (the alarm at its cap)")


# ====================================================================== a break (CONTROLS 3.5, integration 3.9; verdict 2)
@guarded
def sec_break():
    with no_economy():
        _break()


def _break():
    """A break only empty, or with her circuit safe - checked at registration, at offer, at receipt, and after the
    effect by the monitor (a kind's own do that breaks the device round her is undone: the rogue 'breaks')."""
    conn = Conn("brk")
    r = Rig(kinds=("tk_brk", "tk_brk_safe"))
    H = r.H
    dev = r.dev["tk_brk"]
    r.near(dev)
    m = open_panel(H, conn, dev, tab="tamper")
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="crack", rid=1)
    check(m["vals"]["a.crack"] == {"en": False, "why": T.WHY["circuit"], "cd": 0.0} and res["code"] == "stale"
          and not dev.get("broken"), "break: never offered with her in it when the kind cannot say her circuit is safe "
          "(the default: only empty) %s" % m["vals"]["a.crack"])
    r.D.free_slot_by(r.hive, dev, 0, "u1")
    m = open_panel(H, conn, dev, tab="tamper")
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="crack", rid=2)
    check(m["vals"]["a.crack"]["en"] and res["code"] == "ok" and dev.get("broken") is True,
          "break: empty, offered and done (the device broken)")
    m = open_panel(H, conn, dev, tab="tamper")
    check(m["vals"]["a.crack"]["why"] == T.WHY["broken"] and not offers(H, conn).entries.get(("crack", None)),
          "break: a broken device offers it no more")
    # the kind's own word on her circuit: a break with her inside only while it is safe
    dev = r.dev["tk_brk_safe"]
    r.near(dev)
    m = open_panel(H, conn, dev, tab="tamper")
    check(not m["vals"]["a.crack"]["en"] and m["vals"]["a.crack"]["why"] == T.WHY["circuit"],
          "break: her circuit open (the kind says so) - not offered")
    _proc(dev)["closed"] = True
    m = open_panel(H, conn, dev, tab="tamper")
    _proc(dev)["closed"] = False                        # (the circuit opens again between the offer and the act)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="crack", rid=3)
    check(m["vals"]["a.crack"]["en"] and res["code"] == "precondition" and not dev.get("broken"),
          "break: judged again at receipt - her circuit opened meanwhile: precondition, nothing broken")
    _proc(dev)["closed"] = True
    m0 = P.MONOTONE.get(("tk_brk_safe", "crack"), 0)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="crack", rid=4)
    check(res["code"] == "ok" and dev.get("broken") is True and dev["occ"][0] and
          P.MONOTONE.get(("tk_brk_safe", "crack"), 0) == m0,
          "break: with her circuit safe the break stands with her inside (CONTROLS 3.5's 'after a safe release'), "
          "the monitor content")
    # a broken device offers only loot and release: her way out and what it holds, nothing that works it
    r = Rig(kinds=("tk_lab",))
    H = r.H
    dl = r.dev["tk_lab"]
    r.near(dl)
    dl["broken"] = True
    m = open_panel(H, conn, dl, focus=0, tab="held")
    v = m["vals"]
    check(v["a.soothe"]["why"] == T.WHY["broken"] and v["a.hum"]["why"] == T.WHY["broken"] and not v["a.speak"]["en"]
          and v["d.grip"]["why"] == T.WHY["broken"] and v["a.free"]["en"] and ("free", 0) in offers(H, conn).entries,
          "break: a broken device - no care verb, phrase or dial; free still offered")
    m = open_panel(H, conn, dl, focus=0, tab="machine")
    rows = m["vals"]["tray.take"]
    check(rows and rows[0]["en"] and m["vals"]["a.cell"]["why"] != T.WHY["broken"]
          and m["vals"]["a.latch"]["why"] == T.WHY["broken"] and m["vals"]["d.pace"]["why"] == T.WHY["broken"]
          and set(offers(H, conn).entries) == {("take", None)},
          "break: ... its tray still offered (loot), not its latch or its dials %s" % rows)
    m = open_panel(H, conn, dl, focus=0, tab="tamper")
    sab = [w for w in ("a.prise", "a.cap", "a.bleed") if m["vals"][w]["why"] != T.WHY["broken"]]
    steps = [x[0] for x in m["vals"]["seq.tamp"]["st"]]
    check(not sab and "ready" not in steps and set(offers(H, conn).entries) == {("sigil", None)},
          "break: ... and no sabotage, no step, no lock input - only the sigil's release %s %s" % (sab, steps))


# ====================================================================== items and the care reserve (CONTROLS 3.8, audit D3)
@guarded
def sec_items():
    with no_economy():
        _items()


def _items():
    r = Rig()
    H = r.H
    inv = H.s.player.inv
    dev = r.dev["tk_lab"]
    r.near(dev)
    conn = Conn("items")
    pos = list(dev["a"])
    m = open_panel(H, conn, dev, tab="machine")
    check(m["vals"]["a.cell"]["en"] is False and m["vals"]["a.cell"]["why"] == T.WHY["reserve"],
          "items D3: with no care reserve known, lumen loot is never offered")
    r.hive["eco"] = {"stock": {"gel": 10.0}, "reserve": {"lumen": 4.0, "gel": 1.0}, "debt": {}}
    r.hive["lumen"] = 5
    m = open_panel(H, conn, dev, tab="machine")
    res = go(H, conn, t="hdev_act", pos=pos, a="cell", rid=1)
    check(m["vals"]["a.cell"]["en"] and res["code"] == "ok" and inv.count("lumen_cell") == 1 and H.s.pushed_inv,
          "items D3: above the reserve (5 cells, 4 kept) a lumen cell is offered and taken into the pack")
    r.hive["lumen"] = 4
    m = open_panel(H, conn, dev, tab="machine")
    check(not m["vals"]["a.cell"]["en"], "items D3: at the reserve (4 cells, 4 kept) it is not offered")
    r.hive["lumen"] = 9
    r.hive["eco"]["debt"] = {"lumen": 0.5}
    m = open_panel(H, conn, dev, tab="machine")
    check(not m["vals"]["a.cell"]["en"], "items D3: nor while the hive owes a care debt in lumen")
    # a full pack keeps the item where it was
    r.hive["eco"]["debt"] = {}
    for i in range(inv.size):
        if inv.slots[i] is None:
            inv.slots[i] = I.make("stone_pickaxe", 1)
    open_panel(H, conn, dev, tab="machine")
    rack = dev["st"]["rack"]
    res = go(H, conn, t="hdev_act", pos=pos, a="take", arg=0, rid=2)
    check(res["code"] == "full" and res["text"] == "Your pack is full." and dev["st"]["rack"] == rack,
          "items: a full pack -> full, the rack untouched (the kind's own taking put back)")
    inv.slots[-1] = None
    open_panel(H, conn, dev, tab="machine")
    res = go(H, conn, t="hdev_act", pos=pos, a="take", arg=0, rid=3)
    check(res["code"] == "ok" and inv.count("chitin_plate") == 1 and dev["st"]["rack"] == rack - 1,
          "items: with room the plate is taken from the rack into the pack")
    res = go(H, conn, t="hdev_act", pos=pos, a="take", arg=5, rid=4)
    check(res["code"] in ("bad", "stale"), "items: a tray row that is not there -> %s" % res["code"])
    # needs: a metal tool (kept), metal or a plate (used up), food (chosen, used up)
    inv.slots = [None] * inv.size
    open_panel(H, conn, dev, tab="tamper")
    res = go(H, conn, t="hdev_act", pos=pos, a="prise", ph="down", rid=5)
    check(res["code"] == "need_item" and res["text"] == "You need a metal tool.", "items: no metal tool -> need_item")
    inv.add(I.make("iron_knife", 1))
    go(H, conn, t="hdev_act", pos=pos, a="prise", ph="down", rid=6)
    real_advance(H, 1.0)
    res = go(H, conn, t="hdev_act", pos=pos, a="prise", ph="up", rid=7)
    check(res["code"] == "ok" and inv.count("iron_knife") == 1, "items: a metal tool works the verb and is kept")
    inv.add(I.make("chitin_plate", 2))
    res = go(H, conn, t="hdev_act", pos=pos, a="cap", rid=8)
    check(res["code"] == "ok" and inv.count("chitin_plate") == 1 and inv.count("iron_knife") == 1,
          "items: metal or a plate - the plate is used up (stays in the bypass), the knife kept")
    open_panel(H, conn, dev, tab="held")
    v = P.values(H, r.hive, dev, 0, "held", H.devices)["a.feed"]
    check(("feed", None) not in offers(H, conn).entries and v["en"] is False and v["why"] == T.NEED["food"], "items: "
          "carrying no food, the feed verb has nothing to choose: not offered, and it says why (%s)" % v)
    inv.add(I.make("bread", 2))
    open_panel(H, conn, dev, tab="held")
    res0 = go(H, conn, t="hdev_act", pos=pos, a="feed", arg="apple", rid=9)
    res = go(H, conn, t="hdev_act", pos=pos, a="feed", arg="bread", rid=10)
    check(res0["code"] == "bad" and res["code"] == "ok" and inv.count("bread") == 1 and dev["st"]["fed"] == "bread",
          "items: food is chosen from what is carried (anything else is a bad argument) and used up")
    # a care verb that draws on the care stocks: offered only above the reserve
    dw = r.dev["tk_ward"]
    r.near(dw)
    r.hive["eco"] = {"stock": {"water": 1.5, "gel": 5.0}, "reserve": {"water": 1.0, "gel": 1.0}, "debt": {}}
    m = open_panel(H, conn, dw, tab="held")
    check(not m["vals"]["a.spouts"]["en"], "items: the spouts' water would dip under the reserve - not offered")
    r.hive["eco"]["stock"]["water"] = 4.0
    m = open_panel(H, conn, dw, tab="held")
    res = go(H, conn, t="hdev_act", pos=list(dw["a"]), a="spouts", rid=11)
    check(m["vals"]["a.spouts"]["en"] and res["code"] == "ok" and abs(r.hive["eco"]["stock"]["water"] - 3.0) < 1e-9
          and abs(r.hive["eco"]["stock"]["gel"] - 4.8) < 1e-9, "items: above it, offered, and drawn as a non-care "
          "consumer")
    # a loot verb declared by its effect key alone (integration 3.6's take:<item>:<n>) is held to the reserve too
    Verb = P.Verb

    class Cells(DV.Kind):
        kind = "tk_cells"
        label = "Test Cells"
        slots = 1

        def st0(self, dev):
            return {"on": True}

        def exposure(self, H, hive, dev, slot, n, sm):
            return {}
    Cells.controls = P.Controls(verbs=[Verb("tap", "loot", label="Tap a lumen cell", effect="take:lumen_cell:1"),
                                       Verb("cells", "loot", label="Take what is ready", effect="take:lumen_cell:n")])
    P.compile_controls(Cells, write_spec=False)
    DV.KINDS["tk_cells"] = Cells()
    try:
        r = Rig(kinds=("tk_cells",), lumen=2, eco={"stock": {}, "reserve": {"lumen": 2.0}, "debt": {}})
        H = r.H
        dc = r.dev["tk_cells"]
        r.near(dc)
        m = open_panel(H, conn, dc, tab="machine")
        at = (m["vals"]["a.tap"], m["vals"]["a.cells"], dict(offers(H, conn).entries))
        r.hive["lumen"] = 5
        m = open_panel(H, conn, dc, tab="machine")
        above = (m["vals"]["a.tap"]["en"], m["vals"]["a.cells"]["en"])
        check(at[0]["why"] == T.WHY["reserve"] and at[1]["why"] == T.WHY["reserve"] and not at[2] and above == (True, True)
              and P._res_of(Verb("x", "loot", effect="take:drip_flask:2")) == {"gel": 0.4, "water": 0.6},
              "items D3: a loot named by its take:<item>:<n> key alone is not offered at the reserve (n = every unit "
              "ready counts as one at least), offered above it")
    finally:
        DV.KINDS.pop("tk_cells", None)
    # an act the monitor undoes hands nothing over (verdict 5): the plate stays on the rack, the gem in the hoard, the
    # census and the ledger keep what they knew, the pack is untouched

    class Grab(DV.Kind):
        kind = "tk_grab"
        label = "Test Grab"
        slots = 1

        def st0(self, dev):
            return {"on": True, "rack": 3}

        def exposure(self, H, hive, dev, slot, n, sm):
            return {"pain": float(_proc(dev).get("pain", 0.1))}

        def do_grab(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["rack"] -= 1
            got = hive["vault_q"].pop(0)
            _proc(dev)["pain"] = 0.9                    # (the kind's bug: its loot hurts her)
            return P.Done(items=[{"k": "chitin_plate", "n": 1}, dict(got)])

        def do_smudge(self, H, hive, dev, slot, arg, by, conn):
            hive["census"]["b:1"]["dim"] = True
            hive["ledger"]["w_tk_grab_0"]["t"] = 0.0
            hive["alarm"] = 0.5
            _proc(dev)["pain"] = 0.9
            return None
    Grab.controls = P.Controls(verbs=[Verb("grab", "loot", label="Take a plate"),
                                      Verb("smudge", "sabotage", label="Smudge the count")], exposure=("pain",))
    P.compile_controls(Grab, write_spec=False)
    DV.KINDS["tk_grab"] = Grab()
    try:
        r = Rig(kinds=("tk_grab",), vault_q=[{"k": "ruby", "n": 1, "owner": "t1"}],
                census={"b:1": {"nid": "w_tk_grab_0", "dim": False, "t": 10.0}},
                ledger={"w_tk_grab_0": {"hb": 0.2, "t": 4000.0, "g": {"build": 0.5}}})
        H = r.H
        dg = r.dev["tk_grab"]
        r.near(dg)
        _proc(dg)                                       # (the stand-in's exposure makes its proc on the first read)
        known0 = json.dumps([r.hive[k] for k in ("vault_q", "census", "ledger", "alarm")], sort_keys=True)
        dev0 = json.dumps(dg, sort_keys=True)
        pack0 = [dict(s_) for s_ in H.s.player.inv.slots if s_]
        n_inv = H.s.pushed_inv
        open_panel(H, conn, dg, tab="machine")
        res = go(H, conn, t="hdev_act", pos=list(dg["a"]), a="grab", rid=20)
        open_panel(H, conn, dg, tab="tamper")
        res2 = go(H, conn, t="hdev_act", pos=list(dg["a"]), a="smudge", rid=21)
        check(res["code"] == "refused" and res2["code"] == "refused" and P.MONOTONE.get(("tk_grab", "grab"))
              and json.dumps(dg, sort_keys=True) == dev0 and [dict(s_) for s_ in H.s.player.inv.slots if s_] == pack0
              and H.s.pushed_inv == n_inv and json.dumps([r.hive[k] for k in ("vault_q", "census", "ledger", "alarm")],
                                                          sort_keys=True) == known0,
              "items: a loot the monitor undoes hands nothing over (the pack untouched, the rack and the hoard kept); a "
              "sabotage it undoes leaves the census, the ledger and the alarm as they were")
    finally:
        DV.KINDS.pop("tk_grab", None)


# ====================================================================== find (CONTROLS 2.11)
@guarded
def sec_find():
    r = Rig()
    H = r.H
    idx = H.s.npcs.index
    cz = {}
    names = ["Anna Vell", "Bryn Oake", "Élise Marr", "Mara Holt", "Tamsin Rook"] + ["Ada Mosse %d" % i for i in range(23)]
    for i, nm in enumerate(names):
        nid = "c%d" % i
        idx[nid] = {"id": nid, "name": nm, "town": "t1" if i % 2 else "t2", "kin": [], "partner": None}
        cz["b:h1:%d" % i] = {"nid": nid, "col": 0, "deck": 1 + i % 3, "dev": r.dev["tk_orrery"]["id"] if i < 3 else None,
                             "pos": [i, 60, 2 * i], "t": H.now() - 120.0, "dim": False}
    idx["c1"]["kin"] = ["c3"]                      # Bryn Oake's kin: Mara Holt
    idx["nobody"] = {"id": "nobody", "name": "Anna Banded-Not", "town": "t1"}
    r.hive["census"] = cz
    dev = r.dev["tk_census"]
    r.near(dev)
    conn = Conn("find")
    m = open_panel(H, conn, dev, tab="find")
    check(m["tab"] == "find" and any(w["type"] == "find" for t in m["tabs"] for w in t["kids"]),
          "find: a census kind has the Find tab")

    def find(q_, by="name", page=0, rid=1):
        n0 = len(H.s.sent)
        res = go(H, conn, t="hdev_find", pos=list(dev["a"]), q=q_, by=by, page=page, rid=rid)
        f = [x for c, x in H.s.sent[n0:] if c is conn and x["t"] == "hdev_found"]
        return res, (f[-1] if f else None)
    res, f = find("a")
    check(res["code"] == "precondition" and res["text"] == "Type at least two letters." and f is None,
          "find: one letter -> 'Type at least two letters.'")
    real_advance(H, 1.0)
    before = refused_total()
    res, f = find("x" * 33, rid=2)
    res2, _ = find("ab\x00", rid=3)
    check(res["code"] == "bad" and res2["code"] == "bad" and refused_total() == before + 2,
          "find: too long or unprintable -> bad, counted")
    real_advance(H, 1.0)
    res, f = find("elise", rid=4)
    check(f and f["total"] == 1 and f["rows"][0]["name"] == "Élise Marr" and f["rows"][0]["band"] == "b:h1:2",
          "find: case and accents folded ('elise' finds Élise)")
    res, f = find("Anna", rid=5)
    check(f and f["total"] == 1, "find: only what the bands report - a woman without a band is not found")
    res, f = find("mara", by="kin", rid=6)
    check(f and f["total"] == 1 and f["rows"][0]["name"] == "Bryn Oake" and f["rows"][0]["note"] == "kin of Mara Holt",
          "find: the kin of a name ('kin of Mara Holt')")
    real_advance(H, 1.0)
    res, f = find("mosse", page=2, rid=7)
    check(f and f["total"] == 23 and f["pages"] == 3 and len(f["rows"]) == 3 and f["page"] == 2,
          "find: ten a page, sorted by name (23 rows: page 3 holds 3)")
    res, f = find("ma", rid=8)
    held = [r_ for r_ in f["rows"] if r_["acts"] == ["dim"]]
    free = [r_ for r_ in f["rows"] if r_["acts"] == ["silence"]]
    ent = offers(H, conn).entries
    check(held and free and ("dim", None) in ent and ent[("dim", None)].data == frozenset(x["band"] for x in held),
          "find: each row offers the row verbs its state allows (dim for a held woman, silence for one not held)")
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="dim", arg=held[0]["band"], rid=9)
    res2 = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="dim", arg="b:h1:999", rid=10)
    check(res["code"] == "ok" and cz[held[0]["band"]]["dim"] and res2["code"] == "bad",
          "find: a row verb acts on a row of the page only (another band: bad)")
    real_advance(H, 1.0)
    codes = [find("mosse", rid=20 + i)[0]["code"] for i in range(5)]
    check(codes == ["ok", "ok", "ok", "ok", "busy"], "find: at most four a real second (%s)" % codes)


# ====================================================================== presets (CONTROLS 2.12)
@guarded
def sec_presets():
    r = Rig()
    H = r.H
    p = H.s.player
    dev = r.dev["tk_orrery"]
    r.near(dev)
    conn = Conn("pre")
    m = open_panel(H, conn, dev)
    names = [x["name"] for x in m["presets"]]
    check(names == ["Hive", "Garnet", "Smoked"] and all(x["builtin"] for x in m["presets"]),
          "presets: the kind's built-in presets in the spec %s" % names)

    def pre(op, name=None, **kw):
        P.on_message(r.D, conn, dict({"t": "hdev_preset", "pos": list(dev["a"]), "op": op, "name": name}, **kw))
        return last(H, conn, "hdev_presets")
    pre("load", "Garnet")
    check(dev["cfg"]["ring"] == "#6a2030" and dev["cfg"]["spoke"] == 0.5, "presets: load a built-in")
    m = pre("save", "Mine")
    check(p.hdev_presets["tk_orrery"]["Mine"]["ring"] == "#6a2030" and any(x["name"] == "Mine" and not x["builtin"]
                                                                        for x in m["list"]),
          "presets: save the current looks under a name of her own")
    clear(H)
    pre("save", "Hive")
    note = last(H, conn, "notify")
    check(note and note["text"] == "That name belongs to a built-in preset." and "Hive" not in p.hdev_presets["tk_orrery"],
          "presets: a built-in name is refused")
    for i in range(10):
        pre("save", "P%d" % i)
    check(len(p.hdev_presets["tk_orrery"]) == 8, "presets: at most 8 a kind")
    clear(H)
    pre("save", " ")
    check(last(H, conn, "notify")["text"] == T.TEXT["preset_name"], "presets: a name of 1-24 printable characters")
    pre("reset")
    check(dev["cfg"] == PM.cos_default(P.compiled("tk_orrery").cos_fields), "presets: reset puts every field back")
    pre("load", "Mine")
    check(dev["cfg"]["ring"] == "#6a2030", "presets: load her own")
    # beyond 9 m nothing but a delete is heard: looks, presets, a focus (integration 3.4: 9 m to act and to stay)
    cfg0 = copy.deepcopy(dev["cfg"])
    mine0 = copy.deepcopy(p.hdev_presets["tk_orrery"])
    r.H.s.player.pos = [dev["a"][0] + 20.5, 61.0, 0.5]
    clear(H)
    P.on_message(r.D, conn, {"t": "hdev_cfg", "pos": list(dev["a"]), "cfg": {"ring": "#101010"}, "final": True})
    pre("reset")
    pre("load", "Smoked")
    pre("save", "Far")
    P.on_message(r.D, conn, {"t": "hdev_focus", "pos": list(dev["a"]), "slot": 0, "tab": "machine"})
    check(dev["cfg"] == cfg0 and p.hdev_presets["tk_orrery"] == mine0 and not msgs(H, conn),
          "presets: from 20 m away a look, a preset (reset, load, save) and a focus are ignored, nothing answered")
    r.near(dev)
    r.H.s.player.pos = [500.0, 61.0, 0.5]
    P.on_message(r.D, conn, {"t": "hdev_preset", "pos": ["junk"], "op": "delete", "name": "Mine", "kind": "tk_orrery"})
    check("Mine" not in p.hdev_presets["tk_orrery"], "presets: delete needs no device and no distance")
    store = {"tk_orrery": dict(p.hdev_presets["tk_orrery"])}
    for i in range(7):
        store["tk_lab%d" % i] = {}
    p.hdev_presets = {"tk_orrery": store["tk_orrery"], "tk_lab": {"L%d" % i: {} for i in range(8)},
                      "tk_ward": {"W%d" % i: {} for i in range(8)}, "frame": {"F%d" % i: {} for i in range(8)},
                      "berth": {"B%d" % i: {} for i in range(8)}, "cradle": {"C%d" % i: {} for i in range(8)},
                      "loom": {"O%d" % i: {} for i in range(8)}, "organ": {"G%d" % i: {} for i in range(8)}}
    total = sum(len(v) for v in p.hdev_presets.values())
    r.near(dev)
    p.hdev_presets["tk_orrery"].pop("P0", None)
    clear(H)
    pre("save", "Over")
    check(total >= 63 and ("Over" not in p.hdev_presets["tk_orrery"] or total < 64),
          "presets: 64 in all (%d kept)" % total)
    junk = {"tk_orrery": {"Ok": {"ring": "#ABCDEF", "nope": 1, "spoke": 9}, "Hive": {}, "": {}, "x" * 30: {}, "Bad\x00": {}},
            "no_such_kind": {"A": {}}, 5: {"A": {}}, "frame": "junk", "tk_lab": {("t%d" % i): {} for i in range(12)}}
    c = P.clean_hdev_presets(junk)
    check(set(c) == {"tk_orrery", "tk_lab"} and list(c["tk_orrery"]) == ["Ok"] and c["tk_orrery"]["Ok"]["ring"] == "#abcdef"
          and c["tk_orrery"]["Ok"]["spoke"] == 1.0 and "nope" not in c["tk_orrery"]["Ok"] and len(c["tk_lab"]) == 8,
          "presets: clean_hdev_presets - unknown kinds, built-in and bad names dropped, 8 a kind, cfg cleaned")


# ====================================================================== the Looks (audit 2 #4) and I-QUIET
@guarded
def sec_looks():
    r = Rig()
    H = r.H
    conn = Conn("looks")
    for kd, dev in r.dev.items():
        r.near(dev)
        m = open_panel(H, conn, dev)
        keys = [f["k"] for f in m["cos"]]
        check(keys[:len(P.LOOKS_KEYS)] == list(P.LOOKS_KEYS) and set(P.LOOKS_KEYS) <= set(m["cfg"]),
              "Looks: %s has the common Looks first (%s)" % (kd, ", ".join(P.LOOKS_KEYS)))
    lab = P.compiled("tk_lab")
    check(dict((f["k"], f["def"]) for f in lab.cos_fields)["lk_hue"] == "#2f7a52",
          "Looks: a kind sets its own defaults over the common ones")
    for c_ in P.LOOKS_COMMON:
        if c_.ctype == "range" and ("pulse" in c_.k or c_.unit == "Hz"):
            check(c_.hi <= 2.0, "Looks: %s at most 2 Hz (the light rule)" % c_.k)
        if any(w in c_.label.lower() for w in ("sound", "hum", "volume")):
            check("(what you hear)" in c_.label, "Looks: %s is what the player hears" % c_.k)
    dev = r.dev["tk_orrery"]
    r.near(dev)
    n = H.s.npcs.active[dev["occ"][0]]
    before_hive = json.dumps({k: v for k, v in r.hive.items() if k != "devices"}, sort_keys=True, default=str)
    before_dev = {k: copy.deepcopy(v) for k, v in dev.items() if k not in ("cfg", "v")}
    before_her = json.dumps({k: n.d.get(k) for k in ("ahold", "med")}, sort_keys=True, default=str)
    body0 = DV.body_mark(n.body)
    P.on_message(r.D, conn, {"t": "hdev_cfg", "pos": list(dev["a"]), "final": True,
                             "cfg": {"lk_light": 0.2, "ring": "#FFFFFF", "lk_pulse": 9.0, "lk_hum": 0.0, "junk": 1,
                                     "lk_hue": "red"}})
    cfg = dev["cfg"]
    check(cfg["lk_light"] == 0.2 and cfg["ring"] == "#ffffff" and cfg["lk_pulse"] == 2.0 and cfg["lk_hum"] == 0.0
          and "junk" not in cfg and cfg["lk_hue"] == "#5dff8a", "Looks: hdev_cfg cleans to the declared keys - colours "
          "lowercased, the pulse capped at 2 Hz, junk dropped, a bad colour kept")
    check(json.dumps({k: v for k, v in r.hive.items() if k != "devices"}, sort_keys=True, default=str) == before_hive
          and {k: v for k, v in dev.items() if k not in ("cfg", "v")} == before_dev
          and json.dumps({k: n.d.get(k) for k in ("ahold", "med")}, sort_keys=True, default=str) == before_her
          and DV.body_mark(n.body) == body0, "I-QUIET: the Looks change dev['cfg'] alone - not the hive, the device's "
          "state, her hold, her med or her body")
    big = {"k%d" % i: 1 for i in range(33)}
    big["ring"] = "#000000"
    cfg0 = dict(dev["cfg"])
    P.on_message(r.D, conn, {"t": "hdev_cfg", "pos": list(dev["a"]), "cfg": big})
    check(dev["cfg"] == cfg0, "Looks: a message of more than 32 keys changes nothing")


# ====================================================================== the 14 v1 kinds, and the legacy adapter
def old_press():
    """A kind of its own v1 hooks and no table (what every kind was before CONTROLS 4.4): the legacy adapter's."""
    class OldPress(DV.Kind):
        kind = "tk_v1press"
        label = "Old Press"
        slots = 1
        harsh = {"on": "up", "flow": "up"}
        verbs = {"free": "release", "halt": "sabotage", "draw_more": "sabotage", "restart": "hive"}

        def st0(self, dev):
            return {"on": True, "flow": 0.5}

        def fields(self, H, hive, dev):
            return [{"k": "glow", "type": "color", "label": "Press glow", "value": ((dev or {}).get("cfg") or {}).get("glow", "#5dff8a")}]

        def vitals(self, H, dev, slot, n, sm):
            return {"pressed": 0.25}

        def actions(self, H, hive, dev, viewer):
            return [{"a": "halt", "label": "Halt the press", "enabled": dev["st"].get("on", True)},
                    {"a": "draw_more", "label": "Draw more"}, {"a": "restart", "label": "Set it going"}]

        def act(self, H, hive, dev, a, slot, by, conn):
            if a != "halt":
                return False
            dev["st"]["on"] = False
            dev["st"]["flow"] = 0.9                    # (the kind's bug: its halt opened the flow the harsh way)
            return True
    return OldPress()


V1 = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat", "rest",
      "nexus")


@guarded
def sec_v1_tables():
    """The 14 v1 kinds on panel v2 (CONTROLS 4.4): each opens every tab of its panel, offers nothing its table does not
    declare for a player, and says the reason of all it does not offer."""
    H = fake_h()
    hive = a_hive(H)
    conn = Conn("v1")
    for i, kd in enumerate(V1):
        k = DV.KINDS[kd]
        C = P.compiled(k)
        if not check(C is not None and not C.legacy, "v1 on v2: %s has a table of its own" % kd):
            continue
        dev = a_device(H, hive, kd, i=i + 1, slots=int(k.slots or 1) if k.holds else 0, a=[i * 2, 60, 0])
        if k.holds:
            put_in(H, hive, dev, a_woman(H, "w_v1_" + kd), 0)
        H.s.player.pos = [dev["a"][0] + 0.5, 61.0, 1.5]
        m = open_panel(H, conn, dev)
        offered, silent = set(), []
        for tab in [t["id"] for t in m["tabs"]]:
            m2 = open_panel(H, conn, dev, tab=tab)
            offered |= {a for a, _ in offers(H, conn).entries}
            for w, v in (m2.get("vals") or {}).items():
                if isinstance(v, dict) and v.get("en") is False and not v.get("why"):
                    silent.append(w)
        players = {a for a, c in C.classes.items() if c != "hive"} | {"free"}
        check(m["pv"] == 2 and m["sig"] and offered <= players and not silent
              and set(P.LOOKS_KEYS) <= set(m["cfg"]),
              "v1 on v2: %s, its own table, offering %s%s" % (kd, sorted(offered), "" if not silent else " - and no reason for %s" % silent))


# ====================================================================== the legacy adapter (CONTROLS 2.16)
@guarded
def sec_legacy():
    H = fake_h()
    hive = a_hive(H)
    conn = Conn("legacy")
    DV.KINDS["tk_v1press"] = old_press()
    try:
        dev = a_device(H, hive, "tk_v1press", i=1, slots=1, a=[0, 60, 0])
        put_in(H, hive, dev, a_woman(H, "w_v1_old"), 0)
        H.s.player.pos = [dev["a"][0] + 0.5, 61.0, 1.5]
        m = open_panel(H, conn, dev, tab="looks")
        offered = set()
        for tab in [t["id"] for t in m["tabs"]]:
            open_panel(H, conn, dev, tab=tab)
            offered |= {a for a, _ in offers(H, conn).entries}
        check(m["pv"] == 2 and m["sig"] and offered == {"free", "halt"} and "glow" in [f["k"] for f in m["cos"]]
              and set(P.LOOKS_KEYS) <= set(m["cfg"]),
              "legacy: a kind with no table opens a v2 panel from its hooks, offering only %s; its own field is a cosmetic"
              % sorted(offered))
        open_panel(H, conn, dev, tab="tamper")
        res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="halt", rid=1)
        check(res and res["code"] == "ok" and dev["st"].get("on") is False, "legacy: its halt works through the engine "
              "(wave 0's act and guard)")
        open_panel(H, conn, dev, tab="tamper")
        res2 = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="halt", rid=2)
        res3 = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="restart", rid=3)
        check(res2["code"] == "stale" and res3["code"] == "refused", "legacy: once halted it is not offered again; the "
              "hive's own lever is refused (%s, %s)" % (res2["code"], res3["code"]))
        open_panel(H, conn, dev, focus=0, tab="held")
        nid = dev["occ"][0]
        res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="free", slot=0, rid=4)
        check(res and res["code"] == "ok" and dev["occ"][0] is None and (nid, "p") in H.freed,
              "legacy: free her through the engine")
    finally:
        DV.KINDS.pop("tk_v1press", None)

    # wave 0's guard round a v1 kind's own act is kept (Devices._act_kept): a halt that also opened a harsh lever
    DV.KINDS["tk_v1press"] = old_press()
    try:
        dv = a_device(H, hive, "tk_v1press", i=40, slots=1, a=[60, 60, 0])
        put_in(H, hive, dv, a_woman(H, "w_v1_press"), 0)
        H.s.player.pos = [dv["a"][0] + 0.5, 61.0, 1.5]
        open_panel(H, conn, dv, tab="tamper")
        offered = {a for a, _ in offers(H, conn).entries}
        g0 = sum(n for (kd, hook, what), n in DV.GUARDED.items() if kd == "tk_v1press" and what == "st.flow")
        res = go(H, conn, t="hdev_act", pos=list(dv["a"]), a="halt", rid=7)
        g1 = sum(n for (kd, hook, what), n in DV.GUARDED.items() if kd == "tk_v1press" and what == "st.flow")
        check("draw_more" not in offered and res and res["code"] == "ok" and dv["st"]["on"] is False
              and dv["st"]["flow"] == 0.5 and g1 == g0 + 1,
              "legacy: wave 0's guard round a v1 act is kept - the halt stands, the harsh lever it also moved is put "
              "back (flow %s) and counted; a v1 verb named for harm is never offered %s" % (dv["st"]["flow"], offered))
    finally:
        DV.KINDS.pop("tk_v1press", None)


# ====================================================================== phrases and taps (CONTROLS 2.14)
@guarded
def sec_phrases():
    r = Rig()
    H = r.H
    dev = r.dev["tk_lab"]
    r.near(dev)
    conn = Conn("phr")
    pos = list(dev["a"])
    m = open_panel(H, conn, dev, focus=0, tab="held")
    w = [x for t in m["tabs"] for x in t["kids"] if x["w"] == "a.speak"][0]
    check([i["label"] for i in w["items"]] == [T.PHRASES[k] for k in ("help", "hold", "name")],
          "phrases: the fixed list from panel_text (never free text)")
    res = go(H, conn, t="hdev_act", pos=pos, a="speak", slot=0, arg="help", rid=1)
    n = r.women[("tk_lab", 0)]
    check(res["code"] == "ok" and n.d["ahold"].get("phrase_ev") == "help", "phrases: heard as her next tick's event")
    res = go(H, conn, t="hdev_act", pos=pos, a="speak", slot=0, arg="hold", rid=2)
    check(res["code"] == "cooldown" and 59.0 <= res["need"] <= 60.0, "phrases: 60 clock s before the next (%s)" % res)
    res = go(H, conn, t="hdev_act", pos=pos, a="speak", slot=0, arg="Let me out", rid=3)
    check(res["code"] == "bad", "phrases: words not on the list are a bad argument")
    # the cooldown is the device's (2.14), not the place's: her neighbour is not spoken to in the same second
    n1 = r.women[("tk_lab", 1)]
    open_panel(H, conn, dev, focus=1, tab="held")
    res = go(H, conn, t="hdev_act", pos=pos, a="speak", slot=1, arg="name", rid=4)
    check(res["code"] == "cooldown" and n1.d["ahold"].get("phrase_ev") is None,
          "phrases: 60 clock s at the device - the woman beside her in the same second -> cooldown (%s)" % res["code"])
    H.s.clock.t += P.PHRASE_CD
    res = go(H, conn, t="hdev_act", pos=pos, a="speak", slot=1, arg="name", rid=5)
    check(res["code"] == "ok" and n1.d["ahold"].get("phrase_ev") == "name", "phrases: ... and a minute later she hears")
    open_panel(H, conn, dev, focus=0, tab="held")
    codes = [go(H, conn, t="hdev_act", pos=pos, a="tap", slot=0, arg="hope", rid=10 + i)["code"] for i in range(2)]
    check(codes == ["ok", "cooldown"] and n.d["ahold"].get("tap_ev") == "hope",
          "taps: the table gave no cooldown - the framework's 60 clock s holds (%s)" % codes)
    C = P.compiled("tk_lab")
    check((C.verbs["tap"].cd, C.verbs["tap"].cap_gh, C.verbs["speak"].cd, C.verbs["speak"].cap_gh) == (60.0, 2, 60.0, 6),
          "phrases: every phrase and tap verb gets CONTROLS 2.14's 60 clock s and 6 a game hour, a stricter table keeps "
          "its own (the tap's cap of 2)")

    # a verb's hourly cap (here a care verb's, with no cooldown): at most its cap a game hour, then not offered
    class Capd(DV.Kind):
        kind = "tk_capd"
        label = "Test Lamps"
        slots = 1

        def st0(self, dev):
            return {"on": True}

        def exposure(self, H, hive, dev, slot, n, sm):
            return {}

        def do_calm(self, H, hive, dev, slot, arg, by, conn):
            dev["st"]["calm"] = dev["st"].get("calm", 0) + 1
            return None
    Capd.controls = P.Controls(verbs=[P.Verb("calm", "care", label="Dim the lamps", cap_gh=2),
                                      P.Verb("murmur", "care", on="slot", label="Murmur", fx="phrase",
                                             arg=P.ArgSpec.keys("help")),
                                      P.Verb("hush", "care", on="slot", label="Hush", fx="phrase", cd=120.0,
                                             cap_gh=3, arg=P.ArgSpec.keys("hold"))])
    Cc = P.compile_controls(Capd, write_spec=False)
    DV.KINDS["tk_capd"] = Capd()
    try:
        r2 = Rig(kinds=("tk_capd",))
        dc = r2.dev["tk_capd"]
        r2.near(dc)
        open_panel(r2.H, conn, dc, tab="held")
        codes = [go(r2.H, conn, t="hdev_act", pos=list(dc["a"]), a="calm", rid=20 + i)["code"] for i in range(2)]
        m = open_panel(r2.H, conn, dc, tab="held")
        res = go(r2.H, conn, t="hdev_act", pos=list(dc["a"]), a="calm", rid=23)
        r2.H.s.clock.t += GH + 1
        m2 = open_panel(r2.H, conn, dc, tab="held")
        check(codes == ["ok", "ok"] and res["code"] == "stale" and m["vals"]["a.calm"]["why"] == T.WHY["cap"]
              and m2["vals"]["a.calm"]["en"] and dc["st"]["calm"] == 2,
              "caps: at most its cap a game hour, then not offered until the hour has passed")
        check((Cc.verbs["murmur"].cd, Cc.verbs["murmur"].cap_gh, Cc.verbs["hush"].cd, Cc.verbs["hush"].cap_gh)
              == (60.0, 6, 120.0, 3), "phrases: a phrase verb with no limits of its own gets 60 s and 6 a game hour; "
              "a stricter one keeps its 120 s and 3")
    finally:
        DV.KINDS.pop("tk_capd", None)
    del H.s.npcs.active[n.id]
    m = open_panel(H, conn, dev, focus=0, tab="held")
    check(m["vals"]["a.speak"]["en"] is False and m["vals"]["a.speak"]["why"] == "She is beyond your sight.",
          "phrases: out of the world she cannot hear you")


# ====================================================================== the klines loader (plan 0.3)
@guarded
def sec_klines():
    tmp = tempfile.mkdtemp(prefix="klines_")
    try:
        pkg = os.path.join(tmp, "tk_klines")
        os.makedirs(pkg)
        with open(os.path.join(pkg, "__init__.py"), "w") as f:
            f.write("KINDS = ('tk_lab',)\n")
        with open(os.path.join(pkg, "tk_lab.py"), "w") as f:
            f.write("DONE = {('tk_lab', 'hum'): 'The hum falls away.'}\n"
                    "LOG = {('tk_lab', 'cool'): 'The coils cooled to {c} C'}\n")
        sys.path.insert(0, tmp)
        got = T.load_klines(package="tk_klines")
        check(got == ("tk_lab",) and T.DONE[("tk_lab", "hum")] == "The hum falls away."
              and T.log_text("tk_lab", "cool", {"c": 31.5}) == "The coils cooled to 31.5 C",
              "klines: a kind's DONE and LOG merged from its text module")
        r = Rig(kinds=("tk_lab",))
        dev = r.dev["tk_lab"]
        r.near(dev)
        conn = Conn("kl")
        open_panel(r.H, conn, dev, tab="held")
        dev["st"]["hum"] = 1
        open_panel(r.H, conn, dev, tab="held")
        res = go(r.H, conn, t="hdev_act", pos=list(dev["a"]), a="hum", rid=1)
        check(res["code"] == "ok" and res["text"] == "The hum falls away.", "klines: an act answers with its kind's line")
        for i, (body, what) in enumerate((("DONE = {('other', 'hum'): 'x'}", "a key of another kind"),
                                          ("LOG = {('tk_lab', 'x'): 'bad {a.b}'}", "a template field that is no name"),
                                          ("DONE = {('tk_lab', 'x'): 'two\\nlines'}", "two lines"))):
            name = "tk_klines_bad%d" % i
            os.makedirs(os.path.join(tmp, name))
            with open(os.path.join(tmp, name, "__init__.py"), "w") as f:
                f.write("KINDS = ('tk_lab',)\n")
            with open(os.path.join(tmp, name, "tk_lab.py"), "w") as f:
                f.write(body + "\n")
            try:
                T.load_klines(package=name)
                check(False, "klines: %s is refused" % what)
            except ValueError:
                check(True, "klines: %s is refused" % what)
        check(T.load_klines(package="tk_no_such_klines") == (), "klines: no package yet -> nothing loaded")
        # at import every kind is loaded for itself: a bad module costs its own kind its words, never the game its start
        for name, bad in (("tk_klines_each0", "DONE = {('other', 'hum'): 'x'}"), ("tk_klines_each1", "DONE = {"), ("tk_klines_each2", "raise RuntimeError('no')")):
            os.makedirs(os.path.join(tmp, name))
            for fn, body in (("__init__", "KINDS = ('tk_bad', 'tk_lab')"), ("tk_bad", bad), ("tk_lab", "DONE = {('tk_lab', 'hum'): '%s'}" % name)):
                with open(os.path.join(tmp, name, fn + ".py"), "w") as f:
                    f.write(body + "\n")
            said = io.StringIO()
            with contextlib.redirect_stderr(said):
                got = T.load_each(package=name)
            check(got == ("tk_lab",) and T.DONE[("tk_lab", "hum")] == name and "'tk_bad' goes without its own panel words" in said.getvalue(),
                  "klines: one bad module (%s) costs its own kind its words and no other" % bad)
        check(T.load_each(package="tk_no_such_klines") == (), "klines: no package at all -> nothing, and no error")
    finally:
        sys.path.remove(tmp) if tmp in sys.path else None
        shutil.rmtree(tmp, ignore_errors=True)


# ====================================================================== live values and the panel's life (CONTROLS 2.2, 2.6)
@guarded
def sec_live():
    with no_economy():
        _live()


def _live():
    r = Rig()
    H = r.H
    r.hive["eco"] = {"stock": {"haem": 5.0}, "reserve": {"haem": 1.0}, "debt": {}}
    dev = r.dev["tk_orrery"]
    conn = Conn("live")
    H.s.player.pos = [dev["a"][0] + 7.5, 61.0, 0.5]
    clear(H)
    P.on_message(r.D, conn, {"t": "hdev_open", "pos": list(dev["a"])})
    check(last(H, conn, "hdev_open") is None and last(H, conn, "notify")["text"] == "Step closer to it.",
          "life: beyond 7 m it does not open ('Step closer to it.')")
    r.near(dev)
    m = open_panel(H, conn, dev)
    check(m["pv"] == 2 and m["refresh"] is False and m["alien"]["g"] == PM.glyph_word("Morauveth-Ulm")
          and m["alien"]["g"] == [103, 18] and m["slots"] == 1 and m["tab"] == "held",
          "life: hdev_open pv 2, the alien name in glyphs ([103, 18], CONTROLS 2.13)")
    clear(H)
    P.tick_live(r.D, force=True)
    check(last(H, conn, "hdev_live") is None, "live: nothing changed - nothing sent")
    H.s.npcs.active[dev["occ"][0]].body.hr = 131.0
    P.tick_live(r.D, force=True)
    lv = last(H, conn, "hdev_live")
    check(lv and set(lv["vals"]) == {"vit"} and lv["vals"]["vit"]["hr"] == 131 and lv["sig"] == m["sig"],
          "live: only what changed (her pulse) %s" % (lv and sorted(lv["vals"])))
    clear(H)
    P.tick_live(r.D)
    check(last(H, conn, "hdev_live") is None, "live: at most every 0.5 real s")
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="dial", arg=["gov", 0.6], rid=1)
    lv0 = last(H, conn, "hdev_live")
    clear(H)
    P.on_message(r.D, conn, {"t": "hdev_focus", "pos": list(dev["a"]), "slot": 0, "tab": "hive"})
    lv = last(H, conn, "hdev_live")
    log_ = (lv or {}).get("vals", {}).get("log")
    check(lv0 is not None and set(lv0["vals"]) >= {"d.gov", "draw"}, "live: at once after an act, its consequences")
    first = (log_ or {}).get("all") or []
    clear(H)
    r.D.pv2.t_live = -1e9
    P.log(r.D, dev, "floor", hb=11.0)
    P.tick_live(r.D, force=True)
    lv = last(H, conn, "hdev_live")
    log_ = (lv or {}).get("vals", {}).get("log")
    check(first and first[-1]["text"] == "A dial was turned down to 0.6" and first[-1]["g"] == PM.glyph_line("dial", [0.6])
          and lv is not None and log_ and list(log_) == ["add"] and len(log_["add"]) == 1
          and log_["add"][0]["text"] == "The draw stopped at her floor (Hb 11)"
          and log_["add"][0]["g"] == PM.glyph_line("floor", [11.0]),
          "live: the telemetry - in glyphs with its translation - whole when the Hive tab shows, then only what is new "
          "%s" % (log_,))
    clear(H)
    P.on_message(r.D, conn, {"t": "hdev_focus", "pos": list(dev["a"]), "slot": 0, "tab": "machine"})
    lv = last(H, conn, "hdev_live")
    check(lv and lv["tab"] == "machine" and "rings" in lv["vals"] and ("flask", None) in offers(H, conn).entries
          and ("clamp", 0) not in offers(H, conn).entries, "live: hdev_focus to another tab - its values, its offers")
    P.on_message(r.D, conn, {"t": "hdev_focus", "pos": list(dev["a"]), "slot": 7, "tab": "nope"})
    P.on_message(r.D, conn, {"t": "hdev_focus", "pos": list(dev["a"]), "slot": "x", "tab": 5})
    check(offers(H, conn).tab == "machine" and offers(H, conn).focus == 0,
          "live: a focus on a place or tab that does not exist keeps the view")
    for _ in range(3):
        real_advance(H, 1.0)
        P.tick_live(r.D, force=True)
    lv = last(H, conn, "hdev_live")
    check(r.D.traces.get(dev["id"]) and (lv is None or "spin" not in lv["vals"] or "add" in lv["vals"]["spin"]),
          "live: the sparkline samples while the player is near, sent as additions")
    dev["slots"] = 2
    dev["occ"].append(None)
    clear(H)
    P.tick_live(r.D, force=True)
    m2 = last(H, conn, "hdev_open")
    check(m2 and m2["refresh"] is True and m2["sig"] != m["sig"] and m2["tab"] == "machine",
          "life: a new structure -> hdev_open again (refresh), the tab kept")
    clear(H)
    P.on_message(r.D, conn, {"t": "hdev_close", "pos": list(dev["a"])})
    check(id(conn) not in r.D.offers and id(conn) not in r.D.panels, "life: hdev_close drops the offers")
    H.s.player.pos = [dev["a"][0] + 8.5, 61.0, 0.5]
    m3 = P.send_open(r.D, conn, tuple(dev["a"]), reopen=True)
    H.s.player.pos = [dev["a"][0] + 9.8, 61.0, 0.5]
    clear(H)
    m4 = P.send_open(r.D, conn, tuple(dev["a"]), reopen=True)
    check(m3 is not None and m3["refresh"] is True and m4 is None and last(H, conn, "hdev_close") is not None,
          "life: a reopen after a reconnect from 8.5 m is answered; from past 9 m the browser is told to close")
    r.near(dev)
    open_panel(H, conn, dev)
    H.s.player.body.alive = False
    clear(H)
    P.tick_live(r.D, force=True)
    H.s.player.body.alive = True
    check(last(H, conn, "hdev_close") is not None and id(conn) not in r.D.panels, "life: death closes the panel")
    open_panel(H, conn, dev)
    del r.hive["devices"][dev["id"]]
    r.D.index_hive(r.hive)
    clear(H)
    P.tick_live(r.D, force=True)
    check(last(H, conn, "hdev_close") is not None, "life: the device gone closes the panel")


# ====================================================================== panel_text
@guarded
def sec_text():
    check(T.describe("frame").startswith("An upright ribcage"), "text: a v1 kind's describe line is its KindSpec row's")
    check(T.FAIL_WORDS["blood"] == "blood loss" and T.held_words(80) == "1 h 36 min" and T.held_words(-1) == "-"
          and T.ago_words(10) == "12 min ago", "text: fail words and game time in words")
    check(set(T.RESULT) == {"ok", "holding", "cancelled", "stale", "bad", "refused", "precondition", "hold_short",
                            "need_item", "cooldown", "wrong", "locked_out", "nothing", "full", "busy"}
          and T.COUNTED == {"stale", "bad", "refused"}, "text: the fifteen result codes, three counted (CONTROLS 2.7)")
    check(T.render("x {a} {b}", {"a": 1.25}) == "x 1.25 -" and T.render("{a}", {"a": "{b}"}) == "{b}",
          "text: a template renders plainly (a missing field a dash, a value never formatted again)")
    try:
        T.fields_of("bad {a.b}")
        check(False, "text: a template's field must be a plain name")
    except ValueError:
        check(True, "text: a template's field must be a plain name")


# ====================================================================== value sources (CONTROLS 2.5, integration 3.4)
@guarded
def sec_sources():
    with no_economy():
        _sources()


def _sources():
    r = Rig(kinds=("tk_orrery",))
    H = r.H
    dev = r.dev["tk_orrery"]
    nid = dev["occ"][0]
    n = H.s.npcs.active[nid]
    r.hive["eco"] = {"line": {"sap": 0.62, "heat": [0.1, 0.5, 0.9]}, "stock": {"haem": 4.5}, "study": {"reflex": 0.3},
                     "power": {"bank": [0.25, 0.8, 0.8], "lumen_f": 0.5}, "shift": "day"}
    r.hive["ledger"] = {nid: {"hb": 0.7}}
    r.hive["census"] = {"b1": {"nid": nid}, "b2": {"nid": "x"}}
    r.hive["lumen"] = 3
    dev["tray"] = {"haem": 2}
    dev["proc"]["state"] = "turning"
    dev["deck"] = 2
    n.mind.stress = 0.42
    C = P.compiled("tk_orrery")
    c = P.Ctx(H, r.hive, dev, DV.KINDS["tk_orrery"], C, 0, r.D)
    want = {"st.fl": 2, "pr.state": "turning", "s.bowl_ml": 40.0, "p.gov": 1.0, "tray.haem": 2, "med.hb": 0.02,
            "med.tone": 0.8, "vit.stress": 0.42, "vit.blood": 1.0, "ah.end_t": n.d["ahold"]["end_t"],
            "line.sap": 0.62, "line.heat@deck": 0.5, "stock.haem": 4.5, "stock.lumen": 3.5, "study.reflex": 0.3,
            "ledger.hb": 0.7, "census": 2, "hive.alarm": 0.0, "hive.power": 0.8, "hive.band": "full",
            "hive.shift": "day", "dev.held": 1, "now": H.now(), "'word'": "word", "1.5": 1.5,
            "pm:hb_gdl(med.hb)": PM.hb_gdl(0.02), "pm:orrery_proj(p.gov, med.hb, s.ml, s.cap, ah.end_t, now).left_s":
            PM.orrery_proj(1.0, 0.02, 60.0, 290.0, n.d["ahold"]["end_t"], H.now())["left_s"]}
    bad = {}
    for src, v in want.items():
        got = P.compile_src(src, C, "tk_orrery", "test")(c)
        if got != v and not (isinstance(v, float) and isinstance(got, float) and abs(got - v) < 1e-9):
            bad[src] = got
    check(not bad, "sources: every kind of value source reads its record (%d sources) %s" % (len(want), bad))
    dev["deck"] = 1
    check(P.compile_src("hive.band", C, "tk_orrery", "t")(c) == "shed" and P.power_at(r.hive, dev) == 0.25,
          "sources: the deck's own bank and band (deck 1: 0.25, shed)")
    out = P.Ctx(H, r.hive, dev, DV.KINDS["tk_orrery"], C, 0, r.D)
    del H.s.npcs.active[nid]
    out = P.Ctx(H, r.hive, dev, DV.KINDS["tk_orrery"], C, 0, r.D)
    check(P.compile_src("vit.hr", C, "tk_orrery", "t")(out) is None and
          P.compile_src("med.hb", C, "tk_orrery", "t")(out) == 0.02, "sources: out of the world her vitals are unknown "
          "(a dash), her med read from the index")
    for junk in ("st", "vit.nope", "p.nope", "hive.nope", "line.sap@moon", "fn:Bad", "pm:open()", "x.y"):
        try:
            P.compile_src(junk, C, "tk_orrery", "test")
            check(False, "sources: %r is refused" % junk)
        except P.TableError:
            pass
    check(True, "sources: unknown sources are refused at compile time")
    check(P.q(float("nan")) is None and P.q([1.234, float("inf")], 1) == [1.2, None] and P.q({"a": 2.0 ** 60}) ==
          {"a": 2.0 ** 60} and P.q(2 ** 60) is None and P.q(object()) is None,
          "sources: values are JSON-safe (NaN and Infinity a dash, quantised)")


# ====================================================================== with the economy (WP-05), when it is in the tree
@guarded
def sec_economy():
    try:
        from sentient.hollow import economy as ECO
    except ImportError:
        print("skip sec_economy: no economy module in this tree yet (WP-05) - the engine reads the records itself")
        return
    P._ECO[:] = []
    check(P._eco() is ECO, "economy: the engine finds the economy module")
    r = Rig(kinds=("tk_lab", "tk_orrery"))
    H = r.H
    ECO.init_eco(r.hive)
    dev = r.dev["tk_lab"]
    dev["deck"] = 2
    r.hive["eco"]["power"]["bank"][1] = 0.2
    r.hive["eco"]["power"]["band"][1] = "shed"
    C = P.compiled("tk_lab")
    c = P.Ctx(H, r.hive, dev, DV.KINDS["tk_lab"], C, 0, r.D)
    check(P.compile_src("hive.power", C, "tk_lab", "t")(c) == ECO.power_at(r.hive, dev) == 0.2 and
          P.compile_src("hive.band", C, "tk_lab", "t")(c) == ECO.band(r.hive, dev) == "shed",
          "economy: hive.power and hive.band read the device's deck bank through the economy (F-7)")
    r.near(dev)
    conn = Conn("eco")
    reserve = ECO.reserve_of(r.hive, "lumen")
    r.hive["lumen"] = int(math.ceil(reserve)) + 3
    r.hive["eco"]["power"]["lumen_f"] = 0.0
    m = open_panel(H, conn, dev, tab="machine")
    n0 = ECO.stock_of(r.hive, "lumen")
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="cell", rid=1)
    check(m["vals"]["a.cell"]["en"] and res["code"] == "ok" and H.s.player.inv.count("lumen_cell") == 1
          and abs(ECO.stock_of(r.hive, "lumen") - (n0 - 1)) < 1e-9,
          "economy D3: above the economy's care reserve (%.2f cells) a cell is offered and taken from the battery "
          "through ECO.take_loot" % reserve)
    r.hive["lumen"] = int(math.floor(reserve))
    r.hive["eco"]["power"]["lumen_f"] = max(0.0, reserve - r.hive["lumen"])
    m = open_panel(H, conn, dev, tab="machine")
    check(not m["vals"]["a.cell"]["en"] and m["vals"]["a.cell"]["why"] == T.WHY["reserve"],
          "economy D3: at the economy's reserve it is not offered")
    open_panel(H, conn, dev, tab="tamper")
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="step1", rid=2)
    dev["st"]["vent"] = 1
    P.tick_live(r.D, force=True)
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="step2", ph="down", rid=3)
    real_advance(H, 2.0)
    res = go(H, conn, t="hdev_act", pos=list(dev["a"]), a="step2", ph="up", rid=4)
    tags = r.hive["eco"].get("sab") or {}
    check(res["code"] == "ok" and (dev.get("sab") or {}).get("step2", {}).get("by") == "p" and
          any(isinstance(v, dict) and v.get("by") == "p" for v in tags.values()),
          "economy F1(1): a line sabotage through ECO.sabotage - the device's record and the economy's tag both "
          "name the player %s" % sorted(tags))


# ====================================================================== junk messages, and a save and reload mid-session
@guarded
def sec_junk():
    r = Rig()
    H = r.H
    reports = []
    orig = P.errors.report
    P.errors.report = lambda *a, **kw: reports.append(a)
    try:
        rng = random.Random(9090)
        junk = [None, True, 0, -1, 7, 1e308, float("nan"), float("inf"), "", "x" * 500, "help", "gov", [], [None],
                [1, 2, 3], ["gov"], ["gov", "x"], {}, {"a": 1}, [[1]], b"x", (1,), "hdev_act", "-1", "0", 2 ** 70]
        verbs = ["drain_more", "restart", "unjam", "", None, 5, ["clamp"], "clamp", "dial", "override", "free", "pick",
                 "speak", "ov_push", "flask", "dim"]
        types = list(P.PANEL_MESSAGES) + ["hdev_nope", None, 3]
        conn = Conn("junk")
        dev_list = list(r.dev.values())
        before = {k: json.dumps(d, sort_keys=True, default=str) for k, d in r.dev.items()}
        n = 0
        for i in range(2500):
            dev = rng.choice(dev_list)
            r.near(dev)
            if i % 50 == 0:
                open_panel(H, conn, dev, focus=rng.choice([0, 1, None]), tab=rng.choice(["held", "tamper", "machine"]))
            m = {"t": rng.choice(types), "pos": rng.choice([list(dev["a"]), list(dev["a"]), "x", [1], None,
                                                           [dev["a"][0], dev["a"][1], dev["a"][2], 9]])}
            for k in ("a", "slot", "arg", "ph", "rid", "cfg", "op", "name", "q", "by", "page", "focus", "tab", "final",
                      "reopen", "kind"):
                if rng.random() < 0.5:
                    m[k] = rng.choice(verbs) if k == "a" else rng.choice(junk)
            if m.get("t") == "hdev_act" and m.get("a") in ("clamp", "dial", "override", "free", "pick", "speak",
                                                         "ov_push", "flask", "dim"):
                m["ph"] = rng.choice(junk[:12])         # (a real verb only ever with a junk phase: nothing may act)
                if m["ph"] in ("tap", "down", "up", "cancel"):
                    m["ph"] = 3
            try:
                P.on_message(r.D, conn, m)
            except Exception as e:
                reports.append(("escaped", repr(e)))
            n += 1
        after = {k: json.dumps(d, sort_keys=True, default=str) for k, d in r.dev.items()}
        changed = [k for k in before if json.loads(before[k]).get("occ") != json.loads(after[k]).get("occ")]
    finally:
        P.errors.report = orig
    check(not reports, "junk: %d junk messages of every type - no exception, nothing reported %s" % (n, reports[:2]))
    check(not changed and r.hive["alarm"] == 0.0 and not r.H.freed,
          "junk: nobody freed or put in, no alarm, by junk (%s)" % changed)


@guarded
def sec_reload():
    r = Rig()
    H = r.H
    dev = r.dev["tk_lab"]
    r.near(dev)
    conn = Conn("save")
    open_panel(H, conn, dev, focus=0, tab="machine")
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="dial", arg=["pace", 0.6], rid=1)
    open_panel(H, conn, dev, tab="tamper")
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="step1", rid=2)
    pat = P.lock_answer(r.hive, dev, P.compiled("tk_lab").locks["grille"])
    go(H, conn, t="hdev_act", pos=list(dev["a"]), a="pick", arg=[(pat[0] + 1) % 6, pat[1], pat[2]], rid=3)
    dc = r.dev["tk_census"]
    r.near(dc)
    open_panel(H, conn, dc, tab="tamper")
    for a, hold in (("ov_open", 1.0), ("ov_push", 3.0)):
        go(H, conn, t="hdev_act", pos=list(dc["a"]), a=a, ph="down", rid=4)
        real_advance(H, hold)
        go(H, conn, t="hdev_act", pos=list(dc["a"]), a=a, ph="up", rid=5)
    saved = json.loads(json.dumps(r.hive))
    check(saved["devices"][dev["id"]]["p"]["pace"] == 0.6 and "step1" in saved["devices"][dev["id"]]["sab"]
          and saved["devices"][dc["id"]]["ov"]["fuse"], "reload: the dials, the sabotage records and an overload in "
          "progress are plain JSON in the device record")
    H2 = fake_h()
    H2.s.clock.t = H.s.clock.t
    hive2 = saved
    H2.hives[hive2["id"]] = hive2
    H2.devices.index_hive(hive2)
    for (kd, i), n in r.women.items():
        H2.s.npcs.active[n.id] = n
        H2.s.npcs.index[n.id] = H.s.npcs.index[n.id]
    d2 = hive2["devices"][dev["id"]]
    H2.s.player.pos = list(H.s.player.pos)
    H2.s.player.pos = [d2["a"][0] + 0.5, 61.0, 1.5]
    c2 = Conn("load")
    m = open_panel(H2, c2, d2, tab="tamper")
    check(m["sig"] == P.struct(P.compiled("tk_lab"), 3, None).sig and P.dial(d2, "pace") == 0.6
          and m["vals"]["lk.grille"]["tries"] == 0, "reload: the panel opens on the same sig, the dial kept, the lock's "
          "tries (runtime) reset")
    dc2 = hive2["devices"][dc["id"]]
    H2.s.player.pos = [dc2["a"][0] + 0.5, 61.0, 1.5]
    open_panel(H2, c2, dc2, tab="tamper")
    H2.s.clock.t += P.FUSE_S + 1
    P.tick_live(H2.devices, force=True)
    check(dc2.get("broken"), "reload: an overload's fuse burning at the save ends after the load")


# ====================================================================== WP-21: the panel wired into devices.py
def _mgr(name):
    """A HollowManager method run on the stand-in manager (the method's own code on the stand-in's state)."""
    from sentient.hollow.manager import HollowManager
    f = getattr(HollowManager, name)
    return lambda H, *a, **kw: f(H, *a, **kw)


class _RxLog:
    calls = []


def _rx_kinds():
    """Two stand-in kinds for the RX rule and the session clock: a drawer that keeps some of her blood in its bowl while
    she is in it and gives it back by its give_back (a session of two game hours: its session_s hook), and a rogue
    whose give_back takes blood instead (the framework holds it to the marks)."""
    class TkRx(DV.Kind):
        kind = "tk_rx"
        label = "Test Drawer"
        noun = "the test drawer"
        slots = 2
        verbs = {"free": "release"}
        eased = []

        def st0(self, dev):
            return {"bowl": [0.0] * int(dev.get("slots", 1) or 1)}

        def session_s(self, H, hive, dev, slot, med):
            return 2.0 * GH

        def tick(self, H, hive, dev, slot, n, ah, dtc, now):
            ml = min(0.2 * dtc, max(0.0, n.body.blood - 0.85 * n.body.blood_max))
            n.body.blood -= ml
            dev["st"]["bowl"][slot] += ml
            return []

        def ease(self, H, hive, dev, slot, n, ah, dtc, now):
            TkRx.eased.append((n.id, round(dtc, 2)))
            return []

        def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
            sm.setdefault("med", {})
            sm["med"]["rx_bg"] = round(sm["med"].get("rx_bg", 0.0) + dtc, 3)
            return None

        def give_back(self, H, hive, dev, slot, nid, n):
            ml = dev["st"]["bowl"][slot]
            dev["st"]["bowl"][slot] = 0.0
            _RxLog.calls.append(("give_back", nid, round(ml, 3), n is not None))
            if n is not None:
                n.body.blood = min(n.body.blood_max, n.body.blood + ml)
            return ml

        def on_free(self, H, hive, dev, slot, nid, n, by, how):
            _RxLog.calls.append(("on_free", nid, how))

    class TkRxRogue(TkRx):
        kind = "tk_rx_rogue"
        noun = "the rogue drawer"

        def give_back(self, H, hive, dev, slot, nid, n):
            _RxLog.calls.append(("give_back", nid, 0.0, n is not None))
            if n is not None:
                n.body.blood -= 300.0                   # (a kind's bug: it takes instead of giving back)
            return 0.0

    class TkRxRogueFree(TkRx):
        kind = "tk_rx_rogue_free"
        noun = "the rogue latch"

        def on_free(self, H, hive, dev, slot, nid, n, by, how):
            _RxLog.calls.append(("on_free", nid, how))
            if n is not None:                           # (a kind's bug in its leftovers: a parting jolt)
                n.body.blood -= 200.0
                DV.ache(n.body, "head", 0.6, add=True)
                n.body.effects.append(["sedation", 0.5, 90.0])
                n.body.consciousness = 0.3
                n.body.nausea = 0.5                     # (... and it leaves her sick, parched, hungry and spent)
                n.body.thirst = min(1.0, n.body.thirst + 0.3)
                n.body.hunger = min(1.0, n.body.hunger + 0.3)
                n.body.energy *= 0.5
                n.body.stamina *= 0.5
    _rx_kinds.rogue_free = TkRxRogueFree
    return TkRx, TkRxRogue


class _kinds_registered:
    """Test kinds registered through devices.register for the length of a section, then taken out again."""

    def __init__(self, *classes):
        self.classes = classes

    def __enter__(self):
        for c in self.classes:
            DV.register(c)
        return self

    def __exit__(self, *a):
        for c in self.classes:
            DV.KINDS.pop(c.kind, None)
        return False


@guarded
def sec_door():
    """The seven panel messages through the manager's door and Devices.on_message; Devices.step, push and send_panel
    reach the engine; wave 0's verb_refusal keeps its first three steps, read from the v2 offers."""
    from sentient.hollow.manager import HollowManager
    want = ("hdev_open", "hdev_focus", "hdev_act", "hdev_cfg", "hdev_preset", "hdev_find", "hdev_close")
    check(tuple(HollowManager.PANEL_MESSAGES) == want and set(want) <= set(P.PANEL_MESSAGES),
          "the door: the manager passes the seven panel messages on to devices (%s)" % (HollowManager.PANEL_MESSAGES,))
    r = Rig()
    H, D = r.H, r.D
    on = _mgr("on_message")
    dev = r.dev["tk_orrery"]
    r.near(dev)
    conn = Conn("door")

    def via(**m):
        n0 = len(H.s.sent)
        on(H, conn, m)
        return [x for c, x in H.s.sent[n0:] if c is conn]
    got = via(t="hdev_open", pos=list(dev["a"]), focus=0, tab="held")
    op = [x for x in got if x.get("t") == "hdev_open"]
    off = D.offers.get(id(conn))
    check(op and op[-1].get("pv") == P.PV and op[-1].get("sig") == P.struct(P.compiled("tk_orrery"), 1, None).sig
          and isinstance(off, P.Offer) and off.anchor == tuple(dev["a"]),
          "hdev_open through the manager: the v2 spec (pv %d, the table's sig), its offers kept" % P.PV)
    via(t="hdev_focus", pos=list(dev["a"]), slot=0, tab="machine")
    off2 = D.offers.get(id(conn))
    check(isinstance(off2, P.Offer) and off2.tab == "machine",
          "hdev_focus through the manager: the view moved to the Machine tab (%s)" % getattr(off2, "tab", None))
    got = via(t="hdev_act", pos=list(dev["a"]), a="pump_harder", slot=0, rid=11)
    res = [x for x in got if x.get("t") == "hdev_result"]
    check(res and res[-1].get("rid") == 11 and not res[-1].get("ok") and res[-1].get("code") == "refused",
          "hdev_act through the manager: an undeclared verb answered refused (%s)" % (res[-1].get("code") if res else None))
    via(t="hdev_cfg", pos=list(dev["a"]), cfg={"ring": "#203040"}, final=True)
    check(dev["cfg"].get("ring") == "#203040", "hdev_cfg through the manager: the cosmetic set (%s)" % dev["cfg"])
    got = via(t="hdev_preset", pos=list(dev["a"]), op="save", name="Door")
    check(any(x.get("t") == "hdev_presets" for x in got)
          and "Door" in ((getattr(H.s.player, "hdev_presets", None) or {}).get("tk_orrery") or {}),
          "hdev_preset through the manager: saved among the player's own presets")
    dc = r.dev["tk_census"]
    r.near(dc)
    via(t="hdev_open", pos=list(dc["a"]), tab="find")
    got = via(t="hdev_find", pos=list(dc["a"]), q="Ad", by="name", page=0, rid=12)
    check(any(x.get("t") == "hdev_found" and x.get("rid") == 12 for x in got), "hdev_find through the manager: answered")
    via(t="hdev_close", pos=list(dc["a"]))
    check(id(conn) not in D.panels, "hdev_close through the manager: the panel closed")
    # Devices.step paces the engine's live tick; push and send_panel reach it
    r.near(dev)
    via(t="hdev_open", pos=list(dev["a"]), focus=0, tab="held")
    _place_st(dev, 0)["bowl_ml"] = 120.0
    clear(H)
    H.s.tick_n += 20
    D.step(0.05)
    check(msgs(H, conn, "hdev_live"), "Devices.step runs the panel's live tick: the changed bowl goes out (hdev_live)")
    _place_st(dev, 0)["bowl_ml"] = 80.0
    clear(H)
    D.push(dev["id"])
    check(msgs(H, conn, "hdev_live"), "Devices.push reaches the open panel at once (panel.on_push)")
    clear(H)
    D.send_panel(conn, dev["a"])
    sp = last(H, conn, "hdev_open")
    check(sp is not None and sp.get("pv") == P.PV, "Devices.send_panel sends the v2 panel again (panel.send_open)")
    clear(H)
    D.open_panel(conn, dev["a"], focus=0, tab="held")
    check(last(H, conn, "hdev_open") is not None and D.panel_spec(r.hive, dev).get("pv") == P.PV,
          "Devices.open_panel and panel_spec: the engine's spec (pv %d)" % P.PV)
    # wave 0's verb_refusal: its first three steps on the v2 offers
    k = DV.KINDS["tk_orrery"]
    c2 = Conn("vr")
    why = [D.verb_refusal(c2, dev, k, "pump_harder", 0), D.verb_refusal(c2, dev, k, "clamp", 0)]
    r.near(dev)
    open_panel(H, c2, dev, focus=0, tab="machine")
    why.append(D.verb_refusal(c2, dev, k, "clamp", 0))
    open_panel(H, c2, dev, focus=0, tab="held")
    why.append(D.verb_refusal(c2, dev, k, "clamp", 0))
    check(why == ["not a declared player's verb", "no panel of this device open", "not offered", None],
          "verb_refusal keeps wave 0's first three steps on the v2 offers: not declared, no panel, not offered (another "
          "tab's) - then passed on to the engine (%s)" % why)


@guarded
def sec_register():
    """devices.register (CONTROLS 6.1): a table compiled at registration, a bad one refused (the kind not registered); a
    v1 kind's player's verb named for harm demoted to the hive's own; the kind's own bg held to the session clock."""
    from sentient.hollow import panel as PP

    class TkGood(DV.Kind):
        kind = "tk_reg_good"
        slots = 1

        def do_hush(self, H, hive, dev, slot, arg, by, conn):
            return None
    TkGood.controls = PP.Controls(tabs={"held": [PP.Wd.note("n", "Note", src="st.x")]},
                                  verbs=[PP.Verb("hush", "care", on="slot", label="Hush her")])

    class TkBad(DV.Kind):
        kind = "tk_reg_bad"
        slots = 1
    TkBad.controls = PP.Controls(tabs={"held": [PP.Wd.note("n", "Note", src="st.x")]},
                                 verbs=[PP.Verb("drain_more", "care", on="slot", label="More")])

    class TkV1(DV.Kind):
        kind = "tk_reg_v1"
        slots = 1
        verbs = {"free": "release", "pump_harder": "care", "halt": "sabotage", "look": "info"}

        def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
            return None
    try:
        DV.register(TkGood)
        kg = DV.KINDS.get("tk_reg_good")
        check(kg is not None and P.compiled("tk_reg_good") is not None and kg.verbs.get("hush") == "care",
              "register: a v2 table compiled at registration, the kind's verbs derived from it (%s)"
              % (getattr(kg, "verbs", None),))
        bad = None
        try:
            DV.register(TkBad)
        except P.TableError as e:
            bad = str(e)
        check(bad and "drain_more" in bad and "tk_reg_bad" not in DV.KINDS,
              "register: a table with a player's verb named for harm is refused, the kind not registered (%s)"
              % (bad or "")[:90])
        DV.register(TkV1)
        kv = DV.KINDS["tk_reg_v1"]
        check(kv.verbs.get("pump_harder") == DV.HIVE_VERB and kv.verbs.get("free") == "release"
              and kv.verbs.get("halt") == "sabotage",
              "register: a v1 kind's player's verb named for harm becomes the hive's own (%s)" % kv.verbs)
        bg = type(kv).__dict__.get("bg")
        inner = getattr(bg, "__wrapped__", None)
        check(getattr(bg, "_session", False) and callable(inner) and not getattr(inner, "_session", False),
              "register: the kind's own bg held to the session clock (devices._session_bg, wrapped once)")
        # a bg inherited from a base that was never registered (a family's shared procedure), and Kind's own no-op:
        # held all the same - her procedure stops at her end, then the bound (verdict finding 8)
        class _FamilyBase(DV.Kind):
            slots = 1

            def session_s(self, H, hive, dev, slot, med):
                return 1.0 * GH

            def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
                sm.setdefault("med", {})["ran"] = round(sm["med"].get("ran", 0.0) + dtc, 3)

        class TkChild(_FamilyBase):
            kind = "tk_reg_child"

        class TkPlain(DV.Kind):
            kind = "tk_reg_plain"
            slots = 1

            def session_s(self, H, hive, dev, slot, med):
                return 1.0 * GH
        DV.register(TkChild)
        DV.register(TkPlain)
        outs = []
        for kd in ("tk_reg_child", "tk_reg_plain"):
            sm = {"taken": {"dev": "d1", "slot": 0, "end_t": 100.0, "stage": "held"}, "med": {}}
            seen = []

            class _D:
                def session_out_bg(self, hive, dev, slot, nid, sm_, now):
                    seen.append(round(now, 1))

            class _H:
                devices = _D()
            DV.KINDS[kd].bg(_H(), {"id": "h"}, {"id": "d1", "kind": kd, "occ": ["w1"], "slots": 1}, 0, "w1", sm,
                            400.0, 400.0)
            outs.append((kd, getattr(type(DV.KINDS[kd]).__dict__.get("bg"), "_session", False),
                         sm["med"].get("ran"), seen))
        check(outs[0][1:] == (True, 100.0, [400.0]) and outs[1][1:] == (True, None, [400.0])
              and not getattr(DV.Kind.__dict__.get("bg"), "_session", False) and not hasattr(_FamilyBase.bg, "_session"),
              "register: a bg inherited from an unregistered base runs only up to her end (100 of 400 s) and Kind's own "
              "no-op is held too - the session's end then judged out of the world (%s); Kind and the base untouched"
              % (outs,))
        game = [kd for kd in DV.KINDS if type(DV.KINDS[kd]).__module__.startswith("sentient.")]
        loose = [kd for kd in game if not getattr(type(DV.KINDS[kd]).bg, "_session", False)]
        check(len(game) >= 14 and not loose,
              "register: every one of the game's %d registered kinds' bg (its own, inherited or Kind's) is held to the "
              "session clock (%s; this suite's stand-ins enter KINDS directly)" % (len(game), loose or "all"))
    finally:
        for kd in ("tk_reg_good", "tk_reg_bad", "tk_reg_v1", "tk_reg_child", "tk_reg_plain"):
            DV.KINDS.pop(kd, None)


def _out_of_world(H, hive, dev, n, slot):
    """Held out of the world (her record and the index only), as put_record leaves her."""
    d = json.loads(json.dumps(n.d))
    H.s.npcs.active.pop(n.id, None)
    H.s.npcs.records[n.id] = d
    why = H.devices.put_record(n.id, dev["id"], slot, by="u1")
    return why


def _held_steps(H, n, secs, steps=1):
    """The held update as the game runs it: the full update every other tick (devices.update_held's halves), so two
    ticks a step of `secs` clock s - as long as she is held."""
    for _ in range(steps):
        for _half in range(2):
            if not n.d.get("ahold"):
                return
            H.s.tick_n += 1
            H.s.clock.t += secs / 2.0
            H.devices.update_held(n, secs / 2.0, secs / 100.0, H.now())


@guarded
def sec_rx():
    """The RX rule (integration F-2, audit D4): on every way out of a device but death the kind's give_back runs first,
    then its on_free; her body no worse after the release than before it (I-RX) - a rogue give_back that takes is put
    back; out of the world give_back runs with her record; death gives nothing back."""
    TkRx, TkRxRogue = _rx_kinds()
    TkRxRogueFree = _rx_kinds.rogue_free
    with _kinds_registered(TkRx, TkRxRogue, TkRxRogueFree):
        hows = ("freed", "rescued", "admin", "power", "gone", "escape", "floor", "bound", "transfer", "death")
        rows = []
        for kind in ("tk_rx", "tk_rx_rogue", "tk_rx_rogue_free"):
            for how in hows:
                r = Rig(kinds=(), fill=False)
                H, D, hive = r.H, r.D, r.hive
                dev = a_device(H, hive, kind, i=1, slots=2)
                dev2 = a_device(H, hive, kind, i=2, slots=2, a=[12, 60, 0])
                n = a_woman(H, "w_%s_%s" % (kind, how))
                n.next_perceive = 1e18                  # (held still: the stand-in perceives nothing)
                ah = put_in(H, hive, dev, n, 0)
                n.body.blood -= 150.0
                dev["st"]["bowl"][0] = 150.0
                r.near(dev)
                b0 = DV.body_mark(n.body)
                blood0 = n.body.blood
                _RxLog.calls[:] = []
                now = H.now()
                if how == "freed":
                    D.free_slot_by(hive, dev, 0, H.s.player.id, Conn("rx"))
                elif how == "rescued":
                    D.free_slot_by(hive, dev, 0, "n_rescuer")
                elif how == "floor":
                    D._let_out(n, DV.KINDS[kind], hive, dev, ah, "blood", now, lethal=True)
                elif how == "bound":
                    ah["end_t"] = round(now - DV.HELD_BOUND - 5.0, 1)
                    real_rel = D.release

                    def rel(n_, why_, *a_, **kw_):
                        marks.append(DV.body_mark(n_.body))   # (her body as the bound lets her go)
                        return real_rel(n_, why_, *a_, **kw_)
                    marks = []
                    D.release = rel
                    try:
                        _held_steps(H, n, 1.0, 3)
                    finally:
                        del D.release
                    b0 = marks[0] if marks else b0
                elif how == "transfer":
                    D.transfer(n, dev2["id"], 0)
                elif how == "death":
                    n.body.alive = False
                    D.release(n, "death")
                else:
                    D.release(n, how)
                out = not (dev["occ"][0] == n.id)
                gb = [c for c in _RxLog.calls if c[0] == "give_back" and c[1] == n.id]
                of = [c for c in _RxLog.calls if c[0] == "on_free" and c[1] == n.id]
                order = [c[0] for c in _RxLog.calls if c[1] == n.id]
                worse = [] if how == "death" else DV.body_worse(b0, n.body)   # (every field: vitals, wounds, pain,
                                                                               #  timed effects, her condition,
                                                                               #  consciousness)
                rows.append((kind, how, out, len(gb), len(of), order[:2], round(n.body.blood - blood0, 1), worse,
                             DV.body_mark(n.body) is not None and b0 is not None))
        bad = []
        for kind, how, out, ngb, nof, order, dblood, worse, _ in rows:
            if not out:
                bad.append((kind, how, "not out"))
            elif how == "death":
                if ngb != 0 or nof != 1:
                    bad.append((kind, how, "death: give_back %d, on_free %d" % (ngb, nof)))
            elif ngb != 1 or nof != 1 or order != ["give_back", "on_free"]:
                bad.append((kind, how, "give_back %d, on_free %d, order %s" % (ngb, nof, order)))
            elif worse:
                bad.append((kind, how, "worse %s (%+.1f ml)" % (worse, dblood)))
        check(not bad, "I-RX: give_back then on_free on every way out but death (%s), death gives nothing back; her body "
              "no worse after the release in any field (devices.body_worse: vitals, wounds, pain, timed effects, her "
              "condition, consciousness) - the drawer's 150 ml returned, the rogue's taking and the rogue latch's parting "
              "jolt (blood, head pain, sedation, consciousness, nausea, thirst, hunger, energy, stamina) put back (%s)"
              % (", ".join(hows[:-1]), bad[:4] or [(k_, h_, d_) for k_, h_, _, _, _, _, d_, _, _ in rows
                                                if h_ in ("freed", "bound")]))
        g = [k_ for k_ in DV.GUARDED if "tk_rx_rogue" in str(k_[0])] if isinstance(DV.GUARDED, dict) else []
        gf = sorted(set(k_[2] for k_ in DV.GUARDED if str(k_[0]) == "tk_rx_rogue_free")) \
            if isinstance(DV.GUARDED, dict) else []
        check(g and {"blood", "pain", "sedation", "consciousness", "nausea", "thirst", "hunger", "energy",
                     "stamina"} <= set(gf),
              "I-RX: the rogue's give_back and the rogue latch's on_free counted in devices.GUARDED, the kinds' bugs "
              "(%s; the latch's: %s)" % (g[:2], gf))
        # out of the world: release_record runs give_back (with her record) and on_free
        r = Rig(kinds=(), fill=False)
        H, D, hive = r.H, r.D, r.hive
        dev = a_device(H, hive, "tk_rx", i=1, slots=2)
        n = a_woman(H, "w_rx_out")
        why = _out_of_world(H, hive, dev, n, 0)
        dev["st"]["bowl"][0] = 90.0
        _RxLog.calls[:] = []
        D.release_record(n.id, "admin")
        calls = [c for c in _RxLog.calls if c[1] == n.id]
        check(why is None and dev["occ"][0] is None and [c[0] for c in calls] == ["give_back", "on_free"]
              and calls[0][2] == 90.0 and calls[0][3] is False,
              "I-RX out of the world: release_record gives back (90 ml, her record) then on_free (%s, %s)" % (why, calls))
    # a crowned worker freed through her loom's or her wheel's release (decisions.md, Dec 19, WP-21a's amendment):
    # the crown comes off with her quietly - inert, into the player's pack, her belief let go - and no field of her
    # body is worse: no head pain, no sedation, no faint, no crown's scar; the alarm the release's own (0.35, once)
    import hollowstand as HS
    rows = []
    for kind in ("loom", "dynamo"):
        H = HS.stand_h()
        if not hasattr(H.s.npcs, "entity_pos"):
            H.s.npcs.entity_pos = lambda nid: None      # (the stand-in's people: where the hive's minds look)
        hive = HS.v2_hive(H, kinds=())
        dev = HS.device(H, hive, kind, deck=3 if kind == "dynamo" else 1, i=901)
        w = HS.woman(H, "rx_cr_%s" % kind, seed=7)
        a_ = dev["a"]
        w.pos = [a_[0] + 0.5, a_[1], a_[2] - 0.5]
        H.s.npcs.active[w.id] = w
        why = H.devices.put(w, dev["id"], 0, by="a1", how="crown")
        crowned = bool(w.d.get("crown"))
        cap = w.d.setdefault("captive", {})
        cap["b"] = 0.95
        hive["alarm"] = 0.0
        m0 = DV.body_mark(w.body)
        told = []
        H.on_freed = lambda hv, nid, by, dv=None, level=0.35: told.append((nid, level)) or \
            AL.raise_alarm(H, hv, "freed", level, by, nid=nid)
        H.devices.free_slot_by(hive, dev, 0, H.s.player.id, Conn("rxc"))
        pack = H.s.player.inv
        inv = json.dumps(pack.to_json() if hasattr(pack, "to_json") else getattr(pack, "slots", []), default=str)
        sc = w.d.get("hollow_scar") or {}
        rows.append((kind, why, crowned, dev["occ"][0] is None, bool(w.d.get("crown")), DV.body_worse(m0, w.body),
                     "thrall_crown" in inv, round(float(hive.get("alarm", 0.0)), 3), len(told),
                     "crown" in (sc.get("kinds") or []), round(float(cap.get("b", 1.0)), 2)))
    bad = [r_ for r_ in rows if not (r_[1] is None and r_[2] and r_[3] and not r_[4] and not r_[5] and r_[6]
                                     and abs(r_[7] - 0.35) < 1e-6 and r_[8] == 1 and not r_[9] and r_[10] <= 0.45)]
    check(not bad, "I-RX, a crowned worker freed through her loom's and her wheel's release: the crown off with her "
          "quietly (into the player's pack, her belief let go), her body no worse in any field, no crown's scar, the "
          "alarm the release's own 0.35 once (%s)" % (bad or rows))


@guarded
def sec_clock():
    """The session clock (integration F-1, audit F3, F4): end_t set by put and put_record (the kind's session_s hook;
    Kind's default reads its row), mirrored in the index's taken record; never raised by a verb (lower_end only lowers);
    at end_t the kind eases and the hive is asked ("done"); HELD_BOUND past it with no move she is set down at the
    stand, her order kept; out of the world the kind's bg runs only up to her end."""
    from sentient.hollow import cantor as CANTOR
    TkRx, _rogue = _rx_kinds()
    with _kinds_registered(TkRx):
        r = Rig(kinds=(), fill=False)
        H, D, hive = r.H, r.D, r.hive
        dev = a_device(H, hive, "tk_rx", i=1, slots=2)
        n = a_woman(H, "w_clk_in")
        n.next_perceive = 1e18                          # (held still: the stand-in perceives nothing)
        H.s.npcs.active[n.id] = n
        n.pos = [dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] - 0.5]
        now = H.now()
        why = D.put(n, dev["id"], 0, by="u1")
        ah = n.d.get("ahold") or {}
        tk = (H.s.npcs.index.get(n.id) or {}).get("taken") or {}
        check(why is None and ah.get("end_t") == round(now + 2.0 * GH, 1) and tk.get("end_t") == ah.get("end_t"),
              "put: her session's end is now + the kind's session_s, mirrored in the index (%s, %s, %s)"
              % (why, ah.get("end_t"), tk.get("end_t")))
        m = a_woman(H, "w_clk_out")
        why2 = _out_of_world(H, hive, dev, m, 1)
        rec = H.s.npcs.records.get(m.id) or {}
        tk2 = (H.s.npcs.index.get(m.id) or {}).get("taken") or {}
        check(why2 is None and (rec.get("ahold") or {}).get("end_t") == round(H.now() + 2.0 * GH, 1)
              and tk2.get("end_t") == (rec.get("ahold") or {}).get("end_t"),
              "put_record: the same end on her record's hold and the index (%s, %s)" % (why2, tk2.get("end_t")))
        e0 = ah["end_t"]
        DV.lower_end(H, n.id, e0 + 500.0)
        hi = ah["end_t"]
        DV.lower_end(H, n.id, e0 - 10.0)
        check(hi == e0 and ah["end_t"] == round(e0 - 10.0, 1) and tk.get("end_t") == ah["end_t"],
              "lower_end only ever lowers her end (asked later: kept %s; sooner: %s, the index too)" % (hi, ah["end_t"]))
        # a verb never raises it: every verb the Orrery offers her place (its dial at its limit and back included),
        # acted in turn until none is left - her end the same or sooner after each
        ro = Rig(kinds=("tk_orrery",))
        do_ = ro.dev["tk_orrery"]
        wo = ro.women[("tk_orrery", 0)]
        aho = wo.d["ahold"]
        ro.near(do_)
        conn = Conn("clk")
        ends, acted = [aho["end_t"]], []
        for _round in range(6):
            for tab in P.struct(P.compiled("tk_orrery"), 1, None).tabs:
                open_panel(ro.H, conn, do_, focus=0, tab=tab)
                off = offers(ro.H, conn)
                for (v, pl), ao in sorted((off.entries if isinstance(off, P.Offer) else {}).items(), key=str):
                    if v in ("free", "override") or wo.d.get("ahold") is not aho:
                        continue
                    args = [None]
                    if ao.kind == "dials":
                        args = [[p_, d_[0]] for p_, d_ in sorted(ao.data.items())]
                    for arg in args:
                        msg_ = {"t": "hdev_act", "pos": list(do_["a"]), "a": v, "slot": pl, "rid": 1}
                        if arg is not None:
                            msg_["arg"] = arg
                        if ao.hold > 0:
                            go(ro.H, conn, ph="down", **msg_)
                            real_advance(ro.H, ao.hold + 0.2)
                            msg_ = {k_: v_ for k_, v_ in msg_.items() if k_ != "arg"}
                            msg_["ph"] = "up"
                        res = go(ro.H, conn, **msg_)
                        if res is not None and res.get("ok"):
                            acted.append(v)
                        ends.append(aho.get("end_t"))
        check(len(set(acted)) >= 3 and all(e is not None and e <= ends[0] + 1e-6 for e in ends),
              "no verb raises her session's end: %d acts of %s on the Orrery, her end %s -> %s"
              % (len(acted), sorted(set(acted)), ends[0], ends[-1]))
        # at end_t: the kind's ease, the hive asked "done" (an order for a Keeper)
        asked = []
        real_ask = CANTOR.ask

        def ask(H_, hive_, dev_, nid, why_):
            asked.append((nid, why_))
            return True
        CANTOR.ask = ask
        try:
            ah["end_t"] = round(H.now() + 2.0, 1)
            TkRx.eased[:] = []
            _held_steps(H, n, 1.0, 5)
            check(n.d.get("ahold") is ah and (n.id, "done") in asked and TkRx.eased,
                  "at her session's end the kind eases her and the hive is asked to move her on (%s; eased %s)"
                  % (asked[:2], TkRx.eased[:2]))
            n_asks = len(asked)
            _held_steps(H, n, 1.0, 5)
            check(len(asked) == n_asks, "asked again only after DONE_EVERY clock s (%d asks in 5 s)" % (len(asked) - n_asks))
            hive["orders"].append({"id": n.id, "to": "elsewhere", "why": "done", "t": H.now()})
            H.s.clock.t = ah["end_t"] + DV.HELD_BOUND
            _held_steps(H, n, 1.0, 2)
            at = n.pos
            st = dev["stand"]
            check(n.d.get("ahold") is None and dev["occ"][0] is None
                  and math.dist((at[0], at[2]), (st[0] + 0.5, st[2] + 0.5)) < 2.5
                  and any(o.get("id") == n.id for o in hive["orders"]),
                  "HELD_BOUND past her end with no move: let go at the device's stand, her order kept (audit F3) (%s)"
                  % ([round(v, 1) for v in at],))
            # out of the world: the bg runs only up to her end, then the hive is asked
            sm = H.s.npcs.index[m.id]
            tk2 = sm["taken"]
            sm.setdefault("med", {})["rx_bg"] = 0.0
            tk2["end_t"] = round(H.now() + 30.0, 1)
            del asked[:]
            H.s.clock.t += 40.0
            DV.KINDS["tk_rx"].bg(H, hive, dev, 1, m.id, sm, 40.0, H.now())
            check(abs(sm["med"]["rx_bg"] - 30.0) < 1e-6 and (m.id, "done") in asked and dev["occ"][1] == m.id,
                  "out of the world her bg runs only up to her session's end (30 of 40 s), the hive asked (%s, %s)"
                  % (sm["med"]["rx_bg"], asked[:1]))
            H.s.clock.t = tk2["end_t"] + DV.HELD_BOUND + 1.0
            DV.KINDS["tk_rx"].bg(H, hive, dev, 1, m.id, sm, 1.0, H.now())
            check(dev["occ"][1] is None and not (H.s.npcs.records.get(m.id) or {}).get("ahold"),
                  "... and HELD_BOUND past it, let go at the stand out of the world too (release_record 'bound')")
        finally:
            CANTOR.ask = real_ask
        # Kind's default session_s reads the row: the hive waits a game hour and a half for an Echo Cistern's voice
        r2 = Rig(kinds=(), fill=False)
        de = a_device(r2.H, r2.hive, "echo", i=1, slots=1)
        check(DV.session_s(r2.H, r2.hive, de, 0) == DV.row_session_s("echo", r2.hive) == 1.5 * GH
              and DV.session_s(r2.H, r2.hive, a_device(r2.H, r2.hive, "berth", i=2, slots=1), 0) is None,
              "the default session_s reads the kind's row: an Echo Cistern's hour and a half, a berth's hold none")


@guarded
def sec_bg_clock():
    """The session clock out of the world in a factory hive (WP-21a's repair: the background suite's regression): a slot
    a pending move reserved for a woman out of the world is no other hand's (Devices.free_slot - hers first; an order's
    slot for a woman in the world holds nobody back); her session's end asks the hive nothing out of the world while
    only the v1 Cantor's floor ask is there (it would move her at once, past the background's pending moves), and asks
    the Cantor v2 (ask_v2) when it is; the bound waits for a move under way and comes when it is dropped;
    Devices.bounds_due lists the bounds by their clock time; the game stays deep-copyable after a release."""
    import hollowstand as HS
    from sentient.hollow import background as BG, cantor as CANTOR
    TkRx, _rogue = _rx_kinds()
    with _kinds_registered(TkRx):
        H = HS.stand_h()
        hive = HS.v2_hive(H, kinds=())
        D = H.devices
        dev = HS.device(H, hive, "tk_rx", deck=1, slots=2, i=801)
        out1, out2 = HS.woman(H, "bg_o1", seed=3), HS.woman(H, "bg_o2", seed=4)
        BG.reserve(dev, 0, out1.id)
        f0 = (D.free_slot(dev), D.free_slot(dev, out1.id))
        BG.reserve(dev, 1, out2.id)
        f1 = (D.free_slot(dev), D.free_slot(dev, out2.id))
        H.s.npcs.active[out2.id] = out2              # (she came into the world: her slot is an order's now)
        f2 = D.free_slot(dev)
        H.s.npcs.active.pop(out2.id, None)
        BG.unreserve(dev)
        check(f0 == (1, 0) and f1 == (None, 1) and f2 == 1,
              "free_slot: a slot a pending move reserved out of the world is nobody else's (%s), the reserved woman's "
              "first (%s); both reserved: none for another (%s); a woman in the world's order holds nobody back (%s)"
              % (f0[0], f0[1], f1, f2))
        # her session's end out of the world: the v1 Cantor is asked nothing in a factory hive (no ask_v2 here)
        w = HS.woman(H, "bg_w", seed=5)
        why = HS.hold_out(H, hive, dev, w, 0)
        sm = H.s.npcs.index[w.id]
        tk = sm["taken"]
        asked = []
        real_ask, had_v2 = CANTOR.ask, getattr(CANTOR, "ask_v2", None)
        CANTOR.ask = lambda H_, hv_, d_, nid, why_="failing": asked.append((nid, why_)) or True
        try:
            if had_v2 is not None:
                del CANTOR.ask_v2
            tk["end_t"] = round(H.now() + 10.0, 1)
            H.s.clock.t += 20.0
            DV.KINDS["tk_rx"].bg(H, hive, dev, 0, w.id, sm, 20.0, H.now())
            v1_asked = list(asked)
            tk.pop("done_t", None)
            CANTOR.ask_v2 = lambda *a, **k: True     # (the Cantor v2's ask: "done" remembered for its next decision)
            H.s.clock.t += 1.0
            DV.KINDS["tk_rx"].bg(H, hive, dev, 0, w.id, sm, 1.0, H.now())
            v2_asked = [a for a in asked if a not in v1_asked]
        finally:
            CANTOR.ask = real_ask
            if had_v2 is None:
                CANTOR.__dict__.pop("ask_v2", None)
            else:
                CANTOR.ask_v2 = had_v2
        check(why is None and v1_asked == [] and v2_asked == [(w.id, "done")] and dev["occ"][0] == w.id,
              "out of the world in a factory hive her session's end asks the v1 Cantor nothing (its floor ask would "
              "move her at once: %s), the Cantor v2 \"done\" (%s); she stays in her place, eased" % (v1_asked, v2_asked))
        # the bound waits for a move under way, and comes when it is dropped
        dev2 = HS.device(H, hive, "tk_rx", deck=1, slots=2, i=802)
        hive["moves"] = [{"id": w.id, "to": dev2["id"], "slot": 0, "eta": round(H.now() + 500.0, 1), "prio": 1}]
        H.s.clock.t = tk["end_t"] + DV.HELD_BOUND + 5.0
        due_moving = D.bounds_due(hive, H.now())
        DV.KINDS["tk_rx"].bg(H, hive, dev, 0, w.id, sm, 5.0, H.now())
        held_moving = dev["occ"][0] == w.id
        hive["moves"] = []
        due = D.bounds_due(hive, H.now())
        due_before = D.bounds_due(hive, tk["end_t"] + DV.HELD_BOUND - 0.5)
        H.s.clock.t += 1.0
        DV.KINDS["tk_rx"].bg(H, hive, dev, 0, w.id, sm, 1.0, H.now())
        check(held_moving and due_moving == [] and due == [(tk["end_t"] + DV.HELD_BOUND, w.id, dev["id"])]
              and due_before == [] and dev["occ"][0] is None and (sm.get("taken") or {}).get("stage") == "loose",
              "the bound waits while a move is under way for her (held %s, none due %s), lists at her end + HELD_BOUND "
              "once it is dropped (%s; none just before), and sets her down then" % (held_moving, due_moving, due))
        try:
            G = copy.deepcopy(H)
            copied = G is not H and G.devices is not D
        except Exception as e:
            copied = "%s: %s" % (type(e).__name__, e)
        check(copied is True, "after a release the game is still deep-copyable (no module kept on Devices): %s" % (copied,))
    # a crowned worker at the bound (audit F3, verdict finding 4): the restraints open - the crown comes off with her,
    # quietly (holds "bound": no prise, no scar, no alarm) - so nothing walks her straight back into a new shift; her
    # body no worse.  In the world and out of it.
    from sentient.hollow import holds as HOLDS
    rows = []
    for kind in ("loom", "dynamo"):
        H = HS.stand_h()
        if not hasattr(H.s.npcs, "entity_pos"):
            H.s.npcs.entity_pos = lambda nid: None
        hive = HS.v2_hive(H, kinds=())
        dev = HS.device(H, hive, kind, deck=3 if kind == "dynamo" else 1, i=901)
        w = HS.woman(H, "cb_%s" % kind, seed=5)
        a_ = dev["a"]
        w.pos = [a_[0] + 0.5, a_[1], a_[2] - 0.5]
        H.s.npcs.active[w.id] = w
        why = H.devices.put(w, dev["id"], 0, by="a1", how="crown")
        ah = w.d.get("ahold") or {}
        shift = round(float(ah.get("end_t", 0.0)) - H.now(), 1)
        hive["alarm"] = 0.0
        real_ask, real_rel = CANTOR.ask, H.devices.release
        marks = []

        def rel(n_, why_, *a_, **kw_):
            if why_ == "bound":
                marks.append(DV.body_mark(n_.body))       # (her body as the bound lets her go)
            return real_rel(n_, why_, *a_, **kw_)
        CANTOR.ask = lambda *a_, **k_: False             # (nobody comes for her)
        H.devices.release = rel
        try:
            ah["end_t"] = round(H.now() + 1.0, 1)
            for _i in range(int(DV.HELD_BOUND) + 6):
                if not w.d.get("ahold"):
                    break
                _held_steps(H, w, 1.0, 1)
        finally:
            CANTOR.ask = real_ask
            del H.devices.release
        m0 = marks[0] if marks else None
        put_again = H.devices.put(w, dev["id"], 0, by="a1", how="crown") if w.d.get("crown") else "no crown to walk her"
        if w.d.get("ahold"):
            H.devices.release(w, "admin")
        sc = w.d.get("hollow_scar") or {}
        # out of the world: the record's crown comes off with the bound too
        m = HS.woman(H, "cbo_%s" % kind, seed=6)
        HS.hold_out(H, hive, dev, m, 0)
        rec = H.s.npcs.records.get(m.id) or {}
        crowned_out = bool(rec.get("crown"))
        sm = H.s.npcs.index[m.id]
        sm["taken"]["end_t"] = round(H.now() - DV.HELD_BOUND - 1.0, 1)
        DV.KINDS[kind].bg(H, hive, dev, 0, m.id, sm, 1.0, H.now())
        rec = H.s.npcs.records.get(m.id) or {}
        rows.append((kind, why, shift, w.d.get("ahold") is None, bool(w.d.get("crown")), put_again,
                     DV.body_worse(m0, w.body) if m0 is not None else ["no mark"], "crown" in (sc.get("kinds") or []),
                     round(float(hive.get("alarm", 0.0)), 3), crowned_out, dev["occ"][0] is None, bool(rec.get("crown"))))
    bad = [r_ for r_ in rows if not (r_[1] is None and r_[2] == 8.0 * GH and r_[3] and not r_[4]
                                     and r_[5] == "no crown to walk her" and not r_[6] and not r_[7] and r_[8] == 0.0
                                     and r_[9] and r_[10] and not r_[11])]
    check(not bad, "the bound of a crowned worker's 8 gh shift: set down with the crown off quietly - nothing walks her "
          "back into a new shift, her body no worse, no crown's scar, no alarm; out of the world the record's crown off "
          "too (%s)" % (bad or rows))


@guarded
def sec_goal_session():
    """Audit F4's second half (verdict finding 7): an eased goal session counts as complete for scheduling.  A v1 Memory
    Loom reading slower than its row's game hour (the hive's power low) is eased at her session's end: Kind.session_done
    once - her record and the index marked read, so the v1 Cantor's exit rule moves her on ("read") and the berth's never
    sends her back for the rest; no threshold past the end; one set of memory gaps, when she leaves the chair.  Out of
    the world the same, the thresholds the reading passed taken from her record then.  The mark is her place's own: a new
    place's mirror and a kind's new session drop it, a return to the world keeps it (session_done never twice).  The Echo
    Cistern keeps no voice of an eased session (it would hand the Masks her voice): she counts as heard, its row's own
    exit moves her on, and its gate is shut to her from then on."""
    import hollowstand as HS
    from sentient.hollow import background as BG
    from sentient.hollow import cantor as CANTOR
    k = DV.KINDS["memory"]
    real_sd = type(k).session_done
    calls = []

    def spy(self, H_, hive_, dev_, slot_, nid_, n_, sm_, now_):
        calls.append((nid_, n_ is not None))
        return real_sd(self, H_, hive_, dev_, slot_, nid_, n_, sm_, now_)

    def kin(H_, n_, sis):
        n_.d["town"] = "t1"
        n_.d["family"] = {"siblings": [sis]}
        H_.s.npcs._write(n_.d)
        H_.s.npcs.index[n_.id]["town"] = "t1"
        H_.s.npcs.index[sis] = {"id": sis, "name": "Ana Sister", "first": "Ana", "sex": "f", "age": 27.0,
                                "alive": True, "town": "t1"}
    real_ask = CANTOR.ask
    type(k).session_done = spy
    CANTOR.ask = lambda *a_, **k_: False                # (nobody comes for her: the bound sets her down)
    try:
        H = HS.stand_h()
        if not hasattr(H.s.npcs, "entity_pos"):
            H.s.npcs.entity_pos = lambda nid: None
        hive = HS.v2_hive(H, kinds=())
        hive["eco"]["power"]["bank"][0] = 0.3           # (the filaments at half their pace: their deck's bank)
        dev = HS.device(H, hive, "memory", deck=1, i=901)
        w = HS.woman(H, "goal_in", seed=5)
        kin(H, w, "goal_sis1")
        w.pos = [dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] - 0.5]
        H.s.npcs.active[w.id] = w
        why = H.devices.put(w, dev["id"], 0, by="a1")
        ah = w.d.get("ahold") or {}
        end = _num_t(ah.get("end_t"))
        mid = None
        while w.d.get("ahold") is not None and H.now() < end + 2.0 * DV.HELD_BOUND:
            ah["shield"] = 0.0                          # (her will held still: the reading's pace is the power's)
            H.s.tick_n += 1
            H.s.clock.t += 0.5
            H.devices.update_held(w, 0.5, 0.01, H.now())
            if mid is None and H.now() >= end + 5.0:
                s_ = (dev.get("sess") or [None])[0] or {}
                sm = H.s.npcs.index.get(w.id) or {}
                to, why_x = CANTOR.exit_of(H, "memory", w.id, sm, w, w.d.get("med") or {}, ah, hive.get("doctrine"),
                                           random.Random(1), H.now())
                mid = {"p": s_.get("p"), "k": s_.get("k"), "done": s_.get("done"), "sdone": ah.get("sdone"),
                       "read": (w.d.get("taken") or {}).get("read"), "idx": (sm.get("taken") or {}).get("read"),
                       "idx_sdone": (sm.get("taken") or {}).get("sdone"), "exit": why_x,
                       "gaps": len((w.d.get("med") or {}).get("memgap") or [])}
        mid = mid or {}
        gaps = (w.d.get("med") or {}).get("memgap") or []
        check(why is None and end > 0 and mid.get("p") is not None and 0.65 <= mid["p"] < 1.0 and mid.get("k") == 3
              and mid.get("done") and mid.get("read") is True and mid.get("idx") is True and mid.get("exit") == "read"
              and mid.get("sdone") is not None and mid.get("idx_sdone") is not None and calls == [(w.id, True)],
              "an eased Memory Loom reading counts as read: session_done once at her end (%s), her record and the index "
              "read, the Cantor's exit 'read' - three of four thresholds taken, none past the end (%s)" % (calls, mid))
        check(mid.get("gaps") == 0 and w.d.get("ahold") is None and [g.get("who") for g in gaps] == ["goal_sis1"],
              "... one set of memory gaps, as she leaves the chair: none at her end (%s), the name it took when the bound "
              "set her down (%s)" % (mid.get("gaps"), [g.get("who") for g in gaps]))
        # out of the world: the thresholds passed taken from her record at the end, read on the record and the index
        del calls[:]
        H2 = HS.stand_h()
        hive2 = HS.v2_hive(H2, kinds=())
        hive2["eco"]["power"]["bank"][0] = 0.3
        dev2 = HS.device(H2, hive2, "memory", deck=1, i=902)
        m = HS.woman(H2, "goal_out", seed=6)
        kin(H2, m, "goal_sis2")
        why2 = HS.hold_out(H2, hive2, dev2, m, 0)
        sm2 = H2.s.npcs.index[m.id]
        tk2 = sm2["taken"]
        end2 = _num_t(tk2.get("end_t"))
        while H2.now() < end2 + 10.0:
            H2.s.clock.t += 5.0
            k.bg(H2, hive2, dev2, 0, m.id, sm2, 5.0, H2.now())
        BG.io_step(H2, hive2, H2.now())                 # (her record: read by the background's queue in the same beat)
        s2 = (dev2.get("sess") or [None])[0] or {}
        rec2 = H2.s.npcs.records.get(m.id) or {}
        known2 = sorted(((hive2.get("known") or {}).keys()))
        check(why2 is None and s2.get("done") and s2.get("k") == 2 and 0.40 <= float(s2.get("p", 0)) < 0.65
              and tk2.get("read") is True and (rec2.get("taken") or {}).get("read") is True
              and tk2.get("sdone") is not None and calls == [(m.id, False)] and not (hive2.get("lures") or {}),
              "out of the world the same: session_done once (%s), her record and the index read, the two thresholds "
              "its pace passed taken from her record (k %s at p %s; no kin read: %s; known %s)"
              % (calls, s2.get("k"), s2.get("p"), sorted((hive2.get("lures") or {}).keys()), known2))
        # the mark is her place's own
        e_new = H2.devices.new_session(hive2, dev2, 0)
        kept_new = "sdone" in tk2
        mir = DV._taken_mirror({"taken": dict(tk2, sdone=5.0)}, {}, hive2["id"], "held", dev="h1:frame:1", slot=0)
        ah3 = {"dev": dev2["id"], "slot": 0, "end_t": 6000.0, "t": 5000.0}
        sm2["taken"]["sdone"] = 5010.0
        DV.session_end(H2.devices, hive2, dev2, 0, ah3, H2.now(), m.id)
        check(e_new is not None and not kept_new and "sdone" not in mir and ah3.get("sdone") == 5010.0,
              "the mark is her place's own: a kind's new session drops it (kept: %s), a new place's mirror never carries "
              "it, back in the world her hold takes it from the index (session_done never twice: %s)"
              % (kept_new, ah3.get("sdone")))
    finally:
        type(k).session_done = real_sd
        CANTOR.ask = real_ask
    # the Echo Cistern's goal is her voice (med.voice): an eased session keeps none - she counts as heard (taken.voice
    # "part"), her exit in a factory hive holds, and its gate never lets her under the bell again for it
    H3 = HS.stand_h()
    hive3 = HS.v2_hive(H3, kinds=())
    dev3 = HS.device(H3, hive3, "echo", deck=1, i=931)
    w3 = HS.woman(H3, "goal_echo", seed=33, age=29.0)
    HS.hold_in(H3, hive3, dev3, w3, 0)
    end3 = w3.d["ahold"]["end_t"] = DV.end_now(H3, hive3, dev3, 0, w3.d.get("med"), H3.now())
    dev3["p"] = {"bell": 0.3}
    H3.s.clock.t = end3 + 1.0
    s3 = {"nid": w3.id, "p": 0.3, "t": 0.0, "say_t": 0.0, "done": False}
    dev3["sess"] = [s3]
    DV.KINDS["echo"].session_done(H3, hive3, dev3, 0, w3.id, w3, None, H3.now())
    idx3 = H3.s.npcs.index[w3.id]
    ctx = KS.context(med=w3.d.get("med"), taken=w3.d.get("taken"), idx=idx3.get("taken"))
    fresh = KS.context(med={}, taken={}, idx={})
    outs = [why for rule, to, why in KS.exit_rules("echo", 2) if KS.compile_rule(rule)(ctx)]
    gate = KS.compile_rule(KS.field("echo", "entry", 2))
    check(s3["done"] and w3.d["taken"].get("voice") == "part" and idx3["taken"].get("voice") == "part"
          and not (w3.d.get("med") or {}).get("voice") and not (idx3.get("med") or {}).get("voice") and outs == ["heard"]
          and gate(fresh) and not gate(ctx),
          "the Echo Cistern: an eased session keeps no voice (never med.voice: the Masks would call with it); she counts as "
          "heard (%r) - her exit holds (%s), and the bell's gate is shut to her" % (w3.d["taken"].get("voice"), outs))


def _num_t(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


@guarded
def sec_menu():
    """The NPC menu's free_panel for a woman whose device lets her out by a sequence, and free_person's refusal of a
    direct free there ("Open her device's panel to free her."); a legacy kind frees from the menu as before; the alarm
    door (manager.on_freed -> raise_alarm 0.35, a mass release's later women 0.10 each); the player's own presets saved
    and cleaned with player.json."""
    from sentient.hollow import hooks as HK
    r = Rig(kinds=("tk_orrery",))
    H, D, hive = r.H, r.D, r.hive
    dev = r.dev["tk_orrery"]
    n = r.women[("tk_orrery", 0)]
    r.near(dev)
    DV.KINDS["tk_v1press"] = old_press()
    check(DV.sequence_release("tk_orrery") and DV.sequence_release("frame") and not DV.sequence_release("tk_v1press")
          and not DV.sequence_release("nope"),
          "sequence_release: the Orrery, the Harvest Frame (a release sequence on her place) yes; a kind through the "
          "adapter, junk no")
    entries, labels = HK.menu(H, n)
    fp = labels.get("free_panel") or {}
    check("free" in entries and fp.get("slot") == 0 and fp.get("pos") == [int(v) for v in dev["a"]],
          "the menu's free carries free_panel {slot, pos} for a sequence kind (%s)" % fp)
    conn = Conn("menu")
    clear(H)
    _mgr("free_person")(H, n, H.s.player.id, conn)
    note = [m for m in msgs(H, conn, "notify")]
    check(dev["occ"][0] == n.id and note and note[-1]["text"] == "Open her device's panel to free her.",
          "free_person refuses a sequence kind's direct free and says why (%s)" % (note[-1]["text"] if note else None))
    _mgr("free_person")(H, n, "n_rescuer", None)
    check(dev["occ"][0] is None, "a rescuer's pull (not the player's) still frees her (the RX rule makes it safe)")
    r2 = Rig(kinds=(), fill=False)
    df = a_device(r2.H, r2.hive, "tk_v1press", i=1, slots=1)
    w = a_woman(r2.H, "w_menu_frame")
    put_in(r2.H, r2.hive, df, w, 0)
    entries2, labels2 = HK.menu(r2.H, w)
    r2.near(df)
    _mgr("free_person")(r2.H, w, r2.H.s.player.id, Conn("m2"))
    check("free_panel" not in labels2 and df["occ"][0] is None,
          "a legacy kind: no free_panel, the menu's free frees her as before")
    DV.KINDS.pop("tk_v1press", None)
    # the alarm door: one woman 0.35, a mass release 0.35 + 0.10 (n - 1); creative mode: nothing
    r3 = Rig(kinds=("tk_ward",))
    H3 = r3.H
    H3.on_freed = lambda hive, nid, by, dev=None, level=0.35: _mgr("on_freed")(H3, hive, nid, by, dev, level)
    H3.name_of = lambda nid: nid
    dw = r3.dev["tk_ward"]
    full = sum(1 for o in dw["occ"] if o)
    r3.hive["alarm"] = 0.0
    r3.near(dw)
    D3 = r3.D
    D3.free_slot_by(r3.hive, dw, 0, H3.s.player.id, Conn("one"))
    one = r3.hive["alarm"]
    r3.hive["alarm"] = 0.0
    lv = []
    real = AL.raise_alarm

    def spy(H_, hive_, why, level, by=None, **kw):
        lv.append(round(level, 3))
        return real(H_, hive_, why, level, by, **kw)
    AL.raise_alarm = spy
    try:
        for i in range(1, min(4, full)):
            D3.free_slot_by(r3.hive, dw, i, H3.s.player.id, Conn("mass"), level=None if i == 1 else P.MASS_ALARM)
    finally:
        AL.raise_alarm = real
    check(abs(one - 0.35) < 1e-9 and lv[:3] == [0.35, P.MASS_ALARM, P.MASS_ALARM],
          "manager.on_freed raises through the one door: 0.35 a woman, each later one of a mass release %.2f (%s, %s)"
          % (P.MASS_ALARM, one, lv))
    H3.s.player.gamemode = "creative"
    a0 = r3.hive["alarm"]
    nz = len(H3.s.npcs.noises)
    f0 = int((r3.hive.get("stats") or {}).get("freed", 0))
    D3.free_slot_by(r3.hive, dw, 5, H3.s.player.id, Conn("cr"))
    check(r3.hive["alarm"] == a0 and len(H3.s.npcs.noises) == nz
          and int((r3.hive.get("stats") or {}).get("freed", 0)) == f0,
          "creative mode: a free raises nothing, no noise, no count")
    # holds' own rescue alarm (a crown prised off or a cord broken by a rescuer away from any device) goes through
    # the same door: 0.35 and a count in survival, nothing at all for the hidden player (decisions.md, Dec 19)
    from sentient.hollow import holds as HOLDS
    lv3 = []
    AL.raise_alarm = spy
    try:
        del lv[:]
        r3.hive["alarm"] = 0.0
        f1 = int((r3.hive.get("stats") or {}).get("freed", 0))
        HOLDS._alarm(H3, r3.hive, "w_x", H3.s.player.id, "a Thrall Crown")
        cr_ = (r3.hive["alarm"], int((r3.hive.get("stats") or {}).get("freed", 0)) - f1, list(lv))
        H3.s.player.gamemode = "survival"
        HOLDS._alarm(H3, r3.hive, "w_x", H3.s.player.id, "a Thrall Crown")
        lv3 = list(lv)
        sv_ = (round(r3.hive["alarm"], 3), int((r3.hive.get("stats") or {}).get("freed", 0)) - f1)
    finally:
        AL.raise_alarm = real
    check(cr_ == (0.0, 0, []) and sv_ == (0.35, 1) and lv3 == [0.35],
          "holds._alarm through the one door: creative nothing (%s), survival 0.35 and a count through raise_alarm "
          "(%s, %s)" % (cr_, sv_, lv3))
    # the player's own presets: saved with player.json, cleaned at the load
    from sentient.sim.player import Player as RealPlayer
    p = RealPlayer()
    p.hdev_presets = {"tk_orrery": {"Mine": {"ring": "#6a2030"}, "Hive": {"ring": "#000000"}}, "no_such_kind": {"X": {}},
                      "frame": "junk"}
    d = json.loads(json.dumps(p.to_json()))
    p2 = RealPlayer.from_json(d)
    check(p2.hdev_presets.get("tk_orrery", {}).get("Mine", {}).get("ring") == "#6a2030" and "Hive" not in p2.hdev_presets.get(
        "tk_orrery", {}) and "no_such_kind" not in p2.hdev_presets and "frame" not in p2.hdev_presets
        and RealPlayer.from_json({k: v for k, v in d.items() if k != "hdev_presets"}).hdev_presets == {},
        "the player's presets round-trip player.json, cleaned (built-in names, unknown kinds, junk dropped; an older "
        "save has none): %s" % p2.hdev_presets)


# ====================================================================== --world: a live large v2 hive (WP-21)
class _WS:
    """A browser's socket: what the server sends it (the world's chatter left out)."""

    def __init__(self):
        self.out = []

    def send_json(self, m):
        self.out.append(m)
        if len(self.out) > 4000:
            del self.out[:2000]

    def send_text(self, t):
        if t.startswith(('{"t":"ents"', '{"t":"hud"', '{"t":"chunk', '{"t":"npcs"')):
            return
        try:
            self.send_json(json.loads(t))
        except ValueError:
            pass

    def of(self, t):
        return [m for m in self.out if isinstance(m, dict) and m.get("t") == t]


def _w_ticks(s, n):
    for _ in range(n):
        s._tick(0.05)


def _w_load(s, x0, z0, x1, z1, wait=60):
    """The chunks over a box of the world loaded (the hive's extent: its decks, its people)."""
    w = s.world
    keys = [(cx, cz) for cx in range((int(x0) >> 4) - 1, (int(x1) >> 4) + 2)
            for cz in range((int(z0) >> 4) - 1, (int(z1) >> 4) + 2)]
    for cx, cz in keys:
        w.request(cx, cz)
    for cx, cz in keys:
        w.wait_chunk(cx, cz, wait)
    return len(keys)


def _w_spot(dev):
    st = dev.get("stand") or dev["a"]
    return [st[0] + 0.5, st[1] + 0.01, st[2] + 0.5]


def _w_groups(devs, r=6.2):
    """The hive's devices in groups the player can keep open at once: every device of a group within r m of the
    group's spot (a device's stand, where the player stands) - so within reach to open (OPEN_R) and to stay open
    (PANEL_R).  Greedy: the stand that reaches the most devices still left, first."""
    left = sorted(devs, key=lambda d: (int(d.get("deck", 1) or 1), d["a"][1], d["a"][0], d["a"][2], d["id"]))
    spots = [_w_spot(d) for d in left]

    def reach(spot, pool):
        return [d for d in pool if math.dist(spot, (d["a"][0] + 0.5, d["a"][1] + 0.5, d["a"][2] + 0.5)) <= r]
    out = []
    while left:
        best, grp = None, []
        for spot in spots:
            g = reach(spot, left)
            if len(g) > len(grp):
                best, grp = spot, g
        if not grp:                                     # (a device no stand reaches: its own stand, alone)
            best, grp = _w_spot(left[0]), [left[0]]
        out.append((best, grp))
        left = [d for d in left if d not in grp]
    return out


def _w_new_conn(app):
    ws = _WS()
    return app.connect(ws), ws


def _w_panels(app, s, H, hive):
    """Every device of the hive opens through the real door (session -> manager -> devices -> the engine) and lives 30
    real s of the world's ticks with its panel open - its tabs and places cycled - without an error: no panel closed
    under the player, every spec <= 16 KB."""
    D = H.devices
    p = s.player
    devs = sorted(hive["devices"].values(), key=lambda d: d["id"])
    groups = _w_groups(devs)
    t0 = time.time()
    opened, big, closed, lives, unopened, tabs_seen = 0, [], [], 0, [], 0
    sizes = []
    for spot, grp in groups:
        p.pos = list(spot)
        p.vel = [0.0, 0.0, 0.0]
        conns = []
        for dev in grp:
            c, ws = _w_new_conn(app)
            s._handle(c, {"t": "hdev_open", "pos": list(dev["a"])})
            op = ws.of("hdev_open")
            if not op or op[-1].get("pv") != P.PV or not isinstance(D.offers.get(id(c)), P.Offer):
                unopened.append((dev["id"], [m.get("t") for m in ws.out][-3:]))
                app.disconnect(c)
                continue
            opened += 1
            n_ = len(json.dumps(op[-1], separators=(",", ":")))
            sizes.append(n_)
            if n_ > 16384:
                big.append((dev["id"], n_))
            tabs = [t_["id"] for t_ in op[-1].get("tabs") or () if isinstance(t_, dict) and t_.get("id")]
            places = [i for i, o in enumerate(dev.get("occ") or ()) if o] or [None]
            conns.append((c, ws, dev, tabs or [None], places))
        for i in range(600):                            # (30 real s of the world, every panel of the group open)
            if i % 60 == 30:
                for j, (c, ws, dev, tabs, places) in enumerate(conns):
                    tab = tabs[(i // 60 + j) % len(tabs)]
                    pl = places[(i // 60) % len(places)]
                    m = {"t": "hdev_focus", "pos": list(dev["a"]), "slot": pl}
                    if tab is not None:
                        m["tab"] = tab
                    s._handle(c, m)
                    tabs_seen += 1
            p.pos = list(spot)
            p.vel = [0.0, 0.0, 0.0]
            s._tick(0.05)
        for c, ws, dev, tabs, places in conns:
            if id(c) not in D.panels or ws.of("hdev_close"):
                closed.append(dev["id"])
            lives += len(ws.of("hdev_live"))
            s._handle(c, {"t": "hdev_close", "pos": list(dev["a"])})
            app.disconnect(c)
    print("     %d devices in %d groups, %d panels opened; %d live updates; %d views moved; specs %d-%d bytes; %.0f s"
          % (len(devs), len(groups), opened, lives, tabs_seen, min(sizes or [0]), max(sizes or [0]), time.time() - t0))
    check(opened == len(devs) and not unopened, "every device of the large hive opens through the real door: %d of %d "
          "(the session -> manager -> devices -> the engine; %s)" % (opened, len(devs), unopened[:3]))
    check(not closed, "every panel lives 30 real s of the world's ticks open, its tabs and places cycled - none closed "
          "under the player (%s)" % closed[:4])
    check(not big, "every spec <= 16 KB with the hive's people in it (largest %d bytes; %s)" % (max(sizes or [0]), big[:3]))
    check(lives > 0, "the live diffs reach the browsers (%d hdev_live)" % lives)


def _w_woman_in(s, H, hive, dev, slot, rng):
    """A new adult woman of the world put into a place (by the hive's Cantor, as a Keeper's intake)."""
    from sentient.life.npc import make_npc
    mgr = s.npcs
    nid = mgr.new_id()
    d = make_npc(rng, nid, None, s.hist, sex="f", age=rng.uniform(22, 45))
    st = _w_spot(dev)
    d["pos"] = list(st)
    mgr._register(d)
    mgr._write(d)
    n = mgr.activate(nid, at=list(st))
    if n is None:
        return None
    why = H.devices.put(n, dev["id"], slot, by=hive.get("cantor"), how="intake" if dev["kind"] == "maw" else "keeper")
    return n if why is None else None


def _w_act(s, c, ws, dev, verb, slot, ao):
    """One act through the real door as the browser sends it: a tap, or down - the hold's time - up."""
    m = {"t": "hdev_act", "pos": list(dev["a"]), "a": verb, "slot": slot, "rid": len(ws.out) + 1}
    if ao is not None and ao.kind == "dials":
        p_, d_ = sorted(ao.data.items())[0]
        m["arg"] = [p_, d_[1]]
    if ao is not None and ao.hold > 0:
        s._handle(c, dict(m, ph="down"))
        _w_ticks(s, int(math.ceil(ao.hold / 0.05)) + 2)
        m["ph"] = "up"
    s._handle(c, m)
    res = ws.of("hdev_result")
    return res[-1] if res else None


def _w_release(app, s, H, hive):
    """One release end to end per holding kind of the hive, through the real door: its release sequence's steps in
    order (a v2 table: the offered steps on her place, waits between them - the Orrery, the Endless Stair, a Galvanic
    bridge, the Censer cap, a Tally's Mark when their tables are registered), the legacy adapter's free for a v1 kind -
    the frame halted and the Dynamo's drum jammed first (audit F6: the release stays open on a jammed drum).  She is out,
    alive, her body no worse than before the act that freed her (I-RX), the hive's freed count and alarm raised."""
    D = H.devices
    p = s.player
    rng = random.Random(4242)
    kinds = sorted({d["kind"] for d in hive["devices"].values()})
    rows, bad = [], []
    for kd in kinds:
        k = DV.KINDS.get(kd)
        if k is None or not getattr(k, "holds", True):
            continue
        devs = sorted([d for d in hive["devices"].values() if d["kind"] == kd and not d.get("broken")
                       and d.get("on", True)], key=lambda d: (-sum(1 for o in d["occ"] if o), d["id"]))
        if not devs:
            continue
        dev = devs[0]
        p.pos = _w_spot(dev)
        p.vel = [0.0, 0.0, 0.0]
        slot = next((i for i, o in enumerate(dev["occ"]) if o), None)
        if slot is None:
            slot = D.free_slot(dev)
            if slot is None or _w_woman_in(s, H, hive, dev, slot, rng) is None:
                bad.append((kd, "nobody to free and nobody could be put in"))
                continue
        nid = dev["occ"][slot]
        c, ws = _w_new_conn(app)
        Kk, C = P.kind_of(dev, H, hive)
        steps = []
        for sq in C.seqs.values():
            if sq.cls == "release" and sq.on == "slot":
                steps = [st.v for st in sq.steps if not st.auto and st.v]
                break
        path = []
        first = {"frame": "halt", "dynamo": "jam"}.get(kd) if C.legacy else None
        if first:
            s._handle(c, {"t": "hdev_open", "pos": list(dev["a"]), "focus": slot, "tab": "tamper"})
            off = D.offers.get(id(c))
            ao = (off.entries if isinstance(off, P.Offer) else {}).get((first, None))
            if ao is not None:
                r_ = _w_act(s, c, ws, dev, first, None, ao)
                path.append("%s:%s" % (first, (r_ or {}).get("code")))
                _w_ticks(s, 20)
        freed0 = int((hive.get("stats") or {}).get("freed", 0))
        real_rel, judged = D.release, []

        def rel(n2, why2, *a2, **kw2):
            # (her body as the release finds it and as it leaves her, every field - the rule is the release's own: the
            #  device's work while the act is held down, and the world's ticks after it, are not)
            m2 = DV.body_mark(n2.body) if n2.id == nid else None
            out2 = real_rel(n2, why2, *a2, **kw2)
            if m2 is not None:
                judged.append(DV.body_worse(m2, n2.body))
            return out2
        D.release = rel
        for _ in range(40):
            if dev["occ"][slot] != nid:
                break
            s._handle(c, {"t": "hdev_open", "pos": list(dev["a"]), "focus": slot, "tab": "held"})
            off = D.offers.get(id(c))
            ent = off.entries if isinstance(off, P.Offer) else {}
            pick = None
            for v in ["free"] + steps:
                if (v, slot) in ent:
                    pick = (v, slot)
                    break
                if (v, None) in ent and v in steps:
                    pick = (v, None)
                    break
            if pick is None:
                _w_ticks(s, 20)
                continue
            r_ = _w_act(s, c, ws, dev, pick[0], pick[1], ent[pick])
            path.append("%s:%s" % (pick[0], (r_ or {}).get("code")))
            if not (r_ or {}).get("ok"):
                _w_ticks(s, 20)
        D.__dict__.pop("release", None)
        out = dev["occ"][slot] != nid
        n = s.npcs.active.get(nid)
        sm = s.npcs.index.get(nid) or {}
        alive = bool(n.body.alive) if n is not None else bool(sm.get("alive", True))
        held = bool(n.d.get("ahold")) if n is not None else bool(((sm.get("taken") or {}).get("dev")))
        worse = []
        if n is not None:                                # (I-RX on every field: vitals, wounds, pain, timed effects,
            worse = judged[-1] if judged else ["no release seen"]     # her condition, consciousness - a crowned
                                                         #  worker's crown off with her too)
        freed = int((hive.get("stats") or {}).get("freed", 0)) - freed0
        rows.append((kd, path, out, alive, held, worse, freed, "in the world" if n is not None else "out of it"))
        if not (out and alive and not held and not worse and freed >= 1):
            bad.append((kd, path, out, alive, held, worse, freed))
        s._handle(c, {"t": "hdev_close", "pos": list(dev["a"])})
        app.disconnect(c)
    print("     releases: %s" % [(r_[0], r_[1], r_[7]) for r_ in rows])
    check(rows and not bad, "one release end to end per holding kind of the hive (%d kinds), through the real door: out, "
          "alive, let go, her body no worse than before the act that freed her, the hive told (%s)" % (len(rows), bad[:3]))
    fams = [kd for kd in kinds if DV.sequence_release(kd)]
    print("     release sequences among the hive's kinds: %s (CONTROLS 7.1's families - the Orrery, the Endless Stair, a "
          "Galvanic bridge, the Censer cap, a Tally's Mark - run here when their tables are registered: WP-21b, D1-D5)"
          % (fams or "none yet"))


def sec_world(seed=4242):
    """--world: a live large v2 hive in a real world (WP-21's acceptance): every device opens and lives 30 real s
    without an error; one release end to end per holding kind; the manager's debug counters; no error in the loop."""
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    print("-- --world: a large v2 hive in a live world, its panels through the real door", flush=True)
    data = tempfile.mkdtemp(prefix="hollow_panel_")
    app = None
    t0 = time.time()
    stand_ins = {}
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        ok, _d = app.new_world({"name": "Panels", "seed": seed, "size": 2048, "party": False,
                                "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a world (%s)" % (app.job.get("error")
                                                                         or "%.0f s" % (time.time() - t0))):
            return
        s = app.session
        s.stop()
        c0, ws0 = _w_new_conn(app)
        s._handle(c0, {"t": "join", "mature": True})
        H = s.hollow
        p = s.player
        p.body.immortal = True
        p.gamemode = "survival"
        _w_load(s, p.pos[0] - 32, p.pos[2] - 32, p.pos[0] + 32, p.pos[2] + 32)
        _w_ticks(s, 40)
        hive = None
        towns = sorted([t for t in s.towns if not t.get("destroyed")],
                       key=lambda t: math.hypot(t["x"] - p.pos[0], t["z"] - p.pos[2]))
        # (the game's own kinds only: this suite's stand-ins - the Orrery among them - leave the registry while the
        #  world runs, or the founding would place them with no block of their own: the hive as the game grows it)
        from sentient.hollow import kindspec as KS
        live = set(KS.live_kinds())
        stand_ins.update({kd: DV.KINDS.pop(kd) for kd in list(DV.KINDS) if kd not in live})
        t1 = time.time()
        for i, t in enumerate(towns):                    # (a large hive needs room: the first town that has it)
            hive = H.found_hive(t, random.Random(seed + i), "harvest", "large")
            if hive is not None:
                break
        if not check(hive is not None and int(hive.get("gen", 1) or 1) == 2 and hive.get("size") == "large",
                     "a large v2 hive founded (%s, %.0f s)" % ((hive or {}).get("id"), time.time() - t1)):
            return
        ext = hive.get("extent") or [hive["x"] - 48, hive["z"] - 48, hive["x"] + 48, hive["z"] + 48]
        nchunks = _w_load(s, ext[0], ext[1], ext[2], ext[3])
        p.pos = _w_spot(sorted(hive["devices"].values(), key=lambda d: d["id"])[0])
        _w_ticks(s, 60)
        kinds = collections.Counter(d["kind"] for d in hive["devices"].values())
        held = sum(1 for d in hive["devices"].values() for o in d.get("occ") or () if o)
        print("     %s: %d devices of %d kinds (%s), %d held, %d chunks loaded" % (hive["id"], len(hive["devices"]),
              len(kinds), dict(sorted(kinds.items())), held, nchunks))
        e0 = dict(errors.counts())
        m0 = sum(P.MONOTONE.values())
        _w_panels(app, s, H, hive)
        _w_release(app, s, H, hive)
        dbg = H.debug()
        check(isinstance(dbg.get("refused"), dict) and isinstance(dbg.get("monotone"), dict)
              and "total" in dbg["refused"] and dbg["monotone"]["total"] == sum(P.MONOTONE.values()),
              "manager.debug() shows the guard's REFUSED and the monitor's MONOTONE (%s refused, %s undone)"
              % ((dbg.get("refused") or {}).get("total"), (dbg.get("monotone") or {}).get("total")))
        check(sum(P.MONOTONE.values()) == m0, "the monitor undid nothing in the live hive (MONOTONE %d -> %d)"
              % (m0, sum(P.MONOTONE.values())))
        e1 = {k_: v for k_, v in errors.counts().items() if v != e0.get(k_, 0)}
        check(not e1, "no error in the game loop over the world's run (%s)" % (e1,))
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            import traceback
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)
        DV.KINDS.update(stand_ins)
    print("     [world %.0f s]" % (time.time() - t0), flush=True)


SECTIONS = [sec_decl, sec_sources, sec_words, sec_sig, sec_budget, sec_offers, sec_refusals, sec_holds, sec_sequences, sec_locks,
            sec_dials, sec_monitor, sec_alarm, sec_overload, sec_break, sec_items, sec_find, sec_presets, sec_looks, sec_v1_tables,
            sec_legacy,
            sec_phrases, sec_klines, sec_live, sec_text, sec_junk, sec_reload, sec_economy,
            sec_door, sec_register, sec_rx, sec_clock, sec_bg_clock, sec_goal_session, sec_menu]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = set(args)
    for sec in SECTIONS:
        if only and sec.__name__ not in only and sec.__name__[4:] not in only:
            continue
        sec()
    if "--world" in sys.argv and (not only or "world" in only or "sec_world" in only):
        try:
            sec_world(int(os.environ.get("PANEL_WORLD_SEED", "4242")))
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "the --world sections ran (%s: %s)" % (type(e).__name__, e))
    print("%d checks failed in %.1f s" % (len(FAILS), time.time() - T0) if FAILS else
          "all checks passed in %.1f s" % (time.time() - T0))
    sys.exit(1 if FAILS else 0)


if __name__ == "__main__":               # (required: the world's process pools import this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    main()
