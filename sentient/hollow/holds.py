"""The Hollow's mobile holds: the Tow Tether and the Thrall Crown (docs/hollow.md; the design's 7.1 and 7.6).

The Tow Tether is the Hollow's collar: a clamp of black chitin round the throat with a glowing green seam, and a cord of
ribbed sinew segments to a hooked grip in its holder's claw.  Awake on it she is led (Tethered: she comes along, pleads,
digs her heels in, panics or fights - by who she is, how she feels, how tired she is and how long it has gone on, as on
the NPC Collar's chain).  Past the cord's length she is dragged the way it runs (round the corner it is caught on, back
through the door her holder went through: along the holder's own trail, never through a wall) and never more than
CLAMP_SLACK past it, however fast the holder walks.  Out cold or limp, the cord stiffens and a pale grav-field carries her
behind its back ("sling").  She comes round slung, and once she has been awake a while she is set down and led.  The
holder dead, felled or gone from the world: the cord falls slack and her own mind decides what comes next.

The Thrall Crown is their mind-control helmet: chitin spines gripping the skull, three needle-cables into the spine.
Under it her body walks with a puppet's steady pace wherever the hive wants it: a Labor Loom's seat or a place on the Lumen
Dynamo's wheel (devices.put takes over there and the crown stays on), the Nutrient Vine when she is hungry or thirsty,
or a spot of the hive to stand and wait.  She can only whisper.  Her own will goes on underneath and grows with her
willpower, anger, grief and the time she has worn it.  When it outgrows the crown's grip she breaks through for a
moment (freezes, staggers, whispers a plea, claws at the crown or bolts for the gate) until a pulse seizes her again
(pain in the head, will knocked back, the grip a little tighter).  The grip weakens as the hive's power fails and its
chord falters.  With the power gone or the Cantor dead the crown goes slack and falls off.

Interface (manager.py, devices.py and hooks.py call these; nothing here raises out of a public call):
    tether_on(H, n, holder, sling=None)      the clamp on her throat, its cord in holder's claw (or the player's hand)
    tether_off(H, n, why, by=None)           freed, rescued, holder_dead, holder_down, holder_gone, broke_free;
                                              quietly: device, intake, pen, crown, capture, admin, death, transfer,
                                              stand (the gallery's), ufo (aboard a harrow-ship)
    crown_on(H, n, hive, by)                 the crown clamped on
    crown_off(H, n, why, by=None, conn=None) prised (a rescuer: she convulses), power / cantor (it goes slack);
                                              gently: released, bound (with her device's release or the session
                                              clock's bound: no prise, no scar, no alarm of its own);
                                              quietly: device (the hive takes it off to put her elsewhere), capture,
                                              admin, death
    on_activate(H, n)                        she came into the world: her hold's action resumed
    step(H, dt)                              every tick, after the people moved: slings carried, the led clamped,
                                              holders checked, crowns pulsing and losing their grip, flashbacks
    update_carried(H, n, dt, gh, now)        the whole update of someone carried (a ship's beam, a tether's sling)
    candidates(br, ctx, n, out, add, sch)    the brain's candidates for a tethered or crowned person (exclusive)
    free(H, n, by, conn=None)                a rescuer breaks the cord / prises the crown off; returns a notice
    free_label(n), mode_words(n), describe(H, n), persona_clause(n, ctx)    the NPC menu, F6, the language model
    holder_of(n), led_by(H, holder), drag_of(H, holder), tug(H, n, pull=1.0)  for the alien minds leading someone
    crown_task(H, n, task, hold=None), pulse(H, n, why="will")              the hive's orders to a crown; a punishment

Records (saved with her): n.d["tether"] = {"by", "t", "len", "sling", "hive", "m"};
n.d["crown"] = {"hive", "by", "t", "grip", "g0", "task", "will", "pulse", "n"}; the lasting harm in
n.d["hollow_scar"] = {"sev", "t", "hive", "kinds", "fl", "nm"}.  The runtime (never saved): n.tow_rt, n.crown_rt.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..ai import actions as A
from ..ai import nav
from ..ai import rating as R
from ..items import items as I
from ..items import clothing as C
from ..life.memory import GAME_HOUR, GAME_DAY
from ..life.mind import appraise_touch
from ..world import blocks as B
from . import target_ok, takeable, is_hollow
from . import kindspec as KS
from . import route as ROUTE

TETHER_LEN = 4.2        # the cord, clamp to claw (metres)
CLAMP_SLACK = 1.2       # past its length plus this she is pulled along, whatever she is doing
SNAP_FAR = 12.0         # further than this along the cord (the holder jumped, she was stuck): brought to it at once
HOLDER_WAIT = 4.0       # real seconds a holder may be missing just after she came into the world (activated after her)
GO_WITH_R = 80.0        # her holder left the world: this far from the player she goes with it (else the cord falls slack)
SLING_BACK = 1.0        # slung: this far behind the holder's back ...
SLING_UP = 1.1          # ... and this high above its feet (the browser reclines her there)
SLING_NEAR = 0.45       # ... close behind it where there is no more room
WAKE_LEAD = 8.0         # real seconds awake in the sling before she is set down and led
TRAIL_STEP = 0.35       # the holder's trail: a point every this many metres it walks ...
TRAIL_MAX = 64          # ... up to this many points (some twenty metres)
SCAN_S = 2.0            # real seconds between two looks through the world for tethers and crowns
CROWN_PACE = 1.35       # the crown walks her at this steady pace (m/s): no hesitation, no hurry
GRIP0 = 0.85            # a crown's grip when it clamps on
PULSE_S = 1.5           # a pulse fades over this long (real seconds; the snapshot's crown[1])
SCREAM_P = 0.3          # a scream through a factory hive's nerves: a crowned woman who hears it slips her crown this often
SCREAM_S = 30.0         # ... clock seconds it is in the air
POWER_FAIL = 0.05       # a hive's power at or below this: its crowns go slack (as devices.power_fail)
QUIET = ("device", "intake", "pen", "crown", "capture", "admin", "death", "transfer", "stand", "ufo")
# the crown off with a device's release ("released": freed through her loom or wheel - the player's panel, a rescuer's
# pull) or at the session clock's bound ("bound": set down at the stand, the restraints open - audit F3): it comes off
# inert and her belief goes, with no prise - no head pain, no sedation, no scar, no convulsion, no alarm of its own (the
# release raised the one alarm already): a release through the player's panel never leaves any body field worse (audit
# D4's extended I-RX; decisions.md, Dec 19, WP-21a's amendment).  The inert crown to whoever freed her, else at her feet.
GENTLE = ("released", "bound")

# ====================================================================== words
# Lines the captive_lines tables do not have (yet): the crown's whispers - short, because it leaves her only a whisper -
# and plain stand-ins for the tether's keys, used only when captive_lines is missing.  (plain, strong) pairs.
OWN = {
    "crown.on": [("...no... get it off my head...", "...no... gods, get it off my head..."),
                 ("...cold... it's inside my skull...", "...it's inside my skull... gods..."),
                 ("...my legs... I'm not moving them...", "...I'm not moving my legs... it is...")],
    "crown.walk": [("...where... where is it taking me...", "...where the hell is it taking me..."),
                   ("...left... right... not mine...", "...left... right... damn it, not mine..."),
                   ("...stop... please... stop walking...", "...stop... damn you, stop walking..."),
                   ("...I can't feel my own steps...", "...can't feel my own bloody steps..."),
                   ("...{kin}... I'm still in here, {kin}...", "...{kin}... I'm still in here, damn it...")],
    "crown.wait": [("...just standing... waiting...", "...standing here like a post... waiting..."),
                   ("...it let go of my legs... not my head...", "...it let go of my legs... not my damned head..."),
                   ("...can anyone hear me...", "...can anyone hear me... anyone...")],
    "crown.vine": [("...it's making me eat... pennies...", "...it's making me eat this muck..."),
                   ("...grey... cold... I can't stop swallowing...", "...I can't stop swallowing it, gods...")],
    "crown.plea": [("...help me... somebody... please...", "...help me... for gods' sake, somebody..."),
                   ("...I'm in here... I'm still in here...", "...I'm still in here, damn it..."),
                   ("...please... let me go... please...", "...let me go... please, please...")],
    "crown.claw": [("...off... get it OFF...", "...get it OFF... get the damned thing off..."),
                   ("...the spines... I can feel the spines...", "...the spines... I can feel the bloody spines...")],
    "crown.bolt": [("...run... RUN...", "...run, damn it, RUN..."), ("...the gate... get to the gate...", "...the gate... gods, the gate...")],
    "crown.freeze": [("...I stopped... I stopped myself...", "...I stopped... I bloody stopped..."),
                     ("...mine... my legs are mine...", "...mine... these are MY legs...")],
    "crown.stagger": [("...ah... the floor... it's tilting...", "...the floor... damn it, the floor's tilting..."),
                      ("...it's slipping... it's slipping...", "...it's slipping... gods, it's slipping...")],
    "crown.pulse": [("AH- ...", "AAH- ..."), ("...ngh- ...white... all white...", "...ngh- gods... all white..."),
                    ("...no- not again-", "...no- damn you- not again-")],
    "crown.slack": [("...quiet... it's gone quiet in my head...", "...it's gone quiet... gods, it's quiet in my head..."),
                    ("...my hands... they're mine again...", "...my hands are mine again... mine...")],
    "crown.prised": [("AAH- my head- my head-", "AAH- gods- my head-"), ("Is it off? Is it really off?", "Is it off? Gods, is it really off?")],
    "flashback": [("...not again... not again...", "...no... not again, gods, not again..."),
                  ("...the cord... I can still feel it...", "...I can still feel the damned cord..."),
                  ("...my head... the needles...", "...the needles... gods, the needles...")],
    "tether_comply": [("All right... I'm walking.", "All right, damn it, I'm walking.")],
    "tether_plead": [("Please, let me go.", "Please, for gods' sake, let me go.")],
    "tether_resist": [("I won't go!", "I won't bloody go!")],
    "tether_panic": [("Help! Somebody help me!", "Help! For gods' sake, help me!")],
    "tether_fight": [("Let go of me!", "Let go of me, you devil!")],
    "tether_limp_wake": [("Why am I floating...?", "Why the hell am I floating...?")],
    "taken_beam": [("Put me down! Help!", "Put me down! Gods, help!")],
    "rescuer_plea": [("Help me! It's taking me!", "Help me, for gods' sake! It's taking me!")],
    "freed_flee": [("Run - run!", "Run, damn it, run!")],
    "freed_relief": [("It's off... it's off.", "It's off. Gods, it's off.")],
    "freed_rage": [("You'll pay for this!", "You'll pay for this, you devil!")],
    "freed_shaken": [("I can't stop shaking...", "I can't stop shaking, damn it...")],
    "rescued_thanks": [("Thank you, {name}. Thank you.", "Gods, thank you, {name}.")],
}
OWN_THOUGHTS = {
    "crown.on": ["My body stopped being mine.", "Needles in my neck.", "I'm a passenger in my own legs."],
    "crown.walk": ["Left. Right. Not me.", "Where is it walking me?", "Count the steps. Remember the way."],
    "crown.wait": ["It's waiting. I'm waiting.", "Still me in here.", "Stand. Wait. Don't think."],
    "crown.break": ["MINE. My legs are mine.", "Now - while it's slipping.", "Fight it. Fight it."],
    "crown.pulse": ["White. Everything white.", "It punished me.", "Don't make it do that again."],
    "crown.vine": ["I'm eating because it wants me to.", "Grey gel. Nothing and pennies."],
    "crown.off": ["My head is mine again.", "It's off. It's really off.", "My hands. Mine."],
    "tether.on": ["It has me on a cord like a dog.", "Remember the way. Remember everything.", "Somebody will see. Somebody has to."],
    "tether.off": ["The cord's gone.", "Run. Don't look back.", "I'm loose."],
    "flashback.tether": ["The clicking cord. I can hear it.", "Something round my throat - no, nothing. Nothing.", "Not the dark. Not the hills."],
    "flashback.crown": ["The needles in my neck.", "My legs - are they mine? They're mine.", "The white of the pulse."],
    "nightmare.tether": "I dreamt the cord was round my throat again",
    "nightmare.crown": "I dreamt the crown was back on my head",
}
_CL = None


def _lines():
    """captive_lines, when it is there (written by its own hand; this module falls back to OWN without it)."""
    global _CL
    if _CL is None:
        try:
            from . import captive_lines as CL
            _CL = CL
        except Exception:
            _CL = False
    return _CL or None


def _mature(H):
    try:
        return R.mature(H)
    except Exception:
        return False


class _Names(dict):
    def __missing__(self, k):
        return {"name": "friend", "rel": "love", "kin": "Mother", "captor": "that thing", "town": "home", "first": "dear",
                "full": "someone", "device": "machine", "job": "working woman"}.get(k, "")


def _fill(line, n, fmt):
    if not isinstance(line, str):
        return None
    if "{" not in line:
        return line
    names = _Names((k, v) for k, v in (fmt or {}).items() if v)
    if n is not None:
        names.setdefault("first", n.d.get("first") or "")
        names.setdefault("full", n.d.get("name") or "")
    try:
        return line.format_map(names)
    except (IndexError, ValueError, AttributeError, KeyError, TypeError):
        return line


def _pick(H, n, key, **fmt):
    """A line for key: captive_lines' when it has one, else this module's own, else None."""
    CL = _lines()
    if CL is not None:
        try:
            line = CL.pick(H, key, n, **fmt)
        except Exception:
            line = None
        if line and line != "...":
            return line
    opts = OWN.get(key)
    if not opts:
        return None
    return _fill(R.choose(random, random.choice(opts), _mature(H)), n, fmt)


def _think(H, n, key, now, **fmt):
    """One of her inner thoughts (the R key shows them)."""
    try:
        txt = None
        CL = _lines()
        if CL is not None:
            try:
                txt = CL.think(key, n, **fmt)
            except Exception:
                txt = None
        if not txt or txt == "...":
            opts = OWN_THOUGHTS.get(key)
            txt = random.choice(opts) if isinstance(opts, list) and opts else None
        if txt:
            n.mind.think(now, txt)
    except Exception:
        errors.report("the Hollow: a held person's thought", who=getattr(n, "id", None))


def _say(H, n, text, kind=None):
    """Out loud (kind: 'help', 'scream', 'shout': heard far) - or, under the crown, a whisper: say() with a short line."""
    if not text:
        return
    try:
        mgr = H.s.npcs
        if kind:
            mgr.shout(n, text, kind)
        else:
            mgr.say(n, text)
    except Exception:
        errors.report("the Hollow: a held person's words", who=getattr(n, "id", None))


def _kin(H, n):
    """The first name of the one she loves most (for the lines' {kin}): family, a partner or a close friend."""
    rt = getattr(n, "crown_rt", None) or getattr(n, "tow_rt", None)
    now = H.now()
    if rt is not None and now - rt.get("kin_t", -1e9) < 120.0:
        return rt.get("kin")
    best, who = 0.6, None
    try:
        for oid, r in n.mind.rel.items():
            w = (1.0 if r.get("kin") else 0.0) + r.get("romance", 0.0) * 0.8 + r.get("like", 0.0) * 0.5
            if w > best:
                best, who = w, oid
    except Exception:
        who = None
    name = None
    if who is not None:
        try:
            name = (H.name_of(who) or "").split(" ")[0] or None
        except Exception:
            name = None
    if rt is not None:
        rt["kin"], rt["kin_t"] = name, now
    return name


def _town_name(H, n):
    try:
        t = H.town(n.d.get("town"))
        return (t or {}).get("name")
    except Exception:
        return None


# ====================================================================== small helpers
def _H_of(ctx):
    return getattr(getattr(ctx, "s", None), "hollow", None)


def _state(H):
    """The holds' runtime on the manager (never saved): who is on a tether or under a crown in the world, the freed."""
    st = getattr(H, "_holds", None)
    if st is None:
        st = {"ids": set(), "scan": -1e9, "sec": -1e9, "after": {}}
        H._holds = st
    return st


def _tt(H):
    return H.s.tick_n * 0.05


def _rt(n):
    """The tether's runtime on her: the holder's trail, doors opened for her, when she woke slung, her mood."""
    rt = getattr(n, "tow_rt", None)
    if rt is None:
        rt = {"trail": [], "opened": [], "woke": None, "wake_said": False, "wait": 0.0, "mode": None, "cord": 0.0,
              "clear": None, "sw": -1e9, "next_line": 0.0, "good": None, "by": None}
        n.tow_rt = rt
    return rt


def _crt(n):
    rt = getattr(n, "crown_rt", None)
    if rt is None:
        rt = {"wt": None, "sw": -1e9}
        n.crown_rt = rt
    return rt


def _holder(H, hid):
    """Whoever holds the cord, if they are here: the player or someone in the world (both have .pos and .yaw)."""
    if not hid:
        return None
    p = H.s.player
    if hid == p.id:
        return p
    return H.s.npcs.active.get(hid)


def _alive(h):
    b = getattr(h, "body", None)
    if hasattr(h, "alive"):
        return bool(h.alive)
    return bool(b is not None and b.alive)


def _limp(n):
    b = n.body
    return bool(b.unconscious or b.collapsed)


def _d3(a, b):
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def _cell(p):
    return int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2]))


