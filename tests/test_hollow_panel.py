"""The device panel v2's engine on stand-ins (plan WP-11; CONTROLS 7.1's engine checks; integration 3.4; audit F1(1),
F3, F4, D3, 2 #4): sentient/hollow/panel.py, panel_text.py and alarm.py driven through their messages on a stand-in
hive with real people (life/npc.py) and the real Devices, before devices.py routes the panel to them (WP-21).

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
  * specs <= 16 KB with every place occupied; a values pass <= 0.3 ms; a live message <= 1.5 KB;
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
    the live diffs and the panel's life (open, focus, refresh on a new sig, close).

    python tests/test_hollow_panel.py --unit     (the sections above; --world is WP-21's)
    python tests/test_hollow_panel.py --sig      (prints the stand-in kinds' signatures: the cross-process check)
"""
import collections
import copy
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

        def on_freed(self, hive, nid, by, dev=None):
            self.freed.append((nid, by))
            AL.raise_alarm(self, hive, "freed", 0.35, by, nid=nid)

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
SPY = collections.Counter()          # what reached a kind's when / do (the guard's steps 1-5 must never reach them)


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
    """The stand-in kinds, registered into devices.KINDS (test-only keys; the Orrery under its own key, compiled without
    writing the KindSpec row)."""
    W, Dial, Verb, Seq, Step, Lock, Cos, Alarm, ArgSpec = (P.Wd, P.Dial, P.Verb, P.Seq, P.Step, P.Lock, P.Cos, P.Alarm,
                                                          P.ArgSpec)
    out = {}

    # ---------------------------------------------------------------- the Haem Orrery (CONTROLS 2.15, 4.2.1)
    class Orrery(DV.Kind):
        kind = "orrery"
        label = "Haem Orrery"
        describe = ("Three rings of dark glass turn over a reclined woman; her blood separates in them, the cells are "
                    "kept, the rest goes back.")
        alien = ("Morauveth-Ulm", "the turning red")
        slots = 1
        free_label = "Open the bands"

        def st0(self, dev):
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
    out["orrery"] = Orrery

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

    PINS = [[True, False, True, False, True, False], [False, True, False, True, False, True],
            [True, True, False, False, True, True]]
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
                          W.strip("strip", "Strip", n=4, src="fn:strip"), W.series("series", "Series", n=8),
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
               Verb("tap", "care", on="slot", label="Tap the plate", fx="tap", arg=ArgSpec.keys("hope", "wait")),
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
                    fin = H.now() + (1.0 - s.get("prog", 0.0)) / (self.BASE * old)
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
    for name, cls in out.items():
        P.compile_controls(cls, write_spec=False)
        DV.KINDS[name] = cls()
    return out


def make_rogues():
    """Kinds whose do breaks the invariant, each its own way: the monitor must undo and refuse every one."""
    W, Verb = P.Wd, P.Verb
    out = {}

    def rogue(name, effect):
        class R(DV.Kind):
            kind = "tk_rogue_" + name
            label = "Rogue " + name
            slots = 1

            def st0(self, dev):
                return {"on": True}

            def exposure(self, H, hive, dev, slot, n, sm):
                return {"pain": float(_proc(dev).get("pain", 0.1))}

        def do(self, H, hive, dev, slot, arg, by, conn):
            effect(H, hive, dev)
            return None
        R.do_go_wrong = do
        R.controls = P.Controls(verbs=[Verb("go_wrong", "sabotage", label="Do it")], exposure=("pain",),
                                procedure=("pr.working",))
        P.compile_controls(R, write_spec=False)
        DV.KINDS[R.kind] = R()
        out[name] = R

    def raise_pain(H, hive, dev):
        _proc(dev)["pain"] = 0.5

    def switch_on(H, hive, dev):
        dev["on"] = True

    def start_proc(H, hive, dev):
        _proc(dev)["working"] = True

    def later_end(H, hive, dev):
        nid = dev["occ"][0]
        H.s.npcs.active[nid].d["ahold"]["end_t"] += 500.0

    def put_someone(H, hive, dev):
        dev["occ"][0] = "w_ghost"

    def wound(H, hive, dev):
        n = H.s.npcs.active[dev["occ"][0]]
        n.body.blood = n.body.blood * 0.8
    rogue("pain", raise_pain)
    rogue("switch", switch_on)
    rogue("start", start_proc)
    rogue("later", later_end)
    rogue("putin", put_someone)
    rogue("wound", wound)
    return out


def sigs():
    """The stand-in structures' signatures (the --sig mode prints them for the cross-process check)."""
    make_kinds()
    out = {}
    for kind in ("orrery", "tk_lab", "tk_walk", "tk_census", "tk_ward"):
        C = P.compiled(kind)
        for n in sorted({C.cls.slots, max(1, C.cls.slots) + 1}):
            if not C.holds and n:
                n = 0
            out["%s/%d" % (kind, n)] = P.struct(C, n, None).sig
    return out


if __name__ == "__main__" and "--sig" in sys.argv:
    print(json.dumps(sigs(), sort_keys=True))
    sys.exit(0)
