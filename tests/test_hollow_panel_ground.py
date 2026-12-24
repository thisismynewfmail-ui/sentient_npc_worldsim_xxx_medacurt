"""The control panels' shared ground: what every device builder's table relies on in sentient/hollow/panel.py, each check
written against a fault that was there (package kitp).  Throwaway kinds on the controls fuzz's stand-in hive; every act
goes through the real door (devices.Devices.on_message).

  undone     an act the monitor undoes, or that answers "not now", gives the player's pack back whole, in its places,
             takes back the log lines it wrote and leaves a lock it had opened as it was
  refusal    an effect the economy refuses is no act: nothing taken, no plate used up, no alarm, no record, no "It is
             done." - and the player told why; in a v1 hive (no ledger) a verb that is only a ledger effect is not offered
  items      Done(items=...) hands its items over from a verb of any class, or says the pack is full and does nothing
  speech     a phrase or a tap reaches her mind AND the kind's do_<verb>, under the one throttle
  fuse       a fuse that drops back because somebody sat down says so in the device's log
  chips      an argument the player chooses (pick, num, pair, a food): shown, sent by the real browser code, checked
             again when it arrives; a table whose control could never send its verb's argument or hold is refused
  locks      the browser counts down a lock's own tries, and says why nobody can work it
  tone       a rested woman is never shown worse than steady; asleep, unheard; a lock's glow
  rows       a kind's table does not write into the registry's row
  many       more choices than one row of chips, on keys of the kind's own
  ticks      the fuzz's clock reaches every woman, not every other one
  rekey      a kind's own work() re-keys its lock: the open panel hears the new clue
  passes     a kind's vals() runs once a place in a pass over the panel, whatever its predicates read
  horizon    a kind that says what it does up to her projected exit and one that says a game hour both pass U-EXP
  gate       the per-kind gate fails a KindSpec row that lacks what its table has, a way out or a dial never offered, and
             asks a filled hive only while somebody is in it
  writes     the per-kind gate names a hook (vals, when, exposure, exit_t, lamp, a source) that writes
  fields     no field of a table is silently ignored: what nobody reads is refused by name or does something

    python tests/test_hollow_panel_ground.py [section ...]        (some seconds; no world)

Python: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I); nothing is written into the repository.
"""
import copy
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
_ARGV, sys.argv = sys.argv, sys.argv[:1]                    # (the fuzz suite reads sys.argv when it is imported)

import hollowstand as HS                                    # noqa: E402
import test_hollow_controls_fuzz as FZ                      # noqa: E402
from sentient.core import errors                            # noqa: E402
from sentient.hollow import devices as DV                   # noqa: E402
from sentient.hollow import panel as P                      # noqa: E402
from sentient.hollow import panel_math as PM                # noqa: E402
from sentient.hollow import panel_text as T                 # noqa: E402
from sentient.items import items as I                       # noqa: E402
from sentient.items.inventory import Inventory              # noqa: E402

import test_hollow_panel_kind as KG                         # noqa: E402

sys.argv = _ARGV
W_, Verb, Dial, Seq, Step, Lock, Cos, ArgSpec, Alarm = (P.Wd, P.Verb, P.Dial, P.Seq, P.Step, P.Lock, P.Cos, P.ArgSpec,
                                                        P.Alarm)
GH = PM.GAME_HOUR
FAILS = []
T0 = time.time()


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


# ====================================================================== throwaway kinds and their hive
def kind(key, controls, slots=1, **kw):
    """A kind for this process: its attributes and methods by keyword, its table compiled; returns its class."""
    cls = type("K_" + key, (DV.Kind,), dict(kind=key, slots=slots, holds=slots > 0, label="Test " + key,
                                            describe="A test kind.", controls=controls, **kw))
    HS.standin_kind(key, cls=cls, slots=slots, st={"on": 1, "x": 0})
    return cls


class World:
    """The fuzz's walker for a kind, with a pack; v1=True: the same in a hive with no ledger."""

    def __init__(self, key, pack=(), fill=True, v1=False, seed=3):
        if v1:
            H = HS.stand_h()
            FZ.stand_fix(H)
            H.s.player.inv = Inventory(24)
            H.s.player.gamemode, H.s.player.id = "survival", "p"
            self.H, self.hive = H, HS.v1_hive(H)
            self.dev = HS.device(H, self.hive, key, i=901)
            a = self.dev["a"]
            H.s.player.pos = [a[0] + 0.5, a[1] + 1.0, a[2] + 1.5]
        else:
            W = self.W = FZ.Walker(key, seed)
            self.H, self.hive, self.dev = W.H, W.hive, W.dev
            if not fill:
                for slot, nid in enumerate(list(self.dev["occ"])):
                    if nid:
                        self.H.devices.free_slot_by(self.hive, self.dev, slot, "hive", None)
        for key_, n in pack:
            self.H.s.player.inv.add(I.make(key_, n))
        self.conn = FZ.Conn("c")

    @property
    def inv(self):
        return self.H.s.player.inv

    @property
    def logs(self):
        return [e["text"] for e in self.H.devices.logs.get(self.dev["id"]) or ()]

    def offered(self, v, place=None, focus=None):
        """(tab, its ArgOffer) where the verb is offered now, or None."""
        for t in FZ.tabs_of(self, self.dev):
            ent = FZ.view(self, self.conn, self.dev, place if place is not None else (focus or 0), t)
            if (v, place) in ent:
                return t, ent[(v, place)]
        return None

    def act(self, v, place=None, arg=None, focus=None):
        o = self.offered(v, place, focus)
        if o is None:
            return {"code": "not offered"}
        return FZ.act(self, self.conn, self.dev, v, place, o[1], arg, 1) or {}


class rogue:
    """Acts that the monitor is meant to undo: its count is put back after."""

    def __enter__(self):
        self.m = dict(P.MONOTONE)

    def __exit__(self, *a):
        P.MONOTONE.clear()
        P.MONOTONE.update(self.m)
        return False


def brief(r):
    return r.get("code"), r.get("text")


def refused(controls, slots=1, key="tk_bad", **kw):
    """The TableError's words a table is refused with ("" when it compiles)."""
    cls = type("K_bad", (DV.Kind,), dict(kind=key, slots=slots, holds=slots > 0, controls=controls, **kw))
    try:
        P.compile_controls(cls, write_spec=False)
    except P.TableError as e:
        return str(e)
    return ""