def _set_stage(H, n, stage):
    """Her abduction record's stage (and the index's): 'loose' once she is out of a mobile hold - the manager frees a loose
    captive who gets far enough from her hive."""
    tk = n.d.get("taken")
    if isinstance(tk, dict):
        tk["stage"] = stage
    sm = H.s.npcs.index.get(n.id)
    if sm is not None and isinstance(sm.get("taken"), dict):
        t2 = dict(sm["taken"])
        t2["stage"] = stage
        sm["taken"] = t2


def _belief(H, n, by, now):
    """She knows she is held, and by whom (ai/situation.py's record): held up while the hold lasts."""
    cap = n.d.get("captive")
    if not isinstance(cap, dict):
        cap = n.d["captive"] = {"b": 0.0, "kind": None, "by": None, "since": None, "in_since": None, "tries": 0, "hope": 1.0,
                                "realised": False, "frantic": 0.0}
    cap["b"] = max(float(cap.get("b", 0.0) or 0.0), 0.9)
    cap["kind"] = "captive"
    cap["how"] = "hollow"
    if by:
        cap["by"] = by
    if not cap.get("realised"):
        cap["realised"] = True                  # (no generic "where am I?" moment: she knows exactly what has her)
        cap["since"] = round(now, 1)


def _let_belief_go(n):
    """n: the person, or her record (out of the world: the crown off with her release or the bound - GENTLE)."""
    cap = (n if isinstance(n, dict) else n.d).get("captive")
    if isinstance(cap, dict):
        cap["b"] = min(float(cap.get("b", 0.0) or 0.0), 0.45)
        cap["frantic"] = 0.0


def _scar(H, n, hive, kind, sev):
    """The lasting harm a hold leaves (the Hollow keep their own record: never ai/trauma.py's).  n: the person, or her
    record (out of the world)."""
    d = n if isinstance(n, dict) else n.d
    sc = d.get("hollow_scar")
    if not isinstance(sc, dict):
        sc = {"sev": 0.0, "t": 0.0, "hive": None, "kinds": []}
    old = float(sc.get("sev", 0.0) or 0.0)
    sc["sev"] = round(min(0.95, 1.0 - (1.0 - old) * (1.0 - clamp(sev))), 3)
    sc["t"] = round(H.now(), 1)
    sc["hive"] = (hive or {}).get("id") or sc.get("hive")
    ks = [k for k in (sc.get("kinds") or []) if k != kind]
    ks.append(kind)
    sc["kinds"] = ks[-8:]
    d["hollow_scar"] = sc
    _state(H)["after"][d.get("id")] = sc["t"]


def _alarm(H, hive, nid, by, what):
    """A rescuer took someone off the hive: its alarm, its count, its minds told - through the one alarm door
    (alarm.raise_alarm, integration F-5: freed 0.35, its minds told by it).  For the player hidden from the Hollow
    (creative mode, F-6) nothing at all: no level, no count, no word.  (A crown off with a device's release never comes
    here: its release raised the one alarm - GENTLE.)"""
    if hive is None:
        return
    try:
        from . import alarm as AL
        if AL.hidden(H, by):
            return
        st = hive.setdefault("stats", {})
        st["freed"] = st.get("freed", 0) + 1
        H.log("%s was freed from %s." % (H.name_of(nid), what), hive["id"])
        AL.raise_alarm(H, hive, "freed", 0.35, by, nid=nid)
    except Exception:
        errors.report("the Hollow: the alarm at a rescue", who=nid)


# ====================================================================== the holder's trail and the cord
def _trail_add(rt, hp):
    """Where the holder walked: the way the cord runs round corners and through doors (the holder's own steps, so never
    through a wall)."""
    tr = rt["trail"]
    if tr:
        q = tr[-1]
        dd = (hp[0] - q[0]) ** 2 + (hp[2] - q[2]) ** 2 + (hp[1] - q[1]) ** 2
        if dd < TRAIL_STEP * TRAIL_STEP:
            return
        if dd > 36.0:
            del tr[:]                            # it jumped (a teleport): the old way leads nowhere now
    tr.append((float(hp[0]), float(hp[1]), float(hp[2])))
    if len(tr) > TRAIL_MAX:
        del tr[:len(tr) - TRAIL_MAX]


def _straight(world, a, b):
    """Does the cord run straight from the clamp at her throat to the claw holding it (or bend only over an edge between
    them: clear when run level at the higher end)?  If not, it is caught round a corner, a jamb, a fence, a tree."""
    p = (a[0], a[1] + 1.35, a[2])
    q = (b[0], b[1] + 1.1, b[2])
    if nav.segment_clear(world, p, q):
        return True
    top = max(p[1], q[1])
    return nav.segment_clear(world, (p[0], top, p[2]), (q[0], top, q[2]))


def _walkable(world, a, b):
    """Can she step straight from a toward the trail point b (nothing at waist height between them)?"""
    return nav.segment_clear(world, (a[0], a[1] + 0.8, a[2]), (b[0], b[1] + 0.8, b[2]))


def _cord(H, n, hp, rt, world, trail=False):
    """(how long the cord runs from her clamp to the holder, the way it runs or None when straight).  The way: the
    holder's trail from the point of it nearest her that she can step to, then on to the holder (trail=True: that way
    even if the cord runs straight - she could not be pulled straight, something low is in the way)."""
    p = n.pos
    d = math.hypot(hp[0] - p[0], hp[2] - p[2])
    tr = rt["trail"]
    if not trail:
        tick = H.s.tick_n
        c = rt.get("clear")
        if c is None or tick - c[0] >= 3 or abs(c[2] - d) > 0.4:
            c = (tick, _straight(world, p, hp), d)
            rt["clear"] = c
        if c[1] or not tr:
            return d, None
    elif not tr:
        return d, None
    order = sorted(range(len(tr)), key=lambda i: (tr[i][0] - p[0]) ** 2 + (tr[i][2] - p[2]) ** 2 + 4.0 * (tr[i][1] - p[1]) ** 2)
    k = order[0]
    for i in order[:3]:
        if _walkable(world, p, tr[i]):
            k = i
            break
    if k > 6:
        del tr[:k - 4]                           # what lies well behind her is of no more use
        k = 4
    run = _d3(p, tr[k])
    for i in range(k, len(tr) - 1):
        run += _d3(tr[i], tr[i + 1])
    run += _d3(tr[-1], hp)
    pts = list(tr[k:]) + [(hp[0], hp[1], hp[2])]
    if _d3(p, tr[k]) < 0.6 and len(pts) > 1:
        pts = pts[1:]                            # on the trail already: on toward its next point
    return max(d, run), pts


def _along(p, pts, dist):
    """The point dist metres from p along the polyline p -> pts[0] -> pts[1] ...; and the index of the next point."""
    cur = (p[0], p[1], p[2])
    for i, q in enumerate(pts):
        seg = _d3(cur, q)
        if seg >= dist and seg > 1e-6:
            t = dist / seg
            return [cur[0] + (q[0] - cur[0]) * t, cur[1] + (q[1] - cur[1]) * t, cur[2] + (q[2] - cur[2]) * t], i
        dist -= seg
        cur = q
    return [cur[0], cur[1], cur[2]], len(pts) - 1


def _trail_back(tr, hp, dist, flat=False):
    """The point of the trail dist metres back from the holder (the way it came), or None.  flat: metres over the ground
    alone - the height of a step it climbed or came down is no part of the way."""
    if not tr:
        return None
    cur = (hp[0], hp[1], hp[2])
    for q in reversed(tr):
        seg = math.hypot(cur[0] - q[0], cur[2] - q[2]) if flat else _d3(cur, q)
        if seg >= dist and seg > 1e-6:
            t = dist / seg
            return (cur[0] + (q[0] - cur[0]) * t, cur[1] + (q[1] - cur[1]) * t, cur[2] + (q[2] - cur[2]) * t)
        dist -= seg
        cur = q
    return None


def _open_door(H, rt, p):
    """The cord pulls her through a door her holder went through and shut behind it: it opens (and is shut again, and
    locked again if it was, once she is through - as a walker's Mover does)."""
    w = H.s.world
    x, y, z = _cell(p)
    done = False
    for yy in (y, y + 1):
        bid = w.get(x, yy, z)
        if bid and B.SHAPE[bid] == "door":
            m = w.get_meta(x, yy, z)
            if not (m & 4):
                w.set(x, yy, z, bid, (m & ~B.DOOR_LOCKED) | 4, ("npc", rt.get("by")))
                rt["opened"].append((x, yy, z, bool(m & B.DOOR_LOCKED)))
                done = True
    if done:
        try:
            H.s.npcs.on_door(x, y, z, True)
        except Exception:
            pass
    return done


def _close_doors(H, n, rt, force=False):
    if not rt or not rt.get("opened"):
        return
    w = H.s.world
    mgr = H.s.npcs
    keep = []
    for d in rt["opened"]:
        x, y, z, locked = d
        far = n is None or math.hypot(x + 0.5 - n.pos[0], z + 0.5 - n.pos[2]) > 1.6
        if not (far or force):
            keep.append(d)
            continue
        try:
            if mgr.door_occupied(x, y, z, n):
                keep.append(d)
                continue
        except Exception:
            pass
        bid = w.get(x, y, z)
        if bid and B.SHAPE[bid] == "door":
            m = w.get_meta(x, y, z)
            if m & 4:
                w.set(x, y, z, bid, (m & ~4) | (B.DOOR_LOCKED if locked else 0), ("npc", rt.get("by")))
    rt["opened"] = keep if not force else []


def _doors_on_way(H, rt, a, pts, upto):
    """Doors on the cord's way from a up to its point upto: opened for her."""
    for q in pts[:upto + 1]:
        if _d3(a, q) > 6.0:
            break
        _open_door(H, rt, q)


def _clamp(H, n, h, rt, dt, tt):
    """The cord's hard limit: never more than CLAMP_SLACK past its length behind the moving holder (_clamp_pull) - and
    when nothing could draw her (a ledge the holder climbed that no point of its trail lets her stand on: the land round
    a v2 hive's compound has them), set just behind it at once, as when it jumps (_snap_behind), rather than left to
    fall farther behind until SNAP_FAR."""
    _clamp_pull(H, n, h, rt, dt, tt)
    L = float((n.d.get("tether") or {}).get("len", TETHER_LEN))
    hp = h.pos
    if math.hypot(hp[0] - n.pos[0], hp[2] - n.pos[2]) > L + CLAMP_SLACK + 0.3:
        _snap_behind(H, n, h, rt)


def _clamp_pull(H, n, h, rt, dt, tt):
    """Drawn along by the cord: straight toward the holder when the cord runs straight (with collisions: never into a
    wall), else along the holder's own trail; nothing works: she stays at the last good place."""
    w = H.s.world
    hp = h.pos
    L = float((n.d.get("tether") or {}).get("len", TETHER_LEN))
    cord, path = _cord(H, n, hp, rt, w)
    rt["cord"] = cord
    limit = L + CLAMP_SLACK
    if cord <= limit:
        if n.on_ground and not nav.embedded(w, n.pos):
            rt["good"] = (n.pos[0], n.pos[1], n.pos[2])
        return
    if cord > SNAP_FAR:
        return _snap_behind(H, n, h, rt)
    excess = cord - limit + 0.05
    old = list(n.pos)
    if path is None:
        dx, dz = hp[0] - n.pos[0], hp[2] - n.pos[2]
        d = math.hypot(dx, dz)
        if d > 1e-6:
            k = excess / d
            vel = [dx * k / max(dt, 1e-3), 0.0, dz * k / max(dt, 1e-3)]
            np_, nv, og, hit = nav.move_entity(w, n.pos, vel, dt, h=nav.DUCK_H, gravity=False)
            n.pos = np_
            n.vel[0] = n.vel[2] = 0.0
            n.fall_start = None
            if not hit and not nav.embedded(w, n.pos):
                return
        # straight was blocked low down (a ledge, a fence): the holder's trail it is
        if not rt["trail"]:
            if nav.embedded(w, n.pos):
                n.pos = old
            return
        cord, path = _cord(H, n, hp, rt, w, trail=True)
        if not path:
            return
        excess = max(0.0, cord - limit + 0.05)
    new, i = _along(n.pos, path, excess)
    _doors_on_way(H, rt, n.pos, path, i)
    if nav.embedded(w, new):
        q = path[min(i, len(path) - 1)]
        new = [q[0], q[1], q[2]]                 # (between two steps of a stair: on the next point the holder stood on)
        if nav.embedded(w, new):
            g = rt.get("good")
            if g is not None and _d3(g, n.pos) < 3.0:
                n.pos = [g[0], g[1], g[2]]
            return
    n.pos = new
    n.vel = [0.0, min(0.0, n.vel[1]), 0.0]
    n.fall_start = None
    rt["dragged"] = tt


