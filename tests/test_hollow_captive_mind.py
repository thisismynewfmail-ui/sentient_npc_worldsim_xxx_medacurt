"""The mind of someone the Hollow hold (sentient/hollow/captive_mind.py), checked with real people in stand-in hives,
then in a real one:

  * every device kind's modes can be reached - by her feelings and temperament, by her body, by what the device does -
    and the browser's signs (sg, sa, ey) stay within 0..1; the snapshot's hold.m is always one of docs/hollow.md's;
  * lines come rarely (never two within the spacing), are said aloud through the manager (calls for help shouted),
    and never carry an unfilled {placeholder};
  * the device's events change the mode (a gem, a faint, the stasis failing, the crown's pulse, the wheel...), and
    the will she shows is written into the hold for the device (resist, shield, break, silence);
  * one voice: a device that speaks for her (the Echo Cistern's plate, run with her mind as the framework runs them)
    and her own mind never say two lines in the same breath;
  * hope flares when a human from outside appears, and she calls or pleads to them;
  * on_release starts what she does next - an action the hold's gates allow (none while a crown still grips her);
  * persona_clause and reply in every situation (each device, a tether, the sling, a crown, a ship, loose in the halls,
    a pen open to the rain, afterwards), without the 18+ rule's text, in the social reply's shape;
  * nothing sexual in anything she says, thinks or remembers, nor in what the language model is told;
  * the lasting harm (hollow_scar): it builds while held, fades over days, and brings flashbacks;
  * the v1 kinds as the boundaries left them (audit A1, A2, D4, F-13; decisions.md): the Echo Cistern seats her upright
    with a resonator plate at her jaw (no kneel, no probe, nothing at the throat - in her persona and in the kind's own
    describe - and it touches her head only, a pressure of 0.1 at most), the Sorting Maw empties her pockets
    and bands her wrist (no feelers, nothing burned or marked; its band event and memory), the Memory Loom's filaments
    rest on her hair (no needles) and the names it takes come back within days (gaps_now, bounded); a hive glyph from an
    older save glows while she is theirs and fades within three game days of her release, and an old "scar" reads as
    faded - she is never told of a scar;
  * the Lithic Cocoon since its redraw (audit A3): in her persona, her pains, what she is seen doing, the crack of a
    crystal and the kind's own describe she stands in the open before a back-shell and is held by four bands (hips, shins,
    upper arms), her face and her front free - nothing round her, nothing she is inside; it touches her where the bands
    are and nowhere else; and whatever happens to her there - put there, fainting, moved on, the days, let go - she
    remembers its bands, never being "in the cocoon";
  * a captive loose in a hive or in a pen: the gel refused, then eaten; comfort for the woman beside her; the gate;
  * a smoke world near a hive: 600 ticks, every held captive's mind chooses within them and every one changes modes (in
    the 30 s, or within 90 s more for a mode her mind kept choosing - a crowned walker may walk on), no errors, the cost
    per held person.

    python tests/test_hollow_captive_mind.py [--no-world] [--kind <key>[,<key>]] [seed]
"""
import json
import math
import os
import random
import re
import shutil
import sys
import tempfile
import time
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []
ONLY = []                       # --kind <key>[,<key>]: these kinds' modes and nothing else


def stable(text):
    """A seed from a name that is the same in every run (str hashes are salted per process)."""
    return zlib.crc32(text.encode("utf-8")) & 0xffff


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


# words that never belong in anything a captive says, thinks or remembers (nor in her persona)
FORBIDDEN = re.compile(r"\b(sex|sexual\w*|naked|nude|nudity|undress\w*|breasts?|nipples?|genital\w*|crotch|groin|erotic\w*|"
                       r"arous\w*|lust\w*|seduc\w*|orgasm\w*|fondl\w*|grop\w*|caress\w*|kiss\w*|flirt\w*|lovers?|sensual\w*|"
                       r"intimate\w*|virgin\w*|rape\w*|molest\w*|lingerie|bedroom)\b", re.I)
RULE_TEXT = ("EVERYTHING IS WITHIN LIMITS", "SEXUAL ACTIVITIES", "Mature themes are allowed", "ACT LIKE IT")
DOC_MODES = {"struggle", "panic", "plead", "call", "defiant", "endure", "watch", "talk", "sag", "despair", "doze", "limp", "engaged",
             "dream", "faint", "count", "claustro", "listen", "shield", "drift", "relive", "haze", "calm", "hum", "break", "speak",
             "silence", "work", "resist", "walk", "slump", "terror"}
EMOTIONS = {None, "joy", "sadness", "anger", "fear", "disgust", "surprise", "affection", "embarrassment", "curiosity", "trust",
            "contentment"}


# ====================================================================== stand-ins for the session and the hive
class Clock:
    def __init__(self):
        self.t = 50000.0
        self.scale = 1.0
        self.hour = 14


class Player:
    def __init__(self):
        self.id = "player"
        self.name = "Wren"
        self.pos = [500.0, 64.0, 500.0]


class Mgr:
    """The NPC manager, as much of it as the captive's mind uses (and records what is said)."""

    def __init__(self, s):
        self.s = s
        self.active = {}
        self.brains = {}
        self.index = {}
        self.engaged = {}
        self.said = []
        self.night = False
        self.time_scale = 1.0

    def now(self):
        return self.s.clock.t

    def is_night(self):
        return self.night

    def say(self, n, text):
        self.said.append((self.now(), n.id, text, None))
        n.speech = text

    def shout(self, n, text, kind="shout"):
        self.said.append((self.now(), n.id, text, kind))
        n.speech = text

    def name_of(self, eid):
        if eid == self.s.player.id:
            return self.s.player.name
        o = self.active.get(eid)
        if o is not None:
            return ((o.d.get("hollow") or {}).get("desig")) or o.d.get("first")
        sm = self.index.get(eid)
        return (sm or {}).get("desig") or (sm or {}).get("first") or "someone"

    def town_name(self, n):
        t = self.s.hollow.town(n.d.get("town"))
        return t["name"] if t else "these lands"

    def known_pos(self, n, tid, max_age=20.0):
        return self.entity_pos(tid)

    def entity_pos(self, eid):
        if eid == self.s.player.id:
            return self.s.player.pos
        o = self.active.get(eid)
        return o.pos if o is not None else None

    def weather_here(self, n):
        return dict(self.s.wx)


class Ent:
    def __init__(self, eid, item, pos):
        self.id = eid
        self.item = item
        self.pos = list(pos)


class Ents:
    def __init__(self):
        self.items = {}

    def remove(self, eid):
        return self.items.pop(eid, None)


class Session:
    def __init__(self):
        self.clock = Clock()
        self.player = Player()
        self.npcs = Mgr(self)
        self.entities = Ents()
        self.tick_n = 0
        self.wx = {"raining": False, "temp_c": 16.0, "sheltered": False}
        self.mature_ack = False
        self.hollow = None


class Devices:
    """devices.Devices as the mind sees it: the runtime dict of a hold, and the machine she is in (get: a kind's feel or
    scores hook reads its own state and its other places there)."""

    def __init__(self, H):
        self.H, self.known = H, {}

    def get(self, dev_id):
        dev = self.known.get(dev_id)
        return (self.H.hives["h1"], dev) if dev is not None else (None, None)

    def _rt(self, n, now):
        rt = getattr(n, "ahold_rt", None)
        if rt is None:
            rt = {"acc": 0.0, "t0": now, "first": False, "mode": "enter", "mode_t": now, "next_line": now + random.uniform(2, 6),
                  "sg": 0.0, "sa": 0.0, "ey": 1.0, "look_t": 0.0, "ev": []}
            n.ahold_rt = rt
        return rt


class FakeH:
    def __init__(self):
        self.s = Session()
        self.s.hollow = self
        self.devices = Devices(self)
        self.towns = {"t1": {"id": "t1", "name": "Ashbrook", "x": 300, "z": 300}}
        self.hives = {"h1": {"id": "h1", "name": "the Ribbed Mound", "power": 1.0, "x": 500, "z": 500, "dead": False,
                             "a": {"gate_in": [500, 64, 470], "gate_doors": [[500, 64, 469]]},
                             "pens": [{"id": "h1:pen1", "cells": [[520, 64, 520], [521, 64, 520], [522, 64, 520]], "surface": True,
                                       "occ": []}]}}

    def now(self):
        return self.s.clock.t

    def town(self, tid):
        return self.towns.get(tid)

    def name_of(self, nid):
        return self.s.npcs.name_of(nid)

    def hive_of(self, n):
        d = n if isinstance(n, dict) else n.d
        return self.hives.get((d.get("taken") or {}).get("hive"))

    def inside(self, hive, pos, pad=0.0):
        return math.hypot(pos[0] - hive["x"], pos[2] - hive["z"]) <= 44.0 + pad

    def pen_at(self, hive, pos):
        c = (int(math.floor(pos[0])), int(math.floor(pos[2])))
        for p in hive.get("pens") or ():
            if any((cc[0], cc[2]) == c for cc in p["cells"]):
                return p
        return None