# ====================================================================== 1. what an undone act gives back
def sec_undone():
    print("-- undone: the pack, the log and the lock after an act that did not happen", flush=True)

    def spend(self, H, dev, end):
        """Takes bread and hands a coin over, says so in the log, then answers (or starts the machine on her)."""
        H.s.player.inv.remove("bread", 2)
        H.s.player.inv.add(I.make("salt", 1))
        H.devices.log(dev, "fed", name="Nobody")
        return end

    kind("tk_undone", P.Controls(
        verbs=[Verb("worse", "care", label="Worse"), Verb("later", "care", label="Later"), Verb("none", "care", label="None"),
               Verb("raises", "care", label="Raises"), Verb("fine", "care", label="Fine"),
               Verb("turn", "sabotage", label="Turn the tumblers")],
        locks=[Lock("tumblers", "match", verb="turn")], logs={"fed": "It was fed"},
        exposure=("strain",), procedure=("st.x",)),
        exposure=lambda self, H, hive, dev, slot, n, sm: {"strain": float(dev["st"].get("x") or 0)},
        do_worse=lambda self, H, hive, dev, *a: spend(self, H, dev, dev["st"].update(x=1)),
        do_later=lambda self, H, hive, dev, *a: spend(self, H, dev, "The hopper is shut."),
        do_none=lambda self, H, hive, dev, *a: spend(self, H, dev, False),
        do_raises=lambda self, H, hive, dev, *a: {}[spend(self, H, dev, "oops")],
        do_fine=lambda self, H, hive, dev, *a: spend(self, H, dev, None),
        do_turn=lambda self, H, hive, dev, *a: None if dev["st"].get("ready") else "The bolt is still under load.")
    for v, code in (("worse", "refused"), ("later", "precondition"), ("none", "nothing"), ("raises", "refused")):
        with rogue():
            W = World("tk_undone", pack=(("lumen_cell", 1), ("bread", 5)))
            FZ.view(W, W.conn, W.dev, 0, "held")
            slots0, logs0, pushed0 = copy.deepcopy(W.inv.slots), list(W.logs), W.H.s.pushed_inv
            slot_list = W.inv.slots
            r = W.act(v)
            check(r.get("code") == code and W.inv.slots == slots0 and W.inv.slots is slot_list,
                  "an act answered %r gives the pack back whole, each thing in its own place (%s; %s)"
                  % (code, brief(r), [s for s in W.inv.slots if s]))
            check(W.H.s.pushed_inv > pushed0, "  ... and the browser is shown the pack as it is")
            check(W.logs == logs0, "  ... and its log line is gone with it (%s)" % W.logs)
            r = W.act("fine")
            entry = (W.H.devices.logs.get(W.dev["id"]) or [{}])[-1]
            seen = [e for c, m in W.H.s.sent if c is W.conn and m.get("t") == "hdev_live"
                    for e in ((m["vals"].get("log") or {}).get("add") or ())]
            check(r.get("code") == "ok" and W.inv.count("bread") == 3 and W.inv.count("salt") == 1 and W.logs[-1:] == ["It was fed"],
                  "  ... the next act that happens spends and logs as it should (%s)" % (brief(r),))
            FZ.view(W, W.conn, W.dev, 0, "hive")
            check(entry.get("n", 0) >= 1 and not [e for e in seen if e["n"] >= entry["n"] and e != entry],
                  "  ... its log line has a number no browser has seen (%s)" % entry.get("n"))
    W = World("tk_undone")
    lk = P.compiled("tk_undone").locks["tumblers"]

    def right():
        return P.lock_answer(W.hive, W.dev, lk)
    r = W.act("turn", arg=right())
    check(r.get("code") == "precondition" and "bolt" in (r.get("text") or ""), "the right answer, and the kind says not now (%s)" % (brief(r),))
    check(W.offered("turn") is not None and "A lock was opened" not in W.logs,
          "  ... the lock is shut still, its verb offered again and no log says it opened (%s)" % W.logs)
    W.dev["st"]["ready"] = 1
    r = W.act("turn", arg=right())
    check(r.get("code") == "ok" and W.offered("turn") is None and W.logs.count("A lock was opened") == 1,
          "  ... the bolt free, it opens: once, and says so (%s, %s)" % (brief(r), W.logs))
    errors.reset()


# ====================================================================== 2. an effect the economy refuses
def sec_refusal():
    print("-- refusal: what the economy refuses is not done", flush=True)
    from sentient.hollow import economy as ECO
    kind("tk_refuse", P.Controls(verbs=[
        Verb("numb", "sabotage", label="Numb it", effect="nerve_zero:@deck:1", needs="metal_or_plate", cd=40.0, alarm=Alarm(now=0.1)),
        Verb("choke", "sabotage", label="Choke it", effect="line_zero:sap:1", needs="metal_or_plate", alarm=Alarm(now=0.1)),
        Verb("halt", "sabotage", label="Halt it", effect="stop"),
        Verb("smash", "sabotage", label="Smash it", effect="break", needs="safe_circuit", alarm=Alarm(now=0.1))]),
        safe_circuit=lambda self, H, hive, dev: True,
        do_choke=lambda self, H, hive, dev, *a: dev["st"].update(x=1))
    plates = (("chitin_plate", 2),)
    W = World("tk_refuse", pack=plates, v1=True)
    r = W.act("numb")
    val = P.values(W.H, W.hive, W.dev, 0, "tamper", W.H.devices)["a.numb"]
    check(r.get("code") == "not offered" and val["why"] == T.WHY["no_ledger"],
          "a hive with no ledger: a verb that is only a ledger effect is not offered, with the reason (%s, %s)" % (brief(r), val))
    r = W.act("choke")
    check(r.get("code") == "ok" and W.dev["st"]["x"] == 1, "  ... one whose kind does its own part is done as before (%s)" % (brief(r),))
    r = W.act("halt")
    check(r.get("code") == "ok" and W.dev["proc"].get("stopped"), "  ... and a stop is a stop in any hive (%s)" % (brief(r),))
    W = World("tk_refuse", pack=plates)
    r = W.act("numb")
    check(r.get("code") == "ok" and W.inv.count("chitin_plate") == 1 and "numb" in (W.dev.get("sab") or {}),
          "a hive with a ledger: done, a plate used up, the record left (%s)" % (brief(r),))
    real = ECO.sabotage
    for name, stub, code in (("says no", lambda H, hive, dev, key, *a, **k: {"ok": False, "why": "no such thing", "eff": key}, "nothing"),
                             ("raises", lambda *a, **k: {}["oops"], "refused")):
        W = World("tk_refuse", pack=plates)
        a0, before = W.hive["alarm"], FZ.records(W)
        off = W.offered("choke")
        before = FZ.records(W)
        ECO.sabotage = stub
        try:
            r = FZ.act(W, W.conn, W.dev, "choke", None, off[1], None, 1)
        finally:
            ECO.sabotage = real
        check(r.get("code") == code and W.inv.count("chitin_plate") == 2 and W.hive["alarm"] == a0 and not W.dev.get("sab")
              and FZ.records(W) == before, "an economy that %s: nothing done, nothing taken, no alarm, no record (%s)" % (name, brief(r)))
    errors.reset()
    W = World("tk_refuse")
    r = W.act("smash")
    check(r.get("code") == "precondition" and r.get("text") == T.WHY["occupied"] and not W.dev.get("broken"),
          "a break the economy refuses because somebody is in it says so (%s)" % (brief(r),))


