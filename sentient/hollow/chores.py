"""What the hive has to do, and which of its people does it (economy_minds.md 6; integration N-10, G-2, G-8, G-19;
plan.md WP-23): the chore index, the one hand that carries a chore out, the hive's own unseen hand, the crews of the
decks, and what a unit's hands are at.

A chore is a kind's own ChoreSpec (kindspec: {"job", "caste", "when", "w", "dur", "anim", "needs", "fn", "unseen_h",
"claim", "ttl", "boost", "score"}) - or one of the hive's own that no device hosts (HIVE_JOBS: a growth started at its
alcove, a design worked into a machine, a wall put back where it broke, a spark at a dark deck, a crate carried up the
stairs, the hoard sorted).  Nothing here is a script: a chore is open while its rule is true of the machine, and closes
when it is not - whoever did it, however it came about.

    specs(kind, gen=2)                      the kind's chores, their rules compiled (one cache for the game)
    refresh(H, hive, dev, now=None)         the device's rules looked at: dev["ch"], dev["ch_t"] and the index
    on_touch(H, dev)                        its state changed: looked at again before the index is next read
    chores_open(H, hive, caste, deck=None)  [(dev, ChoreSpec)] open for a caste (on a deck)
    offer(H, ctx, n, caste, now=None, top=2)   the best open chores for a unit, scored: the castes' candidates
    do(H, hive, dev, job, by, now=None, **kw)  True when it was done.  `by`: a unit of the hive or "hive" - never the
                                            player, never a stranger, never nobody
    refusal(H, hive, dev, job, by, now=None)   why do() would not (None: it would try)
    source(H, hive, dev, job, frm, to)      where what it takes is fetched on the way to it
    stations(H, hive) / ride(H, hive, nid, frm, to)   the Throatway's stations, and the two a captive would ride between
    beat(H, hive, dtc, now, near)           once a beat: the devices looked at, and what the hive's own hand does unseen
    crews_v2(H, hive, rng)                  who a factory hive is founded with: caste, deck and home of each
    home_deck(H, hive, n)                   the deck a unit works first
    tend(n, k, j, at) / tend_of(n)          what a unit's hands are at (the snapshot's `tend`); called(n, on) /
                                            called_of(n): a woman walking a call
    reserve_keeper / reserved_keeper / release_keeper / launch_ok
                                            the far deck's Keeper, promised before a capsule with a captive goes

The index is H.devices.chores = {job: {device id}}: plain data, made when it is first needed, never saved (dev["ch"] and
dev["ch_t"] are).  Read it through chores_open or offer: they look again at whatever was touched since.  No caste walks
the hive's devices to find its work.

An effect is `fn(H, hive, dev, by=None, ...)`: the kind's own method or its module's function of the name in the spec's
"fn", else one of EFFECTS here.  It may take `now`, `out` and any keyword a caller of do() gives; it returns True when it
was done, or what it took out (a list of items, or a goods bundle {"n": {resource: units}, "q": [items]}), and anything
else when it was not.  The materials are all there or nothing is done, and they are spent only on work that was done.

A hive of generator 1 never comes here (its castes read their work off the devices as they always did).  A factory hive
without a ledger (economy.is_v2 False) has the chores that need none: no materials, no stock, no line.
"""
import collections
import inspect
import math
import random
import sys

from ..core import errors
from . import CREW
from . import economy as ECO
from . import kindspec as KS
from . import logistics as LG

GAME_HOUR = KS.GAME_HOUR
GAME_DAY = KS.GAME_DAY

UNSEEN_R = 80.0             # a place this far from the player (or on another deck) is out of her sight (dev_cradle, growth)
LOOK_FULL = 10.0            # clock s: with the player near, every device's rules are looked at at least this often
CATCH_UP = 24               # touched devices looked at in one read of the index at most (the beat does the rest)
AGAIN = 0.25 * GAME_HOUR    # the unseen hand tries a chore it could not do again after this
NOT_NOW = 45.0              # clock s a unit leaves a chore alone that it could not reach or do
URGENT = 1.2                # a chore of this weight is worth leaving one's own deck for
FAR_PEN = 0.3               # the distance penalty's ceiling on the unit's own deck (d / 200), three times over across decks
FAR_DECK = 3.0
SERVICE_H = 48.0            # game hours between two services of a machine (kindspec's rule for it reads dev["svc_t"])
FLOOR_LATE = 5.0            # clock s with no Keeper free for a failing woman: then one who leads somebody lets go of her cord
FLOOR_TRY = 12.0            # a Keeper named for her who has not taken it up by then: another
HOLD_R = 90.0               # clock s a promise of the far deck's Keeper holds without being renewed
GROWTH_JOBS = ("repair", "regrow", "grow", "wall", "apply")     # growth.step does these itself out of sight
HIVE_JOBS = ("grow", "apply", "wall", "spark", "goods", "sort")
ASKED = ("breathe",)        # chores one of them may ask for by what it sees, whatever the machine's own rule says: a
#                             Keeper with a frantic woman before it (6.5; kw nid: her)
KEEPER, WRIGHT, DRONE, SENTINEL = "keeper", "wright", "drone", "sentinel"
_PER = ("med", "body", "mind", "ah", "taken", "idx", "notes", "held_h", "roll")      # a rule on whoever is in it
_LEDGER = ("hive.stock", "hive.line", "hive.walls", "hive.debt", "hive.study")       # a rule that needs a ledger

# what goes through one of them as it turns to a chore (a unit's own thought, cold and short): {job: lines}
WHY = {
    "restart": ("The frame is still. The hive wants it drawing.", "Stopped. It should not be stopped.",
                "It waits. Set it going."),
    "crack": ("Geodes. Ripe. Crack them.",),
    "collect": ("Parts in the tray. Carry them.", "The tray is full. Empty it."),
    "unjam": ("The wheel is still. Free it.", "It has bound. Loosen it.", "Something has caught in it."),
    "skin": ("A face for the Mask.",),
    "scrape": ("Resin has set in the tray. Scrape it.",),
    "crown": ("Two crowns must hang ready. Weave one.",),
    "repair": ("It is worn through. Silk and plate.", "A fault. Mend it before it spreads."),
    "regrow": ("Broken. Pack it with bloom. It will grow.", "A dead machine. It can live again."),
    "service": ("Two days since a hand was on it. Look it through.", "Its settings have drifted. Put them back.",
                "Something was done to this. Find what."),
    "wall": ("A hole in the wall. The hive has no holes.",),
    "grow": ("The alcove is fed. Open it.",),
    "apply": ("A new design. Work it in.",),
    "spark": ("The deck is dark. Bring the spark.",),
    "goods": ("The tube is empty of breath. Carry it up.",),
    "sort": ("Their things. In rows.",),
    "breathe": ("The ward is loud. Let the censer breathe.",),
    "turn": ("The wheel stands. Turn it by hand.",),
    "bowl": ("Gel. Hunger thins the yield.",),
    "meet": ("A capsule. Someone in it.",),
    "bleed": ("The pressure climbs. Bleed it.",),
    "keep": ("She keeps the rhythm. Gel for her.", "The rhythm must not tire."),
    "tonic": ("Two of them have paled. The red tonic.",),
    "cut": ("The gills are ripe. Cut them.",),
    "read": ("The ring has an answer. Take it down.", "The count is done. Read it."),
    "wake": ("The bell. This one gets up today.",),
    "tune": ("A chime runs flat. File it.",),
    "clear": ("Its bowl is full. Empty it.",),
    "attune": ("Its voice has drifted. Tune it by ear.",),
    "rejoin": ("A knot has come loose. Join it.",),
    "relay": ("The channels are crossed. Lay them again.",),
    "uncover": ("The glass is covered. It must see.",),
    "refill": ("Its bulb is dry. Fill it.",),
    "carry": ("Full. To the stores.",),
    "resin": ("The spinners want resin.",),
    "water": ("The line is low. Water.",),
    "crank": ("No current. By hand, then.",),
    "tools": ("The tools are wanted. Carry them.",),
    "free_capsule": ("A capsule has stuck. Work it free.",),
    "install": ("New hands for the wall.",),
}


# ====================================================================== small helpers
def _fin(v, d=0.0):
    if isinstance(v, bool):
        return d
    try:
        v = float(v)
    except (TypeError, ValueError):
        return d
    return v if math.isfinite(v) else d


def gen_of(hive):
    try:
        return int((hive or {}).get("gen", 1) or 1)
    except (TypeError, ValueError):
        return 1


def _now(H):
    try:
        return float(H.now())
    except Exception:
        return 0.0


def _dv():
    from . import devices
    return devices


def _kind(kind):
    return _dv().KINDS.get(kind)


def deck_at(hive, pos):
    """The deck of a place (0 the surface, 1..3)."""
    from . import route as RT
    try:
        return RT.deck_of(hive, pos)
    except Exception:
        return 0


def deck_of(hive, dev):
    """The deck of a device: its record's, else its place's."""
    d = (dev or {}).get("deck")
    if isinstance(d, int) and not isinstance(d, bool):
        return d
    return deck_at(hive, dev.get("a") or (0, hive.get("y", 0), 0))