def _snap_behind(H, n, h, rt):
    """Far behind along the cord (a jump, a broken trail): brought to a place to stand just behind the holder."""
    w = H.s.world
    hp = h.pos
    back = _trail_back(rt["trail"], hp, 1.8)
    cands = []
    if back is not None:
        cands.append(back)
    yaw = float(getattr(h, "yaw", 0.0) or 0.0)
    cands.append((hp[0] + math.sin(yaw) * 1.6, hp[1], hp[2] + math.cos(yaw) * 1.6))
    cands.append((hp[0], hp[1], hp[2]))
    for c in cands:
        cell = nav.nearest_standable(w, int(math.floor(c[0])), int(math.floor(c[1] + 0.05)), int(math.floor(c[2])), 2)
        if cell:
            sy = nav.surface(w, *cell)
            n.pos = [cell[0] + 0.5, (sy if sy is not None else cell[1]) + 0.01, cell[2] + 0.5]
            n.vel = [0.0, 0.0, 0.0]
            n.fall_start = None
            rt["trail"] = [(hp[0], hp[1], hp[2])]
            rt["clear"] = None
            return True
    return False


def _float_free(w, c):
    """Room for a body floating reclined at c (its middle): nothing solid round it."""
    return not nav.collides(w, [c[0], c[1] - 0.2, c[2]], 0.28, 0.62)


def _place_sling(H, n, h, rt, tt):
    """Slung: the pale grav-field holds her about a metre behind the holder's back, a metre up, reclined, turning with it.
    Where that is in a wall (a corridor, a doorway, the step it has just climbed or come down) she floats over the holder's
    own last steps instead, at the height nearest its own that has room: behind a holder going up she is not left hanging at
    its knees, over the edge it came down she is lifted no higher than she must.  Steps that lie under the holder itself (it
    has just turned about, or come down a ledge) are the last resort: close behind its back comes first."""
    w = H.s.world
    hp = h.pos
    yaw = float(getattr(h, "yaw", 0.0) or 0.0)
    bob = math.sin(tt * 1.7 + (hash(n.id) & 7)) * 0.04
    bx, bz = math.sin(yaw), math.cos(yaw)       # behind its back (a body faces -z at yaw 0)
    up = hp[1] + SLING_UP + bob
    cands = [(hp[0] + bx * SLING_BACK, up, hp[2] + bz * SLING_BACK)]
    close = (hp[0] + bx * SLING_NEAR, up, hp[2] + bz * SLING_NEAR)

    def over(q):
        """Over that place of its trail: level with the holder first, then nearer and nearer the height it had there."""
        dy = q[1] - hp[1]
        return [(q[0], up + dy * k / 4.0, q[2]) for k in (range(5) if abs(dy) > 0.1 else (0,))]
    tr = rt["trail"]
    back, half = _trail_back(tr, hp, SLING_BACK), _trail_back(tr, hp, SLING_BACK * 0.5, flat=True)
    under = back is not None and math.hypot(back[0] - hp[0], back[2] - hp[2]) < SLING_NEAR
    cands += (over(back) if back is not None and not under else []) + [close] + (over(half) if half is not None else []) \
        + (over(back) if under else [])
    spot = None
    for c in cands:
        if _float_free(w, c):
            spot = c
            break
    if spot is None:
        g = rt.get("sg")
        spot = g if (g is not None and _d3(g, hp) < 2.6) else (hp[0], hp[1] + 0.9, hp[2])    # (inside its own space at worst)
    rt["sg"] = spot
    n.pos = [spot[0], spot[1], spot[2]]
    n.vel = [0.0, 0.0, 0.0]
    n.yaw = yaw
    n.on_ground = False
    n.fall_start = None
    n.sitting = None
    n.sleeping = False
    n.crouch = False
    n.pose = "hold"
    n.anim = "idle"


def _set_down(H, n, near=None):
    """Out of the grav-field onto the ground: the nearest place to stand under her (or near `near`)."""
    w = H.s.world
    for c in ([near] if near is not None else []) + [n.pos]:
        cell = nav.nearest_standable(w, int(math.floor(c[0])), int(math.floor(c[1] - 1.0)), int(math.floor(c[2])), 2)
        if cell:
            sy = nav.surface(w, *cell)
            n.pos = [cell[0] + 0.5, (sy if sy is not None else cell[1]) + 0.01, cell[2] + 0.5]
            break
    n.vel = [0.0, 0.0, 0.0]
    n.fall_start = None
    n.on_ground = True
    if n.pose == "hold":
        n.pose = None


# ====================================================================== the tether
def tether_mood(H, n, cur=None):
    """How she takes being led on the cord right now: comply, plead, resist, panic or fight - by who she is, how she feels,
    how tired and hurt she is and how long it has gone on (as npcs.leash_mood for the NPC Collar)."""
    t = n.tags
    em = n.mind.emotions
    courage = n.stats.get("courage", 0.5)
    fear, anger = em.get("fear", 0.0), em.get("anger", 0.0)
    sad = max(em.get("sadness", 0.0), em.get("grief", 0.0))
    tet = n.d.get("tether") or {}
    now = H.now()
    dur = max(0.0, now - float(tet.get("t", now) or now))
    tired = clamp(1.0 - n.body.energy)
    hurt = clamp(1.0 - n.body.health())
    hope = float((n.d.get("captive") or {}).get("hope", 0.7) or 0.7)
    fit = n.body.health() > 0.4 and n.body.energy > 0.2
    sc = {"comply": 0.3 + fear * 0.6 * (1.0 - courage) + t.get("shy", 0) * 0.3 + t.get("agreeable", 0) * 0.3 + tired * 0.5
                    + hurt * 0.4 + min(0.5, dur / 600.0) + (1.0 - hope) * 0.2,
          "plead": 0.25 + t.get("kind", 0) * 0.3 + t.get("anxious", 0) * 0.3 + (1.0 - courage) * 0.3 + sad * 0.3,
          "resist": 0.2 + courage * 0.5 + t.get("proud", 0) * 0.5 + t.get("rebellious", 0) * 0.5 + anger * 0.4
                    + n.values.get("freedom", 0.5) * 0.2 - min(0.4, dur / 900.0) - tired * 0.4,
          "panic": fear * 0.8 + t.get("anxious", 0) * 0.4 - courage * 0.3 + (0.25 if dur < 40.0 else 0.0),
          "fight": (anger * 0.8 + t.get("aggressive", 0) * 0.7 + courage * 0.4 - 0.55 - tired * 0.4) if fit else -1.0}
    for k in sc:
        sc[k] += random.uniform(0.0, 0.15)
    if cur in sc:
        sc[cur] += 0.1                           # (a mood holds a little: no flicking between two)
    return max(sc, key=sc.get)


def _tether_line(H, n, mode, holder, first=False):
    """A line for her mood on the cord (captive_lines' tether_*), out loud: panic is a cry for help anyone near can hear,
    and someone in sight is begged to help."""
    watched = getattr(n, "watched", 0.0) > 0.15
    if not first and watched and mode in ("comply", "plead", "panic") and random.random() < 0.5:
        _say(H, n, _pick(H, n, "rescuer_plea", town=_town_name(H, n)), "help")
        return
    line = _pick(H, n, "tether_" + mode, captor=H.name_of(holder), kin=_kin(H, n), town=_town_name(H, n))
    _say(H, n, line, "help" if mode == "panic" else ("shout" if mode == "fight" else None))


@A.register
class Tethered(A.Action):
    """On a Hollow tow tether: led behind its holder - in her own way (tether_mood) - and dragged along the way the cord
    runs when she lags past its length (holds.step keeps the hard limit).  It never ends while the cord holds."""
    name = "tethered"
    label = "led on a tow tether"
    group = "safety"
    interruptible = False
    tether_ok = True
    crown_ok = True                 # (a crowned woman a Keeper leads on a cord as well: the cord wins)
    ahold_ok = False

    MODES = {"comply": ("led on a tow tether", 0.12), "plead": ("pleading on a tow tether", 0.3),
             "resist": ("digging her heels in against a tow tether", 0.85), "panic": ("struggling at a tow tether", 0.6),
             "fight": ("fighting the one who holds her tether", 0.9)}

    def start(self, npc, ctx):
        tet = npc.d.get("tether")
        if not tet or tet.get("sling") or npc.body.unconscious:
            return False
        self.holder = self.kw.get("holder") or tet.get("by")
        self.H = _H_of(ctx)
        if not self.holder or self.holder != tet.get("by") or self.H is None:
            return False
        self.mode = None
        self.re = 0.0
        self.next_line = random.uniform(5.0, 8.0)
        self.cool = 2.5
        self.jerk = 0.0
        self.side = 0.0
        self.stuck = 0.0
        npc.sitting = None
        npc.sleeping = False
        npc.pose = None
        self._mood(npc, ctx, first=bool(self.kw.get("first")))
        return True

    def _mood(self, npc, ctx, first=False):
        m = tether_mood(self.H, npc, self.mode)
        if m != self.mode:
            changed = self.mode is not None
            self.mode = m
            self.label, npc.leash_res = self.MODES[m]
            npc.d["activity"] = self.label
            _rt(npc)["mode"] = m
            tet = npc.d.get("tether")
            if tet is not None:
                tet["m"] = m
            if first or changed:
                _tether_line(self.H, npc, m, self.holder, first)
                if first or random.random() < 0.5:
                    _think(self.H, npc, "tether_" + m, ctx.now())
        self.re = random.uniform(5.0, 9.0)

    def step(self, npc, ctx, dt):
        self.t += dt
        tet = npc.d.get("tether")
        if not tet or tet.get("by") != self.holder or tet.get("sling"):
            return "done"
        H = self.H
        h = _holder(H, self.holder)
        if h is None:
            return "run"                         # (gone for a moment: the holds' step decides what follows)
        hp = h.pos
        self.re -= dt
        if self.re <= 0:
            self._mood(npc, ctx)
        rt = _rt(npc)
        world = ctx.world
        L = float(tet.get("len", TETHER_LEN))
        cord, path = _cord(H, npc, hp, rt, world)
        rt["cord"] = cord
        dx, dz = hp[0] - npc.pos[0], hp[2] - npc.pos[2]
        d = math.hypot(dx, dz)
        if path:
            tgt = path[0]
            if math.hypot(tgt[0] - npc.pos[0], tgt[2] - npc.pos[2]) < 1.4:
                _open_door(H, rt, tgt)           # (the holder went through: the cord pulls her through after it)
        else:
            tgt = hp
        mx, mz = tgt[0] - npc.pos[0], tgt[2] - npc.pos[2]
        md = math.hypot(mx, mz)
        ux, uz = (mx / md, mz / md) if md > 1e-3 else (0.0, 0.0)
        mode = self.mode
        npc.look = ("ent", self.holder)
        npc.crouch = False                       # (ducking only where the way is low: below)
        want = 0.0                               # her own pace toward (+) or away from (-) whoever holds the cord
        if mode in ("comply", "plead"):
            keep = 2.2 if mode == "comply" else 2.9
            if cord > keep + 0.5:
                want = min(npc.walk_speed() * (1.7 if cord > L - 0.4 else 1.0), (cord - keep) * 2.2)
        elif mode == "resist":
            if cord < L - 0.7:
                want = -0.7                      # back to the end of the cord, and stand there
        elif mode == "panic":
            self.jerk -= dt
            if self.jerk <= 0:
                self.jerk = random.uniform(0.5, 1.3)
                self.side = random.uniform(-1.0, 1.0)
            if cord < L - 0.3:
                want = -1.4
        elif mode == "fight":
            self.cool -= dt
            if d > 1.5 or path:
                want = npc.walk_speed() * 1.9
            elif self.cool <= 0:
                try:
                    self.cool = float(ctx.attack(npc, self.holder)) + random.uniform(1.2, 2.6)
                except Exception:
                    self.cool = 2.0
        # the cord: past its length it drags her along the way it runs (less hard on those who come)
        over = cord - L
        drag = min(6.5, over * 6.0) * (1.0 - getattr(npc, "leash_res", 0.3) * 0.35) if over > 0 else 0.0
        sx = sz = 0.0
        if mode == "panic" and drag < 0.5:
            sx, sz = -uz * self.side * 1.1, ux * self.side * 1.1      # jerking sideways against it
        # a yank on the cord (holds.tug): jerked toward the claw for a moment, off balance
        tug = getattr(npc, "tug", None)
        tk = 0.0
        if tug is not None:
            age = ctx.now() - tug.get("t", -1e9)
            if age < 0.45 and cord > 1.3:
                tk = tug.get("pull", 1.0) * 3.6 * (1.0 - age / 0.45)
                sx += ux * tk
                sz += uz * tk
            else:
                npc.tug = None
        vx, vz = ux * (want + drag) + sx, uz * (want + drag) + sz
        npc.vel[0], npc.vel[2] = vx, vz
        np_, nv, og, hit = nav.move_entity(world, npc.pos, npc.vel, dt, h=nav.DUCK_H if npc.crouch else nav.STAND_H)
        if hit and not npc.crouch and (drag > 0.3 or want > 0.3):
            # (a low lintel over a step - a doorway: ducking under it, as a walker does)
            np2, nv2, og2, hit2 = nav.move_entity(world, npc.pos, [vx, npc.vel[1], vz], dt, h=nav.DUCK_H)
            if math.hypot(np2[0] - npc.pos[0], np2[2] - npc.pos[2]) > math.hypot(np_[0] - npc.pos[0], np_[2] - npc.pos[2]) + 1e-3:
                np_, nv, og, hit = np2, nv2, og2, hit2
                npc.crouch = True
        if hit and og and (drag > 0.5 or want > 0.5 or tk > 0.5) and nav.ledge_ahead(world, np_, vx, vz):
            nv[1] = nav.HOP_V                    # up and over a step, as a walker hops one
        moved = math.hypot(np_[0] - npc.pos[0], np_[2] - npc.pos[2])
        npc.pos, npc.on_ground = np_, og
        npc.vel = [0.0, nv[1], 0.0]              # (moved here: the gravity pass after the action must not move her again)
        if (drag > 0.3 or want > 0.3) and moved < (drag + max(0.0, want)) * dt * 0.3:
            self.stuck += dt
        else:
            self.stuck = max(0.0, self.stuck - dt)
        if self.stuck > 1.0:
            self.stuck = 0.0
            rt["clear"] = None                   # caught on something: look at the way the cord runs again
        if d > 0.3:
            if path and want > 0.3 and md > 0.3:
                npc.yaw = math.atan2(-ux, -uz)   # following its steps round the corner
            else:
                npc.yaw = math.atan2(-dx, -dz)   # facing whoever holds the cord
        sp = math.hypot(vx, vz)
        if tk > 0.5:
            npc.anim, npc.pose = "dizzy", "dragged"
        elif drag > 0.4 and mode in ("resist", "panic", "fight"):
            npc.anim, npc.pose = "walk", "dragged"           # leaning back against the pull, hands on the cord
        elif mode == "panic":
            npc.anim, npc.pose = ("walk" if sp > 0.4 else "idle"), "collar_tug"     # clawing at the clamp
        elif mode == "plead" and sp < 0.3:
            npc.anim, npc.pose = "pray", None
        elif mode == "resist" and sp < 0.3:
            npc.anim, npc.pose = "idle", "arms_crossed"
        elif mode == "fight" and d < 2.2:
            npc.anim, npc.pose = "fight_stance", None
        else:
            npc.anim = ("run" if sp > 3.2 else "walk") if sp > 0.3 else "idle"
            npc.pose = None if sp > 0.3 else ("collar_tug" if mode == "comply" and int(self.t / 7) % 3 == 1 else None)
        self.next_line -= dt
        if self.next_line <= 0:
            self.next_line = random.uniform(6.0, 11.0) * (0.6 if mode in ("panic", "plead") else 1.0)
            _tether_line(H, npc, mode, self.holder)
        return "run"


