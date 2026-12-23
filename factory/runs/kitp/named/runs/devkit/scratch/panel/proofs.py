"""Scratch: each suspected fault or trap of the panel, run against the preview.  python3 -B proofs.py [name,...]"""
import collections, copy, json, os, sys
WANT = set((sys.argv[1] if len(sys.argv) > 1 else "").split(",")) - {""}
sys.argv = sys.argv[:1]
TREE = os.getcwd()
DEMO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "demo", "panel")
sys.path[:0] = [TREE, os.path.join(TREE, "tests"), DEMO]
sys.dont_write_bytecode = True
import gate as G                                                     # (argparse there reads sys.argv: none left)
from gate import FZ, HS, P, PM, T, DV, KS, errors, I, TP
from sentient.hollow import alarm as AL, economy as ECO
W_, Verb, Dial, Seq, Step, Lock, Cos, ArgSpec, Alarm = P.Wd, P.Verb, P.Dial, P.Seq, P.Step, P.Lock, P.Cos, P.ArgSpec, P.Alarm
GH = PM.GAME_HOUR
G.load()
import dev_demo


def kind(key, slots=1, base=DV.Kind, **kw):
    """A throwaway kind: attributes and methods by keyword, registered with a lenient row."""
    cls = type("K_" + key, (base,), dict(kind=key, slots=slots, label="Test " + key, describe="A test kind.", **kw))
    HS.standin_kind(key, cls=cls, slots=slots, st={"on": 0, "x": 0})
    return cls


def world(key, fill=True, seed=3, pack=()):
    G.KIND = key
    try:
        return G.world(fill=fill, seed=seed, pack=pack)
    finally:
        G.KIND = "demo"


def act(W, v, place, arg=None, tab=None, conn=None, ph=None):
    conn = conn or FZ.Conn("c")
    for t in ([tab] if tab else FZ.tabs_of(W, W.dev)):
        ent = FZ.view(W, conn, W.dev, place if place is not None else 0, t)
        if (v, place) in ent:
            ao = ent[(v, place)]
            if ph:
                return FZ.go(W, conn, t="hdev_act", pos=list(W.dev["a"]), a=v, slot=place, arg=arg, ph=ph, rid=1)
            return FZ.act(W, conn, W.dev, v, place, ao, arg, 1)
    return {"code": "not offered"}


def show(what, *a):
    print("  %-58s %s" % (what, "  ".join(str(x) for x in a)), flush=True)


def brief(r):
    return (r or {}).get("code"), (r or {}).get("text")


# 1. the economy says no, the panel says "It is done."
def eco_refusal():
    kind("tk_eco", do_a=lambda self, *x: None)
    cls = DV.KINDS["tk_eco"].__class__
    cls.controls = P.Controls(verbs=[Verb("numb", "sabotage", label="Numb it", effect="nerve_zero:@deck:1", needs="metal_or_plate", alarm=Alarm(now=0.1)),
                                     Verb("age", "sabotage", label="Age its book", effect="stale:hands"),
                                     Verb("cut", "sabotage", label="Cut the sap", effect="line_zero:sap:2")])
    P.compile_controls(cls)
    H = HS.stand_h(); FZ.stand_fix(H)
    from sentient.items.inventory import Inventory
    H.s.player.inv = Inventory(24); H.s.player.gamemode = "survival"; H.s.player.inv.add(I.make("chitin_plate", 1))
    hive = HS.v1_hive(H); dev = HS.device(H, hive, "tk_eco")
    H.s.player.pos = [dev["a"][0] + .5, dev["a"][1] + 1.0, dev["a"][2] + 1.5]
    X = type("X", (), {})(); X.H, X.hive, X.dev = H, hive, dev
    show("v1 hive, ECO.sabotage nerve_zero says", ECO.sabotage(H, hive, dev, "nerve_zero:@deck:1", "p"))
    a0 = hive["alarm"]
    r = act(X, "numb", None)
    show("v1 hive, the panel's answer to the same verb", brief(r), "alarm +%.2f" % (hive["alarm"] - a0), "record", dev.get("sab"),
         "plates left", sum(1 for s in H.s.player.inv.slots if s and s["k"] == "chitin_plate"))
    W = world("demo", pack=G.PACK)
    for eff in ("line_zero:mainspring@dev:0", "stock_spoil:salt:tray", "stock_spoil:salt:all", "stale:ledger", "stale:hands", "lockout:2", "false_sum", "shift_cut", "freeze:census:1",
                "nerve_zero:2:0.5", "line_zero:sap:2", "line_zero:nerve@deck:0", "jam", "stop", "break"):
        r = ECO.sabotage(W.H, W.hive, W.dev, eff, "p")
        show("v2 hive, ECO.sabotage %s" % eff, {k: r.get(k) for k in ("ok", "why")})


