"""The factory's ambient record per deck and its event words to the held minds (economy_minds.md 7.5; plan.md WP-24):
the heartbeat, the breath, the bells, the haze, the Murmur, the dark, a breath strike, a relay scream, the shift.

update(H, hive, now) - beat2's step 8, each beat of a factory hive the player is near (background.ambient_on: a far or
remote hive keeps the record it had; nobody there is in the world to hear it) - brings each deck's record in
hive["eco"]["amb"][d - 1] up to now, keeping what others write into it (the Cantor's stop_t on a heart cut down, the
kinds' own events through event()):

    band, alarm, dark_t, light_t     the deck's power band (economy) and its last change into and out of FAILED (the
                                     economy's own fail_t / lit_t when it dated the change)
    shift_t, shift_n                 the last shift change (eco["shift"])
    kept_t                           when the record was last brought up to date: a change found after a gap of more
                                     than STALE_RS real seconds (the hive was far) happened unheard - not stamped as
                                     fresh, so it is never told as news when the player comes back
    disquiet                         the strongest ward disquiet on the deck (a device's st.dq: the Cantor's calm need)
    sights {hall: [kind, ...]}       the spectacle kinds (row amb.sight) working in each hall, for first sights (a machine with
                                     places: with somebody in it; one without: while it is on)
    strike_t, scream_t, stop_t       the last of each hive event (event(): the Lung, the Ganglion; the Cantor)
    bpm, steady, breath, stutter_t, bell, haze, murmur
                                     what a kind adds to its deck (row amb.adds): written by the kind's own hook,
                                     Kind.amb(H, hive, dev, rec, now) - the Heart, the Lung, the Carillon, the Censer
                                     and the Murmur when their waves bring them

A v1 hive's record is built from its single deck when a mind asks (record(): its power read as a band, its alarm) -
economy_minds.md 1.2: the ambient channel applies wherever the kinds exist.

Events to minds are pulled, not pushed: captive_mind.tick asks word() once a real second for a woman held in the world
(nothing is told out of the world - no mind runs there), and a loose or penned woman's choices (captive_mind.candidates)
ask loose_word() for the same record "for hope and fear only" (LOOSE: no forced mode, no line); each applies the one word
due, by WORDS' precedence, at most one every WORD_GAP real seconds a woman: its forced mode (when her kind has it), its feelings, hope, its line (amb.<word>,
or the spectacle kind's own sight.<kind> line from its klines module), a memory once.  An event is fresh within its
window (clock s) or, at a fast clock, since her last look.  on_return(): a woman coming back into the world reads the
last events she slept through - a stopped heart while she was away is a memory if she was awake to feel it, nothing
else.  Cost: a dict read a mind a second; update() is O(the hive's decks and its adding kinds) a near beat, and
O(the hive's devices) once every SCAN_S clock s (the sights and the ward disquiet - and at once when its devices change).

    update(H, hive, now), event(hive, key, now, deck=None), record(H, hive, dev=None, deck=None)
    word(H, n, hive, dev, kd, ah, cm, c, now) -> (word, row, extra) or None
    loose_word(H, n, hive, cm, now) -> (word, row, None) or None     (a loose or penned woman: hope and fear only)
    on_return(H, n, hive, dev, away, now) -> True when she remembered something
    forget(hid=None)                                 (a dropped hive's records and tables, or every hive's: the manager calls it)
"""
import math

from ..core import errors
from . import kindspec as KS