def idle_hive(hive):
    """Is there no work in this hive: it has fallen silent, or its crew is gone and it is letting everyone go?"""
    if hive.get("dead"):
        return True
    dec = (hive.get("eco") or {}).get("decline") if isinstance(hive.get("eco"), dict) else None
    return bool(isinstance(dec, dict) and (dec.get("failing") or dec.get("dormant")))


def seen(H, hive, pos):
    """Is this place in the player's sight: within UNSEEN_R of her on the level, on her deck (6.1)?  (The rule is the
    device kinds' and growth's; a hidden player - creative mode - is there all the same: what is done near her is done
    by someone she can watch.)"""
    try:
        p = H.s.player.pos
        dx, dz = float(pos[0]) + 0.5 - p[0], float(pos[2]) + 0.5 - p[2]
    except Exception:
        return False
    return dx * dx + dz * dz <= UNSEEN_R * UNSEEN_R and deck_at(hive, pos) == deck_at(hive, p)


def _frac(key):
    import zlib
    return (zlib.crc32(str(key).encode("utf-8")) & 0xffff) / 65535.0


# ====================================================================== the ChoreSpecs, compiled
class Chore:
    """One of a kind's chores: its spec, its rule and its boost compiled, and what they read (per: whoever is in the
    device; ledger: the hive's books)."""
    __slots__ = ("spec", "job", "castes", "when", "boost", "per", "ledger")

    def __init__(self, spec, when=None):
        self.spec = spec
        self.job = spec["job"]
        self.castes = tuple(spec.get("caste") or ())
        rule = spec.get("when")
        paths = set(_paths(rule))
        self.when = when or (KS.compile_rule(rule) if rule is not None else None)
        b = spec.get("boost")
        self.boost = (KS.compile_rule(b["when"]), float(b["w"])) if isinstance(b, dict) and b.get("when") else None
        self.per = any(p.split(".")[0] in _PER for p in paths)
        self.ledger = bool(spec.get("needs")) or any(p.startswith(_LEDGER) for p in paths)


def _paths(rule):
    if isinstance(rule, dict):
        for r in rule.get("any") or ():
            yield from _paths(r)
    elif isinstance(rule, (list, tuple)):
        if len(rule) == 3 and isinstance(rule[0], str) and isinstance(rule[1], str):
            yield rule[0]
        else:
            for c in rule:
                yield from _paths(c)


_SPECS = {}                 # (kind, gen) -> (its registry row, (Chore, ...)): made again when the row is another
_COLLECT = {"job": "collect", "caste": (DRONE, WRIGHT), "when": None, "w": 0.9, "dur": 4.0, "anim": "work", "needs": {},
            "fn": "collect", "unseen_h": None, "claim": "dev", "ttl": 60.0, "boost": None, "score": None}
#            (6.3's `collect` for every kind that keeps a tray: open while the belts stand; out of sight the goods post
#             empties the trays itself - logistics.beat - so it has no unseen hand of its own)


def specs(kind, gen=2):
    """The kind's chores in a hive of generator `gen` (kindspec.chores_for), compiled.  The specs are shared: read only."""
    row = KS.SPECS.get(kind)
    if row is None:
        return ()
    got = _SPECS.get((kind, gen))
    if got is not None and got[0] is row:
        return got[1]
    out = []
    try:
        for c in KS.chores_for(kind, gen):
            if c.get("job") == "collect" and gen == 2:
                own = KS.compile_rule(c["when"]) if c.get("when") is not None else None
                out.append(Chore(c, when=_either(own, _tray_waits)))
                continue
            out.append(Chore(c))
        if gen == 2 and not any(c.job == "collect" for c in out) and any(r in LG.RIDES for r in KS.field(kind, "tray", 2) or ()):
            out.append(Chore(dict(_COLLECT), when=_tray_waits))     # (bands and voices are no goods a hand carries)
    except Exception:
        errors.report("the Hollow (chores): a kind's chores", who=kind)
    out = tuple(out)
    _SPECS[(kind, gen)] = (row, out)
    return out


def _either(a, b):
    return b if a is None else (lambda ctx: a(ctx) or b(ctx))


def _tray_waits(ctx):
    """Goods in the tray that no belt will fetch (the shaft too slow to run them)."""
    dev, hive = ctx.get("dev"), ctx.get("hive")
    tray = dev.get("tray")
    if not tray or not ECO.is_v2(hive) or not LG._whole(tray):
        return False
    return LG.belt_speed(hive) <= 0.0


def chore_of(kind, job, gen=2):
    return next((c for c in specs(kind, gen) if c.job == job), None)


def _context(H, hive, dev, now, nid=None):
    if nid is None:
        return KS.context(dev=dev, hive=hive, now=now)
    npcs = H.s.npcs
    n = npcs.active.get(nid)
    sm = npcs.index.get(nid) or {}
    taken = (n.d.get("taken") if n is not None else None) or sm.get("taken") or {}
    ah = n.d.get("ahold") if n is not None else None
    med = (n.d.get("med") if n is not None else None) or sm.get("med") or {}
    t = _fin((ah or {}).get("t"), _fin(taken.get("t"), now))
    notes = hive.get("notes") if isinstance(hive.get("notes"), dict) else {}
    return KS.context(med=med, body=getattr(n, "body", None), mind=getattr(n, "mind", None), ah=ah, dev=dev, hive=hive,
                      taken=taken, idx=sm, notes=notes.get(nid) or {}, held_h=max(0.0, now - t) / GAME_HOUR, now=now)


def _true(c, H, hive, dev, now, fn=None):
    """Is the chore's rule (or fn: its boost) true of the device now - for a rule on whoever is in it, of any of them?"""
    fn = fn or c.when
    if fn is None:
        return False
    if c.per:
        return any(fn(_context(H, hive, dev, now, nid)) for nid in dev.get("occ") or () if nid)
    return bool(fn(KS.context(dev=dev, hive=hive, now=now)))


def is_open(H, hive, dev, c, now):
    """Is this chore to be done at the device now?  A broken machine has only its regrowth (and none while it regrows)."""
    if not isinstance(dev, dict):
        return False
    broken = bool(dev.get("broken"))
    if broken != (c.job == "regrow") or (broken and isinstance(dev.get("regrow"), dict)):
        return False
    if (c.ledger or 1 not in (KS.SPECS.get(dev.get("kind")) or {}).get("gen", ())) and not ECO.is_v2(hive):
        return False                                    # (the factory's own machines live off its books: none without them)
    try:
        return _true(c, H, hive, dev, now)
    except Exception:
        errors.report("the Hollow (chores): a rule (%s)" % c.job, who=dev.get("id"))
        return False


# ====================================================================== the index
def index(H):
    """{job: {device id}} on the Devices object (every hive's): what is open."""
    D = H.devices
    idx = getattr(D, "chores", None)
    if not isinstance(idx, dict):
        idx = D.chores = {}
    return idx


def _rt(H):
    """The index's own running notes on the Devices object (never saved): "v" the touch each device was last looked at
    in, "todo" those touched since, "ids" the hives' devices by kind and deck, "no" what the unseen hand could not do."""
    D = H.devices
    rt = getattr(D, "chores_rt", None)
    if not isinstance(rt, dict):
        rt = D.chores_rt = {"v": {}, "todo": set(), "ids": {}, "no": {}, "cur": {}, "mind": {}}
    return rt


def table(H, hive, name):
    """One of the hive's running tables its minds share (never saved): "floor" (which Keeper goes for whose failing body),
    "frantic", "uneasy" (since when it has been seen), "told" (whom something was done for, and when), "slipped" (whose
    crown slipped on a scream, and when)."""
    return _rt(H).setdefault("mind", {}).setdefault(hive.get("id"), {}).setdefault(name, {})


def since(tab, nid, now, gap=20.0):
    """How long a thing has been seen going on, in one stretch: a gap of `gap` clock seconds unseen and it starts anew."""
    e = tab.get(nid)
    if e is None or now - e[1] > gap or now < e[0]:
        if len(tab) > 64:
            for k in [k for k, v in tab.items() if now - v[1] > gap]:
                del tab[k]
        e = tab[nid] = [now, now]
    e[1] = now
    return now - e[0]


def ids(H, hive):
    """The hive's devices sorted out once (made again when one is grown or gone): {"all": [ids], "kind": {kind: [ids]},
    "deck": {deck: [ids]}, "machines": {deck: [ids]}} - so nobody looks through them all to find one."""
    devs = hive.get("devices") or {}
    tab = _rt(H)["ids"].get(hive.get("id"))
    if tab is not None and tab["of"] is devs and tab["n"] == len(devs):
        return tab
    gen = gen_of(hive)
    mach = set(KS.machines(gen))
    tab = {"of": devs, "n": len(devs), "all": [], "kind": {}, "deck": {}, "machines": {}}
    for did in sorted(devs):
        dev = devs[did]
        if not isinstance(dev, dict):
            continue
        tab["all"].append(did)
        tab["kind"].setdefault(dev.get("kind"), []).append(did)
        d = deck_of(hive, dev)
        tab["deck"].setdefault(d, []).append(did)
        if dev.get("kind") in mach and dev.get("stand"):
            tab["machines"].setdefault(d, []).append(did)
    _rt(H)["ids"][hive.get("id")] = tab
    return tab


