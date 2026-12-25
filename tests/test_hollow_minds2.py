"""The captive mind v2 (economy_minds.md 7; plan.md WP-24): MindSpec, the ambient record, social life - checked on the
v1 kinds and on a synthetic MindSpec kind ("strand": a ring of four seats, its own modes, events, will flag, scores,
feelings, body text, words from a per-kind text module, a first-sight kind), on stand-ins, then in a real world.

  M1  every mode reached: the synthetic kind's (scenarios by each mode's documented hold.m, three attempts of 90 s, the
      v1 pattern) and a sample of the v1 kinds' (their full coverage is tests/test_hollow_captive_mind.py's);
  M2  every event word reaches her mind: its forced mode (when the kind has it), its line, its feelings, its memory once
      - the synthetic kind's own words and the v1 EVENTS; the player's phrases and taps (G-11: PHRASE_FX, each key
      weaker when repeated, help a rumour, a tap's strike);
  M3  U-W for every will flag: the synthetic kind's falter read through kindspec.will (flag 1.0 vs 0.0 over the same
      game hour within 5% of the documented factor, and its background constant out of the world); the v1 kinds' flags
      written by the one formula and read by their devices (the Memory Loom reads slower, the Echo learns slower);
  M4  every SPEC hold.m (shared, per kind, HM_OVER) one of the 32 documented modes; the v1 rows agree with the v1
      tables (modes, hold.m, will, line prefix, pains, persona); the klines loader merges a kind's words and refuses a
      module that breaks the rules;
  M5  the ambient words: the record only near (background.ambient_on), precedence, one word per 20 real s, only in the
      world, the brave watch the dark, a first sight once, a v1 hive's dark and light, on_return after a stopped heart
      (and not in stasis); a change found after the hive was far is no news; the loose and the penned hear the same
      record, for hope and fear only;
  M6  social: ties grow and fade (closed form, one step = many), seeding (kin, townswomen), rumours pass in the world
      (rates within 20% over 2,000 s) and in the background (the q formula), caps hold, a plan forms, ripens, waits for
      its window, triggers the plan's escape and dissolves when a member is moved; contagion (a neighbour's stand raises
      the same mode); F2: social life writes no note, no placement, no device record (but the whisper log); then
      - a plan's whole life: every cause of a window and nothing else opens one, who goes first and who follows, the way
        found shut (and tried again only for a better cause), caught, moved, all out (sec_plan_life);
      - the others keep with the one who went first on their own feet, in a small real world: round a wall, at a door with
        her, never set down beside her, and alone again when the way between them is shut (sec_together);
      - a door read by its leaves and its lock; one gone slack gives to her weight, sooner to a strong woman and to two of
        them; what she knows of a door is true while it is so; a plan through a slack door on a real factory's decks, on
        foot from deck to deck (sec_doors);
      - a pen whose door has fallen or stands open with none of theirs about it holds nobody: she walks out of it, and
        clear of it her record says loose (sec_open_pen);
      - a pen passes a rumour at the same rate watched or not, aloud and heard, and never to a woman asleep (sec_pens);
  M7  the word scans over every new line, thought, rumour key, ambient word and memory, and everything said, thought and
      remembered in these runs; the one she calls out for is never a child of hers;
  M8  <= 0.05 ms a held captive a world tick (v2 context, ambient and social included);
  R2  (routed from WP-02, finding G) inside a hive's walls her run for the gate holds against the game's own away-escape
      on a forced interrupt;
  D4  the Memory Loom's gaps told only while they last; D8 the lasting harm counts only distressing kinds;
  G   the shared ground (WP KITW): unconscious, event words, a faulty kind, memories, flinch, promises, neighbours, a dropped hive;
  W   a world with hives (~25 s): no error, the minds tick with the v2 context, the records are bounded.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_minds2.py [--no-world | --unit] [seed]
    ... --kind <key>[,<key>]        M1, M2, M4 and M7 for these kinds alone
"""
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

import hollowstand as HS                                    # noqa: E402
import test_hollow_captive_mind as CMT                      # noqa: E402  (its stand-ins: FakeH, person, put, run, scen)
from sentient.hollow import captive_mind as CM              # noqa: E402
from sentient.hollow import captive_lines as CL             # noqa: E402
from sentient.hollow import kindspec as KS                  # noqa: E402
from sentient.hollow import social as SOC                   # noqa: E402
from sentient.hollow import ambient as AMB                  # noqa: E402
from sentient.hollow import devices as D                    # noqa: E402
from sentient.hollow import background as BG                # noqa: E402
from sentient.hollow import economy as ECO                  # noqa: E402
from sentient.world import blocks as B                      # noqa: E402

FAILS = []
GH = KS.GAME_HOUR
DAY = KS.GAME_DAY
# the design's numbers (economy_minds.md 7.5, 7.6, Appendix A): the checks hold the code to these, not to its own constants
D_TIE_GROW, D_TIE_FADE, D_TIE_KIN, D_TIE_TOWN = 0.02, 0.01, 0.8, 0.3
D_Q_BG, D_P_WORLD, D_CONTAGION = 0.6, 0.05, 0.4
D_TIES_MAX, D_KNOW_MAX, D_RUM_MAX, D_PLANS_MAX = 12, 8, 32, 8
D_WORD_GAP = 20.0
D_AGAIN = 300.0                 # clock s: a way found shut is not run again sooner (her own run's rule: captive_mind)
TEXTS = []                      # every string to scan (M7)


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


# ====================================================================== the synthetic MindSpec kind
KIND = "strand"
MIND = {
    "modes": ("endure", "falter", "whisper", "watch", "slump", "despair", "panic"),
    "hm": {"falter": "resist", "whisper": "talk"},
    "spec": {"falter": (0.4, 0.1, 1.0, (10.0, 16.0), "down", None), "whisper": (0.05, 0.1, 0.9, (10.0, 16.0), "fellow", None)},
    "class": {"falter": "resisting"},
    "scores": "scores",
    "events": {"bell": ("panic", 3.0, "strand.bell", [("fear", 0.2, "a bell behind me"), ("surprise", 0.4)],
                        ("A bell rang behind me while I was held on the ring", -0.5, 0.6)),
               "lancet": ("endure", 3.0, "strand.lancet", [("disgust", 0.08, "the lancet")], None),
               "phrase": ("watch", 4.0, "strand.phrase", [("hope", 0.1, "a voice from outside")], None),
               "tap": ("watch", 2.0, "strand.tap", [("hope", 0.1, "a tap on the plate")], None),
               # events whose forced mode is not one of the kind's own (the design's rows: the Consoler's phrase ->
               # watch, the Thorn's fever -> sag): one with a shared SPEC row, one only a documented hold.m
               "voice": ("listen", 6.0, "strand.voice", [("sadness", 0.2, "a voice I knew")], None),
               "ache": ("sag", 5.0, "strand.ache", [("fear", 0.1, "the ache in my wrists")], None)},
    "will": {"falter": "falter"},
    "reads": {"falter": "the grade it measures x (1 - 0.35 falter)"},
    "readers": {"falter": "Strand.tick"},
    "bg": {"falter": 0.15},
    "context": ("tone", "hb"),
    "words": {"falter": "faltering on purpose", "whisper": "whispering to the woman beside her"},
    "pains": "strand", "persona": "strand", "body_text": "body_text",
    "lines": ("enter", "endure", "falter", "whisper", "watch", "slump", "despair", "panic", "bell", "lancet", "phrase", "tap",
              "voice", "ache"),
}
FALTER_K = 0.35
FALTER_BG = 0.15
KLINES_SRC = '''LINES = {
    "strand.enter": [("A ring of seats - they are fastening me in.", "A ring of seats - they're fastening me in, damn them."),
                     ("Four of us, facing in. What is this?", "Four of us, facing in. What the hell is this?"),
                     ("Cold rails at my wrists. Don't panic.", "Cold rails at my wrists. Don't you panic."),
                     ("It turns. The whole ring turns.", "It turns - the whole bloody ring turns.")],
    "strand.endure": [("Breathe. It measures. Let it.", "Breathe. Let the thing measure, damn it."),
                      ("Hold still and it is quicker.", "Hold still and it's quicker."),
                      ("Count the turns.", "Count the bloody turns."),
                      ("Not forever. Nothing is forever.", "Not forever. Nothing's forever.")],
    "strand.falter": [("Slower. Let it think I'm weak.", "Slower. Let the bastard think I'm weak."),
                      ("I can do less than this. Watch me.", "I can do a damned sight less than this."),
                      ("Make it read me wrong.", "Make the cursed thing read me wrong."),
                      ("They won't have my best.", "They'll never have my best.")],
    "strand.whisper": [("Are you awake? Listen.", "Are you awake? Listen to me."),
                       ("Say nothing. Just listen.", "Say nothing - just listen."),
                       ("Lean close. Quietly.", "Lean close. Quietly, for gods' sake."),
                       ("I've heard something. Pass it on.", "I've heard something. Pass it on.")],
    "strand.watch": [("Learn the ring. Learn its turns.", "Learn the ring - learn its turns."),
                     ("Who comes, who goes.", "Who comes and who goes."),
                     ("There's a pattern to it.", "There's a damned pattern to it."),
                     ("Remember every face.", "Remember every face.")],
    "strand.slump": [("I can't hold my head up.", "I can't hold my bloody head up."),
                     ("So tired.", "So damned tired."),
                     ("Let me rest. Just a moment.", "Let me rest - just a moment."),
                     ("My arms are lead.", "My arms are lead.")],
    "strand.despair": [("Nobody is coming for us.", "Nobody's coming for us."),
                       ("Round and round. Forever.", "Round and round, forever."),
                       ("I want to go home.", "I want to go home."),
                       ("What's the use.", "What's the bloody use.")],
    "strand.panic": [("Let me off - let me off!", "Let me off this - let me off!"),
                     ("It's turning faster!", "It's turning faster - gods!"),
                     ("Help! Somebody!", "Help! Somebody, for gods' sake!"),
                     ("I can't breathe in here!", "I can't breathe in here!")],
    "strand.bell": [("A bell - behind me!", "A bell - behind me, damn it!"),
                    ("What was that bell?", "What the hell was that bell?"),
                    ("That bell - what does it mean?", "That bell - what does it mean?"),
                    ("Bells. Always bells.", "Bells. Always the damned bells.")],
    "strand.lancet": [("A sting at my arm. Breathe.", "A sting at my arm - breathe."),
                      ("It pricked me. It's taking a drop.", "It pricked me - it's taking a drop."),
                      ("Just a drop. Just a drop.", "Just a drop. Only a drop."),
                      ("Again with the lancet.", "Again with the damned lancet.")],
    "strand.phrase": [("Someone said help is coming. Did you hear?", "Someone said help is coming - did you hear?"),
                      ("A voice from outside. A real voice.", "A voice from outside - a real one."),
                      ("Say it again. Please say it again.", "Say it again - please, say it again."),
                      ("I heard you. I heard you.", "I heard you. Gods, I heard you.")],
    "strand.voice": [("That voice - I know that voice.", "That voice - gods, I know that voice."),
                     ("Someone's singing. Like at home.", "Someone's singing - like at home, damn them."),
                     ("Is that you? Is that really you?", "Is that you? Is it really you?"),
                     ("Don't stop. Please, keep talking.", "Don't stop - please, keep talking.")],
    "strand.ache": [("My wrists ache. Breathe through it.", "My wrists ache - breathe through it, damn it."),
                    ("Everything aches. Let me sag a moment.", "Everything aches. Let me sag a bloody moment."),
                    ("The rails bite. Hold on.", "The rails bite. Hold on, curse them."),
                    ("Just an ache. It passes.", "Just an ache. It bloody passes.")],
    "strand.tap": [("Taps. Someone's tapping.", "Taps - someone's tapping."),
                   ("Long, short, long. I know that.", "Long, short, long - I know that one."),
                   ("Someone out there is with us.", "Someone out there is with us."),
                   ("Tap back. Tap back.", "Tap back, damn it, tap back.")],
    "sight.strand": [("A ring of women, turning. Gods.", "A ring of women turning - gods."),
                     ("They sit them in a circle and turn them.", "They sit them in a circle and turn them, the bastards."),
                     ("Like beads on a wheel.", "Like beads on a bloody wheel."),
                     ("Don't look. Don't look at them.", "Don't look at them - don't.")],
}
THOUGHTS = {k: ["Hold on.", "Remember this.", "Not forever."] for k in LINES}
PERSONA = "You sit fastened in one seat of a turning ring of four, facing the other women; it measures you as it turns."
WORDS = {"endure": "enduring the ring", "watch": "watching the ring turn", "slump": "slumped in the ring",
         "sag": "sagging against the rails"}
PAINS = "the rails at my wrists, the seat that turns"
'''
_KPKG = []


def _klines_pkg():
    """A per-kind text module for the synthetic kind, in a package outside the repository (the loaders' real path)."""
    if _KPKG:
        return _KPKG[0]
    d = tempfile.mkdtemp(prefix="wp24_klines_")
    pkg = "wp24klines_%d" % os.getpid()
    os.makedirs(os.path.join(d, pkg))
    with open(os.path.join(d, pkg, "__init__.py"), "w") as f:
        f.write("KINDS = (%r,)\n" % KIND)
    with open(os.path.join(d, pkg, "%s.py" % KIND), "w") as f:
        f.write(KLINES_SRC)
    sys.path.insert(0, d)
    _KPKG.append(pkg)
    return pkg


class Strand(D.Kind):
    kind = KIND
    label = "Stand-in Ring"
    noun = "the turning ring"
    slots = 4
    pose = KIND
    verbs = {"free": "release"}

    def st0(self, dev):
        return {"on": True, "grade": 0.0}

    def scores(self, c, d, cm, now):
        """The carousel's own term for falter (0.7 resist + 0.3 will + 0.2 courage); the rest from the drives."""
        return {"falter": d["resist"] * 0.7 + c["will"] * 0.3 + c["courage"] * 0.2 - 0.25, "endure": d["endure"]}

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        falter = KS.will(ah, "falter", FALTER_BG)
        st = dev.setdefault("st", {})
        st["grade"] = st.get("grade", 0.0) + max(0.0, dtc) / GH * (1.0 - FALTER_K * falter)
        return []

    def bg_rate(self):
        return 1.0 - FALTER_K * KS.will(None, "falter", FALTER_BG)

    def feel(self, H, n, ah, rt, cm, c, now, dt):
        n.mind.approach("discomfort", 0.2, 0.05, None, "the seat turning under me", None, now)

    def body_text(self, n, now):
        return "The ring turns you slowly; your wrists ache in the rails."


def strand_kind():
    """Register the synthetic kind (row + Kind), build its mind tables and merge its text module."""
    HS.standin_kind(KIND, cls=Strand, slots=4, holds=True, capacity=True, pose=(KIND,) * 4, mind=MIND,
                    social={"adjacent": "ring", "range": 3.0, "channel": "whisper"},
                    amb={"sight": True, "adds": ()}, distressing=True,
                    body={"fed": True, "warmth": 0.9, "exertion": 0.05, "temp_band": (35.9, 37.7),
                          "touches": (("l_forearm", "pressure", 0.2),), "stasis": False, "conscious_floor": 0.0,
                          "posture": "seated"})
    CM.load_minds((KIND,))
    pkg = _klines_pkg()
    CL.load_klines(package=pkg, kinds=(KIND,))
    CM.load_klines(package=pkg, kinds=(KIND,))


# ====================================================================== shared stand-in helpers
def fresh_cm_world(seed):
    """test_hollow_captive_mind's stand-in hive and session (one v1 hive "h1" with a gate and a pen)."""
    random.seed(seed)
    return CMT.FakeH()


def held(H, nid, kd, seed, **tags):
    n = CMT.person(H, nid, random.Random(seed), **tags)
    dev, k = CMT.put(H, n, kd)
    return n, dev, k


def tick_n(H, n, dev, k, secs, events=None, setup=None, modes=None):
    CMT.run(H, n, dev, k, secs, setup=setup, events=events, modes=modes)


class Blocks:
    """A little block world for the captives' own walks: rock below y 64, air above it, and what is set (doors, walls)."""
    def __init__(self):
        self.b = {}
        self.sets = []

    def get(self, x, y, z):
        v = self.b.get((int(x), int(y), int(z)))
        return v[0] if v is not None else (B.bid("stone") if y < 64 else 0)

    def get_meta(self, x, y, z):
        v = self.b.get((int(x), int(y), int(z)))
        return v[1] if v is not None else 0

    def set(self, x, y, z, bid, meta=0, cause=None):
        self.b[(int(x), int(y), int(z))] = (bid, meta)
        self.sets.append(((int(x), int(y), int(z)), bid, meta, cause))


class Doing:
    """The NPC manager as a captive's own action sees it: real paths over the block world, its calls kept (what she says,
    the doors she beats on, the tries that fail her)."""
    def __init__(self, H):
        self.H, self.s, self.world, self.active = H, H.s, H.s.world, H.s.npcs.active
        self.brains = H.s.npcs.brains
        self.said, self.pounds, self.tries, self.tele, self.doors, self.dmg = [], [], [], [], [], {}

    def now(self):
        return self.H.now()

    def situation(self, n):
        from sentient.ai import situation as SIT
        return SIT.state(n)

    def entity_pos(self, eid):
        return self.s.npcs.entity_pos(eid)

    def known_pos(self, n, tid, max_age=20.0):
        return self.entity_pos(tid)

    def escape_goal(self, n):
        return (500, 64, 440)

    def path_cost(self, n):
        return None

    def path_budget(self, n, k):
        return 4000

    def on_door(self, x, y, z, opened, by=None):
        self.doors.append(((int(x), int(y), int(z)), opened))

    def teleport_near(self, n, pos, ground=False):
        self.tele.append((n.id, list(n.pos), list(pos)))
        n.pos = [pos[0], pos[1], pos[2]]

    def pound(self, n, x, y, z, hard=1.0):
        self.pounds.append((n.id, (x, y, z)))

    def block_damage(self, cell, add):
        self.dmg[tuple(cell)] = self.dmg.get(tuple(cell), 0.0) + add
        return self.dmg[tuple(cell)]

    def captive_try(self, n, what, w=1.0):
        self.tries.append((n.id, what))

    def say(self, n, text):
        self.said.append((n.id, text))

    def shout(self, n, text, kind="shout"):
        self.said.append((n.id, text))

    def is_night(self):
        return self.s.npcs.is_night()

    def weather_here(self, n):
        return {}


def gate_blocks(H, meta=None, wide=1):
    """The stand-in v1 hive's gate in a block world: its seal-door (both halves; `wide` leaves) standing at gate_doors in
    the hive's wall, shut and locked (or as meta says).  Returns the world."""
    w = H.s.world = Blocks()
    x0, y0, z0 = H.hives["h1"]["a"]["gate_doors"][0]
    H.hives["h1"]["a"]["gate_doors"] = [[x0 + i, y0, z0] for i in range(wide)]
    for x in range(x0 - 30, x0 + 31):
        for y in range(y0, y0 + 4):
            w.set(x, y, z0, B.bid("stone"))
    for c in H.hives["h1"]["a"]["gate_doors"]:
        for y in (c[1], c[1] + 1):
            w.set(c[0], y, c[2], B.bid("hollow_door"), B.DOOR_LOCKED if meta is None else meta)
    return w


def loose_in(H, nid, seed, pos=(500.5, 64.0, 500.5), stage="loose", **tags):
    """One of the hive's captives in the world and out of any device: loose in its halls (or shut in a pen)."""
    n = CMT.person(H, nid, random.Random(seed), **tags)
    n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 3000, "how": "grab", "stage": stage, "items": 0, "known": {}}
    H.s.npcs.index[nid]["taken"] = dict(n.d["taken"])
    n.pos = [float(v) for v in pos]
    n.vel = [0.0, 0.0, 0.0]
    n.body.energy = 1.0
    cap = H.hives["h1"].setdefault("captives", [])
    if nid not in cap:
        cap.append(nid)
    H.s.npcs.s = H.s
    H.s.npcs.weather_here = lambda m: {}
    return n


def drive(H, n, act, ctx, secs, dt=0.1, each=None):
    """Her action run for secs seconds (its start first): (started, how it ended or "run", seconds)."""
    if not act.start(n, ctx):
        act.stop(n, ctx)
        return False, "no start", 0.0
    t, r = 0.0, "run"
    while t < secs and r == "run":
        H.s.clock.t += dt
        t += dt
        r = act.step(n, ctx, dt)
        if each is not None:
            each(t)
    if r != "run":
        act.stop(n, ctx)
    return True, r, round(t, 1)


def drive_all(H, ctx, acts, secs, dt=0.1, each=None):
    """Several women's actions run side by side for secs seconds ([(her, action)], each her brain's current one):
    {id: how it ended or "run"}."""
    res = {}
    for n, act in acts:
        ctx.brains[n.id].current = act
        res[n.id] = "run" if act.start(n, ctx) else "no start"
    t = 0.0
    while t < secs and "run" in res.values():
        H.s.clock.t += dt
        t += dt
        for n, act in acts:
            if res[n.id] != "run":
                continue
            res[n.id] = act.step(n, ctx, dt)
            if res[n.id] != "run":
                act.stop(n, ctx)
                ctx.brains[n.id].current = None
        if each is not None:
            each(t)
    return res


def offers(H, n, br=None, first=()):
    """What her mind offers her now (captive_mind.candidates; first: what the brain had before it): [(score, action class,
    its kw)], best first."""
    out = [[s_, c, "", {}] for s_, c in first]
    CM.candidates(br or CMT.Brain(n), H.s.npcs, n, out, lambda s_, c, w, **kw: out.append([s_, c, w, kw]), None)
    return sorted(((o[0], o[1], o[3]) for o in out), key=lambda o: -o[0])


def harvest_texts(H):
    mgr = H.s.npcs
    out = [x[2] for x in mgr.said]
    for n in list(mgr.active.values()):
        if hasattr(n, "mind"):
            out += [t for _, t in n.mind.thoughts]
            out += [m.get("text", "") for m in n.mind.memories]
    return out


# ====================================================================== M4 - the tables and the rows
def row_against_tables(k):
    """What the built tables say of a live MindSpec kind against its row (load_minds' and the loaders' work), and what a
    captive of a live kind may never lack: a line for every key the row names, words, pains, a persona."""
    m = KS.SPECS[k]["mind"]
    bad = []
    modes, hm, rows = tuple(m["modes"]), m.get("hm") or {}, m.get("spec") or {}
    if CM.KIND_MODES.get(k) != modes:
        bad.append(("modes", CM.KIND_MODES.get(k), modes))
    shown = set(modes) | {e[0] for e in (m.get("events") or {}).values() if e and e[0]}
    for mode in sorted(shown):
        h = CM._hm(k, mode)
        want = hm.get(mode) or (CM.SPEC[mode][0] if mode in CM.SPEC else mode if mode in KS.DOC_MODES else "endure")
        if h != want or h not in KS.DOC_MODES:
            bad.append((mode, "shown as", h, want))
        if mode in rows and tuple(CM._spec(k, mode))[1:] != tuple(rows[mode]):
            bad.append((mode, "its SPEC row"))
    for mode, cls in (m.get("class") or {}).items():
        if CM._cls(k, mode) != cls:
            bad.append((mode, "class", CM._cls(k, mode), cls))
    for ev, er in (m.get("events") or {}).items():
        if CM.KEVENTS.get((k, ev)) != tuple(er):
            bad.append((ev, "event"))
        key = er[2] % CM.LINE_KIND.get(k, k) if er[2] and "%s" in er[2] else er[2]
        if key and key not in CL.LINES:
            bad.append((ev, "no line", key))
    will = {(f, mo) for mo, f in (m.get("will") or {}).items()}
    if will != {(f, mo) for f, mos in CM.WILL_OF.get(k, {}).items() for mo in mos}:
        bad.append(("will", CM.WILL_OF.get(k)))
    kd = D.KINDS.get(k)
    for hook, tab in (("scores", CM.SCORERS), ("body_text", CM.BODY_TEXT)):
        if m.get(hook) and (tab.get(k) != m[hook] or not callable(getattr(kd, m[hook], None))):
            bad.append((hook, tab.get(k)))
    bad += [("no line", ln) for ln in m.get("lines") or () if "%s.%s" % (CM.LINE_KIND.get(k, k), ln) not in CL.LINES]
    bad += [("no words", mo) for mo in modes if (k, mo) not in CM.WORDS and mo not in CM.PLAIN_WORDS]
    if CM.PAIN_KEY.get(k) not in CM.PAINS or CM.PERSONA_KEY.get(k) not in CM.P_DEVICE:
        bad.append(("pains/persona",))
    return bad