class Brain:
    """Records what the mind starts, refusing what the hold's gates refuse (as Brain.switch does)."""

    def __init__(self, n):
        self.n = n
        self.current = None
        self.started = []

    def switch(self, act, ctx):
        from sentient.hollow import hooks as HK
        if not HK.switch_ok(self.n, act):
            return False
        self.current = act
        self.started.append(act)
        return True


def person(H, nid, rng, town="t1", **tags):
    """A real woman (life/npc.py), brought 'into the world' of the stand-in manager."""
    from sentient.life.npc import make_npc, NPC
    d = make_npc(rng, nid, None, None, sex="f", age=rng.uniform(22, 50), culture="hearth")
    d["town"] = town
    n = NPC(d)
    n.state = "active"
    n.tags.update(tags)
    n.pos = [500.5, 64.0, 500.5]
    H.s.npcs.active[nid] = n
    H.s.npcs.index[nid] = {"id": nid, "first": d["first"], "name": d["name"], "town": town, "alive": True}
    H.s.npcs.brains[nid] = Brain(n)
    return n


def device(kd, st=None):
    return {"id": "h1:%s:1" % kd, "kind": kd, "a": [500, 64, 500], "f": 0, "slots": 1, "occ": [None], "st": dict(st or {}), "on": True}


def put(H, n, kd, days=1.0, by="a1", st=None):
    from sentient.hollow import captive_mind as CM
    from sentient.hollow.devices import KINDS
    now = H.now()
    dev = device(kd, st)
    dev["occ"][0] = n.id
    H.devices.known[dev["id"]] = dev
    n.d["taken"] = {"hive": "h1", "by": by, "t": now - days * 1200.0, "how": "grab", "town": n.d.get("town"), "stage": "held",
                    "items": 0, "known": {}}
    n.d.setdefault("med", {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "memgap": [], "mark": True})
    n.d["ahold"] = {"dev": dev["id"], "kind": kd, "slot": 0, "by": by, "hive": "h1", "t": round(now, 1), "last": round(now, 1),
                    "how": "keeper", "at": list(n.pos), "yaw": 0.0, "m": "enter"}
    n.ahold_rt = None
    n.hollow_cm = None
    k = KINDS.get(kd)
    CM.on_enter(H, n, H.hives["h1"], dev, k, by, "keeper")
    return dev, k


def alien(H, nid="a1", desig="Vel-Kae", caste="keeper"):
    class O:
        pass
    o = O()
    o.id = nid
    o.d = {"species": "hollow", "hollow": {"caste": caste, "desig": desig, "hive": "h1", "form": "true"}, "first": "Marcus"}
    o.pos = [503.0, 64.0, 500.0]
    o.alive = True
    H.s.npcs.active[nid] = o
    H.s.npcs.index[nid] = {"id": nid, "first": "Marcus", "alive": True, "hcaste": caste}
    return o


def percept_alien(nid, dist):
    return {"kind": "person", "id": nid, "dist": dist, "hollow": "keeper", "name": "Vel-Kae"}


def percept_player(dist):
    return {"kind": "person", "id": "player", "dist": dist, "player": True, "name": "Wren"}


def run(H, n, dev, kind, secs, setup=None, events=None, modes=None, signs=None):
    """secs seconds of a held person's life: ten steps and a face a second, one tick (with the second's events)."""
    from sentient.hollow import captive_mind as CM
    ah = n.d["ahold"]
    hive = H.hives["h1"]
    for i in range(int(secs)):
        if setup:
            setup(i)
        for _ in range(10):
            H.s.clock.t += 0.1
            H.s.tick_n += 2
            rt = n.ahold_rt
            CM.step(H, n, ah, rt, 0.1)
            if signs is not None:
                signs.append((rt.get("sg"), rt.get("sa"), rt.get("ey")))
        n.mind.decay(1.0)
        rt = n.ahold_rt
        CM.tick(H, n, hive, dev, kind, ah, rt, 1.0, H.now(), list((events or {}).get(i, ())))
        n.expression = n.mind.expression()
        CM.face(H, n, ah, rt)
        if modes is not None:
            modes.append((rt.get("cm"), rt.get("mode")))


# ====================================================================== the scenarios that call for each mode
def scen(n, H, kd, mode):
    """(setup(i), events) that should bring `mode` about for someone in a `kd` device."""
    e = n.mind.emotions
    b = n.body
    med = n.d["med"]
    st = n.stats
    t = n.tags
    ev = {}

    def calm_body():
        b.sedation = 0.0
        b.energy = 0.9
        b.blood = b.blood_max
        b.temp = 37.0
        b.consciousness = 1.0
        b.unconscious = False
    calm_body()

    def feel(**kw):
        def f(i):
            for k_, v in kw.items():
                e[k_] = v
        return f
    pre = {}
    if mode in ("struggle", "resist", "break", "silence", "shield", "haze", "rage"):
        st.update(courage=0.85, willpower=0.9, self_control=0.3)
        t.update(proud=0.7, aggressive=0.6 if mode == "rage" else 0.3, anxious=0.0, calm=0.0, disciplined=0.0, curious=0.0)
        pre = {"anger": 0.8 if mode == "rage" else 0.6, "fear": 0.1}
    elif mode in ("panic", "claustro", "terror", "wake_panic"):
        st.update(courage=0.1, willpower=0.2, self_control=0.1)
        t.update(anxious=0.9, calm=0.0, disciplined=0.0, proud=0.0, curious=0.0)
        pre = {"fear": 0.95, "anxiety": 0.8}
    elif mode == "plead":
        st.update(courage=0.15)
        t.update(kind=0.8, shy=0.6, proud=0.0, curious=0.0, disciplined=0.0, calm=0.0)
        pre = {"fear": 0.5}
    elif mode in ("call", "muffled"):
        st.update(courage=0.5)
        t.update(outgoing=0.9, shy=0.0, disciplined=0.0, calm=0.0, curious=0.0)
        pre = {"fear": 0.3}
    elif mode == "endure":
        st.update(willpower=0.9, self_control=0.9, courage=0.5)
        t.update(disciplined=0.9, calm=0.8, intellectual=0.0, curious=0.0, anxious=0.0, proud=0.0)
        pre = {"fear": 0.05}
    elif mode == "count":
        st.update(willpower=0.6, self_control=0.3, courage=0.5)
        t.update(disciplined=0.6, calm=0.0, intellectual=0.95, curious=0.0, anxious=0.0, proud=0.0, pious=0.0)
        pre = {"fear": 0.05}
    elif mode in ("watch", "watch_gems", "listen"):
        t.update(curious=0.95, intellectual=0.9, disciplined=0.0, calm=0.0, anxious=0.0, proud=0.0)
        st.update(willpower=0.3, self_control=0.3)
        pre = {"curiosity": 0.6, "fear": 0.0}
    elif mode in ("despair", "weep"):
        t.update(cheerful=0.0, curious=0.0, disciplined=0.0, calm=0.0, proud=0.0, kind=0.6)
        st.update(willpower=0.1, courage=0.2)
        med["hush"] = 0.4
        n.d["taken"]["t"] = H.now() - 1200.0 * 9
        n.hollow_cm["hope"] = 0.05
        pre = {"sadness": 0.85, "fear": 0.1}
    elif mode in ("dream", "drift", "calm", "numb", "doze"):
        med["hush"] = 0.85
        t.update(curious=0.0, disciplined=0.0, calm=0.5, anxious=0.0, proud=0.0)
        st.update(willpower=0.2, courage=0.4)
        pre = {"fear": 0.0}
        if mode in ("doze", "drift", "calm"):
            b.sedation = 0.85
        if mode == "numb":
            med["bone"] = 0.65
        if mode in ("dream", "doze"):
            H.s.npcs.night = True
            b.energy = 0.3
            n.d["ahold"]["t"] = H.now() - 50.0 * 3
    elif mode == "work" or mode in ("hum", "walk"):
        med["hush"] = 0.6
        st.update(willpower=0.2, courage=0.3)
        t.update(proud=0.0, aggressive=0.0)
        pre = {"fear": 0.1}
    elif mode == "whisper":
        t.update(outgoing=0.9, kind=0.8, proud=0.0)
        st.update(willpower=0.3)
        med["hush"] = 0.2
        pre = {"fear": 0.1}
    elif mode in ("slump", "breathless", "collapse"):
        b.energy = 0.05
        med["strain"] = 0.95
        med["hoarse"] = 0.95
        st.update(willpower=0.2)
        pre = {"fear": 0.1}
    elif mode in ("dizzy", "faint", "cold"):
        b.blood = b.blood_max * 0.62
        med["plasma"] = 0.8
        if mode == "cold":
            b.temp = 35.0
        if mode == "faint":
            b.consciousness = 0.42
        pre = {"fear": 0.2}
    elif mode == "relive":
        t.update(proud=0.0, curious=0.0)
        st.update(willpower=0.2)
        pre = {"sadness": 0.5, "fear": 0.2}
    for k_, v in pre.items():
        e[k_] = v
    pcs = []
    if mode == "plead":
        pcs.append(percept_alien("a1", 2.5))
    if mode in ("call", "muffled"):
        pcs.append(percept_player(12.0))
    if mode == "whisper":
        pcs.append({"kind": "person", "id": "w2", "dist": 2.0, "held": "loom", "taken": "h1", "name": "Ilsa"})
    n.percepts = pcs
    if mode in ("wake", "wake_panic"):
        ev[2] = ["wake"]
    forced = {"faint": "faint", "stumble": "stumble", "collapse": "collapse", "speak": "speak", "relive": "taken_home",
              "watch_gems": "gem", "dizzy": "dizzy", "cold": "cold"}
    if mode in forced and kd in ("frame", "dynamo", "echo", "memory", "organ"):
        ev[3] = [forced[mode]]
    if mode == "faint" and kd == "organ":
        ev[3] = ["faint"]

    def setup(i):
        for k_, v in pre.items():
            e[k_] = max(e.get(k_, 0.0), v)
        n.percepts = list(pcs)
        if mode == "despair":
            n.hollow_cm["hope"] = min(n.hollow_cm.get("hope") or 0.05, 0.08)
    return setup, ev