def tether_on(H, n, holder, sling=None):
    """A tow tether's clamp shut round her throat, its cord in holder's claw (an alien's - or the player's own hand).
    Everything she still carries is stripped at once (never her clothes) unless the player holds it.  Awake she is led;
    out cold or limp (or sling=True) she is slung behind it.  True when it is on."""
    try:
        return _tether_on(H, n, holder, sling)
    except Exception:
        errors.report("the Hollow: a tow tether clamped on", who=getattr(n, "id", None))
        return False


def _tether_on(H, n, holder, sling):
    s = H.s
    mgr = s.npcs
    p = s.player
    if n is None or not holder or holder == n.id or not n.alive or not target_ok(n.sex, n.age, n.alive):
        return False
    if not n.d.get("taken") and not takeable(n):
        return False                             # (one not yet the hive's: asked at the moment of taking)
    d = n.d
    if d.get("ahold") or d.get("display") or d.get("capsule") or n.state == "capsule":
        return False                             # held elsewhere (a device's hold is its own)
    now = H.now()
    old = d.get("tether")
    if old and old.get("by") == holder:
        if sling is not None and bool(sling) != bool(old.get("sling")):
            old["sling"] = bool(sling)
        return True
    if old:
        _close_doors(H, n, getattr(n, "tow_rt", None), force=True)     # (another's cord now: the old one's doors shut)
    by_player = holder == p.id
    a = mgr.active.get(holder)
    if d.get("collar"):
        try:
            mgr.collar_off(n, None, why="hollow")   # off the player's chain: the alien has her now
        except Exception:
            d.pop("collar", None)
    if not by_player and a is not None and is_hollow(a) and not d.get("taken"):
        try:
            H.take(n, holder, how="tether")       # the moment she is taken: missing from her town, out of any party
        except Exception:
            errors.report("the Hollow: someone taken on a tether", who=n.id)
    br = mgr.brains.get(n.id)
    if br is not None and br.current is not None:
        br.finish(mgr, interrupted=True)        # first: an Eat puts its food back in her pocket before the strip
    if not by_player:
        try:
            H.strip(n, holder, why="tether")      # the reflex as the clamp shuts: every item, never her clothes
        except Exception:
            errors.report("the Hollow: stripped at the tether", who=n.id)
    hive = (H.hive_of(a) if a is not None and is_hollow(a) else None) or H.hive_of(n)
    limp = _limp(n) if sling is None else bool(sling)
    d["tether"] = {"by": holder, "t": round(now, 1), "len": TETHER_LEN, "sling": limp, "hive": (hive or {}).get("id"),
                   "m": "limp" if limp else "enter"}
    n.tow_rt = None
    rt = _rt(n)
    rt["by"] = holder
    rt["wait"] = _tt(H) + HOLDER_WAIT
    h = _holder(H, holder)
    if h is not None:
        rt["trail"] = [(h.pos[0], h.pos[1], h.pos[2])]
    n.sitting = None
    n.sleeping = False
    n.tug = None
    _state(H)["ids"].add(n.id)
    sm = mgr.index.get(n.id)
    if sm is not None:
        sm["tow"] = holder                       # (the index knows who has her: the hive's background, out of the world)
    mgr.engaged.pop(n.id, None)
    # how it lands on her
    m = n.mind
    t = n.tags
    courage = n.stats.get("courage", 0.5)
    if not limp:
        m.feel("surprise", 0.8, holder, "something clamped round my throat", None, now)
        m.feel("fear", 0.55 * (1.3 - courage), holder, "it has me on a cord", None, now)
        m.feel("anger", 0.15 + t.get("aggressive", 0) * 0.3 + t.get("proud", 0) * 0.3 + t.get("rebellious", 0) * 0.2, holder,
               "how dare it lead me like an animal", None, now)
    m.adjust(holder, like=-0.5, trust=-0.7, fear=0.5)
    if by_player:
        text = "%s clamped a tow tether round my throat and led me off on its cord" % H.name_of(holder)
    else:
        text = "One of the Hollow clamped a cord round my throat and led me away"
    m.remember(now, "captive", text, holder, [round(v) for v in n.pos], -0.85, 0.9, tags=["captive", "hollow", "tether"])
    if not limp:
        _think(H, n, "tether.on", now)
    _belief(H, n, holder, now)
    _sit_mark(n)
    s.app.broadcast({"t": "fx", "kind": "hollow_tether", "id": n.id, "by": holder})
    if limp:
        if h is not None:
            _place_sling(H, n, h, rt, _tt(H))
    elif br is not None:
        br.switch(Tethered(holder=holder, first=True), mgr)
    return True


def _sit_mark(n):
    try:
        from ..ai import situation as SIT
        SIT.mark(n)
    except Exception:
        pass


def tether_off(H, n, why="freed", by=None):
    """The tether off her: freed or rescued (a rescuer broke the cord), holder_dead / holder_down / holder_gone (the cord
    fell slack), broke_free (she fought free) - her own mind takes it from there; quietly (device, intake, pen, crown,
    capture, admin, death, transfer, stand, ufo): the hive or the world has her another way."""
    try:
        _tether_off(H, n, why, by)
    except Exception:
        errors.report("the Hollow: a tow tether off", who=getattr(n, "id", None))
        try:
            n.d.pop("tether", None)
        except Exception:
            pass


def _tether_off(H, n, why, by):
    s = H.s
    mgr = s.npcs
    tet = n.d.pop("tether", None)
    rt = getattr(n, "tow_rt", None)
    n.tow_rt = None
    _close_doors(H, n, rt, force=True)
    if not tet:
        return
    if not n.d.get("crown"):
        _state(H)["ids"].discard(n.id)
    br = mgr.brains.get(n.id)
    if br is not None and isinstance(br.current, Tethered):
        br.finish(mgr, interrupted=True)
    n.tug = None
    holder = tet.get("by")
    if tet.get("sling") and n.alive:
        _set_down(H, n)                          # out of the grav-field, onto the ground
    elif n.pose == "hold":
        n.pose = None
    sm = mgr.index.get(n.id)
    if sm is not None:
        sm.pop("tow", None)
    s.app.broadcast({"t": "fx", "kind": "hollow_tether", "id": n.id, "by": None, "why": why})
    if why in QUIET or not n.alive:
        return
    # a real release: her own again (wherever she is: she may be far from home, or inside the hive)
    now = H.now()
    hive = H.hives.get(tet.get("hive")) or H.hive_of(n)
    held = max(0.0, now - float(tet.get("t", now) or now))
    em = n.mind.emotions
    fear = em.get("fear", 0.0)
    _scar(H, n, hive, "tether", 0.12 + min(0.25, held / (6.0 * GAME_HOUR) * 0.25) + fear * 0.1 + (0.08 if tet.get("sling") else 0.0))
    _set_stage(H, n, "loose")
    _let_belief_go(n)
    n.d["placed"] = {"t": round(now, 1), "by": holder, "how": "hollow", "from": [round(v, 2) for v in n.pos]}
    rescuer = by if (by and by != holder and why in ("freed", "rescued")) else None
    if rescuer is not None:
        _alarm(H, hive, n.id, rescuer, "a tow tether")
    _released(H, n, holder, rescuer, "tether", why, now)


def _released(H, n, holder, rescuer, what, why, now):
    """Out of a mobile hold by a rescuer's hand, or because it failed: how she takes it (flee, rage, relief, shaken) - by
    who she is and how she feels - her memory of it, thanks for whoever freed her, and what she does next."""
    mgr = H.s.npcs
    m = n.mind
    t = n.tags
    em = m.emotions
    courage = n.stats.get("courage", 0.5)
    fear, anger = em.get("fear", 0.0), em.get("anger", 0.0)
    sad = max(em.get("sadness", 0.0), em.get("grief", 0.0))
    m.feel("joy", 0.35 if rescuer else 0.25, rescuer, "the %s is off" % ("cord" if what == "tether" else "crown"), None, now)
    for e in ("fear", "anxiety"):
        if e in em:
            em[e] *= 0.8
    if rescuer is not None:
        m.feel("gratitude", 0.7, rescuer, "they set me free of the %s" % ("cord" if what == "tether" else "crown"), None, now)
        m.adjust(rescuer, like=0.45, trust=0.45, familiarity=0.2)
        m.remember(now, "rescue", "%s %s and set me free" % (H.name_of(rescuer), "broke the cord at my throat" if what == "tether"
                                                             else "prised the crown off my head"),
                   rescuer, [round(v) for v in n.pos], 0.8, 0.9, tags=["rescue", "hollow", what])
    else:
        m.remember(now, "escape", ("The cord at my throat fell slack and I was loose" if what == "tether"
                                   else "The crown went slack on my head and I was myself again"),
                   holder, [round(v) for v in n.pos], 0.4, 0.85, tags=["captive", "escape", "hollow", what])
    if n.body.unconscious:
        return
    if what == "crown":
        _think(H, n, "crown.off", now)
        return                                  # (dazed first, her words already said: crown_off sees to what comes next)
    sc = {"flee": fear * 1.2 + t.get("anxious", 0) * 0.5 + (1.0 - courage) * 0.4,
          "rage": anger * 1.1 + t.get("aggressive", 0) * 0.7 + t.get("proud", 0) * 0.4 + courage * 0.3 - 0.35,
          "relief": 0.3 + t.get("kind", 0) * 0.3 + (0.35 if rescuer else 0.0),
          "shaken": 0.15 + (1.0 - n.body.energy) * 0.5 + fear * 0.4 + sad * 0.3}
    for k in sc:
        sc[k] += random.uniform(0.0, 0.2)
    how = max(sc, key=sc.get)
    town = _town_name(H, n)
    if how == "relief" and rescuer is not None:
        line = _pick(H, n, "rescued_thanks", name=(H.name_of(rescuer) or "").split(" ")[0], town=town)
    else:
        line = _pick(H, n, "freed_" + how, kin=_kin(H, n), town=town)
    _say(H, n, line, "shout" if how in ("flee", "rage") else None)
    _think(H, n, "tether.off", now)
    br = mgr.brains.get(n.id)
    if br is None:
        return
    hp = mgr.entity_pos(holder) if holder else None
    near = hp is not None and math.dist(hp, n.pos) < 30.0
    try:
        if how == "flee" and near:
            br.switch(A.Flee(threat=holder), mgr)
        elif how == "rage" and near and courage > 0.6 and anger > 0.5 and n.body.health() > 0.5 and mgr.entity_alive(holder) \
                and math.dist(hp, n.pos) < 10.0:
            br.switch(A.Fight(target=holder), mgr)
        elif how == "rage":
            br.switch(A.Emote(kind="rage", line=None), mgr)
        elif how == "shaken":
            br.switch(A.Emote(kind="despair", line=None), mgr)
    except Exception:
        errors.report("the Hollow: what she does when the tether is off", who=n.id)


def _to_sling(H, n, h, rt, now):
    """Out cold (or limp) on the cord: it stiffens, and the grav-field carries her behind its holder."""
    tet = n.d["tether"]
    tet["sling"] = True
    tet["m"] = "limp"
    br = H.s.npcs.brains.get(n.id)
    if br is not None and br.current is not None:
        br.finish(H.s.npcs, interrupted=True)
    rt["woke"] = None
    rt["wake_said"] = False
    _place_sling(H, n, h, rt, _tt(H))


def _wake_slung(H, n, holder, now):
    """She comes round floating behind it."""
    m = n.mind
    m.feel("surprise", 0.6, holder, "I woke up floating behind it", None, now)
    m.feel("fear", 0.5, holder, "it's carrying me off and I can't move", None, now)
    tet = n.d.get("tether")
    if tet is not None:
        tet["m"] = "panic" if m.emotions.get("fear", 0.0) > 0.6 else "struggle"     # (hold.m: awake in the field)
    _say(H, n, _pick(H, n, "tether_limp_wake", captor=H.name_of(holder), kin=_kin(H, n)))
    _think(H, n, "tether_limp_wake", now)


def _lead(H, n, h, rt, now, first=False):
    """Awake on the cord: led."""
    br = H.s.npcs.brains.get(n.id)
    if br is None:
        return False
    if isinstance(br.current, Tethered) and br.current.holder == (n.d.get("tether") or {}).get("by"):
        return True
    rt["sw"] = _tt(H)
    return br.switch(Tethered(holder=(n.d.get("tether") or {}).get("by"), first=first), H.s.npcs)


def _set_down_lead(H, n, h, rt, now):
    """Awake in the sling for a while: set down behind the holder and led on the cord."""
    tet = n.d["tether"]
    tet["sling"] = False
    tet["m"] = "enter"
    _set_down(H, n, near=(n.pos[0], h.pos[1] + 1.0, n.pos[2]))
    if nav.embedded(H.s.world, n.pos) or math.hypot(n.pos[0] - h.pos[0], n.pos[2] - h.pos[2]) > TETHER_LEN:
        back = _trail_back(rt["trail"], h.pos, 1.5)
        _set_down(H, n, near=((back[0], back[1] + 1.0, back[2]) if back else (h.pos[0], h.pos[1] + 1.0, h.pos[2])))
    n.anim = "idle"
    rt["clear"] = None
    _lead(H, n, h, rt, now, first=True)


def _go_with(H, n, hid):
    """Her holder left the world (far from the player) with her on its cord: she goes with it (her place in the index is
    its place; the index's 'tow' tells the hive's background which of its units has her)."""
    mgr = H.s.npcs
    sm_h = mgr.index.get(hid) or {}
    rt = getattr(n, "tow_rt", None)
    _close_doors(H, n, rt, force=True)
    mgr.release(n.id)
    sm = mgr.index.get(n.id)
    if sm is not None:
        sm["tow"] = hid
        if sm_h.get("pos"):
            sm["pos"] = list(sm_h["pos"])
            sm["pos_valid"] = True
            try:
                mgr._note_loose(n.id, sm["pos"])
            except Exception:
                pass
    _state(H)["ids"].discard(n.id)