# 2. an argument the browser cannot choose
def browser_args():
    kind("tk_pick", do_mute=lambda self, H, hive, dev, slot, arg, by, conn: dev["st"].update(x=arg), do_feed=lambda self, *x: None,
         do_slow=lambda self, *x: None, do_tag=lambda self, *x: None)
    cls = DV.KINDS["tk_pick"].__class__
    cls.controls = P.Controls(
        tabs={"machine": [W_.button("two", "Two on one verb: the left", w="a.two0", arg=0), W_.button("two", "... the right", w="a.two1", arg=1)]},
        verbs=[Verb("mute", "sabotage", label="Mute a bell", arg=ArgSpec.pick(lambda c: [0, 1, 2])),
               Verb("feed", "care", label="Feed the trough", needs="food"),
               Verb("tag", "sabotage", label="Set a number", arg=ArgSpec.num(0, 5, 1, 0)),
               Verb("two", "sabotage", label="Two", arg=ArgSpec.pick(lambda c: [0, 1]), do="do_tag")])
    P.compile_controls(cls)
    G.KIND = "tk_pick"
    try:
        C = P.compiled("tk_pick")
        G.sec_browser(DV.KINDS["tk_pick"], C, P.struct(C, 1, None))
    finally:
        G.KIND = "demo"
        G.FAILS.clear()


# 3. holds the widget cannot make
def widget_holds():
    kind("tk_hold", do_a=lambda self, *x: None)
    cls = DV.KINDS["tk_hold"].__class__
    cls.controls = P.Controls(
        tabs={"machine": [W_.toggle("latch", src="st.x"), W_.button("quick", w="a.quick", hold=2.0, confirm="hold")]},
        verbs=[Verb("latch", "sabotage", label="Latch", hold=1.0, do="do_a"), Verb("quick", "sabotage", label="Quick", do="do_a")])
    P.compile_controls(cls)
    G.KIND = "tk_hold"
    try:
        C = P.compiled("tk_hold")
        G.sec_browser(DV.KINDS["tk_hold"], C, P.struct(C, 1, None))
    finally:
        G.KIND = "demo"
        G.FAILS.clear()


# 4. a lock on="slot" is one lock for every place
def slot_lock():
    kind("tk_slk", slots=3, do_turn=lambda self, H, hive, dev, slot, arg, by, conn: None)
    cls = DV.KINDS["tk_slk"].__class__
    cls.controls = P.Controls(verbs=[Verb("turn", "release", on="slot", label="Turn")], locks=[Lock("grille", "match", on="slot", verb="turn")])
    P.compile_controls(cls)
    W = world("tk_slk")
    C = P.compiled("tk_slk"); lk = C.locks["grille"]
    show("the answer at every place", P.lock_answer(W.hive, W.dev, lk))
    r = act(W, "turn", 0, arg=P.lock_answer(W.hive, W.dev, lk), tab="tamper")
    st = [P.lock_state(P.Ctx(W.H, W.hive, W.dev, DV.KINDS["tk_slk"], C, i, W.H.devices), lk)["st"] for i in range(3)]
    show("opened at place 0; the lock's state at 0, 1, 2", brief(r), st)
    W = world("tk_slk")
    ans = P.lock_answer(W.hive, W.dev, lk); wrong = [(x + 1) % 6 for x in ans]
    codes = [brief(act(W, "turn", 0, arg=wrong, tab="tamper"))[0] for _ in range(4)]
    st = [P.lock_state(P.Ctx(W.H, W.hive, W.dev, DV.KINDS["tk_slk"], C, i, W.H.devices), lk)["st"] for i in range(3)]
    show("three wrong at place 0; the state at 0, 1, 2", codes, st)