def of_kind(H, hive, kind):
    """The hive's devices of a kind, by the table (devices_of without looking through them all)."""
    devs = hive.get("devices") or {}
    return [devs[d] for d in ids(H, hive)["kind"].get(kind, ()) if d in devs]


def refresh(H, hive, dev, now=None):
    """Look at a device's chores: dev["ch"] the jobs open now, dev["ch_t"] the clock time each opened (repair and regrow
    keep growth's: its own unseen hand counts from there), the index the same.  Returns the open jobs."""
    if gen_of(hive) < 2 or not isinstance(dev, dict):
        return ()
    now = _now(H) if now is None else now
    did = dev.get("id")
    idx = index(H)
    rt = _rt(H)
    rt["v"][did] = dev.get("v")
    rt["todo"].discard(did)
    if dev.get("svc_t") is None:
        # (a machine's first service comes due a day or two after it is made, each at its own time: never all at once)
        dev["svc_t"] = round(_fin(dev.get("t"), now) - 0.5 * SERVICE_H * GAME_HOUR * _frac(did), 1)
    got = []
    for c in specs(dev.get("kind"), 2):
        on = is_open(H, hive, dev, c, now)
        ids_ = idx.get(c.job)
        if on:
            got.append(c.job)
            if ids_ is None:
                ids_ = idx[c.job] = set()
            ids_.add(did)
            _opened(dev, c.job, now)
        else:
            if ids_ is not None:
                ids_.discard(did)
            _closed(dev, c.job)
    old = dev.get("ch")
    if got:
        if old != got:
            dev["ch"] = got
    elif old is not None:
        dev.pop("ch", None)
    return tuple(got)


def _opened(dev, job, now):
    ch = dev.get("ch_t")
    if not isinstance(ch, dict):
        ch = dev["ch_t"] = {}
    v = ch.get(job)
    if not isinstance(v, (int, float)) or isinstance(v, bool) or not math.isfinite(v):
        t = {"repair": dev.get("fault_t"), "regrow": dev.get("broken_t")}.get(job)
        ch[job] = v = round(_fin(t, now), 3)
    return float(v)


def _closed(dev, job):
    ch = dev.get("ch_t")
    if isinstance(ch, dict) and job in ch:
        ch.pop(job, None)
        if not ch:
            dev.pop("ch_t", None)


def on_touch(H, dev):
    """The device's state changed (Devices.touch): its chores are looked at again before the index is next read.  (One set
    entry: a machine at work touches itself many times between two looks.)"""
    _rt(H)["todo"].add((dev or {}).get("id"))


def _catch_up(H, hive, now, most=CATCH_UP):
    """Look at the devices touched since the last look: those on_touch noted, and those waiting to be sent to the browsers
    (Devices.dirty: every quiet touch passes through it)."""
    D = H.devices
    rt = _rt(H)
    devs = hive.get("devices") or {}
    seen_v = rt["v"]
    k = 0
    todo = [d for d in rt["todo"] if d in devs]
    more = [d for d in D.dirty if d in devs and d not in rt["todo"] and seen_v.get(d) != devs[d].get("v")]
    for did in sorted(todo) + sorted(more):
        if k >= most:
            break
        refresh(H, hive, devs[did], now)
        k += 1
    return k


def chores_open(H, hive, caste, deck=None, now=None):
    """[(dev, ChoreSpec)] open now for a caste (None: anyone's), on one deck or on all of them - looked at again where a
    device was touched since."""
    if gen_of(hive) < 2 or idle_hive(hive):
        return []
    now = _now(H) if now is None else now
    if hive.get("id") not in _rt(H)["ids"]:
        look(H, hive, now)
    else:
        _catch_up(H, hive, now)
    devs = hive.get("devices") or {}
    out = []
    for job, dids in index(H).items():
        for did in dids:
            dev = devs.get(did)
            if dev is None or (deck is not None and deck_of(hive, dev) != deck):
                continue
            c = chore_of(dev.get("kind"), job, 2)
            if c is not None and (caste is None or caste in c.castes):
                out.append((dev, c.spec))
    out.sort(key=lambda x: (x[0]["id"], x[1]["job"]))
    return out


def look(H, hive, now=None, most=None):
    """Every device of the hive looked at (most: that many of them, taking turns)."""
    now = _now(H) if now is None else now
    all_ = ids(H, hive)["all"]
    devs = hive.get("devices") or {}
    n = len(all_)
    if not n:
        return 0
    rt = _rt(H)
    k = n if most is None else min(n, int(most))
    c = int(rt["cur"].get(hive.get("id"), 0)) % n if k < n else 0
    for i in range(k):
        dev = devs.get(all_[(c + i) % n])
        if dev is not None:
            refresh(H, hive, dev, now)
    rt["cur"][hive.get("id")] = (c + k) % n
    return k


def forget(H, hive):
    """A hive gone (or its record taken away): nothing of it stays in the index."""
    hid = hive.get("id") if isinstance(hive, dict) else hive
    rt = _rt(H)
    tab = rt["ids"].pop(hid, None)
    rt["cur"].pop(hid, None)
    rt.get("mind", {}).pop(hid, None)
    gone = set((tab or {}).get("all") or ())
    for dids in index(H).values():
        dids -= gone
    for d in gone:
        rt["v"].pop(d, None)
        rt["todo"].discard(d)


def usable(dev):
    """Does this machine stand ready: economy.usable (not broken, not switched off, not jammed, not stopped; one that rests
    until somebody works there is as good as any), and its striker not wedged?"""
    if not isinstance(dev, dict) or not ECO.usable(dev):
        return False
    st = dev.get("st")
    return not (isinstance(st, dict) and st.get("wedge"))


def role_kinds(role):
    """The live kinds of one of the Cantor's roles (alloc.ROLES: calm - the Consoler, call - the Carillon, ...)."""
    from . import alloc as AL
    return tuple(k for k in AL.ROLES.get(role) or () if (KS.SPECS.get(k) or {}).get("live"))


# ====================================================================== the Throatway (6.4): where a captive can ride
def kinds_doing(job, gen=2):
    """The live kinds whose chores include this job."""
    return tuple(k for k in KS.SPECS if KS.SPECS[k].get("live") and gen in KS.SPECS[k].get("gen", ())
                 and any(c.job == job for c in specs(k, gen)))


def transit_kinds(gen=2):
    """The live kinds a captive rides in: a session of kind "transit" (kindspec) - none until one is."""
    return tuple(k for k in KS.SPECS if KS.SPECS[k].get("live") and gen in KS.SPECS[k].get("gen", ())
                 and (KS.field(k, "session", gen) or {}).get("kind") == "transit")


def stations(H, hive):
    """The Throatway's stations that stand ready, by the table: [device] - and none while the tube has no breath
    (economy's "walk": pneuma under 0.3; then everybody walks the stairs)."""
    if gen_of(hive) < 2 or "walk" in ((hive.get("eco") or {}).get("fb") or {}):
        return []
    return [d for k in transit_kinds() for d in of_kind(H, hive, k) if usable(d) and d.get("stand")]


def ride(H, hive, nid, frm, to):
    """(the station she would go in at, the one she would come out at) for a captive led from `frm` to `to` on another
    deck - each the nearest of its deck with room for her - or None: on foot."""
    d0, d1 = deck_at(hive, frm), deck_at(hive, to)
    if d0 == d1:
        return None
    best = [None, None]
    for dev in stations(H, hive):
        dk = deck_of(hive, dev)
        for i, (d, p) in enumerate(((d0, frm), (d1, to))):
            if dk == d and H.devices.free_slot(dev, nid) is not None:
                m = math.hypot(dev["stand"][0] + 0.5 - p[0], dev["stand"][2] + 0.5 - p[2])
                if best[i] is None or m < best[i][0]:
                    best[i] = (m, dev)
    return (best[0][1], best[1][1]) if best[0] and best[1] else None


# ====================================================================== the materials: all of them, or nothing is done
def have(hive, res):
    """What a chore may take of a material: a stock above its reserve and with no care debt on it, a stored line's level;
    "core" is a gem or a geode."""
    if not ECO.is_v2(hive):
        return 0.0
    if res == "core":
        return float(int(LG._free(hive, "gems") + 1e-9) + int(LG._free(hive, "geodes") + 1e-9))
    if res in ECO.EVENT_LINES:
        return _fin((hive["eco"].get("line") or {}).get(res), 0.0)
    return LG._free(hive, res)


def affordable(hive, needs):
    return all(have(hive, r) >= _fin(n) - 1e-9 for r, n in (needs or {}).items())


def _pay(hive, needs, why):
    for res, n in (needs or {}).items():
        n = _fin(n)
        if n <= 0:
            continue
        if res == "core":
            got = LG.take(hive, "gems", int(n), why)
            if got < n:
                LG.take(hive, "geodes", int(n) - got, why)
        elif res in ECO.EVENT_LINES:
            ECO.draw_line(hive, res, n)
        elif res in LG.FLUIDS or res == "water" or n != int(n):
            ECO.draw(hive, res, n)
        else:
            LG.take(hive, res, int(n), why)