GAME_HOUR = KS.GAME_HOUR
WORD_GAP = 20.0                 # real seconds between two ambient words to one woman (Appendix A)
# word -> (window clock s, forced mode, seconds, [(feeling, amount, why)], hope, line key, memory once or None)
# in precedence order (economy_minds.md 7.5's table)
WORDS = (
    ("heart_stop", 60.0, "watch", 6.0, [("fear", 0.2, "the beat in the walls stopped")], 0.05, "amb.heart_stop",
     ("The great beat in the walls of their hive stopped, and for a moment everything held its breath", -0.4, 0.7)),
    ("dark", 30.0, "panic", 4.0, [("fear", 0.15, "the lights went out")], 0.05, "amb.dark", None),
    ("light", 30.0, None, 0.0, [], -0.05, "amb.light", None),
    ("strike", 30.0, "watch", 3.0, [("fear", 0.05, "the breath of the hall went wrong")], 0.0, "amb.strike", None),
    ("scream", 30.0, "watch", 3.0, [("surprise", 0.3, "a scream went through their nerves")], 0.1, "amb.scream", None),
    ("bells", 10.0, None, 0.0, [("anxiety", 0.1, "the bells, again"), ("fear", 0.05, "the bells, again")], 0.0, "amb.bells",
     None),
    ("haze", 120.0, None, 0.0, [], 0.0, "amb.haze", None),
    ("shift", 10.0, None, 0.0, [], 0.0, "amb.shift", None),
    ("sight", 0.0, "watch", 5.0, [("fear", 0.1, "what they do to the women here"), ("disgust", 0.05, "what they do here")],
     0.0, "sight.%s", ("I saw what %(noun)s does to the women held in it", -0.6, 0.65)),
)
ROW = {w[0]: w[1:] for w in WORDS}
# the first sight of a machine that holds nobody (a fixture: no places): it does nothing to a woman held in it, so nothing is said of one
FIXTURE_SIGHT = (0.0, "watch", 5.0, [("fear", 0.05, "what they keep in here"), ("surprise", 0.1, "I have never seen such a thing")],
                 0.0, "sight.%s", ("I saw %(noun)s at work in the hall where they hold me", -0.4, 0.5))
BRAVE = 0.6                     # courage at or over this: the dark is watched, not panicked at
SCAN_S = 5.0                    # clock s between two scans of a deck's devices (the sights, the ward disquiet); the band,
                                # the alarm, the shift and the kinds' own amb hooks are brought up every near beat
STALE_RS = 10.0                 # real s: a record not brought up to date for longer than this was not being kept (the hive
                                # far, or no mind asking) - a change found then happened unheard: it is not stamped as
                                # fresh (a band change the economy dated, fail_t / lit_t, keeps its own time)
KEEP = ("stop_t", "strike_t", "scream_t", "bpm", "steady", "breath", "stutter_t", "bell", "haze", "murmur")
_V1 = {}                        # hive id -> a v1 hive's record (runtime: built when a mind asks)
_DECKS = {}                     # hive id -> [key, {deck: [dev ids]}, {deck: [ids of kinds that add]}, last scan] (runtime)


def forget(hid=None):
    """What is kept of hive hid (a hive dropped) - or of every hive (None: a world unloaded) - let go.  Runtime only, and
    rebuilt when next asked for; a hive nothing is kept of is no error."""
    for kept in (_V1, _DECKS):
        if hid is None:
            kept.clear()
        else:
            kept.pop(hid, None)


def _f(v, d=None):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return d
    return float(v) if math.isfinite(v) else d


def _scale(H):
    try:
        return max(1e-6, float(H.s.clock.scale))
    except Exception:
        return 1.0


def _v2(hive):
    return isinstance(hive, dict) and hive.get("gen") == 2 and isinstance(hive.get("eco"), dict)


def _recs(hive):
    """The factory hive's three deck records (made whole)."""
    eco = hive["eco"]
    amb = eco.get("amb")
    if not (isinstance(amb, list) and len(amb) == 3):
        amb = eco["amb"] = [{}, {}, {}]
    for i in range(3):
        if not isinstance(amb[i], dict):
            amb[i] = {}
    return amb


def _by_deck(hive):
    """The hive's devices by deck, those whose kind adds to its deck's record, and the time of the last scan (cached
    until the devices change: a new cache scans at once)."""
    devs = hive.get("devices") or {}
    key = (id(devs), len(devs))
    got = _DECKS.get(hive.get("id"))
    if got is not None and got[0] == key:
        return got
    out = {1: [], 2: [], 3: []}
    adds = {1: [], 2: [], 3: []}
    for did in sorted(devs):
        d = KS.deck_index(devs[did]) + 1
        out[d].append(did)
        if ((KS.SPECS.get(devs[did].get("kind")) or {}).get("amb") or {}).get("adds"):
            adds[d].append(did)
    got = _DECKS[hive.get("id")] = [key, out, adds, None]
    return got