# 5. a goal session: stopping it without lowering her end first
def goal_stop():
    class Naive(dev_demo.Demo):
        def keep_ends(self, *a, **k):
            return None
    Naive.kind = "tk_naive"
    HS.standin_kind("tk_naive", cls=Naive, slots=3, st={"on": 0, "w": 0.05, "cover": 0, "slipped": 0, "damp": 0})
    W = world("tk_naive", pack=G.PACK)
    c0 = dict(P.MONOTONE)
    r = act(W, "still", 0)
    show("still without keep_ends", brief(r), {k: v for k, v in P.MONOTONE.items() if c0.get(k) != v})
    r = act(W, "dial", None, arg=["pace", 0.5])
    show("the dial pace without scale_session's end", brief(r), {k: v for k, v in P.MONOTONE.items() if c0.get(k) != v})
    r = act(W, "wedge", None)
    show("a jam without it", brief(r), {k: v for k, v in P.MONOTONE.items() if c0.get(k) != v})
    W = world("demo", pack=G.PACK)
    show("the demo's own still", brief(act(W, "still", 0)))
    P.MONOTONE.clear(); P.MONOTONE.update(c0)


# 6. vals() that writes
def writing_vals():
    class Writes(dev_demo.Demo):
        def look(self, dev, slot):
            return self.place(dev, slot)                         # (makes the place's record on the first read)

        def vals(self, H, hive, dev, slot, n, sm):
            dev.setdefault("proc", {})["seen"] = H.s.tick_n
            return super().vals(H, hive, dev, slot, n, sm)
    Writes.kind = "tk_writes"
    HS.standin_kind("tk_writes", cls=Writes, slots=3, st={"on": 0, "w": 0.05, "cover": 0, "slipped": 0, "damp": 0})
    bad = []
    for i in range(12):
        bad += FZ.walk("tk_writes", 50 + i, FZ.STEPS, collections.Counter())
    show("12 walks of a kind whose vals() writes", collections.Counter(b.split(":")[0] for b in bad), bad[:1])


# 7. an exposure() that raises: every verb refused
def broken_exposure():
    class Broken(dev_demo.Demo):
        def exposure(self, *a):
            raise KeyError("oops")
    Broken.kind = "tk_broken"
    HS.standin_kind("tk_broken", cls=Broken, slots=3, st={"on": 0, "w": 0.05, "cover": 0, "slipped": 0, "damp": 0})
    c0 = dict(P.MONOTONE)
    W = world("tk_broken", pack=G.PACK)
    show("a care verb with a raising exposure()", brief(act(W, "damp", None)), {k: v for k, v in P.MONOTONE.items() if c0.get(k) != v})
    P.MONOTONE.clear(); P.MONOTONE.update(c0); errors.reset()


# 8. items from a verb that is not loot
def items_care():
    kind("tk_items", do_give=lambda self, *x: P.Done("You are given bread.", items=[{"k": "bread", "n": 1}]))
    cls = DV.KINDS["tk_items"].__class__
    cls.controls = P.Controls(verbs=[Verb("give", "care", label="Ask for bread")])
    P.compile_controls(cls)
    W = world("tk_items")
    show("Done(items=...) from a care verb", brief(act(W, "give", None)), "in the pack:", [s for s in W.H.s.player.inv.slots if s])