# ====================================================================== 3. items from a verb of any class
def sec_items():
    print("-- items: Done(items=...) of every class", flush=True)
    give = lambda self, H, hive, dev, *a: (dev["st"].update(x=dev["st"].get("x", 0) + 1), P.Done("Bread.", items=[{"k": "bread", "n": 1}]))[1]
    kind("tk_items", P.Controls(verbs=[Verb("ask", "care", label="Ask for bread"), Verb("cut", "sabotage", label="Cut one loose"),
                                       Verb("open", "release", on="slot", label="Open", fx="free", do="do_ask"),
                                       Verb("take", "loot", label="Take one", do="do_ask")]),
         do_ask=give, do_cut=give)
    for v, place in (("ask", None), ("cut", None), ("take", None), ("open", 0)):
        W = World("tk_items")
        r = W.act(v, place)
        check(r.get("code") == "ok" and W.inv.count("bread") == 1, "%s hands the bread over (%s; %d in the pack)"
              % (v, brief(r), W.inv.count("bread")))
        W = World("tk_items", pack=[("lumen_cell", 1)])
        for i, s in enumerate(W.inv.slots):
            W.inv.slots[i] = s or I.make("hive_sigil", 1)
        x0, occ0 = W.dev["st"].get("x"), list(W.dev["occ"])
        r = W.act(v, place)
        check(r.get("code") == "full" and W.dev["st"].get("x") == x0 and W.dev["occ"] == occ0 and not W.inv.count("bread"),
              "  ... a full pack: nothing happens and it says why (%s)" % (brief(r),))
    got = P._make_items([{"k": "salt", "n": 0}, {"k": "salt", "n": None}, {"k": "salt"}, {"k": "salt", "n": 3}])
    check([i["n"] for i in got] == [1, 1, 3], "none of an item is none of it, not one (%s)" % got)


# ====================================================================== 4. a phrase or a tap reaches the kind too
def sec_speech():
    print("-- speech: a phrase or a tap reaches her mind and the kind's do_<verb>", flush=True)
    got = []

    def heard(self, H, hive, dev, slot, arg, by, conn):
        ah = H.s.npcs.active[dev["occ"][slot]].d["ahold"]
        got.append((slot, arg, ah.get("tap_ev") or ah.get("phrase_ev")))
        return P.Done("The knot answers.") if arg == "hope" else "It does not listen." if arg == "wait" else None
    def verbs():
        return [Verb("tap", "care", on="slot", label="Tap", fx="tap", arg=ArgSpec.keys("hope", "wait", "together")),
                Verb("speak", "care", on="slot", label="Speak", fx="phrase", arg=ArgSpec.keys("help", "hold"))]
    kind("tk_tap", P.Controls(verbs=verbs()), slots=2, do_tap=heard, do_speak=heard)
    kind("tk_mute", P.Controls(verbs=verbs()))
    W = World("tk_tap")
    ah = W.H.s.npcs.active[W.dev["occ"][0]].d["ahold"]
    r = W.act("tap", 0, "hope")
    check(got == [(0, "hope", "hope")] and ah.get("tap_ev") == "hope" and brief(r) == ("ok", "The knot answers."),
          "a tap: her mind's event set first, then the kind called once, its words the answer (%s, %s)" % (got, brief(r)))
    r = W.act("tap", 0, "together")
    check(r.get("code") == "cooldown" and len(got) == 1, "  ... one throttle for both: too soon reaches neither (%s)" % (brief(r),))
    r = W.act("speak", 0, "help")
    check(got[1:] == [(0, "help", "hope")] and ah.get("phrase_ev") == "help" and brief(r) == ("ok", T.DONE[("*", "phrase")]),
          "  ... a phrase the same, the framework's words when the kind has none (%s)" % (brief(r),))
    W = World("tk_tap")
    ah = W.H.s.npcs.active[W.dev["occ"][0]].d["ahold"]
    r = W.act("tap", 0, "wait")
    check(brief(r) == ("precondition", "It does not listen.") and "tap_ev" not in ah, "  ... a kind that says not now: she does not feel it either (%s)" % (brief(r),))
    n = len(got)
    check(W.offered("tap", 1) is None, "  ... a woman out of the world is not reached")
    W = World("tk_mute")
    r = W.act("tap", 0, "hope")
    check(brief(r) == ("ok", T.DONE[("*", "tap")]) and len(got) == n, "a kind with no do_tap: as it was (%s)" % (brief(r),))


# ====================================================================== 6. the fuse that drops back
def sec_fuse():
    print("-- fuse: what the log says when somebody sits down before it goes", flush=True)
    kind("tk_fuse", P.Controls(overload=True))
    W = World("tk_fuse", fill=False)
    W.act("ov_open"), W.act("ov_push")
    w = HS.woman(W.H, "late", seed=5)
    FZ.hold_with_clock(W.H, W.hive, W.dev, w, 0)
    W.H.s.clock.t += P.FUSE_S + 1.0
    P.tick_live(W.H.devices, force=True)
    check(not W.dev.get("broken") and W.logs[-2:] == [T.LOG[("*", "fuse")], T.TEXT["fuse_dropped"]],
          "the governor drops back, and the log says why (%s)" % W.logs)
    W = World("tk_fuse", fill=False)
    W.act("ov_open"), W.act("ov_push")
    W.H.s.clock.t += P.FUSE_S + 1.0
    P.tick_live(W.H.devices, force=True)
    check(W.dev.get("broken") and W.logs[-1:] == [T.LOG[("*", "broken")]], "nobody there: it breaks (%s)" % W.logs)


# ====================================================================== 14. no field of a table is silently ignored
def sec_fields():
    print("-- fields: what a table says is used or refused", flush=True)
    ok = dict(verbs=[Verb("a", "care", label="A", do=lambda *x: None)])
    check("variant" in refused(P.Controls(variant="tall", **ok)), "Controls(variant=) is refused by name (%s)"
          % refused(P.Controls(variant="tall", **ok)))
    t = refused(P.Controls(verbs=[Verb("a", "loot", label="A", take="salt", do=lambda *x: None)]))
    check("take" in t and "gives" in t, "Verb(take=) is refused, and the words name what to write instead (%s)" % t)
    for cls, instead in (("info", "readout"), ("cosmetic", "cos=")):
        t = refused(P.Controls(verbs=[Verb("a", cls, label="A", do=lambda *x: None)]))
        check(instead in t, "a verb of class %s is refused, with what to write instead (%s)" % (cls, t))
    for tab in ("hearing", "board"):
        t = refused(P.Controls(tabs={tab: [W_.note("n", "N", src="'x'")]}, **ok))
        check("section" in t, "a tab %r is refused, with what to write instead (%s)" % (tab, t))
    check("effect" in refused(P.Controls(dials=[Dial("d", "D", effect=3)], **ok)), "Dial(effect=) is words")
    kind("tk_dial", P.Controls(dials=[Dial("pace", "Slow it", lim=0.5, effect="the draw slows; the session ends no later"),
                                      Dial("warm", "Warm it", hive=34.0, lim=36.0, dir=1)],
                               verbs=[Verb("a", "care", label="A"), Verb("b", "care", label="B", needs="metal_or_plate", cd=50.0)]),
         do_a=lambda self, *x: P.Done("It was so already.", changed=False), do_b=lambda self, *x: P.Done(changed=False))
    W = World("tk_dial", pack=(("chitin_plate", 1),))
    r, r2 = W.act("dial", arg=["pace", 0.8]), W.act("dial", arg=["warm", 35.0])
    check(r.get("text") == "The draw slows; the session ends no later." and r2.get("text") == T.DONE[("*", "dial")],
          "Dial(effect=) is what the player reads when it turns; without it the framework's line (%s, %s)" % (brief(r), brief(r2)))
    r, r2 = W.act("a"), W.act("b")
    check(brief(r) == ("nothing", "It was so already.") and r2.get("code") == "nothing" and W.inv.count("chitin_plate") == 1
          and W.act("b").get("code") == "nothing", "Done(changed=False): nothing changed, nothing used up, no wait (%s, %s)" % (brief(r), brief(r2)))