# ====================================================================== a factory kind's modes
# what a machine's own process brings about cannot be guessed here (a fever, an ache behind the eyes, the woman under the other
# beam).  For a kind with a MindSpec row a mode is looked for in this order: the scene of its name; its machine's word that
# forces it (the row's events); the scene of the hold.m it is shown as; the cause its own test module gives; and at last the
# per-kind runner's stage - the real machine with its places filled - which also plays the module's REACH.  A new kind never
# has to touch this file: it writes, in tests/kinds/<key>.py,
#     SCENE = {"<mode>": fn}      fn(n, dev, i): called before each of 90 seconds; changes what the cause would change (her body,
#                                 her med, dev["st"], n.hollow_cm), never the mode
HM_SCENE = {"sag": "slump", "limp": "slump", "talk": "whisper", "defiant": "struggle", "engaged": "watch", "struggle": "struggle"}


def scenes_of(kd):
    """The SCENE table of tests/kinds/<kd>.py ({} when it has none)."""
    import importlib
    here = os.path.join(ROOT, "tests")
    if not os.path.exists(os.path.join(here, "kinds", "%s.py" % kd)):
        return {}
    if here not in sys.path:
        sys.path.insert(0, here)
    return dict(getattr(importlib.import_module("kinds." + kd), "SCENE", None) or {})


def ways_to(kd, mode):
    """(how, the scene's name, {second: [words]}, the module's own cause) - every way to try for a mode, in order."""
    from sentient.hollow import captive_mind as CM
    ways = [("her", mode, {}, None)] * 3
    if kd not in CM.MINDS:
        return ways
    ways += [("the machine's own word", mode, {3: [e[1]]}, None) for e in sorted(CM.KEVENTS) if e[0] == kd and CM.KEVENTS[e][0] == mode]
    h = CM._hm(kd, mode)
    if h != mode:
        ways.append(("the scene of its hold.m", HM_SCENE.get(h, h), {}, None))
    fn = scenes_of(kd).get(mode)
    if fn is not None:
        ways.append(("its module's SCENE", mode, {}, fn))
    return ways


def on_the_machine(left):
    """What is still missing, tried on the per-kind runner's stage (tests/test_hollow_kind.py, its U-M): the kinds' real
    machines, their places filled, their REACH.  ({kind: [modes]} never reached there either, a note.)"""
    if not os.path.exists(os.path.join(ROOT, "tests", "kinds", "__init__.py")) or \
            not os.path.exists(os.path.join(ROOT, "tests", "test_hollow_kind.py")):
        return left, "the per-kind runner is not on this tree: give each a SCENE in tests/kinds/<key>.py"
    import test_hollow_kind as TK
    out = {}
    for kd, modes in sorted(left.items()):
        r = TK.run_kind(kd, only=("U-M",), verbose=False)
        stage = r.memo.get("stage")
        no = [m for m in modes if stage is None or m in stage.no_modes()]
        if no:
            out[kd] = no
    return out, "tried on the machine itself too (test_hollow_kind.py --kind <key> --only U-M)"


# ====================================================================== the unit checks
def sec_modes(H, rng):
    from sentient.hollow import captive_mind as CM
    print("-- every kind's modes, reachable; the signs within 0..1; hold.m one of the documented modes")
    signs = []
    hms = set()
    left, how, n_modes = {}, {}, 0
    for kd, modes in sorted(CM.KIND_MODES.items()) + [("strange", CM.NEUTRAL)]:
        if ONLY and kd not in ONLY:
            continue
        for mode in modes:
            got = None
            n_modes += 1
            for attempt, (way, scene, words, cause) in enumerate(ways_to(kd, mode)):
                n = person(H, "m-%s-%s-%d" % (kd, mode, attempt), random.Random(stable("%s/%s/%d" % (kd, mode, attempt))))
                dev, k = put(H, n, kd if kd != "strange" else "frame")
                if kd == "strange":
                    n.d["ahold"]["kind"] = "strange"
                    k = None
                if kd == "berth" and mode == "wake":
                    H.hives["h1"]["power"] = 0.0           # the stasis failed: she wakes in it
                setup, ev = scen(n, H, kd, scene)
                if cause is not None:
                    def setup(i, base=setup, fn=cause):
                        base(i)
                        fn(n, dev, i)
                seen = []
                run(H, n, dev, k, 90, setup=setup, events=words or ev, modes=seen, signs=signs)
                H.hives["h1"]["power"] = 1.0
                H.s.npcs.night = False
                hms.update(m for _, m in seen)
                if any(c == mode for c, _ in seen):
                    got = way
                    break
            if got is None:
                left.setdefault(kd, []).append(mode)
            elif got != "her":
                how.setdefault(got, []).append("%s.%s" % (kd, mode))
    for way, which in sorted(how.items()):
        print("     by %s: %s" % (way, ", ".join(which)))
    note = ""
    if left:
        fac = {kd: m for kd, m in left.items() if kd in CM.MINDS}
        if fac:
            print("     for the machine itself: %s" % ", ".join("%s.%s" % (kd, m) for kd in sorted(fac) for m in fac[kd]))
            still, note = on_the_machine(fac)
            left = dict({kd: m for kd, m in left.items() if kd not in CM.MINDS}, **still)
    missing = ["%s.%s" % (kd, m) for kd in sorted(left) for m in left[kd]]
    check(not missing, "every device kind's every mode is reached (%s)" % (
        "%s; %s" % (missing, note) if missing else "all %d of %d kinds" % (n_modes, len(ONLY) or len(CM.KIND_MODES))))
    bad = [s for s in signs if not all(isinstance(x, (int, float)) and 0.0 <= x <= 1.0 for x in s)]
    check(signs and not bad, "struggle, sag and eyes stay within 0..1 (%d samples, %d outside)" % (len(signs), len(bad)))
    hm = {m for m in hms if m}
    check(hm <= DOC_MODES, "the snapshot's hold.m is always one of docs/hollow.md's modes (%s)" % sorted(hm - DOC_MODES))


def sec_lines(H, rng):
    from sentient.hollow import captive_mind as CM
    print("-- lines: rare, spaced, aloud, filled in")
    mgr = H.s.npcs
    mgr.said.clear()
    people = []
    for i, kd in enumerate(("frame", "cocoon", "loom", "memory", "organ", "echo", "cradle", "dynamo", "berth")):
        n = person(H, "l%d" % i, random.Random(100 + i), anxious=rng.random(), proud=rng.random(), kind=rng.random())
        dev, k = put(H, n, kd, days=rng.uniform(0.2, 6.0))
        people.append((n, dev, k))
    t0 = H.now()
    for sec in range(600):
        for j, (n, dev, k) in enumerate(people):
            e = n.mind.emotions
            if sec % 97 == j:
                e["fear"] = 0.9                         # now and then a fright...
            if sec % 131 == j:
                n.percepts = [percept_alien("a1", 2.0)]  # ... one of them close ...
            elif sec % 131 == j + 20:
                n.percepts = [percept_player(9.0)]      # ... someone from outside ...
            elif sec % 131 == j + 40:
                n.percepts = []
        for n, dev, k in people:
            ah = n.d["ahold"]
            for _ in range(10):
                CM.step(H, n, ah, n.ahold_rt, 0.1)
            CM.tick(H, n, H.hives["h1"], dev, k, ah, n.ahold_rt, 1.0, H.now(), [])
            n.mind.decay(1.0)
        H.s.clock.t += 1.0
        H.s.tick_n += 20
    said = [x for x in mgr.said if x[0] >= t0]
    per = {}
    for t, nid, text, kind in said:
        per.setdefault(nid, []).append(t)
    gaps = [b - a for ts in per.values() for a, b in zip(ts, ts[1:])]
    check(said and min(gaps or [99.0]) >= CM.EVENT_GAP - 1e-6,
          "never two lines from one person within %.1f s (closest %.1f s)" % (CM.EVENT_GAP, min(gaps or [99.0])))
    rate = len(said) / float(len(people)) / 600.0 * 60.0
    check(0.4 <= rate <= 9.0, "lines come rarely: %.1f a minute each (%d lines from %d people in 10 minutes)" % (rate, len(said), len(people)))
    wild = [x[2] for x in said if "{" in x[2] or "}" in x[2] or not x[2].strip()]
    check(not wild, "no line carries an unfilled placeholder (%s)" % wild[:3])
    shouted = [x for x in said if x[3] == "help"]
    print("     %d lines, %d of them shouted for help; e.g. %s" % (len(said), len(shouted), [x[2] for x in said[:3]]))
    return [x[2] for x in said]