# 9. a step's verb placed as a button too: the order is not held
def placed_alone():
    def mk(tabs):
        k = "tk_alone_b" if tabs else "tk_alone_a"
        kind(k, do_one=lambda self, H, hive, dev, *x: dev["st"].update(x=1), do_two=lambda self, H, hive, dev, *x: dev["st"].update(x=2))
        cls = DV.KINDS[k].__class__
        cls.controls = P.Controls(tabs=tabs, verbs=[Verb("one", "sabotage", label="One"), Verb("two", "sabotage", label="Two")],
                                  seqs=[Seq("s", "sabotage", on="device", label="In order", steps=[Step("one", done=lambda v: (v["x"] or 0) >= 1), Step("two", done=lambda v: (v["x"] or 0) >= 2)])])
        P.compile_controls(cls)
        return k
    for tabs in ({}, {"machine": [W_.button("two")]}):
        W = world(mk(tabs))
        show("step two before step one, %s" % ("also a button" if tabs else "only a step"), brief(act(W, "two", None)))


# 10. cap_gh and cd: per device or per place
def limits():
    kind("tk_lim", slots=3, do_a=lambda self, *x: None)
    cls = DV.KINDS["tk_lim"].__class__
    cls.controls = P.Controls(verbs=[Verb("a", "care", on="slot", label="A", cd=60.0), Verb("b", "care", on="slot", label="B", cap_gh=2, do="do_a"),
                                     Verb("speak", "care", on="slot", label="Speak", fx="phrase", arg=ArgSpec.keys("help"))])
    P.compile_controls(cls)
    W = world("tk_lim")
    show("cd=60: place 0 twice, then place 1", [act(W, "a", i)["code"] for i in (0, 0, 1)])
    show("cap_gh=2: places 0, 1, 2", [act(W, "b", i)["code"] for i in (0, 1, 2)])


# 11. the fuse that drops back
def fuse_drop():
    W = world("demo", fill=False, pack=G.PACK)
    H, dev = W.H, W.dev
    show("open, push", brief(act(W, "ov_open", None)), brief(act(W, "ov_push", None)))
    w = HS.woman(H, "late", seed=5)
    FZ.hold_with_clock(H, W.hive, dev, w, 0)
    H.s.clock.t += 6.0
    P.tick_live(H.devices, force=True)
    show("someone sat down before it went: broken?", bool(dev.get("broken")), "the log:", [e["text"] for e in H.devices.logs.get(dev["id"]) or ()])


# 12. words: which text wins
def words():
    kind("tk_say", do_a=lambda self, *x: P.Done("The kind's own words."), do_b=lambda self, *x: None, do_c=lambda self, *x: None)
    cls = DV.KINDS["tk_say"].__class__
    cls.controls = P.Controls(verbs=[Verb("a", "care", label="A"), Verb("b", "care", label="B"), Verb("c", "sabotage", label="C"), Verb("d", "sabotage", label="D", effect="stale:hands")],
                              locks=[Lock("k", "timing", verb="c", ok_text="The lock's words.")])
    P.compile_controls(cls)
    T.DONE[("tk_say", "a")] = "klines a"; T.DONE[("tk_say", "b")] = "klines b"; T.DONE[("tk_say", "c")] = "klines c"
    W = world("tk_say")
    show("Done(text) / klines DONE / class line", brief(act(W, "a", None)), brief(act(W, "b", None)), brief(act(W, "d", None)))


# 13. per-variant tabs through a callable
def variants():
    kind("tk_var", do_a=lambda self, *x: None)
    cls = DV.KINDS["tk_var"].__class__
    cls.controls = P.Controls(tabs=lambda var: {"machine": [W_.note("n", "Note", src="'tall'" if var == "tall" else "'low'")] + ([W_.meter("h", "Height", src="st.x")] if var == "tall" else [])},
                              verbs=[Verb("a", "care", label="A")])
    P.compile_controls(cls)
    C = P.compiled("tk_var")
    show("structures of var None and 'tall'", [(P.struct(C, 1, v).sig, list(P.struct(C, 1, v).view["machine"])[-3:]) for v in (None, "tall")])