def sec_tables():
    print("-- M4: the MindSpec tables, the v1 rows against the v1 tables, the klines loader")
    bad_hm = []
    for m, row in CM.SPEC.items():
        if row[0] not in KS.DOC_MODES:
            bad_hm.append(("SPEC", m, row[0]))
    for key, row in CM.KSPEC.items():
        if row[0] not in KS.DOC_MODES:
            bad_hm.append(("KSPEC", key, row[0]))
    for key, h in CM.HM_OVER.items():
        if h not in KS.DOC_MODES:
            bad_hm.append(("HM_OVER", key, h))
    for kd, modes in CM.KIND_MODES.items():
        for m in modes:
            if CM._hm(kd, m) not in KS.DOC_MODES:
                bad_hm.append((kd, m, CM._hm(kd, m)))
    check(not bad_hm, "every hold.m - shared SPEC, a kind's own (KSPEC), HM_OVER, every kind's modes - is one of the 32 "
                      "documented modes (%s)" % (bad_hm[:4] or "%d kinds" % len(CM.KIND_MODES)))
    # the v1 rows agree with the v1 tables
    bad = []
    for kd, modes in CM.V1_KIND_MODES.items():
        m = KS.SPECS[kd]["mind"]
        if m.get("branch") != "v1":
            bad.append((kd, "branch"))
        if tuple(m["modes"]) != tuple(modes):
            bad.append((kd, "modes", m["modes"], modes))
        for mode in modes:
            want = m["hm"].get(mode) or CM.SPEC.get(mode, CM.SPEC["endure"])[0]
            if CM._hm(kd, mode) != want:
                bad.append((kd, mode, CM._hm(kd, mode), want))
        will = {(f, mo) for mo, f in (m.get("will") or {}).items()}
        mine = {(f, mo) for f, mos in CM.WILL_OF.get(kd, {}).items() for mo in mos}
        if will != mine:
            bad.append((kd, "will", will, mine))
        if (m.get("line_kind") or kd) != CM.LINE_KIND.get(kd, kd):
            bad.append((kd, "line_kind"))
        if m.get("pains") not in CM.PAINS or m.get("persona") not in CM.P_DEVICE:
            bad.append((kd, "pains/persona"))
        for ln in m.get("lines") or ():
            if "%s.%s" % (CM.LINE_KIND.get(kd, kd), ln) not in CL.LINES:
                bad.append((kd, "line", ln))
    check(not bad, "the ten v1 kinds' rows agree with their v1 branches - modes, hold.m, will flags, line prefix, pains, "
                   "persona and every line key (%s)" % (bad[:3] or "10 kinds"))
    rows = [k for k in KS.live_kinds() if (KS.SPECS[k]["mind"] or {}).get("branch") != "v1" and KS.SPECS[k]["mind"]]
    bad = {k: b for k, b in ((k, row_against_tables(k)) for k in rows) if b}
    check(not bad and set(CM.MINDS) - {KIND} == set(rows), "every live factory kind's row is what the tables hold - modes, hold.m, its own "
          "SPEC rows and class, events, will flags, hooks, and a line, words, pains and a persona for each (%s)"
          % (bad or sorted(set(CM.MINDS) - {KIND} ^ set(rows)) or "%d live kinds with a mind of their own" % len(rows)))
    stubs = [k for k in KS.SPECS if k != KIND and not KS.live(k)]
    left = {k: x for k, x in ((k, [t for t, tab in (("modes", CM.KIND_MODES), ("will", CM.WILL_OF), ("scores", CM.SCORERS),
                                                     ("body text", CM.BODY_TEXT), ("persona", CM.P_DEVICE)) if k in tab]
                               + [ln for ln in CL.LINES if ln.startswith(k + ".")][:2]) for k in stubs) if x and not KS.SPECS[k]["mind"]}
    check(not left, "a stub says nothing: a kind that is not live and has no MindSpec yet has no mode, flag, hook, persona or line (%s)"
          % (left or "%d stubs" % len(stubs)))
    # the synthetic kind's tables
    strand_kind()
    ok = (CM.KIND_MODES.get(KIND) == MIND["modes"] and CM._hm(KIND, "falter") == "resist" and CM._hm(KIND, "whisper") == "talk"
          and CM._spec(KIND, "falter")[1:] == MIND["spec"]["falter"] and CM._cls(KIND, "falter") == "resisting"
          and CM.KEVENTS.get((KIND, "bell"), (None,))[0] == "panic" and CM.WILL_OF.get(KIND) == {"falter": ["falter"]}
          and CM.WORDS.get((KIND, "falter")) == "faltering on purpose" and CM.SCORERS.get(KIND) == "scores"
          and CM.BODY_TEXT.get(KIND) == "body_text" and KIND in CM.MINDS)
    check(ok, "a MindSpec kind's tables built from its row: modes, its own SPEC rows shown as documented hold.m, its class, "
              "events, will flag, words, hooks")
    c0 = {"F": 0.2, "Ag": 0.3, "S": 0.1, "quell": 0.0, "tired": 0.1, "con": 1.0, "night": False, "fel": [], "outgoing": 0.5,
          "kind": 0.5, "will": 0.6, "courage": 0.4}
    d0 = {"resist": 0.5, "panic": 0.1, "plead": -1.0, "call": 0.1, "endure": 0.33, "watch": 0.2, "despair": -1.0, "weak": 0.1,
          "numb": 0.0}
    sc0 = CM._kind_scores(KIND, c0, d0, {}, 0.0)
    want_f = 0.5 * 0.7 + 0.6 * 0.3 + 0.4 * 0.2 - 0.25
    orig_scores = Strand.scores
    Strand.scores = lambda self, c, d, cm, now: {"falter": float("nan"), "endure": "junk", "watch": 0.77}
    sc1 = CM._kind_scores(KIND, c0, d0, {}, 0.0)
    Strand.scores = orig_scores
    check(abs(sc0["falter"] - want_f) < 1e-9 and abs(sc0["endure"] - 0.33) < 1e-9 and set(sc0) == set(MIND["modes"])
          and sc1["watch"] == 0.77 and sc1["falter"] == CM._generic_scores(KIND, c0, d0)["falter"],
          "its Kind's scores hook scores its modes (falter %.3f = 0.7 resist + 0.3 will + 0.2 courage - 0.25), the drives by "
          "hold.m the rest, and a score that is no number is not taken" % sc0["falter"])
    ok = ("strand.bell" in CL.LINES and "sight.strand" in CL.LINES and CM.P_DEVICE.get("strand", "").startswith("You sit")
          and CM.WORDS.get((KIND, "endure")) == "enduring the ring" and CM.PAINS.get("strand", "").startswith("the rails"))
    check(ok and "sag" not in CM.KIND_MODES[KIND] and CM.WORDS.get((KIND, "sag")) == "sagging against the rails", "the klines loader "
          "merged the kind's text module: LINES, THOUGHTS, PERSONA (P_DEVICE), WORDS - for a mode only an event of its forces too "
          "(sag) -, PAINS")
    # a module that breaks the rules is refused, naming it
    d = tempfile.mkdtemp(prefix="wp24_badkl_")
    pkg = "wp24badkl_%d" % os.getpid()
    os.makedirs(os.path.join(d, pkg))
    with open(os.path.join(d, pkg, "__init__.py"), "w") as f:
        f.write("KINDS = ('strand',)\n")
    sys.path.insert(0, d)
    refused = []
    for i, src in enumerate(('LINES = {"frame.enter": [("a", "b")]}\n',            # another kind's key
                             'LINES = {"strand.x": [("only one",)]}\n',              # not a pair
                             'LINES = {"strand.x": [("%s", "b")]}\n' % ("x" * 130),  # too long
                             'WORDS = {"nomode": "words"}\n',                         # not one of its modes
                             'PERSONA = "two\\nlines"\n')):
        with open(os.path.join(d, pkg, "strand.py"), "w") as f:
            f.write(src)
        for m in [x for x in list(sys.modules) if x.startswith(pkg + ".")]:
            del sys.modules[m]
        try:
            if "WORDS" in src or "PERSONA" in src:
                CM.load_klines(package=pkg, kinds=("strand",))
            else:
                CL.load_klines(package=pkg, kinds=("strand",))
            refused.append(False)
        except ValueError as e:
            refused.append("strand" in str(e))
    shutil.rmtree(d, ignore_errors=True)
    check(all(refused), "a text module that breaks the rules is refused, naming it (%s)" % refused)
    TEXTS.extend(v for k, lst in CL.LINES.items() if isinstance(lst, list) for p in lst for v in p)
    TEXTS.extend(t for lst in CL.THOUGHTS.values() for t in lst)


# ====================================================================== M1 - every mode reached
RECIPE = {"falter": "resist", "whisper": "whisper", "watch": "watch", "slump": "slump", "despair": "despair",
          "panic": "panic", "endure": "endure"}


def sec_modes(seed):
    print("-- M1: every mode of the synthetic kind reached (and a sample of the v1 kinds')")
    H = fresh_cm_world(seed)
    missing = []
    hms = set()
    for mode in MIND["modes"]:
        got = False
        for attempt in range(3):
            n = CMT.person(H, "s-%s-%d" % (mode, attempt), random.Random(CMT.stable("strand/%s/%d" % (mode, attempt))))
            dev, k = CMT.put(H, n, KIND)
            setup, ev = CMT.scen(n, H, KIND, RECIPE[mode])
            seen = []
            CMT.run(H, n, dev, k, 90, setup=setup, events=ev, modes=seen)
            hms.update(m for _, m in seen)
            if any(c == mode for c, _ in seen):
                got = True
                break
        if not got:
            missing.append(mode)
    check(not missing, "every mode of the MindSpec kind is reached by her feelings, temperament and body (%s)"
          % (missing or "all %d" % len(MIND["modes"])))
    check({m for m in hms if m} <= set(KS.DOC_MODES), "the hold.m shown for it is always a documented mode (%s)"
          % sorted({m for m in hms if m} - set(KS.DOC_MODES)))
    miss = []
    for kd, mode in (("loom", "resist"), ("memory", "shield"), ("organ", "break"), ("echo", "silence"), ("frame", "count"),
                     ("cradle", "doze"), ("dynamo", "walk"), ("berth", "struggle")):
        got = False
        for attempt in range(3):
            n = CMT.person(H, "v-%s-%s-%d" % (kd, mode, attempt), random.Random(CMT.stable("v1/%s/%s/%d" % (kd, mode, attempt))))
            dev, k = CMT.put(H, n, kd)
            setup, ev = CMT.scen(n, H, kd, mode)
            seen = []
            CMT.run(H, n, dev, k, 90, setup=setup, events=ev, modes=seen)
            H.s.npcs.night = False
            if any(c == mode for c, _ in seen):
                got = True
                break
        if not got:
            miss.append("%s.%s" % (kd, mode))
    check(not miss, "the v1 kinds still reach their modes with the v2 context and drives (%s)" % (miss or "8 sampled"))
    TEXTS.extend(harvest_texts(H))


def sec_live_events(kinds):
    """M2 for the live factory kinds: each word of each row, as its machine sends it, in the stand-in hive: the mode it
    forces (shown by its hold.m), the first feeling its row names, its memory once and no more."""
    print("-- M2: every event word of the live factory kinds reaches her mind")
    bad, n_ev = [], 0
    for k in kinds:
        H = fresh_cm_world(CMT.stable("m2/" + k))
        for ev, er in sorted(((KS.SPECS[k]["mind"] or {}).get("events") or {}).items()):
            if ev in ("phrase", "tap"):                 # (the player's: they come through the panel, not from the machine)
                continue
            n_ev += 1
            n, dev, kd = held(H, "lv-%s-%s" % (k, ev), k, CMT.stable("lv/%s/%s" % (k, ev)))
            tick_n(H, n, dev, kd, 3)
            feel = er[3][0][0] if len(er) > 3 and er[3] else None
            if feel:
                n.mind.emotions[feel] = 0.0
            mem0 = len(n.mind.memories)
            tick_n(H, n, dev, kd, 1, events={0: [ev]})
            if er[0] and n.ahold_rt.get("cm") != er[0]:
                bad.append((k, ev, "mode", n.ahold_rt.get("cm"), er[0]))
            if feel and er[3][0][1] > 0 and n.mind.emotions.get(feel, 0.0) <= 0.0:
                bad.append((k, ev, "no", feel))
            if len(er) > 4 and er[4]:
                tick_n(H, n, dev, kd, 9, events={3: [ev]})
                told = re.compile(".+".join(re.escape(x) for x in re.split(r"%\(\w+\)s", er[4][0])) + "$")
                mems = [m for m in n.mind.memories[mem0:] if told.match(m.get("text", "")) and "%(" not in m["text"]]
                if len(mems) != 1:
                    bad.append((k, ev, "remembered %d times" % len(mems)))
        TEXTS.extend(harvest_texts(H))
    check(not bad, "every event word of %d live factory kinds forces its mode, is felt, and is remembered once (%s)"
          % (len(kinds), bad[:6] or "%d words" % n_ev))


# ====================================================================== M2 - every event word reaches her mind
def sec_events(seed):
    print("-- M2: every event word reaches her mind; the player's phrases and taps (G-11)")
    H = fresh_cm_world(seed)
    bad = []
    for ev, row in MIND["events"].items():
        if ev in ("phrase", "tap"):
            continue
        n, dev, k = held(H, "ev-" + ev, KIND, CMT.stable("ev/" + ev))
        n.stats["courage"] = 0.2
        tick_n(H, n, dev, k, 3)
        fear0 = n.mind.emotions.get(row[3][0][0], 0.0)
        said0 = len(H.s.npcs.said)
        mem0 = len(n.mind.memories)
        tick_n(H, n, dev, k, 1, events={0: [ev]})
        got = n.ahold_rt.get("cm")
        if got != row[0]:
            bad.append((ev, "mode", got))
        if n.mind.emotions.get(row[3][0][0], 0.0) <= fear0:
            bad.append((ev, "feeling"))
        lines = [x for x in H.s.npcs.said[said0:] if x[1] == n.id]
        if not lines:
            bad.append((ev, "no line"))
        if row[4]:
            tick_n(H, n, dev, k, 9, events={3: [ev]})
            mems = [m for m in n.mind.memories[mem0:] if m.get("text") == row[4][0]]
            if len(mems) != 1:
                bad.append((ev, "memory once", len(mems)))
    check(not bad, "the MindSpec kind's own events force their modes, their feelings, their lines, a memory once (%s)"
          % (bad or "bell, lancet, voice, ache"))
    # an event row's mode that is not one of the kind's own (verdict finding 3): forced for the event's seconds, shown by
    # its documented hold.m (a shared SPEC row's, or the documented mode's own name), no routine line of its own, then
    # her own modes again
    shown, after, quiet = {}, {}, {}
    for ev in ("voice", "ache"):
        row = MIND["events"][ev]
        n, dev, k = held(H, "evx-" + ev, KIND, CMT.stable("evx/" + ev))
        tick_n(H, n, dev, k, 3)
        tick_n(H, n, dev, k, 1, events={0: [ev]})
        rt = n.ahold_rt
        shown[ev] = (rt.get("cm"), rt.get("mode"))
        rt2 = dict(rt, next_line=0.0)
        cm2 = dict(n.hollow_cm, line_t=-1e9)
        said0 = len(H.s.npcs.said)
        quiet[ev] = (CM._mode_line(H, n, KIND, n.d["ahold"], rt2, cm2, {"fog": False, "F": 0.2}, H.now()) is False
                     and len(H.s.npcs.said) == said0)
        tick_n(H, n, dev, k, int(row[1]) + 2)
        after[ev] = n.ahold_rt.get("cm")
    check(shown == {"voice": ("listen", "listen"), "ache": ("sag", "sag")} and all(quiet.values())
          and all(m in MIND["modes"] for m in after.values()),
          "an event's mode outside the kind's own is forced and shown by its documented hold.m (%s), says no routine "
          "line of its own (%s), and then her own modes again (%s)" % (shown, quiet, after))
    # v1 events still work through the overlay (a v1 kind never reads another kind's words)
    n, dev, k = held(H, "ev-gem", "frame", 9001)
    tick_n(H, n, dev, k, 3)
    tick_n(H, n, dev, k, 1, events={0: ["gem"]})
    check(n.ahold_rt.get("cm") == "watch_gems", "a v1 event (the frame's gem) still forces its v1 mode (%s)" % n.ahold_rt.get("cm"))
    # the player's phrases and taps
    n, dev, k = held(H, "ph", KIND, 9002)
    tick_n(H, n, dev, k, 3)
    hope0 = n.hollow_cm.get("hope")
    n.d["ahold"]["phrase_ev"] = "help"
    tick_n(H, n, dev, k, 1)
    h1 = n.hollow_cm.get("hope")
    check("phrase_ev" not in n.d["ahold"] and h1 is not None and h1 > hope0,
          "a phrase is heard on her next tick: hope rises (%.3f -> %.3f), the event is consumed" % (hope0, h1))
    check(n.ahold_rt.get("cm") == "watch", "the kind's own phrase event forces its mode (%s)" % n.ahold_rt.get("cm"))
    # a row written in the design's own pattern ("%s.phrase", economy_minds.md 7.1) speaks the kind's line (verdict
    # finding 7), as _event formats it
    row0 = CM.KEVENTS[(KIND, "phrase")]
    CM.KEVENTS[(KIND, "phrase")] = (row0[0], row0[1], "%s.phrase", row0[3], row0[4])
    try:
        np_, dp_, kp_ = held(H, "ph-pat", KIND, 9003)
        tick_n(H, np_, dp_, kp_, 3)
        np_.hollow_cm["line_t"] = -1e9
        s0 = len(H.s.npcs.said)
        np_.d["ahold"]["phrase_ev"] = "help"
        tick_n(H, np_, dp_, kp_, 1)
        said_p = [x[2] for x in H.s.npcs.said[s0:] if x[1] == np_.id]
    finally:
        CM.KEVENTS[(KIND, "phrase")] = row0
    mine = {t for p in CL.LINES["strand.phrase"] for t in p}
    check(bool(said_p) and said_p[0] in mine,
          "a phrase row keyed in the design's pattern ('%%s.phrase') speaks the kind's own line (%s)" % said_p)
    hive = H.hives["h1"]
    check(SOC.knows(H, n.id, "help", 0.5, hive) > 0, "'help is coming' is a help rumour to her (%s)" % SOC.knows(H, n.id, "help", 0, hive))
    gains = []
    for i in range(3):
        tick_n(H, n, dev, k, 70)
        n.hollow_cm["hope"] = 0.3
        n.d["ahold"]["phrase_ev"] = "help"
        tick_n(H, n, dev, k, 1)
        gains.append(round(n.hollow_cm["hope"] - 0.3, 3))
    check(gains[0] > gains[1] > gains[2] > 0, "the same words again and again carry less (hope gains %s)" % gains)
    n.mind.emotions["fear"] = 0.5
    n.d["ahold"]["phrase_ev"] = "hold"
    tick_n(H, n, dev, k, 1)
    check(n.mind.emotions["fear"] < 0.5, "'hold on' eases her fear (%.2f)" % n.mind.emotions["fear"])
    w0 = CM._will_boost(n.hollow_cm, H.now())
    n.d["ahold"]["phrase_ev"] = "name"
    tick_n(H, n, dev, k, 1)
    w1 = CM._will_boost(n.hollow_cm, H.now())
    check(0 < w1 <= CM.WILL_BOOST and w1 > w0, "'remember your name' lends her will a while (%.3f, at most %.2f)" % (w1, CM.WILL_BOOST))
    H.s.clock.t += 10 * GH
    check(CM._will_boost(n.hollow_cm, H.now()) == 0.0, "and it fades (%.3f after ten game hours)" % CM._will_boost(n.hollow_cm, H.now()))
    strikes = 0
    random.seed(seed + 5)
    for i in range(200):
        m, dv, kk = held(H, "tap%d" % i, KIND, 9100 + i)
        m.d["ahold"]["tap_ev"] = "together"
        tick_n(H, m, dv, kk, 1)
        strikes += 1 if SOC.knows(H, m.id, "strike", 0.3, hive) > 0 else 0
    check(40 <= strikes <= 80, "a tap passes on as a strike's sign about %d%% of the time (%d of 200)" % (CM.TAP_STRIKE_P * 100, strikes))
    TEXTS.extend(harvest_texts(H))


# ====================================================================== M3 - the will flags
def sec_will(seed):
    print("-- M3: every will flag read (U-W): flag 1.0 vs 0.0 over the same game hour, the background constant")
    k = D.KINDS[KIND]
    out = []
    for flag in (1.0, 0.0):
        dev = {"id": "x", "st": {"grade": 0.0}}
        ah = {"falter": flag}
        t = 0.0
        while t < GH - 1e-9:
            k.tick(None, None, dev, 0, None, ah, 1.0, t)
            t += 1.0
        out.append(dev["st"]["grade"])
    ratio = out[0] / out[1]
    check(abs(ratio - (1.0 - FALTER_K)) <= 0.05 * (1.0 - FALTER_K),
          "falter 1.0 vs 0.0 over a game hour: the grade x %.3f (documented x %.2f)" % (ratio, 1.0 - FALTER_K))
    check(abs(k.bg_rate() - (1.0 - FALTER_K * FALTER_BG)) < 1e-9 and KS.will(None, "falter", FALTER_BG) == FALTER_BG,
          "out of the world the device reads the row's background constant (%.2f)" % FALTER_BG)
    # her mind writes the flag in the resisting mode (the one formula) and lets it ease off out of it
    H = fresh_cm_world(seed)
    n, dev, k2 = held(H, "w-falter", KIND, 9200)
    setup, ev = CMT.scen(n, H, KIND, "resist")
    seen = []
    CMT.run(H, n, dev, k2, 90, setup=setup, events=ev, modes=seen)
    vals = []
    for _ in range(40):
        CMT.run(H, n, dev, k2, 1, setup=setup)
        vals.append((n.ahold_rt.get("cm"), n.d["ahold"].get("falter", 0.0)))
    writes = [v for m, v in vals if m == "falter"]
    check(writes and min(writes) > 0.02, "faltering, she writes her flag into the hold (%s)" % [round(v, 2) for v in writes[:4]])
    n.ahold_rt["force"] = ["endure", H.now() + 60]
    CMT.run(H, n, dev, k2, 6)
    check(n.d["ahold"].get("falter", 0.0) < (max(writes) if writes else 1.0) * 0.2, "and out of the mode it eases off (%.3f)"
          % n.d["ahold"].get("falter", 0.0))
    # the v1 devices read their flags: the Memory Loom reads slower shielded, the Echo learns her voice slower silenced
    from sentient.hollow import dev_memory as DM
    from sentient.hollow import dev_echo as DE
    res = {}
    for kd, flag in (("memory", "shield"), ("echo", "silence")):
        got = []
        for v in (1.0, 0.0):
            Hx = fresh_cm_world(seed)
            Hx.log = lambda *a, **kw: None
            Hx.learn_town = lambda *a, **kw: None             # (what the Memory Loom reads: the stand-in keeps none)
            Hx.learn_face = lambda *a, **kw: None
            Hx.learn_map = lambda *a, **kw: None
            n2, dev2, kk = held(Hx, "dv-%s-%d" % (kd, int(v)), kd, 9300)
            hive = Hx.hives["h1"]
            ah = n2.d["ahold"]
            prog = 0.0
            for i in range(int(GH * 0.5)):
                ah[flag] = v
                kk.tick(Hx, hive, dev2, 0, n2, ah, 1.0, Hx.now())
                Hx.s.clock.t += 1.0
                Hx.s.tick_n += 20
            if kd == "memory":
                s = (dev2.get("sess") or [{}])[0] or {}
                prog = float(s.get("p", ah.get("read_p", 0.0)) or 0.0)
                if not prog:
                    prog = float(ah.get("read", 0.0) or 0.0)
            else:
                prog = float(ah.get("voice_p", 0.0) or 0.0)
            got.append(prog)
        res[kd] = got
    check(res["memory"][0] < res["memory"][1] and res["echo"][0] < res["echo"][1],
          "the v1 devices read the flags their minds write: shielded, the Memory Loom reads slower (%s); silenced, the Echo "
          "learns slower (%s)" % ([round(x, 4) for x in res["memory"]], [round(x, 4) for x in res["echo"]]))


# ====================================================================== M5 - the ambient record and its words
def v2_world(kinds=("frame", "loom", "cradle", "berth", "memory")):
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=kinds)
    return H, hive


def v2_woman(H, hive, dev, nid, seed, slot=0, courage=0.3):
    n = HS.woman(H, nid, seed=seed)
    HS.hold_in(H, hive, dev, n, slot=slot)
    n.pos = [dev["a"][0] + 0.5, dev["a"][1], dev["a"][2] + 0.5]
    n.stats["courage"] = courage
    return n


def mind_ticks(H, hive, n, dev, secs, dt=1.0):
    k = D.KINDS.get(dev["kind"])
    ah = n.d["ahold"]
    for i in range(int(secs / dt)):
        H.s.clock.t += dt
        H.s.tick_n += int(dt * 20)
        rt = H.devices._rt(n, H.now())
        CM.tick(H, n, hive, dev, k, ah, rt, dt, H.now(), [])


