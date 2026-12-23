"""The demo kind's mind, run against the real modules of the preview (nothing is written into the tree):

    cd <any worktree of the game> && PYTHONDONTWRITEBYTECODE=1 python3 -B <this file> [seed]

The real imports load the row and the text module (mount.py); four women go in through Devices.put, and Devices.update_held gives
them their seconds - body, Kind.tick, the mind, the face - as in the game.  Proven: every mode of the row is reached by her own
scores; every event word arrives, through the channel it has, with its mode, feelings, memory and line; both will flags change
what the device does by the factors the row says, in the world and out of it; every line and thought is drawn; the first sight."""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from mount import mount, PREVIEW                                   # noqa: E402

M = mount("demo", os.environ.get("TREE", PREVIEW), os.path.join(HERE, "tree"))
KS, CL, CM, D, PT, SOC = (M[k] for k in ("kindspec", "captive_lines", "captive_mind", "devices", "panel_text", "social"))
import hollowstand as HS                                            # noqa: E402  (the tree's tests/)

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 7
random.seed(SEED)                                                   # (the mind draws from the global dice)
FAILS = []
ROW = KS.SPECS["demo"]["mind"]
GAZES = {None, "alien", "human", "dart", "down", "up", "fellow", "player"}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class Stall:
    """One stall with up to four women, in the world."""
    def __init__(self, seed, women=1, **tags):
        self.H = HS.stand_h()
        self.hive = HS.v2_hive(self.H, kinds=("demo",))
        self.dev = HS.device(self.H, self.hive, "demo")
        self.k = D.KINDS["demo"]
        self.H.s.player.pos = [self.dev["a"][0] + 4.5, self.dev["a"][1] + 0.0, self.dev["a"][2] - 3.5]    # (near: far off, social life is frozen)
        self.w = []
        for i in range(women):
            n = HS.woman(self.H, "w%d" % i, seed=seed * 10 + i, age=30.0 + i)
            n.d["town"] = "t1"
            n.tags.update(tags)
            self.H.s.npcs.active[n.id] = n
            why = self.H.devices.put(n, self.dev["id"], i, by="a1")            # the framework's own door
            assert why is None, why
            self.w.append(n)

    def second(self, scale=1.0):
        s = self.H.s
        s.clock.scale = scale
        for _ in range(20):                          # (the server's ticks, one by one: each held woman is updated on every other
            s.clock.t += 0.05 * scale                #  one, by the parity of her id's hash - steps of 2 would miss half of them)
            s.tick_n += 1
            for n in self.w:
                if n.d.get("ahold"):
                    self.H.devices.update_held(n, 0.05, 0.05 * scale / 50.0, self.H.now())

    def said(self, n):
        return [t for i, t in self.H.s.npcs.said if i == n.id]


def beside(d):
    return {"kind": "person", "id": "x", "dist": d, "held": "demo", "taken": "h1", "name": "Ilsa"}


# ---------------------------------------------------------------- the tables the imports built
check("demo" in CM.MINDS and CM.KIND_MODES["demo"] == ROW["modes"], "the row's mind is in captive_mind's tables: %s" % (CM.KIND_MODES.get("demo"),))
print("     mode -> hold.m, class, words: " + "; ".join("%s -> %s, %s, '%s'" % (m, CM._hm("demo", m), CM._cls("demo", m) or "-", CM.WORDS.get(("demo", m)))
                                                         for m in ROW["modes"] + CM.EV_MODES["demo"]))
check(all(CM._hm("demo", m) in KS.DOC_MODES and CM._spec("demo", m)[5] in GAZES and ("demo", m) in CM.WORDS for m in ROW["modes"] + CM.EV_MODES["demo"]),
      "every mode, the event-only ones too, shows a documented hold.m, looks somewhere known and has the kind's own words")
check(CM.KLINES[-1:] == ("demo",) and CL.KLINES[-1:] == ("demo",) and PT.KLINES[-1:] == ("demo",), "all three loaders took klines/demo.py")