def update(H, hive, now):
    """Each deck's ambient record brought up to now (a factory hive the player is near; see the module's docstring)."""
    if not _v2(hive):
        return None
    try:
        from . import background as BG
        if not BG.ambient_on(H, hive):
            return None
    except Exception:
        pass
    from . import economy as ECO
    from . import devices as D
    eco = hive["eco"]
    amb = _recs(hive)
    pw = eco.get("power") or {}
    bands = pw.get("band") if isinstance(pw.get("band"), list) else ["full"] * 3
    sh = eco.get("shift") if isinstance(eco.get("shift"), dict) else {}
    alarm = round(max(0.0, min(1.0, _f(hive.get("alarm"), 0.0))), 3)
    devs = hive.get("devices") or {}
    cache = _by_deck(hive)
    by, adds = cache[1], cache[2]
    scan = cache[3] is None or now - cache[3] >= SCAN_S or now < cache[3]
    if scan:
        cache[3] = now
    scale = _scale(H)
    fail_t = pw.get("fail_t") if isinstance(pw.get("fail_t"), list) else []
    lit_t = pw.get("lit_t") if isinstance(pw.get("lit_t"), list) else []
    for d in (1, 2, 3):
        rec = amb[d - 1]
        kept = _f(rec.get("kept_t"))
        heard = kept is not None and 0.0 <= (now - kept) / scale <= STALE_RS     # (kept until now: a change is news)
        rec["kept_t"] = round(now, 1)
        b = bands[d - 1] if d - 1 < len(bands) and bands[d - 1] in KS.BANDS else "full"
        old = rec.get("band")
        if old != b:
            if b == "failed":
                t = _dated(fail_t, d, now, None)
                t = now if t is None and heard else t
                if t is not None:
                    rec["dark_t"] = round(t, 1)
            elif old == "failed":
                t = _dated(lit_t, d, now, rec.get("dark_t"))
                t = now if t is None and heard else t
                if t is not None:
                    rec["light_t"] = round(t, 1)
            rec["band"] = b
        rec["alarm"] = alarm
        n = sh.get("n")
        if isinstance(n, int) and n != rec.get("shift_n"):
            if rec.get("shift_n") is not None and heard:
                rec["shift_t"] = round(now, 1)
            rec["shift_n"] = n
        if scan:
            sights = {}
            dq = 0.0
            for did in by.get(d, ()):
                dev = devs.get(did)
                if dev is None:
                    continue
                st = dev.get("st") if isinstance(dev.get("st"), dict) else {}
                q = _f(st.get("dq"), 0.0)
                if q > dq:
                    dq = q
                a = (KS.SPECS.get(dev.get("kind")) or {}).get("amb") or {}
                if a.get("sight") and (any(dev.get("occ") or ()) or _fixture(dev["kind"])) and dev.get("on", True) and not dev.get("broken"):
                    hall = dev.get("hall") or dev.get("room")
                    lst = sights.setdefault(hall, [])
                    if dev["kind"] not in lst:
                        lst.append(dev["kind"])
            rec["sights"] = sights
            rec["disquiet"] = round(min(1.0, dq), 3)
        for did in adds.get(d, ()):
            dev = devs.get(did)
            k = D.KINDS.get(dev.get("kind")) if dev is not None else None
            fn = getattr(k, "amb", None) if k is not None else None
            if callable(fn):
                try:
                    fn(H, hive, dev, rec, now)
                except Exception:
                    errors.report("the Hollow: a kind's ambient record (%s)" % dev.get("kind"), who=hive.get("id"))
    return amb


def _fixture(kind):
    """A machine without places (its row's slots 0): nobody is ever in it, so it is a sight whenever it works."""
    return (KS.SPECS.get(kind) or {}).get("slots") == 0


def _dated(ts, d, now, after):
    """The economy's own time of deck d's band change (its fail_t / lit_t list), when it has one not in the future and
    not before `after` (the failure a light ends); else None."""
    t = _f(ts[d - 1]) if 0 <= d - 1 < len(ts) else None
    if t is None or t > now + 1e-6:
        return None
    a = _f(after)
    if a is not None and t < a - 1e-6:
        return None
    return t


def event(hive, key, now, deck=None):
    """A hive event into the ambient record: key one of strike_t, scream_t, stop_t, shift_t (or any key a kind adds),
    on one deck (1..3) or every deck (deck None).  Out of the world nobody hears it now; a woman coming back reads it
    in on_return."""
    if not _v2(hive):
        return False
    amb = _recs(hive)
    for d in ((1, 2, 3) if deck is None else (int(deck),)):
        if 1 <= d <= 3:
            amb[d - 1][key] = round(float(now), 1)
    return True