def sec_ambient(seed):
    print("-- M5: the ambient record and its words")
    random.seed(seed)
    H, hive = v2_world()
    eco = hive["eco"]
    # the record only near
    eco["power"]["band"][0] = "failed"
    r = AMB.update(H, hive, H.now())
    check(r is None and "dark_t" not in eco["amb"][0], "far away the record is not kept (background.ambient_on: near only)")
    H.s.player.pos = [hive["x"] + 1.0, hive["y"], hive["z"] + 1.0]
    eco["power"]["band"][0] = "full"
    AMB.update(H, hive, H.now())
    eco["power"]["band"][0] = "failed"
    H.s.clock.t += 1.0
    AMB.update(H, hive, H.now())
    check(eco["amb"][0].get("dark_t") == round(H.now(), 1) and eco["amb"][0].get("band") == "failed",
          "near, a deck's power failing is written into its record (dark_t %s)" % eco["amb"][0].get("dark_t"))
    for i in range(39):                                         # (near: the record brought up to date every beat)
        H.s.clock.t += 1.0
        AMB.update(H, hive, H.now())
    eco["power"]["band"][0] = "full"
    H.s.clock.t += 1.0
    AMB.update(H, hive, H.now())
    check(eco["amb"][0].get("light_t") == round(H.now(), 1), "and its light coming back (light_t)")
    eco["amb"][1]["stop_t"] = 12345.0                           # (the Cantor writes this on a heart cut down)
    AMB.update(H, hive, H.now())
    check(eco["amb"][1].get("stop_t") == 12345.0, "what others write into the record is kept (the Cantor's stop_t)")
    sec_ambient_stale(seed)
    sec_loose_ambient(seed)
    # precedence and one word per 20 real s, in the world
    frames = [d for d in hive["devices"].values() if d["kind"] == "frame" and d.get("deck", 1) == 1] or \
        [d for d in hive["devices"].values() if d["kind"] == "frame"]
    dev = frames[0]
    n = v2_woman(H, hive, dev, "amb1", 11, courage=0.2)
    mind_ticks(H, hive, n, dev, 25)
    deck = KS.deck_index(dev) + 1
    rec = eco["amb"][deck - 1]
    now = H.now()
    for r_ in eco["amb"]:
        r_["stop_t"] = round(now, 1)
    rec["band"] = "failed"
    rec["dark_t"] = round(now, 1)
    seen = []
    orig = CM._ambient

    def spy(*a, **kw):
        got = AMB.word(a[0], a[1], a[2], a[3], a[4], a[5], a[7], a[8], a[9])
        if got:
            seen.append((round(a[9], 1), got[0]))
            a[7]["amb_t"] = None
            a[7].setdefault("amb_seen", {}).pop(got[0], None)
        return orig(*a, **kw)
    # (the spy reads the word and puts the mark back, so the mind's own call takes it as it would)
    CM._ambient = spy
    try:
        mind_ticks(H, hive, n, dev, 30)
    finally:
        CM._ambient = orig
    words = [w for t, w in seen]
    gaps = [b[0] - a[0] for a, b in zip(seen, seen[1:])]
    check(words[:1] == ["heart_stop"], "a stopped heart comes before the dark (precedence: %s)" % words[:3])
    check("dark" in words and gaps and all(g >= D_WORD_GAP - 1e-6 for g in gaps),
          "then the dark, one word at most every %d real s (%s, gaps %s)" % (D_WORD_GAP, words, gaps))
    check(n.ahold_rt.get("cm") in CM.KIND_MODES["frame"], "her mind runs on (%s)" % n.ahold_rt.get("cm"))
    # the brave watch the dark, the timid panic (the synthetic kind has both modes)
    strand_kind()
    ring = HS.device(H, hive, KIND, deck=2, slots=4)
    AMB._DECKS.clear()
    brave = v2_woman(H, hive, ring, "amb-brave", 12, slot=0, courage=0.9)
    timid = v2_woman(H, hive, ring, "amb-timid", 13, slot=1, courage=0.1)
    for w_ in (brave, timid):
        mind_ticks(H, hive, w_, ring, 21)
    for r_ in eco["amb"]:
        r_.pop("stop_t", None)
    r2 = eco["amb"][1]
    r2["band"] = "failed"
    r2["dark_t"] = round(H.now(), 1)
    for w_ in (brave, timid):
        mind_ticks(H, hive, w_, ring, 1)
    fb, ft = (brave.ahold_rt.get("force") or [None])[0], (timid.ahold_rt.get("force") or [None])[0]
    check(fb == "watch" and ft == "panic", "the dark: the brave watch it (%s), the timid panic (%s)" % (fb, ft))
    # only in the world: a woman out of the world gets no word; the record is still there for her return
    m = HS.woman(H, "amb3", seed=13)
    check(not getattr(m, "hollow_cm", None) or not m.hollow_cm.get("amb_seen"), "out of the world nothing is told (no mind runs)")
    # on_return after a stopped heart (and not in stasis)
    rec["stop_t"] = round(H.now() - 100.0, 1)
    mem0 = len(n.mind.memories)
    ok = AMB.on_return(H, n, hive, dev, 400.0, H.now())
    again = AMB.on_return(H, n, hive, dev, 400.0, H.now())
    check(ok and not again and len(n.mind.memories) == mem0 + 1,
          "coming back, a heart that stopped while she was away is a memory, once (%s)" % [x.get("text") for x in n.mind.memories[mem0:]])
    berths = [d for d in hive["devices"].values() if d["kind"] == "berth"]
    if berths:
        b = v2_woman(H, hive, berths[0], "amb4", 14)
        check(not AMB.on_return(H, b, hive, berths[0], 400.0, H.now()), "but not for a woman asleep in stasis through it")
    # a first sight: a spectacle kind working in her hall, once a hold, remembered
    strand_kind()
    sd = HS.device(H, hive, KIND, deck=deck, slots=4)
    sd["hall"] = dev.get("hall") or dev.get("room")
    sd["occ"][1] = "someone"
    hive["devices"][sd["id"]] = sd
    H.devices.index_hive(hive)
    AMB._DECKS.clear()
    AMB.update(H, hive, H.now())
    hall = dev.get("hall") or dev.get("room")
    check(KIND in (eco["amb"][deck - 1].get("sights") or {}).get(hall, ()), "a spectacle kind working in her hall is in the "
          "record's sights (%s)" % (eco["amb"][deck - 1].get("sights"),))
    n.hollow_cm["amb_t"] = None
    mem0 = len(n.mind.memories)
    mind_ticks(H, hive, n, dev, 45)                          # (a light word may come first: precedence, then 20 s)
    fl = n.d["ahold"].get("fl") or []
    check("sight:%s" % KIND in fl and any("turning ring" in (x.get("text") or "") for x in n.mind.memories[mem0:]),
          "her first sight of it: a word, a memory, once a hold (%s)" % [x.get("text") for x in n.mind.memories[mem0:]])
    n.hollow_cm["amb_t"] = None
    got = AMB.word(H, n, hive, dev, "frame", n.d["ahold"], n.hollow_cm, {}, H.now() + 100)
    check(got is None or got[0] != "sight", "not twice (%s)" % (got,))
    sd["occ"][1] = None                                      # (her neighbour let go: the ring stands idle)
    H.s.clock.t += 5.0
    AMB.update(H, hive, H.now())
    check(KIND not in (eco["amb"][deck - 1].get("sights") or {}).get(hall, ()), "standing idle, within a few seconds it is out "
          "of the record's sights again (%s)" % (eco["amb"][deck - 1].get("sights"),))
    # a machine that holds nobody (its row's slots 0) is a sight while it is on, with a memory that speaks of no one in it
    fix = dict(KS.SPECS[KIND], key="spool", noun="the great spool", slots=0, holds=False)
    KS.SPECS["spool"] = fix
    try:
        sp = {"id": "h1:spool:1", "kind": "spool", "a": list(dev["a"]), "f": 0, "slots": 0, "occ": [], "st": {}, "on": True,
              "deck": deck, "hall": hall, "room": hall}
        hive["devices"][sp["id"]] = sp
        H.devices.index_hive(hive)
        seen = []
        for on in (True, False, True):
            sp["on"] = on
            AMB._DECKS.clear()
            H.s.clock.t += 6.0
            AMB.update(H, hive, H.now())
            seen.append("spool" in (eco["amb"][deck - 1].get("sights") or {}).get(hall, ()))
        n.hollow_cm["amb_t"] = None
        mem0 = len(n.mind.memories)
        mind_ticks(H, hive, n, dev, 45)
        got = [x["text"] for x in n.mind.memories[mem0:] if "spool" in (x.get("tags") or ())]
        check(seen == [True, False, True] and "sight:spool" in n.d["ahold"]["fl"] and len(got) == 1
              and "held in it" not in got[0] and "women" not in got[0],
              "a machine without places is a sight while it is on, remembered as what it is (%s, %s)" % (seen, got))
    finally:
        KS.SPECS.pop("spool", None)
        hive["devices"].pop("h1:spool:1", None)
        H.devices.index_hive(hive)
    # a v1 hive's record: its power as a band
    Hc = fresh_cm_world(seed)
    v1 = Hc.hives["h1"]
    v1["gen"] = 1
    nv, dv, kv = held(Hc, "v1amb", "loom", 15)
    tick_n(Hc, nv, dv, kv, 25)
    v1["power"] = 0.0
    tick_n(Hc, nv, dv, kv, 2)
    w1 = nv.hollow_cm.get("amb_seen", {})
    v1["power"] = 1.0
    tick_n(Hc, nv, dv, kv, 25)
    check("dark" in w1 and "light" in nv.hollow_cm.get("amb_seen", {}), "a v1 hive's minds hear its power fail and come back "
          "(%s)" % sorted(nv.hollow_cm.get("amb_seen", {})))
    TEXTS.extend(harvest_texts(Hc))
    TEXTS.extend(x.get("text", "") for x in n.mind.memories)
    TEXTS.extend(w[7][0] for w in AMB.WORDS if w[7])
    TEXTS.extend(f[2] for w in AMB.WORDS for f in w[4])


def sec_ambient_stale(seed):
    """(verdict finding 4) What changed while the hive was far is not news when the player comes back: a deck that went
    dark, came back or changed shift unheard is not told as fresh - unless the economy dated it within the word's
    window (fail_t / lit_t)."""
    random.seed(seed)
    told = {}
    for case in ("undated", "dated_old", "dated_now", "shift"):
        H, hive = v2_world()
        eco = hive["eco"]
        near = [hive["x"] + 1.0, hive["y"], hive["z"] + 1.0]
        H.s.player.pos = list(near)
        AMB.update(H, hive, H.now())
        H.s.player.pos = [hive["x"] + 600.0, 60.0, hive["z"]]                # far: the record is not kept
        t_fail = H.now()
        if case == "shift":
            eco["shift"]["n"] = int(eco["shift"].get("n", 0) or 0) + 1
        else:
            eco["power"]["band"][0] = "failed"
            if case == "dated_old":
                eco["power"]["fail_t"][0] = round(t_fail, 1)
        H.s.clock.t += 2 * DAY
        AMB.update(H, hive, H.now())
        if case == "dated_now":
            eco["power"]["fail_t"][0] = round(H.now() - 5.0, 1)              # (it failed 5 s before she came back)
        H.s.player.pos = list(near)
        AMB.update(H, hive, H.now())
        rec = eco["amb"][0]
        dev = [d for d in hive["devices"].values() if KS.deck_index(d) == 0 and d["kind"] in ("frame", "loom", "memory")][0]
        n = v2_woman(H, hive, dev, "stale-%s" % case, 21, courage=0.2)
        got = AMB.word(H, n, hive, dev, dev["kind"], n.d["ahold"], {}, {}, H.now())
        told[case] = (got[0] if got else None, rec.get("dark_t"), rec.get("shift_t"))
    ok = (told["undated"][0] is None and told["undated"][1] is None and told["dated_old"][0] is None
          and told["dated_now"][0] == "dark" and told["shift"][2] is None)
    check(ok, "what changed while the hive was far is not news on the player's return: a failure two game days old is "
              "not told (undated: %s, dated: %s), one the economy dated 5 s ago is (%s), an unheard shift is not "
              "stamped (%s)" % (told["undated"], told["dated_old"], told["dated_now"], told["shift"]))
    # a v1 hive's record: no mind asked while its power failed - the first to ask is not told of it as fresh
    Hc = fresh_cm_world(seed)
    v1 = Hc.hives["h1"]
    v1["gen"] = 1
    AMB._V1.pop(v1["id"], None)
    nv, dv, kv = held(Hc, "v1stale", "loom", 16)
    tick_n(Hc, nv, dv, kv, 3)
    v1["power"] = 0.0
    Hc.s.clock.t += 2 * DAY                                     # (two game days nobody held asked)
    nv.hollow_cm["amb_t"] = None
    tick_n(Hc, nv, dv, kv, 2)
    check("dark" not in (nv.hollow_cm.get("amb_seen") or {}), "a v1 hive's power that failed while no mind asked is not "
          "told as fresh (%s)" % sorted(nv.hollow_cm.get("amb_seen") or {}))
    v1["power"] = 1.0
    TEXTS.extend(harvest_texts(Hc))


def _loose_dark(seed, where, dark):
    """A loose (or penned) woman of a v1 hive through her choices (captive_mind.candidates, once a second): her hope and
    fear moved by one more second - its power failing then, or not - (hope delta, fear delta, words heard, lines said)."""
    H = fresh_cm_world(seed)
    hive = H.hives["h1"]
    hive["gen"] = 1
    AMB._V1.pop(hive["id"], None)
    n = CMT.person(H, "la-%s-%s" % (where, dark), random.Random(seed + 7))
    n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 3000, "how": "grab", "stage": where, "items": 0, "known": {}}
    H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
    if where == "pen":
        c = hive["pens"][0]["cells"][0]
        n.pos = [c[0] + 0.5, c[1], c[2] + 0.5]
        hive["pens"][0]["occ"] = [n.id]
    else:
        n.pos = [503.5, 64.0, 503.5]
    n.percepts = []
    ctx = H.s.npcs
    ctx.s = H.s
    ctx.is_night = lambda: False
    ctx.weather_here = lambda m: {}
    br = CMT.Brain(n)
    for i in range(4):
        H.s.clock.t += 1.0
        CM.candidates(br, ctx, n, [], lambda *a_, **k_: None, None)
    n.mind.emotions["fear"] = 0.1
    h0 = n.hollow_cm.get("hope")
    f0 = n.mind.emotions.get("fear", 0.0)
    said0 = len([x for x in H.s.npcs.said if x[1] == n.id])
    if dark:
        hive["power"] = 0.0
    H.s.clock.t += 1.0
    CM.candidates(br, ctx, n, [], lambda *a_, **k_: None, None)
    said = len([x for x in H.s.npcs.said if x[1] == n.id]) - said0
    return (round(n.hollow_cm.get("hope") - h0, 3), round(n.mind.emotions.get("fear", 0.0) - f0, 3),
            sorted(n.hollow_cm.get("amb_seen") or {}), said)


def sec_loose_ambient(seed):
    """(verdict finding 5) Loose and penned captives read the same record "for hope and fear only" (economy_minds.md 7.5):
    the dark reaches a woman loose in the halls and one shut in a pen - no forced mode, no line."""
    res = {}
    for where in ("loose", "pen"):
        res[where] = (_loose_dark(seed, where, True), _loose_dark(seed, where, False))
    ok = all(d[0] - q[0] > 0.03 and d[1] - q[1] > 0.05 and "dark" in d[2] and d[3] == 0 and "dark" not in q[2]
             for d, q in res.values())
    check(ok, "the power failing reaches a woman loose in the halls and one in a pen: her hope and her fear rise, nothing "
              "said (hope, fear, words, lines - dark vs none: %s)" % res)


# ====================================================================== M6 - social life
def ring_world(n_women=4, seed=1):
    """A v2 stand-in hive with one ring of the synthetic kind (four seats) and women held in it out of the world."""
    strand_kind()
    H, hive = v2_world(kinds=("frame", "berth"))
    dev = HS.device(H, hive, KIND, deck=1, slots=4)
    ids = []
    for i in range(n_women):
        w = HS.woman(H, "r%d" % i, seed=seed * 100 + i)
        HS.hold_out(H, hive, dev, w, slot=i)
        if w.id not in hive["captives"]:
            hive["captives"].append(w.id)
        ids.append(w.id)
    SOC._GROUPS.clear()
    H.s.player.pos = [hive["x"] + 1.0, hive["y"], hive["z"] + 1.0]     # (near: social life "full"; a test moves it)
    return H, hive, dev, ids


def sec_social(seed):
    print("-- M6: social life - ties, rumours, plans, contagion; F2")
    # ties grow: one step = many steps (closed form)
    H, hive, dev, ids = ring_world(2, seed)
    a, b = ids
    H.s.player.pos = [hive["x"] + 400.0, 60.0, hive["z"]]     # (far: social life in the background)
    SOC.bg(H, hive, 10 * GH, H.now() + 10 * GH)
    w_one = SOC.tie(H, a, b)
    H2, hive2, dev2, ids2 = ring_world(2, seed)
    H2.s.player.pos = list(H.s.player.pos)
    t = H2.now()
    for i in range(10):
        t += GH
        SOC.bg(H2, hive2, GH, t)
    w_many = SOC.tie(H2, ids2[0], ids2[1])
    want = 1.0 - math.exp(-D_TIE_GROW * 10.0)
    check(abs(w_one - want) < 1e-3 and abs(w_many - want) < 1e-3,
          "a tie grows w += (1 - w)(1 - exp(-0.02 h)): ten game hours in one step %.4f, in ten %.4f (closed form %.4f)"
          % (w_one, w_many, want))
    # ties fade apart, 0.01 a game day (one step = many)
    for HH, hv, xs in ((H, hive, ids), (H2, hive2, ids2)):
        s = SOC.soc_of(HH, xs[0])
        s["ties"][xs[1]] = 0.5
        s["tt"][xs[1]] = HH.now() + 10 * GH
        s2 = SOC.soc_of(HH, xs[1])
        s2["ties"].pop(xs[0], None)
        dv = (hv["devices"] or {})
        for d in dv.values():
            if d["kind"] == KIND:
                d["occ"][1] = None                          # (apart: she was moved away)
        SOC._GROUPS.clear()
    t0 = H.now() + 10 * GH
    SOC.bg(H, hive, DAY, t0 + DAY)
    t = t0
    for i in range(24):
        t += GH
        SOC.bg(H2, hive2, GH, t)
    f1 = SOC.soc_of(H, ids[0])["ties"].get(ids[1], 0.0)
    f2 = SOC.soc_of(H2, ids2[0])["ties"].get(ids2[1], 0.0)
    check(abs(f1 - 0.49) < 1e-3 and abs(f2 - 0.49) < 1e-3, "apart, a tie fades 0.01 a game day: 0.5 -> %.4f in one step of a "
          "day, %.4f in twenty-four of an hour" % (f1, f2))
    # ... and near, a game day of one-second beats (gathered into passes of a few seconds) loses none of it
    H3, hive3, dev3, ids3 = ring_world(2, seed)
    s3 = SOC.soc_of(H3, ids3[0])
    s3["ties"][ids3[1]] = 0.5
    s3["tt"][ids3[1]] = H3.now()
    for d in hive3["devices"].values():
        if d["kind"] == KIND:
            d["occ"][1] = None
    SOC._GROUPS.clear()
    near3 = BG.social_mode(H3, hive3)
    t = H3.now()
    for i in range(int(DAY)):
        t += 1.0
        SOC.bg(H3, hive3, 1.0, t)
    f3 = s3["ties"].get(ids3[1], 0.0)
    check(near3 == "full" and abs(f3 - 0.49) < 1e-3, "near (%s), a game day of one-second beats: 0.5 -> %.4f" % (near3, f3))
    # seeding: kin and townswomen held here
    H, hive, dev, ids = ring_world(3, seed)
    idx = H.s.npcs.index
    idx[ids[0]]["kin"] = [ids[1]]
    idx[ids[2]]["town"] = idx[ids[0]]["town"] = "t-ash"
    for x in ids:
        (idx[x].get("soc") or {}).pop("seed", None)
    SOC.on_enter(H, ids[0], hive, dev)
    check(abs(SOC.tie(H, ids[0], ids[1]) - D_TIE_KIN) < 1e-9 and abs(SOC.tie(H, ids[0], ids[2]) - D_TIE_TOWN) < 1e-9,
          "ties seeded at her intake: kin held here %.1f, a woman of her town %.1f, both ways" % (D_TIE_KIN, D_TIE_TOWN))
    # rumours in the background: the q formula
    passes, total = 0, 0
    tie_w, h = 0.5, 1.0
    for trial in range(300):
        Hx, hv, dv, xs = ring_world(2, seed + trial)
        Hx.s.player.pos = [hv["x"] + 400.0, 60.0, hv["z"]]
        for x, y in ((xs[0], xs[1]), (xs[1], xs[0])):
            s = SOC.soc_of(Hx, x)
            s["ties"][y] = tie_w
            s["tt"][y] = Hx.now()
            s["seed"] = 1.0
        hv["seed"] = 1000 + trial
        rid = SOC.learn(Hx, hv, xs[0], "help", s=0.9)
        SOC.bg(Hx, hv, h * GH, Hx.now() + h * GH)
        total += 1
        passes += 1 if SOC.knows(Hx, xs[1], "help", 0.01, hv) > 0 else 0
    # (the tie grows during the beat too: q is drawn on the tie after its growth)
    wt = tie_w + (1 - tie_w) * (1 - math.exp(-D_TIE_GROW * h))
    q = 1.0 - math.exp(-D_Q_BG * wt * h)
    frac = passes / float(total)
    sd = math.sqrt(q * (1 - q) / total)
    check(abs(frac - q) <= 3.5 * sd + 0.01, "in the background a pair passes a rumour with q = 1 - exp(-0.6 tie h): %.3f of 300 "
          "pairs over a game hour (q %.3f)" % (frac, q))
    # rumours in the world: the rate within 20% over 2,000 s
    H, hive, dev, ids = ring_world(4, seed)
    sp = ids[0]
    lst = ids[1:]
    act = H.s.npcs.active
    people = getattr(H.s.npcs, "_people", {})
    for x in ids:
        act[x] = people[x]
        act[x].d["ahold"] = {"dev": dev["id"], "kind": KIND, "slot": ids.index(x), "hive": hive["id"], "t": H.now()}
    for x in lst:
        s = SOC.soc_of(H, sp)
        s["ties"][x] = 0.4
        s["tt"][x] = H.now()
    rid = SOC.learn(H, hive, sp, "door", at=[1, 2, 3], s=0.9)
    sh = SOC.ensure(hive)
    spk = act[sp]
    rt = {"cm": "whisper"}
    cm = {}
    c = {"fel": [(x, 1.5, False, False) for x in lst], "hope": 0.5, "fog": False}
    rng = random.Random(seed)
    op = SOC._openness(H.s.npcs.index[sp])
    said0 = sh.get("said", 0)
    n_s = 2000
    exp_n = 0.0
    for i in range(n_s):
        H.s.clock.t += 1.0
        for x in lst:
            SOC.soc_of(H, x)["know"].pop(rid, None)          # (each second a fresh chance to pass, as the rate is read)
            exp_n += D_P_WORLD * op * (0.5 + SOC.tie(H, sp, x)) * (1.0 - 0.8 * SOC._quell(act[x]))
        SOC.held_tick(H, spk, hive, dev, KIND, spk.d["ahold"], rt, cm, c, H.now(), rng=rng)
    got = sh.get("said", 0) - said0
    check(abs(got - exp_n) <= 0.2 * exp_n, "in the world a whisper passes at p = 0.05 x openness x (0.5 + tie) x (1 - 0.8 quell) a "
          "real second: %d passes in 2,000 s to three listeners (expected %.0f)" % (got, exp_n))
    log = list(H.devices.say.get(dev["id"]) or ())
    check(log and all(e.get("key", "").startswith("soc.") for e in log) and len(log) <= D.SAY_MAX,
          "each in-world whisper is kept in the device's log for its panel, bounded (G-9: %d entries, %s)"
          % (len(log), log[:1]))
    rt2 = {"cm": "endure"}
    s0 = sh.get("said", 0)
    for i in range(200):
        SOC.held_tick(H, spk, hive, dev, KIND, spk.d["ahold"], rt2, cm, c, H.now(), rng=rng)
    check(sh.get("said", 0) == s0, "out of a whispering mode nothing passes")
    # caps
    H, hive, dev, ids = ring_world(2, seed)
    for i in range(60):
        SOC.learn(H, hive, ids[0], "count", at=[i, 0, 0], s=0.5 + i * 0.001)
    s = SOC.soc_of(H, ids[0])
    for i in range(40):
        SOC._set_tie(s, "x%d" % i, 0.1 + i * 0.01, H.now())
    sh = SOC.ensure(hive)
    joined = [SOC._join(sh, "r_cap", ("a%d" % i, "b%d" % i), 1, H.now(), H, hive) for i in range(12)]
    n_plans = len(sh["plans"])
    SOC.bg(H, hive, GH, H.now() + GH)                       # (and a background pass keeps them; a plan without its rumour falls away)
    check(len(sh["rum"]) == D_RUM_MAX and len(s["know"]) == D_KNOW_MAX and len(s["ties"]) == D_TIES_MAX
          and n_plans == D_PLANS_MAX and joined[D_PLANS_MAX:] == [None] * (12 - D_PLANS_MAX),
          "the caps hold: %d rumours (%d), she knows %d (%d), %d ties (%d); 12 pairs plan and %d plans form (%d)"
          % (len(sh["rum"]), D_RUM_MAX, len(s["know"]), D_KNOW_MAX, len(s["ties"]), D_TIES_MAX, n_plans, D_PLANS_MAX))
    # a plan forms, ripens, waits for its window, is offered, dissolves when a member is moved
    H, hive, dev, ids = ring_world(3, seed)
    a, b, c3 = ids
    for x, y in ((a, b), (b, a)):
        s = SOC.soc_of(H, x)
        s["ties"][y] = 0.7
        s["tt"][y] = H.now()
        s["seed"] = 1.0
    rid = SOC.learn(H, hive, a, "door", at=[hive["x"] + 3, hive["y"] - 14, hive["z"]], s=0.9)
    SOC._know(SOC.soc_of(H, b), rid, 0.8, H.now())
    H.s.player.pos = [hive["x"] + 400.0, 60.0, hive["z"]]
    t = H.now()
    for i in range(3):
        t += 2 * GH
        SOC.bg(H, hive, 2 * GH, t)
    sh = SOC.ensure(hive)
    plans = [p for p in sh["plans"].values() if a in p["m"] and b in p["m"]]
    check(len(plans) == 1 and plans[0]["rid"] == rid, "a plan forms between two women tied 0.7 who both know the door (%s)"
          % [dict(m=p["m"], ready=p["ready"]) for p in sh["plans"].values()])
    p = plans[0] if plans else {}
    for i in range(10):
        t += 2 * GH
        SOC.bg(H, hive, 2 * GH, t)
    check(p.get("ready", 0) >= SOC.PLAN_FIRE and not p.get("open"), "it ripens (ready %.2f) and waits: no window while they are "
          "held and the light holds" % p.get("ready", 0))
    check(SOC.plan_for(H, hive, a, t) is None, "no escape offered while its window is shut")
    # a window: a member released (set down loose)
    H.devices.free_slot_by(hive, dev, 0, None, None) if hasattr(H.devices, "free_slot_by") else None
    sm = H.s.npcs.index[a]
    tk = dict(sm.get("taken") or {})
    tk.pop("dev", None)
    tk["stage"] = "loose"
    sm["taken"] = tk
    if dev["occ"][0] == a:
        dev["occ"][0] = None
    sm["pos"] = [dev["a"][0] + 1.5, dev["a"][1], dev["a"][2]]
    SOC.on_release(H, hive, a, "freed", t)
    pf = SOC.plan_for(H, hive, a, t)
    check(pf is not None and pf[0] == sh["rum"][rid]["at"], "a member let out of her device: the window opens, and she is offered "
          "the way they planned (%s)" % (pf,))
    # her mind offers it as her escape (the plan's +0.6 over her run for the gate)
    Hc = fresh_cm_world(seed)
    nn = CMT.person(Hc, "pl", random.Random(5))
    nn.d["taken"] = {"hive": "h1", "by": "a1", "t": Hc.now() - 3000, "how": "grab", "stage": "loose", "items": 0, "known": {}}
    nn.pos = [503.5, 64.0, 503.5]
    hv = Hc.hives["h1"]
    Hc.s.npcs.index[nn.id]["taken"] = dict(nn.d["taken"])
    hv["captives"] = [nn.id, "pl2"]
    Hc.s.npcs.index["pl2"] = {"id": "pl2", "alive": True, "first": "Mara", "taken": {"hive": "h1", "dev": "x"}}
    r2 = SOC.learn(Hc, hv, nn.id, "door", at=[500, 64, 469], s=0.9)
    sh2 = SOC.ensure(hv)
    sh2["plans"]["h1.p99"] = {"m": [nn.id, "pl2"], "rid": r2, "ready": 0.9, "trig": "release", "t": Hc.now(), "deck": 1,
                              "open": Hc.now(), "lead": None, "loose": []}
    out = []

    def add(score, cls, why, **kw):
        out.append((score, cls.name, kw))
    ctx = Hc.s.npcs
    ctx.s = Hc.s
    ctx.is_night = lambda: False
    ctx.weather_here = lambda n: {}
    br = CMT.Brain(nn)
    CM.candidates(br, ctx, nn, [], add, None)
    plan_c = [o for o in out if o[1] == "hollow_escape" and o[2].get("mode") == "plan"]
    gate_c = [o for o in out if o[1] == "hollow_escape" and o[2].get("mode") == "away"]
    check(plan_c and plan_c[0][2].get("goal") == [500, 64, 469] and (not gate_c or plan_c[0][0] > gate_c[0][0]),
          "loose, her plan's window open: the plan's escape is hers to take, over her own run for the gate (%s)"
          % [(round(o[0], 2), o[1], o[2].get("mode")) for o in out if o[1] == "hollow_escape"])
    # dissolve: a member moved off the deck
    for d_ in hive["devices"].values():
        if d_["kind"] == "frame" and KS.deck_index(d_) != KS.deck_index(dev):
            sm_b = H.s.npcs.index[b]
            sm_b["taken"] = dict(sm_b.get("taken") or {}, dev=d_["id"])
            break
    else:
        H.s.npcs.index[b]["taken"]["dev"] = None
        H.s.npcs.index[b]["taken"]["stage"] = "pen"
        hive["pens"][0]["occ"].append(b) if hive.get("pens") else None
        if hive.get("pens"):
            hive["pens"][0]["deck"] = 3
    t += GH
    SOC.bg(H, hive, GH, t)
    check(not [p2 for p2 in sh["plans"].values() if a in p2["m"]], "moved off the deck, a member takes the plan apart with her")
    # contagion: a neighbour's stand raises the same mode
    Hc = fresh_cm_world(seed)
    n1, d1, k1 = held(Hc, "c1", KIND, 401)
    n2, d2, k2 = held(Hc, "c2", KIND, 402)
    for x, y in ((n1, n2), (n2, n1)):
        s = SOC.soc_of(Hc, x.id)
        s["ties"][y.id] = 0.8
        s["tt"][y.id] = Hc.now()
        s["seed"] = 1.0
    SOC.soc_of(Hc, n2.id)["res"] = ["falter", Hc.now()]
    c_ = {"fel": [(n2.id, 1.2, False, False)], "hope": 0.5}
    ctxs = SOC.context(Hc, n1, Hc.hives["h1"], d1, KIND, c_, Hc.now())
    check(abs(ctxs["boost"].get("falter", 0) - D_CONTAGION * 0.8) < 1e-9 and ctxs["nres"] == 1.0,
          "a neighbour's stand: her falter + %.2f (0.4 x tie 0.8), her neighbours' share standing 1.0 (%s)"
          % (D_CONTAGION * 0.8, ctxs))
    SOC.soc_of(Hc, n2.id)["res"] = ["falter", Hc.now() - 61.0]
    ctxs = SOC.context(Hc, n1, Hc.hives["h1"], d1, KIND, c_, Hc.now())
    check(not ctxs["boost"], "a minute later it has passed (%s)" % ctxs["boost"])
    cnt = {True: 0, False: 0}
    for stand in (True, False):
        for trial in range(30):
            m, dm, km = held(Hc, "ct-%s-%d" % (stand, trial), KIND, 500 + trial)
            o, do, ko = held(Hc, "co-%s-%d" % (stand, trial), KIND, 700 + trial)
            m.percepts = [{"kind": "person", "id": o.id, "dist": 1.2, "held": KIND, "taken": "h1", "name": "x"}]
            for x, y in ((m, o), (o, m)):
                s = SOC.soc_of(Hc, x.id)
                s["ties"][y.id] = 0.9
                s["tt"][y.id] = Hc.now()
                s["seed"] = 1.0
            m.stats.update(courage=0.5, willpower=0.5)
            for sec in range(40):
                if stand:
                    SOC.soc_of(Hc, o.id)["res"] = ["falter", Hc.now()]
                m.percepts = [{"kind": "person", "id": o.id, "dist": 1.2, "held": KIND, "taken": "h1", "name": "x"}]
                CMT.run(Hc, m, dm, km, 1)
                if m.ahold_rt.get("cm") == "falter":
                    cnt[stand] += 1
    check(cnt[True] > cnt[False] * 1.2 and cnt[True] > 0, "beside a woman who stands against it she stands more often "
          "(falter %d of 1200 seconds beside a stand, %d without)" % (cnt[True], cnt[False]))
    # F2: social life writes no note, no placement, no device record (but the whisper log)
    H, hive, dev, ids = ring_world(4, seed)
    hive["notes"] = {"r0": {"x": 1}}
    before = json.dumps({"notes": hive.get("notes"), "devices": hive["devices"], "orders": hive.get("orders"),
                         "moves": hive.get("moves")}, sort_keys=True, default=str)
    for x in ids:
        SOC.learn(H, hive, x, "strike", s=0.9, sign="together")
        SOC.learn(H, hive, x, "door", at=[1, 1, 1], s=0.9)
        for y in ids:
            if y != x:
                s = SOC.soc_of(H, x)
                s["ties"][y] = 0.9
                s["tt"][y] = H.now()
    t = H.now()
    for i in range(30):
        t += GH
        SOC.bg(H, hive, GH, t)
    after = json.dumps({"notes": hive.get("notes"), "devices": hive["devices"], "orders": hive.get("orders"),
                        "moves": hive.get("moves")}, sort_keys=True, default=str)
    check(before == after and SOC.ensure(hive)["plans"], "F2: rumours, strikes and plans ran for 30 game hours - and the hive's "
          "notes, orders, moves and every device record are as they were (a plan formed: %d)" % len(SOC.ensure(hive)["plans"]))
    TEXTS.extend(harvest_texts(Hc))
    sec_pens(seed)
    sec_plan_window(seed)
    sec_remote(seed)


