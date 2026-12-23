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
      (and not in stasis);
  M6  social: ties grow and fade (closed form, one step = many), seeding (kin, townswomen), rumours pass in the world
      (rates within 20% over 2,000 s) and in the background (the q formula), caps hold, a plan forms, ripens, waits for
      its window, triggers the plan's escape and dissolves when a member is moved; contagion (a neighbour's stand raises
      the same mode); F2: social life writes no note, no placement, no device record (but the whisper log);
  M7  the word scans over every new line, thought, rumour key, ambient word and memory, and everything said, thought and
      remembered in these runs;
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

FAILS = []
GH = KS.GAME_HOUR
DAY = KS.GAME_DAY
# the design's numbers (economy_minds.md 7.5, 7.6, Appendix A): the checks hold the code to these, not to its own constants
D_TIE_GROW, D_TIE_FADE, D_TIE_KIN, D_TIE_TOWN = 0.02, 0.01, 0.8, 0.3
D_Q_BG, D_P_WORLD, D_CONTAGION = 0.6, 0.05, 0.4
D_TIES_MAX, D_KNOW_MAX, D_RUM_MAX, D_PLANS_MAX = 12, 8, 32, 8
D_WORD_GAP = 20.0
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
WORDS = {"endure": "enduring the ring", "watch": "watching the ring turn", "slump": "slumped in the ring"}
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
    check(ok, "the klines loader merged the kind's text module: LINES, THOUGHTS, PERSONA (P_DEVICE), WORDS, PAINS")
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
    for i in range(40):
        m, dv, kk = held(H, "tap%d" % i, KIND, 9100 + i)
        m.d["ahold"]["tap_ev"] = "together"
        tick_n(H, m, dv, kk, 1)
        strikes += 1 if SOC.knows(H, m.id, "strike", 0.3, hive) > 0 else 0
    check(8 <= strikes <= 20, "a tap passes on as a strike's sign about %d%% of the time (%d of 40)" % (CM.TAP_STRIKE_P * 100, strikes))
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


def _pen_case(seed, watched, hours=2.0):
    """Two women shut in one pen (tie 0.6), one knowing a door rumour, for `hours` game hours: watched (both in the world,
    their minds' choices each second - captive_mind.candidates, the real path) or not (out of the world; the hive's step
    pulled each second as a mind would).  (the pen-mate knows it, their tie)."""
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
    for sec in range(int(round(hours * GH))):
        H.s.clock.t += 1.0
        if watched:
            for n, o in ((a, b), (b, a)):
                n.percepts = [{"kind": "person", "id": o.id, "dist": 1.0, "taken": "h1", "name": "x"}]
                CM.candidates(brains[n.id], ctx, n, [], lambda *a_, **k_: None, None)
        else:
            SOC.maybe_step(H, hive, H.now())
    return SOC.knows(H, b.id, "door", 0.01, hive) > 0, SOC.tie(H, a.id, b.id)


def sec_pens(seed):
    """(verdict finding 2) A pen's women whisper by the pen's own pass watched or not: the tiers change cost, not
    outcomes (economy_minds.md 9.1) - and their tie grows once, not twice, while their minds run."""
    trials, hours = 150, 2.0
    got = {True: 0, False: 0}
    ties = {True: [], False: []}
    for watched in (True, False):
        for i in range(trials):
            k, w = _pen_case(seed * 1000 + i, watched, hours)
            got[watched] += 1 if k else 0
            ties[watched].append(w)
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
    t_mind, pace = 0.0, HS.Pace(4)                         # (the processor's time, beside a fixed piece of work)
    ticks = 600
    for i in range(ticks):
        H.s.clock.t += 0.05
        H.s.tick_n += 1
        for j, (n, dv) in enumerate(women):
            ah = n.d["ahold"]
            rt = H.devices._rt(n, H.now())
            t0 = time.thread_time()
            if (i + j) % 2 == 0:
                CM.step(H, n, ah, rt, 0.1)
                CM.face(H, n, ah, rt)
            if (i + j) % 20 == 0:
                CM.tick(H, n, hive, dv, k_of[dv["id"]], ah, rt, 1.0, H.now(), [])
            t_mind += time.thread_time() - t0
        if i % 20 == 0:
            pace.tick()
            AMB.update(H, hive, H.now())
            SOC.bg(H, hive, 1.0, H.now())
    ms = t_mind / len(women) / ticks * 1000.0
    print("     the captive mind v2: %.4f ms a held captive a world tick (%d held, %d ticks)" % (ms, len(women), ticks))
    check(ms <= pace.bound(0.05), "a held mind costs %.4f ms a world tick (<= 0.05 on a quiet machine, this one %.2f times as slow)" % (ms, pace.slow()))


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