# 15. a lock whose verb is refused: what the browser is told
def lock_when():
    kind("tk_lkw", do_turn=lambda self, *x: None)
    cls = DV.KINDS["tk_lkw"].__class__
    cls.controls = P.Controls(verbs=[Verb("turn", "sabotage", label="Turn", when=lambda c: "Not while it runs.")], locks=[Lock("k", "order", verb="turn")])
    P.compile_controls(cls)
    W = world("tk_lkw")
    C = P.compiled("tk_lkw")
    conn = FZ.Conn("w")
    ent = FZ.view(W, conn, W.dev, 0, "tamper")
    show("the lock's value in the browser", P.values(W.H, W.hive, W.dev, 0, "tamper", W.H.devices).get("lk.k"), "offered:", ("turn", None) in ent)
    r = FZ.go(W, conn, t="hdev_act", pos=list(W.dev["a"]), a="turn", slot=None, arg=P.lock_answer(W.hive, W.dev, C.locks["k"]), rid=1)
    show("the right answer sent all the same", brief(r))


# 16. plain names against dotted sources in a device verb's `when`
def plain_or_dotted():
    n = [0]

    def vals(self, H, hive, dev, slot, nn, sm):
        n[0] += 1
        return {"x": dev["st"].get("x")}
    for key, name in (("tk_plain", "x"), ("tk_dotted", "st.x")):
        kind(key, vals=vals, do_a=lambda self, *x: None)
        cls = DV.KINDS[key].__class__
        cls.controls = P.Controls(verbs=[Verb("a" + c, "sabotage", label="A" + c, do="do_a", when=lambda c, name=name: None if not c.v[name] else "No.") for c in "bcdefgh"])
        P.compile_controls(cls)
        W = world(key)
        n[0] = 0
        P.values(W.H, W.hive, W.dev, 0, "tamper", W.H.devices)
        show("seven device verbs whose when reads c.v[%r]" % name, "vals() ran", n[0], "times a pass")


# 17. the browser's own text of a lock with other tries than three
def tries():
    src = open(os.path.join(TREE, "web", "js", "hollow", "widgets.js"), encoding="utf-8").read().splitlines()
    for i, l in enumerate(src, 1):
        if "LOCK_TRIES" in l:
            show("widgets.js:%d" % i, l.strip()[:150])


# 18. a do_ that changes the player's pack, then the monitor undoes the act
def undone_pack():
    class Pack(dev_demo.Demo):
        def do_still(self, H, hive, dev, slot, arg, by, conn):
            H.s.player.inv.remove("bread", 1)
            dev["occ"] and self.place(dev, slot).update(still=True)      # (no keep_ends: the monitor undoes it)
    Pack.kind = "tk_pack"
    HS.standin_kind("tk_pack", cls=Pack, slots=3, st={"on": 0, "w": 0.05, "cover": 0, "slipped": 0, "damp": 0})
    c0 = dict(P.MONOTONE)
    W = world("tk_pack", pack=G.PACK)
    r = act(W, "still", 0)
    show("undone; the bread is", brief(r), "still there" if any(s and s["k"] == "bread" for s in W.H.s.player.inv.slots) else "gone")
    P.MONOTONE.clear(); P.MONOTONE.update(c0)


# 14. the plan's own commands
def commands():
    sys.argv = ["x", "--kind", "lung"]
    show("fuzz: --kind lung read as --kinds", FZ._arg("--kinds"))
    sys.argv = ["x"]
    names = {s.__name__[4:] for s in TP.SECTIONS}
    show("panel: is 'lung' (the word after --kind) a section?", "lung" in names, "-> no section runs")


for name, fn in list(globals().items()):
    if callable(fn) and getattr(fn, "__module__", None) == __name__ and name not in ("kind", "world", "act", "show", "brief") and (not WANT or name in WANT):
        print("== " + name)
        try:
            fn()
        except Exception:
            import traceback
            traceback.print_exc()