def sec_remote(seed):
    """(verdict finding 8; routed item 3) A remote hive's social life is frozen (background.social_mode "off",
    economy_minds.md 9.1: "rumours and plans frozen"): over the same game hours that move a far hive's ties, knowing,
    rumours and plans, nothing of a remote hive's moves."""
    got = {}
    for where, dx in (("remote", BG.FAR_R + 4000.0), ("far", 400.0)):
        H, hive, dev, ids = ring_world(3, seed)
        a, b = ids[0], ids[1]
        for x, y in ((a, b), (b, a)):
            s = SOC.soc_of(H, x)
            s["ties"][y] = 0.7
            s["tt"][y] = H.now()
            s["seed"] = 1.0
        rid = SOC.learn(H, hive, a, "door", at=[hive["x"] + 3, hive["y"] - 14, hive["z"]], s=0.9)
        SOC._know(SOC.soc_of(H, b), rid, 0.8, H.now())
        SOC.learn(H, hive, a, "help", s=0.9)
        H.s.player.pos = [hive["x"] + dx, 60.0, hive["z"]]
        mode = BG.social_mode(H, hive)

        def snap():
            return json.dumps({"soc": [H.s.npcs.index[x].get("soc") for x in ids], "social": hive.get("social")},
                              sort_keys=True, default=str)
        before = snap()
        t = H.now()
        for i in range(4):
            t += 2 * GH
            SOC.bg(H, hive, 2 * GH, t)
        got[where] = (mode, before == snap(), len(SOC.ensure(hive)["plans"]))
    check(got["remote"][:2] == ("off", True) and got["far"][0] == "bg" and not got["far"][1] and got["far"][2] >= 1,
          "a remote hive's social life is frozen - ties, knowing, rumours and plans as they were over eight game hours "
          "that formed a plan far away (%s)" % got)


def sec_plan_window(seed):
    """(verdict finding 6) A ripe plan's window by a member loose: a member let out (within a game hour of her release)
    or night with a member loose - by day a member loose this long while is no window (economy_minds.md 7.6)."""
    res = {}
    for case in ("loose_day", "let_out_day", "loose_night"):
        H, hive, dev, ids = ring_world(3, seed)
        a, b = ids[0], ids[1]
        for x, y in ((a, b), (b, a)):
            s = SOC.soc_of(H, x)
            s["ties"][y] = 0.7
            s["tt"][y] = H.now()
            s["seed"] = 1.0
        rid = SOC.learn(H, hive, a, "door", at=[hive["x"] + 3, hive["y"] - 14, hive["z"]], s=0.9)
        SOC._know(SOC.soc_of(H, b), rid, 0.8, H.now())
        H.s.player.pos = [hive["x"] + 400.0, 60.0, hive["z"]]
        H.s.npcs.is_night = (lambda: True) if case == "loose_night" else (lambda: False)
        t = H.now()
        for i in range(2):                                      # (the plan forms; not ripe yet)
            t += 2 * GH
            SOC.bg(H, hive, 2 * GH, t)
        sh = SOC.ensure(hive)
        p = ([p for p in sh["plans"].values() if a in p["m"]] or [{}])[0]
        if not p:
            res[case] = "no plan"
            continue
        p["ready"] = 0.5
        sm = H.s.npcs.index[a]                                  # (she is out of her device, loose in the halls)
        tk = dict(sm.get("taken") or {})
        tk.pop("dev", None)
        tk["stage"] = "loose"
        sm["taken"] = tk
        if dev["occ"][0] == a:
            dev["occ"][0] = None
        sm["pos"] = [dev["a"][0] + 1.5, dev["a"][1], dev["a"][2]]
        SOC.on_release(H, hive, a, "freed", t - (2 * SOC.PLAN_OPEN_S if case != "let_out_day" else 10.0))
        p["ready"] = 0.9                                        # (then it ripens)
        t += SOC.STEP_S
        SOC.bg(H, hive, SOC.STEP_S, t)
        res[case] = p.get("trig") if p.get("open") else None
    check(res == {"loose_day": None, "let_out_day": "release", "loose_night": "night"},
          "a ripe plan's window by a loose member: by day only when she was let out within the hour (%s)" % res)


def _planned(seed, n=3, ready=0.9, night=False):
    """A far v2 stand-in hive with n women on one ring, held out of the world, the first two of them tied and knowing the
    same door: their plan formed and ready.  (H, hive, dev, ids, plan, its id, now)."""
    H, hive, dev, ids = ring_world(n, seed)
    a, b = ids[0], ids[1]
    for x, y in ((a, b), (b, a)):
        s = SOC.soc_of(H, x)
        s["ties"][y], s["tt"][y], s["seed"] = 0.7, H.now(), 1.0
    rid = SOC.learn(H, hive, a, "door", at=[hive["x"] + 3, hive["y"] - 14, hive["z"]], s=0.9)
    SOC._know(SOC.soc_of(H, b), rid, 0.8, H.now())
    H.s.player.pos = [hive["x"] + 400.0, 60.0, hive["z"]]
    H.s.npcs.is_night = lambda: night
    beats(H, hive, 2, GH)
    pid = [k for k, p in SOC.ensure(hive)["plans"].items() if a in p["m"]][0]
    p = SOC.ensure(hive)["plans"][pid]
    p["ready"] = ready
    return H, hive, dev, ids, p, pid


def beats(H, hive, n=1, secs=None):
    """The hive's social passes: n beats of secs clock seconds (a pass each)."""
    for i in range(n):
        H.s.clock.t += secs or SOC.STEP_S
        SOC.bg(H, hive, secs or SOC.STEP_S, H.now())


def _at_large(H, hive, dev, nid, deck=None, stage="loose"):
    """Out of her device, as her index mirror has her: loose on a deck (or: on a cord, stage "taken")."""
    sm = H.s.npcs.index[nid]
    tk = dict(sm.get("taken") or {})
    tk.pop("dev", None)
    tk.pop("slot", None)
    tk["stage"] = stage
    sm["taken"] = tk
    dev["occ"] = [None if o == nid else o for o in dev["occ"]]
    y = dev["a"][1] if deck is None else hive["y"] - 14 - 11 * (deck - 1)
    sm["pos"] = [dev["a"][0] + 1.5, y, dev["a"][2]]


def sec_plan_life(seed):
    """A plan's whole life (economy_minds.md 7.6): its window opens for a member let out in the world or out of it, stands
    as long as its cause or the runner's way does and closes again; the runner may cross the decks; caught again - a
    device, a pen, a cord - the plan falls apart, whoever of it was out; the way found shut is not run again at once."""
    print("-- M6: a plan's life - its window opens, stands and closes; the runner; caught; the way found shut")
    # let out of her device out of the world (the far floor, a rescuer, the power): the window, as in the world
    res = {}
    for why in ("freed", "floor", "power", "transfer", "intake"):
        H, hive, dev, ids, p, pid = _planned(seed)
        H.devices.release_record(ids[0], why, by="a9")
        res[why] = (p.get("trig") if p.get("open") else None, SOC.soc_of(H, ids[0]).get("out_t") is not None)
    check(res == {"freed": ("release", True), "floor": ("release", True), "power": ("power", True), "transfer": (None, False),
                  "intake": (None, False)},
          "let out of her device out of the world, a member is her plan's window - handed on (a transfer, the Maw's intake) "
          "she is not (%s)" % res)
    # she runs where the way goes: other decks do not take the plan apart
    H, hive, dev, ids, p, pid = _planned(seed)
    H.devices.release_record(ids[0], "freed", by="a9")
    _at_large(H, hive, dev, ids[0], deck=2)
    beats(H, hive)
    check(SOC._state(H, hive, ids[0])[1:] == (True, 2) and p["deck"] == 1 and pid in SOC.ensure(hive)["plans"],
          "a runner on another deck is on her way, not moved off it: the plan stands")
    # caught again: a device, a pen, a cord - whoever of them was out
    res = {}
    for how in ("device", "pen", "cord"):
        for who in (0, 1):
            H, hive, dev, ids, p, pid = _planned(seed)
            for x in ids[:2]:
                H.devices.release_record(x, "freed", by="a9")
            SOC.started(H, hive, pid, ids[0], H.now())
            beats(H, hive)
            stood = pid in SOC.ensure(hive)["plans"]
            x = ids[who]
            if how == "device":
                H.devices.put_record(x, dev["id"], who, by="a1", how="keeper")
            elif how == "pen":
                pen = [q for q in hive["pens"] if q["deck"] == 1][0]
                H.pen_put_record(hive, pen, x)
            else:
                _at_large(H, hive, dev, x, stage="taken")
            beats(H, hive)
            res[how, "the first" if who == 0 else "the other"] = (stood, pid in SOC.ensure(hive)["plans"])
    check(all(v == (True, False) for v in res.values()), "caught again - a device, a pen, a cord - the plan falls apart, "
          "whoever of them was out (%s)" % {" ".join(k): v for k, v in res.items()})
    # the window closes with its cause: let out, she gets away - an hour on, those left wait for the next
    H, hive, dev, ids, p, pid = _planned(seed)
    p["m"] = list(ids)
    H.devices.release_record(ids[0], "freed", by="a9")
    SOC.started(H, hive, pid, ids[0], H.now())
    was = (p["trig"], p["lead"])
    H.escaped(ids[0], hive)
    beats(H, hive, int(1.5 * GH / SOC.STEP_S))
    shut_ = (p.get("open"), p.get("lead"), p["m"])
    alive = pid in SOC.ensure(hive)["plans"]
    H.devices.release_record(ids[1], "freed", by="a9")
    check(was == ("release", ids[0]) and alive and shut_ == (None, None, ids[1:]) and p.get("trig") == "release",
          "the one who went got out: her plan's window closes, the others wait for the next - and it opens again (%s -> %s)"
          % (was, shut_))
    # in the world: she runs it for real, to a gate that stands shut
    H = fresh_cm_world(seed)
    hive = H.hives["h1"]
    gate_blocks(H)
    H.s.npcs.is_night = lambda: True
    a = loose_in(H, "ra", 5, (500.5, 64.0, 484.5))
    b = loose_in(H, "rb", 6, (503.5, 64.0, 472.5))            # (by the gate already: she sees it held)
    c = loose_in(H, "rc", 7, (520.5, 64.0, 500.5))            # (a hall away)
    rid = SOC.learn(H, hive, a.id, "door", at=[500, 64, 469], s=0.9)
    sh = SOC.ensure(hive)
    sh["bt"] = H.now()
    p = sh["plans"]["h1.p9"] = {"m": [a.id, b.id, c.id], "rid": rid, "ready": 0.9, "trig": "night", "t": H.now(), "deck": 1,
                                "open": H.now(), "lead": None, "loose": []}
    ctx = Doing(H)
    first = [o for o in offers(H, a) if o[1] is CM.HollowEscape][0]
    act = first[1](**first[2])
    lead_on = []

    def each(t):
        if not lead_on and p.get("lead"):
            lead_on.append((SOC.plan_for(H, hive, b.id, H.now()), SOC.plan_for(H, hive, c.id, H.now())))
    went = drive(H, a, act, ctx, 60.0, each=each)
    check(first[2].get("mode") == "plan" and went[0] and went[1] == "done" and p["lead"] == a.id and ctx.pounds
          and set(x for _, x in ctx.pounds) == {(500, 64, 469)} and not ctx.tele, "at night, the plan's run is hers: %.0f m to "
          "the gate they planned, on her own feet, and she beats on it - it holds (%s)" % (484.5 - a.pos[2], went))
    near_, far_ = lead_on[0] if lead_on else (None, None)
    check(near_ and near_[1] == a.id and far_ and far_[1] is None, "the one near goes with the one who went first; the one a "
          "hall away goes the way they planned by herself (%s, %s)" % (near_, far_))

    def runs(n):
        return [o[2].get("mode") for o in offers(H, n) if o[1] is CM.HollowEscape or o[2].get("target") == a.id]
    now = H.now()
    got = {n.id: SOC.plan_for(H, hive, n.id, H.now()) is not None for n in (a, b, c)}
    modes = runs(a)
    beats_ = 0
    while H.now() < now + D_AGAIN - 10.0:
        H.s.clock.t += SOC.V1_STEP
        SOC.maybe_step(H, hive, H.now())
        beats_ += 1
    still = SOC.plan_for(H, hive, a.id, H.now()) is not None
    H.s.clock.t = now + D_AGAIN + 1.0
    later = SOC.plan_for(H, hive, a.id, H.now()) is not None
    check(got == {a.id: False, b.id: False, c.id: True} and "plan" not in modes and not still and later and p.get("open"),
          "the way found shut is not hers to run again at once, nor hers who stood there and saw it - the one a hall away "
          "may still try - and after %.0f s of the same night she may (%s; offered %s)" % (D_AGAIN, got, modes))
    # a better cause (the light out: the devices let go) is a new chance at once
    SOC.shut(H, hive, a.id, H.now(), pid="h1.p9")
    no = SOC.plan_for(H, hive, a.id, H.now())
    hive["power"] = 0.02
    H.s.clock.t += SOC.V1_STEP
    SOC.maybe_step(H, hive, H.now())
    check(no is None and p.get("trig") == "power" and SOC.plan_for(H, hive, a.id, H.now()) is not None,
          "a better cause since - the light out - is a new chance at once (%s)" % p.get("trig"))
    hive["power"] = 1.0
    # somebody of it on her way anew: she who found it shut a moment ago does not run it behind her either
    a.pos, b.pos = [500.5, 64.0, 484.5], [503.5, 64.0, 484.5]
    p.update({"lead": a.id, "tried": {}})
    before = SOC.plan_for(H, hive, b.id, H.now())
    p["tried"] = {b.id: H.now()}
    after = SOC.plan_for(H, hive, b.id, H.now())
    check(before and before[1] == a.id and after is None, "the way she found shut she does not run again behind another either (%s -> %s)"
          % (before, after))
    # her own run for the gate finds it shut: the plan that goes there is no way out either - one that goes elsewhere is
    for at, want in (([500, 64, 469], False), ([520, 64, 490], True)):
        sh["rum"][rid]["at"] = at
        p.update({"open": H.now(), "trig": "night", "lead": None, "tried": {}})
        a.pos, a.vel = [500.5, 64.0, 474.5], [0.0, 0.0, 0.0]
        drive(H, a, CM.HollowEscape(mode="away"), Doing(H), 30.0)
        got = SOC.plan_for(H, hive, a.id, H.now()) is not None
        check(got == want, "her own run finds the gate shut: a plan for %s is %s hers to run" %
              ("the gate" if not want else "another door", "still" if want else "no longer"))
    # a place they planned that is not the gate, only heard of - and nothing is shut there: seen for herself now, and on from it
    sh["rum"][rid].update({"at": [520, 64, 490], "true": False})
    p.update({"open": H.now(), "trig": "night", "lead": None, "tried": {}})
    know = SOC.soc_of(H, a.id)["know"]
    know[rid] = 0.4
    a.pos, a.vel, near_it = [500.5, 64.0, 484.5], [0.0, 0.0, 0.0], [99.0]
    ctx = Doing(H)
    r = drive(H, a, CM.HollowEscape(mode="plan", goal=[520, 64, 490], plan="h1.p9"), ctx, 60.0,
              each=lambda t: near_it.append(math.dist((a.pos[0], a.pos[2]), (520.5, 490.5))))
    check(r[1] == "done" and min(near_it) < 1.6 and know[rid] == 0.9 and sh["rum"][rid]["true"] and {q for _, q in ctx.pounds} == {(500, 64, 469)},
          "to the place they planned first (%.1f m), nothing shut there: what she had only heard she has seen (0.4 -> %.1f) - and on to the "
          "gate" % (min(near_it), know[rid]))
    sh["rum"][rid]["at"] = [500, 64, 469]
    # no way there: nobody leads, and three such starts are enough
    p.update({"open": H.now(), "trig": "night", "lead": None, "tried": {}})
    a.pos = [500.5, 64.0, 484.5]
    a.d.pop("hollow_gate", None)
    CM._cm(a)["gate_n"] = 0
    seen = []
    for i in range(3):
        act = CM.HollowEscape(mode="plan", goal=[500, 64, 469], plan="h1.p9")
        act.go = lambda *x, **k: False
        ok = act.start(a, ctx)
        act.stop(a, ctx)
        seen.append((ok, p.get("lead"), SOC.plan_for(H, hive, a.id, H.now()) is not None))
    check(seen == [(False, None, True), (False, None, True), (False, None, False)], "a start that finds no way there leaves "
          "no leader, and three of them end it for a while (%s)" % seen)
    # a loose woman's hope ripens a plan as a held one's does
    H = fresh_cm_world(seed)
    n = loose_in(H, "hp", 8)
    CM._cm(n)["hope"] = 0.85
    offers(H, n)
    h_ = SOC.soc_of(H, n.id).get("h")
    check(h_ is not None and abs(h_ - CM._cm(n)["hope"]) < 5e-4, "loose, her hope is what ripens a plan of hers (%.3f, her mind's "
          "%.3f)" % (h_ or -1.0, CM._cm(n)["hope"]))


def walled(w, x0, x1, z0, z1, y=64, h=4):
    """A room in the block world: walls of stone round x0..x1, z0..z1."""
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if x in (x0, x1) or z in (z0, z1):
                for yy in range(y, y + h):
                    w.set(x, yy, z, B.bid("stone"))