def short(H, hive):
    """{resource: how much} the chores open in this hive wait for (a need the hive has not met: the allocator may read it)."""
    out = {}
    for dev, sp in chores_open(H, hive, None):
        nd = needs_of(sp, dev)
        if nd and not affordable(hive, nd):
            for r, n in nd.items():
                if have(hive, r) < n - 1e-9:
                    out[r] = round(out.get(r, 0.0) + n, 3)
    return out


def needs_of(spec, dev=None):
    return spec.get("needs") or {}


def source(H, hive, dev, job, frm, to):
    """Where the hands that do a chore fetch what it takes, on the way there: {"cell", "at", "k", "item"} - a gullet of the
    goods post (the stores send down what the work below wants while the tube has breath), else the Vault Hall's; gel, a
    bowl of it from the nearest vine.  None: it takes nothing a hand carries (the lines and the other fluids come by
    vein), or there is nowhere to fetch it.  (Only fetched there: the materials are spent when the work is done, all of
    them or none - do().)"""
    if not ECO.is_v2(hive):
        return None
    c, spec = _chore_for(hive, dev, job)
    nd = needs_of(spec, dev) if spec is not None else {}
    res = next((r for r in nd if _fin(nd[r]) > 0 and (r in LG.RIDES or r == "core")), None)
    walk = "walk" in (hive["eco"].get("fb") or {})
    best = None

    def way(p, q):
        return math.hypot(p[0] - q[0], p[2] - q[2]) + 30.0 * abs(deck_at(hive, p) - deck_at(hive, q))
    if res is None and _fin(nd.get("gel")) > 0:
        from ..items import items as I
        for k in KS.kinds_with_hook("bowl", 2):
            for v in of_kind(H, hive, k):
                if usable(v) and v.get("stand") and v is not dev:
                    w = way(frm, v["stand"]) + way(v["stand"], to)
                    if best is None or w < best[0]:
                        best = (w, v)
        if best is None:
            return None
        return {"cell": [int(v) for v in best[1]["stand"]], "at": [int(v) for v in best[1]["a"]], "k": best[1]["kind"],
                "item": "hollow_gel" if I.get("hollow_gel") else None}
    if res is None:
        return None
    for g in (hive.get("a") or {}).get("gullets") or ():
        if not isinstance(g, dict) or not g.get("s") or (walk and int(_fin(g.get("deck"), 1)) > 1):
            continue
        w = way(frm, g["s"]) + way(g["s"], to)
        if best is None or w < best[0]:
            best = (w, g)
    if best is None:
        return None
    k = (LG.ITEM_OF.get(res) or (None,))[0]
    from ..items import items as I
    return {"cell": [int(v) for v in best[1]["s"]], "at": [int(v) for v in best[1].get("a") or best[1]["s"]], "k": "gullet",
            "item": k if k and I.get(k) else None}


# ====================================================================== what a chore does
_SIG = {}


def _accepts(fn):
    """The keyword names an effect takes (None: any)."""
    key = getattr(fn, "__func__", fn)
    got = _SIG.get(key)
    if got is None:
        try:
            ps = inspect.signature(fn).parameters.values()
            got = (None,) if any(p.kind is p.VAR_KEYWORD for p in ps) else tuple(p.name for p in ps)
        except (TypeError, ValueError):
            got = ()
        if len(_SIG) > 512:
            _SIG.clear()
        _SIG[key] = got
    return None if got == (None,) else got


def _own(kind, name):
    """The kind's own effect of that name: its class's (never the framework's do-nothing default), else its module's."""
    k = _kind(kind)
    if k is None or not isinstance(name, str) or name.startswith("_"):
        return None
    base = getattr(_dv().Kind, name, None)
    if callable(getattr(type(k), name, None)) and getattr(type(k), name) is not base:
        return getattr(k, name)
    m = sys.modules.get(type(k).__module__)
    fn = getattr(m, name, None) if m is not None and m is not _dv() else None
    return fn if callable(fn) and getattr(fn, "__module__", None) == m.__name__ else None


def _call(fn, H, hive, dev, by, now, kw):
    names = _accepts(fn)
    give = dict(kw, by=by, now=now)
    if names is not None:
        give = {k: v for k, v in give.items() if k in names}
    return fn(H, hive, dev, **give)


def _restart(H, hive, dev, by, now, kw):
    """A stopped machine set going: the kind's own way of it, and every mark the stop left cleared (economy.resume)."""
    st = dev.get("st") if isinstance(dev.get("st"), dict) else {}
    was = st.get("on") is False or bool((dev.get("proc") or {}).get("stopped"))
    own = _own(dev.get("kind"), "restart")
    ok = own is not None and _call(own, H, hive, dev, by, now, kw) is True
    if ok or (own is None and was):
        ECO.resume(dev, by, hive=hive)
        H.devices.touch(dev, now=True)
        return True
    return False


def _unjam(H, hive, dev, by, now, kw):
    was = ECO.jammed(dev)                               # (one niche of many caught is the kind's own to clear: a number at st.jam)
    own = _own(dev.get("kind"), "unjam")
    ok = own is not None and _call(own, H, hive, dev, by, now, kw) is True
    if ok or (own is None and was):
        ECO.resume(dev, by, hive=hive)
        H.devices.touch(dev, now=True)
        return True
    return False


def _crack(H, hive, dev, by, now, kw):
    """Ripe geodes cracked off a sac (the kind puts the stones away itself and names them)."""
    own = _own(dev.get("kind"), "crack")
    return own is not None and bool(_call(own, H, hive, dev, by, now, kw))


def _collect(H, hive, dev, by, now, kw):
    """A tray emptied: what the kind itself keeps in it (v1's items), and the goods the ledger put there."""
    out = {"n": {}, "q": []}
    own = _own(dev.get("kind"), "collect")
    if own is not None:
        got = _call(own, H, hive, dev, by, now, kw)
        _goods_in(out, got)
    if ECO.is_v2(hive) and dev.get("tray"):
        _goods_in(out, LG.collect(hive, dev))
        H.devices.touch(dev, now=True)
    return out if out["n"] or out["q"] else False


def _service(H, hive, dev, by, now, kw):
    """A Wright's round of a machine (G-8): every dial back at the hive's setting, whatever was done to it found (each
    raises what it is worth and gets its forced locks a new key), a held line or a cut vein let go."""
    from . import alarm as ALARM
    k = _kind(dev.get("kind"))
    if k is not None:
        try:
            k.retune(H, hive, dev, by)
        except Exception:
            errors.report("the Hollow (chores): a machine's settings put back", who=dev.get("id"))
    dev["p_low"] = False
    try:
        ALARM.found(H, hive, dev, None, by)
    except Exception:
        errors.report("the Hollow (chores): what was done to a machine found", who=dev.get("id"))
    ECO.mend(hive, dev, now)
    dev["svc_t"] = round(now, 1)
    H.devices.touch(dev, now=True)
    return True


def _crown(H, hive, dev, by, now, kw):
    return ECO.put(hive, "crowns", 1, None) > 0


def _repair(H, hive, dev, by, now, kw):
    from . import growth as G
    return G.repair(H, hive, dev, by, now=now)


def _regrow(H, hive, dev, by, now, kw):
    from . import growth as G
    return G.regrow_start(H, hive, dev, by, now=now)


def _apply(H, hive, dev, by, now, kw):
    from . import growth as G
    return G.upgrade(H, hive, dev, by, now=now)


def _grow(H, hive, dev, by, now, kw):
    from . import growth as G
    return G.grow_start(H, hive, dev, by, now=now, slot=kw.get("slot"))


def _wall(H, hive, dev, by, now, kw):
    """The wall at hand put back (kw cell: the one the Wright stands at; without it, the oldest)."""
    from . import growth as G
    cell = kw.get("cell")
    walls = ((hive.get("eco") or {}).get("growth") or {}).get("walls")
    if cell is None or not isinstance(walls, list):
        return G.wall(H, hive, dev, by, now=now)
    c = [int(v) for v in cell]
    rest = [w for w in walls if [int(v) for v in w.get("cell") or ()] != c]
    mine = [w for w in walls if [int(v) for v in w.get("cell") or ()] == c]
    if not mine:
        return False
    walls[:] = mine
    try:
        return G.wall(H, hive, dev, by, now=now)
    finally:
        left = [w for w in walls if w in mine]
        walls[:] = left + rest
        walls.sort(key=lambda w: _fin(w.get("t")))


def _spark(H, hive, dev, by, now, kw):
    """The spark carried to a dark deck (6.3's black start)."""
    d = kw.get("deck")
    if d is None and dev is not None:
        d = KS.deck_index(dev) + 1
    return ECO.black_start(hive, d, now, by=by, H=H)


def _goods(H, hive, dev, by, now, kw):
    """A crate taken from a lower deck's gullet, to go up by the stairs."""
    return LG.haul(hive, kw.get("deck", 2)) or False


def _sort(H, hive, dev, by, now, kw):
    """Some of the hoard put where it belongs at the Vault Hall: done when something went to its place, or was looked at and
    stays (what is worth something is the Masks' bait)."""
    def left():
        return len(hive.get("vault_q") or ()) - int(_fin((hive["eco"].get("logi") or {}).get("sorted")))
    n = left()
    return bool(LG.hoard_route(hive, int(kw.get("n", SORT_N)), by="drones")) or left() < n