def _tether_step(H, n, dt, tt, now, sec):
    s = H.s
    mgr = s.npcs
    p = s.player
    tet = n.d["tether"]
    rt = _rt(n)
    hid = tet.get("by")
    rt["by"] = hid
    if not target_ok(n.sex, n.age):
        return tether_off(H, n, "admin")         # (made younger than 18: let go at once)
    if n.d.get("ahold"):
        n.d.pop("tether", None)                  # (in a device now: its hold is the hold)
        return
    h = _holder(H, hid)
    if h is None:
        sm = mgr.index.get(hid)
        if sm is not None and sm.get("alive") and tt < rt.get("wait", 0.0):
            return                               # its holder is just coming into the world (the activation pass)
        if sm is None or not sm.get("alive"):
            return tether_off(H, n, "holder_dead")
        if math.hypot(n.pos[0] - p.pos[0], n.pos[2] - p.pos[2]) > GO_WITH_R:
            return _go_with(H, n, hid)
        return tether_off(H, n, "holder_gone")
    by_player = h is p
    if not _alive(h):
        return tether_off(H, n, "holder_dead")
    if by_player:
        if math.dist(h.pos, n.pos) > 14.0:
            return tether_off(H, n, "holder_gone")
    elif h.body.unconscious:
        return tether_off(H, n, "holder_down")  # felled: its claw opens
    elif h.d.get("ahold") or h.d.get("display") or h.state == "capsule":
        return tether_off(H, n, "holder_gone")
    _trail_add(rt, h.pos)
    if tet.get("sling"):
        if not _limp(n):
            if rt.get("woke") is None:
                rt["woke"] = tt
                if not rt.get("wake_said"):
                    rt["wake_said"] = True
                    _wake_slung(H, n, hid, now)
            elif tt - rt["woke"] >= WAKE_LEAD and n.body.consciousness >= 0.45:
                return _set_down_lead(H, n, h, rt, now)
        else:
            rt["woke"] = None
            tet["m"] = "limp"
        _place_sling(H, n, h, rt, tt)
        return
    if _limp(n):
        return _to_sling(H, n, h, rt, now)
    if sec:
        br = mgr.brains.get(n.id)
        if br is not None and not isinstance(br.current, Tethered) and mgr.engaged.get(n.id, 0) <= now:
            _lead(H, n, h, rt, now)
        _belief(H, n, hid, now)
    _clamp(H, n, h, rt, dt, tt)
    if rt["opened"]:
        _close_doors(H, n, rt)


# ====================================================================== the crown
def _break_kind(H, n, cr):
    """How her will breaks through: freeze, stagger, whisper a plea, claw at the crown or bolt for the gate - by her."""
    t = n.tags
    em = n.mind.emotions
    courage = n.stats.get("courage", 0.5)
    fear, anger = em.get("fear", 0.0), em.get("anger", 0.0)
    tired = clamp(1.0 - n.body.energy)
    sc = {"freeze": 0.3 + t.get("calm", 0) * 0.3 + (1.0 - courage) * 0.2 + n.stats.get("willpower", 0.5) * 0.2,
          "stagger": 0.25 + tired * 0.5,
          "plea": 0.25 + t.get("kind", 0) * 0.3 + t.get("anxious", 0) * 0.3 + fear * 0.3,
          "claw": 0.2 + anger * 0.6 + t.get("aggressive", 0) * 0.3 + courage * 0.2,
          "bolt": 0.1 + courage * 0.5 + t.get("rebellious", 0) * 0.4 + n.values.get("freedom", 0.5) * 0.3 - tired * 0.6}
    for k in sc:
        sc[k] += random.uniform(0.0, 0.2)
    k = max(sc, key=sc.get)
    return k, {"freeze": (2.0, 4.0), "stagger": (1.5, 3.0), "plea": (2.5, 4.0), "claw": (2.0, 3.5), "bolt": (3.0, 6.0)}[k]


def pulse(H, n, why="will"):
    """The crown punishes (or commands): its spines flare, pain through the skull, her will knocked back, its grip a
    little tighter for next time.  The browser sees crown[1] jump to 1 and fade over PULSE_S.  (A device's mind may call
    it too: the loom punishing slow hands - why="loom" says nothing for her.)"""
    try:
        _pulse(H, n, why)
    except Exception:
        errors.report("the Hollow: a crown's pulse", who=getattr(n, "id", None))


def _pulse(H, n, why):
    cr = n.d.get("crown")
    if not cr:
        return
    now = H.now()
    cr["pulse"] = 1.0
    cr["will"] = round(float(cr.get("will", 0.0) or 0.0) * 0.3, 4)
    cr["g0"] = round(min(0.97, float(cr.get("g0") or cr.get("grip", GRIP0) or GRIP0) + 0.02), 3)
    cr["n"] = int(cr.get("n", 0) or 0) + 1
    by = cr.get("by")
    H.s.app.broadcast({"t": "fx", "kind": "hollow_pulse", "id": n.id})
    b = n.body
    try:
        from .devices import ache, sense
        ache(b, "head", 0.35, add=True)
        sense(b, "head", "pain", 0.6, source=None)
    except Exception:
        pass
    m = n.mind
    m.feel("fear", 0.3, by, "the crown burned white inside my skull", None, now)
    m.feel("anger", 0.08 + n.tags.get("proud", 0) * 0.1, by, "it punishes me for being myself", None, now)
    if why == "will" and not n.body.unconscious:
        _say(H, n, _pick(H, n, "crown.pulse"))
        _think(H, n, "crown.pulse", now)


def _crown_grip(H, n, cr, hive):
    """The crown's hold right now: its own grip, weaker as the hive's chord falters (reach) and its power fails - and in
    a factory hive as the nerves of her deck do (x (0.7 + 0.3 nerve): economy_minds.md 2.2.  What a crowned pair of hands
    makes hears that line too, by itself: economy._grip_f)."""
    g0 = float(cr.get("g0") or cr.get("grip", GRIP0) or GRIP0)
    cr["g0"] = g0
    reach = float(hive.get("reach", 0.6) or 0.0)
    power = float(hive.get("power", 1.0) or 0.0)
    grip = g0 * (0.75 + 0.25 * clamp(reach / 0.6)) * (clamp(power / 0.3) if power < 0.3 else 1.0) * (0.7 + 0.3 * _nerve(hive, n))
    cr["grip"] = round(clamp(grip), 3)
    return cr["grip"]


def _nerve(hive, n):
    """The nerve line of the deck she stands on, 0..1 (1.0 in a hive that has none)."""
    line = (hive.get("eco") or {}).get("line") if isinstance(hive.get("eco"), dict) else None
    nv = line.get("nerve") if isinstance(line, dict) else None
    if not isinstance(nv, list) or not nv:
        return 1.0
    try:
        d = max(1, min(len(nv), int(ROUTE.deck_of(hive, n.pos) or 1))) - 1
        v = float(nv[d])
    except (TypeError, ValueError):
        return 1.0
    return clamp(v) if math.isfinite(v) else 1.0


def _screamed(H, n, cr, hive, now):
    """A scream through the nerves of her deck (economy_minds.md 7.5): for each, once, a crown may slip - SCREAM_P.  At
    the loom, on a wheel, her mind heard it (captive_mind: cm["scream_heard"]) and her own hands stop for a moment; one
    walking or standing under her crown hears it here, and her will breaks through (Crowned).  The hive hears whose crown
    it was, and a Keeper comes to settle her (alien_mind, alien_actions.HollowSettle).  True when it slipped."""
    ah = n.d.get("ahold")
    if ah:
        from . import captive_mind as CM
        t = CM._cm(n).pop("scream_heard", None)
        if not isinstance(t, (int, float)) or not 0.0 <= now - t <= 2.0 * SCREAM_S:
            return False
    else:
        from . import ambient as AMB
        t = AMB.record(H, hive, deck=max(1, min(3, int(ROUTE.deck_of(hive, n.pos) or 1))), now=now).get("scream_t")
        crt = _crt(n)
        if not isinstance(t, (int, float)) or not 0.0 <= now - t <= SCREAM_S or t <= crt.get("scream", -1e9):
            return False
        crt["scream"] = t
    if n.body.unconscious or random.random() >= SCREAM_P:
        return False
    if ah:
        m = next((x for x in CM._modes(ah.get("kind")) if CM._resisting(ah.get("kind"), x)), None)
        if m is None or not CM._force(H.devices._rt(n, now), ah.get("kind"), m, random.uniform(6.0, 10.0), now):
            return False
    else:
        cr["slip"] = True
    from . import chores as CH
    tab = CH.table(H, hive, "slipped")
    if len(tab) > 32:
        for k in sorted(tab, key=tab.get)[:16]:
            del tab[k]
    tab[n.id] = now
    return True


def _will(H, n, cr, now):
    """Her will under it: it grows with her willpower, anger, grief and the time she has worn the crown (less as she tires)."""
    crt = _crt(n)
    last = crt.get("wt")
    crt["wt"] = now
    if last is None:
        return float(cr.get("will", 0.0) or 0.0)
    dtc = clamp(now - last, 0.0, 5.0)
    em = n.mind.emotions
    t = n.tags
    sad = max(em.get("sadness", 0.0), em.get("grief", 0.0))
    hope = float((n.d.get("captive") or {}).get("hope", 0.6) or 0.6)
    worn = max(0.0, now - float(cr.get("t", now) or now)) / GAME_HOUR
    tired = clamp(1.0 - n.body.energy)
    rate = (0.0012 + 0.0055 * n.stats.get("willpower", 0.5) + 0.004 * em.get("anger", 0.0) + 0.0025 * max(sad, 1.0 - hope)
            + 0.0015 * min(1.0, worn / 24.0) + 0.002 * t.get("rebellious", 0) + 0.0015 * t.get("proud", 0)) * (1.0 - 0.6 * tired)
    will = clamp(float(cr.get("will", 0.0) or 0.0) + rate * dtc)
    cr["will"] = round(will, 4)
    return will


def _cantor_ok(H, hive):
    cid = hive.get("cantor")
    if not cid:
        return False
    sm = H.s.npcs.index.get(cid)
    return sm is None or bool(sm.get("alive", True))


def _gen(hive):
    try:
        return int(hive.get("gen", 1) or 1)
    except (TypeError, ValueError):
        return 1


def _devs_of(H, hive, kind):
    """The hive's devices of a kind (a factory's from its table: chores.of_kind)."""
    if _gen(hive) >= 2:
        from . import chores as CH
        return CH.of_kind(H, hive, kind)
    return H.devices.devices_of(hive, kind)


def _rostered(hive, nid):
    """The crowned kind the shift's roster has her at (cantor: eco["shift"]["roster"] {kind: [[women]]}), or None."""
    sh = (hive.get("eco") or {}).get("shift") if isinstance(hive.get("eco"), dict) else None
    ro = sh.get("roster") if isinstance(sh, dict) else None
    for k, groups in (ro.items() if isinstance(ro, dict) else ()):
        if k in KS.CROWNED and any(isinstance(g, (list, tuple)) and nid in g for g in groups or ()):
            return k
    return None


def _work_devs(H, hive, bad=None, now=0.0, first=None):
    """The free places of a hive's crowned work, a list a kind, in the order the crown wants them filled
    (kindspec.crown_order: the looms first - the hive's parts -, the power makers when its power runs low; in a factory
    hive the kind her roster names before any: first); bad: {dev id: until} - ones she found no way to lately."""
    out = []
    order = KS.crown_order(hive.get("power", 1.0))
    for kind in ((first,) if first in order else ()) + tuple(k for k in order if k != first):
        devs = []
        for dev in _devs_of(H, hive, kind):
            if dev.get("broken") or not dev.get("on", True) or (dev.get("st") or {}).get("jam"):
                continue
            if bad and bad.get(dev["id"], -1e9) > now:
                continue
            if H.devices.free_slot(dev) is None:
                continue
            devs.append(dev)
        out.append(devs)
    return out


def _nearest(devs, pos):
    best, bd = None, 1e18
    for dev in devs:
        st = dev.get("stand") or dev["a"]
        dd = (st[0] + 0.5 - pos[0]) ** 2 + (st[2] + 0.5 - pos[2]) ** 2 + ((st[1] - pos[1]) * 2.0) ** 2
        if dd < bd:
            best, bd = dev, dd
    return best


def _spawn_spot(H, hive, n):
    """Where an idle thrall stands and waits: the nearest of the hive's spawn points."""
    spots = [c for c in ((hive.get("a") or {}).get("spawn") or ()) if c]
    if not spots:
        return [int(math.floor(n.pos[0])), int(math.floor(n.pos[1] + 0.05)), int(math.floor(n.pos[2]))]
    p = n.pos
    return list(min(spots, key=lambda c: (c[0] + 0.5 - p[0]) ** 2 + (c[2] + 0.5 - p[2]) ** 2 + ((c[1] - p[1]) * 2.0) ** 2))


def _task_ok(H, n, cr, task):
    k = (task or {}).get("k")
    if k == "idle":
        return True
    if k not in ("device", "vine"):
        return False
    hive, dev = H.devices.get(task.get("dev"))
    if dev is None or dev.get("broken") or hive is None or hive.get("id") != cr.get("hive"):
        return False
    if k == "vine":
        return dev["kind"] in KS.kinds_with_hook("serve", _gen(hive))
    if not dev.get("on", True) or float(hive.get("power", 1.0) or 0.0) <= POWER_FAIL:
        return False
    if _failing(H, n):
        return False                             # (her body failing: no machine takes her - the vine, or rest, till clear)
    occ = dev.get("occ") or ()
    return any((not o) or o == n.id for o in occ)


def _failing(H, n):
    """Her body failing (devices.failing: past a vital floor's soft mark, or let out by it and not yet clear)?"""
    try:
        from .devices import failing
        return bool(failing(H, n))
    except Exception:
        errors.report("the Hollow: the crown asks if she is failing", who=getattr(n, "id", None))
        return False


def _assign(H, n, cr, task=None):
    """What the crown wants of her now (when nobody has said): the vine when she is hungry or thirsty, else a free loom
    seat or a place on the wheel (the wheel first when the hive's power is low) - never while her body is failing
    (devices.failing: the vital floor let her out of one; the devices would refuse her) - else to stand and wait."""
    hive = H.hives.get(cr.get("hive"))
    task = task or {}
    if hive is None:
        cr["task"] = {"k": "idle"}
        return cr["task"]
    b = n.body
    if (b.hunger > 0.6 or b.thirst > 0.6) and task.get("k") != "vine":
        vines = [v for kind in KS.kinds_with_hook("serve", _gen(hive)) for v in _devs_of(H, hive, kind) if not v.get("broken")]
        v = _nearest(vines, n.pos)
        if v is not None:
            keep = task.get("k") == "device" or float(task.get("until", 0.0) or 0.0) > H.now()
            cr["task"] = {"k": "vine", "dev": v["id"], "prev": task if keep else None}
            return cr["task"]
    if float(task.get("until", 0.0) or 0.0) > H.now() and _task_ok(H, n, cr, task):
        return task                              # (the hive's own order, for as long as it said)
    if task.get("k") in ("vine", "device") and _task_ok(H, n, cr, task):
        return task
    if b.energy > 0.12 and not _failing(H, n):   # (failing - the vital floor let her out: she stands and waits, fed, till clear)
        for devs in _work_devs(H, hive, _crt(n).get("bad"), H.now(), first=_rostered(hive, n.id)):
            dev = _nearest(devs, n.pos)
            if dev is not None:
                cr["task"] = {"k": "device", "dev": dev["id"]}
                return cr["task"]
    if task.get("k") == "idle" and task.get("at"):
        return task
    cr["task"] = {"k": "idle", "at": _spawn_spot(H, hive, n)}
    return cr["task"]


