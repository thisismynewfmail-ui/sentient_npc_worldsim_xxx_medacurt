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


# a. a care verb that raises a published st key keeps it (Devices._act_kept is the legacy adapter's alone)
def care_st():
    W = world("demo", pack=G.PACK)
    r = act(W, "damp", None)
    show("care `damp` sets st.damp 0 -> 1", brief(r), "st.damp now", W.dev["st"].get("damp"), "(harsh: %s)" % DV.KINDS["demo"].harsh)


# b. which locks stay open
def open_locks():
    W = world("demo", pack=G.PACK)
    C = P.compiled("demo"); conn = FZ.Conn("c")
    for l, v, pl in (("pad", "guide", 0), ("toggles", "order", None), ("beat", "catch", None)):
        codes = []
        for _ in range(2):
            ent = FZ.view(W, conn, W.dev, 0, "held" if pl == 0 else "tamper")
            if (v, pl) not in ent:
                codes.append("not offered"); continue
            codes.append(FZ.act(W, conn, W.dev, v, pl, ent[(v, pl)], G.answer(W, C, v, pl, ent[(v, pl)]), 1)["code"])
        c = P.Ctx(W.H, W.hive, W.dev, DV.KINDS["demo"], C, pl, W.H.devices)
        show("%s lock, right twice" % C.locks[l].ltype, codes, "state", P.lock_state(c, C.locks[l])["st"], "record", (W.dev.get("sab") or {}).get(v))
        if l == "toggles":
            before = P.lock_answer(W.hive, W.dev, C.locks[l])
            AL.found(W.H, W.hive, W.dev, None, "a_wright")
            show("... after the hive found it (rekey)", before, "->", P.lock_answer(W.hive, W.dev, C.locks[l]), "state", P.lock_state(c, C.locks[l])["st"], "alarm %.2f" % W.hive["alarm"])


# c. lower_end rounds to a tenth: half of the honest ends round UP
def rounding():
    W = world("demo", pack=G.PACK)
    nid = W.dev["occ"][0]
    ups = 0
    for i in range(200):
        t = W.H.now() + 100.0 - i * 0.137
        got = DV.lower_end(W.H, nid, t)
        ups += got > t + 1e-6
    show("200 ends lowered through DV.lower_end: later than asked", ups)


# d. a phrase never reaches do_<verb>
def phrase_do():
    seen = []
    kind("tk_phr", do_speak=lambda self, *x: seen.append(1))
    cls = DV.KINDS["tk_phr"].__class__
    cls.controls = P.Controls(verbs=[Verb("speak", "care", on="slot", label="Speak", fx="phrase", arg=ArgSpec.keys("help"))])
    P.compile_controls(cls)
    W = world("tk_phr")
    n = W.H.s.npcs.active.get(W.dev["occ"][0])
    r = act(W, "speak", 0)
    show("phrase", brief(r), "do_speak ran", len(seen), "ahold.phrase_ev =", n.d["ahold"].get("phrase_ev"))


# e. two browsers at one device
def two_browsers():
    W = world("demo", pack=G.PACK)
    C = P.compiled("demo"); a, b = FZ.Conn("A"), FZ.Conn("B")
    lk = C.locks["toggles"]
    ans = P.lock_answer(W.hive, W.dev, lk); wrong = ans[::-1] if ans[::-1] != ans else ans[1:] + ans[:1]
    ea = FZ.view(W, a, W.dev, 0, "tamper"); eb = FZ.view(W, b, W.dev, 1, "held")
    show("A sees tamper, B place 1 of held; offered to A only", sorted({x[0] for x in ea} - {x[0] for x in eb}))
    codes = [FZ.go(W, a, t="hdev_act", pos=list(W.dev["a"]), a="order", slot=None, arg=wrong, rid=i)["code"] for i in range(3)]
    n0 = len([1 for c, m in W.H.s.sent if c is b])
    eb = FZ.view(W, b, W.dev, 1, "tamper")
    show("A answers wrong three times", codes, "offered to B now:", ("order", None) in eb)
    # each browser holds its own verb at the same time
    FZ.view(W, a, W.dev, 0, "tamper"); FZ.view(W, b, W.dev, 1, "tamper")
    ra = FZ.go(W, a, t="hdev_act", pos=list(W.dev["a"]), a="cover", slot=None, ph="down", rid=7)
    rb = FZ.go(W, b, t="hdev_act", pos=list(W.dev["a"]), a="cover", slot=None, ph="down", rid=8)
    rb2 = FZ.go(W, b, t="hdev_act", pos=list(W.dev["a"]), a="sigil", slot=None, ph="down", rid=9)
    W.H.s.tick_n += 30
    r1 = FZ.go(W, a, t="hdev_act", pos=list(W.dev["a"]), a="cover", slot=None, ph="up", rid=7)
    r2 = FZ.go(W, b, t="hdev_act", pos=list(W.dev["a"]), a="cover", slot=None, ph="up", rid=8)
    show("both hold `cover`; B a second verb; both let go", ra["code"], rb["code"], rb2["code"], "|", r1["code"], (r2 or {}).get("code"), (r2 or {}).get("text"))