SORT_N = 6                  # things a Drone sorts in one go
EFFECTS = {"restart": _restart, "unjam": _unjam, "crack": _crack, "collect": _collect, "scrape": _collect, "service": _service,
           "crown": _crown, "repair": _repair, "regrow": _regrow, "regrow_start": _regrow, "apply": _apply,
           "upgrade": _apply, "grow": _grow, "grow_start": _grow, "wall": _wall, "spark": _spark, "black_start": _spark,
           "goods": _goods, "sort": _sort}
_WRAPS = ("restart", "unjam", "crack", "collect", "scrape", "service")     # (these call the kind's own of that name themselves)


def _effect(kind, fn):
    if fn in _WRAPS and fn in EFFECTS:
        g = EFFECTS[fn]
        if fn == "service" and _own(kind, "service") is not None:
            own = _own(kind, "service")
            return lambda H, hive, dev, by, now, kw: (_call(own, H, hive, dev, by, now, kw) is True) | g(H, hive, dev, by,
                                                                                                        now, kw)
        return g
    own = _own(kind, fn) if kind is not None else None
    if own is not None:
        return lambda H, hive, dev, by, now, kw: _call(own, H, hive, dev, by, now, kw)
    return EFFECTS.get(fn)


def _start(H, hive, dev, by, now, kw):
    """A new face begun in the vat for a worn Mask (kw mask: whose)."""
    own = _own(dev.get("kind"), "start")
    return own is not None and bool(kw.get("mask")) and own(H, hive, dev, kw["mask"]) is True


# ---------------------------------------------------------------------- goods
def _goods_in(out, got):
    if isinstance(got, dict) and ("n" in got or "q" in got):
        for r, v in (got.get("n") or {}).items():
            out["n"][r] = round(_fin(out["n"].get(r)) + _fin(v), 6)
        out["q"].extend(x for x in got.get("q") or () if isinstance(x, dict))
    elif isinstance(got, (list, tuple)):
        out["q"].extend(x for x in got if isinstance(x, dict))
    return out


def store(H, hive, goods, deck=1):
    """Goods put away: a factory's into its deck's gullet (deck 1's is home), anything else into the stores."""
    if not goods or not (goods.get("n") or goods.get("q")):
        return
    if ECO.is_v2(hive):
        LG.gullet_put(hive, deck, goods)
        return
    items = [dict(x) for x in goods.get("q") or ()]
    logi = getattr(H, "logi", None)
    if items and logi is not None:
        logi.store(hive, items)


# ====================================================================== doing one
def _hive_chore(job):
    """The ChoreSpec of a chore no device hosts."""
    from . import growth as G
    if job in G.CHORES:
        return G.CHORES[job]
    return _HIVE_SPECS.get(job)


_HIVE_SPECS = {
    "spark": {"job": "spark", "caste": (WRIGHT,), "when": None, "w": 2.0, "dur": 8.0, "anim": "work", "needs": {},
              "fn": "spark", "unseen_h": 1.0, "claim": "hive:spark", "ttl": 60.0, "boost": None, "score": None},
    "goods": {"job": "goods", "caste": (DRONE,), "when": None, "w": 0.6, "dur": 4.0, "anim": "work", "needs": {},
              "fn": "goods", "unseen_h": None, "claim": "hive:goods", "ttl": 60.0, "boost": None, "score": None},
    "sort": {"job": "sort", "caste": (DRONE,), "when": None, "w": 0.45, "dur": 8.0, "anim": "work", "needs": {},
             "fn": "sort", "unseen_h": None, "claim": "hive:sort", "ttl": 45.0, "boost": None, "score": None},
}


def _chore_for(hive, dev, job):
    """(the Chore of the device's kind or None, the spec) of a job, or (None, None)."""
    if dev is not None:
        c = chore_of(dev.get("kind"), job, 2)
        if c is not None:
            return c, c.spec
    if job in HIVE_JOBS:
        return None, _hive_chore(job)
    return None, None


def refusal(H, hive, dev, job, by, now=None, nid=None):
    """Why do() would not even try (None: it would): "gen" (a hive of generator 1), "hand" (not one of the hive's own),
    "no such chore", "closed" (its rule is not true now - for a woman (nid) one of them asks it for, ASKED: only while
    the machine stands), "materials"."""
    if gen_of(hive) < 2:
        return "gen"
    if not _dv().hive_hand(H, hive, by):
        return "hand"
    c, spec = _chore_for(hive, dev, job)
    if spec is None:
        return "no such chore"
    now = _now(H) if now is None else now
    if c is not None and not is_open(H, hive, dev, c, now) and not (nid and job in ASKED and usable(dev)):
        return "closed"
    if c is None and not ECO.is_v2(hive):
        return "closed"
    if not affordable(hive, needs_of(spec, dev)):
        return "materials"
    return None


def do(H, hive, dev, job, by, now=None, out=None, **kw):
    """The chore done: by a unit of the hive at the machine, or by "hive" (its own hand, unseen).  Nobody else - not the
    player, not a stranger - and nothing at all while its rule is not true or a material is missing.  True only when the
    effect says it was done; then the materials are spent, the machine looked at again and the work counted.  out: a dict
    for goods the chore yields (out["goods"]: the hands that did it carry them); without it they go to the gullet of the
    device's deck - or straight home for the hive's own hand."""
    now = _now(H) if now is None else float(now)
    if refusal(H, hive, dev, job, by, now, nid=kw.get("nid")) is not None:
        if dev is not None and gen_of(hive) >= 2:
            refresh(H, hive, dev, now)
        return False
    c, spec = _chore_for(hive, dev, job)
    fn = _start if job == "skin" else _effect(dev.get("kind") if dev is not None and c is not None else None,
                                              spec.get("fn"))
    if fn is None:
        errors.note(("chore", (dev or {}).get("kind"), job), "the Hollow (chores): no effect %r for the chore %s of %s" % (
            spec.get("fn"), job, (dev or {}).get("kind")))
        return False
    try:
        got = fn(H, hive, dev, by, now, kw)
    except Exception:
        errors.report("the Hollow (chores): %s" % job, who=(dev or {}).get("id") or hive.get("id"))
        got = False
    goods = None
    if isinstance(got, (list, tuple, dict)):
        goods = _goods_in({"n": {}, "q": []}, got)
        got = bool(goods["n"] or goods["q"])
    if got is not True:
        if dev is not None:
            refresh(H, hive, dev, now)
        return False
    _pay(hive, needs_of(spec, dev), job)
    if goods:
        if out is not None:
            _goods_in(out.setdefault("goods", {"n": {}, "q": []}), goods)
        else:
            store(H, hive, goods, 1 if by == "hive" else max(1, deck_of(hive, dev)) if dev is not None else 1)
    if dev is not None:
        refresh(H, hive, dev, now)
    if isinstance(kw.get("nid"), str):
        table(H, hive, "told")[kw["nid"]] = now     # (it was done for her: the next who sees her does not do it over again)
    if ECO.is_v2(hive):
        st = hive["eco"].setdefault("stats", {}).setdefault("chores", {})
        st[job] = int(_fin(st.get(job))) + 1
    return True


# ====================================================================== chores no device hosts
def _stand_by(hive, cell):
    return [int(cell[0]), int(cell[1]), int(cell[2])]


def _trunk(H, hive, deck):
    """Where the spark goes in on a deck: at the hive's spine (its station there), else at the machine nearest it."""
    for st in (hive.get("a") or {}).get("stations") or ():
        if st.get("deck") == deck and st.get("stand") and st.get("run") == "spine":
            return list(st["stand"]), list(st.get("dock") or st["stand"])
    devs = hive.get("devices") or {}
    best = None
    for did in ids(H, hive)["machines"].get(deck, ()):
        dev = devs.get(did)
        if dev is None or not dev.get("stand"):
            continue
        d = math.hypot(dev["stand"][0] - hive.get("x", 0), dev["stand"][2] - hive.get("z", 0))
        if best is None or d < best[0]:
            best = (d, dev)
    return (list(best[1]["stand"]), list(best[1]["a"])) if best else (None, None)