def _serve(H, n, hive, dev):
    """Fed at the Nutrient Vine: the vine's own serve(H, hive, dev, n) (dev_vine.py: False when it had nothing for her),
    else - no such hook, or it failed - the gel straight into her (hunger, thirst).  True when she was fed."""
    k = None
    try:
        from .devices import KINDS
        k = KINDS.get((dev or {}).get("kind")) or KINDS.get("vine")
    except Exception:
        k = None
    fn = getattr(k, "serve", None) if k is not None else None
    if fn is not None:
        try:
            return fn(H, hive, dev, n) is not False
        except Exception:
            errors.report("the Hollow: the vine's serve", who=n.id)
    b = n.body
    b.hunger = max(0.0, b.hunger - 0.55)
    b.thirst = max(0.0, b.thirst - 0.6)
    b.starve = max(0.0, b.starve - 0.3)
    b.dehyd = max(0.0, b.dehyd - 0.3)
    return True


BREAK_LABEL = {"freeze": "fighting the crown", "stagger": "reeling under the crown", "plea": "whispering a plea under the crown",
               "claw": "clawing at the crown", "bolt": "running from the crown"}


@A.register
class Crowned(ROUTE.LegWalk, A.Action):
    """Under a Thrall Crown: it walks her - a steady, puppet-smooth pace - where the hive wants her (crown["task"]): a
    Labor Loom's seat or the Dynamo's wheel (devices.put takes over there, the crown kept on), the Nutrient Vine, a place
    to stand and wait.  Her will breaks through now and then (freeze, stagger, plea, claw, bolt) until a pulse."""
    name = "crowned"
    label = "walking under the crown"
    group = "work"
    interruptible = False
    crown_ok = True
    tether_ok = True
    ahold_ok = False

    def start(self, npc, ctx):
        cr = npc.d.get("crown")
        self.H = _H_of(ctx)
        if not cr or npc.d.get("ahold") or npc.body.unconscious or self.H is None:
            return False
        self.brk = None
        self.after = 0.0
        self.eat_t = None
        self.key = None
        self.arrived = False
        self.stuck_n = 0
        self.bolting = False
        self.next_check = 0.0
        self.next_line = random.uniform(8.0, 14.0)
        npc.sitting = None
        npc.sleeping = False
        npc.pose = None
        # (the crown is the hive's key, and walks her as the hive's own walk: every door it opens for her is shut - and a
        # seal-door locked again - behind her; her own habit back when it lets her go)
        self.cd0 = getattr(npc, "closes_doors", False)
        npc.closes_doors = True
        pl = npc.d.get("placed") or {}
        if pl.get("how") == "hollow" and ctx.now() - float(pl.get("t", -1e9) or -1e9) < 30.0:
            # just out of a machine (freed from the loom, the wheel stopped): the crown takes a while to find its task
            cr["task"] = {"k": "idle", "at": [int(math.floor(npc.pos[0])), int(math.floor(npc.pos[1] + 0.05)), int(math.floor(npc.pos[2]))],
                          "until": round(ctx.now() + random.uniform(25.0, 35.0), 1)}
        return True

    def _new_mover(self, npc, path):
        m = A.Action._new_mover(self, npc, path)
        if not self.bolting:
            m.speed = CROWN_PACE                 # the crown's pace, not hers: steady, no hesitation
        return m

    def stop(self, npc, ctx):
        super().stop(npc, ctx)                   # (the doors its walk opened shut behind her: Mover.release_doors)
        if hasattr(self, "cd0"):
            npc.closes_doors = self.cd0

    def _label(self, npc, text):
        if self.label != text:
            self.label = text
            npc.d["activity"] = text

    def step(self, npc, ctx, dt):
        cr = npc.d.get("crown")
        if not cr or npc.d.get("ahold"):
            return "done"
        self.t += dt
        H = self.H
        now = ctx.now()
        if self.brk is not None:
            return self._breaking(npc, ctx, dt, cr, now)
        if self.after > 0:
            self.after -= dt                     # seized by the pulse: reeling for a moment
            npc.anim = "dizzy"
            npc.vel[0] = npc.vel[2] = 0.0
            return "run"
        if self.eat_t is not None:
            return self._eat(npc, ctx, dt, cr, now)      # (fed first: her will can wait for the last mouthful)
        if cr.pop("slip", None) or float(cr.get("will", 0.0) or 0.0) > float(cr.get("grip", GRIP0) or GRIP0):
            self._break(npc, ctx, cr, now)       # (her will past its grip - or a scream in the nerves loosened it: _screamed)
            return "run"
        self.next_check -= dt
        task = cr.get("task") or {}
        if self.next_check <= 0 or not _task_ok(H, npc, cr, task):
            self.next_check = random.uniform(8.0, 14.0)
            task = _assign(H, npc, cr, task)
        k = task.get("k")
        goal = self._goal(task)
        if goal is None:
            cr["task"] = {"k": "idle"}
            self.next_check = 0.0
            npc.anim = "idle"
            return "run"
        key = (k, task.get("dev"), tuple(goal))
        if key != self.key:
            self.key = key
            self.arrived = False
            self.mover = None
            self.search = None
            near = {"device": 1.3, "vine": 1.3}.get(k, 0.8)
            # (a v2 hive: leg by leg over its portal graph - the crown that grips her is the hive's key - else one search)
            if not self.go_route(npc, ctx, goal, near=near, run=False, who=ROUTE.KEEPER, fallback_nodes=6000):
                return self._stuck(npc, cr)
        if not self.arrived:
            r = self.move(npc, ctx, dt)
            if r == "arrived":
                self.arrived = True
            elif r == "stuck":
                return self._stuck(npc, cr)
            else:
                moving = self.mover is not None and not self.mover.done
                npc.anim = "walk" if moving else "idle"
                self._label(npc, "walking under the crown")
                self._whisper(npc, ctx, dt, "crown.walk")
                return "run"
        npc.vel[0] = npc.vel[2] = 0.0
        if k == "device":
            why = H.devices.put(npc, task["dev"], by=cr.get("by"), how="crown")
            if why is None:
                return "run"                     # (Held runs her now: the crown stays on for the loom and the wheel)
            cr["task"] = {"k": "idle"}
            self.next_check = 0.0
            self.key = None
            return "run"
        if k == "vine":
            hive, dev = H.devices.get(task.get("dev"))
            if dev is not None:
                _serve(H, npc, hive, dev)
            self.servings = 1
            self.eat_t = random.uniform(5.0, 8.0)
            npc.mind.feel("disgust", 0.3, None, "the gel tastes of nothing and copper", None, now)
            self._label(npc, "eating at the Nutrient Vine")
            _say(H, npc, _pick(H, npc, "crown.vine"))
            _think(H, npc, "crown.vine", now)
            return "run"
        # waiting where it left her
        npc.anim = "idle"
        self._label(npc, "standing under the crown")
        self._whisper(npc, ctx, dt, "crown.wait")
        return "run"

    def _goal(self, task):
        k = task.get("k")
        if k in ("device", "vine"):
            hive, dev = self.H.devices.get(task.get("dev"))
            if dev is None:
                return None
            return list(dev.get("stand") or dev["a"])
        at = task.get("at")
        return list(at) if at else None

    def _stuck(self, npc, cr):
        self.stuck_n += 1
        self.key = None
        npc.anim = "idle"
        npc.vel[0] = npc.vel[2] = 0.0
        if self.stuck_n >= 3:
            self.stuck_n = 0
            task = cr.get("task") or {}
            if task.get("k") in ("device", "vine") and task.get("dev"):
                _crt(npc).setdefault("bad", {})[task["dev"]] = self.H.now() + 90.0     # no way there: another seat, or wait
            # (nowhere to go: she stands where the crown lost its way)
            cr["task"] = {"k": "idle", "at": [int(math.floor(npc.pos[0])), int(math.floor(npc.pos[1] + 0.05)), int(math.floor(npc.pos[2]))]}
            self.next_check = random.uniform(10.0, 20.0)
        return "run"

    def _whisper(self, npc, ctx, dt, key):
        self.next_line -= dt
        if self.next_line > 0:
            return
        self.next_line = random.uniform(12.0, 22.0)
        H = self.H
        mgr = H.s.npcs
        other = None
        for o in mgr.active.values():
            if o is not npc and o.alive and not o.body.unconscious and (o.d.get("crown") or o.d.get("ahold")) \
                    and math.dist(o.pos, npc.pos) < 4.0:
                other = o
                break
        if other is not None and random.random() < 0.35:
            _say(H, npc, _pick(H, npc, "loom.whisper", name=other.d.get("first")))     # to the woman beside her
        else:
            _say(H, npc, _pick(H, npc, key, kin=_kin(H, npc)))
        if random.random() < 0.4:
            _think(H, npc, key, ctx.now())

    def _eat(self, npc, ctx, dt, cr, now):
        self.eat_t -= dt
        npc.anim = "eat"
        npc.vel[0] = npc.vel[2] = 0.0
        if self.eat_t <= 0:
            task = cr.get("task") or {}
            b = npc.body
            # (one portion of gel is a bowl's worth: the crown keeps her at the basin, a portion every few seconds, until
            # she is fed or the pods are dry - never more than five)
            if task.get("k") == "vine" and (b.hunger > 0.35 or b.thirst > 0.35) and getattr(self, "servings", 1) < 5:
                hive, dev = self.H.devices.get(task.get("dev"))
                if dev is not None and _serve(self.H, npc, hive, dev):
                    self.servings = getattr(self, "servings", 1) + 1
                    self.eat_t = random.uniform(2.5, 4.0)
                    return "run"
            self.eat_t = None
            self.servings = 1
            prev = task.get("prev")
            cr["task"] = prev if (prev and _task_ok(self.H, npc, cr, prev)) else {"k": "idle"}
            self.key = None
            self.next_check = 0.0 if not prev else random.uniform(8.0, 14.0)
        return "run"

    def _break(self, npc, ctx, cr, now):
        """Her will outgrows its grip: a moment of her own."""
        H = self.H
        kind, (lo, hi) = _break_kind(H, npc, cr)
        if kind == "bolt":
            hive = H.hives.get(cr.get("hive")) or {}
            gate = (hive.get("a") or {}).get("gate_out")
            self.bolting = True
            if gate and int(hive.get("gen", 1) or 1) >= 2:
                # (v2) for the way out, leg by leg, as far as the doors let her: the crown's grip broken, she has no key -
                # with them shut, to the first door between her and the gate
                ok = False
                if math.dist(gate, npc.pos) < max(90.0, float(hive.get("r", 44.0)) + 40.0):
                    goal = gate
                    try:
                        if ROUTE.plan_route(H, hive, npc.pos, gate, who=ROUTE.CAPTIVE, near=1.5) is None:
                            nd = ROUTE.nearest_door(H, hive, npc.pos, ROUTE.CAPTIVE, to=gate)
                            goal = list(nd[0]) if nd is not None else None
                    except Exception:
                        errors.report("the Hollow: a thrall's bolt", who=npc.id)
                        goal = None
                    ok = bool(goal) and self.go_route(npc, ctx, goal, near=1.5, run=True, who=ROUTE.CAPTIVE, fallback_nodes=4000)
            else:
                ok = bool(gate) and math.dist(gate, npc.pos) < 90.0 and self.go(npc, ctx, gate, near=1.5, run=True, max_nodes=4000)
            if not ok:
                self.bolting = False
                kind, lo, hi = "freeze", 2.0, 4.0
        else:
            self.mover = None
            self.search = None
        self.brk = {"k": kind, "t": 0.0, "d": random.uniform(lo, hi)}
        self.key = None
        self.eat_t = None
        self._label(npc, BREAK_LABEL[kind])
        crt = _crt(npc)
        crt["brk"] = kind
        npc.mind.feel("hope", 0.3, None, "for a moment the crown let go of me", None, now)
        _say(H, npc, _pick(H, npc, "crown." + kind, kin=_kin(H, npc)))
        _think(H, npc, "crown.break", now)

    def _breaking(self, npc, ctx, dt, cr, now):
        b = self.brk
        b["t"] += dt
        k = b["k"]
        if k == "bolt":
            r = self.move(npc, ctx, dt)
            npc.anim = "run"
            if r in ("arrived", "stuck", "door", "capsule"):
                b["t"] = b["d"]
        else:
            npc.vel[0] = npc.vel[2] = 0.0
            npc.anim = {"freeze": "look_around", "stagger": "dizzy", "plea": "pray", "claw": "cry"}.get(k, "idle")
            if k == "freeze":
                npc.look = ("yaw", npc.yaw + math.sin(b["t"] * 1.3) * 1.1)
        if b["t"] >= b["d"]:
            pulse(self.H, npc)                   # it notices, and seizes her again
            self.brk = None
            self.bolting = False
            self.mover = None
            self.search = None
            self.key = None
            self.after = random.uniform(0.8, 1.4)    # (and then on with whatever it had her doing)
            npc.look = None
            npc.vel[0] = npc.vel[2] = 0.0
            _crt(npc).pop("brk", None)
            self._label(npc, "walking under the crown")
        return "run"


def crown_on(H, n, hive, by):
    """A Thrall Crown clamped on her head (by: the alien that did it, or its Cantor).  Out of any device she is walked to
    work at once; in one (a loom, the wheel: devices.put calls this) the device runs her and the crown stays on.  Her
    will starts from her willpower and courage.  True when it is on."""
    try:
        return _crown_on(H, n, hive, by)
    except Exception:
        errors.report("the Hollow: a crown clamped on", who=getattr(n, "id", None))
        return False