# ====================================================================== 5. an argument the player chooses
def sec_chips():
    print("-- chips: a verb whose argument the player chooses shows its choices, and sends the one pressed", flush=True)
    did = []

    def do(self, H, hive, dev, slot, arg, by, conn):
        did.append((slot, arg))
    seat = lambda c: [] if c.nid is None else [["seat%d" % c.slot, "This seat"], [c.nid, None], 7 + c.slot]
    kind("tk_chips", P.Controls(verbs=[
        Verb("flask", "care", label="Turn the flask", do="do_it", arg=ArgSpec.pick(lambda c: c.dev["st"].get("fl") or [])),
        Verb("seat", "care", on="slot", label="Ask her", do="do_it", hold=1.0, arg=ArgSpec.pick(seat)),
        Verb("deck", "sabotage", label="Send it astray", do="do_it", arg=ArgSpec.num(1, 3, 1, 0), confirm="arm"),
        Verb("fine", "sabotage", label="Fine", do="do_it", arg=ArgSpec.num(0.0, 1.0, 0.05, 2)),
        Verb("feed", "care", on="slot", label="Feed her", do="do_it", needs="food"),
        Verb("send", "care", label="Send a ride", do="do_it", arg=ArgSpec.pair(lambda c: c.dev["st"].get("rides") or [], lambda c: [["here", "To here"], ["lock", "To the lock"]])),
        Verb("shut", "care", label="Shut", do="do_it", arg=ArgSpec.pick(lambda c: ["a", "b"]), when=lambda c: "It is shut.")]),
        slots=2, do_it=do)

    def world(rides=(1, 2)):
        W = World("tk_chips", pack=(("bread", 2), ("lumen_cell", 1), ("berries", 1)))
        W.dev["st"].update(fl=[["red", "Red"], ["blue", "Blue", 1], ["red", "Red again"], 3, True, None, 2.5, ["x" * 60, "y" * 60]] + ["k%d" % i for i in range(20)],
                           rides=[[i, "Ride %d" % i] for i in rides])
        return W
    W = world()
    v = {}
    for tab in FZ.tabs_of(W, W.dev):
        v.update(P.values(W.H, W.hive, W.dev, 0, tab, W.H.devices))
    c = v["a.flask"]["c"]
    check(len(c) == P.CHIPS_MAX and c[:4] == [["red", "Red", 0], ["blue", "Blue", 1], [3, "3", 0], ["x" * 60, "y" * 40, 0]],
          "at most twelve [value, label, on], no value twice, junk left out (%s)" % c[:5])
    name = W.H.name_of(W.dev["occ"][0])
    check(v["a.seat"]["c"] == [["seat0", "This seat", 0], [W.dev["occ"][0], name, 0], [7, "7", 0]], "  ... a bare id is shown by her name (%s)" % v["a.seat"]["c"])
    check([x[0] for x in v["a.deck"]["c"]] == [1, 2, 3] and len(v["a.fine"]["c"]) == 12 and v["a.fine"]["c"][0][0] == 0 and v["a.fine"]["c"][-1][0] == 1,
          "  ... a number's own steps, twelve over a long range (%s; %s)" % (v["a.deck"]["c"], [x[1] for x in v["a.fine"]["c"]]))
    check(v["a.feed"]["c"] == [["berries", I.get("berries")["name"], 0], ["bread", "Bread", 0]], "  ... the foods she carries (%s)" % v["a.feed"]["c"])
    check(v["a.send"]["c"][0] == [1, "Ride 1", 0] and [x[0] for x in v["a.send"]["c2"]] == ["here", "lock"], "  ... both rows of a pair")
    check(v["a.shut"] == {"en": False, "why": "It is shut.", "cd": 0.0, "c": [["a", "a", 0], ["b", "b", 0]]}, "  ... shown dim, with the why, while it is not offered")
    W2 = world(rides=())
    vals = {}
    for tab in FZ.tabs_of(W2, W2.dev):
        vals.update(P.values(W2.H, W2.hive, W2.dev, 0, tab, W2.H.devices))
    check(vals["a.send"]["en"] is False and vals["a.send"]["why"] == T.WHY["no_choice"] and W2.offered("send") is None, "nothing to choose from: not offered, and it says so")
    for verb, place, arg in (("flask", None, "blue"), ("flask", None, 3), ("seat", 0, 7), ("deck", None, 2), ("feed", 0, "bread"), ("send", None, [2, "lock"])):
        r = W.act(verb, place, arg=arg)
        check(r.get("code") == "ok" and did[-1:] == [(place, arg)], "%s %r reaches do_it (%s)" % (verb, arg, brief(r)))
    check(W.inv.count("bread") == 1, "  ... the food given is used up, one of it")
    # refused: another place's value, one past the twelve, junk; a value that has gone since the panel showed it
    n = len(did)
    junk = [None, "", "blue ", "Red", True, False, 1.5, float("nan"), float("inf"), [], ["red"], {"red": 1}, {}, [1, "here", 0], -1, 10 ** 30, "x" * 5000]
    bad = [("seat", 0, x) for x in ("seat1", 8, W.dev["occ"][1])] + [("flask", None, "k19")]
    bad += [(vb, pl, x) for vb, pl in (("flask", None), ("seat", 0), ("deck", None), ("feed", 0), ("send", None)) for x in junk]
    bad += [("send", None, x) for x in ([1], [9, "here"], [1, "away"], ["here", 1], [[1], "here"], [None, None])] + [("deck", None, x) for x in (0, 4, 1.5, "2")]
    codes = {}
    for verb, place, arg in bad:
        off = W.offered(verb, place)
        r = FZ.act(W, W.conn, W.dev, verb, place, off[1], arg, 2) or {}
        codes.setdefault(r.get("code"), []).append((verb, arg))
    check(set(codes) == {"bad"} and len(did) == n, "junk, another place's choice, one nobody was shown: refused, nothing done (%s)" % {k: (len(x), str(x[:1])[:80]) for k, x in codes.items()})
    for verb, place, arg, gone in (("flask", None, "blue", dict(fl=["red"])), ("send", None, [2, "here"], dict(rides=[1]))):
        W = world()
        off = W.offered(verb, place)
        W.dev["st"].update(gone)
        r = FZ.act(W, W.conn, W.dev, verb, place, off[1], arg, 3) or {}
        check(brief(r) == ("precondition", T.WHY["choice_gone"]) and len(did) == n, "a choice that is gone when the act arrives (%s): not done, and it says so (%s)" % (verb, brief(r)))
    # what no control can send is refused when the table is read
    pk, no = ArgSpec.pick(lambda c: [1]), lambda *x: None
    for why, t in (("chips", dict(verbs=[Verb("a", "care", label="A", do=no, arg=pk)], tabs={"machine": [W_.toggle("a")]})),
                   ("chips", dict(verbs=[Verb("a", "care", label="A", do=no)], tabs={"machine": [W_.chips("a")]})),
                   ("no chips", dict(verbs=[Verb("a", "care", label="A", do=no, arg=pk)], seqs=[Seq("s", "care", label="S", steps=[Step("a", done=lambda v: False)])])),
                   ("no lock", dict(verbs=[Verb("a", "care", label="A", do=no, arg=ArgSpec.order(3))])),
                   ("held", dict(verbs=[Verb("a", "care", label="A", do=no, hold=1.0)], tabs={"machine": [W_.toggle("a")]})),
                   ("the verb's own", dict(verbs=[Verb("a", "care", label="A", do=no)], tabs={"machine": [W_.button("a", hold=1.0)]}))):
        said = refused(P.Controls(**t))
        check(why in said, "a table whose control could never send it is refused (%s)" % said)
    # the browser: the real panel in Node presses every key of it; the server's own check judges what it sends
    KG.KIND, had = "tk_chips", len(KG.FAILS)
    real, KG.world = KG.world, lambda fill=True, **kw: world() if fill else W2
    try:
        C = KG.table(W)
        sent = KG.sec_browser(DV.KINDS["tk_chips"], C, P.struct(C, 2, None))
    finally:
        KG.world = real
    FAILS.extend(KG.FAILS[had:])
    del KG.FAILS[had:]
    if not sent:
        return
    got = {}
    for m in sent:
        got.setdefault(m["a"], []).append((m["arg"], m["ph"]))
    check([a for a, _ in got["deck"]][:3] == [1, 2, 3] and [a for a, _ in got["seat"]][:1] == ["seat0"] and {p for _, p in got["seat"]} == {"down"}
          and [a for a, _ in got["send"]][:2] == [[1, "here"], [1, "lock"]] and [a for a, _ in got["flask"]][:3] == ["red", "blue", 3] and "shut" not in got
          and [a for a, _ in got["feed"]][:2] == ["berries", "bread"],
          "the browser: every chip sends its own value, a held verb's by the hold, a pair's both (%s)" % {k: x[:3] for k, x in got.items()})