def _v1_record(H, hive, now):
    """A v1 hive's record, from its single deck: its power as a band (the economy's thresholds), its alarm."""
    rec = _V1.get(hive.get("id"))
    if rec is None or rec.get("_h") is not hive:
        rec = _V1[hive.get("id")] = {"_h": hive}
    last = _f(rec.get("_t"))
    if last is None or now - last >= 1.0 or now < last:
        heard = last is not None and 0.0 <= (now - last) / _scale(H) <= STALE_RS   # (no mind asked for a while: unheard)
        rec["_t"] = now
        try:
            from . import economy as ECO
            b = ECO.band(hive, {})
        except Exception:
            b = "full"
        old = rec.get("band")
        if old != b:
            if b == "failed" and old is not None and heard:
                rec["dark_t"] = round(now, 1)
            elif old == "failed" and heard:
                rec["light_t"] = round(now, 1)
            rec["band"] = b
        rec["alarm"] = round(max(0.0, min(1.0, _f(hive.get("alarm"), 0.0))), 3)
    return rec


def record(H, hive, dev=None, deck=None, now=None):
    """The ambient record of her deck (dev's, or deck 1..3; a surface or a v1 device reads deck 1: integration F-7) -
    {} for no hive."""
    if not isinstance(hive, dict):
        return {}
    if not _v2(hive):
        try:
            now = float(H.now()) if now is None else float(now)
        except Exception:
            now = 0.0
        return _v1_record(H, hive, now)
    d = int(deck) if isinstance(deck, int) and 1 <= deck <= 3 else KS.deck_index(dev or {}) + 1
    return _recs(hive)[d - 1]


def _fresh(t, now, window, since):
    """An event time t is fresh within window clock s - or since her last look, at a fast clock."""
    t = _f(t)
    if t is None or t > now + 1e-6:
        return False
    return now - t <= max(window, since)


def _adjacent(H, hive, hall, other):
    """Her hall, or one it opens onto (the plan's rooms: "sees" - LAYOUT 15, H.plans)."""
    if hall is None or other is None:
        return False
    if hall == other:
        return True
    plan = (getattr(H, "plans", None) or {}).get(hive.get("id")) or {}
    r = (plan.get("rooms") or {}).get(hall) or {}
    return other in (r.get("sees") or ())


def word(H, n, hive, dev, kd, ah, cm, c, now):
    """The one ambient word due for her now (economy_minds.md 7.5): (word, its row, extra) - extra the kind of a first
    sight - or None (nothing new, or her last word was under WORD_GAP real seconds ago).  The word is marked as hers
    (cm["amb_seen"], ah["fl"] for a first sight) when it is given."""
    if not isinstance(hive, dict):
        return None
    rec = record(H, hive, dev, now=now)
    if not rec:
        return None
    wait, since = _look(H, cm, now)
    if wait:
        return None
    deck = KS.deck_index(dev or {}) + 1
    hall = (dev or {}).get("hall") or (dev or {}).get("room")
    return _due(H, n, hive, rec, deck, hall, kd, ah, cm, now, since, None)


LOOSE = ("heart_stop", "dark", "light", "strike", "scream", "bells")


def loose_word(H, n, hive, cm, now):
    """The one ambient word due for a loose or penned captive (economy_minds.md 7.5: she reads the same record "for hope
    and fear only" - no forced mode, no line): (word, its row, None) or None, by the same precedence among LOOSE, at
    most one every WORD_GAP real seconds; her deck from where she stands (a surface pen reads deck 1), her hall from the
    plan's rooms (the bells in her hall or one it opens onto)."""
    if not isinstance(hive, dict) or n is None:
        return None
    wait, since = _look(H, cm, now)
    if wait:
        return None
    deck, hall = 1, None
    try:
        from . import economy as ECO
        d = ECO.deck_of_pos(hive, n.pos)
        deck = d + 1 if d is not None else 1
    except Exception:
        deck = 1
    try:
        from . import route as ROUTE
        g = ROUTE.graph(H, hive)
        hall = g.room_at(n.pos) if g is not None else None
    except Exception:
        hall = None
    rec = record(H, hive, deck=deck, now=now)
    if not rec:
        return None
    return _due(H, n, hive, rec, deck, hall, None, {}, cm, now, since, LOOSE)


def _look(H, cm, now):
    """Her last look brought to now (cm["amb_tk"]: a fast clock's ticks widen an event's window, never a long absence)
    - (True while her last word is under WORD_GAP real seconds ago, the look-back in clock seconds)."""
    scale = _scale(H)
    last = _f(cm.get("amb_t"))
    look = _f(cm.get("amb_tk"), now - 1.0)
    cm["amb_tk"] = now
    since = min(max(0.0, now - look), 5.0 * scale) + 1.0
    return (last is not None and (now - last) / scale < WORD_GAP), since