def sec_events(H, rng):
    from sentient.hollow import captive_mind as CM
    print("-- the device's events change the mode; her will is written into the hold")
    cases = [("frame", "gem", "watch_gems"), ("frame", "faint", "faint"), ("frame", "dizzy", "dizzy"), ("frame", "cold", "cold"),
             ("berth", "wake", "wake"), ("cradle", "wake", "wake_panic"), ("loom", "pulse", "work"), ("loom", "slump", "slump"),
             ("dynamo", "stumble", "stumble"), ("dynamo", "collapse", "collapse"), ("dynamo", "faint", "collapse"),
             ("echo", "speak", "speak"), ("memory", "taken_home", "relive"), ("memory", "taken_kin", "relive"),
             ("maw", "band", "terror"), ("organ", "dizzy", "breathless")]
    bad = []
    for i, (kd, ev, want) in enumerate(cases):
        n = person(H, "e%d" % i, random.Random(200 + i))
        dev, k = put(H, n, kd)
        if kd == "berth" and ev == "wake":
            H.hives["h1"]["power"] = 0.0
        run(H, n, dev, k, 3)
        run(H, n, dev, k, 1, events={0: [ev]})
        H.hives["h1"]["power"] = 1.0
        got = n.ahold_rt.get("cm")
        if got != want:
            bad.append("%s/%s -> %s (wanted %s)" % (kd, ev, got, want))
    check(not bad, "events force their modes (%s)" % (bad or "%d events" % len(cases)))
    # the first gem is remembered
    n = person(H, "gem", random.Random(300))
    dev, k = put(H, n, "frame")
    run(H, n, dev, k, 2, events={0: ["gem"]})
    run(H, n, dev, k, 2, events={0: ["gem"]})
    mem = [m for m in n.mind.memories if "jewel" in m.get("text", "")]
    check(len(mem) == 1, "the first gem made of her blood is remembered (once): %s" % [m["text"] for m in mem])
    # the crown's pulse breaks a resisting worker; her resistance shows in the hold
    n = person(H, "res", random.Random(301))
    dev, k = put(H, n, "loom")
    setup, ev = scen(n, H, "loom", "resist")
    seen = []
    run(H, n, dev, k, 60, setup=setup, modes=seen)
    peak = n.d["ahold"].get("resist", 0.0)
    was = any(c == "resist" for c, _ in seen)
    run(H, n, dev, k, 1, setup=setup, events={0: ["pulse"]})
    check(was and n.d["ahold"].get("resist", 0.0) == 0.0 and n.ahold_rt.get("cm") == "work",
          "a resisting worker slows her hands (ah resist up to %.2f) until the crown's pulse drives her back to work" % peak)
    wills = {}
    for kd, mode, key in (("memory", "shield", "shield"), ("organ", "break", "break"), ("echo", "silence", "silence")):
        n = person(H, "w-" + kd, random.Random(stable(kd)))
        dev, k = put(H, n, kd)
        setup, ev = scen(n, H, kd, mode)
        vals = []
        for _ in range(60):
            run(H, n, dev, k, 1, setup=setup)
            vals.append(n.d["ahold"].get(key, 0.0))
        wills[key] = round(max(vals), 2)
    check(all(0.0 < v <= 1.0 for v in wills.values()), "her will against the device is in the hold, 0..1 (%s)" % wills)


def sec_one_voice(H, rng):
    """A device that speaks for her (the Echo Cistern's plate) and her own mind, run together as the framework runs them
    (Kind.tick, then captive_mind.tick with its events): one voice - never two lines in the same breath."""
    from sentient.hollow import captive_mind as CM
    print("-- one voice: the Echo Cistern speaks for her, and her mind says nothing over it")
    if not hasattr(H, "log"):
        H.log = lambda *a, **kw: None             # (the bell keeps her voice after a game hour: the hive's log)
    n = person(H, "voice", random.Random(stable("voice")))
    dev, k = put(H, n, "echo")
    hive = H.hives["h1"]
    ah = n.d["ahold"]
    said0 = len(H.s.npcs.said)
    evs_all = []
    for i in range(150):
        for _ in range(10):
            H.s.clock.t += 0.1
            H.s.tick_n += 2
            CM.step(H, n, ah, n.ahold_rt, 0.1)
        n.mind.decay(1.0)
        rt = n.ahold_rt
        evs = k.tick(H, hive, dev, 0, n, ah, 1.0, H.now()) or []
        evs_all += evs
        CM.tick(H, n, hive, dev, k, ah, rt, 1.0, H.now(), evs)
        n.expression = n.mind.expression()
        CM.face(H, n, ah, rt)
    mine = [x for x in H.s.npcs.said[said0:] if x[1] == n.id]
    times = [x[0] for x in mine]
    close = [(round(a, 1), round(b, 1)) for a, b in zip(times, times[1:]) if b - a < CM.EVENT_GAP]
    check(evs_all.count("speak") >= 3 and not close,
          "the plate draws %d lines out of her in 150 s and nothing else comes out with them: %d lines in all, never two "
          "within %.1f s (%s)" % (evs_all.count("speak"), len(mine), CM.EVENT_GAP, close[:3]))
    check(n.ahold_rt.get("cm") in CM.KIND_MODES["echo"], "her mind still runs its modes under the bell (%s)" % n.ahold_rt.get("cm"))


def sec_hope(H, rng):
    from sentient.hollow import captive_mind as CM
    print("-- someone from outside: hope, and a call or a plea")
    mgr = H.s.npcs
    n = person(H, "hope", random.Random(400), outgoing=0.6)
    dev, k = put(H, n, "frame", days=8.0)
    n.d["med"]["hush"] = 0.3
    n.percepts = []
    run(H, n, dev, k, 30)
    h0 = n.hollow_cm["hope"]
    i0 = len(mgr.said)
    n.percepts = [percept_player(10.0)]
    seen = []
    run(H, n, dev, k, 12, modes=seen, setup=lambda i: setattr(n, "percepts", [percept_player(10.0)]))
    h1 = n.hollow_cm["hope"]
    lines = [x for x in mgr.said[i0:] if x[1] == n.id]
    check(h1 > h0 + 0.2, "hope flares when a human from outside appears (%.2f -> %.2f)" % (h0, h1))
    check(n.mind.emotions.get("hope", 0.0) > 0.2, "she feels it (hope %.2f)" % n.mind.emotions.get("hope", 0.0))
    check(lines, "and says so: %s" % [x[2] for x in lines[:2]])
    check(any(c in ("call", "plead") for c, _ in seen), "and calls or pleads to them (%s)" % sorted({c for c, _ in seen}))
    look = n.look
    check(look == ("ent", "player"), "her eyes go to them (%s)" % (look,))


def sec_alien(H, rng):
    from types import SimpleNamespace
    print("-- one of them close: by what it is, and by what it is doing")
    mgr = H.s.npcs
    alien(H, "a7", caste="keeper")
    fears = {}
    for i, mine in enumerate((False, True)):
        n = person(H, "al%d" % i, random.Random(470), anxious=0.2, kind=0.5)
        n.stats.update(courage=0.4)
        dev, k = put(H, n, "frame")
        mgr.brains["a7"] = SimpleNamespace(current=SimpleNamespace(name="hollow_move", kw={"id": n.id} if mine else {"id": "zz"}))
        e = n.mind.emotions
        e["fear"] = 0.1
        seen = []
        run(H, n, dev, k, 20, modes=seen, setup=lambda j, n=n: setattr(n, "percepts", [percept_alien("a7", 2.0)]))
        fears[mine] = (round(e.get("fear", 0.0), 2), sorted({c for c, _ in seen}))
    check(fears[True][0] > fears[False][0], "one of them come for her frightens her more than one passing by (%s)" % fears)
    check(any(m_ in ("plead", "struggle") for m_ in fears[True][1]), "and she pleads with it or fights it (%s)" % fears[True][1])
    mgr.brains.pop("a7", None)