# ---------------------------------------------------------------- every mode, by her own scores
def scene(mode):
    """(a will the state must have) -> what to set on her before every second."""
    def f(n, ah, t):
        e, tg, st, med = n.mind.emotions, n.tags, n.stats, n.d["med"]
        n.percepts = []
        if mode == "endure":
            st.update(willpower=0.9, self_control=0.9); tg.update(disciplined=0.6, calm=0.9, anxious=0.0); e.update(fear=0.05, anger=0.0)
        elif mode == "press":
            tg.update(disciplined=1.0, calm=0.0, proud=0.0, kind=0.0); st.update(willpower=0.1, self_control=0.1); e.update(anger=0.0, fear=0.1)
        elif mode == "falter":
            st.update(courage=0.6, willpower=0.6); tg.update(proud=0.8, intellectual=0.0, disciplined=0.0, calm=0.0); e.update(anger=0.8, fear=0.5)
        elif mode == "skew":
            st.update(courage=0.8, willpower=0.9); tg.update(intellectual=1.0, disciplined=0.0, calm=0.0); e.update(anger=0.4, fear=0.0)
        elif mode == "whisper":
            tg.update(outgoing=1.0, kind=0.9, disciplined=0.0, calm=0.0); e.update(fear=0.1, anger=0.0); n.percepts = [beside(1.2)]
        elif mode == "panic":
            st.update(courage=0.0, self_control=0.0); tg.update(anxious=1.0, calm=0.0, disciplined=0.0); e.update(fear=0.95, anxiety=0.9)
        elif mode == "despair":
            st.update(willpower=0.1); tg.update(cheerful=0.0, disciplined=0.0, calm=0.0); e.update(sadness=0.9, fear=0.1, anger=0.0)
            CM._cm(n)["hope"] = 0.05
    return f


said_keys = set()
for mode in ROW["modes"]:
    first = None
    for attempt in range(4):
        s = Stall(SEED * 100 + attempt)
        n = s.w[0]
        f = scene(mode)
        want = [CL.fill(x, n, None, CM._fmt(s.H, n, CM._cm(n), n.d["ahold"])) for p in CL.LINES["demo." + mode] for x in p]
        own, first = [], None
        for t in range(150):
            f(n, n.d["ahold"], t)
            s.second()
            if n.ahold_rt.get("cm") == mode and first is None:
                first = t
            own = own or [x for x in s.said(n) if x in want]
            if first is not None and own:
                break
        if first is not None and own:
            break
    if own:
        said_keys.add(mode)
    check(first is not None, "%s [%s] reached %s s after the scene began, with a line of its own%s" % (
        mode, CM._hm("demo", mode), first, (": " + own[0]) if own else " (none drawn in this run)"))
check(said_keys == set(ROW["modes"]), "a line was said in every one of the %d modes" % len(ROW["modes"]))


# ---------------------------------------------------------------- every event word, through its own channel
def event(word, cause, secs=8, women=1):
    """The word's row -> what came of it on her: (mode shown, feelings moved, memory, line)."""
    s = Stall(SEED * 7 + 3, women=women)
    n = s.w[0]
    for _ in range(4):
        s.second()
    n.mind.emotions.update(fear=0.0, trust=0.0, surprise=0.0, affection=0.0, contentment=0.0, discomfort=0.0)
    CM._cm(n)["line_t"] = -1e9
    mem0, got = len(n.mind.memories), {"modes": set(), "feel": {}, "word": False}
    row, ah = ROW["events"][word], n.d["ahold"]
    tick0 = s.k.tick
    cls = type(s.k)
    seen = []

    def spy(self, *a):
        out = tick0(*a)
        seen.extend(out)
        return out
    cls_tick, cls.tick = cls.tick, spy
    try:
        for t in range(secs):
            before = dict(n.mind.emotions)
            cause(s, n, ah, t)
            s.second()
            got["modes"].add(n.ahold_rt.get("cm"))
            for emo, *_ in row[3]:
                got["feel"][emo] = max(got["feel"].get(emo, 0.0), n.mind.emotions.get(emo, 0.0) - min(before.get(emo, 0.0), 0.0))
    finally:
        cls.tick = cls_tick
    want = [CL.fill(x, n, None, CM._fmt(s.H, n, CM._cm(n), ah)) for p in CL.LINES.get((row[2] or "") % "demo" if row[2] else "", []) for x in p]
    line = next((x for x in s.said(n) if x in want), None)
    mem = [m["text"] for m in n.mind.memories[mem0:] if row[4] and m["text"] == row[4][0]]
    ok = (row[0] is None or row[0] in got["modes"]) and all(got["feel"].get(f[0], 0) > 0 for f in row[3]) and (row[2] is None or line) \
        and (row[4] is None or len(mem) == 1)
    check(ok, "event %-7s -> %s%s%s%s" % (word, "mode %s [%s]; " % (row[0], CM._hm("demo", row[0])) if row[0] else "", ", ".join(
        "%s +%.3f" % (f[0], got["feel"].get(f[0], 0.0)) for f in row[3]), ("; remembered once" if mem else ""), ("; said: " + line) if line else ""))