def _due(H, n, hive, rec, deck, hall, kd, ah, cm, now, since, only):
    """The first word of WORDS (or of `only`) fresh on her deck's record and not yet hers, marked as hers."""
    seen = cm.get("amb_seen")
    if not isinstance(seen, dict):
        seen = cm["amb_seen"] = {}
    got = None
    for w in WORDS:
        name = w[0]
        if only is not None and name not in only:
            continue
        win = w[1]
        t = None
        extra = None
        if name == "heart_stop":
            recs = _recs(hive) if _v2(hive) else [rec]
            ts = [_f(r.get("stop_t")) for r in recs if _f(r.get("stop_t")) is not None]
            t = max(ts) if ts else None
            ok = t is not None and _fresh(t, now, win, since)
        elif name == "dark":
            t = rec.get("dark_t")
            ok = rec.get("band") == "failed" and _fresh(t, now, win, since)
        elif name == "light":
            t = rec.get("light_t")
            ok = rec.get("band") != "failed" and _fresh(t, now, win, since)
        elif name == "strike":
            t = rec.get("strike_t")
            ok = _fresh(t, now, win, since) and (deck == 1 or _knows_strike(H, n, hive))
        elif name == "scream":
            t = rec.get("scream_t")
            ok = _fresh(t, now, win, since)
        elif name == "bells":
            b = rec.get("bell") if isinstance(rec.get("bell"), dict) else {}
            t = b.get("t")
            ok = _fresh(t, now, win, since) and _adjacent(H, hive, hall, b.get("hall"))
        elif name == "haze":
            hz = rec.get("haze") or ()
            t = now
            last_h = _f(seen.get("haze"), -1e9)
            ok = hall is not None and hall in hz and now - last_h >= win
        elif name == "shift":
            t = rec.get("shift_t")
            ok = _fresh(t, now, win, since) and _on_roster(hive, n.id)
        else:                                              # a first sight
            ok = False
            for kind in (rec.get("sights") or {}).get(hall, ()) if hall is not None else ():
                if kind != kd and "sight:%s" % kind not in (ah.get("fl") or ()):
                    ok, extra, t = True, kind, now
                    break
        if not ok:
            continue
        if name not in ("haze", "sight") and _f(seen.get(name)) is not None and abs(_f(seen.get(name)) - _f(t, 0.0)) < 1e-6:
            continue                                       # (that event she has had her word for)
        got = (name, FIXTURE_SIGHT if name == "sight" and _fixture(extra) else ROW[name], extra)
        seen[name] = round(_f(t, now), 1)
        break
    if got is None:
        return None
    cm["amb_t"] = now
    return got


def _knows_strike(H, n, hive):
    try:
        from . import social as SOC
        return SOC.knows(H, n.id, "strike", 0.3, hive) > 0.0
    except Exception:
        return False


def _on_roster(hive, nid):
    sh = ((hive.get("eco") or {}).get("shift") or {}) if isinstance(hive.get("eco"), dict) else {}
    ro = sh.get("roster") if isinstance(sh.get("roster"), dict) else {}
    for v in ro.values():
        for x in (v if isinstance(v, (list, tuple)) else ()):
            if x == nid or (isinstance(x, (list, tuple)) and nid in x):
                return True
    return False


def on_return(H, n, hive, dev, away, now):
    """She is back in the world after `away` clock seconds out of it (captive_mind.on_return): the last events she
    slept through - a heart that stopped while she was away is a memory, if she was awake to feel it (not in stasis);
    nothing else of the record reaches her."""
    if not _v2(hive) or away <= 0:
        return False
    ts = [_f(r.get("stop_t")) for r in _recs(hive) if _f(r.get("stop_t")) is not None]
    t = max(ts) if ts else None
    if t is None or not (now - away <= t <= now):
        return False
    row = KS.SPECS.get((dev or {}).get("kind")) or {}
    if ((row.get("body") or {}).get("stasis")):
        return False
    try:
        from . import captive_mind as CM
        ah = n.d.get("ahold")
        if isinstance(ah, dict) and not CM._flag(ah, "amb_ret:%d" % int(t)):
            return False                                   # (that one she has remembered already)
        CM.remember(H, n, "While I was held, the great beat in the walls of their hive stopped, and started again", -0.4, 0.6,
                    tags=["heart_stop"])
        return True
    except Exception:
        errors.report("the Hollow: a captive back in the world (the ambient record)", who=getattr(n, "id", None))
        return False