def sec_together(seed):
    """The others follow the one who went first (economy_minds.md 7.6): on their own feet - nobody is set down beside
    anybody -, at the door that will not open beside her, and never through what is shut between them."""
    print("-- M6: she keeps with the one who went first, on her own feet")
    from sentient.ai import actions as A
    from sentient.ai import situation as SIT
    from sentient.ai.brain import Brain
    # to the gate, one behind the other; both beat on it, each at a leaf of her own; both know it holds
    H = fresh_cm_world(seed)
    hive = H.hives["h1"]
    gate_blocks(H, wide=2)
    a = loose_in(H, "ta", 11, (500.5, 64.0, 484.5))
    b = loose_in(H, "tb", 12, (500.5, 64.0, 491.5))            # (right behind her: the same leaf is the nearest to both)
    rid = SOC.learn(H, hive, a.id, "door", at=[500, 64, 469], s=0.9)
    p = SOC.ensure(hive)["plans"]["h1.p8"] = {"m": [a.id, b.id], "rid": rid, "ready": 0.9, "trig": "night", "t": H.now(),
                                              "deck": 1, "open": H.now(), "lead": None, "loose": []}
    H.s.npcs.is_night = lambda: True
    for n in (a, b):
        CM._cm(n)["hope"] = 0.6
    ctx = Doing(H)
    last, hop, gap = {}, [0.0], []

    def each(t):
        for n in (a, b):
            q = last.get(n.id)
            if q is not None:
                hop[0] = max(hop[0], math.dist(q, n.pos))
            last[n.id] = list(n.pos)
        gap.append(math.dist(a.pos, b.pos))
    lead = CM.HollowEscape(mode="plan", goal=[500, 64, 469], plan="h1.p8")
    ctx.brains[a.id].current = lead
    lead.start(a, ctx)
    offer = [o for o in offers(H, b) if o[2].get("target") == a.id]
    own = [o for o in offers(H, b) if o[1] is CM.HollowEscape and o[2].get("mode") == "plan"]
    with_ = getattr(CM, "HollowStayWith", None)
    check(offer and offer[0][1] is with_ and own and own[0][0] < offer[0][0], "one of their plan on her way beside her: she is "
          "offered to keep with her on her own feet - before the same way by herself (%s, %s)"
          % (offer and (round(offer[0][0], 2), offer[0][1].name), own and round(own[0][0], 2)))
    if with_ is None:
        return
    res = drive_all(H, ctx, [(a, lead), (b, offer[0][1](**offer[0][2]))], 60.0, each=each)
    cells = {n.id: (int(math.floor(n.pos[0])), int(math.floor(n.pos[2]))) for n in (a, b)}
    arm = {n.id: round(min(math.dist((n.pos[0], n.pos[2]), (x + 0.5, 469.5)) for x in (500, 501)), 2) for n in (a, b)}
    blows = {n.id: sorted({q for i, q in ctx.pounds if i == n.id}) for n in (a, b)}
    check(res == {a.id: "done", b.id: "done"} and not ctx.tele and hop[0] < 0.6 and max(gap) < 12.0, "she runs after her step by "
          "step, never set down beside her (%s; the longest step %.2f m in 0.1 s; never more than %.1f m apart)"
          % (res, hop[0], max(gap)))
    check(cells[a.id] != cells[b.id] and all(v <= 1.3 for v in arm.values()) and blows[a.id] and blows[b.id]
          and blows[a.id] != blows[b.id], "at the gate that will not open each stands at a leaf of her own, within arm's reach, "
          "and beats on it (%s m; %s)" % (arm, blows))
    check(all(n.d.get("hollow_gate") and CM._cm(n)["hope"] < 0.55 for n in (a, b)) and SOC.plan_for(H, hive, b.id, H.now()) is None
          and SOC.plan_for(H, hive, a.id, H.now()) is None, "and both know now that it holds: hope down, the plan's way not run "
          "again at once (%s)" % {n.id: round(CM._cm(n)["hope"], 2) for n in (a, b)})
    # she comes up to the gate as the other gives it up: hardly a hand on it, but she has seen her give up
    H = fresh_cm_world(seed)
    gate_blocks(H, wide=2)
    a = loose_in(H, "la", 21, (500.5, 64.0, 472.5))
    b = loose_in(H, "lb", 22, (500.5, 64.0, 484.5))
    CM._cm(b)["hope"] = 0.6
    ctx = Doing(H)
    run, act = CM.HollowEscape(mode="away"), with_(target=a.id, until=60.0)
    ctx.brains[a.id].current = run
    ok, r, t, ct = run.start(a, ctx) and act.start(b, ctx), "run", 0.0, None
    while r == "run" and t < 30.0:
        t += 0.05
        H.s.clock.t += 0.05
        if ctx.brains[a.id].current is not None:
            if run.phase == "door":
                run.ct = min(run.ct, 1.0) if ct is None else 99.0      # (she beats on it until the other is just there)
            if run.step(a, ctx, 0.05) != "run":
                run.stop(a, ctx)
                ctx.brains[a.id].current = None
        r = act.step(b, ctx, 0.05)
        if ct is None and act.door is not None and act.ct > 0.3:
            ct = act.ct
    check(ok and ct and ct < 1.0 and r == "done" and b.d.get("hollow_gate") and CM._cm(b)["hope"] < 0.55, "come up to it as the other "
          "gives it up, she has seen it hold: she knows as well (at it %.1f s; %s, hope %.2f)" % (ct or -1.0, r, CM._cm(b)["hope"]))
    # a wall between them: she loses her, and nobody is set down beyond it (the game's own Follow does that)
    out = {}
    for cls in (with_, A.Follow):
        H = fresh_cm_world(seed)
        w = H.s.world = Blocks()
        walled(w, 490, 511, 460, 500)
        for x in range(490, 512):
            for yy in range(64, 68):
                w.set(x, yy, 484, B.bid("stone"))
        a = loose_in(H, "wa", 13, (500.5, 64.0, 466.5))
        b = loose_in(H, "wb", 14, (500.5, 64.0, 494.5))
        ctx = Doing(H)
        r = drive(H, b, cls(target=a.id, until=40.0), ctx, 30.0)
        out[cls.name] = (r[1], r[2], len(ctx.tele), b.pos[2] > 484.0)
    mine, game = out[with_.name], out[A.Follow.name]
    check(mine[0] == "fail" and mine[1] < 15.0 and mine[2] == 0 and mine[3] and game[2] > 0, "a wall between them: she gives it "
          "up on her own side of it after %.0f s (the game's own Follow sets her down beyond it: %d time(s))" % (mine[1], game[2]))
    # the one she kept with is caught, or falls: she is on her own
    out = {}
    for how in ("cord", "device", "pen", "faint", "gone"):
        H = fresh_cm_world(seed)
        gate_blocks(H)
        a = loose_in(H, "ca", 15, (500.5, 64.0, 484.5))
        b = loose_in(H, "cb", 16, (500.5, 64.0, 487.5))
        ctx = Doing(H)
        act = with_(target=a.id, until=40.0)
        r0 = drive(H, b, act, ctx, 1.0)[1]
        if how == "cord":
            a.d["tether"] = {"by": "a1"}
        elif how == "device":
            a.d["ahold"] = {"kind": "frame", "dev": "x", "slot": 0}
        elif how == "pen":
            pen = H.hives["h1"]["pens"][0]                    # (as alien_actions.pen_in and push_in: on its floor, its door shut)
            a.d["taken"].update({"stage": "pen", "pen": pen["id"]})
            pen["occ"].append(a.id)
            a.pos = [pen["cells"][1][0] + 0.5, 64.0, pen["cells"][1][2] + 0.5]
        elif how == "faint":
            a.body.unconscious = True
        else:
            H.s.npcs.active.pop(a.id)
        out[how] = (r0, act.step(b, ctx, 0.1), with_(target=a.id).start(b, ctx))
    check(all(v == ("run", "done", False) for v in out.values()), "taken again, in a pen, down, gone: nobody to keep with (%s)" % out)
    H = fresh_cm_world(seed)
    gate_blocks(H)
    a = loose_in(H, "cc", 15, (500.5, 64.0, 484.5))
    b = loose_in(H, "cd", 16, (500.5, 64.0, 487.5))
    act, off = with_(target=a.id, until=40.0), []
    for z in (487.5 + CM.STAY_LOST - 3.0, 487.5 + CM.STAY_LOST + 3.0):
        a.pos = [500.5, 64.0, z]
        off.append(drive(H, b, act, Doing(H), 0.2)[1])
        b.pos = [500.5, 64.0, 487.5]
    check(off == ["run", "fail"], "too far off to keep up with: she has lost her (%.0f m: %s)" % (CM.STAY_LOST, off))
    # a door shuts between them, the sap in its rams: her own fists on it, and it holds - she has lost her
    H = fresh_cm_world(seed)
    w = gate_blocks(H, wide=2)
    hive = H.hives["h1"]
    for x in range(480, 521):
        for yy in range(64, 68):
            w.set(x, yy, 480, 0 if x == 500 and yy < 66 else B.bid("stone"))
    for yy in (64, 65):
        w.set(500, yy, 480, B.bid("hollow_door"), 16 if yy == 65 else 0)       # (unlocked: the first is through it, it shuts behind her)
    a = loose_in(H, "sa", 23, (500.5, 64.0, 483.5))
    b = loose_in(H, "sb", 24, (500.5, 64.0, 489.5))
    CM._cm(b)["hope"] = 0.6
    ctx = Doing(H)
    act, run = with_(target=a.id, until=60.0), CM.HollowEscape(mode="away")
    ctx.brains[a.id].current = run
    ok = run.start(a, ctx) and act.start(b, ctx)
    locked, r, t = None, "run", 0.0
    while r == "run" and t < 30.0:
        t += 0.05
        H.s.clock.t += 0.05
        if ctx.brains[a.id].current is not None and run.step(a, ctx, 0.05) != "run":
            ctx.brains[a.id].current = None
        r = act.step(b, ctx, 0.05)
        if locked is None and a.pos[2] < 478.4:
            locked = t
            for yy in (64, 65):
                w.set(500, yy, 480, B.bid("hollow_door"), B.DOOR_LOCKED | (16 if yy == 65 else 0))
    blows = {q for i, q in ctx.pounds if i == b.id}
    said = [x for x in H.s.npcs.said if x[1] == b.id] + [x for x in getattr(ctx, "shouts", ()) if b.id in x]
    check(ok and locked and r == "fail" and b.pos[2] > 480.9 and blows == {(500, 64, 480)} and CM._cm(b)["hope"] < 0.55 and not ctx.tele
          and b.d.get("hollow_gate"), "a door of theirs shut and locked between them: up to it, her own fists on it, and it holds - she "
          "has lost her, and knows whom it opens for (%s, %s, hope %.2f, %.1f s after it shut)"
          % (r, sorted(blows), CM._cm(b)["hope"], t - (locked or 0.0)))
    # another captive making her escape beside her, no plan of theirs: the timid keep with her, the bold go their own way -
    # and the game's Follow, which sets people down, is put off inside the walls (but not the party's)
    H = fresh_cm_world(seed)
    gate_blocks(H)
    a = loose_in(H, "fa", 17, (500.5, 64.0, 484.5))
    b = loose_in(H, "fb", 18, (502.5, 64.0, 486.5))
    H.s.npcs.escape_leader = lambda n: (a.id, None) if n is b else None
    st = SIT.state(b)
    st["b"], st["frantic"] = 0.95, 0.3
    got = {}
    for who, cour in (("timid", 0.3), ("bold", 0.8)):
        b.stats["courage"] = cour
        br = Brain(b, random.Random(seed))
        mine = [[o[0], o[1]] for o in offers(H, b, br)]
        rest = []
        br._captive(H.s.npcs, b, st, lambda s_, c, w, **kw: rest.append([s_, c]), 0.4)
        every = mine + rest
        for c in every:                                       # (Brain.decide's own rule for what is put off)
            cd = br.cooldown.get(c[1].name)
            if cd and H.now() < cd:
                c[0] *= 0.25
        top = {c[1].name: round(c[0], 2) for c in sorted(every, key=lambda c: c[0])}
        got[who] = (top.get(with_.name), top.get("follow"), top.get("hollow_escape"))
    check(got["timid"][0] and got["timid"][1] and got["timid"][0] > 3 * got["timid"][1] and got["bold"][0] is None
          and not got["bold"][1], "the timid keep with the one who runs - on their own feet: the game's Follow is put off inside the "
          "walls (keeping with her, Follow, her own run: %s)" % got)
    b.stats["courage"] = 0.3
    br = Brain(b, random.Random(seed))
    offers(H, b, br)
    put_off = br.cooldown.get("follow", 0.0) > H.now()
    offers(H, b, br, first=[(2.0, A.Follow)])
    check(put_off and not br.cooldown.get("follow"), "... but never her following somebody who took her along")
    # she runs with her: that holds against the game's away-escape as her own run does (R2)
    br = Brain(b, random.Random(seed))
    br.current = with_(target=a.id, until=30.0)
    top = max(o[0] for o in offers(H, b, br) if o[1] is with_)
    away = 0.95 + 0.8 * st["b"] + 0.4 * st["frantic"]
    check(top >= away + CM.ESC_HOLD - 1e-9, "under way with her, that holds over the game's own away-escape (%.2f, %.2f)" % (top, away))
    hive = H.hives["h1"]
    H.s.npcs.is_night = lambda: True
    rid = SOC.learn(H, hive, a.id, "door", at=[500, 64, 469], s=0.9)
    SOC.ensure(hive)["plans"]["h1.p6"] = {"m": [a.id, b.id], "rid": rid, "ready": 0.9, "trig": "night", "t": H.now(), "deck": 1,
                                          "open": H.now(), "lead": a.id, "loose": [a.id, b.id]}
    st["b"], st["frantic"] = 0.95, 0.9
    run = H.s.npcs.brains[a.id] = CMT.Brain(a)
    run.current = CM.HollowEscape(mode="plan", goal=[500, 64, 469], plan="h1.p6")
    b.mind.emotions["fear"] = 0.0
    away, top = 0.95 + 0.8 * st["b"] + 0.4 * st["frantic"], {}
    for how in ("before", "under way"):
        br.current = with_(target=a.id, until=40.0, plan="h1.p6") if how == "under way" else None
        top[how] = max([o[0] for o in offers(H, b, br) if o[1] is with_ and o[2].get("plan") == "h1.p6"] or [0.0])
    check(0.0 < top["before"] < away + 0.25 and top["under way"] >= away + CM.ESC_HOLD - 1e-9, "one of their plan as well, at the end "
          "of her nerves (%s against %.2f)" % ({k: round(v, 2) for k, v in top.items()}, away))
    # let out of her device beside the one who has gone first: after her
    H = fresh_cm_world(seed)
    hive = H.hives["h1"]
    gate_blocks(H)
    H.s.npcs.is_night = lambda: True
    n, dev, k = held(H, "rb", "frame", 20)
    n.body.energy = 1.0
    a = loose_in(H, "ra", 19, (n.pos[0], 64.0, n.pos[2] - 6.0))
    rid = SOC.learn(H, hive, a.id, "door", at=[500, 64, 469], s=0.9)
    SOC.ensure(hive)["plans"]["h1.p7"] = {"m": [a.id, n.id], "rid": rid, "ready": 0.9, "trig": "night", "t": H.now(), "deck": 1,
                                          "open": H.now(), "lead": a.id, "loose": [a.id]}
    H.s.npcs.index[n.id]["taken"] = {"hive": "h1", "stage": "loose"}
    n.d["taken"]["stage"] = "loose"
    CM.on_release(H, n, n.d.pop("ahold"), "freed", "a9")
    first = H.s.npcs.brains[n.id].started
    check(first and first[-1].name == with_.name and first[-1].kw.get("target") == a.id, "let out of her device beside the one who "
          "went first: her first steps are after her (%s, %.0f m)" % ([x.name for x in first], math.dist(a.pos, n.pos)))


_REAL = {}


class PlanBlocks(Blocks):
    """The blocks of a hive as its generator laid them out (hive2/walk.World over its plan), and what is set since."""
    def __init__(self, base):
        super().__init__()
        self.base = base

    def get(self, x, y, z):
        v = self.b.get((int(x), int(y), int(z)))
        return v[0] if v is not None else self.base.get(int(x), int(y), int(z))

    def get_meta(self, x, y, z):
        v = self.b.get((int(x), int(y), int(z)))
        return v[1] if v is not None else self.base.get_meta(int(x), int(y), int(z))


def factory_hive(seed, hid="h9"):
    """A small factory as it is generated - its halls, stairs and seal-doors, shut and locked - in the stand-in manager, its
    plan known to the router (route.py): (H, hive, plan)."""
    from sentient.hollow import hive_gen2 as G2
    from sentient.hollow import route as RT
    from sentient.hollow.hive2 import walk
    if "plan" not in _REAL:
        h = G2.build(1234, "labor", "small")
        plan = _REAL["plan"] = G2._assemble(h, h.reach, True, time.time())
        _REAL["base"] = walk.World(plan["grid"], plan["columns"], 20, overlay=G2.overlay(plan))
    plan = _REAL["plan"]
    H = fresh_cm_world(seed)
    H.s.world = PlanBlocks(_REAL["base"])
    g = plan["gate"]
    hive = H.hives[hid] = {
        "id": hid, "gen": 2, "name": "the Lattice Works", "x": 30, "z": 30, "y": 0, "rot": 0, "dead": False, "power": 1.0,
        "captives": [], "pens": [], "devices": {}, "doors": {},
        "a": {"gate_in": list(g["inside"]), "gate_out": list(g["outside"]), "gate_doors": [list(c) for c in g["doors"]],
              "doors": [{"id": d["id"], "deck": d["deck"], "cells": [list(c) for c in d["cells"]], "f": d["f"],
                         "sap": bool(d["sap"]), "role": d["role"]} for d in plan["doors"]]}}
    ECO.init_eco(hive, plan, now=H.now())
    H.plans = {hid: plan}
    H.inside = lambda hv, pos, pad=0.0: bool(RT.inside(H, hv, pos, pad)) if hv.get("gen") == 2 else True
    return H, hive, plan


def sec_doors(seed):
    """Their doors as they stand (routed: "read a door's lock in HollowEscape"): one that is unlocked, open or broken lets
    anybody through; one held by the sap goes slack when the sap runs low and gives to her weight (integration.md: "the
    settle (sap), Sentinels/escapes (forced)"); any other holds.  What she knows of a door is by the door itself."""
    print("-- M6: their doors - shut, open, broken, and slack for want of sap")
    from sentient.hollow import route as RT
    # the gate, two leaves of it: one unlocked, open or gone is a way out; both shut hold her, and so does half a leaf
    out = {}
    door = B.bid("hollow_door")
    for how, state in (("shut", None), ("half", "half"), ("unlocked", 0), ("open", 4), ("gone", "gone")):
        H = fresh_cm_world(seed)
        hive = H.hives["h1"]
        w = gate_blocks(H, wide=2)
        for y in (64, 65):
            if state == "gone" or (state == "half" and y == 64):
                w.set(501, y, 469, 0)
            elif state not in (None, "half"):
                w.set(501, y, 469, door, state)
            w.set(503, y, 471, door, B.DOOR_LOCKED)            # (a pen's door beside the way out, shut: no way of hers)
        hive["pens"][0]["door"] = [503, 64, 471]
        for leaf in (500, 501):                                # (and two pens' doors right over the gate's leaves, a deck up)
            hive["pens"].append({"id": "h1:up%d" % leaf, "cells": [[leaf, 84, 468]], "door": [leaf, 84, 469], "occ": []})
        n = loose_in(H, "da", 21, (500.5, 64.0, 478.5))
        CM._cm(n)["hope"] = 0.6
        ctx = Doing(H)
        act = CM.HollowEscape(mode="away")
        drive(H, n, act, ctx, 40.0)
        knows = [r for r in SOC.ensure(hive)["rum"].values() if r["k"] == "door"]
        out[how] = (n.pos[2] < 469.0, len(ctx.pounds) > 0, bool(n.d.get("hollow_gate")), [r["at"] for r in knows])
        if how == "open":
            for leaf in (500, 501):
                for y in (64, 65):
                    w.set(leaf, y, 469, door, B.DOOR_LOCKED)
            H.s.clock.t += 30.0
            SOC._step(H, hive, 5.0, H.now(), "full")
            shut_again = [r["true"] for r in knows]
            for y in (64, 65):
                w.set(501, y, 469, door, 0)
            SOC._step(H, hive, 5.0, H.now(), "full")
            unlocked = [r["true"] for r in knows]
    check(out["shut"] == out["half"] == (False, True, True, []) and all(out[k] == (True, False, False, [[500, 64, 469]])
                                                                       for k in ("unlocked", "open", "gone")),
          "the gate shut holds her, the lower half of a leaf broken out of it too; one leaf of it unlocked, standing open or gone and "
          "she is out, not a blow struck - and she knows the door by where it stands (%s)" % out)
    check(shut_again == [False] and unlocked == [True], "... and what she knows is true as long as it lets anybody through: false "
          "once it is shut again, true when a leaf is unlocked (%s, %s)" % (shut_again, unlocked))
    # a real factory, three decks down, its sap run out: she forces each door the sap held on her way up, on foot, and the
    # gate - which it never held - keeps her in
    H, hive, plan = factory_hive(seed)
    w = H.s.world
    sap = {d["id"]: d for d in plan["doors"] if d.get("sap")}
    st = min((tuple(d["stand"]) for d in plan["devices"] if d.get("stand") and RT.deck_of(hive, d["stand"]) == 3))

    def climb(nid, state, level):
        n = loose_in(H, nid, CMT.stable("climb/" + nid), (st[0] + 0.5, float(st[1]), st[2] + 0.5))
        n.d["taken"]["hive"] = hive["id"]
        n.stats["strength"] = 0.5
        CM._cm(n)["hope"] = 0.6
        hive["doors"] = {i: {"slack": True} for i in sap} if state else {}
        hive["eco"]["line"]["sap"] = level
        w.b.clear()
        RT.doors_changed(H, hive)
        ctx = Doing(H)
        q, hop = [None], [0.0, 0.0]

        def each(t):
            if q[0] is not None:
                hop[0] = max(hop[0], math.dist((q[0][0], q[0][2]), (n.pos[0], n.pos[2])))
                hop[1] = max(hop[1], abs(q[0][1] - n.pos[1]))
            q[0] = list(n.pos)
        told, changed = [], RT.doors_changed
        RT.doors_changed = lambda H_, hv: (told.append(hv["id"]), changed(H_, hv))
        try:
            r = drive(H, n, CM.HollowEscape(mode="away"), ctx, 240.0, each=each)
        finally:
            RT.doors_changed = changed
        hop.append(len(told))
        H.s.npcs.active.pop(nid, None)
        gave = sorted(i for i, v in hive["doors"].items() if isinstance(v, dict) and v.get("forced"))
        return n, ctx, r, hop, gave
    n, ctx, r, hop, gave = climb("ua", True, 0.1)
    leaves = {i: [w.get_meta(*c) for c in sap[i]["cells"]] for i in gave}
    one = all(sum(1 for m in v if m & 4 and not m & B.DOOR_LOCKED) == 1 for v in leaves.values())
    at_gate = math.dist((n.pos[0], n.pos[2]), (plan["gate"]["inside"][0], plan["gate"]["inside"][2])) < 3.0
    check(r[1] == "done" and at_gate and RT.deck_of(hive, n.pos) == 0 and len(gave) >= 2 and one and hop[2] == len(gave) and not ctx.tele
          and hop[0] < 0.6 and hop[1] <= 0.75 and n.d.get("hollow_gate"), "a factory's sap run out: from a stand on deck 3 she climbs "
          "to the gate in %.0f s, on foot (never more than %.2f m in 0.1 s), forcing the doors the sap held (%s - the leaf she is "
          "at, and no other) - and the gate, which it never held, does not give" % (r[2], hop[0], ", ".join(gave)))
    s_ = H.s.npcs.index[n.id]["soc"]
    knew = {tuple(SOC.ensure(hive)["rum"][i]["at"]) for i in s_["know"]}
    words = {v for pr in CL.LINES.get("plan.push", ()) for v in pr}
    forced_said = [x[2] for x in H.s.npcs.said if x[1] == n.id and x[2] in words]
    check(knew == {tuple(sap[i]["cells"][0]) for i in gave} and forced_said, "she knows them for doors that give - to pass on, if "
          "they catch her again -, and she has said it aloud (%s; %s)" % (sorted(knew), forced_said[:1]))
    n, ctx, r, hop, gave = climb("ub", False, 0.1)
    n2, ctx2, r2, hop2, gave2 = climb("uc", False, 0.6)
    n3, ctx3, r3, hop3, gave3 = climb("ud", True, 0.6)
    check(len(gave) >= 2 and RT.deck_of(hive, n.pos) == 0 and not gave2 and RT.deck_of(hive, n2.pos) >= 1 and ctx2.pounds
          and n2.d.get("hollow_gate") and gave3 == gave, "the line itself low, no word of the settle's yet: the same (%s), and by its "
          "word alone, the line filling again (%s); with sap in the lines they hold - she beats on the first and it stays shut (deck %d)"
          % (", ".join(gave), ", ".join(gave3), RT.deck_of(hive, n2.pos)))
    # two of their doors side by side on a landing, and she has come to a stop between them: the one on her way, not the first at hand
    twins = [(i, j) for i in sap for j in sap if i != j and sap[i]["deck"] == sap[j]["deck"]
             and min(abs(p[0] - q[0]) + abs(p[2] - q[2]) for p in sap[i]["cells"] for q in sap[j]["cells"]) == 2]
    w.b.clear()
    at_it = {}
    for i, j in twins:
        p, q = min(((p, q) for p in sap[i]["cells"] for q in sap[j]["cells"]), key=lambda c: abs(c[0][0] - c[1][0]) + abs(c[0][2] - c[1][2]))
        n = loose_in(H, "ue", 45, ((p[0] + q[0]) / 2 + 0.5, float(p[1]), (p[2] + q[2]) / 2 + 1.5))
        n.d["taken"]["hive"] = hive["id"]
        act = CM.HollowEscape(mode="away")
        act.leg_cur = RT.Leg(tuple(p), 1.0, 60, "door", ("the landing", RT.DOOR_SEG + i))
        at_it[i] = act._door(n, Doing(H))
        H.s.npcs.active.pop(n.id, None)
    check(len(twins) == 2 and all(list(c) in [list(x) for x in sap[i]["cells"]] for i, c in at_it.items()), "two of their doors side by side "
          "on a landing, and she has stopped between them: she takes the one on her way (%s)" % at_it)
    # how long it takes: her strength, what she has left - and whoever is at it with her
    d = sap["door:1"]
    row = sorted(tuple(c) for c in d["cells"])
    took = {}
    for who, strength, energy, k in (("rested", 0.5, 1.0, 1), ("again", 0.5, 1.0, 1), ("strong", 1.0, 1.0, 1), ("spent", 0.5, 0.1, 1),
                                     ("three", 0.5, 1.0, 3)):
        w.b.clear()
        hive["doors"] = {i: {"slack": True} for i in sap}
        RT.doors_changed(H, hive)
        if who != "again":                                     # (the same door once more: what it took the first time is gone)
            ctx = Doing(H)
        acts = []
        for i in range(k):
            n = loose_in(H, "p%s%d" % (who, i), 40 + i, (row[i][0] - 0.5, float(row[i][1]), row[i][2] + 0.5))
            n.d["taken"]["hive"] = hive["id"]
            n.stats["strength"], n.body.energy = strength, energy
            act = CM.HollowEscape(mode="away")
            act.phase, act.gate, act.t, act.said, act.ct, act.up, act.door = "door", True, 0.0, True, 0.0, False, row[i]
            acts.append((n, act))
        t = 0.0
        while not CM.way_open(w, row) and t < 30.0:
            t += 0.05
            H.s.clock.t += 0.05
            for n, act in acts:
                if act.door is not None and act._work(n, ctx, act.door, 0.05):
                    break
        took[who] = round(t, 1)
        for n, act in acts:
            H.s.npcs.active.pop(n.id, None)
    check(abs(took["rested"] - 3.0) < 0.3 and took["strong"] < 0.8 * took["rested"] and took["spent"] > 1.8 * took["rested"]
          and abs(took["three"] - 1.0) < 0.3 and abs(took["again"] - took["rested"]) < 0.2, "a slack door gives by her strength and what "
          "she has left in her, and sooner to three than to one - shut again, it takes as much again (%s s)" % took)
    # the sap fails, and that is the window two of them waited for: the way they planned, together, through the door that gives
    w.b.clear()
    hive["doors"] = {}
    hive["eco"]["line"]["sap"] = 0.6
    RT.doors_changed(H, hive)
    at = list(sap["door:1"]["cells"][0])
    near = min((tuple(d["stand"]) for d in plan["devices"] if d.get("stand") and RT.deck_of(hive, d["stand"]) == 1
                and RT.seg_at(H, hive, d["stand"]) is not None and math.dist(d["stand"], at) > 4.0), key=lambda c: math.dist(c, at))
    a, b = (loose_in(H, i, sd, (near[0] + 0.5 + dx, float(near[1]), near[2] + 0.5)) for i, sd, dx in (("va", 71, 0.0), ("vb", 72, 0.3)))
    for n in (a, b):
        n.d["taken"]["hive"] = hive["id"]
        H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
        hive["captives"].append(n.id)
        CM._cm(n)["hope"] = 0.6
        SOC.soc_of(H, n.id)["seed"] = 1.0
    rid = SOC.learn(H, hive, a.id, "door", at=at, deck=1, s=0.9)
    SOC._know(SOC.soc_of(H, b.id), rid, 0.8, H.now())
    pid = "h9.p1"
    SOC.ensure(hive)["plans"][pid] = {"m": [a.id, b.id], "rid": rid, "ready": 0.9, "trig": None, "t": H.now(), "deck": 1,
                                      "open": None, "lead": None, "loose": []}
    SOC._step(H, hive, 5.0, H.now(), "full")
    before = SOC.ensure(hive)["plans"][pid].get("open"), SOC.ensure(hive)["rum"][rid]["true"]
    hive["eco"]["line"]["sap"] = 0.1
    SOC._step(H, hive, 5.0, H.now(), "full")
    p = SOC.ensure(hive)["plans"][pid]
    after = p.get("trig"), SOC.ensure(hive)["rum"][rid]["true"]
    ctx = Doing(H)
    first = next(o for o in offers(H, a) if o[2].get("plan") == pid)
    lead = first[1](**first[2])
    ctx.brains[a.id].current = lead
    went = lead.start(a, ctx)
    second = next(o for o in offers(H, b) if o[2].get("plan") == pid)
    res = drive_all(H, ctx, [(a, lead), (b, second[1](**second[2]))], 90.0)
    up = [RT.deck_of(hive, n.pos) for n in (a, b)]
    gave = [i for i, v in hive["doors"].items() if v.get("forced")]
    s_ = SOC.soc_of(H, a.id)["know"].get(rid)
    check(before == (None, False) and after == ("sap", True) and first[1] is CM.HollowEscape and went and second[1] is CM.HollowStayWith
          and gave == ["door:1"] and up == [0, 0] and not ctx.tele and p.get("lead") == a.id and s_ == 0.9, "the sap in the lines, a plan "
          "for that door waits, and what they know of it is not so; the sap runs out - the window: one goes first, the other with her, "
          "the door gives and both are up at the gate on foot (%s -> %s; %s; decks %s)" % (before, after, res, up))
    # no room at it: nobody beats the air behind those who are
    H = fresh_cm_world(seed)
    gate_blocks(H, wide=1)
    a = loose_in(H, "qa", 51, (500.5, 64.0, 470.5))
    b = loose_in(H, "qb", 52, (500.5, 64.0, 476.5))
    a.stats["courage"] = b.stats["courage"] = 0.9
    ctx = Doing(H)
    res = drive_all(H, ctx, [(a, CM.HollowEscape(mode="away")), (b, CM.HollowEscape(mode="away"))], 40.0)
    blows = {i for i, _ in ctx.pounds}
    far = math.dist((b.pos[0], b.pos[2]), (500.5, 469.5))
    check(res == {a.id: "done", b.id: "done"} and a.id in blows and (b.id not in blows or far <= 1.6) and b.d.get("hollow_gate"),
          "one leaf and somebody at it: the one behind her strikes no blow at the air, and sees that it holds (%s, %.1f m off)"
          % (sorted(blows), far))


