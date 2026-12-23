"""What a current does to a mind: to whoever it runs through in an NPC Display Stand (sim/voltage.py is the current), to
everybody who has to watch it, and to all of them afterwards.

  the jolt    jolted(): a word broken off in the middle, a scream through a locked jaw, fear of whoever did it, anger that wears
              thin, hope that goes; what it did to them - a heart that stumbles, a fit, a tongue bitten through, the shame of
              having wet themselves - and one memory of all of it that grows, not one for every jolt.
  between     mode(): the first seconds hanging from the cuffs with no breath; then, by temper and by how much they have had:
              defiance, begging, bargaining, screaming for help, a prayer, counting, bracing for the next one as they learn its
              beat - and in the end nobody is left in there to answer.
  for good    after(): what is still there days later: a mouth that stammers, hands that open by themselves, a flinch in the
              beat of it, the smell; heard(): the crackle of a Shock Stick two streets away; persona().
  the others  onlookers(): friends scream at whoever has the panel, the brave shout for the guard, children cry, the squeamish turn
              away and are sick - a crime seen ("torture"); bitten(): whoever has their hands on the plate as it goes off.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..life.memory import GAME_DAY, GAME_HOUR
from . import display_lines as DL
from . import situation as SIT
from . import trauma as TR

TORTURE = "torture"
SEE = 16.0                                    # m from which people take it in

# mode -> as ai/display_mind.py MODES: (label, struggle, sag, eyes, line key, (seconds between lines), gaze policy)
MODES = {
    "seized": ("rigid with the current", 1.0, 0.0, 1.0, None, None, None),
    "volt_spent": ("hanging from the cuffs", 0.0, 0.85, 0.3, "volt_spent", (2.6, 4.6), None),
    "volt_brace": ("bracing for the next jolt", 0.2, 0.0, 0.12, "volt_brace", (2.4, 4.4), None),
    "volt_beg": ("begging for the current to stop", 0.2, 0.1, 1.0, "volt_beg", (2.4, 4.0), "captor_visitor"),
    "volt_bargain": ("offering anything to make it stop", 0.12, 0.1, 1.0, "volt_bargain", (3.0, 5.0), "captor_visitor"),
    "volt_rage": ("spitting at whoever does this", 0.7, 0.0, 1.0, "volt_rage", (3.2, 5.6), "captor"),
    "volt_call": ("screaming for help", 0.5, 0.0, 1.0, "volt_call", (2.6, 4.4), "far"),
    "volt_pray": ("praying through the current", 0.05, 0.3, 0.0, "volt_pray", (3.4, 6.0), None),
    "volt_panic": ("out of their mind with fear", 1.0, 0.0, 1.0, "volt_panic", (2.0, 3.4), "dart"),
    "volt_broken": ("past speaking", 0.0, 1.0, 0.45, "volt_broken", (8.0, 14.0), None),
}
KEEP = {"volt_spent": (1.4, 3.0), "volt_brace": (1.6, 3.0), "volt_beg": (3.0, 6.0), "volt_bargain": (3.0, 5.0), "volt_rage": (2.6, 5.0), "volt_call": (3.0, 6.0),
        "volt_pray": (3.5, 6.5), "volt_panic": (2.4, 4.6), "volt_broken": (5.0, 9.0)}


def _dm():
    from . import display_mind as DM
    return DM


def _gp():
    from . import gunpoint as GP
    return GP


def _vo():
    from ..sim import voltage as VO
    return VO


def known(mgr, n, by):
    return _dm()._known(mgr, n, by)


def _where(n):
    return [round(x) for x in n.pos]


# ------------------------------------------------------------------------------------------------- the jolt
def jolted(mgr, n, d, rt, j, src, now):
    """One jolt felt (ai/display_mind.py on_touch).  j: sim/voltage.py jolt()'s: p how strong, d and c how long, ev what came of it,
    early sooner than they thought, came the dread they were in, heart how much of it went through that, iv the interval."""
    DM = _dm()
    el = rt.get("el")
    if el is None:
        return
    ev, p, m, e = j["ev"], j["p"], n.mind, n.mind.emotions
    s, t = n.stats, n.tags
    will, cour = s.get("willpower", 0.5), s.get("courage", 0.5)
    man = _vo().human(n)
    where = _where(n)
    if j["out"]:
        if "back" not in ev:
            TR.bump(n, "shocked", src, 0.02 + 0.03 * p, now)
            if "up" in ev:
                DM._queue(rt, "volt_woke", now, within=6.0)
            return
    rt["sj"], rt["fl"], rt["flinch_t"] = 1.0, 1.0, now
    DM.force_mode(n, "seized", j["d"] + j["c"] + 0.1, now)
    first = el["n"] <= 1 and _flag(d, "volt1")
    # felt: the fear grows with every one of them; the anger wears thin; hope goes
    k = p * (0.6 + 0.4 * min(1.5, j["d"]))
    m.approach("fear", min(1.0, 0.4 + 0.6 * p + 0.15 * el["dose"]), 0.10 + 0.12 * k + (0.08 if j["early"] else 0.0), src, "the current - it goes right through me", None, now)
    m.approach("anger", max(0.0, 0.5 + 0.5 * cour - 0.55 * el["dose"]), 0.07, src, "they're doing this to me on purpose", None, now)
    m.approach("discomfort", min(1.0, 0.4 + 0.6 * p), 0.25, src, "every muscle in me locks", None, now)
    if el["n"] > 4:
        m.approach("sadness", min(0.9, 0.25 + 0.05 * el["n"]), 0.05 * (1.4 - will), src, "I can't make it stop", None, now)
    if j["came"] < 0.3:
        m.feel("surprise", 0.3 if el["n"] > 1 else 0.8, src, "it came out of nowhere", None, now)
    cap = SIT.record(n)
    cap["tries"] = round(cap.get("tries", 0) + 0.12 * p * (1.4 - will), 2)
    TR.bump(n, "shocked", src, (0.02 + 0.05 * p) * (1.35 - 0.5 * will), now)
    TR.bump(n, "display", src, 0.02 + 0.03 * p, now)
    wf = n.d.setdefault("wfear", {})
    wf["shockstick"] = round(min(0.95, float(wf.get("shockstick", 0.0)) + 0.03 * p), 3)
    n.d["wfear_t"] = round(now, 1)
    # heard
    if now - rt.get("cried", -1e9) > 9.0:
        rt["cried"] = now
        mgr.hear_noise(n.pos, 0.9, "scream", n.id)
    if not _broken_off(mgr, n, rt, now) and DM._can_say(rt, now, 1.3) and random.random() < 0.85:
        DM._say(mgr, n, rt, DL.pick(mgr, "volt_lock", n), now)
    # said when it lets go of them: the strongest thing that has just happened
    key = None
    if "back" in ev:
        key = "volt_back"
    elif "arr" in ev and now - rt.get("arr_said", -1e9) > 20.0 and random.random() < 0.7:
        key, rt["arr_said"] = "volt_arr", now
    elif "wet" in ev:
        key = "volt_wet"
    elif first:
        key = "volt_first"
    elif j["early"] and random.random() < 0.6:
        key = "volt_early"
    if key and "ko" not in ev and "fit" not in ev and "stop" not in ev:
        rt["volt_say"] = [key, now + j["d"] + j["c"] + 0.25]
    _things(mgr, n, d, rt, el, j, ev, src, where, man, now)
    _remembered(mgr, n, d, el, src, where, now)
    try:
        onlookers(mgr, n, d, el, p, src, now)
    except Exception:
        errors.report("people who see somebody shocked", who=n.id)


def _flag(d, key):
    return _dm()._flag(d, key)


def _broken_off(mgr, n, rt, now):
    """In the middle of a word: what they had got out of it, and then only the noise the current makes of a voice."""
    tx = n.speech
    if not tx or len(tx) < 8 or tx.endswith("-!") or not 0.05 < now - n.speech_t < 2.6:
        return False
    k = int((now - n.speech_t) * 15.0) + 2
    if k >= len(tx) - 2:
        return False
    said = tx[:k].rstrip(" .,!?-")
    if not said:
        return False
    _dm()._say(mgr, n, rt, "%s- %s" % (said, DL.pick(mgr, "volt_cut", n)), now)
    return True


def _things(mgr, n, d, rt, el, j, ev, src, where, man, now):
    """What it did in there, as they make it out themselves."""
    m = n.mind
    if "arr" in ev:
        m.feel("fear", 0.35, src, "my heart is stumbling", None, now)
        if _flag(d, "volt_arr"):
            m.think(now, "It skipped. My heart skipped.")
    if "back" in ev:
        m.feel("fear", 0.6, src, "my heart had stopped", None, now)
        m.remember(now, "uncanny", "My heart stopped in the light - there was nothing at all - and then the current tore me back", src, where, -0.95, 1.0,
                   tags=["captive", "display", "shock", "death"])
        TR.bump(n, "shocked", src, 0.2, now)
    if "wet" in ev:
        m.feel("shame", 0.55 + 0.3 * n.values.get("modesty", 0.5), src, "I couldn't hold it - I've wet myself", None, now)
        m.feel("embarrassment", 0.6, src, "everybody can see that I've wet myself", None, now)
    if "bit" in ev:
        m.think(now, "Blood. I've bitten through my tongue.")
    v = _vo().volts(n) or {}
    burnt = max(v.get("cuff") or [0.0])
    if burnt > 0.45 and _flag(d, "volt_burn"):
        rt.setdefault("volt_say", ["volt_burn", now + j["d"] + j["c"] + 0.3])
        m.feel("disgust", 0.3, src, "I can smell my own skin burning", None, now)
    if man and max((n.body.nerves or {"": 0.0}).values()) > 0.35 and _flag(d, "volt_hands"):
        rt.setdefault("volt_say", ["volt_hands", now + j["d"] + j["c"] + 0.4])
        m.think(now, "I can't feel my fingers.")
    if el["n"] in (10, 25, 50, 100, 200):
        m.think(now, "%d. That was %s." % (el["n"], "the tenth" if el["n"] == 10 else "number %d" % el["n"]))


def _remembered(mgr, n, d, el, src, where, now):
    """One memory of all of it, that grows with it."""
    m = n.mind
    rec = m.mem.get(d.get("vm")) if d.get("vm") else None
    if rec is None:
        rec = m.remember(now, "captive", "The cuffs of the light sent a current through me - in at one hand and out at the other, and every muscle locked", src, where,
                         -0.9, 0.95, tags=["captive", "display", "shock", "pain"])
        d["vm"] = rec["id"]
        return
    if el["n"] in (3, 8, 20, 40, 80, 160, 320) or el["n"] % 500 == 0:
        rec["text"] = "The light ran its current through me again and again%s - %d times and more%s" % (
            (", %s let it" % mgr.name_of(src)) if src else "", el["n"], _what(_vo().volts(n), " - ", d))
        rec["t"] = round(now, 1)


def _what(v, lead, d):
    """... the worst of it, in their words."""
    if v is None:
        return ""
    if v["stops"]:
        return lead + "my heart stopped, and it shocked me back"
    if v["fits"]:
        return lead + "until my body thrashed by itself and I wasn't there any more"
    if v["outs"]:
        return lead + "until I passed out"
    if max(v["cuff"]) > 0.5:
        return lead + "it burnt right into my skin under the cuffs"
    return lead + "I counted, and then I couldn't count any more"


# ------------------------------------------------------------------------------------------------- between them
def mode(mgr, n, rt, now):
    """What they do between two jolts (ai/display_mind.py step asks as often as it chooses a mode): None once it is over."""
    el = rt.get("el")
    if el is None:
        return None
    last = el["last"]
    on = rt.get("shock_t") is not None or rt.get("hand") is not None
    if last is None or now - last > (30.0 if on else 9.0 + 14.0 * min(1.0, el["dose"])):
        return None
    since = now - el["until"]
    dose = el["dose"]
    if since < 0.0:
        return "seized"
    m, t, s = n.mind, n.tags, n.stats
    e, g = m.emotions, t.get
    F, Ag = e.get("fear", 0.0), e.get("anger", 0.0)
    will, cour = s.get("willpower", 0.5), s.get("courage", 0.5)
    tough = 0.5 * will + 0.5 * cour
    hope = SIT.state(n).get("hope", 1.0)
    much = min(1.0, el["n"] / 40.0)
    cap = rt.get("cap_d")
    near = cap is not None and cap < 14.0
    vis, kin = rt.get("visitor"), rt.get("kin")
    old = rt.get("mode")
    sc = {
        "volt_spent": 0.5 + dose * 0.7 + el["br"] * 0.7 - since * 0.35 + (0.2 if n.age > 55 else 0.0) - tough * 0.2,
        "volt_brace": el["dread"] * (0.9 + 0.5 * el["sure"]) + g("disciplined", 0) * 0.2 - 0.1,
        "volt_beg": 0.35 + F * 0.4 + (1.0 - tough) * 0.6 + min(0.3, dose * 0.4) - g("proud", 0) * 0.35 + (0.25 if near else 0.1 if vis else -0.35),
        "volt_bargain": (0.25 + g("greedy", 0) * 0.3 + g("wealthy", 0) * 0.3 + F * 0.3 + much * 0.2 - g("proud", 0) * 0.2) if near or vis else -1.0,
        "volt_rage": Ag * 0.8 + tough * 0.8 + (g("proud", 0) + g("rebellious", 0) + g("aggressive", 0)) * 0.3 - dose * 1.0 - much * 0.6 - F * 0.2,
        "volt_call": 0.3 + F * 0.35 + (0.4 if kin else 0.0) + (0.25 if rt.get("far") or vis else 0.0) + (0.25 if not near else -0.1) - hope_gone(hope) * 0.5 - dose * 0.3,
        "volt_pray": g("pious", 0) * 1.0 + g("spiritual", 0) * 0.4 + F * 0.15 + much * 0.1 - 0.1,
        "volt_panic": F * 0.7 + g("anxious", 0) * 0.5 + (1.0 - s.get("self_control", 0.5)) * 0.4 - g("calm", 0) * 0.4 - dose * 0.45 - much * 0.3,
        "volt_broken": (dose - 0.55) * 1.1 + much * 0.7 + hope_gone(hope) * 0.7 - will * 0.75,
    }
    for k in sc:
        if sc[k] > -1.0:
            sc[k] += random.uniform(0.0, 0.22) + (0.12 if k == old else 0.0)
            if k != old and now - (rt.get("did") or {}).get(k, -1e9) < 12.0:
                sc[k] -= 0.2                                      # (not the same two over and over)
    best = max(sc, key=sc.get)
    if best != "volt_spent" and since < 0.7 + 1.2 * dose:
        best = "volt_spent"                                       # (no breath for anything else yet)
    return best


def hope_gone(h):
    return clamp((0.6 - h) / 0.6)


def hold(m):
    """How long a mode of these lasts before they think again."""
    a, b = KEEP.get(m, (1.0, 2.0))
    return random.uniform(a, b)


def tick(mgr, n, rt, now):
    """Each tick of somebody held (ai/display_mind.py step): what had to wait until the current let go of them, and the beat of it."""
    el = rt.get("el")
    if el is None:
        return
    DM = _dm()
    q = rt.get("volt_say")
    if q and now >= q[1]:
        if DM._can_say(rt, now, 0.7) or now > q[1] + 3.0:
            rt["volt_say"] = None
            if now <= q[1] + 3.0:
                DM._say(mgr, n, rt, DL.pick(mgr, q[0], n), now)
    if el["last"] is None:
        return
    # it is late: has it stopped?
    beat = el["beat"]
    if beat and el["sure"] > 0.5 and rt.get("volt_pl") is None:
        late = now - el["last"] - beat
        if late > max(1.5, 0.5 * beat) and el.get("late") != el["n"]:
            el["late"] = el["n"]
            if DM._can_say(rt, now, 1.2):
                DM._say(mgr, n, rt, DL.pick(mgr, "volt_late", n), now)
            n.mind.think(now, "It should have come by now.")
            n.mind.feel("anxiety", 0.3, None, "I don't know when the next one comes", None, now)
    # they hear it climb: whatever they were at, they brace
    if rt.get("volt_pl") is not None and rt.get("mode") not in ("seized", "volt_brace", "volt_broken", "limp") and now - el["until"] > 0.4 and el["n"] > 0:
        DM.force_mode(n, "volt_brace", 1.2, now)
    fit = el["fit"]
    if fit is None and el.get("_fit"):
        el["_fit"] = False
        rt["volt_say"] = ["volt_after_fit", now + 14.0]
    elif fit is not None:
        el["_fit"] = True


def line(mgr, n, rt, m, now):
    """The line of a mode (ai/display_mind.py _mode_line): (key, names, kind of shout) - or None for the plain one."""
    el = rt.get("el") or {}
    if m == "volt_call":
        kin = rt.get("kin")
        if kin and random.random() < 0.6:
            return "volt_kin", {"rel": _dm().rel_word(n, kin[0], mgr), "name": mgr.name_of(kin[0])}, "help"
        return "volt_call", {}, "help"
    if m == "volt_brace" and el.get("sure", 0.0) > 0.7 and random.random() < 0.4 and (el.get("beat") or 0) >= 2.0:
        b = int(round(el["beat"]))
        return "volt_count", {"secs": _NUM.get(b, b), "a": _NUM.get(max(1, b - 2), b - 2), "b": _NUM.get(max(1, b - 1), b - 1)}, None
    return None


_NUM = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}


# ------------------------------------------------------------------------------------------------- the settings
def on_cfg(mgr, n, rt, old, new, src, seen, by, lines, now):
    """The power or the interval of it changed (ai/display_mind.py on_cfg_change): felt, and said."""
    from ..sim import display_cfg as DC
    m, el = n.mind, rt.get("el")
    a, b = DC.SHOCK_S.get(old["shock"], 0.0), DC.SHOCK_S.get(new["shock"], 0.0)
    dv = new["volt"] - old["volt"]
    if el is None or el["n"] == 0:
        return
    if a and b and b < a:
        m.feel("fear", 0.3, src, "it comes faster now", None, now)
        lines.insert(0, "volt_faster")
    elif a and b and b > a:
        m.feel("joy", 0.08, None, "there is more time between them", None, now)
        lines.insert(0, "volt_slower")
    if abs(dv) >= 0.08 and (b or now - (el["last"] or -1e9) < 60.0):
        if dv > 0:
            m.feel("fear", 0.2 + 0.5 * dv, src, "they've turned the current up", None, now)
            m.feel("anger", 0.15, src, "they've turned the current up", None, now)
            if seen:
                m.adjust(by, like=-0.06, trust=-0.05, fear=0.08)
            lines.insert(0, "volt_up")
        else:
            m.feel("joy", 0.1, None, "they've turned the current down", None, now)
            lines.insert(0, "volt_down")


# ------------------------------------------------------------------------------------------------- a mouth that won't obey
TWO = ("th", "sh", "ch", "wh", "st", "pl", "br", "gr", "tr", "fr", "sp")


def shake(n, now):
    """0..1: how badly their mouth obeys them."""
    el = (getattr(n, "disp_rt", None) or {}).get("el")
    k = 0.0
    if el is not None:
        k = max(0.75 * el["tr"], 0.6 * el["dose"], 0.5 * el["dread"] * (el["n"] > 0))
    v = n.d.get("volts")
    if isinstance(v, dict) and v.get("ok") is True and v["stam"] > 0.05:
        e = n.mind.emotions
        k = max(k, v["stam"] * (0.45 + 0.55 * max(e.get("fear", 0.0), e.get("anxiety", 0.0), n.mind.stress)))
    return clamp(k)


def voiced(n, text, now):
    """What comes out of it (NPCManager.say, for whoever has been through it)."""
    k = shake(n, now)
    if k < 0.16 or not text or text[0] == "." or text.endswith("-!") or "-!" in text[:9]:
        return text
    words, out, left = text.split(" "), [], 1 + int(5 * k)
    for i, w in enumerate(words):
        c = w.lstrip("\"'(")
        if left and len(c) > 2 and c[0].isalpha() and "-" not in c and random.random() < 0.12 + 0.5 * k:
            a = c[:2] if c[:2].lower() in TWO and random.random() < 0.6 else c[0]
            w = w[:len(w) - len(c)] + a + "-" + ((a.lower() + "-") if random.random() < k * 0.6 else "") + (c if c[0] == "I" else c[0].lower() + c[1:])
            left -= 1
        if k > 0.5 and i < len(words) - 1 and w[-1:].isalnum() and random.random() < (k - 0.4) * 0.35:
            w += "..."
        out.append(w)
    return " ".join(out)


# ------------------------------------------------------------------------------------------------- the others
STAND = {                                                        # how somebody takes it: (poses, how likely they say something)
    "close": (("pleadfor", "shout", "callout", "shake"), 0.9), "close_child": (("sob", "cower"), 1.0), "brave": (("shout", "protest", "callout"), 0.6),
    "afraid": (("gasp", "shake", "away", "ears"), 0.4), "curious": (("gasp", "stare", "peek"), 0.4), "pious": (("pray", "gasp"), 0.5),
    "shy": (("gasp", "ears", "shake"), 0.35), "child": (("ears", "sob", "cower"), 0.7)}


def onlookers(mgr, held, d, el, p, by, now):
    """Everybody who sees (or stands close enough to hear) a jolt go through somebody held."""
    DM, GP = _dm(), _gp()
    pid = mgr.s.player.id
    saw, spoke = [], 0
    for o in list(mgr.active.values()):
        if o is held or not o.alive or o.sleeping or o.body.unconscious:
            continue
        q = math.dist(o.pos, held.pos)
        if q > SEE:
            continue
        sees = (o.d.get("aware") or {}).get(held.id, 0.0)
        if o.d.get("display"):
            if sees > 0.3 or q < 9.0:
                _the_next_one(mgr, o, held, p, now)
            continue
        if o.d.get("species") or o.d.get("android") or o.d.get("ahold") or o.d.get("tether") or o.d.get("beam") or o.d.get("breeder") or sees < 0.35 and q > 6.0:
            continue
        rec = el["ow"].setdefault(o.id, [0, -1e9, -1e9])
        rec[0] += 1
        if now - rec[1] < 2.2:
            continue
        rec[1] = now
        cat = DM._witness_cat(o, held.id, mgr)
        used = 1.0 / (1.0 + 0.12 * rec[0])
        m, t, name = o.mind, o.tags, mgr.name_of(held.id)
        cour = o.stats.get("courage", 0.5)
        near = clamp(1.25 - q / SEE)
        if sees >= 0.35:
            saw.append(o)
            m.feel("fear", (0.12 + 0.3 * p) * (1.3 - cour) * near * used, by, "they're running a current through %s" % name, None, now)
            if cat in ("close", "close_child"):
                m.feel("sadness", 0.35 * used, held.id, "%s is screaming, and I can't stop it" % name, None, now)
            if cat in ("close", "brave", "pious") or t.get("kind", 0) > 0.4:
                m.feel("anger", (0.1 + 0.25 * p) * used * (0.6 + cour), by, "that is torture", None, now)
            if t.get("aggressive", 0) + t.get("rude", 0) > 1.0 and t.get("kind", 0) < 0.2 and cat not in ("close", "close_child"):
                m.feel("curiosity", 0.15, None, "look at them jump", None, now)
            if by and rec[0] in (1, 8, 30):
                DM._adj(m, by, like=-0.15 - 0.3 * p * (cat in ("close", "close_child", "brave")), trust=-0.2, fear=0.12)
            ds = o.d.get("display_seen")
            if isinstance(ds, dict) and isinstance(ds.get(held.id), list):
                ds[held.id][0] = round(now, 1)                      # (what they saw is not over yet)
            if o.age >= 16 and rec[0] == 3 and (cat in ("close", "brave") or t.get("kind", 0) > 0.6) and by:
                o.d.setdefault("promised", {})[held.id] = round(now, 1)      # (they have made up their mind to do something about it)
        else:
            m.feel("anxiety", 0.12 * p * near * used, None, "somebody is screaming in that light", None, now)
        if not GP._can(o) or GP._busy(mgr, o):
            continue
        o.look, o.look_t = ("ent", held.id), now
        poses, talk = STAND.get(cat, STAND["afraid"])
        squeam = o.stats.get("courage", 0.5) < 0.42 and cat not in ("close", "brave", "child", "close_child")
        if random.random() < 0.75 * (0.4 + 0.6 * used):
            pose = random.choice(poses)
            if squeam and rec[0] > 2 and random.random() < 0.12:
                pose = "retchy"
            if pose == "retchy":
                mgr.s.app.broadcast({"t": "fx", "kind": "vomit", "id": o.id, "pos": [round(v, 2) for v in o.pos]})
                m.feel("disgust", 0.4, None, "I'm going to be sick", None, now)
            else:
                GP.overlay(o, pose, random.uniform(1.2, 2.2), clamp(0.4 + 0.5 * p), now)
        if spoke < 2 and o.age >= 4 and now - rec[2] > 7.0 and random.random() < talk * (0.35 + 0.65 * used) and not o.speech:
            rec[2] = now
            spoke += 1
            tx = DL.pick(mgr, "volt_seen", o, cat=cat, name=name, rel=DM.rel_word(o, held.id, mgr))
            if cat in ("close", "brave", "close_child"):
                mgr.shout(o, tx, "shout")
                rt = getattr(held, "disp_rt", None)
                if rt is not None:
                    rt.setdefault("watchers", {}).setdefault(o.id, [now, now, False])[2] = True
            else:
                mgr.say(o, tx)
        if o.age < 14 and rec[0] >= 2 and random.random() < 0.35:
            br = mgr.brains.get(o.id)
            if br is not None:
                br.interrupt = br.interrupt or "noise"              # (children: away from here)
    if len(el["ow"]) > 40:
        for k in sorted(el["ow"], key=lambda k: el["ow"][k][1])[:12]:
            el["ow"].pop(k, None)
    # seen: a crime (and the guard's business) - once in a while, not for every jolt
    if by == pid and saw and now - el.get("crime", -1e9) > 45.0:
        el["crime"] = now
        mgr.witness(held.pos, TORTURE, by, held.id)


def _the_next_one(mgr, o, held, p, now):
    """Another one of the held, who can see and hear it, and knows what those cuffs are."""
    rt = getattr(o, "disp_rt", None)
    if rt is None or o.body.unconscious:
        return
    m = o.mind
    m.approach("fear", 0.55 + 0.35 * p, 0.12, None, "I'm next - it will be me next", None, now)
    rt["flinch_t"], rt["fl"] = now, 0.7
    if now - rt.get("fellow_t", -1e9) > 9.0 and _dm()._can_say(rt, now, 2.0) and rt.get("el") is None:
        rt["fellow_t"] = now
        _dm()._say(mgr, o, rt, DL.pick(mgr, "volt_next", o), now)


def bitten(mgr, o, held, p, now):
    """Their hands are on the plate as it goes off (sim/voltage.py): some of it is theirs."""
    from ..sim import struck as STRUCK
    part = random.choice(("r_hand", "l_hand"))
    b = o.body
    ev = b.hit(part, 0.7, "shock", None, mgr.rng, now=now, face=0, u=0.5, v=0.55, shk=0.3 + 0.4 * p)
    lr = b.last_react or {}
    dx, dz = o.pos[0] - held.pos[0], o.pos[2] - held.pos[2]
    l = math.hypot(dx, dz) or 1.0
    STRUCK.land(mgr, o.id, None, {"dt": "shock", "sev": lr.get("sev", 0.5), "part": part, "react": lr.get("r", "convulse"), "events": ev, "warch": "stand",
                                  "wdesc": "the light around that plate"}, now, (dx / l, dz / l), via=True)
    mgr.s.app.broadcast({"t": "fx", "kind": "arc", "from": [round(held.pos[0] + 0.45 * dx / l, 2), round(held.pos[1] + 0.35, 2), round(held.pos[2] + 0.45 * dz / l, 2)],
                         "to": [round(o.pos[0] - 0.3 * dx / l, 2), round(o.pos[1] + 0.75, 2), round(o.pos[2] - 0.3 * dz / l, 2)]})
    if o.age >= 6:
        mgr.say(o, DL.pick(mgr, "volt_bitten", o))
    if o.stats.get("courage", 0.5) < 0.55 and random.random() < 0.5:
        o.d["free_gaveup"] = round(now, 1)                         # (nobody puts their hand back in that who doesn't have to)
        br = mgr.brains.get(o.id)
        if br is not None:
            br.interrupt = "attacked"


# ------------------------------------------------------------------------------------------------- the sound of it
def heard(mgr, n, nz, lvl, now):
    """A crackle (the noise "zap": a stand, a Shock Stick): nothing much to most; to somebody who has had it through them it is
    all there again."""
    d = n.d
    if d.get("species") or nz.src == n.id or n.sleeping:
        return
    v = d.get("volts")
    st = v["st"] if isinstance(v, dict) and v.get("ok") is True else 0.0
    k = max(st, 0.75 * float((d.get("wfear") or {}).get("shockstick", 0.0)))
    GP = _gp()
    if k < 0.1:
        if lvl > 0.25 and n.age > 5 and GP._saw(n, "zap", now, 90.0):
            n.mind.approach("curiosity" if n.tags.get("curious", 0) > 0.4 else "anxiety", 0.2, 0.3, None, "something crackles over there", nz.pos, now)
        return
    if not GP._saw(n, "zapped", now, 3.0):
        return
    m = n.mind
    s = clamp(lvl * 1.5) * k * (1.35 - 0.6 * n.stats.get("willpower", 0.5))
    m.approach("fear", min(0.95, 0.3 + s), 0.12 + 0.3 * s, (nz.data or {}).get("by"), "that crackle - I know that crackle", None, now)
    m.approach("anxiety", min(0.95, 0.35 + s), 0.15, None, "that crackle - I know that crackle", None, now)
    if s > 0.12 and GP._can(n) and not GP._busy(mgr, n):
        GP.overlay(n, "cower" if s > 0.5 else random.choice(("ears", "jolt", "shake")) if s > 0.25 else "jolt", 0.8 + 1.8 * s, clamp(0.3 + s), now)
        if s > 0.3 and n.age >= 6 and not n.speech and GP._saw(n, "zapsaid", now, 25.0):
            mgr.say(n, DL.pick(mgr, "volt_heard", n))
    if s > 0.35:
        m.think(now, "My wrists. I can feel it in my wrists.")


# ------------------------------------------------------------------------------------------------- let go, and after
def let_go(mgr, n, el, k, since, now):
    """Out of the field, and it has run through them in there (sim/voltage.py let_go): what they will remember of it."""
    m, v = n.mind, _vo().volts(n)
    od = n.d.get("display_off") or {}
    src = od.get("by")
    txt = "In that light they ran a current through me %s%s" % (_times(el["n"]), _what(v, " - ", {}))
    m.remember(now, "captive", txt, src, _where(n), -0.95, 1.0, tags=["captive", "display", "shock", "pain"])
    sev = clamp(0.1 + 0.012 * el["n"] + 0.3 * min(1.0, el["dose"]) + 0.2 * (v or {}).get("worst", 0.5), 0.0, 0.75)
    TR.add(n, "shocked", src, sev, now, cue="the current")
    m.feel("fear", 0.2 + 0.3 * k, src, "it's still in me", None, now)


def _times(n):
    return "once" if n == 1 else "twice" if n == 2 else "%d times" % n if n < 60 else "more often than I could count"


def after(mgr, n, now):
    """Every few seconds of the world, for whoever carries it with them and is out of it (DisplayStands._trauma_step)."""
    v = _vo().volts(n)
    if v is None or n.d.get("display") or not n.alive or n.sleeping or n.body.unconscious or n.d.get("species"):
        return
    GP = _gp()
    if not GP._can(n) or GP._busy(mgr, n):
        return
    st, m = v["st"], n.mind
    since = now - float(v.get("t") or -1e9)
    r = random.random
    # the beat of it goes on in them for a while
    if st > 0.15 and v.get("beat") and since < 2.5 * GAME_HOUR and r() < 0.35 * st + 0.1:
        GP.overlay(n, "jolt", 0.7, clamp(0.3 + st), now)
        if r() < 0.25:
            m.think(now, "Now. - No. No, it's over.")
        return
    calm = n.speech is None and not n.sitting
    if (since < 2.0 * GAME_DAY and r() < 0.035 * (0.4 + st)) and calm:
        GP.overlay(n, random.choice(("rub", "rub", "nervous", "shake")), random.uniform(1.6, 3.0), 0.4, now)
        if r() < 0.4:
            m.think(now, random.choice(("My wrists still burn.", "I can still smell it.", "It's still in my hands.", "My jaw aches from it.")))
    # hands that open by themselves
    num = n.body.nerves or {}
    hand = max(num.get("l_hand", 0.0), num.get("r_hand", 0.0))
    if n.held and hand > 0.22 and r() < 0.02 * hand and not n.d.get("android"):
        cur = getattr(mgr.brains.get(n.id), "current", None)
        if cur is None or cur.group not in ("combat", "safety"):
            mgr._drop_held(n, "spasm")
            m.feel("embarrassment", 0.2, None, "my hands just let go", None, now)
            if n.speech is None:
                mgr.say(n, DL.pick(mgr, "volt_drop", n))


def persona(n, ctx):
    """For the language model: what is left of it ("" when nothing is)."""
    v = n.d.get("volts")
    if not isinstance(v, dict) or v.get("ok") is not True or n.d.get("display"):
        return ""
    num, out = n.body.nerves or {}, []
    if max(num.values(), default=0.0) > 0.15:
        out.append("your hands and feet are numb and shake")
    if v["stam"] > 0.15:
        out.append("you stammer when you are upset")
    if v["st"] > 0.15:
        out.append("you flinch at any crackle, buzz or spark")
    if max(v["cuff"]) > 0.3:
        out.append("your wrists and ankles carry burns where the cuffs were")
    if v["hair"] > 0.3:
        out.append("your hair is singed")
    if not out:
        return ""
    return " A current was run through you in that light, %s%s. Since then %s." % (_times(int(v["n"])), ", until your heart stopped" if v["stops"] else "", ", ".join(out))


def persona_held(n, rt, now):
    """... and while it is going on (ai/display_mind.py persona_clause)."""
    el = (rt or {}).get("el")
    if el is None or not el["n"]:
        return ""
    beat = el["beat"]
    out = " The cuffs run a current through you%s: %s so far, the last one %s. Every muscle locks when it comes and you cannot speak while it runs." % (
        " about every %d seconds" % round(beat) if beat and el["sure"] > 0.4 and rt.get("shock_t") is not None else "", _times(el["n"]),
        "just now" if now - el["last"] < 8.0 else "a little while ago")
    if el["dose"] > 0.7:
        out += " You are at the end of your strength: a few broken words are all you can manage."
    elif el["dose"] > 0.3 or el["tr"] > 0.3:
        out += " You are shaking, out of breath, and your words come in pieces."
    if el["dread"] > 0.5:
        out += " The next one is about to come."
    if now < el["arr"]:
        out += " Your heart is stumbling."
    if el["wet"] > 0.3:
        out += " You have wet yourself, and you are ashamed of it."
    return out