# f. creative: what a hidden player leaves
def creative():
    W = world("demo", pack=G.PACK)
    W.H.s.player.gamemode = "creative"
    a0 = W.hive["alarm"]
    r = act(W, "wedge", None)
    show("creative: a jam", brief(r), "alarm +%.2f" % (W.hive["alarm"] - a0), "record", W.dev.get("sab"), "st.on", W.dev["st"].get("on"), "jam", W.dev.get("jam"))
    r = act(W, "override", 1)
    show("creative: the override", brief(r), "alarm +%.2f" % (W.hive["alarm"] - a0), "place 1 now", W.dev["occ"][1])


# g. what each release raises, a mass release, a sigil's
def alarms():
    W = world("demo", pack=G.PACK)
    a0 = W.hive["alarm"]
    r = act(W, "rise", None)
    show("free_all of 3", brief(r), "alarm +%.2f (0.35 + 2 x 0.10)" % (W.hive["alarm"] - a0), "freed through", type(W.H).__name__)


# h. a device verb as a step of a slot sequence: which place reaches do_
def step_place():
    got = []
    kind("tk_stp", slots=2, do_vent=lambda self, H, hive, dev, slot, arg, by, conn: got.append(slot) or dev["st"].update(x=1))
    cls = DV.KINDS["tk_stp"].__class__
    cls.controls = P.Controls(verbs=[Verb("vent", "release", label="Vent it"), Verb("free", "release", on="slot", label="Out", fx="free")],
                              seqs=[Seq("out", "release", steps=[Step("vent", done=lambda v: v["st.x"]), Step("free", done=lambda v: v["occ"] is None)])])
    P.compile_controls(cls)
    W = world("tk_stp")
    r = act(W, "vent", 1)
    show("a device verb as a step at place 1", brief(r), "do_vent got slot", got)


# i. an effect the kind's do_ refuses
def do_answers():
    out = {}
    for name, ret in (("none", None), ("text", "The lid is hot."), ("false", False), ("done_code", P.Done("Not enough steam.", code="nothing"))):
        key = "tk_ret_" + name
        kind(key, do_a=lambda self, H, hive, dev, *x, ret=ret: dev["st"].update(x=5) or ret)
        cls = DV.KINDS[key].__class__
        cls.controls = P.Controls(verbs=[Verb("a", "sabotage", label="A", effect="stop", alarm=Alarm(now=0.1))])
        P.compile_controls(cls)
        W = world(key)
        a0 = W.hive["alarm"]
        r = act(W, "a", None)
        show("do_ returns %r" % (ret if not isinstance(ret, P.Done) else "Done(code='nothing')",), brief(r), "st.x", W.dev["st"].get("x"), "st.on", W.dev["st"].get("on"), "alarm +%.2f" % (W.hive["alarm"] - a0))


# j. a per-place panel: a verb on another place than the one in view
def other_place():
    W = world("demo", pack=G.PACK)
    conn = FZ.Conn("c")
    FZ.view(W, conn, W.dev, 0, "held")
    show("still at place 1 while place 0 is in view", brief(FZ.go(W, conn, t="hdev_act", pos=list(W.dev["a"]), a="still", slot=1, rid=1)))


# k. a table that fails: the kind's module does not load, its basic kind stays
def bad_table():
    class Bad(DV.Kind):
        kind = "tk_bad"
        controls = P.Controls(verbs=[Verb("go_faster", "sabotage", label="Faster", effect="stop")])
    try:
        DV.register(Bad)
        show("registered?!")
    except ValueError as e:
        show("DV.register raises", type(e).__name__, str(e)[:170])


for name, fn in list(globals().items()):
    if callable(fn) and getattr(fn, "__module__", None) == __name__ and name not in ("kind", "world", "act", "show", "brief") and (not WANT or name in WANT):
        print("== " + name)
        try:
            fn()
        except Exception:
            import traceback
            traceback.print_exc()