def sec_touch(H, rng):
    from sentient.hollow import captive_mind as CM
    print("-- a touch while held")
    n = person(H, "touch", random.Random(450))
    dev, k = put(H, n, "frame")
    alien(H)
    run(H, n, dev, k, 3)
    e = n.mind.emotions
    f0, d0 = e.get("fear", 0.0), e.get("disgust", 0.0)
    CM.on_touch(H, n, {"part": "forearm_l", "region": "forearms", "kind": "touch", "intensity": 0.4, "source": "a1", "intimate": False,
                       "data": {}}, n.d["ahold"], n.ahold_rt)
    check(e.get("fear", 0.0) > f0 and e.get("disgust", 0.0) > d0, "one of them: fear and revulsion (fear %.2f -> %.2f, disgust %.2f -> %.2f)"
          % (f0, e.get("fear", 0.0), d0, e.get("disgust", 0.0)))
    h0 = e.get("hope", 0.0)
    a0 = e.get("affection", 0.0)
    CM.on_touch(H, n, {"part": "hand_l", "region": "hands", "kind": "touch", "intensity": 0.3, "source": "player", "intimate": False,
                       "data": {}}, n.d["ahold"], n.ahold_rt)
    check(e.get("hope", 0.0) > h0 and e.get("affection", 0.0) <= a0 + 1e-9, "a human hand: surprise, then hope - nothing else (hope %.2f -> %.2f)"
          % (h0, e.get("hope", 0.0)))


def sec_release(H, rng):
    from sentient.hollow import captive_mind as CM
    from sentient.hollow import hooks as HK
    print("-- let go: how she takes it, and what she does next")
    mgr = H.s.npcs
    for i, why in enumerate(("freed", "rescued", "power", "gone", "admin", "escape")):
        n = person(H, "r%d" % i, random.Random(500 + i))
        dev, k = put(H, n, "frame", days=2.0)
        run(H, n, dev, k, 20)
        ah = n.d.pop("ahold")
        by = "player" if why == "freed" else ("x9" if why == "rescued" else None)
        i0 = len(mgr.said)
        CM.on_release(H, n, ah, why, by)
        br = mgr.brains[n.id]
        act = br.current
        check(act is not None and HK.switch_ok(n, act), "%s: she starts %s - an action the hold's gates allow" % (why, getattr(act, "name", None)))
        if why == "freed":
            said = [x[2] for x in mgr.said[i0:] if x[1] == n.id]
            check(said, "freed by the player, she thanks them: %s" % said[:1])
            check(n.mind.rel_of("player")["like"] >= 0.35, "and likes them for it (%.2f)" % n.mind.rel_of("player")["like"])
            check(any("got me out" in m.get("text", "") for m in n.mind.memories), "and remembers who got her out")
        check(isinstance(n.d.get("hollow_scar"), dict) and n.d["hollow_scar"]["sev"] > 0.2,
              "%s: the harm it leaves her (scar %.2f)" % (why, (n.d.get("hollow_scar") or {}).get("sev", 0.0)))
    # still crowned (a loom's worker let out of her seat): the crown's gate refuses everything - nothing is forced through
    n = person(H, "rc", random.Random(520))
    dev, k = put(H, n, "loom")
    n.d["crown"] = {"hive": "h1", "by": "a1", "t": H.now(), "grip": 0.85, "task": {"k": "idle"}, "will": 0.0}
    ah = n.d.pop("ahold")
    CM.on_release(H, n, ah, "freed", "player")
    check(mgr.brains[n.id].current is None, "with the crown still gripping her, nothing is started past its gate")
    n = person(H, "rcap", random.Random(521))
    dev, k = put(H, n, "frame")
    ah = n.d.pop("ahold")
    CM.on_release(H, n, ah, "capture", None)
    check(mgr.brains[n.id].current is None, "drawn into a capsule: no reaction")
    # out of the world
    rec = {"id": "far1", "pos": [500, 64, 500], "mind": {"memories": [], "rel": {}, "needs": {}, "extra": 1}, "taken": {"hive": "h1", "t": H.now() - 3000},
           "captive": None}
    CM.on_release_record(H, rec, {"kind": "cocoon", "hive": "h1", "t": H.now() - 2000, "by": "a1"}, "power", None)
    check(any("held me in" in m.get("text", "") for m in rec["mind"]["memories"]) and rec["mind"].get("extra") == 1
          and rec["hollow_scar"]["sev"] > 0.2 and rec["captive"]["b"] > 0.4,
          "out of the world: a memory written into her record (and nothing else of it lost), the harm, the belief")


def sec_talk(H, rng):
    from sentient.hollow import captive_mind as CM
    print("-- the persona and the template answers, in every situation")
    mgr = H.s.npcs
    texts = []
    situations = []
    for kd in sorted(CM.KIND_MODES):
        situations.append(("device:" + kd, kd))
    situations += [("tether", None), ("sling", None), ("crown", None), ("ufo", None), ("beam", None), ("loose", None), ("pen", None),
                   ("after", None), ("unconscious", "frame"), ("free", None)]
    asks = ["hello", "what's your name?", "where are you from?", "who took you?", "how long have you been here?", "I'll get you out",
            "what are they?", "you're stupid", "you're beautiful", "kiss me", "follow me", "how do you feel?", "bye", "trade with me",
            "blah blah", "wait here"]
    for i, (sit, kd) in enumerate(situations):
        n = person(H, "p%d" % i, random.Random(600 + i))
        if kd:
            dev, k = put(H, n, kd, days=3.0)
            run(H, n, dev, k, 5)
        elif sit != "free":
            n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 4000.0, "how": "lure", "town": "t1", "stage": "loose"}
            alien(H)
        if sit == "tether":
            n.d["tether"] = {"by": "a1", "t": H.now(), "len": 4.2, "sling": False}
        elif sit == "sling":
            n.d["tether"] = {"by": "a1", "t": H.now(), "len": 4.2, "sling": True}
        elif sit == "crown":
            n.d["crown"] = {"hive": "h1", "by": "a1", "t": H.now(), "grip": 0.85, "task": {"k": "haul"}, "will": 0.0}
        elif sit == "ufo":
            n.d["taken"]["stage"] = "ufo"
        elif sit == "beam":
            n.d["beam"] = {"lift": 0.4}
        elif sit == "pen":
            n.d["taken"]["stage"] = "pen"
            n.pos = [520.5, 64.0, 520.5]
            H.s.wx["raining"] = True
        elif sit == "after":
            n.d.pop("taken", None)
            n.d["was_taken"] = {"hive": "h1", "t": H.now() - 6000, "back": H.now() - 1500, "why": "escaped"}
            n.d["hollow_scar"] = {"sev": 0.7, "t": H.now() - 1500, "hive": "h1", "kinds": ["frame", "cradle"], "pk": 0.8}
        elif sit == "unconscious":
            n.body.unconscious = True
        try:
            per = CM.persona_clause(n, mgr)
            ok = isinstance(per, str)
        except Exception as ex:
            per, ok = "", False
            print("     raised: %r" % ex)
        texts.append(per)
        if sit == "free":
            check(ok and per == "", "nobody the Hollow ever held: no clause")
        else:
            check(ok and len(per) > 60 and not any(r in per for r in RULE_TEXT),
                  "%s: a persona clause (%d chars), no 18+ rule" % (sit, len(per)))
        if sit == "device:frame":
            print("     e.g. %s..." % per[:300])
        if sit.startswith("device:"):
            check(not re.search(r"Right now you are [^.]*\bher\b", per), "%s: told what she is doing in her own words ('your')" % sit)
        shapes = []
        for a in asks:
            try:
                r = CM.reply(random.Random(i), n, a, mgr, H.s.player)
            except Exception as ex:
                r = ex
            if sit in ("free", "after"):
                shapes.append(r is None)
                continue
            good = isinstance(r, dict) and set(r) >= {"say", "emotion", "action", "like"} and isinstance(r["say"], str) and r["say"].strip() \
                and "{" not in r["say"] and r["emotion"] in EMOTIONS and r["action"] in ("none", "follow") \
                and (r["action"] == "none" or sit == "loose") and -0.2 <= r["like"] <= 0.2
            shapes.append(good)
            if isinstance(r, dict):
                texts.append(r.get("say") or "")
                if a == "how do you feel?" and re.search(r"\bher\b", r.get("say") or ""):
                    shapes.append(False)
                    print("     a 'her' in her own words: %r" % r.get("say"))
        check(all(shapes), "%s: %s" % (sit, "no template answer of its own (the ordinary one stands)" if sit in ("free", "after") else
                                       "every answer in the social reply's shape (%d asked)" % len(asks)))
        H.s.wx["raining"] = False
    for mode in sorted(CM.SPEC):
        texts.append(CM.mode_words(None, mode))
    return texts