def _crown_on(H, n, hive, by):
    s = H.s
    mgr = s.npcs
    if hive is None or n is None or not n.alive or not target_ok(n.sex, n.age, n.alive):
        return False
    if not n.d.get("taken") and not takeable(n):
        return False                             # (a crown makes her the hive's: asked at that moment)
    d = n.d
    if d.get("display") or d.get("capsule") or n.state == "capsule":
        return False
    now = H.now()
    old = d.get("crown")
    if old and old.get("hive") == hive["id"]:
        old.setdefault("g0", float(old.get("grip", GRIP0) or GRIP0))
        old.setdefault("pulse", 0.0)
        _state(H)["ids"].add(n.id)
        return True
    if d.get("tether"):
        tether_off(H, n, "crown")                # (the crown walks her now: no need of a cord)
    ah = d.get("ahold")
    if not ah:
        br = mgr.brains.get(n.id)
        if br is not None and br.current is not None:
            br.finish(mgr, interrupted=True)
        if by != s.player.id:
            try:
                H.strip(n, by, why="crown")
            except Exception:
                errors.report("the Hollow: stripped at the crown", who=n.id)
    if not d.get("taken"):
        # (crowned before she was ever taken - a thrall made on the spot: she is the hive's from now on)
        try:
            a = mgr.active.get(by) if by else None
            if a is not None and is_hollow(a) and not ah:
                H.take(n, by, how="crown")
            if not d.get("taken"):
                H.mark_taken(d, hive, by, how="crown", stage="taken")
                sm = mgr.index.get(n.id)
                if sm is not None:
                    sm["ax"] = "captive"
                    sm["taken"] = {"hive": hive["id"], "stage": "taken"}
        except Exception:
            errors.report("the Hollow: the record of a crowned woman", who=n.id)
    wp = n.stats.get("willpower", 0.5)
    courage = n.stats.get("courage", 0.5)
    will0 = clamp(0.1 + 0.3 * wp + 0.15 * courage + 0.1 * n.tags.get("rebellious", 0))
    d["crown"] = {"hive": hive["id"], "by": by, "t": round(now, 1), "grip": GRIP0, "g0": GRIP0,
                  "task": {"k": "device", "dev": ah.get("dev")} if ah else {"k": "idle"}, "will": round(will0, 3), "pulse": 1.0, "n": 0}
    n.crown_rt = None
    _state(H)["ids"].add(n.id)
    m = n.mind
    m.feel("surprise", 0.8, by, "spines closed round my skull", None, now)
    m.feel("fear", 0.7 * (1.25 - courage), by, "something is inside my head, moving me", None, now)
    m.feel("anger", 0.1 + n.tags.get("proud", 0) * 0.3 + n.tags.get("rebellious", 0) * 0.3, by, "it took my own body from me", None, now)
    if by:
        m.adjust(by, like=-0.5, trust=-0.7, fear=0.5)
    m.remember(now, "captive", "They clamped a crown of black spines on my head, and my body stopped being mine", by,
               [round(v) for v in n.pos], -0.95, 0.95, tags=["captive", "hollow", "crown"])
    _belief(H, n, by, now)
    s.app.broadcast({"t": "fx", "kind": "hollow_crown", "id": n.id})
    if not n.body.unconscious:
        _say(H, n, _pick(H, n, "crown.on"))
        _think(H, n, "crown.on", now)
    if not ah and not n.body.unconscious:
        br = mgr.brains.get(n.id)
        if br is not None:
            br.switch(Crowned(), mgr)
    return True


def crown_off(H, n, why="prised", by=None, conn=None):
    """The crown off her head: prised (by a rescuer: she convulses - dazed, a headache, sedated a while), power or cantor
    (it goes slack and she wakes from it, dazed); gently - released (with her device's release: the player's panel, a
    rescuer's pull) or bound (the session clock's bound sets her down at the stand): inert, her belief gone, no prise,
    no scar, no alarm of its own (GENTLE); quietly: device (the hive takes it off to put her elsewhere), capture, admin,
    death.  The crown itself is inert after (the rescuer's - else it drops at her feet)."""
    try:
        _crown_off(H, n, why, by, conn)
    except Exception:
        errors.report("the Hollow: a crown off", who=getattr(n, "id", None))
        try:
            n.d.pop("crown", None)
        except Exception:
            pass


def crown_off_record(H, rec, why="prised", by=None, conn=None):
    """The crown off someone out of the world (her record): freed from the loom or the wheel where the world was not
    round her (the player's panel freeing a woman beyond sight, a rescuer far off).  As crown_off does it in the world:
    the inert crown to whoever prised it off (the player's pack), the scar it leaves in her record; what she would feel
    (the convulsion, the daze) is over by the time she comes into the world.  Quiet reasons only take it off.  True when
    a crown came off."""
    try:
        cr = rec.pop("crown", None) if isinstance(rec, dict) else None
        if not cr:
            return False
        _state(H)["ids"].discard(rec.get("id"))
        if why in QUIET:
            return True
        s = H.s
        p = s.player
        rescuer = by if (by and why in ("prised", "released")) else None
        if rescuer is not None and rescuer == p.id:
            item = I.make("thrall_crown")
            left = p.inv.add(item)
            if left:
                s.entities.drop(left, (p.pos[0], p.pos[1] + 1.0, p.pos[2]))
            if conn is not None:
                try:
                    s.push_inventory(conn)
                except Exception:
                    pass
        if why in GENTLE:
            _let_belief_go(rec)                     # (off with her release or the bound: no prise, no scar - GENTLE)
            return True
        now = H.now()
        worn = max(0.0, now - float(cr.get("t", now) or now))
        _scar(H, rec, H.hives.get(cr.get("hive")), "crown",
              0.25 + min(0.35, worn / (12.0 * GAME_HOUR) * 0.35) + min(0.25, 0.04 * int(cr.get("n", 0) or 0)))
        return True
    except Exception:
        errors.report("the Hollow: a crown off (background)", who=(rec or {}).get("id") if isinstance(rec, dict) else None)
        return False


def _drop_crown(H, n, to, conn):
    s = H.s
    try:
        item = I.make("thrall_crown")
    except Exception:
        return
    p = s.player
    if to is not None and to == p.id:
        left = p.inv.add(item)
        if left:
            s.entities.drop(left, (p.pos[0], p.pos[1] + 1.0, p.pos[2]))
        if conn is not None:
            try:
                s.push_inventory(conn)
            except Exception:
                pass
        return
    s.entities.drop(item, (n.pos[0], n.pos[1] + 0.8, n.pos[2]))


def _crown_off(H, n, why, by, conn):
    s = H.s
    mgr = s.npcs
    cr = n.d.pop("crown", None)
    n.crown_rt = None
    if not cr:
        return
    if not n.d.get("tether"):
        _state(H)["ids"].discard(n.id)
    br = mgr.brains.get(n.id)
    if br is not None and isinstance(br.current, Crowned):
        br.finish(mgr, interrupted=True)
    s.app.broadcast({"t": "fx", "kind": "hollow_crown", "id": n.id, "off": True, "why": why})
    if why in QUIET or not n.alive:
        return
    now = H.now()
    hive = H.hives.get(cr.get("hive"))
    b = n.body
    in_dev = bool(n.d.get("ahold"))
    if why in GENTLE:
        # off with her device's release or at the bound: inert, her belief gone - no prise, no scar, no alarm, no daze
        # (the release raised the one alarm; her mind's own reaction to the release follows from the device)
        rescuer = by if (by and why == "released") else None
        _drop_crown(H, n, rescuer, conn)
        if not in_dev:
            _set_stage(H, n, "loose")
        _let_belief_go(n)
        _released(H, n, cr.get("by"), rescuer, "crown", why, now)
        return
    rescuer = by if (by and why == "prised") else None
    _drop_crown(H, n, rescuer, conn)
    worn = max(0.0, now - float(cr.get("t", now) or now))
    _scar(H, n, hive, "crown", 0.25 + min(0.35, worn / (12.0 * GAME_HOUR) * 0.35) + min(0.25, 0.04 * int(cr.get("n", 0) or 0)))
    from .devices import ache
    if why == "prised":
        # torn out of her nerves: she convulses, then a crushing headache and a long daze
        b.effects.append(["sedation", 0.4, 60.0])
        ache(b, "head", 0.55, add=True)
        _say(H, n, _pick(H, n, "crown.prised"), "scream")
        n.mind.feel("fear", 0.4, None, "it tore out of my head", None, now)
        dur = random.uniform(6.0, 9.0)
    else:
        b.effects.append(["sedation", 0.25, 30.0])
        ache(b, "head", 0.25, add=True)
        _say(H, n, _pick(H, n, "crown.slack"))
        dur = random.uniform(7.0, 11.0)
    if not in_dev:
        _set_stage(H, n, "loose")
    _let_belief_go(n)
    if rescuer is not None:
        _alarm(H, hive, n.id, rescuer, "a Thrall Crown")
    _released(H, n, cr.get("by"), rescuer, "crown", why, now)
    if not in_dev and not n.body.unconscious and br is not None:
        try:
            br.switch(A.Disoriented(dur=dur), mgr)   # dazed: a hand to the head, a few unsteady steps, a long look round
        except Exception:
            errors.report("the Hollow: dazed after the crown", who=n.id)


def _crown_step(H, n, dt, tt, now, sec):
    cr = n.d["crown"]
    p = float(cr.get("pulse", 0.0) or 0.0)
    if p > 0:
        cr["pulse"] = round(max(0.0, p - dt / PULSE_S), 3)
    if not sec:
        return
    if not target_ok(n.sex, n.age):
        return crown_off(H, n, "admin")
    hive = H.hives.get(cr.get("hive"))
    if hive is None or hive.get("dead") or float(hive.get("power", 1.0) or 0.0) <= POWER_FAIL:
        return crown_off(H, n, "power")         # no power, no chord: the crown goes slack
    if not _cantor_ok(H, hive):
        return crown_off(H, n, "cantor")
    _crown_grip(H, n, cr, hive)
    if hive.get("eco"):
        _screamed(H, n, cr, hive, now)
    if n.d.get("ahold"):
        return                                   # (at the loom, on the wheel: the device's mind has her will)
    _will(H, n, cr, now)
    _belief(H, n, cr.get("by"), now)
    if n.body.unconscious or n.d.get("tether"):
        return
    mgr = H.s.npcs
    br = mgr.brains.get(n.id)
    crt = _crt(n)
    if br is not None and not isinstance(br.current, Crowned) and mgr.engaged.get(n.id, 0) <= now and tt - crt["sw"] > 1.0:
        crt["sw"] = tt
        br.switch(Crowned(), mgr)


def crown_task(H, n, task, hold=None):
    """The hive sets what the crown walks her to ({"k": "device", "dev": id}, {"k": "vine", "dev": id}, {"k": "idle",
    "at": [x, y, z]}): for the Cantor's orders and a Keeper's, instead of leading her by hand.  hold: clock seconds the
    crown keeps to it before it looks for work of its own again (default: a minute to stand, a few seconds otherwise).
    False when it is not a task she can do."""
    try:
        cr = n.d.get("crown")
        if not cr or not isinstance(task, dict) or not _task_ok(H, n, cr, task):
            return False
        task = dict(task)
        hold = float(hold) if hold is not None else (60.0 if task.get("k") == "idle" else 0.0)
        if hold > 0:
            task["until"] = round(H.now() + hold, 1)     # (kept to, through a save too, before it looks for work again)
        cr["task"] = task
        br = H.s.npcs.brains.get(n.id)
        if br is not None and isinstance(br.current, Crowned):
            br.current.key = None
            br.current.next_check = random.uniform(8.0, 14.0)
        return True
    except Exception:
        errors.report("the Hollow: a crown's task", who=getattr(n, "id", None))
        return False


# ====================================================================== the hooks' entry points
def candidates(br, ctx, n, out, add, sch):
    """For a tethered or crowned person (hooks.brain): only her hold's action.  True: these are all."""
    d = n.d
    tet = d.get("tether")
    cr = d.get("crown")
    if not (tet or cr):
        return False
    if n.body.unconscious or d.get("ahold"):
        return True                              # carried, or the device's: nothing of her own
    if tet:
        if not tet.get("sling"):
            add(6.0, Tethered, "I'm on their tether", holder=tet.get("by"))
        return True
    add(6.0, Crowned, "The crown walks me")
    return True


def on_activate(H, n):
    """She came into the world: her hold's action resumed - led on the cord (its holder in the world, or coming), slung
    behind it, walked by the crown."""
    try:
        d = n.d
        if not (d.get("tether") or d.get("crown")):
            return
        if not n.alive:
            d.pop("tether", None)
            d.pop("crown", None)
            return
        _state(H)["ids"].add(n.id)
        sm = H.s.npcs.index.get(n.id)
        if sm is not None:
            if d.get("tether"):
                sm["tow"] = d["tether"].get("by")
            else:
                sm.pop("tow", None)
        if d.get("ahold"):
            return
        tet = d.get("tether")
        if tet:
            n.tow_rt = None
            rt = _rt(n)
            rt["by"] = tet.get("by")
            rt["wait"] = _tt(H) + HOLDER_WAIT
            h = _holder(H, tet.get("by"))
            if h is None:
                return                           # (its holder is coming into the world too: the step waits a moment)
            rt["trail"] = [(h.pos[0], h.pos[1], h.pos[2])]
            if tet.get("sling") or _limp(n):
                tet["sling"] = True
                _place_sling(H, n, h, rt, _tt(H))
            else:
                _lead(H, n, h, rt, H.now())
            return
        if not n.body.unconscious:
            br = H.s.npcs.brains.get(n.id)
            if br is not None and not isinstance(br.current, Crowned):
                br.switch(Crowned(), H.s.npcs)
    except Exception:
        errors.report("the Hollow: a held person comes into the world", who=getattr(n, "id", None))


def step(H, dt):
    """Every tick, after the people moved (hollow.step runs after npcs.step): slings placed behind their holders, the led
    held to their cord, holders checked, crowns' pulses fading and their grip against the power and the chord; once a
    second the slower things.  Only those on a tether or under a crown in the world (a set, rebuilt every SCAN_S)."""
    try:
        _step(H, dt)
    except Exception:
        errors.report("the Hollow: tethers and crowns")


def _step(H, dt):
    s = H.s
    mgr = s.npcs
    st = _state(H)
    tt = _tt(H)
    now = H.now()
    if tt - st["scan"] >= SCAN_S:
        st["scan"] = tt
        ids = st["ids"]
        after = st["after"]
        for nid, n in mgr.active.items():
            d = n.d
            if d.get("tether") or d.get("crown"):
                ids.add(nid)
            sc = d.get("hollow_scar")
            if isinstance(sc, dict) and nid not in after and now - float(sc.get("t", -1e9) or -1e9) < 3 * GAME_DAY \
                    and ("tether" in (sc.get("kinds") or ()) or "crown" in (sc.get("kinds") or ())):
                after[nid] = float(sc.get("t", now))
    sec = tt - st["sec"] >= 1.0
    if sec:
        st["sec"] = tt
    for nid in list(st["ids"]):
        n = mgr.active.get(nid)
        if n is None or not n.alive or not (n.d.get("tether") or n.d.get("crown")):
            st["ids"].discard(nid)
            if n is not None:
                _close_doors(H, n, getattr(n, "tow_rt", None), force=True)
            continue
        if n.d.get("tether"):
            try:
                _tether_step(H, n, dt, tt, now, sec)
            except Exception:
                errors.report("the Hollow: a tow tether", who=nid)
        if n.d.get("crown") and nid in mgr.active:
            try:
                _crown_step(H, n, dt, tt, now, sec)
            except Exception:
                errors.report("the Hollow: a crown", who=nid)
    if sec and st["after"]:
        try:
            _flashbacks(H, st, now)
        except Exception:
            errors.report("the Hollow: a flashback")