def hive_jobs(H, hive, caste, now):
    """The chores of the hive's own open now for a caste: [{"job", "dev", "kw", "cell", "at", "k", "t"}] (cell: where the
    unit stands; at: what its hands are at; t: since when)."""
    out = []
    if not ECO.is_v2(hive):
        return out
    eco = hive["eco"]
    g = eco.get("growth") if isinstance(eco.get("growth"), dict) else {}
    devs = hive.get("devices") or {}
    a = hive.get("a") or {}
    if caste == WRIGHT:
        q = [e for e in g.get("queue") or () if isinstance(e, dict) and e.get("paid") and e.get("t0") is None]
        if q:
            from . import growth as G
            pm = G._plan_meta(H, hive)
            for e in q:
                al = G._alcove(pm, e.get("slot"))
                if al is None:
                    continue
                at, _cells = G._alcove_world(hive, pm, al)
                stand = al.get("stand") or (al.get("spec") or {}).get("stand")
                if stand is not None:
                    from . import stamp as ST
                    cell = list(ST.transform(hive, pm)[0](*stand))
                else:
                    cell = list(at)
                out.append({"job": "grow", "dev": None, "kw": {"slot": e["slot"]}, "cell": cell, "at": at,
                            "k": e.get("kind"), "t": _fin(e.get("paid_t"), now)})
        for u in g.get("up") or ():
            dev = devs.get(u.get("dev")) if isinstance(u, dict) else None
            if dev is not None and not dev.get("broken") and dev.get("stand") and int(_fin(dev.get("up"))) < 2:
                out.append({"job": "apply", "dev": dev, "kw": {}, "cell": list(dev["stand"]), "at": list(dev["a"]),
                            "k": dev.get("kind"), "t": _fin(u.get("t"), now)})
        for w in g.get("walls") or ():
            if isinstance(w, dict) and w.get("cell"):
                c = _stand_by(hive, w["cell"])
                out.append({"job": "wall", "dev": None, "kw": {"cell": c}, "cell": c, "at": c, "k": "wall",
                            "t": _fin(w.get("t"), now)})
        for d in ((ECO.fallbacks(hive).get("blackstart") or {}).get("decks") or ()):
            if have(hive, "charge") < 1.0 - 1e-9 or _sparked(H, hive, d):
                continue
            cell, at = _trunk(H, hive, d)
            if cell is not None:
                t = (eco.get("power") or {}).get("fail_t") or [None] * 3
                out.append({"job": "spark", "dev": None, "kw": {"deck": d}, "cell": cell, "at": at, "k": "ignition",
                            "t": _fin(t[d - 1] if 0 < d <= len(t) else None, now)})
    elif caste == DRONE:
        lg = eco.get("logi") if isinstance(eco.get("logi"), dict) else {}
        if "walk" in (eco.get("fb") or {}):
            for i, b in enumerate(lg.get("gullet") or ()):
                if i > 0 and isinstance(b, dict) and (b.get("n") or b.get("q")):
                    gl = next((x for x in a.get("gullets") or () if x.get("deck") == i + 1 and x.get("s")), None)
                    if gl is not None:
                        out.append({"job": "goods", "dev": None, "kw": {"deck": i + 1}, "cell": list(gl["s"]),
                                    "at": list(gl.get("a") or gl["s"]), "k": "gullet", "t": now})
        if len(hive.get("vault_q") or ()) > int(_fin(lg.get("sorted"))) and a.get("vaults"):
            v = [c for c in a["vaults"] if c]
            if v:
                c = v[int(now / 30.0) % len(v)]
                out.append({"job": "sort", "dev": None, "kw": {}, "cell": list(c), "at": list(c), "k": "vault", "t": now})
    return out


def _sparked(H, hive, deck):
    """Is the black start a machine's own chore in this hive (the Ignition Spire's row has it)?"""
    for dev in of_kind(H, hive, "ignition"):
        if not dev.get("broken") and chore_of("ignition", "spark", 2) is not None:
            return True
    return False


# ====================================================================== a unit's choice
def home_deck(H, hive, n):
    """The deck a unit works first (n: an NPC, a record or an id): the one it was founded for, else its home niche's."""
    d = n
    sm = None
    if isinstance(n, str):
        sm = H.s.npcs.index.get(n) or {}
        if isinstance(sm.get("hdeck"), int):
            return sm["hdeck"]
        c = sm.get("hhome")
        if c:
            return deck_at(hive, c)
        u = H.s.npcs.active.get(n)
        d = u if u is not None else H.s.npcs.load_record(n)
    h = (d if isinstance(d, dict) else getattr(d, "d", None) or {}).get("hollow") or {}
    k = h.get("deck")
    if not isinstance(k, int) or isinstance(k, bool):
        k = deck_at(hive, h["home"]) if h.get("home") else 1
    if sm is not None and sm != {}:
        sm["hdeck"] = int(k)
    return int(k)


def decks_of(H, hive, n, caste):
    """The decks this unit works: its own, and those below ground nobody of its caste lives on and its own is nearest to."""
    mine = home_deck(H, hive, n)
    tab = _rt(H).setdefault("crew", {})
    key = (hive.get("id"), caste)
    units = tuple(H.units_of(hive, caste))
    got = tab.get(key)
    if got is None or got[0] != units:
        got = tab[key] = (units, {home_deck(H, hive, u) for u in units})
    homes = got[1] | {mine}
    out = {mine}
    for d in (0, 1, 2, 3):
        if d not in homes and min(homes, key=lambda h: (abs(h - d), h)) == mine:
            out.add(d)
    return out


def leave_alone(n, key, now):
    """This unit could not do that one (no way to it, not done when it tried): another first, for a while."""
    rt = _notes(n)
    no = rt.setdefault("ch_no", {})
    no[key] = now + NOT_NOW
    if len(no) > 32:
        for k in sorted(no, key=no.get)[:16]:
            no.pop(k, None)


def _notes(n):
    rt = getattr(n, "hv_rt", None)
    if rt is None:
        rt = {}
        n.hv_rt = rt
    return rt


def why(job, rng=random):
    ls = WHY.get(job)
    return rng.choice(ls) if ls else "It wants doing."


def chore_cell(H, hive, dev, job):
    """Where whoever does it stands: the machine's stand - or the cell its Kind names for this job, near a point no arm
    reaches from there (an optional chore_cell(H, hive, dev, job) -> a world cell to stand in, or None)."""
    fn = _own(dev.get("kind"), "chore_cell")
    if fn is not None:
        try:
            c = fn(H, hive, dev, job)
            if isinstance(c, (list, tuple)) and len(c) == 3:
                return [int(v) for v in c]
        except Exception:
            errors.report("the Hollow (chores): where a chore is done", who=dev.get("id"))
    return dev["stand"]


def offer(H, ctx, n, caste, now=None, top=2, jobs=None, ask=None):
    """The best open chores for this unit (6.2), best first: [{"score", "job", "dev", "k", "at", "cell", "key", "ttl", "dur",
    "anim", "why", "occ", "kw"}].  Weight x (0.6 + 0.6 tend) (kindspec.chore_score; a sabotaged machine's service at its
    boost), less the way there - three times over off its own decks, which it leaves only for what cannot wait.  Never one
    another of them is at, one it has just failed at, or one the hive has not the materials for.  jobs: only these; ask:
    (device, job, kw) - only that one, asked for by what it has seen, whatever the machine's own rule says (ASKED)."""
    from . import alien_actions as AA
    from . import route as RT
    hive = AA.hive_of(H, n)
    if hive is None or gen_of(hive) < 2 or idle_hive(hive):
        return []
    now = ctx.now() if now is None else now
    dr = (n.d.get("hollow") or {}).get("drives") or {}
    drive = _fin(dr.get("tend"), 0.5)
    mine = decks_of(H, hive, n, caste)
    here = RT.deck_of(hive, n.pos)
    no = _notes(n).get("ch_no") or {}
    afford = {}
    out = []

    def add(job, spec, dev, cell, at, k, kw, w=None):
        key = _claim_key(spec, dev, kw, hive)
        if no.get(key, -1.0) > now or AA.claimed(H, key, n.id, now, ttl=_fin(spec.get("ttl"), 60.0)):
            return
        nd = needs_of(spec, dev)
        if nd:
            ak = tuple(sorted(nd.items()))
            if ak not in afford:
                afford[ak] = affordable(hive, nd)
            if not afford[ak]:
                return
        s = dict(spec, w=w) if w is not None else spec
        deck = deck_at(hive, cell)
        away = deck not in mine
        if away and _fin(s.get("w"), 0.0) < URGENT:
            return
        d = AA.hd(AA.centre(cell), n.pos) + (30.0 * abs(deck - here))
        pen = min(FAR_PEN, d / 200.0) * (FAR_DECK if away else 1.0)
        out.append({"score": KS.chore_score(s, caste, drive) - pen, "job": job, "dev": dev["id"] if dev is not None else None,
                    "k": k, "at": list(at), "cell": list(cell), "key": key, "ttl": _fin(spec.get("ttl"), 60.0),
                    "dur": _fin(spec.get("dur"), 4.0), "anim": spec.get("anim") or "work", "why": why(job),
                    "occ": next((x for x in (dev or {}).get("occ") or () if x), None), "kw": dict(kw)})
    if ask is not None:
        dev, job, kw = ask
        c = chore_of(dev.get("kind"), job, 2)
        if c is not None and job in ASKED and caste in c.castes and dev.get("stand"):
            add(job, c.spec, dev, chore_cell(H, hive, dev, job), dev["a"], dev.get("kind"), kw)
        return out
    for dev, spec in chores_open(H, hive, caste, now=now):
        job = spec["job"]
        if (jobs is not None and job not in jobs) or job in ("wall", "meet", "goods") or not dev.get("stand"):
            continue                                    # (a wall is mended where it broke, a crate carried up: hive_jobs;
                                                        #  a capsule is met by whoever is promised for it: HollowHandoff)
        kw = {}
        if job == "skin":
            mask = _worn_mask(H, ctx, hive)
            if mask is None:
                continue
            kw["mask"] = mask
        w = None
        c = chore_of(dev.get("kind"), job, 2)
        if c is not None and c.boost is not None:
            try:
                if _true(c, H, hive, dev, now, c.boost[0]):
                    w = c.boost[1]
            except Exception:
                w = None
        add(job, spec, dev, chore_cell(H, hive, dev, job), dev["a"], dev.get("kind"), kw, w)
    for j in hive_jobs(H, hive, caste, now):
        if jobs is not None and j["job"] not in jobs:
            continue
        add(j["job"], _hive_chore(j["job"]), j["dev"], j["cell"], j["at"], j["k"], j["kw"])
    out.sort(key=lambda o: (-o["score"], o["key"]))
    return out[:top] if top else out