# ====================================================================== 7. a lock's own tries
def sec_locks():
    print("-- locks: the browser counts a lock's own tries", flush=True)
    kind("tk_locks", P.Controls(verbs=[Verb(v, c, label=v, do=lambda *x: None) for v, c in (("one", "sabotage"), ("five", "sabotage"), ("usual", "sabotage"), ("set", "care"))],
                                locks=[Lock("one", "match", verb="one", tries=1, tab="tamper"), Lock("five", "order", verb="five", tries=5, tab="tamper"),
                                       Lock("usual", "match", verb="usual", tab="tamper"), Lock("set", "align", verb="set", tab="tamper")]))
    W = World("tk_locks")
    FZ.view(W, W.conn, W.dev, 0, "tamper")
    wrong = [i for i in range(3)]
    wrong = wrong if wrong != P.lock_answer(W.hive, W.dev, P.compiled("tk_locks").locks["five"]) else wrong[::-1]
    codes = [W.act("five", arg=wrong).get("code") for _ in range(5)]
    check(codes == ["wrong"] * 4 + ["locked_out"], "the server: five tries of a lock with five (%s)" % codes)
    W = World("tk_locks")
    m = P.spec(W.H, W.hive, W.dev, W.conn, 0, "tamper", W.H.devices)
    said = KG.in_page([m], """
const g = makeGame(), Pn = openP(g, F[0]), out2 = {};
frames(Pn, 3);
for (const l of ['one', 'five', 'usual', 'set']) {
  const w = Pn.widgets['lk.' + l], read = () => w.el.textContent;
  const a = read(); w.onResult({ code: 'wrong' }); out2[l] = [a, read()];
}
closeAll();
console.log(JSON.stringify(out2));
""")
    if said is None:
        return print("skip  the browser half: no Node.js")
    ok = isinstance(said, dict) and all(x in y for x, y in (("1 try ", said["one"][0]), ("0 tries", said["one"][1]), ("5 tries", said["five"][0]),
                                        ("4 tries", said["five"][1]), ("3 tries", said["usual"][0]), ("2 tries", said["usual"][1]), ("as true as you can", said["set"][0])))
    check(ok and "seizes" not in said["set"][0], "the browser: one try, five, the usual three; an align lock never seizes (%s)" % said)


    # a place with nobody, and a lock whose verb is refused: no live control, and the reason in its words
    said = KG.in_page([m], """
const g = makeGame(), Pn = openP(g, F[0]), out2 = {};
frames(Pn, 3);
for (const l of ['one', 'five', 'usual', 'set']) {
  const w = Pn.widgets['lk.' + l], n0 = g.sent.length;
  live(Pn, { ['lk.' + l]: { st: 'none', tries: 0, until: 0, clue: null, t0: null, why: 'Nobody is held there.' } });
  frames(Pn, 3);
  const b = w.el.querySelector('.hv-lsubmit');
  b.click();
  out2[l] = [w.el.textContent.includes('Nobody is held there.'), b.disabled === true, g.sent.length - n0];
}
closeAll();
console.log(JSON.stringify(out2));
""")
    check(isinstance(said, dict) and all(x == [True, True, 0] for x in said.values()),
          "the browser: a lock nobody can work now says why, and its key is dead (%s)" % (said,))


# ====================================================================== 9. a lock re-keyed by its kind
def sec_rekey():
    print("-- rekey: from a kind's own work()", flush=True)
    hits = []

    def work(self, H, hive, dev, *a, **kw):
        hits.append(P.rekey(H, hive, dev, "drum"))

    kind("tk_reel", P.Controls(verbs=[Verb("open", "sabotage", label="Open", do=lambda *x: None)],
                               locks=[Lock("drum", "match", verb="open", tab="tamper")]), work=work)
    W = World("tk_reel")
    lk, D = P.compiled("tk_reel").locks["drum"], W.H.devices
    FZ.view(W, W.conn, W.dev, 0, "tamper")
    last, told, dead = P.lock_answer(W.hive, W.dev, lk), 0, 0
    for i in range(12):
        n0 = len(W.H.s.sent)
        DV.KINDS["tk_reel"].work(W.H, W.hive, W.dev)
        now = P.lock_answer(W.hive, W.dev, lk)
        P.on_push(D, W.dev)
        got = [x["vals"]["lk.drum"] for _c, x in W.H.s.sent[n0:] if x.get("t") == "hdev_live" and "lk.drum" in x["vals"]]
        told += bool(got) and got[-1]["clue"] == now == W.dev["st"]["clue"]["drum"]
        dead += W.act("open", arg=last).get("code") == ("ok" if now == last else "wrong")
        last = now
    check(hits == list(range(1, 13)), "twelve new rounds: epoch + 1 each time (%s)" % hits)
    check(told == 12 and dead == 12, "an open panel and the device show the new clue each time (%d), the old answer is wrong (%d)" % (told, dead))
    check(W.act("open", arg=last).get("code") == "ok", "... and the new clue's answer opens it")
    DV.KINDS["tk_reel"].work(W.H, W.hive, W.dev)
    check(not P.lock_is_open(W.H, W.dev, "drum"), "... until the next round, which shuts it")