def by_clock(s, n, ah, t):
    if t == 0:
        ah["chime_t"] -= 200.0


def steady(s, n, ah, t):
    by_clock(s, n, ah, t)
    CM._force(s.w[1].ahold_rt, "demo", "press", 9.0, s.H.now())    # (the woman beside her gives the true beat)
    s.w[1].d["ahold"]["m"] = "press"


event("chime", by_clock)                                          # (1) a word Kind.tick returns
event("cramp", lambda s, n, ah, t: ah.update(ache=0.24999) or n.d["med"].update(strain=0.6) if t == 0 else None)
event("catch", lambda s, n, ah, t: s.dev["st"].update(err=0.4999) or ah.update(skew=1.0) if t == 0 else None)
event("step", steady, women=2)
event("lull", lambda s, n, ah, t: ah.update(falter=1.0) if t == 0 else None)
event("phrase", lambda s, n, ah, t: ah.update(phrase_ev="help") if t == 0 else None)        # (3) the panel's phrase verb sets this
s = Stall(SEED)
s.w[0].ahold_rt = s.w[0].ahold_rt or None
s.second()
s.w[0].ahold_rt.setdefault("ev", []).append("catch")              # (2) a word pushed from outside the tick (a verb, work())
s.second()
check(s.w[0].ahold_rt.get("cm") == "panic", "a word pushed into n.ahold_rt['ev'] from outside the tick reaches her on her next second")


# ---------------------------------------------------------------- the will flags
def hour(flag, v, secs=50):
    s = Stall(SEED + 5)
    n, ah = s.w[0], s.w[0].d["ahold"]
    b0 = ah["beats"]
    for _ in range(secs):
        ah.update(falter=0.0, skew=0.0)
        ah[flag] = v                                               # (pinned: what her mind writes each second is overwritten)
        s.second()
    return ah["beats"] - b0, s.dev["st"]["sy"], n.d["med"]["strain"]


a, b = hour("falter", 1.0), hour("falter", 0.0)
check(abs(a[0] / b[0] - 0.5) < 0.025, "falter 1.0 against 0.0: her beats x %.3f (the row: x (1 - 0.5 falter))" % (a[0] / b[0]))
a, b = hour("skew", 1.0), hour("skew", 0.0)
check(abs(a[1] / b[1] - 0.2) < 0.01, "skew 1.0 against 0.0: the beat runs true x %.3f (the row: x (1 - 0.8 skew))" % (a[1] / b[1]))
s = Stall(SEED + 6)
n, ah = s.w[0], s.w[0].d["ahold"]
top = {"falter": 0.0, "skew": 0.0}
for mode in ("falter", "skew"):
    f = scene(mode)
    for t in range(60):
        f(n, ah, t)
        s.second()
        top[mode] = max(top[mode], ah.get(mode, 0.0) if n.ahold_rt["cm"] == mode else 0.0)
check(min(top.values()) > 0.3, "in the modes that write them the flags really rise: falter %.2f, skew %.2f" % (top["falter"], top["skew"]))
sm = {"med": {"strain": 0.0}, "taken": {"dev": s.dev["id"], "slot": 0, "stage": "held"}}
s.k.bg(s.H, s.hive, s.dev, 0, "w0", sm, 50.0, s.H.now())
check(abs(sm["med"]["strain"] - 0.03 * (1 - 0.5 * ROW["bg"]["falter"])) < 1e-4, "out of the world the flag is the row's constant (%.2f): strain +%.4f in a game hour" % (
    ROW["bg"]["falter"], sm["med"]["strain"]))


# ---------------------------------------------------------------- a stand shared: her neighbour on the bench
s = Stall(SEED + 9, women=3)
for n in s.w:
    for o in s.w:
        if o is not n:
            SOC.bond(s.H, n.id, o.id, 0.9, s.H.now())