class Crowded(Doing):
    """... in a tick of the game's own: 500 nodes of path search for everybody (npcs.PATH_BUDGET), most of them gone already."""
    left = 0

    def tick(self, left=120):
        self.left = left

    def path_budget(self, n, k):
        k = min(k, self.left)
        self.left -= k
        return k


def choosing(H, hive, ctx, ns, secs, round_s=5.0, each=None, dt=0.05):
    """Each does what her own mind offers her most of all - her run, or keeping with the one who went first -, asked once a
    second, and the hive's own round shuts and locks what they leave open with nobody by it (manager._doors_warden: every
    round_s; 0: at once - and each door once behind the first of ns with the next one beside its leaf, not in it, too
    late).  Until they have both tried the gate.  {nid: [what she began, in turn]}."""
    door = B.bid("hollow_door")
    w = H.s.world
    did, cur, t, last, behind = {n.id: [] for n in ns}, {}, 0.0, 0.0, set()
    while t < secs:
        t += dt
        H.s.clock.t += dt
        ctx.tick()
        if t - last >= round_s:
            last = t
            for d in hive["a"]["doors"]:
                late = 1.1 if round_s or d["id"] in behind else 0.8
                for c in d["cells"]:
                    if d["role"] == "pen" or w.get(*c) != door or w.get_meta(*c) & B.DOOR_LOCKED and not w.get_meta(*c) & 4 \
                            or any(abs(n.pos[1] - c[1]) < 2.0 and math.dist((n.pos[0], n.pos[2]), (c[0] + 0.5, c[2] + 0.5))
                                   < (1.1 if n is ns[0] else late) for n in ns):
                        continue
                    behind.add(d["id"])
                    for y in (c[1], c[1] + 1):
                        w.set(c[0], y, c[2], door, (w.get_meta(c[0], y, c[2]) & ~4) | B.DOOR_LOCKED)
        for i, n in enumerate(ns):
            act = cur.get(n.id)
            if int((t + i * 0.3) / 1.0) != int((t + i * 0.3 - dt) / 1.0) or t <= dt:
                top = next((o for o in offers(H, n, ctx.brains[n.id]) if o[1] in (CM.HollowEscape, CM.HollowStayWith)), None)
                if top is not None and (act is None or type(act) is not top[1]) and not n.d.get("hollow_gate"):
                    if act is not None:
                        act.stop(n, ctx)
                    act = top[1](**top[2])
                    ctx.brains[n.id].current = cur[n.id] = act if act.start(n, ctx) else None
                    did[n.id].append((act.name if cur[n.id] is not None else "no " + act.name, RT_deck(hive, n.pos)))
                    act = cur[n.id]
            if act is not None and act.step(n, ctx, dt) != "run":
                act.stop(n, ctx)
                ctx.brains[n.id].current = cur[n.id] = None
        if each is not None:
            each(t)
        if all(n.d.get("hollow_gate") for n in ns) and not any(cur.values()):
            break
    return did, round(t)


def RT_deck(hive, pos):
    from sentient.hollow import route as RT
    return RT.deck_of(hive, pos)