# ====================================================================== 16, 23. her tone, and the machine's pace
def sec_tone():
    print("-- tone: the card says how she is, the gauge how hard the machine works", flush=True)
    working = {"pressing": True, "collecting": True}
    bad = {}
    for k in sorted(PM.IN):
        for x in (None, {n: v for n, v in working.items() if n in PM.IN[k]}):
            b = PM.band("load", PM.pace(k, x))
            if b is None or b[0] > 0 or b[1] not in ("Idle", "Light", "Steady"):
                bad[k] = (PM.pace(k, x), b)
    check(not bad, "every kind of the registry at the hive's ordinary pace, a rested woman: steady or less (%s)" % bad)
    check(PM.band("load", PM.pace("stepmill", {"rate": 2.0})) == (2, "At the limit") and PM.pace("stepmill", {"drum": 0.4}) == 0.2,
          "... twice the pace is the limit, a dial turned down shows")
    check(all(t < 3 for _u, t, _w in PM.BANDS["load"]), "the load is never red: red is hers alone")
    # a kind's own reading called temp is not hers
    kind("tk_tone", P.Controls(verbs=[Verb("free", "release", on="slot", label="Free her", fx="free")],
                               slotmap={"layout": "row6", "names": ["Couch 1", "Couch 2"]}), slots=2)
    was = DV.KINDS.get("thorn")
    cls = type("K_thorn", (DV.Kind,), dict(kind="thorn", slots=1, holds=True, label="Bath", describe="A test kind.",
                                          vals=lambda self, *a: {"temp": 41.0, "hunger": 1.0}, controls=P.Controls(
        verbs=[Verb("free", "release", on="slot", label="Free her", fx="free")])))
    C = P.compile_controls(cls)
    W = World("tk_tone")
    n = W.H.s.npcs.active[W.dev["occ"][0]]
    c = P.Ctx(W.H, W.hive, W.dev, cls(), C, 0, W.H.devices)
    check(DV.KINDS.get("thorn") is was and c.tollx()["temp"] == n.body.temp, "the bath's 41 degrees are not her fever (%s)" % c.tollx()["temp"])

    def tone():
        S = P.struct(P.compiled("tk_tone"), 2, None)
        c = P.Ctx(W.H, W.hive, W.dev, DV.KINDS["tk_tone"], P.compiled("tk_tone"), 0, W.H.devices)
        return P._values(c, S, "held")["slots"][0]["tone"]
    b, got = n.body, {}
    b.energy, b.thirst, b.hunger, b.blood, n.mind.stress = 0.9, 0.0, 0.0, b.blood_max, 0.0
    got["rested"] = tone()
    b.pain = 1.0
    got["in pain"] = tone()
    b.pain, b.temp = 0.0, 34.8
    got["cold, past the soft mark"] = tone()
    b.temp = 33.9
    got["cold, past the hard mark"] = tone()
    b.temp = 37.0
    check(got == {"rested": 0, "in pain": 2, "cold, past the soft mark": 2, "cold, past the hard mark": 3},
          "her card: red only near the floor (%s)" % got)
    # asleep: by her mode as captive_mind sets it (the mind's own cm, the hold.m shown), and a tired woman is the one who sleeps
    from sentient.hollow import captive_mind as CM
    kd, rt, got = "tk_tone", W.H.devices._rt(n, W.H.now()), {}
    CM.KSPEC[(kd, "nap")] = ("doze", 0.0, 0.6, 0.0, None, None, None)        # (a kind's own sleeping mode, as the Somnarium's)
    CM.KSPEC[(kd, "lie")] = ("doze", 0.0, 0.55, 0.3, None, None, None)       # (lies like a sleeper with her eyes open, as the Shelf Ward's)
    try:
        for m in ("doze", "dream", "nap", "lie", "endure", "limp"):
            rt["cm"], rt["mode"] = m, CM._hm(kd, m)
            for word, energy, thirst, pain in (("rested", 0.9, 0.0, 0.0), ("tired", 0.44, 0.0, 0.0), ("thirsty", 0.9, 0.35, 0.0), ("in pain", 0.9, 0.0, 1.0)):
                b.energy, b.thirst, b.pain = energy, thirst, pain
                got.setdefault(m, []).append(tone())
    finally:
        del CM.KSPEC[(kd, "nap")], CM.KSPEC[(kd, "lie")]
        b.energy, b.thirst, b.pain, rt["cm"], rt["mode"] = 0.9, 0.0, 0.0, None, None
    want = {m: [4, 4, 4, 2] if m in ("doze", "dream", "nap") else [0, 1, 1, 2] for m in got}
    check(got == want, "her card: a sleeper reads asleep, rested, tired or thirsty, never over a pain; the waking do not (%s)" % got)
    m = P.spec(W.H, W.hive, W.dev, W.conn, 0, "held", W.H.devices)
    said = KG.in_page([m], """
const g = makeGame(), Pn = openP(g, F[0]), w = Pn.widgets.slots;
const card = (tone) => ({ name: 'Ada Moss', tone, f: {}, fail: null, town: null, kin: [] });
const W3 = await import(process.argv[2] + '/js/hollow/widgets.js');
const before = W3.lockGlow(0.7) === null || Number.isFinite(W3.lockGlow(0.7));
w.set([card(4), card(5)]); frames(Pn, 2);
const txt = [...w.el.querySelectorAll('.hv-place')].map((x) => x.textContent);
Pn.onLive({ pos: Pn.pos, sig: Pn.sig, focus: 0, tab: 'held', v: 9, rt: Pn.rtNow(), vals: {} });
const glow = W3.lockGlow(0.7), rt = W3.serverRt();
closeAll();
console.log(JSON.stringify({ txt, before, same: Math.abs(rt - Pn.rtNow()) < 0.05, glow }));
""")
    if said is None:
        return print("skip  the browser half: no Node.js")
    ok = isinstance(said, dict)
    check(ok and "asleep" in said["txt"][0] and "unheard" in said["txt"][1], "the slot map says asleep and unheard in words (%s)" % (said,))
    check(ok and said["txt"][0].count("1") == 1, "a place whose name has its number shows it once (%s)" % (ok and said["txt"][0]))
    check(ok and said["same"] and 0.55 <= said["glow"] <= 1.0, "a kind's frame reads the server's time and a timing lock's glow (%s)" % (ok and said["glow"]))


# ====================================================================== 17. the registry's rows
def sec_rows():
    print("-- rows: a kind's table leaves the registry's row as its file says", flush=True)
    from sentient.hollow import kindspec as KS
    key = "echo"
    was, before = DV.KINDS.get(key), copy.deepcopy(KS.SPECS[key])
    cls = type("K_row", (DV.Kind,), dict(kind=key, slots=1, holds=True, label="Row", describe="A test kind.", controls=P.Controls(
        verbs=[Verb("free", "release", on="slot", label="Free her", fx="free"), Verb("hush", "sabotage", label="Hush it", effect="stop")],
        dials=[Dial("pace", "Pace")])))
    P.compile_controls(cls)
    check(KS.SPECS[key] == before and DV.KINDS.get(key) is was, "the row is untouched: the registry's dump is its file's")
    check(set(cls.verbs) >= {"free", "hush", "dial"} and cls.verbs["dial"] == "care",
          "the kind itself says what it has (%s)" % (cls.verbs,))