a, b, far = s.w
CM._force(CM._rt(s.H, a, s.H.now()), "demo", "falter", 30.0, s.H.now())
CM._force(CM._rt(s.H, b, s.H.now()), "demo", "press", 30.0, s.H.now())     # (or she takes it up herself, and passes it on)
s.second(), s.second()                                             # (her first mind second comes up to a second after she is put in)
ctx = lambda n, fel: SOC.context(s.H, n, s.hive, s.dev, "demo", {"fel": fel}, s.H.now())["boost"].get("falter", 0.0)     # noqa: E731
bo = ctx(b, [(a.id, 1.2, False, False), (far.id, 1.2, False, False)])
fo = ctx(far, [(b.id, 1.2, False, False), (a.id, 2.4, False, False)])
check(bo > 0.3 and fo == 0.0, "a faltering woman lifts the same mode of the woman beside her (+%.2f), not of the one two seats on (+%.2f)" % (bo, fo))
o = [(p, q) for p, q, _ in SOC._groups(s.hive) if p[0] == s.dev["id"]]
check(sorted((p[1], q[1]) for p, q in o) == [(0, 1), (1, 2), (2, 3)], "out of the world the pairs of the bench are its next seats: %s" % sorted((p[1], q[1]) for p, q in o))


# ---------------------------------------------------------------- every line and thought drawn
class Mgr:                                                          # (rating.mature: the 18+ notice accepted, strong language on or off)
    def __init__(self, on):
        self.s = type("S", (), {"mature_ack": on, "app": type("A", (), {"settings": {"gameplay": {"strong_language": on}}})()})()


rng = random.Random(SEED)
n_lines = n_thoughts = 0
bad = []
keys = ["demo." + x for x in ROW["lines"]] + ["sight.demo"]
for key in keys:
    for on, which in ((False, 0), (True, 1)):
        want = {p[which] for p in CL.LINES[key]}
        drawn = set()
        for _ in range(400):
            raw = CL.choose_line(CL.LINES, Mgr(on), key, None, rng)
            drawn.add(raw)
            if "{" in CL.fill(raw, n, None, {}):
                bad.append(raw)
        if not want <= drawn:
            bad.append((key, sorted(want - drawn)))
        n_lines += len(want)
    want, drawn = set(CL.THOUGHTS[key]), set()
    for _ in range(200):
        drawn.add(CL.think(key, n, rng))
    if not want <= drawn:
        bad.append((key, sorted(want - drawn)))
    n_thoughts += len(want)
check(not bad, "every line (%d, plain and strong) and every thought (%d) of %d keys is drawn, and no brace is left%s" % (n_lines, n_thoughts, len(keys), bad[:2] or ""))

# ---------------------------------------------------------------- the first sight, from another device of the hall
H = HS.stand_h()
hive = HS.v2_hive(H, kinds=("demo", "loom"))
stall, loom = HS.device(H, hive, "demo"), HS.device(H, hive, "loom")
n1, n2 = HS.woman(H, "s1", seed=3), HS.woman(H, "s2", seed=4)
for x, dv in ((n1, stall), (n2, loom)):
    H.s.npcs.active[x.id] = x
    H.devices.put(x, dv["id"], 0, by="a1")
H.s.player.pos = [loom["a"][0], loom["a"][1], loom["a"][2]]
M["ambient"].update(H, hive, H.now())
for t in range(300):
    H.s.clock.t += 0.1
    H.s.tick_n += 1
    H.devices.update_held(n2, 0.1, 0.002, H.now())
sight = [m["text"] for m in n2.mind.memories if "I saw what" in m["text"]]
line = [t for i, t in H.s.npcs.said if i == "s2" and t in {x for p in CL.LINES["sight.demo"] for x in p}]
check(len(sight) == 1 and line, "from a loom of the same hall she sees the stall once: '%s' and says: %s" % (sight[:1], line[:1]))

# ---------------------------------------------------------------- how it reads
s = Stall(SEED + 11)
n = s.w[0]
n.d["med"]["strain"] = 0.3
CM._force(CM._rt(s.H, n, s.H.now()), "demo", "skew", 20.0, s.H.now())
s.second()
print("\n---- the persona's clause (the language model's view of her)\n" + CM.persona_clause(n, s.H.s.npcs if hasattr(s.H.s.npcs, "now") else type(
    "Ctx", (), {"s": s.H.s, "now": lambda self: s.H.now(), "name_of": s.H.s.npcs.name_of, "active": s.H.s.npcs.active, "index": s.H.s.npcs.index,
                "town_name": lambda self, x: "Millbrook"})()))
print("---- the panel: she is %s    log: %s    a steadying hand: %s" % (CM.mode_words(n, n.ahold_rt["mode"]), PT.log_text("demo", "skew", {"slot": 3, "v": 11}), PT.done("demo", "steady")))
print("\n%d failure(s)" % len(FAILS))
sys.exit(1 if FAILS else 0)