def _claim_key(spec, dev, kw, hive):
    """One pair of hands to a chore: the device's claim, or the hive's own ("hive:wall" at that wall)."""
    c = spec.get("claim") or "dev"
    if dev is not None and not c.startswith("hive"):
        return "dev:" + dev["id"]
    tail = kw.get("slot") or kw.get("deck") or (",".join(str(int(v)) for v in kw["cell"]) if kw.get("cell") else "")
    return "%s:%s:%s" % (c, hive.get("id"), tail) if tail != "" else "%s:%s" % (c, hive.get("id"))


def _worn_mask(H, ctx, hive):
    """A Mask at home whose face is worn and not growing yet."""
    from . import alien_actions as AA
    for mid in H.units_of(hive, "mask"):
        m = ctx.active.get(mid)
        if m is None:
            continue
        h = AA.hv(m)
        worn = h.get("form") != "mask" or _fin((h.get("mask") or {}).get("integrity"), 1.0) < 0.5
        if worn and (h.get("task") or {}).get("k") in (None, "idle") and AA.vat_for(H, hive, mid) is None:
            return mid
    return None


# ====================================================================== the beat, and the hive's own hand
def beat(H, hive, dtc, now, near=False):
    """Once a beat, after the devices worked (alien_mind.bg_hive): the touched devices looked at - and the rest in turn
    while the player is near, all of them when she is not - then what the hive's own hand does where nobody can see it.
    Returns how many chores that was."""
    if gen_of(hive) < 2 or idle_hive(hive):
        return 0
    now = float(now)
    tab = ids(H, hive)
    n = len(tab["all"])
    if not n:
        return 0
    if not near or _rt(H)["cur"].get(hive.get("id")) is None:
        look(H, hive, now)
    else:
        rt = _rt(H)
        devs = hive.get("devices") or {}
        v = rt["v"]
        for did in tab["all"]:
            dev = devs.get(did)
            if dev is not None and v.get(did) != dev.get("v"):
                refresh(H, hive, dev, now)
        look(H, hive, now, most=max(1, int(math.ceil(n * max(0.05, float(dtc)) / LOOK_FULL))))
    return unseen(H, hive, now)


def unseen(H, hive, now):
    """The chores left open past their unseen_h at machines out of the player's sight, done by the hive itself while one of
    the caste lives in it (6.1).  What growth and the goods post do out of sight is theirs."""
    from . import alien_actions as AA
    done = 0
    devs = hive.get("devices") or {}
    no = _rt(H)["no"]
    crew = {}

    def has(castes):
        for c in castes:
            if c not in crew:
                crew[c] = bool(H.units_of(hive, c))
            if crew[c]:
                return True
        return False
    due = []
    for job, dids in index(H).items():
        if job in GROWTH_JOBS or job == "skin":
            continue
        for did in dids:
            dev = devs.get(did)
            if dev is None:
                continue
            c = chore_of(dev.get("kind"), job, 2)
            h = c.spec.get("unseen_h") if c is not None else None
            if h is None:
                continue
            t = _fin((dev.get("ch_t") or {}).get(job), now)
            if now - t >= _fin(h) * GAME_HOUR and no.get((did, job), -1.0) <= now:
                due.append((t + _fin(h) * GAME_HOUR, did, job, c))
    for t, did, job, c in sorted(due, key=lambda x: x[:3]):
        dev = devs[did]
        if not has(c.castes) or seen(H, hive, dev.get("a")) or AA.claimed(H, "dev:" + did, None, now, ttl=60.0):
            continue
        if do(H, hive, dev, job, "hive", now=now):
            done += 1
            no.pop((did, job), None)
        else:
            no[(did, job)] = now + AGAIN
    if ECO.is_v2(hive) and (hive["eco"].get("fb") or {}).get("blackstart") and has((WRIGHT,)):
        for j in hive_jobs(H, hive, WRIGHT, now):
            if j["job"] == "spark" and now - j["t"] >= GAME_HOUR and not seen(H, hive, j["cell"]):
                done += bool(do(H, hive, None, "spark", "hive", now=now, **j["kw"]))
    if len(no) > 512:
        for k in [k for k, t in no.items() if t <= now]:
            no.pop(k, None)
    return done


# ====================================================================== the crews of the decks (6.4)
# a factory's people: v1's surface castes, and a crew to a deck below (totals 24 / 35 / 46)
CREWS_V2 = {
    "small": {"keeper": 6, "wright": 5, "sentinel": 3, "drone": 4},
    "medium": {"keeper": 9, "wright": 7, "sentinel": 5, "drone": 5},
    "large": {"keeper": 12, "wright": 9, "sentinel": 7, "drone": 6},
}
ORDER_OF_FOUNDING = ("cantor", "mask", "pilot", "seeker", "reaper", "keeper", "wright", "sentinel", "drone")
SURFACE = ("mask", "pilot", "seeker", "reaper")
# where the Sentinels stand: the gate, a Long Throat each, then the seal-door groups down the ways out
GUARD_DECKS = (0, 2, 3, 1, 1, 2, 1)
DRONE_DECKS = (1, 2, 3, 1, 2, 3)        # one to a gullet, one to the Vault Hall (deck 1), then the works below


def share(n, weights):
    """n people over places by weight, one to each place first (as far as they go): {place: how many}."""
    ws = {k: max(0.0, _fin(w)) for k, w in weights.items()}
    keys = sorted(ws, key=lambda k: (-ws[k], k))
    out = {k: 0 for k in keys}
    for k in keys[:n]:
        out[k] = 1
    left = n - sum(out.values())
    tot = sum(ws.values()) or 1.0
    for _ in range(max(0, left)):
        k = max(keys, key=lambda q: (n * ws[q] / tot - out[q], ws[q], -keys.index(q)))
        out[k] += 1
    return out


def crews_v2(H, hive, rng=None):
    """The people a factory hive is founded with, in the order they are made: [{"caste", "deck", "home": [x, y, z]}].
    The Cantor lives by its dais, the Masks, Pilots, Seekers and Reapers on the surface; below it every deck has its own:
    Keepers by how many it holds (one at least), Wrights by its machines, Drones by its gullet and the Vault Hall,
    Sentinels by the gate, the Long Throats and the seal-doors.  A home is a rest niche of its deck of its own while there
    are any (a Sentinel's: a post of its own, then a place in its deck's halls)."""
    rng = rng or random.Random(int(_fin(hive.get("seed"), 0)))
    size = hive.get("size") if hive.get("size") in CREWS_V2 else "medium"
    crew = dict(CREW.get(size, CREW["medium"]))
    crew.update(CREWS_V2[size])
    a = hive.get("a") or {}
    rest = [[list(c) for c in pts if c] for pts in a.get("rest_by_deck") or ()]
    spawn = [[list(c) for c in pts if c] for pts in a.get("spawn_by_deck") or ()]
    while len(rest) < 4:
        rest.append([])
    while len(spawn) < 4:
        spawn.append([])
    flat_r = [list(c) for c in a.get("rest") or () if c]
    flat_s = [list(c) for c in a.get("spawn") or () if c] or [[hive.get("x", 0), hive.get("y", 0) + 1, hive.get("z", 0)]]
    if not any(rest):
        for c in flat_r:
            rest[deck_at(hive, c)].append(c)
    if not any(spawn):
        for c in flat_s:
            spawn[deck_at(hive, c)].append(c)
    held, mach = {1: 0.0, 2: 0.0, 3: 0.0}, {1: 0.0, 2: 0.0, 3: 0.0}
    kinds = _dv().KINDS
    machines = set(KS.machines(2))
    for dev in (hive.get("devices") or {}).values():
        d = deck_of(hive, dev)
        d = 1 if d < 1 else min(3, d)
        k = kinds.get(dev.get("kind"))
        if k is not None and getattr(k, "holds", False) and getattr(k, "capacity", False):
            held[d] += int(_fin(dev.get("slots"), 1))
        if dev.get("kind") in machines:
            mach[d] += 1.0
    for p in hive.get("pens") or ():
        if p.get("inside"):
            held[max(1, deck_at(hive, p["inside"]))] += int(_fin(p.get("slots"), 3))
    has = {1, 2, 3} if a.get("decks") is None else ({int(_fin(x.get("id"))) for x in a["decks"]} & {1, 2, 3}) or {1}
    decks = {}
    decks["keeper"] = _spread(share(crew["keeper"], {d: held[d] for d in sorted(has)}))
    decks["wright"] = _spread(share(crew["wright"], {d: mach[d] for d in sorted(has)}))
    decks["sentinel"] = [d if d in has or d == 0 else 1 for d in GUARD_DECKS[:crew["sentinel"]]]
    decks["drone"] = [d if d in has else 1 for d in DRONE_DECKS[:crew["drone"]]]
    nex = next((x for x in (hive.get("devices") or {}).values() if x.get("kind") == "nexus"), None)
    decks["cantor"] = [deck_of(hive, nex) if nex is not None else 1] * crew.get("cantor", 1)
    posts = {}
    for p in a.get("posts") or ():
        if p.get("k") == "sentinel" and p.get("p"):
            posts.setdefault(p.get("deck"), []).append(list(p["p"]))
    # where a deck's Sentinels live: its posts, then places in its halls, then the last of its niches (the others' come first)
    guard = {}
    for d in range(4):
        guard[d] = []
        for c in (posts.get(d) or []) + spawn[d] + rest[d][::-1]:
            if c not in guard[d]:
                guard[d].append(c)
    used = collections.Counter()
    out = []
    for caste in ORDER_OF_FOUNDING:
        for i in range(int(crew.get(caste, 0))):
            d = 0 if caste in SURFACE else decks[caste][i % len(decks[caste])] if decks.get(caste) else 1
            own = guard[d] if caste == "sentinel" else None
            pts = own or rest[d] or spawn[d]
            key = ("p" if own else "r", d)
            j = used[key]
            used[key] += 1
            if not own and j >= len(pts) and spawn[d]:
                pts, j = spawn[d], j - len(rest[d])     # (more of them than niches on their deck: a place in its halls)
            if not pts:
                pts, j = flat_s, rng.randrange(len(flat_s))
            out.append({"caste": caste, "deck": int(d), "home": [int(v) for v in pts[j % len(pts)]]})
    return out


