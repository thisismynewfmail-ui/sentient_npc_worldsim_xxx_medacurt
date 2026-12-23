"""The Memory Loom (docs/hollow.md "memory"; design 7.8): the reclined bone chair under a halo of fine contact filaments
resting on her hair - nothing pierces her, nothing hurts - that reads out what she knows.

A session takes about READ_H game hours (slower while her will shields a memory: ah["shield"] 0..1, set by her mind).
As it passes each threshold the hive takes, in order: her home town (always), the places she knows (her landmarks and
discoveries, the towns she knows, an explorer's whole guild map), the women she loves in her town (her kin and close
friends: lure profiles for the Masks) and a face (a pattern a Mask can grow).  Then her record is marked read and the Cantor moves her
on.  Afterwards - at the end of the session, or when she is taken out early - she cannot recall some of those names for a
while (med.memgap: each name back within one to three game days, never later than MEMGAP_MAX_D = 5 - gaps_now reads only
the ones still missing) and she comes out dazed for a moment (ah["dazed"]: her mind's business).  Nothing bleeds and
nothing aches: the filaments only rest on her hair.

The session lives on the device record (dev["sess"][slot]: {"nid", "p", "k" stages passed, "kin", "done", "after"}), so
it runs on out of the world (bg): the home town from the index at its threshold, the rest from her record, loaded once
when the session ends (through the background's own queue in a factory hive: background.io, a few records a beat).

The panel (Memory.controls, CONTROLS 4.4.6).  The filaments' dial slows the reading; "Still the filaments" lets it fall
still over FADE_S clock seconds ("still": when), and it takes nothing more of her until the hive's service sets them to
her again.  Neither keeps her in the chair for longer (audit F4: her session's end drops to when the reading would have
been through), and a reading let be half way counts as done (session_done).  Whoever lifts the halo lets the filaments
fall still first (give_back, audit D4): what she cannot recall afterwards is the same as after any reading - and less,
each name back within a game day, when they had lain still before she was lifted.  Scrambled ("lost"), a session's
reading runs to noise: the hive loses what it took from her in it, and she keeps every name.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..life.memory import GAME_HOUR, GAME_DAY
from . import economy as ECO
from . import panel as P
from . import panel_text as T
from . import target_ok
from .devices import register, lower_end
from .dev_basic import Memory as _Memory
from .dev_cradle import f_
from .dev_loom import _power, halted
from .panel import Wd as W

READ_H = 1.0                     # game hours for a whole session, unshielded
HOLD_H = 1.5                     # ... and how long the hive waits for it at most (its row's session)
SHIELD_K = 0.7                   # a full shield slows the reading this much
BG_SHIELD = 0.25                 # (out of sight her will still holds a little back)
STAGES = (("home", 0.15), ("places", 0.40), ("kin", 0.65), ("face", 0.85))
SHIELD_EVERY = 12.0              # clock seconds between two "shield" events
LURES_MAX = 6
PLACES_MAX = 24                  # places read from her own memories in one session
GAPS_MAX = 24
MEMGAP_D = (1.0, 3.0)            # game days a name she cannot recall stays gone ...
MEMGAP_SOFT_D = (0.4, 1.0)       # ... the filaments having lain still before the halo was lifted
MEMGAP_MAX_D = 5.0               # ... and never longer, whatever a record holds (the gaps are bounded: gaps_now)
FADE_S = 10.0                    # clock seconds a reading takes to fall still under a hand
SEES = {"home": "a door with a light in it", "town": "roofs, from above", "road": "a road going on", "map": "a map, inked in",
        "face": "a face that will not hold still", "blur": "noise"}      # st.img in words
NEXT = {"home": "the way to her town", "places": "the places she knows", "kin": "whom she loves", "face": "a face"}


def _sess(dev, slot, nid, now):
    ss = dev.get("sess")
    n = int(dev.get("slots", 1) or 1)
    if not isinstance(ss, list) or len(ss) != n:
        ss = dev["sess"] = [None] * n
    s = ss[slot] if 0 <= slot < n else None
    if not isinstance(s, dict) or s.get("nid") != nid:
        s = {"nid": nid, "p": 0.0, "k": 0, "t": round(now, 1), "kin": [], "done": False, "after": False}
        if 0 <= slot < n:
            ss[slot] = s
    return s


def session_of(dev, slot, nid):
    """Her session on this device, or None (none begun, or another woman's)."""
    ss = dev.get("sess")
    s = ss[slot] if isinstance(ss, list) and isinstance(slot, int) and 0 <= slot < len(ss) else None
    return s if nid and isinstance(s, dict) and s.get("nid") == nid else None


def no_longer(H, nid, p, r):
    """A hand slows a session that ends when it is through (a reading, a voice learned): she stays in the device no longer
    for it than it would have taken at the hive's own pace r (shares a game hour; p: how much is done) - audit F4: her
    session's end is only ever lowered."""
    if r > 1e-9:
        t = H.now() + max(0.0, 1.0 - f_(p)) / r * GAME_HOUR
        lower_end(H, nid, math.floor(t * 10.0) / 10.0)


def fade_s(s, t0, t1):
    """The clock seconds' worth of reading between t0 and t1: all of them - or, once a hand has stilled the filaments
    (s["still"]), what the reading still takes as it falls still over FADE_S."""
    at = f_(s.get("still"), None)
    if at is None or t1 <= at:
        return max(0.0, t1 - t0)
    u0, u1 = clamp((t0 - at) / FADE_S), clamp((t1 - at) / FADE_S)
    return max(0.0, at - t0) + FADE_S * max(0.0, (u1 - 0.5 * u1 * u1) - (u0 - 0.5 * u0 * u0))


def is_still(s, now):
    """Have the filaments fallen still on her (a hand stilled them, and the fade is over)?"""
    at = f_((s or {}).get("still"), None)
    return at is not None and f_(now) >= at + FADE_S


def pace(hive, dev, s, shield, dial=None):
    """The share of a whole reading the filaments take in a game hour, falling still aside: the hive's power, their dial
    (or `dial`: 1.0, the hive's own setting), her will holding back; none once the reading is done."""
    if (s or {}).get("done"):
        return 0.0
    d = P.dial(dev, "filaments") if dial is None else dial
    return _power(hive, dev) * d * (1.0 - SHIELD_K * clamp(f_(shield))) / READ_H


def _explorer(H, nid):
    X = getattr(H.s, "explorers", None)
    try:
        return bool(X is not None and X.is_explorer(nid))
    except Exception:
        return False


def _img(H, s):
    """What the light cloud over her head shows while the filaments read (the stage being read now)."""
    k = int(s.get("k", 0) or 0)
    if s.get("lost"):
        return ["blur"]
    if k == 0:
        return ["home", "town"]
    if k == 1:
        return ["road", "map"] if _explorer(H, s.get("nid")) else ["road", "town"]
    if k in (2, 3):
        return ["face"]
    return ["home", "face"]


def _view_n(n):
    """What the filaments read in someone in the world."""
    return {"id": n.id, "town": n.d.get("town"), "family": n.d.get("family") or {}, "rel": n.mind.rel or {},
            "mem": n.mind.memories or [], "knows": n.d.get("knows_towns") or [],
            "voice": bool((n.d.get("med") or {}).get("voice"))}


def _view_rec(rec, sm):
    mind = rec.get("mind") or {}
    return {"id": rec.get("id"), "town": rec.get("town") or (sm or {}).get("town"), "family": rec.get("family") or {},
            "rel": mind.get("rel") or {}, "mem": mind.get("memories") or [], "knows": rec.get("knows_towns") or [],
            "voice": bool((rec.get("med") or {}).get("voice") or ((sm or {}).get("med") or {}).get("voice"))}


# ====================================================================== what is read
def read_home(H, hive, nid, tid):
    """Her home town into the hive's knowledge (learned or not before, she feels it taken: True when she has one)."""
    t = H.town(tid) if tid else None
    if t is None:
        return False
    H.learn_town(hive, t, how="memory", by=nid)
    return True


def read_places(H, hive, view, now):
    """The places she knows: (towns learned, places learned, a guild map read)."""
    nid = view["id"]
    s = H.s
    towns = places = 0
    kp = hive.setdefault("known_places", {})
    for tid in list(view.get("knows") or ())[:32]:
        t = H.town(tid)
        if t is not None and H.learn_town(hive, t, how="memory", by=nid):
            towns += 1
    for m in reversed(list(view.get("mem") or ())):
        if not isinstance(m, dict) or m.get("kind") not in ("landmark", "discovered"):
            continue
        w = m.get("where")
        if not isinstance(w, (list, tuple)) or len(w) < 3:
            continue
        tags = [str(x) for x in (m.get("tags") or ())]
        if "town" in tags or "hidden_town" in tags:
            t = next((s.town_by_id.get(x) for x in tags if s.town_by_id.get(x) is not None), None)
            if t is not None and H.learn_town(hive, t, how="memory", by=nid):
                towns += 1
            continue
        if places >= PLACES_MAX:
            continue
        try:
            x, z = int(w[0]), int(w[2])
            y = int(w[1]) if w[1] is not None else None
        except (TypeError, ValueError):
            continue
        key = str(m.get("place") or "%s@%d,%d" % (m.get("kind"), x, z))
        if key in kp:
            continue
        kind = next((x for x in tags if x in ("site", "ruin", "peak", "shop")), m.get("kind"))
        kp[key] = {"kind": kind, "x": x, "y": y, "z": z, "what": str(m.get("text") or "")[:80], "how": "memory", "by": nid,
                   "t": round(now, 1)}
        places += 1
    gmap = False
    X = getattr(s, "explorers", None)
    home = view.get("town")
    if X is not None and home:
        g = (getattr(X, "guilds", None) or {}).get(home)
        member = isinstance(g, dict) and nid in (g.get("members") or ())
        if not member:
            try:
                member = bool(X.is_explorer(nid))
            except Exception:
                member = False
        if member and isinstance(g, dict):
            for key, e in list((g.get("known") or {}).items()):
                if not isinstance(e, dict):
                    continue
                gmap = True
                t = s.town_by_id.get(e.get("id")) if e.get("kind") in ("town", "hidden_town") else None
                if t is not None:
                    if H.learn_town(hive, t, how="memory", by=nid):
                        towns += 1
                    continue
                if key not in kp:
                    kp[key] = {"kind": e.get("kind"), "name": e.get("name"), "x": e.get("x"), "y": e.get("y"), "z": e.get("z"),
                               "how": "memory", "by": nid, "guild": home, "t": round(now, 1)}
                    places += 1
    return towns, places, gmap


def read_kin(H, hive, view, now):
    """Lure profiles: the women she loves in her town - her mother, sisters, grown daughters, a woman partner, close women
    friends - alive, adult and not already the hive's.  Returns their ids, closest first."""
    nid = view["id"]
    idx = H.s.npcs.index
    fam = view.get("family") or {}
    cand = {}

    def add(oid, word, w):
        if oid and oid != nid and (oid not in cand or cand[oid][1] < w):
            cand[oid] = (word, w)
    add(fam.get("mother"), "mother", 1.0)
    for c in fam.get("children") or ():
        add(c, "daughter", 0.95)
    for sb in fam.get("siblings") or ():
        add(sb, "sister", 0.9)
    add(fam.get("spouse"), "partner", 0.9)
    for oid, r in (view.get("rel") or {}).items():
        if not isinstance(r, dict):
            continue
        k = r.get("kin")
        try:
            like = float(r.get("like", 0.0) or 0.0)
        except (TypeError, ValueError):
            like = 0.0
        if k == "mother":
            add(oid, "mother", 1.0)
        elif k == "child":
            add(oid, "daughter", 0.95)
        elif k == "spouse":
            add(oid, "partner", 0.9)
        elif k:
            add(oid, "kin", 0.8)
        elif like > 0.4:
            add(oid, "friend", 0.4 + 0.5 * min(1.0, like))
    lures = hive.setdefault("lures", {})
    out = []
    for oid, (word, w) in sorted(cand.items(), key=lambda kv: -kv[1][1]):
        sm = idx.get(oid)
        if not sm or not sm.get("alive") or sm.get("ax") or not target_ok(sm.get("sex"), sm.get("age")):
            continue                                      # (only adult women, and none the hive already has)
        if not view.get("town") or sm.get("town") != view.get("town"):
            continue                                      # (where the hive now knows to send a Mask)
        out.append(oid)
        old = lures.get(oid)
        if not isinstance(old, dict) or old.get("kin_of") == nid or (view.get("voice") and not old.get("voice")):
            lures[oid] = {"kin_of": nid, "name": sm.get("first") or str(sm.get("name") or "").split(" ")[0], "rel": word,
                          "voice": bool(view.get("voice")), "t": round(now, 1), "town": sm.get("town")}
        if len(out) >= LURES_MAX:
            break
    return out


def unlearn(hive, nid, s):
    """What this session took of her is lost to the hive: the towns, places and people it learned from her in it, and the
    face, are gone from its books - never her mark as read (nobody is sent back under the halo for it)."""
    t0 = f_(s.get("t")) - 0.2
    for book, whose in (("known", "by"), ("known_places", "by"), ("lures", "kin_of")):
        d = hive.get(book)
        if not isinstance(d, dict):
            continue
        for key in [k for k, e in d.items() if isinstance(e, dict) and e.get(whose) == nid and f_(e.get("t"), -1e18) >= t0
                    and (book == "lures" or e.get("how") == "memory")]:
            del d[key]
    if int(s.get("k", 0) or 0) >= len(STAGES):
        hive["faces"] = max(0, int(hive.get("faces", 0) or 0) - 1)
    s["kin"], s["map"], s["n"] = [], False, [0, 0]


def _gaps(med, kin, now, rng, soft=False):
    """The names of `kin` gone from her for a while (soft: the filaments lay still before the halo was lifted)."""
    gaps = med.get("memgap")
    if not isinstance(gaps, list):
        gaps = med["memgap"] = []
    gaps[:] = gaps_now(med, now)
    for oid in kin:
        gaps.append({"who": oid, "until": round(now + rng.uniform(*(MEMGAP_SOFT_D if soft else MEMGAP_D)) * GAME_DAY, 1)})
    if len(gaps) > GAPS_MAX:
        del gaps[:len(gaps) - GAPS_MAX]


def gaps_now(med, now):
    """The names she still cannot recall at `now` (med["memgap"] entries not yet back): a gap lasts one to three game days
    and never more than MEMGAP_MAX_D, whatever a record holds - the after-effect is bounded and fades by itself."""
    gaps = (med or {}).get("memgap") if isinstance(med, dict) else None
    out = []
    for g in gaps if isinstance(gaps, list) else ():
        if not isinstance(g, dict):
            continue
        try:
            until = float(g.get("until", 0.0) or 0.0)
        except (TypeError, ValueError):
            continue
        if now < until <= now + MEMGAP_MAX_D * GAME_DAY:
            out.append(g)
    return out


@register
class Memory(_Memory):

    # -- the panel (CONTROLS 4.4.6) -----------------------------------------------------------------------------------
    controls = P.Controls(
        head=[W.gauge("read", "Reading", src="fn:read", lo=0, hi=1, dec=2,
                      marks=[(STAGES[0][1], "her home", 1), (STAGES[1][1], "her places", 1), (STAGES[2][1], "her people", 2),
                             (STAGES[3][1], "a face", 2)], tip="How much of her the filaments have read.")],
        tabs={
            "held": [W.section("taken", "What it has taken", [
                        W.readout("got", "Taken", rows=[("home", "Her home", "fn:got_home"), ("places", "Her places", "fn:got_places"),
                                                         ("kin", "Her people", "fn:got_kin"), ("face", "A face", "fn:got_face")],
                                  scope="slot"),
                        W.readout("next", "Next", rows=[("what", "It reaches for", "fn:next"), ("when", "At this pace", "fn:next_in"),
                                                         ("done", "Read out", "fn:done_in")], scope="slot")]),
                     W.section("her", "What it does to her", [
                        W.meter("shield", "Holding back", src="fn:shield", lo=0, hi=1, dec=2, scope="slot",
                                tip="Her will in front of a memory: the reading slows."),
                        W.meter("headp", "Head pain", src="fn:headp", lo=0, hi=1, dec=2, scope="slot",
                                tip="The filaments rest on her hair. They should add nothing here."),
                        W.readout("lost", "Names she cannot find", rows=[("n", "Out of reach", "fn:gaps"), ("back", "The last is back", "fn:gaps_in")],
                                  scope="slot")]),
                     W.dial("filaments"), W.seq("out"),
                     W.button("free")],                 # (at any time: the gentle order above only spares her names)
            "machine": [W.readout("cloud", "The light cloud", rows=[("img", "It shows", "fn:cloud"), ("fil", "The filaments", "fn:fil")]),
                        W.wave("pulse", "The reading", src="fn:pulse", shape="tremor"),
                        W.flow("way", "Where it goes",
                               nodes=[{"id": "her", "label": "her hair", "x": 0.08, "y": 0.6}, {"id": "halo", "label": "the halo", "x": 0.36, "y": 0.35},
                                      {"id": "cloud", "label": "the cloud", "x": 0.64, "y": 0.35}, {"id": "book", "label": "the hive", "x": 0.92, "y": 0.6}],
                               edges=[{"id": "e1", "a": "her", "b": "halo", "res": "nerve"}, {"id": "e2", "a": "halo", "b": "cloud", "res": "nerve"},
                                      {"id": "e3", "a": "cloud", "b": "book", "res": "nerve"}], src="fn:way"),
                        W.spark("read_s", "Read", src="fn:read", lo=0, hi=1, every=2.0)],
            "hive": [W.readout("book", "What the hive has read", rows=[("towns", "Towns", "fn:b_towns"), ("places", "Places", "fn:b_places"),
                                                                        ("names", "Names to call with", "fn:b_names"), ("faces", "Faces laid by", "fn:b_faces")],
                               tip="Its Masks go where these lead.")]},
        dials=[P.Dial("filaments", "Slow the reading", unit="x", hive=1.0, lim=0.3, step=0.05, apply="scale_session",
                      effect="It takes less of her by the time her session ends; the end does not move.")],
        verbs=[
            P.Verb("still", "care", on="slot", label="Still the filaments",
                   when=lambda c: None if c.v["reading"] else "The filaments are still.",
                   tip="The reading falls still over ten seconds, and takes nothing more until the hive sets it going."),
            P.Verb("free", "release", on="slot", label="Lift the halo", fx="free",
                   tip="Still the filaments first and what they took comes back to her sooner."),
            P.Verb("scramble", "sabotage", label="Scramble the reading", effect="stale:reading", alarm=P.Alarm(found=0.05, why="noise"),
                   when=lambda c: ("It is noise already." if c.v["noise"] else "It is with the hive already." if c.v["through"]
                                   else None if (c.v["read"] or 0.0) > 0.05 else "Nothing read yet."),
                   tip="The hive loses all it has read of her in this session; she loses none of it.")],
        seqs=[P.Seq("out", "release", on="slot", label="Lift it gently", steps=[
            P.Step("still", done=lambda v: v["stilled"], run=lambda v: v["fading"], prog=lambda v: v["fade"]),
            P.Step("free", done=lambda v: v["occ"] is None, ready=lambda v: v["stilled"], why="Let the filaments fall still.")])],
        overload=True,
        cos=[P.Cos("halo", "color", "Halo glow", "#9fe8ff")],
        presets={"Hive": {"halo": "#9fe8ff"}, "Candle": {"halo": "#ffd9a0"}},
        logs={"taken": "Taken: {what}", "read": "{name} was read out", "stilled": "The filaments fell still over {name}",
              "again": "The filaments took {name} up again", "noise": "The reading of {name} ran to noise",
              "eased": "{name} was let be, partly read"},
        states={"reading": ("reading", 1), "fading": ("falling still", 1), "still": ("still", 0), "read": ("read out", 0),
                "noise": ("reading noise", 0)},
        exposure=("reading",), procedure=("st.img",))

    def lamp(self, H, hive, dev):
        nid = next((o for o in dev.get("occ") or () if o), None)
        if dev.get("broken") or dev.get("fault") or halted(dev) or nid is None:
            return None
        now = H.now()
        s = session_of(dev, 0, nid) or {}
        if s.get("done"):
            return "read"
        if s.get("still") is not None:
            return "still" if is_still(s, now) else "fading"
        return None if _power(hive, dev) <= 0.0 else "noise" if s.get("lost") else "reading"

    def _shield(self, n):
        return clamp(f_((n.d.get("ahold") or {}).get("shield"))) if n is not None else BG_SHIELD

    def exposure(self, H, hive, dev, slot, n, sm):
        """The share of her the filaments read in the hour ahead, or by her projected exit (audit F4)."""
        nid = n.id if n is not None else dev["occ"][slot]
        s = session_of(dev, slot, nid) or {}
        now = H.now()
        sec = fade_s(s, now, now + P.span_s(H, hive, dev, slot, self, n, sm))
        return {"reading": min(max(0.0, 1.0 - f_(s.get("p"))), pace(hive, dev, s, self._shield(n)) * sec / GAME_HOUR)}

    def exit_t(self, H, hive, dev, slot, n, sm):
        """When the reading will be through at the pace it has now (a goal session: audit F4); None - her session's own
        end - for one stilled, done or without power."""
        nid = n.id if n is not None else dev["occ"][slot]
        s = session_of(dev, slot, nid) or {}
        r = pace(hive, dev, s, self._shield(n))
        if r <= 1e-9 or s.get("still") is not None:
            return None
        return H.now() + max(0.0, 1.0 - f_(s.get("p"))) / r * GAME_HOUR

    def _no_longer(self, H, hive, dev, slot, nid):
        """A hand slows or stills her reading: she stays under the halo no longer for it."""
        s = session_of(dev, slot, nid) or {}
        no_longer(H, nid, s.get("p"), pace(hive, dev, s, self._shield(H.s.npcs.active.get(nid)), dial=1.0))

    def scale_session(self, H, hive, dev, slot, p, old, new):
        for i, nid in enumerate(dev.get("occ") or ()):
            if nid:
                self._no_longer(H, hive, dev, i, nid)

    def vals(self, H, hive, dev, slot, n, sm):
        now = H.now()
        occ = dev.get("occ") or []
        slot = slot if isinstance(slot, int) and 0 <= slot < len(occ) else 0
        nid = n.id if n is not None else occ[slot] if occ else None
        n = n if n is not None else H.s.npcs.active.get(nid) if nid else None
        s = (session_of(dev, slot, nid) or {"nid": nid, "p": 0.0, "k": 0}) if nid else {}
        p, k = clamp(f_(s.get("p"))), int(f_(s.get("k")))
        shield = self._shield(n) if nid else 0.0
        r = pace(hive, dev, s, shield) if nid else 0.0
        at = f_(s.get("still"), None)
        still, noise, through = is_still(s, now), bool(s.get("lost")), bool(s.get("done"))
        fading = at is not None and not still and not through
        reading = r > 0.0 and at is None
        k_now = clamp(1.0 - (now - at) / FADE_S) if at is not None else 1.0        # (how much of the reading still runs)
        fl = clamp(r * READ_H * k_now)
        b = {key: len(hive.get(key) or {}) for key in ("known", "known_places", "lures")}
        img = (dev.get("st") or {}).get("img") or ()
        out = {"read": round(p, 3) if nid else 0.0, "reading": reading, "fading": fading, "stilled": still or through,
               "fade": round(1.0 - k_now, 2), "noise": noise, "through": through,
               "still": at is not None or through, "rate": round(2.0 * clamp(_power(hive, dev) * (1.0 - SHIELD_K * shield) / 2.0), 3),
               "cloud": SEES.get(img[0], "something of hers") if img else "nothing: it is dark",
               "fil": ("dark: no power" if _power(hive, dev) <= 0.0 else "folded away" if not nid else "at rest: she is read out" if through
                       else "still" if still else "falling still" if fading else "reading"),
               "pulse": {"hz": round(1.6 * fl, 2), "amp": round(0.9 * fl, 2), "ph0": 0.0},
               "way": {"e": {"e1": round(fl, 2), "e2": round(fl, 2), "e3": 0.0 if noise else round(fl, 2)},
                       "n": {"her": 1 if fl > 0.0 else 0, "cloud": 2 if noise else 0}},
               "b_towns": b["known"], "b_places": b["known_places"], "b_names": b["lures"], "b_faces": int(f_(hive.get("faces"))),
               "shield": None, "headp": None, "next": None, "next_in": None, "done_in": None, "gaps": None, "gaps_in": None,
               "got_home": None, "got_places": None, "got_kin": None, "got_face": None}
        if not nid:
            return out
        sm = sm or H.s.npcs.index.get(nid) or {}
        lures = hive.get("lures") or {}
        cnt = s.get("n") if isinstance(s.get("n"), list) and len(s.get("n")) == 2 else (0, 0)
        names = [str((lures.get(o) or {}).get("name") or "?") for o in s.get("kin") or ()]
        not_yet = "lost in the noise" if noise else "no: let be" if through or at is not None else "not yet"
        town = (H.town(sm.get("town") or (n.d.get("town") if n is not None else None)) or {}).get("name")
        out.update({"got_home": (town or "she has none") if k >= 1 and not noise else not_yet,
                    "got_places": not_yet if k < 2 or noise else "nothing it did not know" if not any(cnt) else
                                  "%d town%s, %d place%s%s" % (cnt[0], "" if cnt[0] == 1 else "s", cnt[1], "" if cnt[1] == 1 else "s",
                                                               ", a whole map" if s.get("map") else ""),
                    "got_kin": (", ".join(names[:3]) + (" and %d more" % (len(names) - 3) if len(names) > 3 else "")
                                if names else "nobody it can call") if k >= 3 and not noise else not_yet,
                    "got_face": "one, for a Mask to grow" if k >= 4 and not noise else not_yet})
        if n is not None:
            out["shield"] = round(shield, 2)
            out["headp"] = round(clamp(f_(((n.body.parts or {}).get("head") or {}).get("pain"))), 2)
        gaps = gaps_now((n.d.get("med") if n is not None else sm.get("med")) or {}, now)
        out["gaps"] = "none" if not gaps else "%d name%s" % (len(gaps), "" if len(gaps) == 1 else "s")
        out["gaps_in"] = "in %s" % T.held_words(max(f_(g.get("until")) for g in gaps) - now) if gaps else "-"
        if through or k >= len(STAGES):
            out["next"] = "nothing more"
        else:
            out["next"] = NEXT[STAGES[k][0]] if not noise else "nothing it can keep"
            if reading:
                out["next_in"] = "in %s" % T.held_words(max(0.0, STAGES[k][1] - p) / r * GAME_HOUR)
        if reading:
            out["done_in"] = "in %s" % T.held_words((1.0 - p) / r * GAME_HOUR)
        return out

    # -- the player's hand --------------------------------------------------------------------------------------------
    def do_still(self, H, hive, dev, slot, arg, by, conn):
        nid = dev["occ"][slot]
        s = _sess(dev, slot, nid, H.now())
        self._no_longer(H, hive, dev, slot, nid)
        s["still"] = round(H.now(), 1)
        P.logged(H, dev, "stilled", 0, name=self._name(H, nid))
        return None

    def do_scramble(self, H, hive, dev, slot, arg, by, conn):
        nid = next((o for o in dev.get("occ") or () if o), None)
        s = session_of(dev, (dev.get("occ") or []).index(nid), nid) if nid else None
        if s is None:
            return False
        unlearn(hive, nid, s)
        s["lost"] = True
        n = H.s.npcs.active.get(nid)
        if n is not None and isinstance(n.d.get("ahold"), dict):
            n.d["ahold"].pop("got", None)
        P.logged(H, dev, "noise", 2, name=self._name(H, nid))
        return None

    def _name(self, H, nid):
        return P.first_name(H.s.npcs.active.get(nid) or H.s.npcs.index.get(nid) or nid)

    # -- the hive's own hand ------------------------------------------------------------------------------------------
    def retune(self, H, hive, dev, by):
        """The hive's service: the dial back to the hive's setting, and a stilled reading taken up again (her session's
        end stays where the hand that stilled it left it)."""
        moved = bool(super().retune(H, hive, dev, by))
        from .devices import hive_hand
        if hive_hand(H, hive, by):
            for i, nid in enumerate(dev.get("occ") or ()):
                s = session_of(dev, i, nid)
                if s is not None and s.get("still") is not None and not s.get("done"):
                    s.pop("still", None)
                    P.logged(H, dev, "again", 1, name=self._name(H, nid))
                    moved = True
        return moved

    def give_back(self, H, hive, dev, slot, nid, n):
        """Every way out lets the filaments fall still first (audit D4): nothing is read out of her as the halo lifts.
        They hold nothing of her body."""
        s = session_of(dev, slot, nid)
        if s is not None and not s.get("done") and s.get("still") is None:
            s["still"] = round(H.now(), 1)
        return 0.0

    def st0(self, dev):
        return {"on": False, "img": []}

    # -- in the world -------------------------------------------------------------------------------------------------
    def on_enter(self, H, hive, dev, slot, n, ah, now):
        s = _sess(dev, slot, n.id, now)
        ah["read"] = round(s["p"], 3)
        ah.pop("dazed", None)

    def tick(self, H, hive, dev, slot, n, ah, dtc, now):
        s = _sess(dev, slot, n.id, now)
        if s["done"]:
            return []
        if float(s["p"]) <= 0.0 and (n.d.get("taken") or {}).get("read"):
            # read already in this captivity (the index forgot it on a move): nothing new to take - she goes on at once
            s.update(p=1.0, k=len(STAGES), done=True, after=True)
            ah["read"] = 1.0
            sm = H.s.npcs.index.get(n.id)
            if sm is not None and isinstance(sm.get("taken"), dict):
                sm["taken"]["read"] = True
            return []
        shield = clamp(float(ah.get("shield", 0.0) or 0.0))
        r = pace(hive, dev, s, shield)
        h = fade_s(s, now - max(0.0, float(dtc)), now) / GAME_HOUR
        evs = []
        s["p"] = round(min(1.0, float(s["p"]) + r * h), 7)
        ah["read"] = round(s["p"], 4)
        if s["p"] > 0.05:
            ah["dazed"] = True                       # (the filaments are reading: whenever she comes out, she comes out dazed)
        if shield > 0.3 and r > 0 and h > 0 and now - float(ah.get("sh_t", -1e9)) >= SHIELD_EVERY:
            ah["sh_t"] = round(now, 1)
            evs.append("shield")
        view = None
        while s["k"] < len(STAGES) and s["p"] >= STAGES[s["k"]][1]:
            view = view or _view_n(n)
            ev = self._stage(H, hive, dev, STAGES[s["k"]][0], view, s, now)
            s["k"] += 1
            if ev:
                evs.append(ev)
        if not s.get("lost"):
            got = ah.setdefault("got", {})
            if s["k"] >= 1 and "home" not in got:
                got["home"] = (H.town(n.d.get("town")) or {}).get("name")
            if s["kin"]:
                got["kin"] = [((hive.get("lures") or {}).get(o) or {}).get("name") for o in s["kin"]]
            if s.get("map"):
                got["map"] = True
        if s["p"] >= 1.0:
            self._finish_live(H, hive, dev, n, ah, s, now)
            evs.append("read")
        return evs

    def _stage(self, H, hive, dev, name, view, s, now):
        """One threshold passed: what the hive takes, and the word her mind hears of it (nothing of a scrambled one)."""
        if s.get("lost"):
            return None
        nid = view["id"]
        ev = what = None
        if name == "home":
            if read_home(H, hive, nid, view.get("town")):
                ev, what = "taken_home", "the way to %s" % ((H.town(view.get("town")) or {}).get("name") or "her town")
        elif name == "places":
            towns, places, gmap = read_places(H, hive, view, now)
            s["map"], s["n"] = bool(gmap), [int(towns), int(places)]
            if towns or places or gmap:
                ev, what = "taken_map", "a whole map" if gmap else "the places she knows"
        elif name == "kin":
            s["kin"] = read_kin(H, hive, view, now)
            if s["kin"]:
                ev, what = "taken_kin", "whom she loves"
        elif name == "face":
            hive["faces"] = int(hive.get("faces", 0) or 0) + 1
            ev, what = "taken_face", "a face"
        if what:
            P.logged(H, dev, "taken", 1, what=what)
        return ev

    def _finish_live(self, H, hive, dev, n, ah, s, now):
        s["done"] = True
        s.pop("owe", None)
        tk = n.d.get("taken")
        if isinstance(tk, dict):
            tk["read"] = True
        sm = H.s.npcs.index.get(n.id)
        if sm is not None and isinstance(sm.get("taken"), dict):
            sm["taken"]["read"] = True
        if not s.get("after"):
            self._after_live(H, n, s, now)
        ah["dazed"] = True
        P.logged(H, dev, "read", 1, name=P.first_name(n))
        H.log("%s's memories were read out%s." % (n.name, ", to noise" if s.get("lost") else ""), hive.get("id"))

    def _after_live(self, H, n, s, now):
        """What a session leaves behind: some names gone for a while (bounded: gaps_now).  Nothing bleeds, nothing aches."""
        s["after"] = True
        rng = random.Random(hash64(n.id, int(now), "memgap"))
        _gaps(n.d.setdefault("med", {}), s.get("kin") or (), now, rng, is_still(s, now))

    def catch_up(self, H, hive, dev, slot, n, ah, dtc, now):
        sm = H.s.npcs.index.get(n.id) or {}
        if isinstance(sm.get("med"), dict) and sm["med"]:
            n.d.setdefault("med", {}).update(sm["med"])
        s = _sess(dev, slot, n.id, now)
        ah["read"] = round(s["p"], 3)

    def on_free(self, H, hive, dev, slot, nid, n, by, how):
        (dev.get("proc") or {}).pop("stale", None)      # (a scrambled reading was this session's alone)
        ss = dev.get("sess")
        if not isinstance(ss, list) or not (0 <= slot < len(ss)):
            return
        s = ss[slot]
        if isinstance(s, dict) and s.get("nid") == nid and float(s.get("p", 0.0)) > 0.05 and not s.get("after"):
            now = H.now()
            try:
                if s.get("owe"):
                    s["left"] = bool(is_still(s, now))   # (her record still to be read: _owed gives them, once it knows whom)
                elif n is not None:
                    self._after_live(H, n, s, now)
                else:
                    # lifted early out of the world: the names it took are gone a while (on the index's med, which her
                    # record takes when she is let go or comes back)
                    s["after"] = True
                    sm = H.s.npcs.index.get(nid)
                    if isinstance(sm, dict):
                        _gaps(sm.setdefault("med", {}), s.get("kin") or (), now, random.Random(hash64(nid, int(now), "memgap")),
                              is_still(s, now))
            except Exception:
                errors.report("the Memory Loom: lifted early", who=nid)
        ss[slot] = None

    # -- out of the world ---------------------------------------------------------------------------------------------
    def bg(self, H, hive, dev, slot, nid, sm, dtc, now):
        s = _sess(dev, slot, nid, now)
        if s["done"] or s.get("owe"):
            return
        if float(s["p"]) <= 0.0 and (sm.get("taken") or {}).get("read"):
            s.update(p=1.0, k=len(STAGES), done=True, after=True)
            return
        h = fade_s(s, now - max(0.0, float(dtc)), now) / GAME_HOUR
        s["p"] = round(min(1.0, float(s["p"]) + pace(hive, dev, s, BG_SHIELD) * h), 7)
        if s["k"] == 0 and s["p"] >= STAGES[0][1]:
            self._stage(H, hive, dev, "home", {"id": nid, "town": sm.get("town")}, s, now)
            s["k"] = 1
        if s["p"] >= 1.0:
            self._owe(H, hive, dev, nid, s, "read")

    def _owe(self, H, hive, dev, nid, s, what):
        """A reading over out of the world ("read" to its end, "part" eased at her session's): her record is read once and
        marked - in a factory hive by the background's queue, a few records a beat (background.io: 9.3; work() asks again
        for one the queue had no room for, or lost with the server), in a v1 hive at once."""
        s["owe"] = what
        if ECO.is_v2(hive):
            from . import background as BG
            BG.io(H, hive, ("memory", nid), self._owed, H, hive, dev, nid, s, loads=1, writes=1)
        else:
            self._owed(H, hive, dev, nid, s)

    def _owed(self, H, hive, dev, nid, s):
        """What a reading ended out of the world still has to take from her record: the thresholds it passed and the names
        it took, her record marked read.  (loads, writes) it did."""
        what = s.pop("owe", None)
        if what is None:
            return 0, 0
        now = H.now()
        mgr = H.s.npcs
        sm = mgr.index.get(nid) or {}
        n = mgr.active.get(nid)
        done0, s["done"] = bool(s.get("done")), True
        if n is not None:                                # (she came back into the world before the queue reached her)
            self._passed(H, hive, dev, _view_n(n), s, now)
            med, tk, io, name = n.d.setdefault("med", {}), n.d.get("taken"), (0, 0), n.name
        else:
            rec = mgr.load_record(nid)
            if rec is None:
                if isinstance(sm.get("taken"), dict):
                    sm["taken"]["read"] = True           # (nothing to read: let the Cantor move her on all the same)
                return 1, 0
            med, tk, io, name = rec.setdefault("med", {}), rec.get("taken"), (1, 1), rec.get("name") or nid
            if what == "read" and isinstance(tk, dict) and tk.get("read") and not done0:
                s.update(k=len(STAGES), after=True)      # (read before in this captivity: nothing new is taken)
                if isinstance(sm.get("taken"), dict):
                    sm["taken"]["read"] = True
                return 1, 0
            if isinstance(sm.get("med"), dict):
                med.update(sm["med"])                    # (the index mirror is newer than the record)
            self._passed(H, hive, dev, _view_rec(rec, sm), s, now)
        if isinstance(tk, dict):
            tk["read"] = True
        if isinstance(sm.get("taken"), dict):
            sm["taken"]["read"] = True
        if (what == "read" or s.get("left") is not None) and not s.get("after"):
            s["after"] = True
            _gaps(med, s.get("kin") or (), now, random.Random(hash64(nid, int(now), "memgap")), bool(s.get("left")))
        if n is None:
            mgr._write(rec)
            sm["med"] = dict(med)
        if what == "read":
            P.logged(H, dev, "read", 1, name=P.first_name(sm or nid))
            H.log("%s's memories were read out%s." % (name, ", to noise" if s.get("lost") else ""), hive.get("id"))
        return io

    # -- her session's end on the clock (integration F-1, audit F4) ---------------------------------------------------
    def session_done(self, H, hive, dev, slot, nid, n, sm, now):
        """Her session's end on the clock before the reading is done (a slow reading: her will holding back, the hive's
        power low, a hand on the dial): what was read so far is all the hive takes, and the reading counts as done for
        scheduling (audit F4) - her record marked read (the index's, and hers), so the Cantor moves her on ("read") and
        never sends her back for the rest.  Out of the world the thresholds the reading passed are taken from her record
        then, as at a session's end (what the same reading took in the world); nothing past them.  The names it took go
        missing a while when she leaves the chair (on_free, as for a woman taken out early): one set of gaps, never a
        second session's.  Nothing touches her body."""
        s = session_of(dev, slot, nid)
        if s is not None and (s.get("done") or s.get("owe")):
            return None                                  # (read to its end: _finish_live / _owed marks her)
        if s is None:
            s = {"nid": nid, "p": 0.0, "k": 0, "t": round(now, 1), "kin": []}
        s["done"] = True                                 # (no further threshold: the cloud goes dark, nothing more read)
        P.logged(H, dev, "eased", 0, name=self._name(H, nid))
        sm = sm if isinstance(sm, dict) else H.s.npcs.index.get(nid)
        if n is not None:
            self._passed(H, hive, dev, _view_n(n), s, now)
            tk = n.d.get("taken")
            if isinstance(tk, dict):
                tk["read"] = True
        elif isinstance(sm, dict):
            self._owe(H, hive, dev, nid, s, "part")
        if isinstance(sm, dict) and isinstance(sm.get("taken"), dict):
            sm["taken"]["read"] = True
        return None

    def _passed(self, H, hive, dev, view, s, now):
        """The thresholds her reading has passed and the hive has not yet taken (in order: STAGES)."""
        while s["k"] < len(STAGES) and float(s["p"]) >= STAGES[s["k"]][1]:
            self._stage(H, hive, dev, STAGES[s["k"]][0], view, s, now)
            s["k"] += 1

    # -- the device ---------------------------------------------------------------------------------------------------
    def work(self, H, hive, dev, dtc, now):
        """The tile's state from the sessions: the light cloud showing what the filaments read now, dark when they read
        nothing.  "on" in a factory hive is the machine's own switch (an empty chair waits for its next woman: the
        ledger and the hive's hands read it), in a v1 hive whether one reads."""
        st = dev.setdefault("st", {})
        occ = dev.get("occ") or []
        on = False
        img = []
        pw = _power(hive, dev)
        for slot, nid in enumerate(occ):
            s = session_of(dev, slot, nid)
            if s is None:
                continue
            if s.get("owe"):
                self._owe(H, hive, dev, nid, s, s["owe"])
            if not s.get("done") and pw > 0 and not is_still(s, now):
                on = True
                img = _img(H, s)
                break
        if ECO.is_v2(hive):
            on = not halted(dev) and not dev.get("broken")
        changed = on != bool(st.get("on")) or img != list(st.get("img") or [])
        st["on"] = on
        st["img"] = img
        return changed