def sec_decks(seed):
    """Up a factory's stairs on a route of many short legs (found in a real world: the one who followed stood on a landing
    for good, planning her way anew every step, while the other climbed away)."""
    print("-- M6: up a factory's decks - the one who keeps with her, and to someone from outside")
    from sentient.hollow import route as RT
    H, hive, plan = factory_hive(seed)
    sap = {d["id"]: d for d in plan["doors"] if d.get("sap")}
    stands = sorted(tuple(d["stand"]) for d in plan["devices"] if d.get("stand") and RT.deck_of(hive, d["stand"]) == 3)
    pairs = [(p, q) for p in stands for q in stands if 8.0 < math.dist(p, q) < 13.0]
    got, tight = [], None
    for p, q in (pairs[0], pairs[len(pairs) // 2]):
        H, hive, plan = factory_hive(seed)
        hive["doors"] = {i: {"slack": True} for i in sap}
        hive["eco"]["line"]["sap"] = 0.05
        RT.doors_changed(H, hive)
        a, b = (loose_in(H, i, sd, (c[0] + 0.5, float(c[1]), c[2] + 0.5)) for i, sd, c in (("wa", 81, p), ("wb", 82, q)))
        for n in (a, b):
            n.d["taken"]["hive"] = hive["id"]
            CM._cm(n)["hope"] = 0.6
        ctx = Crowded(H)
        her = {"still": 0.0, "far": 0.0, "hop": 0.0, "was": list(b.pos), "way": [], "beside": None}

        def each(t):
            d = math.dist(a.pos, b.pos)
            hop = math.dist(her["was"], b.pos)
            her["was"] = list(b.pos)
            her["far"], her["hop"] = max(her["far"], d), max(her["hop"], hop)
            her["still"] += 0.05 if hop < 0.005 and d > 4.0 else 0.0
            her["way"].append(tuple(b.pos))
            if a.pos[1] > -1.0 and ctx.brains[a.id].current is not None and ctx.brains[a.id].current.phase == "door":
                her["beside"] = round(d, 1)
            ctx.tick()
        ctx.tick()
        res = drive_all(H, ctx, [(a, CM.HollowEscape(mode="away")), (b, CM.HollowStayWith(target=a.id, until=200.0))], 150.0, dt=0.05,
                        each=each)
        got.append((round(math.dist(p, q), 1), res, [RT.deck_of(hive, n.pos) for n in (a, b)], round(her["still"], 1), round(her["far"], 1),
                    her["beside"], round(her["hop"], 2), bool(ctx.tele), b.d.get("hollow_gate") is not None))
        if tight is None:
            # (a place on her way with the ends of the next two legs of it within her reach already)
            for c in her["way"][::4]:
                lg = RT.plan_route(H, hive, c, (30, 1, 12), who=RT.CAPTIVE, near=2.5) or []
                if len(lg) > 3 and all(math.dist((l_.cell[0] + 0.5, l_.cell[1], l_.cell[2] + 0.5), c) <= l_.near for l_ in lg[:2]):
                    tight = c
                    break
    check(all(r[1] == {"wa": "done", "wb": "done"} and r[2] == [0, 0] and r[3] < 1.0 and r[4] < r[0] + 1.5 and r[5] is not None and r[5] < 3.5
              and r[6] < 0.6 and not r[7] and r[8] for r in got), "from deck 3 to the gate behind the one who went first: she never stands "
          "about while the other gets away, is beside her at the gate, on foot, and knows as well as she that it holds (apart at first, "
          "how it ended, decks, seconds stood still while 4 m off, farthest, apart at the gate, longest step, ...: %s)" % got)
    # the same with nothing left for her in three ticks of four: the next bit of her way is looked for while she walks
    H, hive, plan = factory_hive(seed)
    hive["doors"] = {i: {"slack": True} for i in sap}
    hive["eco"]["line"]["sap"] = 0.05
    RT.doors_changed(H, hive)
    p, q = pairs[len(pairs) // 2]
    a, b = (loose_in(H, i, sd, (c[0] + 0.5, float(c[1]), c[2] + 0.5)) for i, sd, c in (("va", 81, p), ("vb", 82, q)))
    for n in (a, b):
        n.d["taken"]["hive"] = hive["id"]
        CM._cm(n)["hope"] = 0.6
    ctx = Crowded(H)
    halt = {"was": list(b.pos), "n": 0, "on": False, "tick": 0}

    def tight_tick(t):
        still = math.dist(halt["was"], b.pos) < 0.02 and math.dist(a.pos, b.pos) > 3.0
        halt.update({"was": list(b.pos), "n": halt["n"] + (still and not halt["on"]), "on": still, "tick": halt["tick"] + 1})
        ctx.tick(120 if halt["tick"] % 4 == 0 else 0)
    ctx.tick()
    res = drive_all(H, ctx, [(a, CM.HollowEscape(mode="away")), (b, CM.HollowStayWith(target=a.id, until=200.0))], 150.0, dt=0.05,
                    each=tight_tick)
    check(res == {"va": "done", "vb": "done"} and halt["n"] <= 20, "in a crowd that leaves her a way looked for only now and then she "
          "still does not stop at every few steps of it (%s, stopped %d times from deck 3 to the gate)" % (res, halt["n"]))
    # as their own minds have it: the sap run out (no word of it from the settle yet), a plan for the first door on their way,
    # and the hive shutting the doors behind them - in its rounds, or at once, before the second is through
    p, q = pairs[len(pairs) // 2]
    ran = {}
    for how, round_s in (("in its rounds", 5.0), ("at once", 0.0)):
        H, hive, plan = factory_hive(seed)
        hive["eco"]["line"]["sap"] = 0.05
        H.s.npcs.is_night = lambda: True
        ns = [loose_in(H, i, sd, (c[0] + 0.5, float(c[1]), c[2] + 0.5)) for i, sd, c in (("xa", 87, p), ("xb", 88, q))]
        for n in ns:
            n.d["taken"]["hive"] = hive["id"]
            H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
            CM._cm(n)["hope"] = 0.6
        nd = RT.nearest_door(H, hive, ns[0].pos, RT.CAPTIVE)
        at = list(sap[nd[1]]["cells"][0])
        rid = SOC.learn(H, hive, "xa", "door", at=at, deck=3, s=0.9)
        SOC._know(SOC.soc_of(H, "xb"), rid, 0.8, H.now())
        SOC.ensure(hive)["plans"]["h9.p1"] = {"m": ["xa", "xb"], "rid": rid, "ready": 0.9, "trig": "sap", "t": H.now(), "deck": 3,
                                              "open": H.now(), "lead": None, "loose": ["xa", "xb"]}
        ctx = Crowded(H)
        way = {n.id: [0.0, list(n.pos), 0.0, 0.0] for n in ns}

        def each(t):
            for n in ns:
                v = way[n.id]
                hop = math.dist(v[1], n.pos)
                v[0], v[1], v[2] = v[0] + hop, list(n.pos), max(v[2], hop)
            way["xb"][3] = max(way["xb"][3], math.dist(ns[0].pos, ns[1].pos))
        did, took = choosing(H, hive, ctx, ns, 200.0, round_s, each=each)
        ran[how] = {"did": did, "s": took, "decks": [RT.deck_of(hive, n.pos) for n in ns], "walked": [round(way[n.id][0]) for n in ns],
                    "hop": round(max(way[n.id][2] for n in ns), 2), "far": round(way["xb"][3]), "tele": len(ctx.tele),
                    "knows": sorted(sum(1 for i in SOC.soc_of(H, n.id)["know"] if SOC.ensure(hive)["rum"][i]["k"] == "door") for n in ns)}
    one = ran["in its rounds"]
    check(one["did"] == {"xa": [("hollow_escape", 3)], "xb": [("hollow_stay_with", 3)]} and one["decks"] == [0, 0] and not one["tele"]
          and one["hop"] < 0.6 and one["walked"][1] < one["walked"][0] + math.dist(p, q) + 8.0 and one["far"] < math.dist(p, q) + 4.0
          and min(one["knows"]) >= 2,
          "as their own minds have it, a plan and the sap run out: one goes, the other keeps with her in one go, from deck 3 to the gate - "
          "no way round, nothing walked twice, the stairs between them or not; a door that gave to both of them, both know for one that "
          "does (%s)" % one)
    two = ran["at once"]
    check(two["decks"] == [0, 0] and not two["tele"] and two["hop"] < 0.6 and two["did"]["xb"][0] == ("hollow_stay_with", 3)
          and all(x[0] == "hollow_stay_with" or x[1] < 3 for x in two["did"]["xb"]) and min(two["knows"]) >= 2
          and two["walked"][1] < two["walked"][0] + math.dist(p, q) + 12.0,
          "every door shut again before the second is through: she forces each by herself, on the way the other went, and is at the gate "
          "too - and knows them for doors that give (%s)" % two)
    # their door behind her: straight on.  Before it: to it first
    went = {}
    for where, c in (("below it", p), ("above it", next(c for c in her["way"] if RT.deck_of(hive, c) == 1))):
        H, hive, plan = factory_hive(seed)
        hive["doors"] = {i: {"slack": True} for i in sap}
        RT.doors_changed(H, hive)
        n = loose_in(H, "xc", 89, (c[0] + (0.5 if where == "below it" else 0.0), float(c[1]), c[2] + (0.5 if where == "below it" else 0.0)))
        n.d["taken"]["hive"] = hive["id"]
        CM._cm(n)["hope"] = 0.6
        rid = SOC.learn(H, hive, n.id, "door", at=at, deck=3, s=0.9)
        pl = SOC.ensure(hive)["plans"]["h9.p1"] = {"m": [n.id, "xz"], "rid": rid, "ready": 0.9, "trig": "sap", "t": H.now(), "deck": 3,
                                                   "open": H.now(), "lead": None, "loose": [n.id]}
        ctx = Doing(H)
        act = CM.HollowEscape(mode="plan", goal=at, plan="h9.p1")
        ok = act.start(n, ctx)
        goes_to = act.label
        low = [n.pos[1]]
        r = drive(H, n, act, ctx, 120.0, each=lambda t: low.append(n.pos[1])) if ok else None
        went[where] = (goes_to, r and r[1], RT.deck_of(hive, n.pos), round(min(low) - low[0], 1), pl["lead"] == n.id)
    check(went == {"below it": ("running for the door they planned", "done", 0, 0.0, True),
                   "above it": ("running for the gate", "done", 0, went["above it"][3], True)} and went["above it"][3] > -1.0,
          "the door they planned behind her already, she does not go back down to it: straight on for the gate (%s)" % went)
    # beside her she stands, and does not shuffle after her every step: the way she came by is behind her
    H, hive, plan = factory_hive(seed)
    hive["doors"] = {i: {"slack": True} for i in sap}
    RT.doors_changed(H, hive)
    path = her["way"]
    i = next((i for i in range(0, len(path) - 40, 5) if RT.near_segs(H, hive, path[i], path[i + 40]) is False
              and abs(path[i + 40][1] - path[i + 60 if i + 60 < len(path) else -1][1]) < 0.1), 0)
    a, b = loose_in(H, "we", 85, path[i + 40]), loose_in(H, "wf", 86, path[i])
    for n in (a, b):
        n.d["taken"]["hive"] = hive["id"]
    ctx = Doing(H)
    act = CM.HollowStayWith(target=a.id, until=100.0)
    act.start(b, ctx)
    d0, by_legs = math.dist(a.pos, b.pos), False
    for _ in range(200):
        H.s.clock.t += 0.05
        act.step(b, ctx, 0.05)
        by_legs = by_legs or getattr(act, "leg_cur", None) is not None
    stood, d1, still = list(b.pos), math.dist(a.pos, b.pos), not CM._on_way(act)
    k = 3.1 / max(d1, 0.1)
    a.pos = [b.pos[0] + (a.pos[0] - b.pos[0]) * k, a.pos[1], b.pos[2] + (a.pos[2] - b.pos[2]) * k]
    for _ in range(60):
        H.s.clock.t += 0.05
        act.step(b, ctx, 0.05)
    check(by_legs and still and d0 > 4.0 and d1 <= CM.STAY_R + 0.1 and math.dist(stood, b.pos) < 0.05, "beside her she stands, the rest "
          "of the way she came by given up, and does not shuffle after her every step (%.1f m -> %.1f m; the other half a step on, she "
          "has moved %.2f m)" % (d0, d1, math.dist(stood, b.pos)))
    # to someone from outside, up on another deck, from just such a place
    H, hive, plan = factory_hive(seed)
    hive["doors"] = {i: {"slack": True} for i in sap}
    hive["eco"]["line"]["sap"] = 0.05
    w = H.s.world
    for d in plan["doors"]:
        if d["id"] in sap:
            for c in d["cells"]:
                for y in (c[1], c[1] + 1):
                    w.set(c[0], y, c[2], B.bid("hollow_door"), 4)
    RT.doors_changed(H, hive)
    came = {}
    for what, cls, key in (("someone from outside", CM.HollowHail, "target"), ("a woman who is afraid", CM.HollowComfort, "other")):
        n = loose_in(H, "wc" + key, 83, tight or (0.0, 0.0, 0.0))
        n.d["taken"]["hive"] = hive["id"]
        up = [c for c in path if c[1] > n.pos[1] + 5.0] or [(0.0, 99.0, 0.0)]
        o = CMT.person(H, "wd" + key, random.Random(84))
        o.pos = list(up[0])
        ctx = Crowded(H)
        act = cls(**{key: o.id})
        ctx.tick()
        d0 = math.dist(n.pos, o.pos)
        ok = act.start(n, ctx)
        act.d = 12.0
        t = 0.0
        while ok and t < 10.0:
            H.s.clock.t += 0.05
            t += 0.05
            ctx.tick()
            if act.step(n, ctx, 0.05) != "run":
                break
        came[what] = (round(d0, 1), round(math.dist(n.pos, o.pos), 1), CM._on_way(act))
        for x in (n, o):
            H.s.npcs.active.pop(x.id, None)
    check(tight is not None and all(v[0] > 5.0 and v[1] <= 3.0 and not v[2] for v in came.values()), "a flight of stairs above her, from a "
          "landing within reach of the next two legs of her way: she goes to them all the same, all the way (m off before, after 10 s, "
          "still on her way: %s)" % came)


def sec_open_pen(seed):
    """A pen whose door has fallen, or stands open, is no pen (routed): she takes the way out, and clear of it she is loose -
    on record too, for them to look for and to be free when she is far enough."""
    print("-- M6: a pen that shuts nobody in")
    door = B.bid("hollow_door")
    got = {}
    for how in ("shut", "gone", "unlocked", "open", "kept", "walled"):
        H = fresh_cm_world(seed)
        hive = H.hives["h1"]
        w = gate_blocks(H)
        pen = hive["pens"][0]
        pen.update({"cells": [[519 + i, 64, 519 + j] for i in range(3) for j in range(3)], "door": [520, 64, 518],
                    "outside": [520, 64, 517], "inside": [520, 64, 519]})
        for x in range(518, 523):
            for z in range(518, 523):
                if x in (518, 522) or z in (518, 522):
                    for y in range(64, 68):
                        w.set(x, y, z, B.bid("stone"))
        for y in (64, 65):
            m = {"shut": B.DOOR_LOCKED, "unlocked": 0, "open": 4, "kept": 4}.get(how)
            if m is None:
                w.set(520, y, 518, 0 if how == "gone" else B.bid("stone"))
            else:
                w.set(520, y, 518, door, m | (16 if y == 65 else 0))
        a, b = (loose_in(H, i, sd, p, stage="pen") for i, sd, p in (("oa", 61, (520.5, 64.0, 520.5)), ("ob", 62, (521.5, 64.0, 521.5))))
        for n in (a, b):
            n.d["taken"]["pen"] = pen["id"]
            H.s.npcs.index[n.id]["taken"] = {"hive": "h1", "stage": "pen", "pen": pen["id"]}
            H.s.npcs.index[n.id]["pinned"] = True
            pen["occ"].append(n.id)
            CM._cm(n)["hope"] = 0.6
        if how == "kept":
            k = CMT.person(H, "a7", random.Random(5))
            k.d["species"] = "hollow"
            k.d["hollow"] = {"caste": "keeper"}
            k.pos = [520.5, 64.0, 516.5]
        off = {o[1].__name__ for o in offers(H, a)}
        text = CM.persona_clause(a, H.s.npcs)
        got[how] = ("HollowEscape" in off, "HollowPace" in off, "does not hold you" in text)
        if how != "gone":
            continue
        # out through it on her own feet
        rid = SOC.learn(H, hive, a.id, "door", at=[500, 64, 469], s=0.9)
        SOC.ensure(hive)["plans"]["h1.p5"] = {"m": [a.id, b.id], "rid": rid, "ready": 0.9, "trig": None, "t": H.now(), "deck": 1,
                                              "open": None, "lead": None, "loose": []}
        for i in range(300):                                  # (her memory full of what matters to her)
            a.mind.remember(H.now(), "life", "A thing of mine, number %d" % i, None, "home", 0.8, 1.0)
            if len(a.mind.memories) >= a.mind.mem.CAP:
                break
        life = {m["id"] for m in a.mind.memories}
        ctx = Doing(H)
        act = CM.HollowEscape(mode="away")
        ctx.brains[a.id].current = act
        ok = act.start(a, ctx)
        track = []
        for i in range(200):
            H.s.clock.t += 0.1
            if act.step(a, ctx, 0.1) != "run":
                break
            offers(H, a)
            dd = math.dist((a.pos[0], a.pos[2]), (520.5, 518.5))
            track.append((round(dd, 1), H.pen_at(hive, a.pos) is not None, a.d["taken"]["stage"]))
            told = CM.persona_clause(a, H.s.npcs)
            if ("does not hold you" in told) != (a.d["taken"]["stage"] == "pen") or "You are shut in a pen" in told:
                track.append(("told", told[:120], "wrong"))
            if a.d["taken"]["stage"] == "loose":
                break
        sm = H.s.npcs.index[a.id]
        mem = [m for m in a.mind.memories if "pen" in (m.get("tags") or ())]
        check(ok and not ctx.tele and any(t[1] for t in track) and track[-1][2] == "loose" and track[-1][0] >= 1.5
              and all(t[2] == "pen" for t in track[:-1]) and sm["taken"] == {"hive": "h1", "stage": "loose"} and not sm.get("pinned")
              and a.id not in pen["occ"] and b.id in pen["occ"] and len(mem) == 1, "its door fallen: she runs out of it, and a step "
              "clear of the doorway she is loose on record - off the pen's list, the other still on it (%s ... %s; %s)"
              % (track[:1], track[-1:], sm["taken"]))
        p = SOC.ensure(hive)["plans"]["h1.p5"]
        check(p.get("open") and p.get("trig") == "release" and a.id in p["loose"], "... and that is her plan's window (%s)" % p.get("trig"))
        offers(H, a)
        check(len([m for m in a.mind.memories if "pen" in (m.get("tags") or ())]) == 1 and a.d["taken"]["stage"] == "loose",
              "... once")
        check(life <= {m["id"] for m in a.mind.memories}, "... and no memory of her own life gives way to it (%d of %d kept)"
              % (len(life & {m["id"] for m in a.mind.memories}), len(life)))
        # (a pen the hive has no record of any more: out in the halls she is loose, whatever hers was called)
        c = loose_in(H, "oc", 63, (505.5, 64.0, 505.5), stage="pen")
        c.d["taken"]["pen"] = "h1:pen99"
        offers(H, c)
        check(c.d["taken"]["stage"] == "loose" and "pen" not in c.d["taken"], "... and nobody stays penned by a pen that is no more")
        TEXTS.extend(harvest_texts(H))
    # at its bars her feet are past the last of its floor's cells (the pane stands in the middle of the next): she is in it all the same
    H = fresh_cm_world(seed)
    hive = H.hives["h1"]
    w = gate_blocks(H)
    pen = hive["pens"][0]
    pen.update({"cells": [[519 + i, 64, 519 + j] for i in range(3) for j in range(3)], "door": [520, 64, 518],
                "outside": [520, 64, 517], "inside": [520, 64, 519]})
    for x in range(518, 523):
        for z in range(518, 523):
            if x in (518, 522) or z in (518, 522):
                for y in range(64, 67):
                    w.set(x, y, z, B.bid("hollow_bars"))
    for y in (64, 65):
        w.set(520, y, 518, door, B.DOOR_LOCKED | (16 if y == 65 else 0))
    at_bars = {}
    for who, stage, pos, push in (("inside", "pen", (521.5, 64.0, 520.5), 2.0), ("outside", "loose", (523.5, 64.0, 520.5), -2.0)):
        n = loose_in(H, "ba" + who, 64, pos, stage=stage)
        if stage == "pen":
            n.d["taken"]["pen"] = pen["id"]
            pen["occ"].append(n.id)
        for _ in range(40):
            n.pos = list(CM.A.nav.move_entity(w, n.pos, [push, 0.0, 0.0], 0.05)[0])
        off = {o[1].__name__ for o in offers(H, n)}
        at_bars[who] = (round(n.pos[0], 2), H.pen_at(hive, n.pos) is None, "HollowEscape" in off, "HollowPace" in off, n.d["taken"]["stage"])
    check(at_bars["inside"][1:] == (True, False, True, "pen") and at_bars["outside"][1:] == (True, True, False, "loose")
          and 522.0 < at_bars["inside"][0] < 522.3 and 522.7 < at_bars["outside"][0] < 523.0, "pressed to the bars she is in her pen "
          "still, a hand's breadth past its floor - and one outside at the same bars is loose (x, off the floor's cells, offered the run, "
          "paces, on record: %s)" % at_bars)
    check(got == {"shut": (False, True, False), "gone": (True, False, True), "unlocked": (True, False, True), "open": (True, False, True),
                  "kept": (False, True, False), "walled": (False, True, False)}, "shut in it she paces; its door fallen, unlocked or "
          "open she goes for the way out - not with one of theirs in the doorway, nor where the opening is walled up (runs, paces, "
          "told so: %s)" % got)


def _pen_case(seed, watched, hours=2.0, asleep=0.0, leave=None):
    """Two women shut in one pen (tie 0.6), one knowing a door rumour, for `hours` game hours: watched (both in the world,
    their minds' choices each second - captive_mind.candidates, the real path) or not (out of the world; the hive's step
    pulled each second as a mind would); the other asleep on its floor for the first `asleep` hours; both out of the world
    from the hour `leave` on.  (the pen-mate knows it, their tie, she knew it before she woke, it was said aloud, she had
    the thought of it)."""
    H = fresh_cm_world(seed)
    hive = H.hives["h1"]
    hive["seed"] = 5000 + seed
    pen = hive["pens"][0]
    a = CMT.person(H, "pa%d" % seed, random.Random(seed))
    b = CMT.person(H, "pb%d" % seed, random.Random(seed + 1))
    for n, cell in ((a, pen["cells"][0]), (b, pen["cells"][1])):
        n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 3000, "how": "grab", "stage": "pen", "items": 0, "known": {}}
        H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
        n.pos = [cell[0] + 0.5, cell[1], cell[2] + 0.5]
        n.stats["courage"] = 0.5
    pen["occ"] = [a.id, b.id]
    hive["captives"] = [a.id, b.id]
    for x, y in ((a, b), (b, a)):
        s = SOC.soc_of(H, x.id)
        s["ties"][y.id] = 0.6
        s["tt"][y.id] = H.now()
        s["seed"] = 1.0
    SOC.learn(H, hive, a.id, "door", at=[1, 2, 3], s=0.9)
    SOC.ensure(hive)["bt"] = H.now()
    ctx = H.s.npcs
    ctx.s = H.s
    ctx.is_night = lambda: False
    ctx.weather_here = lambda m: {}
    if not watched:
        for n in (a, b):
            H.s.npcs.active.pop(n.id, None)
    brains = {a.id: CMT.Brain(a), b.id: CMT.Brain(b)}
    CM._VOICE["t"] = -1e9
    early = False
    for sec in range(int(round(hours * GH))):
        H.s.clock.t += 1.0
        if leave is not None and watched and sec >= leave * GH:
            watched = False                                        # (the player walks away: nobody's sleep is known any more)
            for n in (a, b):
                H.s.npcs.active.pop(n.id, None)
        b.sleeping = watched and sec < asleep * GH
        if b.sleeping:
            early = SOC.knows(H, b.id, "door", 0.01, hive) > 0
        if watched:
            for n, o in ((a, b), (b, a)):
                n.percepts = [{"kind": "person", "id": o.id, "dist": 1.0, "taken": "h1", "name": "x"}]
                CM.candidates(brains[n.id], ctx, n, [], lambda *a_, **k_: None, None)
        else:
            SOC.maybe_step(H, hive, H.now())
    lines = {v for pr in CL.LINES["soc.door"] for v in pr}
    return (SOC.knows(H, b.id, "door", 0.01, hive) > 0, SOC.tie(H, a.id, b.id), early,
            sum(1 for x in H.s.npcs.said if x[1] == a.id and x[2] in lines), any(t in CL.THOUGHTS["soc.door"] for _, t in b.mind.thoughts))


def sec_pens(seed):
    """(verdict finding 2) A pen's women whisper by the pen's own pass watched or not: the tiers change cost, not
    outcomes (economy_minds.md 9.1) - and their tie grows once, not twice, while their minds run."""
    trials, hours = 150, 2.0
    got = {True: 0, False: 0}
    ties = {True: [], False: []}
    heard = []
    for watched in (True, False):
        for i in range(trials):
            k, w, _, said, thought = _pen_case(seed * 1000 + i, watched, hours)
            got[watched] += 1 if k else 0
            ties[watched].append(w)
            if watched:
                heard.append((k, said, thought))
    # the pass's closed form: q = 1 - exp(-0.6 x tie x h) at each step taken (every V1_STEP s of the hours), on the tie
    # after that step's growth from 0.6
    n_steps = int(round(hours * GH) // SOC.V1_STEP)
    hs = SOC.V1_STEP / GH
    h_steps = n_steps * hs
    wt = 1.0 - (1.0 - 0.6) * math.exp(-D_TIE_GROW * h_steps)
    q = 1.0 - math.exp(-D_Q_BG * hs * sum(1.0 - 0.4 * math.exp(-D_TIE_GROW * hs * i) for i in range(1, n_steps + 1)))
    sd = math.sqrt(q * (1.0 - q) / trials)
    fw, fu = got[True] / float(trials), got[False] / float(trials)
    check(abs(fw - q) <= 3.5 * sd + 0.02 and abs(fu - q) <= 3.5 * sd + 0.02,
          "a pen passes a rumour at the same rate watched (%.2f) as unwatched (%.2f) - the pen's own pass, q %.2f over %.1f "
          "game hours (%d pairs each)" % (fw, fu, q, h_steps, trials))
    dw = max(abs(x - y) for x, y in zip(ties[True], ties[False]))
    check(dw < 1e-6 and abs(ties[True][0] - wt) < 1e-3, "and their tie grows once, not twice, while their minds run "
          "(watched %.4f, unwatched %.4f, closed form %.4f)" % (ties[True][0], ties[False][0], wt))
    told = [h for h in heard if h[0]]
    check(told and all(t for _, _, t in told) and sum(1 for _, s_, _ in told if s_) >= 0.9 * len(told) and max(s_ for _, s_, _ in told) == 1
          and not any(s_ or t for k, s_, t in heard if not k), "in the world it is whispered aloud, once, and she has the thought of it "
          "- and nothing of the kind where nothing passed (%d passed: %d said, %d thought of; %d not)"
          % (len(told), sum(1 for _, s_, _ in told if s_), sum(1 for _, _, t in told if t), len(heard) - len(told)))
    slept = [_pen_case(seed * 1000 + 500 + i, True, hours, asleep=hours / 2.0) for i in range(trials)]
    fs = sum(1 for r in slept if r[0]) / float(trials)
    check(not any(r[2] for r in slept) and abs(fs - q) <= 3.5 * sd + 0.02, "nobody is told anything in her sleep; and once she is "
          "awake they make up for it (%d of %d while she slept; %.2f of them by the end, q %.2f)"
          % (sum(1 for r in slept if r[2]), trials, fs, q))
    far = _pen_case(seed * 1000 + 900, True, hours, asleep=hours, leave=hours / 2.0)
    check(abs(slept[0][1] - wt) < 1e-3 and abs(far[1] - wt) < 1e-3, "their tie grows by the same hours, slept or not, and the player "
          "walking away in the middle of the night loses none of them (%.4f, %.4f, closed form %.4f)" % (slept[0][1], far[1], wt))


# ====================================================================== R2 - her run for the gate holds (routed WP-02)
def sec_escape(seed):
    print("-- R2: inside the walls, her run for the gate holds against the game's own away-escape (routed from WP-02)")
    from sentient.ai import situation as SIT
    H = fresh_cm_world(seed)
    n = CMT.person(H, "esc", random.Random(3))
    n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 3000, "how": "grab", "stage": "loose", "items": 0, "known": {}}
    n.pos = [503.5, 64.0, 503.5]
    SIT.state(n)["b"] = 0.95                                  # (the worst case: sure she is held, frantic)
    SIT.state(n)["frantic"] = 0.9
    ctx = H.s.npcs
    ctx.is_night = lambda: False
    ctx.weather_here = lambda m: {}
    br = CMT.Brain(n)
    cur = CM.HollowEscape(mode="away")
    cur.gate, cur.tried = True, False
    br.current = cur
    out = []

    def add(score, cls, why, **kw):
        out.append([score, cls, why, kw])
    CM.candidates(br, ctx, n, out, add, None)
    mine = max([o[0] for o in out if o[1] is CM.HollowEscape] or [0.0])
    b_ = SIT.state(n).get("b", 0.5)
    fr = SIT.state(n).get("frantic", 0.0)
    generic = 0.95 + b_ * 0.8 + fr * 0.4
    check(mine >= generic + CM.ESC_HOLD - 1e-9, "while she runs, hers is offered at %.2f against the away-escape's %.2f (+%.2f)"
          % (mine, generic, CM.ESC_HOLD))
    # the brain's forced decision, as it is (brain.Brain.decide): noise x0.9-1.1 on each; an interruptible action is replaced
    # only by a candidate scoring 0.25 over its own
    rng = random.Random(seed)
    swaps = 0
    for i in range(5000):
        g = generic * rng.uniform(0.9, 1.1)
        h = mine * rng.uniform(0.9, 1.1)
        if g > h and g >= h + 0.25:
            swaps += 1
    check(swaps == 0, "an interrupt's forced decision never swaps the away-escape in for her run (%d of 5000)" % swaps)
    old = 1.25 + b_ * 0.4 + 0.0 * 0.3
    swaps_old = 0
    for i in range(5000):
        g = generic * rng.uniform(0.9, 1.1)
        h = old * rng.uniform(0.9, 1.1)
        if g > h and g >= h + 0.25:
            swaps_old += 1
    check(swaps_old > 0, "(without the hold it would: %d of 5000 - the check has teeth)" % swaps_old)
    br.current = None
    out.clear()
    CM.candidates(br, ctx, n, out, add, None)
    fresh = max([o[0] for o in out if o[1] is CM.HollowEscape] or [0.0])
    check(fresh < generic + CM.ESC_HOLD, "not yet running, her escape is scored as ever (%.2f)" % fresh)
    # ... and one of the Hollow coming close while she runs - the moment interrupts come (its screech, a blow, a chase) -
    # takes nothing off the hold: the plain search loses nothing for it either (verdict finding 1)
    worst = []
    for dist in (8.0, 5.0, 3.0):
        for b_c, fr_c in ((0.95, 0.9), (0.8, 0.5), (0.6, 0.2)):
            mine_c, gen_c, sw = _esc_case(seed, dist, b_c, fr_c, running=True)
            worst.append((dist, b_c, round(mine_c, 2), round(gen_c, 2), sw))
    check(all(w[4] == 0 for w in worst) and all(w[2] >= w[3] + CM.ESC_HOLD - 1e-9 for w in worst),
          "one of the Hollow at 8, 5 or 3 m while she runs: hers still holds, no forced decision swaps the away-escape in "
          "(dist, b, hers, away-escape, swaps of 5000: %s)" % [w for w in worst if w[0] < 6.0][:3])
    far_c, gen_far, _ = _esc_case(seed, None, 0.6, 0.2, running=False)
    near_c, gen_near, _ = _esc_case(seed, 3.0, 0.6, 0.2, running=False)
    check(abs((far_c - near_c) - 0.5) < 1e-9, "not yet running, one of them close takes 0.5 off her run for the gate as "
          "ever (%.2f -> %.2f)" % (far_c, near_c))


def _esc_case(seed, dist, b_, fr, running=True, trials=5000):
    """(her run for the gate's score, Brain._captive's away-escape score, forced swaps in `trials`) for a loose woman
    with one of the Hollow `dist` m away (None: none in sight), sure she is held b_, frantic fr."""
    from sentient.ai import situation as SIT
    H = fresh_cm_world(seed)
    n = CMT.person(H, "escx", random.Random(3))
    n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 3000, "how": "grab", "stage": "loose", "items": 0, "known": {}}
    n.pos = [503.5, 64.0, 503.5]
    n.stats["courage"] = 0.3
    n.mind.emotions["fear"] = 0.5
    SIT.state(n)["b"] = b_
    SIT.state(n)["frantic"] = fr
    n.percepts = [] if dist is None else [{"kind": "person", "id": "a9", "dist": dist, "hollow": "keeper", "name": "it"}]
    ctx = H.s.npcs
    ctx.is_night = lambda: False
    ctx.weather_here = lambda m: {}
    br = CMT.Brain(n)
    if running:
        cur = CM.HollowEscape(mode="away")
        cur.gate, cur.tried = True, False
        br.current = cur
    out = []

    def add(score, cls, why, **kw):
        out.append([score, cls, why, kw])
    CM.candidates(br, ctx, n, out, add, None)
    mine = max([o[0] for o in out if o[1] is CM.HollowEscape and o[3].get("mode") == "away"] or [0.0])
    generic = 0.95 + b_ * 0.8 + fr * 0.4
    rng = random.Random(seed)
    swaps = 0
    for i in range(trials):
        g = generic * rng.uniform(0.9, 1.1)
        h = mine * rng.uniform(0.9, 1.1)
        if g > h and g >= h + 0.25:
            swaps += 1
    return mine, generic, swaps


# ====================================================================== D4, D8
def sec_after(seed):
    print("-- D4, D8: the Memory Loom's gaps told only while they last; the lasting harm counts only distressing kinds")
    H = fresh_cm_world(seed)
    n, dev, k = held(H, "gap", "memory", 77)
    now = H.now()
    n.d["med"]["memgap"] = [{"who": "x1", "until": now + 2 * DAY}]
    told = CM._p_body(n, "memory", now)
    n.d["med"]["memgap"] = [{"who": "x1", "until": now - 1.0}, {"who": "x2", "until": now + 9 * DAY}]
    none = CM._p_body(n, "memory", now)
    raw = CM._p_body(n, "memory", None)
    check("gaps in your memory" in told and "gaps" not in none and "gaps" not in raw,
          "a gap is told while it lasts; a closed one, one past the five-day bound, or one it cannot date never")
    d = {"taken": {"t": now - 2 * DAY}}
    CM._scar_note(d, None, "frame", now)
    for kd in ("rest", "vine", "nexus"):
        CM._scar_note(d, None, kd, now)
    s1 = d["hollow_scar"]["sev"]
    d2 = {"taken": {"t": now - 2 * DAY}}
    CM._scar_note(d2, None, "frame", now)
    s2 = d2["hollow_scar"]["sev"]
    d3 = {"taken": {"t": now - 2 * DAY}}
    for kd in ("frame", "cocoon", "loom"):
        CM._scar_note(d3, None, kd, now)
    s3 = d3["hollow_scar"]["sev"]
    check(abs(s1 - s2) < 1e-9 and s3 > s2, "the lasting harm counts the distressing kinds only: the frame and three of the hive's "
          "own furniture %.3f = the frame alone %.3f < three procedures %.3f" % (s1, s2, s3))
    lvl0 = CM.scar_level(d3, now)
    check(abs(CM.scar_level(d3, now + CM.SCAR_HALF) - lvl0 / 2) < 1e-3, "and it fades by half every five game days once she is out")


# ====================================================================== M8 - the cost of a held mind
def sec_cost(seed):
    print("-- M8: the cost of a held mind (v2 context, ambient and social): <= 0.05 ms a held captive a world tick")
    random.seed(seed)
    strand_kind()
    H, hive = v2_world(kinds=("frame", "loom", "cradle", "memory", "organ"))
    H.s.player.pos = [hive["x"] + 1.0, hive["y"], hive["z"] + 1.0]
    rings = [HS.device(H, hive, KIND, deck=1, slots=4) for _ in range(2)]
    women = []
    for i, dv in enumerate(rings + [d for d in hive["devices"].values() if d["kind"] in ("frame", "loom")][:8]):
        for slot in range(len(dv["occ"])):
            if len(women) >= 16:
                break
            n = HS.woman(H, "cost%d" % len(women), seed=900 + len(women))
            HS.hold_in(H, hive, dv, n, slot=slot)
            n.pos = [dv["a"][0] + 0.5 + slot, dv["a"][1], dv["a"][2] + 0.5]
            women.append((n, dv))
    for n, dv in women:
        n.percepts = [{"kind": "person", "id": o.id, "dist": 1.5, "held": "x", "taken": "h1", "name": "x"}
                      for o, dd in women if dd is dv and o is not n][:3]
        SOC.learn(H, hive, n.id, "help", s=0.8)
    AMB.update(H, hive, H.now())
    k_of = {dv["id"]: D.KINDS.get(dv["kind"]) for _, dv in women}
    t_mind = 0.0
    ticks = 600
    for i in range(ticks):
        H.s.clock.t += 0.05
        H.s.tick_n += 1
        for j, (n, dv) in enumerate(women):
            ah = n.d["ahold"]
            rt = H.devices._rt(n, H.now())
            t0 = time.thread_time()                           # (what it costs, not how busy the machine is)
            if (i + j) % 2 == 0:
                CM.step(H, n, ah, rt, 0.1)
                CM.face(H, n, ah, rt)
            if (i + j) % 20 == 0:
                CM.tick(H, n, hive, dv, k_of[dv["id"]], ah, rt, 1.0, H.now(), [])
            t_mind += time.thread_time() - t0
        if i % 20 == 0:
            AMB.update(H, hive, H.now())
            SOC.bg(H, hive, 1.0, H.now())
    ms = t_mind / len(women) / ticks * 1000.0
    print("     the captive mind v2: %.4f ms a held captive a world tick (%d held, %d ticks)" % (ms, len(women), ticks))
    check(ms <= 0.05, "a held mind costs %.4f ms a world tick (<= 0.05)" % ms)


# ====================================================================== M7 - the word scans
SEXUAL = re.compile(r"\b(sex|sexes|sexual\w*|sexy|naked|nude|nudity|undress\w*|unclothed|breasts?|bosom|nipples?|groin|crotch|"
                    r"genitals?|buttocks?|thighs?|erotic\w*|arous\w*|lust\w*|seduc\w*|flirt\w*|kiss\w*|caress\w*|fondl\w*|"
                    r"grop\w*|molest\w*|rape\w*|orgasm\w*|whore|slut|harlot|brothel|lingerie|intimate\w*|virgin\w*|lovers?|"
                    r"sensual\w*|bedroom|womb|caul|pregnan\w*|fertil\w*|breed\w*|lactat\w*|ova|eggs?|larva\w*)\b", re.I)
GIRLS = re.compile(r"\b(girls?|lass(es)?|maidens?)\b", re.I)
STRIP = re.compile(r"\bstrip\w*", re.I)
BIRTH = re.compile(r"child\s*birth|gave birth|giving birth|birthing|midwi|\bwith child\b|childbed", re.I)
WET = re.compile(r"\b(wet|damp|soaked|dripping|clinging|sheen)\b", re.I)
# a parent-child generation among the held (decisions.md: adults only; nothing refers to birth or offspring) - the held
# women's new social and ambient words name kin as sisters, cousins, kin (verdict finding 9: "Mothers and daughters")
GENERATION = re.compile(r"\b(daughters?|sons?|child(ren)?|bab(y|ies)|infants?|offspring|mothers?)\b", re.I)


def sec_words():
    print("-- M7: the word scans over every new line, thought, rumour key, ambient word and memory")
    new = [k for k in CL.LINES if k.startswith(("amb.", "soc.", "plan.", "strand.", "sight."))]
    said = [t for t in TEXTS if t]
    bad = [t for t in said if CMT.FORBIDDEN.search(t) or STRIP.search(t) or BIRTH.search(t)]
    check(not bad, "nothing sexual, no strip, no childbirth in %d things said, thought, remembered or told in these runs (%s)"
          % (len(said), bad[:3]))
    texts = []
    for k in new:
        for p in CL.LINES[k]:
            texts += list(p)
    for k, lst in CL.THOUGHTS.items():
        if k.startswith(("amb.", "soc.", "plan.", "phrase.", "tap.")):
            texts += lst
    texts += [CM.P_DEVICE.get("strand", "")] + list(CM.WORDS.values()) + list(CM.PAINS.values())
    texts += ["%s.%s" % ("soc", k) for k in SOC.RUMOURS]
    texts += [w[7][0] for w in AMB.WORDS if w[7]] + [f[2] for w in AMB.WORDS for f in w[4]]
    texts += [CM._heard.__doc__ or "", CM._ambient.__doc__ or ""]
    for scan, name in ((SEXUAL, "sexual or reproductive"), (GIRLS, "girls"), (STRIP, "strip"), (BIRTH, "childbirth"),
                       (WET, "wet"), (GENERATION, "parent-child generation")):
        bad = [t for t in texts if t and scan.search(t)]
        check(not bad, "no %s word in the %d new strings (%s)" % (name, len(texts), bad[:3]))
    lines = [p for k in new for p in CL.LINES[k]]
    long_ = [x for p in lines for x in p if len(x) > CL.LONGEST]
    check(not long_ and all(len(CL.LINES[k]) >= 4 for k in new), "every new line key has four pairs or more, each at most %d "
          "characters (%d keys)" % (CL.LONGEST, len(new)))
    th = [k for k in CL.THOUGHTS if k.startswith(("amb.", "soc.", "plan.", "phrase.", "tap."))]
    check(all(len(CL.THOUGHTS[k]) >= 3 for k in th), "every new thought key has three thoughts or more (%d keys)" % len(th))
    # the one she calls out for ({kin} in her lines) is never a child of hers (decisions.md, Dec 19)
    H = fresh_cm_world(99)
    n = CMT.person(H, "ka", random.Random(99))
    for oid, first in (("kc", "Pell"), ("km", "Oda"), ("ks", "Wren"), ("kh", "Tam"), ("kf", "Bree")):
        H.s.npcs.index[oid] = {"id": oid, "first": first, "alive": True}
    n.mind.rel.clear()
    n.mind.rel["kc"] = {"like": 0.95, "kin": "child"}
    n.mind.rel["kf"] = {"like": 0.6, "kin": None}
    got = []
    for fam in ({"children": ["kc"]}, {"children": ["kc"], "siblings": ["ks"]}, {"children": ["kc"], "mother": "km", "siblings": ["ks"]},
                {"children": ["kc"], "spouse": "kh", "mother": "km"}):
        n.d["family"] = fam
        got.append(CM._kin(H, n)[1])
    n.mind.rel.pop("kf")
    n.d["family"] = {"children": ["kc"]}
    got.append(CM._kin(H, n)[1])
    check(got == ["Bree", "Wren", "Oda", "Tam", None], "she calls out for her husband, her mother, her sister, a friend - never for a "
          "child of hers (%s)" % got)


# ====================================================================== W - a world with hives
def sec_world(seed):
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    print("-- W: a world with hives: the minds with the v2 context, ambient and social, in a real world")
    data = tempfile.mkdtemp(prefix="hollow_m2_")
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "Hollow", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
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
                if len(self.out) < 4000:
                    try:
                        self.out.append(json.loads(t))
                    except ValueError:
                        pass
        conn = app.connect(WS())
        s._handle(conn, {"t": "join"})
        H = s.hollow
        for i in range(600):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and i > 50:
                break
        if not check(H.hives, "the world grew hives (%d)" % len(H.hives)):
            return
        hive = max(H.hives.values(), key=lambda h: H.devices.held_count(h))
        p = s.player
        p.pos = [hive["x"] + 0.5, hive["y"] - 14.0, hive["z"] + 0.5]
        w = s.world
        cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                w.request(cx + dx, cz + dz)
        for dx in range(-5, 6):
            for dz in range(-5, 6):
                w.wait_chunk(cx + dx, cz + dz, 60)
        e0 = dict(errors.counts())
        # (the v2 beat's step 8 - ambient.update, social.bg - as beat2.run calls it each near beat; the manager calls
        #  beat2.run once WP-30 dispatches its beat on the generator: until then the test calls the step itself)
        wired = hasattr(type(H), "_hive_beat_v1")
        print("     the v2 beat %s" % ("is wired into the manager" if wired else "is not wired into the manager yet (WP-30): "
                                       "its step 8 is called here each second"))
        for i in range(600):
            s._tick(0.05)
            if not wired and i % 20 == 0:
                for hv in H.hives.values():
                    if hv.get("gen") == 2:
                        AMB.update(H, hv, H.now())
                        SOC.bg(H, hv, 1.0, H.now())
        mgr = s.npcs
        held = [n for n in mgr.active.values() if n.d.get("ahold")]
        check(len(held) >= 4, "women held in its devices are in the world (%d)" % len(held))
        socs = [mgr.index.get(n.id, {}).get("soc") for n in held]
        check(all(isinstance(x, dict) for x in socs), "each of them has her social record (ties, what she knows)")
        bounded = all(len(x.get("ties", {})) <= SOC.TIES_MAX and len(x.get("know", {})) <= SOC.KNOW_MAX for x in socs if x)
        sh = SOC.ensure(hive)
        check(bounded and len(sh["rum"]) <= SOC.RUM_MAX and len(sh["plans"]) <= SOC.PLANS_MAX,
              "bounded: ties, knowing, rumours (%d), plans (%d)" % (len(sh["rum"]), len(sh["plans"])))
        # (a factory hive with its economy keeps three deck records; one founded before economy.init_eco runs at its
        #  founding - WP-30 - is read from its single deck, as a v1 hive is)
        eco_on = isinstance(hive.get("eco"), dict)
        rec = AMB.record(H, hive, None, now=H.now())
        check(isinstance(rec, dict) and rec.get("band") in KS.BANDS, "the minds hear the hive's ambient record (%s: band %s)"
              % ("three decks" if eco_on else "its single deck", rec.get("band")))
        modes = {n.ahold_rt.get("cm") for n in held if getattr(n, "ahold_rt", None)}
        check(len(modes) >= 2, "their minds run (%s)" % sorted(m for m in modes if m))
        e1 = errors.counts()
        new = {k: v for k, v in e1.items() if v > e0.get(k, 0)}
        check(not new, "no new errors (%s)" % new)
        for n in held:
            TEXTS.extend(t for _, t in n.mind.thoughts)
            TEXTS.extend(m.get("text", "") for m in n.mind.memories)
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            pass
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)


# ====================================================================== G - the shared ground (WP KITW)
class patched:
    """Table entries changed for the length of a check: patched((table, key, value), ...)."""
    def __init__(self, *rows):
        self.rows = rows

    def __enter__(self):
        self.old = [(t, k, t.get(k)) for t, k, _ in self.rows]
        for t, k, v in self.rows:
            t[k] = v

    def __exit__(self, *a):
        for t, k, v in reversed(self.old):
            if v is None:
                t.pop(k, None)
            else:
                t[k] = v


def texts_of(n, tag="hollow"):
    return [m["text"] for m in n.mind.memories if tag in (m.get("tags") or ())]


def sec_out_cold(seed):
    print("-- G1: unconscious she wills nothing; what reached her under it is one dim memory")
    H = fresh_cm_world(seed)
    late, bad = [], []
    for kd, flag in ((KIND, "falter"),) + tuple((k, f) for k in ("loom", "memory", "organ", "echo") for f in CM.WILL_OF.get(k, {})):
        n, dev, k = held(H, "oc-%s-%s" % (kd, flag), kd, 9700)
        tick_n(H, n, dev, k, 2)
        ah = n.d["ahold"]
        ah[flag] = 0.69
        n.body.unconscious = True
        CM.face(H, n, ah, n.ahold_rt)                       # (every update of hers ends with her face)
        if KS.will(ah, flag, 0.5) != 0.0:
            late.append((kd, flag, ah[flag]))
        ah[flag] = 0.69
        CM.tick(H, n, H.hives["h1"], dev, k, ah, n.ahold_rt, 1.0, H.now(), [])
        if KS.will(ah, flag, 0.5) != 0.0:
            bad.append((kd, flag, ah[flag]))
    check(not late and not bad, "every will flag is 0 as soon as she is unconscious, for every kind's reader (%s %s)" % (late, bad))
    n, dev, k = held(H, "oc-dim", KIND, 9701)
    tick_n(H, n, dev, k, 3)
    hope0 = n.hollow_cm["hope"]
    n.body.unconscious = True
    th0 = len(n.mind.thoughts)
    for i in range(3):
        n.d["ahold"]["phrase_ev"] = "help"
        n.d["ahold"]["tap_ev"] = "together"
        tick_n(H, n, dev, k, 5, events={1: ["bell"], 3: ["lancet"]})
    during = (len(texts_of(n, "dim")), n.hollow_cm["hope"] - hope0, len(n.mind.thoughts) - th0)
    n.body.unconscious = False
    tick_n(H, n, dev, k, 5)
    dim = [m for m in n.mind.memories if "dim" in (m.get("tags") or ())]
    check(during == (0, 0.0, 0) and len(dim) == 1 and dim[0]["text"].startswith("Somebody spoke") and dim[0]["imp"] <= 0.4
          and MIND["events"]["bell"][4][0] not in texts_of(n) and "dim" not in n.d["ahold"],
          "what was said and done while she was out moves nothing then and is one dim memory when she wakes (%s, %s)"
          % (during, [m["text"] for m in dim]))
    n.body.unconscious = True
    tick_n(H, n, dev, k, 2)
    n.body.unconscious = False
    tick_n(H, n, dev, k, 3)
    check(len(texts_of(n, "dim")) == 1 and dim[0].get("n", 1) == 1, "nothing reached her the second time: no memory of it")
    own = (None, 0.0, None, [], ("The ring went on without me and I went under", -0.4, 0.6))
    shared = CM.EVENTS["faint"][4][0].split("%")[0]
    with patched((CM.KEVENTS, (KIND, "faint"), own)):
        n, dev, k = held(H, "oc-own", KIND, 9702)
        tick_n(H, n, dev, k, 2)
        n.body.unconscious = True
        tick_n(H, n, dev, k, 2, events={0: ["faint"]})
        got = texts_of(n)
    check(own[4][0] in got and not (shared and any(t.startswith(shared) for t in got)),
          "a kind's own faint row is her memory of fainting (%s)" % got[-1:])


def sec_event_words(seed):
    print("-- G2, G3, G5: an event does what its row says; its own thoughts are thought; a % in a memory")
    H = fresh_cm_world(seed)
    plain = ("watch", 4.0, None, [], None)
    moved = {}
    for w in ("ordinary", "gem", "pulse", "wake", "band", "taken_home", "taken_face"):
        with patched((CM.KEVENTS, (KIND, w), plain)):
            n, dev, k = held(H, "ew", KIND, 9710)
            ah = n.d["ahold"]
            random.seed(seed)
            tick_n(H, n, dev, k, 3)
            ah["resist"] = 0.8
            n.hollow_cm["hope"] = 0.5
            c = CM._context(H, n, H.hives["h1"], dev, k, KIND, ah, n.ahold_rt, n.hollow_cm, H.now())
            CM._event(H, n, KIND, ah, n.ahold_rt, n.hollow_cm, c, w, H.now())
            moved[w] = (round(n.hollow_cm["hope"], 4), ah["resist"], n.hollow_cm.get("gems", 0))
    check(len(set(moved.values())) == 1, "a kind's own gem, pulse, wake, band, taken_* do what its row says and no more (%s)" % moved)
    n, dev, k = held(H, "ew-gem", "frame", 9711)
    tick_n(H, n, dev, k, 3)
    n.hollow_cm["hope"] = 0.5
    c = CM._context(H, n, H.hives["h1"], dev, k, "frame", n.d["ahold"], n.ahold_rt, n.hollow_cm, H.now())
    CM._event(H, n, "frame", n.d["ahold"], n.ahold_rt, n.hollow_cm, c, "gem", H.now())
    check(n.hollow_cm["hope"] < 0.5 and n.hollow_cm["gems"] == 1, "the frame's gem still costs her hope (%.3f)" % n.hollow_cm["hope"])
    # the thoughts written for an event's word
    bell, words = ["The bell again, behind me. %s." % x for x in ("One", "Two", "Three", "Four", "Five")], ["A voice. An honest voice."]
    with patched((CL.THOUGHTS, "strand.bell", bell), (CL.THOUGHTS, "strand.phrase", words)):
        n, dev, k = held(H, "ew-th", KIND, 9712)
        tick_n(H, n, dev, k, 3)
        tick_n(H, n, dev, k, 1, events={0: ["bell"]})
        first = [t for _, t in n.mind.thoughts][-1:]
        at = len(n.mind.thoughts)
        for _ in range(6):
            CM._event_thought(H, n, KIND, ("strand.bell", "frame.bell"), n.hollow_cm, H.now(), {})
        again = len(n.mind.thoughts) - at
        heard = 0
        for i in range(24):
            tick_n(H, n, dev, k, 12)
            n.d["ahold"]["phrase_ev"] = "hold"
            tick_n(H, n, dev, k, 1)
            heard += words[0] in [t for _, t in n.mind.thoughts][-2:]
    check(first and first[0] in bell and again == 0 and 4 <= heard <= 20,
          "the thought written for an event's word is thought with it, no faster than its lines, and the player's words are "
          "thought in the kind's own words about half the time (%s; %d; %d of 24)" % (first, again, heard))
    with patched((CM.KEVENTS, (KIND, "bell"), ("panic", 3.0, None, [], ("It fell by 5 % of itself in %(noun)s", -0.4, 0.5)))):
        n, dev, k = held(H, "ew-pc", KIND, 9713)
        tick_n(H, n, dev, k, 3)
        tick_n(H, n, dev, k, 1, events={0: ["bell"]})
        check("It fell by 5 % of itself in " + CM._noun(KIND) in texts_of(n) and n.ahold_rt["cm"] == "panic",
              "a bare %% in a memory that got past the validator costs her nothing (%s)" % texts_of(n)[-1:])


def sec_bad_module():
    print("-- G4: one kind's faulty text module or mind costs that kind its words, and nobody else theirs")
    d = tempfile.mkdtemp(prefix="kitw_kl_")
    code = """
import sys, types
sys.dont_write_bytecode = True
sys.path[:0] = [%r]
import importlib, sentient.hollow.klines as K, sentient.hollow.kindspec as KS
K.__path__.insert(0, %r)
K.KINDS = tuple(K.KINDS) + ("badslip", "goodkin", "badlong")
bad = dict(KS.SPECS["frame"], mind=dict(KS.SPECS["frame"]["mind"], branch=None, events=7))
KS.SPECS["badmind"] = dict(bad, key="badmind")
from sentient.hollow import captive_mind as CM
from sentient.hollow import alien_lines
CL = CM._cl()
print(bool(CL) and "goodkin.enter" in CL.LINES, bool(CL) and "badlong.enter" in CL.LINES,
      bool(CL) and CM._line(None, "frame.struggle", None) in {t for p in CL.LINES["frame.struggle"] for t in p},
      "goodkin" in CM.P_DEVICE, "frame" in CM.KIND_MODES)
for load in (CL.load_klines, CM.load_klines):
    try:
        load(kinds=("badslip",))
        print("accepted")
    except Exception:
        print("refused")
""" % (ROOT, d)
    with open(os.path.join(d, "badslip.py"), "w") as f:
        f.write("LINES = {{\n")
    with open(os.path.join(d, "badlong.py"), "w") as f:
        f.write('LINES = {"badlong.enter": [("%s", "b")]}\n' % ("x" * 130))
    with open(os.path.join(d, "goodkin.py"), "w") as f:
        f.write('LINES = {"goodkin.enter": [("A chair.", "A damned chair.")] * 4}\nPERSONA = "You sit in a chair."\n')
    try:
        p = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=120)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    out = p.stdout.split("\n")
    check(out[0] == "True False True True True", "two faulty text modules, a good one between them: everybody else speaks (%s%s)"
          % (out[0], p.stderr[-300:] if p.returncode else ""))
    said = [x for x in p.stderr.split("\n") if "goes without its own" in x]
    check(len(said) == 3 and all(any("'%s'" % k in x for x in said) for k in ("badslip", "badlong", "badmind")),
          "each faulty kind is named once in the log, with the reason (%s)" % [x[:90] for x in said])
    check(out[1:3] == ["refused", "refused"], "asked for by itself, as the suites do, it is still an error (%s)" % out[1:3])