# ====================================================================== 5b. more choices than one row of chips
def sec_many():
    print("-- many: sixteen keys of one verb, each with its own argument", flush=True)
    done = []
    kind("tk_many", P.Controls(verbs=[Verb("mute", "sabotage", label="Muffle", arg=ArgSpec.pick(lambda c: list(range(16))), tab="tamper",
                                           do=lambda H, hive, dev, slot, arg, by, conn: done.append(arg))],
                               tabs={"tamper": [W_.button("mute", label="Chime %d" % (i + 1), w="m%d" % i, arg=i) for i in range(16)]}))
    W = World("tk_many")
    FZ.view(W, W.conn, W.dev, 0, "tamper")
    codes = [W.act("mute", arg=i).get("code") for i in (0, 11, 12, 15)]
    check(codes == ["ok"] * 4 and done == [0, 11, 12, 15], "the sixteenth key works like the first (%s)" % codes)
    check(W.act("mute", arg=16).get("code") != "ok", "... and a seventeenth is no choice")
    # its choices fall away while its keys stand there: the dead keys say so, and are no act to refuse
    left, asked = [[0, 1]], []
    kind("tk_gone", P.Controls(verbs=[Verb("mute", "sabotage", label="Muffle", arg=ArgSpec.pick(lambda c: asked.append(1) or left[0]), tab="tamper",
                                           do=lambda *a: None)],
                               tabs={"tamper": [W_.button("mute", label="Chime %d" % (i + 1), w="m%d" % i, arg=i) for i in range(16)]}))
    W = World("tk_gone")

    def keys():
        v = P.values(W.H, W.hive, W.dev, 0, "tamper", W.H.devices)
        return [i for i in range(16) if v["m%d" % i]["en"]], {v["m%d" % i]["why"] for i in range(16)}
    asked.clear()
    live, why = keys()
    check(live == [0, 1] and why == {None, T.WHY["choice_gone"]}, "a key whose choice is gone is dead and says why (%s, %s)" % (live, why))
    check(len(asked) == 1, "... the choices read once a pass for all sixteen keys (%d times)" % len(asked))
    left[0] = []
    check(keys()[0] == [] and W.offered("mute") is None, "... and with no choice left the verb is not offered at all")


# ====================================================================== 20. the fuzz's own clock
def sec_ticks():
    print("-- ticks: every woman of the fuzz's hive lives through every step, whatever her name hashes to", flush=True)
    kind("tk_ticks", P.Controls(verbs=[Verb("free", "release", on="slot", label="Free her", fx="free")]), slots=1)
    lived = []
    for par in (0, 1):
        W = FZ.Walker("tk_ticks", 5, witness=False)
        n = W.H.s.npcs.active[W.dev["occ"][0]]
        W.advance(2.0)
        n.ahold_rt["par"], n.ahold_rt["dt"] = par, 0.0
        got, real = [], W.H.devices._update_held
        W.H.devices._update_held = lambda n2, dt, now: (got.append(dt), real(n2, dt, now))[1]
        for secs in (2.0, 2.0, 0.5, 60.0):
            W.advance(secs)
        lived.append(round(sum(got), 6))
    check(lived == [64.5, 64.5], "64.5 s of the clock are 64.5 s of her life, on an even tick or an odd one (%s)" % lived)


# ====================================================================== 8. a kind's vals() once a pass
def sec_passes():
    print("-- passes: a kind's vals() runs once a place in a pass over the panel", flush=True)
    n = {}

    def vals(self, H, hive, dev, slot, nn, sm):
        n[slot] = n.get(slot, 0) + 1
        return {"x": dev["st"].get("x")}
    kind("tk_pass", P.Controls(
        verbs=[Verb("a" + c, "sabotage", label="A" + c, do="do_a", when=lambda c: None if not c.v["x"] else "No.") for c in "bcdefgh"],
        slotmap={"layout": "row3", "fields": [("x", "X", "", "fn:x")]},
        tabs={"machine": [W_.spark("s1", "S", src="fn:x", every=1.0), W_.spark("s2", "S", src="fn:x", every=1.0),
                          W_.meter("r1", "R", src="fn:x"), W_.meter("r2", "R", src="fn:x")]}),
        slots=3, vals=vals, do_a=lambda self, H, hive, dev, *a: dev["st"].update(x=1))
    W = World("tk_pass")
    D, most = W.H.devices, {}
    for tab in FZ.tabs_of(W, W.dev):
        n.clear()
        P.values(W.H, W.hive, W.dev, 0, tab, D)
        most["values " + tab] = max(n.values(), default=0)
        n.clear()
        P.spec(W.H, W.hive, W.dev, W.conn, 0, tab, D)
        most["opening " + tab] = max(n.values(), default=0)
    FZ.view(W, W.conn, W.dev, 0, "tamper")
    n.clear()
    W.H.s.tick_n += 40
    P.tick_live(D, force=True)
    most["a live pass"] = max(n.values(), default=0)
    n.clear()
    W.H.s.tick_n += 40
    P.sample_traces(D, W.H.s.tick_n * 0.05 + 100.0)
    most["the sparklines"] = max(n.values(), default=0)
    live = most.pop("a live pass")                  # (the sparklines' samples, then the panel's values: two readings)
    check(1 <= live <= 2, "once a place for the sparklines and once for the panel in a live tick (%s)" % live)
    check(max(most.values()) == 1 and min(most["values tamper"], most["the sparklines"]) == 1, "once a place in every pass (%s)" % most)
    r = W.act("ab")
    check(r.get("code") == "ok" and W.offered("ac") is None, "  ... and what an act changed is read anew after it (%s)" % (brief(r),))


# ====================================================================== 15. how far ahead an exposure looks
def sec_horizon():
    print("-- horizon: an exposure up to her projected exit (audit F4), or a game hour of it: the measured hour agrees", flush=True)
    rate = 0.3 / GH

    def tick(self, H, hive, dev, slot, n, ah, dt, now):
        med = n.d.setdefault("med", {})
        med["strain"] = float(med.get("strain", 0.0) or 0.0) + rate * dt
    for key, far in (("tk_far", lambda s: s), ("tk_hour", lambda s: min(GH, s))):
        kind(key, P.Controls(exposure=("strain",), procedure=("dev.occ",)), tick=tick,
             exposure=lambda self, H, hive, dev, slot, n, sm, far=far: {"strain": rate * far(P.horizon_s(H, hive, dev, slot, self, n, sm))})
        exp, off = FZ.u_exp(key, 5)
        check(exp and not off, "%s: what the hour did is what it said (%s, off %s)" % (key, exp, off))
    W = World("tk_far")
    ah = W.H.s.npcs.active[W.dev["occ"][0]].d["ahold"]
    ah["end_t"] = W.H.now() + 4 * GH
    check(abs(P.exposure(W.H, W.hive, W.dev, 0)["strain"] - 1.2) < 1e-6, "  ... and the monitor sees all of her session, not an hour of it")