def sec_scar(H, rng):
    from sentient.hollow import captive_mind as CM
    print("-- the lasting harm and its flashbacks")
    mgr = H.s.npcs
    n = person(H, "scar", random.Random(700))
    dev, k = put(H, n, "frame", days=3.0)
    run(H, n, dev, k, 40)
    s0 = n.d["hollow_scar"]["sev"]
    check(s0 > 0.3 and "frame" in n.d["hollow_scar"]["kinds"], "it builds while she is held (%.2f, %s)" % (s0, n.d["hollow_scar"]["kinds"]))
    ah = n.d.pop("ahold")
    CM.on_release(H, n, ah, "freed", "player")
    n.d.pop("taken", None)
    n.d["was_taken"] = {"hive": "h1", "back": H.now()}
    now = H.now()
    lv0 = CM.scar_level(n, now)
    lv1 = CM.scar_level(n, now + 1200.0 * 10)
    check(lv1 < lv0 * 0.3, "it fades over days (%.2f now, %.2f in ten days)" % (lv0, lv1))
    e = n.mind.emotions
    for k_ in list(e):
        e[k_] = 0.0
    i0 = len(mgr.said)
    alien(H)
    H.s.clock.t += 200.0
    got = CM.flashback(H, n, "alien", src="a1")
    check(got and e.get("fear", 0.0) > 0.3, "one of them in sight again: a flashback (fear %.2f)" % e.get("fear", 0.0))
    check(any("came back" in m.get("text", "") for m in n.mind.memories), "remembered")
    check([x for x in mgr.said[i0:] if x[1] == n.id], "and cried out: %s" % [x[2] for x in mgr.said[i0:] if x[1] == n.id][:1])
    H.s.clock.t += 10.0
    check(not CM.flashback(H, n, "green"), "not again at once")
    n.d["hollow_scar"]["t"] = H.now() - 1200.0 * 40
    H.s.clock.t += 500.0
    check(not CM.flashback(H, n, "alien"), "and not once it has faded")
    m = person(H, "never", random.Random(701))
    check(not CM.flashback(H, m, "alien"), "nor for someone they never held")


def sec_v1_fixes(H, rng):
    """The v1 kinds a v2 hive keeps, in what she is told, feels and remembers (audit A1, A2, D4, F-13; decisions.md)."""
    from sentient.hollow import captive_mind as CM
    from sentient.hollow import dev_cradle as DCR
    from sentient.hollow import dev_memory as DMEM
    from sentient.life.memory import GAME_DAY
    print("-- the v1 kinds as the boundaries left them: the Echo, the Maw, the Memory Loom, the fading glyph")
    mgr = H.s.npcs
    texts = []
    told = {}
    for kd in ("echo", "maw", "memory"):
        n = person(H, "v1-" + kd, random.Random(stable("v1-" + kd)))
        dev, k = put(H, n, kd)
        run(H, n, dev, k, 4)
        told[kd] = CM.persona_clause(n, mgr)
        texts += [told[kd], CM.PAINS.get(kd, "")] + [CM.WORDS.get((kd, m_), "") for m_ in CM.KIND_MODES.get(kd, ())]
    echo, maw, mem = told["echo"], told["maw"], told["memory"]
    check(re.search(r"\bsit upright\b", echo) and "resonator plate" in echo and "jaw" in echo
          and not re.search(r"kneel|probe|throat|mouth open", echo + CM.PAINS["echo"], re.I),
          "the Echo Cistern: she sits upright, a resonator plate at her jaw - no kneel, no probe, nothing at the throat: %r" % echo[:160])
    # the Echo Cistern as the framework holds her (audit A1, a BLOCKER): the full kind's describe and the touches it lays on her
    from sentient.hollow.devices import KINDS
    from sentient.hollow import dev_echo as DECHO
    ek = KINDS.get("echo")
    edesc = str(getattr(ek, "describe", "") or "")
    check(isinstance(ek, DECHO.Echo) and re.search(r"\bseat(?:ed)?\b", edesc) and "resonator plate" in edesc
          and re.search(r"\bjaw\b", edesc) and not re.search(r"kneel|\bknees?\b|probe|throat|mouth open|open[- ]mouth", edesc, re.I),
          "the Echo Cistern's describe: she is seated, a resonator plate at her jaw - no kneel, no knee, no probe, nothing at the "
          "throat, no open mouth: %r" % edesc)
    etouch = tuple(getattr(ek, "touches", ()) or ())
    check(len(etouch) == 1 and len(etouch[0]) == 3 and tuple(etouch[0][:2]) == ("head", "pressure")
          and 0.0 < float(etouch[0][2]) <= 0.1,
          "the Echo Cistern touches her head only, a light pressure (one touch, <= 0.1; nothing at the neck or the throat, "
          "no pain, nothing at her shins): %s" % (etouch,))
    check("pockets" in maw and re.search(r"band of black chitin closes round your left wrist", maw)
          and not re.search(r"feeler|finger|tickl|burn|brand|\bmark|strip", maw + CM.PAINS["maw"], re.I),
          "the Sorting Maw: her pockets emptied into its tray, a band round her wrist - no feelers, nothing burned or marked: %r" % maw[:160])
    mem_texts = [mem, CM.PAINS["memory"]] + [CM.WORDS.get(("memory", m_), "") for m_ in CM.KIND_MODES["memory"]] + \
        [ev[4][0] for key_, ev in CM.EVENTS.items() if key_.startswith("taken_") and ev[4]]
    check("filaments resting on your hair" in mem and not any(re.search(r"needle|bleed|nose", t, re.I) for t in mem_texts),
          "the Memory Loom: filaments resting on her hair - no needle, no bleeding, in what she is told, feels or remembers (%d texts)"
          % len(mem_texts))
    # the Maw's band: the event forces her terror once, and she remembers it as the band it was
    n = person(H, "v1-band", random.Random(stable("v1-band")))
    dev, k = put(H, n, "maw")
    run(H, n, dev, k, 2)
    run(H, n, dev, k, 1, events={0: ["band"]})
    mem_band = [m_.get("text", "") for m_ in n.mind.memories if "band" in (m_.get("tags") or ())]
    check(n.ahold_rt.get("cm") == "terror" and len(mem_band) == 1 and "round my left wrist" in mem_band[0]
          and not re.search(r"burn|mark|brand", mem_band[0], re.I),
          "the Maw: its band forces her terror and is remembered once, as a band round her wrist (%s)" % mem_band)
    check("mark" not in CM.EVENTS and "feelers" not in CM.EVENTS and {"search", "band", "through"} <= set(CM.EVENTS),
          "the Maw's events are its search, its band and through - no mark, no feelers (%s)" % sorted(e_ for e_ in CM.EVENTS if e_ in
                                                                                                    ("search", "band", "through", "mark", "feelers")))
    # a glyph from an older save: it glows while she is theirs, fades within three game days of her release; a "scar" has faded
    now = H.now()
    cases = []
    for tag, med_mark, taken, back, want in (("held", True, True, None, True), ("half a day out", True, False, 0.5, True),
                                              ("2.9 days out", True, False, 2.9, True), ("3.1 days out", True, False, 3.1, False),
                                              ("an old scar", "scar", False, 20.0, False), ("a scar, release unknown", "scar", False, None, False),
                                              ("a fresh scar (released an hour ago)", "scar", False, 0.04, False),
                                              ("a glyph, release unknown", True, False, None, False)):
        d = {"med": {"mark": med_mark}}
        if taken:
            d["taken"] = {"hive": "h1", "stage": "held"}
        if back is not None:
            d["was_taken"] = {"hive": "h1", "back": now - back * GAME_DAY}
        got = DCR.mark_glows(d, now)
        cases.append((tag, got == want))
    check(all(ok for _, ok in cases), "a hive glyph glows while she is theirs and is gone three game days after her release; an "
          "older save's 'scar' reads as faded, however recent her release (%s)" % [t for t, ok in cases if not ok])
    out = {}
    for tag, back, mark in (("fresh", 0.5, True), ("faded", 4.0, True), ("scar", 30.0, "scar")):
        n = person(H, "v1-after-" + tag, random.Random(stable("v1-after-" + tag)))
        n.d.pop("taken", None)
        n.d["med"] = {"mark": mark}
        n.d["was_taken"] = {"hive": "h1", "t": now - 6000, "back": now - back * GAME_DAY, "why": "escaped"}
        n.d["hollow_scar"] = {"sev": 0.5, "t": now - back * GAME_DAY, "hive": "h1", "kinds": ["maw"], "pk": 0.6}
        out[tag] = CM.persona_clause(n, mgr)
        texts.append(out[tag])
    check("glows faintly" in out["fresh"] and "glows" not in out["faded"] and "glows" not in out["scar"]
          and not any(re.search(r"\bscar\b|burned", t) for t in out.values()),
          "afterwards: half a day out the glyph still glows faintly; four days out, or an old save's 'scar', nothing - she is never "
          "told of a scar or a burn")
    # the Memory Loom's gaps: bounded, and only the ones still missing count
    n = person(H, "v1-gaps", random.Random(stable("v1-gaps")))
    dev, k = put(H, n, "memory")
    med = n.d["med"]
    med["memgap"] = [{"who": "x1", "until": now - 10.0}, {"who": "x2", "until": now + 400.0 * GAME_DAY}]
    stale = CM.persona_clause(n, mgr)
    med["memgap"].append({"who": "x3", "until": now + 1.5 * GAME_DAY})
    live = CM.persona_clause(n, mgr)
    check([g["who"] for g in DMEM.gaps_now(med, now)] == ["x3"] and DMEM.MEMGAP_MAX_D <= 5.0 and DMEM.MEMGAP_D[1] <= DMEM.MEMGAP_MAX_D
          and "gaps in your memory" not in stale and "gaps in your memory" in live,
          "the Memory Loom's gaps are bounded (a name back within %g game days, never past %g) and only the missing ones count"
          % (DMEM.MEMGAP_D[1], DMEM.MEMGAP_MAX_D))
    return texts