def _spread(by):
    """{deck: n} as the decks of n people, each deck's turn in order (1, 2, 3, 1, 2 ...): whoever is made first is spread."""
    left = dict(by)
    out = []
    while any(left.values()):
        for d in sorted(left):
            if left[d] > 0:
                left[d] -= 1
                out.append(d)
    return out


# ====================================================================== what a unit's hands are at (G-2)
def tend(n, k, j, at):
    """This unit works at something: the kind, the job (integration 2.4's word for it) and the cell its hands are at.  The
    snapshot sends it while its anim is 'work'; it goes when the chore ends (tend(n, None, None, None))."""
    if j is None:
        rt = getattr(n, "hv_rt", None)
        if rt:
            rt.pop("tend", None)
        return
    _notes(n)["tend"] = {"k": k, "j": j, "at": [int(math.floor(float(v))) for v in at]}


def tend_of(n):
    """{"k", "j", "at"} while the unit's hands are at a chore, else None (hooks.snapshot: the alien's `tend`)."""
    rt = getattr(n, "hv_rt", None)
    if not rt or getattr(n, "anim", None) != "work":
        return None
    return rt.get("tend")


def called(n, on=True):
    if on:
        n.hv_called = True
    elif getattr(n, "hv_called", False):
        n.hv_called = False


def called_of(n):
    """1 while she walks a call (hooks.snapshot: the captive's `called`), else 0."""
    return 1 if getattr(n, "hv_called", False) else 0


# ====================================================================== the far deck's Keeper (audit F3)
def _order_for(hive, nid):
    return next((o for o in hive.get("orders") or () if isinstance(o, dict) and o.get("id") == nid), None)


def reserve_keeper(H, hive, nid, deck, now=None, not_by=None):
    """Promise a Keeper of the deck a capsule will come to: whoever is free there and nearest its station waits for her
    (HollowHandoff) - her order's "far" = {"by", "deck", "t"}.  The same one again while its promise holds.  Returns the
    Keeper's id, or None: nobody - then she walks, or waits, and no capsule goes (F3)."""
    now = _now(H) if now is None else now
    o = _order_for(hive, nid)
    if o is None:
        return None
    far = o.get("far")
    if isinstance(far, dict) and far.get("deck") == deck and _keeper_ok(H, hive, far.get("by"), nid, now):
        far["t"] = round(now, 1)
        return far["by"]
    best = None
    world = H.s.npcs.active.get(nid) is not None        # (she is in the world: only one there can open for her)
    taken = {(x.get("far") or {}).get("by") for x in hive.get("orders") or () if isinstance(x, dict) and x is not o}
    busy = {x.get("by") for x in hive.get("orders") or () if isinstance(x, dict) and x.get("by")
            and now - _fin(x.get("bt"), -1e18) < HOLD_R}
    for u in H.units_of(hive, KEEPER):
        if u == not_by or u in taken or u in busy or not _keeper_ok(H, hive, u, nid, now) \
                or (world and u not in H.s.npcs.active):
            continue
        sm = H.s.npcs.index.get(u) or {}
        act = H.s.npcs.active.get(u)
        pos = act.pos if act is not None else sm.get("pos")
        at = deck_at(hive, pos) if pos else home_deck(H, hive, u)
        key = (0 if at == deck else 1 if home_deck(H, hive, u) == deck else 2 + abs(at - deck), 0 if act is not None else 1, u)
        if best is None or key < best[0]:
            best = (key, u)
    if best is None or best[0][0] >= 2:
        return None
    o["far"] = {"by": best[1], "deck": int(deck), "t": round(now, 1)}
    return best[1]


def _keeper_ok(H, hive, uid, nid, now):
    """May this Keeper be counted on: one of the hive's, alive, not senseless, leading nobody else?"""
    sm = H.s.npcs.index.get(uid) if isinstance(uid, str) else None
    if sm is None or not sm.get("alive") or sm.get("hcaste") != KEEPER or uid not in (hive.get("units") or ()):
        return False
    u = H.s.npcs.active.get(uid)
    if u is None:
        return True
    lead = ((u.d.get("hollow") or {}).get("lead") or {}).get("id")
    return bool(u.alive and not u.body.unconscious and lead in (None, nid))


def reserved_keeper(H, hive, nid, now=None):
    """The Keeper promised for her at the far station, while the promise holds - else None."""
    o = _order_for(hive, nid)
    far = (o or {}).get("far")
    if not isinstance(far, dict):
        return None
    now = _now(H) if now is None else now
    if now - _fin(far.get("t"), -1e18) > HOLD_R or not _keeper_ok(H, hive, far.get("by"), nid, now):
        return None
    return far["by"]


def release_keeper(hive, nid):
    o = _order_for(hive, nid)
    if o is not None:
        o.pop("far", None)


# ====================================================================== the vital floor's asks (audit D1(b))
def floor_watch(H, hive, now):
    """Whose failing body waits for a Keeper, and which Keeper goes: {keeper: her} - once a beat.  The nearest of them,
    whatever his deck, who leads nobody; after a few seconds with nobody free, one who leads someone on a lesser errand:
    he lets go of that cord (alien_actions.HollowLead).  His mind is told at once (its interrupt), and what he was at he
    drops: this comes before every other Keeper's work."""
    from . import alien_actions as AA
    tab = table(H, hive, "floor")
    asks = [o for o in hive.get("orders") or () if AA.urgent(o)]
    if not asks:
        tab.clear()
        return tab
    act = H.s.npcs.active
    want = {}
    for o in asks:
        her = act.get(o.get("id"))
        if her is None or not her.alive:
            continue                                    # (out of the world: the background's, at once)
        if AA.riding(o, her, now):
            continue                                    # (in the tube, and somebody waits for her at the other end)
        by = act.get(o.get("by"))
        if by is not None and by.alive and not by.body.unconscious and now - _fin(o.get("bt"), -1e18) < HOLD_R:
            continue
        o.setdefault("t0", o.get("t"))
        want[her.id] = (o, her)
    no = _rt(H)["no"]
    for u in list(tab):
        nid, t = tab[u]
        if nid not in want or act.get(u) is None or not act[u].alive:
            del tab[u]
        elif now - t > FLOOR_TRY:                       # (named, and he has not come to it: another)
            no[(u, nid)] = now + 60.0
            del tab[u]
    given = {nid for nid, _ in tab.values()}
    if not want or all(nid in given for nid in want):
        return tab
    hers = {o.get("by") for o in asks}
    free = []
    for u in H.units_of(hive, KEEPER):
        n = act.get(u)
        if n is None or u in tab or u in hers or not n.alive or n.body.unconscious or n.body.health() < 0.3:
            continue
        lead = (AA.hv(n).get("lead") or {}).get("id")
        if lead and AA.urgent(_order_for(hive, lead)):
            continue
        free.append((1 if lead else 0, n))
    for nid, (o, her) in sorted(want.items(), key=lambda e: (_fin(e[1][0].get("t0"), now), e[0])):
        if nid in given:
            continue
        late = now - _fin(o.get("t0"), now) >= FLOOR_LATE
        best = min(((k, AA.way(hive, n.pos, her.pos), n.id, n) for k, n in free
                    if (k == 0 or late) and no.get((n.id, nid), -1.0) <= now), key=lambda e: e[:3], default=None)
        if best is None:
            continue
        n = best[3]
        tab[n.id] = (nid, now)
        free = [f for f in free if f[1] is not n]
        br = H.s.npcs.brains.get(n.id)
        if br is not None:
            br.interrupt = "floor"
    return tab


def floor_of(H, hive, uid):
    """Whom this Keeper is to go for, her body failing (floor_watch) - or None."""
    e = table(H, hive, "floor").get(uid)
    return e[0] if e else None


def launch_ok(H, hive, nid, now=None):
    """May the capsule she sits in go (F3)?  Only while the far deck's Keeper is promised to her."""
    return reserved_keeper(H, hive, nid, now) is not None