def sec_memory(seed):
    print("-- G6, G7: once is once; the same thing again joins its memory; her own life is never pushed out")
    H = fresh_cm_world(seed)
    n, dev, k = held(H, "mm", KIND, 9720)
    ah = n.d["ahold"]
    table = ["ev:%s" % e for e in range(30)] + ["sight:%d" % i for i in range(14)] + ["hive"]
    ah["fl"] = []
    first = all(CM._flag(ah, x) for x in table)
    for i in range(80):
        CM._flag(ah, "kin%d" % i)
    check(first and not any(CM._flag(ah, x) for x in table) and len(ah["fl"]) <= len(table) + 24,
          "a once-a-hold memory's flag stays for the hold, however many others come (%d kept)" % len(ah["fl"]))
    life = [n.mind.remember(H.now() - 5000 + i, "life", "A day at home, number %d" % i, None, "home", 0.5, 0.9) for i in range(20)]
    say = "I dreamed of it again"
    for i in range(60):
        H.s.clock.t += 200.0
        CM.remember(H, n, say, -0.3, 0.3, tags=["dream"], kind="dream")
        CM.remember(H, n, "It did the thing it does, number %d" % i, -0.3, 0.3)
    ms = n.mind.memories
    same = [m for m in ms if m["text"] == say]
    check(len(same) == 1 and same[0]["n"] >= 2 and same[0]["rt"] >= H.now() - 0.2,
          "the same dream sixty times is one memory with its count and its last time (%d; n %s)" % (len(same), same and same[0].get("n")))
    hive_ms = [m for m in ms if "hollow" in (m.get("tags") or ())]
    check(len(hive_ms) <= 40 and all(any(m is x for x in ms) for m in life if m), "one captivity leaves her at most forty, "
          "and every day of her life is still there (%d)" % len(hive_ms))
    # a full memory: hers mean something to her, so a machine's gives way
    for i in range(300):
        n.mind.remember(H.now(), "life", "Something that matters to me, number %d" % i, None, "home", 0.8, 1.0)
        if len(ms) >= n.mind.mem.CAP:
            break
    keep = [m["id"] for m in ms if "hollow" not in (m.get("tags") or ())]
    for i in range(40):
        CM.remember(H, n, "Another thing it does, number %d" % i, -0.9, 0.9)
    ids = {m["id"] for m in ms}
    check(all(i in ids for i in keep) and len(ms) <= n.mind.mem.CAP + 1 and set(n.mind.mem.by_id) == ids,
          "with her memory full the hive's memories make room for each other, never hers (%d of %d kept)"
          % (sum(i in ids for i in keep), len(keep)))
    n, dev, k = held(H, "mm1", KIND, 9722)
    for i in range(300):
        n.mind.remember(H.now(), "life", "A thing of mine, number %d" % i, None, "home", 0.8, 1.0)
        if len(n.mind.memories) >= n.mind.mem.CAP:
            break
    keep = [m["id"] for m in n.mind.memories if "hollow" not in (m.get("tags") or ())]
    for i in range(20):
        CM.remember(H, n, "Another thing it does, number %d" % i, -0.9, 0.9)
    ids = {m["id"] for m in n.mind.memories}
    check(all(i in ids for i in keep) and "Another thing it does, number 19" in texts_of(n),
          "nor when she had hardly a memory of them yet (%d of %d kept)" % (sum(i in ids for i in keep), len(keep)))
    # ... and a small thing never takes the place of a great one: at a full memory, and at the forty of one captivity
    got = {}
    for where in ("full", "forty"):
        n, dev, k = held(H, "mg-" + where, KIND, 9723)
        ms = n.mind.memories
        great = "They read my town out of my head"
        CM.remember(H, n, great, -0.9, 0.95)
        for i in range(300):
            if where == "full" and len(ms) >= n.mind.mem.CAP or where == "forty" and len(texts_of(n)) >= CM.HELD_MEM:
                break
            if where == "full":
                n.mind.remember(H.now(), "life", "A day of mine, number %d" % i, None, "home", 0.8, 1.0)
            else:
                CM.remember(H, n, "A great thing it did, number %d" % i, -0.9, 0.9)
        before = texts_of(n)
        for i in range(10):
            H.s.clock.t += 60.0
            CM.remember(H, n, "A small thing it did, number %d" % i, -0.2, 0.3)
        small = texts_of(n) == before and len(ms) == len(n.mind.mem.by_id)
        CM.remember(H, n, "The greatest thing of all", -1.0, 1.0)
        now_ = texts_of(n)
        got[where] = (great in now_, small, "The greatest thing of all" in now_ and len(now_) == len(before))
    check(got == {"full": (True, True, True), "forty": (True, True, True)}, "ten small things push out nothing that weighs more; "
          "a greater one takes the least one's place (%s)" % got)
    # ... nor a small thing that keeps happening: its strength grows to 2, its weight stays what it means to her
    got = {}
    for free, imp in ((1, 0.95), (0, 0.5)):
        n, dev, k = held(H, "mr%d" % free, KIND, 9724 + free)
        ms, great, small = n.mind.memories, "They read my town out of my head", "I dreamed of the ring again"
        entry = [m for m in ms if "hollow" in (m.get("tags") or ())]
        for i in range(300):
            if len(ms) >= n.mind.mem.CAP - free:
                break
            n.mind.remember(H.now(), "life", "A day of mine, number %d" % i, None, "home", 0.8, 1.0)
        if not free:                                          # (the dream takes the place of all she had of them)
            for m in entry:
                CM._drop_memory(n.mind.mem, m)
            entry = []
        for i in range(8):
            H.s.clock.t += 600.0
            CM.remember(H, n, small, -0.3, 0.3, tags=["dream"], kind="dream")
        strong = [m["n"] for m in ms if m["text"] == small and n.mind.mem.strength(m, H.now()) > 1.5]
        CM.remember(H, n, great, -0.9, imp)
        now_ = texts_of(n)
        got["one place free" if free else "none"] = (strong, great in now_, small in now_, all(m["text"] in now_ for m in entry))
    check(got == {"one place free": ([8], True, False, True), "none": ([8], True, False, True)},
          "nor does a small thing that keeps happening: eight dreams give way to a greater memory, and what they did stays (%s)" % got)
    # what a device writes by itself
    n, dev, k = held(H, "mm2", KIND, 9721)
    for i in range(30):
        n.mind.remember(H.now(), "dream", "I dreamed of it: the ring", None, "h1", -0.3, 0.3, tags=["dream", "hollow"])
        n.mind.remember(H.now(), "life", "Another thought, number %d" % i, None, "h1", 0.1, 0.3)
        H.s.clock.t += 60.0
    before = texts_of(n).count("I dreamed of it: the ring")
    CM.on_release(H, n, n.d["ahold"], "loose", None)
    after = [m for m in n.mind.memories if m["text"] == "I dreamed of it: the ring"]
    check(before > 10 and len(after) == 1 and after[0]["n"] >= before, "copies a device wrote by itself are folded into one (%d -> %d, n %s)"
          % (before, len(after), after and after[0]["n"]))


def sec_flinch(seed):
    print("-- G8, G9, G11: the flinch by what a mode is; talk by what the framework did; a promise once a conversation")
    H = fresh_cm_world(seed)
    got = {}
    spec = {"press": (0.05, 0.1, 1.0, None, None, None), "wrench": (0.7, 0.1, 1.0, None, None, None),
            "start": (0.5, 0.4, 1.0, None, None, None)}
    rows = [(CM.KSPEC, (KIND, m), ("endure",) + v) for m, v in spec.items()]
    for name, modes, cls in (("classes", ("press", "wrench", "start"), {"wrench": "resisting", "start": "urgent"}),
                             ("signs", ("press", "wrench"), {}), ("none", ("press",), {})):
        with patched((CM.KIND_MODES, KIND, modes), *(rows + [(CM.KCLASS, (KIND, m), cls.get(m, "quiet")) for m in modes])):
            got[name] = (CM._flinch(KIND, False), CM._flinch(KIND, True))
    check(got == {"classes": ("wrench", "start"), "signs": ("wrench", "wrench"), "none": (None, None)},
          "a unit's touch: a brave woman's resisting mode, a frightened one's urgent one, whatever their names (%s)" % got)
    check(CM._flinch("frame", True) == ("panic" if "panic" in CM.KIND_MODES["frame"] else "struggle")
          and CM._flinch("frame", False) == "struggle", "the v1 kinds flinch as before")
    with patched((CM.KIND_MODES, KIND, MIND["modes"] + ("talk",))):
        n, dev, k = held(H, "tk", KIND, 9730)
        tick_n(H, n, dev, k, 3)
        rt = n.ahold_rt
        rt.pop("force", None)
        rt["cm"], rt["re"] = "talk", H.now() + 30.0
        tick_n(H, n, dev, k, 5)
        check(rt["cm"] == "talk", "a mode of a kind's own called talk is held as long as any other (%s)" % rt["cm"])
    ctx = type("Ctx", (), {"s": H.s, "now": lambda self: H.now()})()
    n, dev, k = held(H, "pr", KIND, 9731)
    tick_n(H, n, dev, k, 2)
    gains = []
    for wait in (0.0, 5.0, 5.0, 200.0, 5.0, 200.0):
        H.s.clock.t += wait
        n.hollow_cm["hope"] = 0.3
        CM._reply(random.Random(1), n, "I will help you", ctx, None)
        gains.append(round(n.hollow_cm["hope"] - 0.3, 3))
    check(gains == [0.2, 0.0, 0.0, 0.1, 0.0, 0.05], "a promise of help lifts her once a conversation, and less each time (%s)" % gains)
    n, dev, k = held(H, "pr2", KIND, 9732)
    tick_n(H, n, dev, k, 2)
    gains = []
    for wait, said in ((0.0, "What is your name?"), (30.0, "I will help you"), (30.0, "What is your name?"), (30.0, "How are you?"),
                       (30.0, "I will help you"), (59.0, "What is your name?"), (61.0, "I will help you")):
        H.s.clock.t += wait
        n.hollow_cm["hope"] = 0.3
        CM._reply(random.Random(1), n, said, ctx, None)
        gains.append(round(n.hollow_cm["hope"] - 0.3, 3))
    check(gains == [0.0, 0.2, 0.0, 0.0, 0.0, 0.0, 0.1], "whatever is said carries the conversation on: only a minute of silence "
          "makes a promise count again (%s)" % gains)


def sec_neighbours(seed):
    print("-- G10: who is beside whom: the same out of the world as in it")
    H, hive, dev, ids = ring_world(4, seed)
    x, y, z = dev["a"]

    def machine(did, at, hall="ha", deck=1, n=4, step=2.0):
        return dict(dev, id=did, a=[at, y, z], hall=hall, room=hall, deck=deck, slots=n, occ=[None] * n,
                    body=[[at + step * i, y, z, 0.0] for i in range(n)])
    out = {}
    row = KS.SPECS[KIND]
    was = row["social"]
    try:
        for adj, ch, rng in (("row", None, 2.6), ("tier", "knock", 2.6), ("string", "trunk", 0.0), (None, "whisper", 2.6)):
            row["social"] = {"adjacent": adj, "range": rng, "channel": ch}
            hv = dict(hive, id="hx-%s-%s" % (adj, ch), devices={"a": machine("a", x), "b": machine("b", x + 8.0),
                                                                "c": machine("c", x + 16.0, hall="hb")})
            near, taps = SOC._pairs(hv)
            out[ch or adj] = (len(near), len(taps), any(p[0][0] != p[1][0] for p in near), any(p[0][0] != p[1][0] for p in taps))
    finally:
        row["social"] = was
    check(out["row"] == (10, 0, True, False), "a row: each woman and the next, within one machine and across to the next one, and "
          "nobody in another hall (%s)" % (out["row"],))
    check(out["knock"] == (10, 9, True, False), "a tier: whispers to the next, knocks along her own tier only (%s)" % (out["knock"],))
    check(out["trunk"] == (0, 66, False, True) and out["whisper"][:2] == (0, 0), "the trunk is taps only, between all the "
          "hive's places of the kind; no adjacency is nobody (%s, %s)" % (out["trunk"], out["whisper"]))
    # taps on the trunk tell, and tie nobody; the same with the women in the world as out of it
    got = {}
    for where in ("out", "in"):
        H, hive, dev, ids = ring_world(2, seed)
        far = dict(dev, id=dev["id"] + "x", a=[x + 40.0, y, z], hall="hb", room="hb", body=[[x + 40.0, y, z, 0.0]] * 4, occ=[None] * 4)
        hive["devices"][far["id"]] = far
        far["occ"][0], dev["occ"][1] = ids[1], None
        a, b = ids
        rec = H.s.npcs.load_record(b)
        rec["ahold"].update(dev=far["id"], slot=0)
        H.s.npcs._write(rec)
        if where == "in":
            for i in ids:
                H.s.npcs.active[i] = HS.npc_of(H, i)
        SOC._GROUPS.clear()
        KS.SPECS[KIND]["social"] = {"adjacent": "string", "range": 0.0, "channel": "trunk"}
        try:
            random.seed(seed)
            SOC.learn(H, hive, a, "door", s=0.9, now=H.now())
            for i in range(48):
                H.s.clock.t += GH
                SOC.learn(H, hive, a, "door", s=0.9, now=H.now())
                SOC.bg(H, hive, GH, H.now())
        finally:
            KS.SPECS[KIND]["social"] = was
        got[where] = (SOC.knows(H, b, "door", 0, hive) > 0, round(SOC.soc_of(H, a)["ties"].get(b, 0.0), 3))
    check(got == {"out": (True, 0.0), "in": (True, 0.0)}, "a rumour passes along the trunk and ties no strangers, whether the women "
          "are in the world or not (%s)" % got)


def main_kinds(kinds, t0):
    """--kind <key>[,<key>]: M1, M2 and M4 for these kinds alone (M3, their will flags, is test_hollow_kind.py's U-W)."""
    no = [k for k in kinds if not (KS.SPECS.get(k) or {}).get("mind")]
    check(not no, "--kind: each has a MindSpec row on this tree (without one: %s)" % (no or "none"))
    kinds = [k for k in kinds if k not in no]
    own = [k for k in kinds if k in CM.MINDS]
    for k in own:
        bad = row_against_tables(k)
        check(not bad, "M4 %s: its row is what the tables hold, a line, words, pains and a persona for all of it (%s)" % (k, bad or "all"))
        TEXTS.extend(v for key, lst in CL.LINES.items() if key.startswith((k + ".", "sight." + k)) for p in lst for v in p)
    if kinds:
        CMT.ONLY[:] = kinds
        CMT.sec_modes(CMT.FakeH(), random.Random(0))                    # M1
        FAILS.extend(CMT.FAILS)
    if own:
        sec_live_events(own)
        sec_words()
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


def sec_forget(seed):
    print("-- G14: a dropped hive's tables are let go, one hive's or the whole world's")
    H = fresh_cm_world(seed)
    dev = {"id": "a", "kind": KIND, "a": [0.0, 0.0, 0.0], "hall": "ha", "room": "ha", "deck": 1, "slots": 4, "occ": [None] * 4,
           "body": [[2.0 * i, 0.0, 0.0, 0.0] for i in range(4)], "on": True, "st": {}}
    hives = [{"id": "fg%d" % i, "devices": {"a": dict(dev)}, "power": 1.0, "alarm": 0.0} for i in range(3)]
    tables = (SOC._GROUPS, AMB._DECKS, AMB._V1)

    def ask():
        return [(SOC._pairs(h), AMB._by_deck(h)[1:3], AMB.record(H, h, now=H.now()).get("band")) for h in hives]

    def kept():
        return [sorted(k for k in t if str(k).startswith("fg")) for t in tables]
    SOC.forget()
    AMB.forget()
    first = ask()
    full = kept()
    for m in (SOC, AMB):
        m.forget("fg1")
        m.forget("fg1")
        m.forget("never seen")
    one = kept()
    again = ask() == first and kept() == full
    for m in (SOC, AMB):
        m.forget()
        m.forget()
    check(full == [["fg0", "fg1", "fg2"]] * 3 and one == [["fg0", "fg2"]] * 3 and again and not any(tables),
          "forget(hive) lets that hive go and no other, forget() all of them, twice is no error, and what is asked for again is "
          "the same (%s, %s, %s)" % (full, one, again))


def main():
    if "--kind" in sys.argv or any(a.startswith("--kind=") for a in sys.argv):
        i, a = next((i, a) for i, a in enumerate(sys.argv) if a.split("=")[0] == "--kind")
        return main_kinds([k for k in (a.split("=", 1)[1] if "=" in a else "".join(sys.argv[i + 1:i + 2])).split(",") if k], time.time())
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    t0 = time.time()
    random.seed(seed)
    print("seed %d" % seed)
    sec_tables()
    sec_modes(seed)
    sec_events(seed)
    sec_live_events([k for k in CM.MINDS if k != KIND])
    sec_will(seed)
    sec_ambient(seed)
    sec_social(seed)
    sec_out_cold(seed)
    sec_event_words(seed)
    sec_bad_module()
    sec_memory(seed)
    sec_flinch(seed)
    sec_neighbours(seed)
    sec_forget(seed)
    sec_plan_life(seed)
    sec_together(seed)
    sec_doors(seed)
    sec_decks(seed)
    sec_open_pen(seed)
    sec_escape(seed)
    sec_after(seed)
    sec_cost(seed)
    if "--no-world" not in sys.argv and "--unit" not in sys.argv:
        sec_world(seed)
    sec_words()
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