# what would put a shell round the woman the Lithic Cocoon holds, or a band where it has none; and being "in" it
POD = re.compile(r"\b(?:inside|sealed?|pods?|husks?|lids?|encas\w*|enclos\w*|entomb\w*|buried|swallow\w*|openings?|holes?|only your face|"
                 r"(?:round|around|over) (?:you|her|me)|clos(?:es|ed|ing)|thighs?|neck|throat|chest)\b", re.I)
IN_IT = re.compile(r"\b(?:in|inside|into|out of) the cocoon\b(?!'s bands)", re.I)


def sec_cocoon(H, rng):
    """The Lithic Cocoon since its redraw (audit A3): an open back-shell behind her and four bands of its resin."""
    from sentient.hollow import captive_mind as CM
    from sentient.hollow import devices as DV
    print("-- the Lithic Cocoon: before an open back-shell, in its bands")
    mgr = H.s.npcs
    ck = DV.KINDS.get("cocoon")
    n = person(H, "co-1", random.Random(stable("co-1")))
    dev, k = put(H, n, "cocoon", days=1.0)
    run(H, n, dev, k, 4)
    told = CM.persona_clause(n, mgr)
    crack = CM.EVENTS["crack"]
    own = {"her persona": CM.P_DEVICE["cocoon"], "the kind's describe": str(ck.describe), "her pains": CM.PAINS["cocoon"],
           "the crack": " / ".join([crack[4][0]] + [f[2] for f in crack[3]])}
    own.update(("doing: " + m_, CM.WORDS[("cocoon", m_)]) for m_ in CM.KIND_MODES["cocoon"])
    own["doing, in plain words"] = CM.PLAIN_WORDS["claustro"]
    bad = ["%s: %r" % (what, POD.search(t).group(0)) for what, t in own.items() if POD.search(t)]
    check(CM.P_DEVICE["cocoon"] in told and not bad, "the Lithic Cocoon: no word of hers or of the device's puts a shell round her, seals her or "
          "gives her an opening for her face (%d texts)%s" % (len(own), (" - %s" % bad) if bad else ""))
    check("back-shell of ribbed amber resin" in told and "behind you" in told and "spine of bone" in told and "crown of chitin" in told
          and re.search(r"[Cc]old bands\b.{0,60}\blow round your hips, round your shins and round each upper arm\b", told)
          and "your face and your front are free" in told and "creaks" in told and "crystals" in told,
          "... she is told of the back-shell behind her, its spine and crown, the four cold bands and where they hold her, the creak, the "
          "crystals - and that her face and her front are free: %r" % CM.P_DEVICE["cocoon"][:150])
    check(re.search(r"\bback-shell\b.*\bamber resin\b.*\bbands hold her\b.*\bbefore it\b.*\bgeodes\b", ck.describe) is not None
          and all(w in CM.PAINS["cocoon"] for w in ("cold bands", "arms", "hips", "shins"))
          and "at my back" in crack[4][0] and "behind me" in crack[3][0][2],
          "... the kind's describe has it behind her and its bands holding her; her pains are the bands; a crystal is cracked off the thing "
          "behind her: %r" % ck.describe)
    touches = tuple(ck.touches)
    parts = {t[0] for t in touches}
    check(parts == {"l_upper_arm", "r_upper_arm", "l_shin", "r_shin", "abdomen"} and all(DV.touchable(p) for p in parts)
          and all(len(t) == 3 and t[1] in ("pressure", "cold") and 0.0 < float(t[2]) <= 0.5 for t in touches)
          and [t[1] for t in touches if t[0] == "abdomen"] == ["cold"],
          "... it touches her where its bands are - the upper arms, the shins, the cold of the low band at her belt - and nowhere else: no "
          "neck, no back, no thighs (%s)" % (touches,))
    # everything that happens to her there, as she remembers it
    run(H, n, dev, k, 2, events={0: ["faint"], 1: ["crack"]})
    CM.on_return(H, n, H.hives["h1"], dev, k, n.d["ahold"], 3000.0)
    CM.on_transfer(H, n, {"kind": "frame"}, {"kind": "cocoon"}, "a1")
    CM.on_transfer(H, n, {"kind": "cocoon"}, {"kind": "cradle"}, "a1")
    CM.on_release(H, n, n.d.pop("ahold"), "freed", "player")
    texts = [m_.get("text", "") for m_ in n.mind.memories]
    for why, by in (("rescued", "x9"), ("power", None)):
        rec = {"id": "co-far-" + why, "pos": [500, 64, 500], "mind": {"memories": [], "rel": {}, "needs": {}}, "taken": {"hive": "h1", "t": H.now() - 3000}}
        CM.on_release_record(H, rec, {"kind": "cocoon", "hive": "h1", "t": H.now() - 2000, "by": "a1"}, why, by)
        texts += [m_.get("text", "") for m_ in rec["mind"]["memories"]]
    want = ("They put me in the cocoon's bands", "I fainted in the cocoon's bands", "in the cocoon's bands, and nobody came",
            "out of the harvest frame and put me in the cocoon's bands", "out of the cocoon's bands and put me in", "The Hollow held me in the cocoon's bands",
            "got me out of the cocoon's bands", "the cocoon's bands let go of me", "a crystal off the amber at my back")
    lost = [w for w in want if not any(w in t for t in texts)]
    wrong = [t for t in texts + [told] if IN_IT.search(t)]
    check(not lost and not wrong, "... and she remembers its bands - put there, fainting, the days that went by, moved on, let go, here and out of the "
          "world - and never being in it (%d memories)%s%s" % (len(texts), (" - missing %s" % lost) if lost else "", (" - %s" % wrong) if wrong else ""))
    return texts + [told] + list(own.values())


def sec_loose(H, rng):
    from sentient.hollow import captive_mind as CM
    from sentient.ai import actions as A
    print("-- a captive loose in the halls or shut in a pen")
    mgr = H.s.npcs
    n = person(H, "pen1", random.Random(800), kind=0.8)
    n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 600.0, "how": "grab", "town": "t1", "stage": "pen", "pen": "h1:pen1"}
    n.pos = [520.5, 64.0, 520.5]
    H.s.entities.items["g1"] = Ent("g1", {"k": "hollow_gel", "n": 1}, [521.5, 64.0, 520.5])
    H.s.tick_n += 40

    def cands():
        out = []

        def add(score, cls, why, **kw):
            if score > 0.02:
                out.append([score, cls, why, kw])
        CM.candidates(mgr.brains[n.id], mgr, n, out, add, {})
        return {c[1].name: c for c in out}
    n.body.hunger, n.body.thirst = 0.5, 0.5
    c = cands()
    check("hollow_refuse_gel" in c and "hollow_eat_gel" not in c, "the first bowl of gel: she will not touch it (%s)" % sorted(c))
    act = CM.HollowRefuseGel(**c["hollow_refuse_gel"][3])
    check(act.start(n, mgr), "she turns her back on it (refused %d)" % n.d["hollow_gel"]["refused"])
    n.body.hunger, n.body.thirst = 0.85, 0.8
    H.s.clock.t += 200.0
    H.s.tick_n += 40
    c = cands()
    check("hollow_eat_gel" in c, "hunger wins: she eats it (%s)" % sorted(c))
    act = CM.HollowEatGel(**c["hollow_eat_gel"][3])
    act._eat(n, mgr, H.s.entities.items["g1"])
    check("g1" not in H.s.entities.items and n.d["hollow_gel"]["ate"] == 1 and n.body.hunger < 0.85,
          "the bowl is gone and her hunger eased (%.2f)" % n.body.hunger)
    check("hollow_pace" in c, "shut in, she paces (%s)" % sorted(c))
    # the woman beside her
    o = person(H, "pen2", random.Random(801))
    o.d["taken"] = dict(n.d["taken"])
    o.pos = [522.5, 64.0, 520.5]
    o.mind.emotions["fear"] = 0.8
    n.mind.emotions["fear"] = 0.1
    n.percepts = [{"kind": "person", "id": "pen2", "dist": 2.0, "taken": "h1", "name": o.d["first"]}]
    c = cands()
    check("hollow_comfort" in c, "a frightened woman beside her: she comforts her (%s)" % sorted(c))
    # night, and rain on the surface pens
    mgr.night = True
    H.s.wx["raining"] = True
    c = cands()
    check("hollow_lie_down" in c and c["hollow_lie_down"][3].get("rain"), "night and rain on the open pen: she curls up on the floor")
    mgr.night = False
    H.s.wx["raining"] = False
    # loose in the halls: the gate; one of them near: away from it; someone from outside: to them
    L = person(H, "loose1", random.Random(802))
    L.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 600.0, "how": "grab", "town": "t1", "stage": "loose"}
    L.pos = [505.5, 64.0, 505.5]
    n = L
    L.percepts = []
    c = cands()
    check("hollow_escape" in c, "loose in the halls: she makes for the gate (%s)" % sorted(c))
    L.d["hollow_gate"] = H.now()
    c2 = cands()
    check(c2.get("hollow_escape", [0])[0] < c["hollow_escape"][0] - 0.5, "once the gate would not open, less sure of it for a while")
    alien(H)
    L.percepts = [percept_alien("a1", 5.0)]
    L.mind.emotions["fear"] = 0.7
    c = cands()
    check("cower" in c or "hollow_flee" in c, "one of them coming: away from it, or small in a corner (%s)" % sorted(c))
    L.percepts = [percept_player(14.0)]
    L.mind.emotions["fear"] = 0.2
    c = cands()
    check("hollow_hail" in c, "someone from outside: she goes to them, begging (%s)" % sorted(c))
    out = [[0.9, A.Sleep, "bed", {}], [0.5, A.Travel, "go", {}]]
    CM.candidates(mgr.brains[L.id], mgr, L, out, lambda *a, **k: None, {})
    check(out[0][0] < 0.1 and out[1][0] < 0.1, "her own town's bed and roads are far from here: those wishes count for little")
    # none of this while a device, a tether or a crown holds her
    T = person(H, "tethered", random.Random(803))
    T.d["taken"] = dict(L.d["taken"])
    T.d["tether"] = {"by": "a1", "len": 4.2}
    n = T
    check(not cands(), "on a tether: nothing of hers (the hold's own actions only)")