def _flashbacks(H, st, now):
    """What a tether or a crown leaves: the sight of one of them (or of someone led or crowned) brings it back, and the
    nights bring it back.  The scar's 'fl' and 'nm' are shared with any other Hollow mind (one flashback at a time)."""
    mgr = H.s.npcs
    for nid, t0 in list(st["after"].items()):
        if now - t0 > 3 * GAME_DAY:
            st["after"].pop(nid, None)
            continue
        n = mgr.active.get(nid)
        if n is None or not n.alive or n.d.get("tether") or n.d.get("crown") or n.d.get("ahold"):
            continue
        sc = n.d.get("hollow_scar")
        if not isinstance(sc, dict):
            st["after"].pop(nid, None)
            continue
        sev = float(sc.get("sev", 0.0) or 0.0)
        if sev < 0.15 or now - float(sc.get("fl", -1e9) or -1e9) < 600.0 or now - t0 < 300.0:
            continue                             # (right after, and among them still, it is no memory: it is now)
        if H.hive_at(n.pos) is not None:
            continue
        kinds = [k for k in (sc.get("kinds") or ()) if k in ("tether", "crown")] or ["tether"]
        kind = kinds[-1]
        m = n.mind
        if n.sleeping:
            if now - float(sc.get("nm", -1e9) or -1e9) > GAME_DAY * 0.5 and random.random() < 0.01 + 0.03 * sev:
                sc["nm"] = sc["fl"] = round(now, 1)
                m.feel("fear", 0.25 + sev * 0.3, None, "a nightmare of the Hollow", None, now)
                m.remember(now, "dream", OWN_THOUGHTS["nightmare." + kind], None, None, -0.6, 0.5, tags=["private", "dream", "hollow"])
            continue
        trig = None
        for pc in getattr(n, "percepts", ()) or ():
            if pc.get("kind") == "person" and (pc.get("hollow") or pc.get("held") in ("tether", "crown")):
                trig = pc
                break
        if trig is None:
            continue
        sc["fl"] = round(now, 1)
        m.approach("fear", 0.3 + sev * 0.6, 0.6, trig.get("id"), "it brought the %s back" % ("cord" if kind == "tether" else "crown"),
                   None, now)
        m.approach("anxiety", 0.3 + sev * 0.5, 0.5, None, "I can't stop shaking", None, now)
        _think(H, n, "flashback." + kind, now)
        if random.random() < 0.4:
            _say(H, n, _pick(H, n, "flashback"))


# ====================================================================== carried bodies (a ship's beam, a tether's sling)
def update_carried(H, n, dt, gh, now):
    """The whole update of someone carried - lifted in a ship's beam (ufo.py places her) or slung on a tether (step places
    her): the body ticks lightly (no gravity: the carrier has her), the mind goes on, sensations are felt, consciousness
    comes back as it does; awake in a beam she flails and cries out, awake in a sling she knows she is being carried."""
    try:
        _carried(H, n, dt, gh, now)
    except Exception:
        errors.report("the Hollow: someone carried", who=getattr(n, "id", None))
        n.vel = [0.0, 0.0, 0.0]


def _carried(H, n, dt, gh, now):
    s = H.s
    mgr = s.npcs
    b = n.body
    if not n.alive:
        if n.state != "dead":
            mgr._death(n, b.cause_of_death or "carried off by the Hollow")
        return
    beam = n.d.get("beam")
    tet = n.d.get("tether")
    awake = not b.unconscious
    env = s.weather.env_at(n.pos)
    env["warmth"] = C.outfit_warmth(n.outfit)
    env["exertion"] = 0.3 if (beam and awake) else 0.05
    evs = b.tick(dt * s.clock.scale, env, gh)
    for e in evs:
        if e == "death":
            mgr._death(n, b.cause_of_death or "carried off by the Hollow")
            return
        if e == "faint":
            mgr.say(n, None)
        if e == "vomit":
            s.app.broadcast({"t": "fx", "kind": "vomit", "id": n.id})
    n.mind.decay(dt)
    if int(now) % 5 == 0 and int(now - dt) % 5 != 0:
        flags = mgr._need_ctx(n)
        flags.update(threat=True, sitting=False, sleeping=False, private=False, leisure=False, working=False)
        n.mind.tick_needs(5 * s.clock.scale / 50.0, flags)
        n.mind.intents.tick(now, 5 * s.clock.scale / 50.0)
    n.vel = [0.0, 0.0, 0.0]
    n.fall_start = None
    n.on_ground = False
    n.sitting = None
    n.sleeping = False
    n.crouch = False
    n.anim = "idle"                              # (the snapshot's hold poses her: hooks.snapshot)
    crt = getattr(n, "carry_rt", None)
    if crt is None:
        crt = n.carry_rt = {"look": 0.0, "line": now + random.uniform(1.0, 2.5), "beam": None}
    awake = not b.unconscious
    if awake:
        if b.sensations:
            sens, b.sensations = b.sensations, []
            for ev in sens:
                src = ev.get("source")
                toucher = None
                if src == s.player.id:
                    toucher = {"id": src, "name": s.player.name}
                elif src in mgr.active:
                    toucher = {"id": src, "name": mgr.active[src].d.get("first", "someone")}
                try:
                    appraise_touch(n, ev, toucher, "outdoors", now)     # (felt - but she can do nothing about it)
                except Exception:
                    pass
        if now >= crt["look"]:
            crt["look"] = now + 2.0
            try:
                mgr._perceive(n, now)
            except Exception:
                errors.report("the Hollow: a carried person looks about", who=n.id)
        if beam:
            _beam_mind(H, n, beam, crt, now)
        elif tet:
            n.look = ("ent", tet.get("by"))
            if now >= crt["line"]:
                crt["line"] = now + random.uniform(6.0, 10.0)
                key = "tether_limp_wake" if random.random() < 0.6 else "tether_panic"
                _say(H, n, _pick(H, n, key, captor=H.name_of(tet.get("by")), kin=_kin(H, n)), "help" if key == "tether_panic" else None)
            n.mind.approach("fear", 0.55, 0.05, tet.get("by"), "it's carrying me off and I can't move", None, now)
    else:
        n.look = None
    n.expression = n.mind.expression()
    if n.speech and now - n.speech_t > 6:
        n.speech = None


def _beam_mind(H, n, beam, crt, now):
    """Awake in a beam: the ground gone from under her - she flails, cries out, and it is the most frightening thing that
    has ever happened to her."""
    m = n.mind
    ufo = beam.get("ufo")
    if crt.get("beam") != ufo:
        crt["beam"] = ufo
        crt["line"] = now + random.uniform(3.5, 6.0)
        m.feel("surprise", 0.9, None, "the ground fell away under me", None, now)
        m.feel("fear", 0.85, None, "a light is pulling me up into the sky", None, now)
        m.remember(now, "captive", "A beam of light lifted me off the ground and up into one of their ships", None,
                   [round(v) for v in n.pos], -0.9, 0.95, tags=["captive", "hollow", "beam"])
        _say(H, n, _pick(H, n, "taken_beam", kin=_kin(H, n), town=_town_name(H, n)), "scream")
        _think(H, n, "taken", now)
    elif now >= crt["line"]:
        crt["line"] = now + random.uniform(4.0, 7.0)
        _say(H, n, _pick(H, n, "taken_beam", kin=_kin(H, n), town=_town_name(H, n)), "help")
    m.approach("fear", 0.9, 0.1, None, "a light is pulling me up into the sky", None, now)
    n.look = None


# ====================================================================== rescuers and words
def free(H, n, by, conn=None):
    """A rescuer frees her of her mobile hold: the cord broken (tether_off "freed" - "rescued" for anyone but the player),
    the crown prised off (crown_off "prised": the inert crown goes to the player's pack, conn: the inventory pushed).
    Returns a short text for a notice (None: nothing held her)."""
    try:
        s = H.s
        mine = by == s.player.id
        first = n.d.get("first") or n.name
        out = []
        if n.d.get("tether"):
            tether_off(H, n, "freed" if mine else "rescued", by=by)
            out.append(("You break the tow tether's cord and the clamp falls from %s's throat." % first) if mine
                       else "%s is free of the tow tether." % first)
        if n.d.get("crown"):
            crown_off(H, n, "prised", by=by, conn=conn)
            out.append(("You prise the crown off %s's head. She convulses, then sags, dazed." % first) if mine
                       else "%s is free of the crown." % first)
        return " ".join(out) or None
    except Exception:
        errors.report("the Hollow: freeing someone of a hold", who=getattr(n, "id", None))
        return None


def free_label(n):
    """The NPC menu's label for freeing her (None: nothing to free her of here)."""
    d = n.d
    if d.get("ahold"):
        return None
    if d.get("tether") and d.get("crown"):
        return "Free her"
    if d.get("tether"):
        return "Break the tether"
    if d.get("crown"):
        return "Prise the crown off"
    return None


def mode_words(n):
    """A few words for how she is right now (F6, the panels)."""
    tet = n.d.get("tether")
    if tet:
        if tet.get("sling"):
            return "slung limp behind her captor" if tet.get("m") in (None, "limp") else "awake, carried in a sling"
        return {"comply": "led on a tow tether", "plead": "pleading on a tow tether", "resist": "dragged on a tow tether",
                "panic": "panicking at a tow tether", "fight": "fighting a tow tether"}.get(tet.get("m"), "on a tow tether")
    cr = n.d.get("crown")
    if cr:
        k = (cr.get("task") or {}).get("k")
        brk = (getattr(n, "crown_rt", None) or {}).get("brk")
        if brk:
            return BREAK_LABEL.get(brk, "fighting the crown")
        return {"device": "walked to forced labour", "vine": "walked to the Nutrient Vine"}.get(k, "standing under the crown")
    if n.d.get("beam"):
        return "lifted in a beam"
    return None


def describe(H, n):
    """F6 detail: the hold in a dict (None: none)."""
    tet = n.d.get("tether")
    cr = n.d.get("crown")
    if not (tet or cr):
        return None
    out = {"words": mode_words(n)}
    if tet:
        out["tether"] = {"by": tet.get("by"), "holder": H.name_of(tet.get("by")), "sling": bool(tet.get("sling")), "mode": tet.get("m"),
                         "cord": round(float((getattr(n, "tow_rt", None) or {}).get("cord", 0.0)), 2)}
    if cr:
        out["crown"] = {"grip": cr.get("grip"), "will": cr.get("will"), "task": (cr.get("task") or {}).get("k"), "pulses": cr.get("n", 0)}
    return out


def _held_words(secs):
    h = secs / GAME_HOUR
    return "only a little while" if h < 1 else "for hours" if h < 12 else "for a day and more" if h < 48 else "for days"


def persona_clause(n, ctx):
    """What the language model is told of a tether or a crown on her (captive_mind's clause can include it): the
    restraint, what it is doing to her body right now, the fear and the helplessness, the only actions possible.  Never
    rating.persona_rule (that is the Display Stand's alone)."""
    d = n.d
    if d.get("ahold"):
        return ""
    tet = d.get("tether")
    cr = d.get("crown")
    if not (tet or cr):
        return ""
    name_of = getattr(ctx, "name_of", None)
    now = ctx.now() if hasattr(ctx, "now") else 0.0
    out = []
    try:
        if tet:
            who = name_of(tet.get("by")) if name_of else "one of the Hollow"
            how = _held_words(max(0.0, now - float(tet.get("t", now) or now)))
            if tet.get("sling"):
                out.append(" Right now you are a captive of the Hollow: a clamp of black chitin is locked round your throat, and its"
                           " stiffened cord holds you floating limp in a pale field behind %s, who carries you off like a sack of meal."
                           " You can barely move a finger." % who)
            else:
                mood = {"comply": "and you walk where it pulls you, afraid of what it will do if you do not",
                        "plead": "and you keep begging it to let you go",
                        "resist": "and you dig your heels in so that it has to drag you",
                        "panic": "and you are panicking, clawing at the clamp",
                        "fight": "and you are fighting it with everything you have"}.get(tet.get("m"), "")
                out.append(" Right now you are a captive of the Hollow: a clamp of black chitin is locked round your throat and %s leads"
                           " you on a cord of ribbed sinew, %s. Past its length the cord drags you whether you walk or not." % (who, mood))
            out.append(" It has had you %s; everything you carried was taken from you." % how)
        if cr:
            will, grip = float(cr.get("will", 0.0) or 0.0), float(cr.get("grip", GRIP0) or GRIP0)
            out.append(" A Thrall Crown of black chitin spines grips your skull, its needles in the back of your neck: it moves your"
                       " body for the hive - your legs walk where it wants them to and you can only whisper. You are still in there,"
                       " fighting it; %s." % ("right now it is slipping and you are almost yourself" if will > grip * 0.85
                                              else "it holds you fast, and every time you break free it burns white inside your head"))
        out.append(" You are frightened, angry and grieving in your own way, you know what is being done to you and you want to go"
                   " home. The only actions you can take are none, cry or nod.")
        if cr:
            out.append(" Speak only in short broken whispers.")
        if n.body.unconscious:
            out.append(" You are out cold: reply only with '...'.")
    except Exception:
        return ""
    return "".join(out)


# ====================================================================== for the alien minds
def holder_of(n):
    """Who holds her tether (an id), or None."""
    return (n.d.get("tether") or {}).get("by")


def led_by(H, holder):
    """Everyone in the world on this holder's tether(s)."""
    mgr = H.s.npcs
    out = []
    for nid in list(_state(H)["ids"]):
        n = mgr.active.get(nid)
        if n is not None and (n.d.get("tether") or {}).get("by") == holder:
            out.append(n)
    return out


def drag_of(H, holder):
    """How hard the women on its cords hold this holder back: a factor for its own walking speed (1.0 free .. 0.45 with
    someone fighting it at the end of the cord).  An alien's lead action multiplies its pace by this."""
    f = 1.0
    for n in led_by(H, holder):
        tet = n.d.get("tether") or {}
        if tet.get("sling"):
            f = min(f, 0.9)                      # (a limp weight in the field: a little slower)
            continue
        rt = getattr(n, "tow_rt", None) or {}
        L = float(tet.get("len", TETHER_LEN))
        over = float(rt.get("cord", 0.0)) - L
        if over > -0.3:
            res = float(getattr(n, "leash_res", 0.3))
            f = min(f, 1.0 - 0.6 * res * clamp((over + 0.3) / 1.5))
    return max(0.45, f)


def tug(H, n, pull=1.0):
    """The holder yanks the cord: she is jerked toward it for a moment, off balance (her action feels it)."""
    try:
        tet = n.d.get("tether")
        if not tet or tet.get("sling"):
            return False
        h = _holder(H, tet.get("by"))
        if h is None:
            return False
        now = H.now()
        if now - getattr(n, "tug_t", -1e9) < 0.8:
            return False
        n.tug_t = now
        d = math.hypot(h.pos[0] - n.pos[0], h.pos[2] - n.pos[2])
        if d < 1.2:
            return False
        n.tug = {"t": now, "dir": [(h.pos[0] - n.pos[0]) / d, (h.pos[2] - n.pos[2]) / d],
                 "pull": min(2.2, (0.6 + max(0.0, d - 1.5) * 0.6) * float(pull))}
        t = n.tags
        hot = t.get("proud", 0) + t.get("aggressive", 0) + t.get("rebellious", 0) > 0.7
        n.mind.feel("anger" if hot else "fear", 0.15, tet.get("by"), "it yanked the cord at my throat", None, now)
        return True
    except Exception:
        errors.report("the Hollow: a yank on the cord", who=getattr(n, "id", None))
        return False