# ====================================================================== 12. the per-kind gate sees a hook that writes
def sec_writes():
    print("-- writes: the per-kind gate (test_hollow_panel_kind.py) names the hook that writes what it should only read", flush=True)

    def mark(dev, x):
        dev["st"]["mark"] = dev["st"].get("mark", 0) + 1
        return x
    hooks = {"vals": lambda self, H, hive, dev, slot, n, sm: mark(dev, {}),
             "exposure": lambda self, H, hive, dev, slot, n, sm: mark(dev, {}),
             "exit_t": lambda self, H, hive, dev, slot, n, sm: mark(dev, None),
             "lamp": lambda self, H, hive, dev: mark(dev, None), "none": None, "when of a": None, "a source of tab machine": None}
    for name, f in hooks.items():
        key = "tk_w_" + name.split()[-1]
        kind(key, P.Controls(verbs=[Verb("a", "care", label="A", do=lambda *x: None, when=(lambda c: mark(c.dev, None)) if name == "when of a" else None)],
                             tabs={"machine": [W_.meter("m", "M", src=(lambda c: mark(c.dev, 0.5)) if "source" in name else (lambda c: 0.5))]}),
             **({name: f} if f else {}))
        k = DV.KINDS[key]
        KG.KIND, had = key, len(KG.FAILS)
        C = KG.table(KG.world())
        import contextlib
        import io
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            KG.sec_pure(k, C, P.struct(C, 1, None))
        caught = KG.FAILS[had:]
        del KG.FAILS[had:]
        check((not caught) if name == "none" else (len(caught) == 1 and "'%s'" % name in caught[0] and "mark" in caught[0]),
              "%s %s" % ("a kind that writes nowhere passes" if name == "none" else "a writing hook is named:", name) + ("" if caught or name == "none" else " (%s)" % said.getvalue()[:200]))


def judged(key, fn):
    """The per-kind gate's judgement of a throwaway kind: (what it failed, everything it said)."""
    import contextlib
    import io
    KG.KIND, had, said = key, len(KG.FAILS), io.StringIO()
    with contextlib.redirect_stdout(said):
        fn(DV.KINDS[key], P.compiled(key))
    out = KG.FAILS[had:]
    del KG.FAILS[had:]
    return out, said.getvalue()


def sec_gate():
    print("-- gate: the per-kind gate fails a row that says less than its table, and a way out or a dial never offered", flush=True)
    from sentient.hollow import kindspec as KS

    def table(**kw):
        return P.Controls(verbs=[Verb("free", "release", on="slot", label="Free her", fx="free"),
                                 Verb("hush", "sabotage", label="Hush it", effect="stop", when=lambda c: "It is quiet.")] + kw.pop("more", []), **kw)

    def whole(key):
        C = P.compiled(key)
        KS.SPECS[key].update(verbs=dict(C.classes), effects=dict(C.effects))
    # the row: every entry, no other
    kind("tk_g_row", table(dials=[Dial("pace", "Pace", lim=0.4)]))
    whole("tk_g_row")
    bad, said = judged("tk_g_row", KG.sec_verbs)
    check(not bad and "NOT JUDGED" in said and "It is quiet." in said, "a whole row and a table that works pass; the sabotage without its moment is named (%s)" % bad)
    for f, v in (("verbs", "dial"), ("effects", "hush")):
        was = KS.SPECS["tk_g_row"][f].pop(v)
        bad, _ = judged("tk_g_row", KG.sec_verbs)
        check(len(bad) == 1 and "KindSpec row" in bad[0] and "'%s'" % v in bad[0], "a row that lacks %r in its %s fails (%s)" % (v, f, bad))
        KS.SPECS["tk_g_row"][f][v] = was
    # never offered: a way out, a dial
    kind("tk_g_dead", table(more=[Verb("lid", "release", on="slot", label="Lift the lid", do=lambda *a: None, when=lambda c: "It is stuck.")],
                            dials=[Dial("pace", "Pace", lim=0.4, when=lambda c: "It is rusted.")]))
    whole("tk_g_dead")
    bad, _ = judged("tk_g_dead", KG.sec_verbs)
    check(len(bad) == 2 and "dial.pace" in bad[0] and "rusted" in bad[0] and "lid" in bad[1] and "stuck" in bad[1],
          "a dial and a release verb that are never offered fail, each with its own reason (%s)" % bad)
    real, KG.own_moments = KG.own_moments, lambda: {"lid"}
    try:
        bad, said = judged("tk_g_dead", KG.sec_verbs)
    finally:
        KG.own_moments = real
    check(len(bad) == 1 and "dial.pace" in bad[0] and "test_hollow_kind.py" in said, "... unless the kind's own file brings the moment on and its runner acts it (%s)" % bad)
    # a session shorter than the warm-up: she is out by then, and somebody sits there all the same
    kind("tk_g_short", table(), session_s=lambda self, H, hive, dev, slot, med: 10.0)
    whole("tk_g_short")
    KG.KIND = "tk_g_short"
    W = FZ.Walker("tk_g_short", 7)
    W.advance(60.0)
    check(not any(W.dev["occ"]) and all(KG.world(warm=60.0).dev["occ"]), "a session over before the warm-up: the gate's hive has somebody in it")
    bad, said = judged("tk_g_short", KG.sec_verbs)
    check(not bad and "release  free      at 0" in said, "... and her way out is judged (%s)" % bad)
    # what a pass may cost: 0.3 ms, 0.02 more a place past four; a kind that reckons too much in vals() is over it, however long it is timed
    got = [round(P.values_budget(n), 3) for n in (0, 1, 4, 5, 8, 10)]
    check(got == [0.3, 0.3, 0.3, 0.32, 0.38, 0.42], "a pass over the panel: 0.3 ms, 0.02 more for each place past four (%s)" % got)
    for key, turns, fits in (("tk_g_quick", 20, True), ("tk_g_slow", 12000, False)):
        kind(key, table(slotmap={"fields": [("x", "Pull", "", "fn:x")]}), slots=8, vals=lambda self, *a, turns=turns: {"x": sum(range(turns))})
        whole(key)
        C = P.compiled(key)
        bad, _ = judged(key, lambda k, C: KG.sec_size(k, C, P.struct(C, 8, None)))
        check(bool(bad) is not fits and all("a pass <= 0.38 ms" in b for b in bad), "eight places, vals() %s (%s)" % (
            "light: inside its time" if fits else "slow: over its time", bad))


SECTIONS = [sec_undone, sec_refusal, sec_items, sec_speech, sec_chips, sec_locks, sec_rekey, sec_ticks, sec_tone, sec_rows, sec_many, sec_fuse, sec_fields, sec_passes, sec_horizon,
            sec_writes, sec_gate]


def main():
    want = [a for a in sys.argv[1:] if not a.startswith("-")]
    errors.reset()
    for fn in SECTIONS:
        if want and fn.__name__[4:] not in want:
            continue
        m0 = dict(P.MONOTONE)
        try:
            fn()
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
        check(P.MONOTONE == m0, "%s: the monitor undid nothing it was not meant to (%s)" % (fn.__name__[4:], {
            k: v for k, v in P.MONOTONE.items() if m0.get(k) != v}))
    counts = errors.counts() if hasattr(errors, "counts") else {}
    check(not counts, "no error reported (%s)" % (counts,))
    print("%s in %.1f s" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - T0))
    for f in FAILS[:20]:
        print("  FAILED: " + f)
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