# ====================================================================== the world
def sec_world(seed):
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    from sentient.hollow import captive_mind as CM
    print("-- a world with hives: 600 ticks near the held")
    data = tempfile.mkdtemp(prefix="hollow_cm_")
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
                try:
                    self.out.append(json.loads(t))
                except ValueError:
                    pass
                if len(self.out) > 6000:
                    del self.out[:3000]
        ws = WS()
        conn = app.connect(ws)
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
        for i in range(200):
            s._tick(0.05)
        mgr = s.npcs
        held = [n for n in mgr.active.values() if n.d.get("ahold")]
        check(len(held) >= 8, "people held in its devices come into the world (%d, %s)" % (len(held), sorted({n.d["ahold"]["kind"] for n in held})))
        cost = {"t": 0.0}
        orig = {}
        for name in ("tick", "step", "face"):
            f = getattr(CM, name)
            orig[name] = f

            def timed(*a, _f=f, **k):
                t0 = time.thread_time()                       # (what it costs, not how busy the machine is)
                try:
                    return _f(*a, **k)
                finally:
                    cost["t"] += time.thread_time() - t0
            setattr(CM, name, timed)
        modes = {n.id: set() for n in held}
        chose = {n.id: 0 for n in held}                 # her mind's choices: each new mode, and each one kept (re-chosen)
        last = {n.id: None for n in held}
        hms = set()
        e0 = dict(errors.counts())

        def look(group):
            for n in group:
                rt = getattr(n, "ahold_rt", None) or {}
                if n.d.get("ahold") and rt.get("cm"):
                    modes[n.id].add(rt["cm"])
                    hms.add(rt.get("mode"))
                    key = (rt.get("cm"), rt.get("re"))
                    if last[n.id] is not None and key != last[n.id]:
                        chose[n.id] += 1
                    last[n.id] = key
        try:
            for i in range(600):
                s._tick(0.05)
                look(held)
        finally:
            for name, f in orig.items():
                setattr(CM, name, f)
        awake = [n for n in held if n.d.get("ahold") and not n.body.unconscious and n.alive]
        # (a mind that runs chooses within 30 s - a new mode, or the one she is in chosen again when its time is up; a
        #  mode holds 6-20 s and may be kept while it clearly leads, each time with a wider lead needed: so a crowned
        #  walker whose crown grips may walk on past 30 s, by her own choosing.  Every held captive must show her mind
        #  choosing in 30 s, and every one must change modes - in the 30 s, or within 90 s more for one whose mode her
        #  mind kept choosing: the design's own horizon, never a frozen mind)
        dead = [(n.name, n.d["ahold"]["kind"], sorted(modes[n.id])) for n in awake if chose[n.id] == 0 and len(modes[n.id]) < 2]
        check(awake and not dead, "every held captive's mind chooses within 30 s (%d awake; none chose: %s)" % (len(awake), dead[:4]))
        late = [n for n in awake if len(modes[n.id]) < 2]
        slow = [(n.name, n.d["ahold"]["kind"], sorted(modes[n.id])) for n in late]
        extra = 0
        while late and extra < 1800:
            s._tick(0.05)
            extra += 1
            look(late)
            late = [n for n in late if len(modes[n.id]) < 2 and n.d.get("ahold") and n.alive and not n.body.unconscious]
        stuck = [(n.name, n.d["ahold"]["kind"], sorted(modes[n.id])) for n in late]
        if slow:
            print("     kept a mode past 30 s by her own choosing: %s (changed within %.0f s more)" % (slow[:4], extra * 0.05))
        check(awake and not stuck, "every held captive changes modes - in 30 s, or within 90 s more for a mode her mind kept "
              "choosing (%d awake; %d past 30 s; unchanged: %s)" % (len(awake), len(slow), stuck[:4]))
        check({m for m in hms if m} <= DOC_MODES, "every hold.m sent is one of the documented modes (%s)" % sorted(hms - DOC_MODES - {None}))
        ms = cost["t"] / max(1, len(held)) / 600.0 * 1000.0
        print("     the captive mind: %.4f ms per held person per tick (%d held)" % (ms, len(held)))
        check(ms < 0.25, "the held cost little per tick (%.4f ms each)" % ms)
        said = [m for m in ws.out if m.get("t") == "say" and m.get("id") in modes]
        check(said and not [m for m in said if "{" in m.get("text", "")], "they speak, rarely (%d lines in 30 s from %d held)" % (len(said), len(held)))
        # let one go: what she does next is really started
        n = next((x for x in awake if x.d["ahold"]["kind"] not in ("loom", "dynamo")), None)
        if n is not None:
            h2, dev = H.devices.get(n.d["ahold"]["dev"])
            H.devices.free_slot_by(h2, dev, n.d["ahold"]["slot"], p.id, conn)
            br = mgr.brains.get(n.id)
            cur = br.current.name if br and br.current else None
            check(not n.d.get("ahold") and cur in ("hollow_escape", "hollow_stay_with", "disoriented", "hollow_flee", "emote"),
                  "freed by the player, she starts %s at once" % cur)
            for i in range(200):
                s._tick(0.05)
            print("     ... and is now %s (%s)" % (br.current.name if br.current else None, n.d.get("activity")))
        e1 = errors.counts()
        new = {k: v for k, v in e1.items() if v > e0.get(k, 0)}
        check(not e1, "no errors at all (%s)" % (e1 or ""))
        if new:
            print("     new errors: %s" % new)
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            pass
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)


def main():
    argv = sys.argv[1:]
    for i, a in enumerate(argv):
        if a == "--kind" or a.startswith("--kind="):
            ONLY.extend(k for k in (a.split("=", 1)[1] if "=" in a else "".join(argv[i + 1:i + 2])).split(",") if k)
            del argv[i:i + (1 if "=" in a else 2)]
            break
    args = [a for a in argv if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    t0 = time.time()
    random.seed(seed)
    rng = random.Random(seed)
    H = FakeH()
    texts = []
    if ONLY:
        from sentient.hollow import captive_mind as CM
        no = [k for k in ONLY if k not in CM.KIND_MODES]
        check(not no, "--kind: each has modes of its own on this tree (none: %s - a stub, a fixture or no kind)" % no if no else
              "--kind %s: her modes alone" % ",".join(ONLY))
        sec_modes(H, rng)
        print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
        return 1 if FAILS else 0
    sec_modes(H, rng)
    texts += sec_lines(H, rng)
    sec_events(H, rng)
    sec_one_voice(H, rng)
    sec_hope(H, rng)
    sec_alien(H, rng)
    sec_touch(H, rng)
    sec_release(H, rng)
    texts += sec_talk(H, rng)
    sec_scar(H, rng)
    texts += sec_v1_fixes(H, rng)
    texts += sec_cocoon(H, rng)
    sec_loose(H, rng)
    # everything she said, thought and remembered, and what the language model is told
    mgr = H.s.npcs
    texts += [x[2] for x in mgr.said]
    for n in list(mgr.active.values()):
        if hasattr(n, "mind"):
            texts += [t for _, t in n.mind.thoughts]
            texts += [m.get("text", "") for m in n.mind.memories]
    bad = [t for t in texts if t and FORBIDDEN.search(t)]
    check(len(texts) > 300 and not bad, "nothing sexual in %d things said, thought, remembered or told (%s)" % (len(texts), bad[:3]))
    if "--no-world" not in sys.argv:
        sec_world(seed)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
