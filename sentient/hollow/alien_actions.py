"""The Hollow's actions: what the castes do in the world (docs/hollow.md; the minds that choose them: alien_mind.py).

Every action is an ordinary brain action (ai/actions.py) under a "hollow_" name, in one of the brain's fourteen groups
(the habit network has exactly those).  A true form's label is never shown (hooks.snapshot); a Mask's is - so every
action carries `mask_label`, the plain thing its cover would be doing ("taking a stroll"), and that is what people see.

Nothing here is scripted.  An action carries out one decision of the mind - walk the perimeter, lead a captive to the
frame the Cantor named, stalk a woman walking alone in the dark - and ends when it is done or when what it relied on is
gone (she is no longer alone, the captive was taken from it, the way is blocked); the mind then decides again from what
the unit perceives.

What these lean on is called guarded (a missing or broken part never stops an alien): holds.py (tethers), devices.py
(put, release), the device kinds' extras as docs/hollow.md gives them (dev_maw.intake(H, hive, dev, n, by),
dev_vine.bowl(H, hive, dev), Cocoon.crack(H, hive, dev, by), dev_loom.collect(H, hive, dev), Frame.restart(H, hive, dev,
by), dev_dynamo.unjam(H, hive, dev, by), dev_fixtures start(H, hive, dev, mask) / rest(H, n, dtc) / speak(H, hive, dev,
on)), gallery.py (place, study), the harrow-ships (ufo.py: a crew's "board" and "fetch" tasks), the line tables
(alien_lines.py, captive_lines.py) and the manager (take, strip, deposit, learn_town).  Hard rules kept here: only
adult women are ever stunned or taken (takeable, checked again at the moment of taking); items are taken, never clothes
(manager.strip); the lash stuns and stops the moment she is down.
"""
import importlib
import math
import random

from ..core import errors
from ..core.rng import clamp
from ..ai import actions as A
from ..ai import nav
from ..world import blocks as B
from ..ai import perception as P
from ..items import items as I
from ..life.memory import GAME_HOUR
from . import ADULT, is_hollow, masked, target_ok, takeable, player_hidden, PEN_ROOM, pen_room
from . import route as ROUTE

L_TETHER = 4.2              # the tow tether's length (holds.TETHER_LEN)
REACH = 1.6                 # arm's reach: the strip reflex, a Keeper's sting
LASH_REACH = 2.2            # the neural lash strikes from this close
STUN_S = (90.0, 150.0)      # clock seconds a lash (or a sting) keeps her senseless
ALONE_R = 15.0              # "alone": nobody else within this who could see her
# (PEN_ROOM, pen_room: the people a pen takes - hollow/__init__.py, the one number every reader uses)
SEE_TOWN = 300.0            # a Seeker in the world makes out a town this far past its edge in daylight (cantor.SEE_TOWN,
                            # the background's reckoning of the same look, is the shorter 190)
MASK_DAY = 0.12             # a Mask's face wears this much per game day in town
TAKE_S = 1.6                # a chore's materials taken out of a gullet
SETTLE_S = 6.0              # a Keeper before a woman whose crown slipped
SETTLED = ("It only stood there and hummed. The noise in my skull went down.", "It looked at the crown, not at me. Then it was quieter.",
           "It let the thing loosen a little. Why would it do that?")
SEAT_S = 240.0              # a Mask's longest sitting at its glass (it looks about it then, and sits down again)
CALL_S = 4.0                # a Keeper's hands at the Carillon before it sounds
CALL_HUSH, CALL_KNOWS, CALL_GOES = 0.35, 0.3, 0.3     # who a call can draw, what she must know of it, what gets her up
CALL_GRILLE = 0.002         # sap: a grille lifted for a called woman
CALL_PACE = 0.8             # m/s: how a called woman walks
CALL_STILL_S = 30.0         # ... and stands when an alarm (this loud) goes up on her way
CALL_ALARM = 0.3
CALL_HUM_S = 9.0
CALL_THOUGHTS = {
    "call.walk": ("The bells. My feet know this one.", "It is easier to go than to stand still.",
                  "I am walking. I did not decide to.", "Down the hall, to where it stops ringing. That is all there is.",
                  "Somebody is humming. I think it is me."),
    "call.hum": ("Not that one. I'll hum until it stops.", "My own tune. Louder than theirs.",
                 "It wants me to stand up. I am going to sing instead."),
    "call.stop": ("It stopped. Where am I?", "The bells are gone. What am I doing in this corridor?",
                  "Nobody is holding me. Nobody is holding me."),
}
TUBE_FLOOR_S = 10.0         # the vital floor's order rides the Throatway once it is this old (audit D1(b))
TUBE_WAIT_S = 20.0          # how long a Keeper waits at a station for the far deck's to be free, before the stairs
MEET_S = 60.0               # how long the far deck's Keeper waits at a station for a capsule (the hatch opens by itself then)
RIDE_S = 120.0              # a ride older than this went wrong: her order is any Keeper's again, wherever she is
LIFT_S = 4.0                # a crate lifted off a lower gullet; and set down in the Vault Hall in half of it
CRATE_PACE = 0.8            # the pace with a crate, up the stairs


# ====================================================================== small helpers
def H_of(ctx):
    return getattr(getattr(ctx, "s", None), "hollow", None)


def hv(n):
    d = n.d.get("hollow")
    if not isinstance(d, dict):
        d = n.d["hollow"] = {}
    return d


def hive_of(H, n):
    if H is None:
        return None
    return H.hives.get((n.d.get("hollow") or {}).get("hive"))


def rt_of(n):
    """The unit's runtime notes (never saved): wounds seen, the last alarm, timers."""
    rt = getattr(n, "hv_rt", None)
    if rt is None:
        rt = {}
        n.hv_rt = rt
    return rt


def feet(p):
    return (int(math.floor(p[0])), int(math.floor(p[1] + 0.05)), int(math.floor(p[2])))


def centre(c):
    return [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5]


def hd(a, b):
    return math.hypot(a[0] - b[0], a[2] - b[2])


def caste_of(n):
    return (n.d.get("hollow") or {}).get("caste") or "drone"


def night(ctx):
    h = ctx.s.clock.hour
    return h >= 21.0 or h < 5.0


def daylight(ctx):
    try:
        return ctx.s.clock.daylight()
    except Exception:
        return 1.0


def town_at(ctx, pos):
    try:
        return ctx.s.townreg.town_at(pos[0], pos[2])
    except Exception:
        return None


def ground_cell(ctx, x, z, y_ref=None, radius=5):
    """A cell to stand on out in the open about (x, z): the ground itself where its chunk is loaded, else a cell at the
    map's height there (good enough to steer toward)."""
    w = ctx.world
    try:
        c = nav.nearest_ground(w, x, z, y_ref=y_ref, radius=radius)
        if c:
            return list(c)
    except Exception:
        pass
    try:
        from ..ai import routes as R
        from ..ai import landscape as L
        y = int(math.floor(L.ground(R.landmap(ctx.s.wm), x, z))) + 1
    except Exception:
        y = int(y_ref if y_ref is not None else 64)
    return [int(math.floor(x)), y, int(math.floor(z))]


# ---------------------------------------------------------------------- sibling modules that may not be there yet
_MODS = {}


def mod(name):
    """A sibling module (the line tables, the device kinds' extras, the gallery) - None while it is not there."""
    if name in _MODS:
        return _MODS[name]
    m = None
    try:
        m = importlib.import_module("%s.%s" % (__package__, name))
    except ImportError:
        m = None
    except Exception:
        errors.report("the Hollow: loading %s" % name)
        m = None
    _MODS[name] = m
    return m


def ext(modname, *names):
    """The first of these functions the module has, or None."""
    m = mod(modname)
    if m is None:
        return None
    for nm in names:
        fn = getattr(m, nm, None)
        if callable(fn):
            return fn
    return None


def kind_ext(kind, *names):
    """The first of these methods the device kind has (the dev_<kind>.py class registered over the basic one), or None."""
    try:
        from .devices import KINDS
        k = KINDS.get(kind)
    except Exception:
        k = None
    for nm in names:
        fn = getattr(k, nm, None) if k is not None else None
        if callable(fn):
            return fn
    return None


def call(fn, *args, what="the Hollow: a device's extra"):
    """Call an extra; (True, result), or (False, None) if it raised (reported)."""
    try:
        return True, fn(*args)
    except Exception:
        errors.report(what)
        return False, None


def CH():
    """chores.py: the work of a factory hive (its own import of this module is made as it is needed: no circle)."""
    from . import chores
    return chores


def factory(hive):
    """Is this a hive of generator 2 (the factory: decks, crews, chores)?"""
    try:
        return int((hive or {}).get("gen", 1) or 1) >= 2
    except (TypeError, ValueError):
        return False


def way(hive, p, q):
    """How far it is from one place in the hive to another, as its people reckon: across the floor, and the stairs (a
    hive of generator 1 has the one deck below: across the floor)."""
    if not factory(hive):
        return hd(p, q)
    C = CH()
    return hd(p, q) + 30.0 * abs(C.deck_at(hive, p) - C.deck_at(hive, q))


def of_kind(H, hive, kind):
    """The hive's devices of a kind: a factory's from its table, never by a look through them all."""
    return CH().of_kind(H, hive, kind) if factory(hive) else H.devices.devices_of(hive, kind)


# ---------------------------------------------------------------------- words and thoughts
def line(ctx, key, n=None, table="alien_lines", **fmt):
    m = mod(table)
    fn = getattr(m, "pick", None) if m is not None else None
    if fn is None:
        return None
    try:
        s = fn(ctx, key, n, None, None, **fmt)
    except Exception:
        errors.report("the Hollow: a line (%s)" % key)
        return None
    return s if isinstance(s, str) and s and s != "..." else None


def speak(ctx, n, key, table="alien_lines", kind=None, **fmt):
    """Say (or, with kind, cry out) a line for key; the line said, or None (no table, no such key)."""
    s = line(ctx, key, n, table, **fmt)
    if s:
        try:
            if kind:
                ctx.shout(n, s, kind)
            else:
                ctx.say(n, s)
        except Exception:
            errors.report("the Hollow: speaking", who=getattr(n, "id", None))
    return s


def thought_text(n, ctx=None, key=None):
    """One of its own thoughts: the caste's (alien, indifferent) - or, while it wears its face, mostly the plain human
    ones its cover pretends to have (alien_lines.THOUGHTS["mask_cover"])."""
    m = mod("alien_lines")
    fn = getattr(m, "think", None) if m is not None else None
    if fn is None:
        return None
    h = n.d.get("hollow") or {}
    if key is None:
        key = h.get("caste") or "drone"
        if h.get("form") == "mask" and random.random() < 0.75:
            key = "mask_cover"
    town = None
    if ctx is not None:
        t = town_at(ctx, n.pos)
        town = t.get("name") if t else None
    try:
        s = fn(key, n, None, town=town)
    except Exception:
        errors.report("the Hollow: a thought")
        return None
    return s if isinstance(s, str) and s and s != "..." else None


def think(n, ctx, key=None):
    s = thought_text(n, ctx, key)
    if s:
        n.mind.think(ctx.now(), s)


def fx(ctx, kind, **kw):
    try:
        m = {"t": "fx", "kind": kind}
        m.update(kw)
        ctx.s.app.broadcast(m)
    except Exception:
        pass


def rpos(p):
    return [round(float(v), 2) for v in p]


# ---------------------------------------------------------------------- claims: two units never go for the same person
def _claims(H):
    c = getattr(H, "_am_claims", None)
    if c is None:
        c = {}
        H._am_claims = c
    return c


def claimed(H, key, who, now, ttl=45.0):
    """Is key (a person) being seen to by another unit of the hive that is in the world?"""
    cur = _claims(H).get(key)
    return bool(cur and cur[0] != who and now - cur[1] < ttl and cur[0] in H.s.npcs.active)


def claim(H, key, who, now):
    _claims(H)[key] = (who, now)


def unclaim(H, key, who):
    c = _claims(H)
    if c.get(key, (None,))[0] == who:
        c.pop(key, None)


# ---------------------------------------------------------------------- people
def carries(o):
    """Anything the reflex takes: any item but clothes (never taken) and the hive's own gel, or money."""
    try:
        for it in o.inv.slots:
            if it and not str(it.get("k", "")).startswith("cloth:") and it.get("k") != "hollow_gel":
                return True
    except Exception:
        return False
    return float(getattr(o, "wallet", 0.0) or 0.0) > 0.0


def holder_of(o):
    return (o.d.get("tether") or {}).get("by")


def minor(o):
    """Someone under eighteen (never one of the Hollow, never the player): no blow of theirs is ever aimed at one."""
    d = getattr(o, "d", None)
    if d is None or is_hollow(o):
        return False
    try:
        return float(getattr(o, "age", 99.0)) < ADULT
    except (TypeError, ValueError):
        return False


def spared(o):
    """Whom none of them ever strikes, not even one who struck first: a child, or a woman the hive never takes (an adult
    woman takeable refuses).  In the hive's halls she is an alarm, and no more than that."""
    return minor(o) or (not is_hollow(o) and target_ok(getattr(o, "sex", None), getattr(o, "age", 0.0)) and not takeable(o)
                        and bool(getattr(o, "alive", True)))


def stage_of(H, o):
    """Where a captive of the hive is: held (a device), led (a tether), crown, pen, beam, gallery (on a stand), taken (set
    down for a Keeper with an order for her - a ship's catch on the pad), or loose."""
    if o.d.get("ahold"):
        return "held"
    if o.d.get("tether"):
        return "led"
    if o.d.get("beam"):
        return "beam"
    if o.d.get("crown"):
        return "crown"
    sm = H.s.npcs.index.get(o.id) or {}
    tk = o.d.get("taken") or {}
    st = (sm.get("taken") or {}).get("stage") or tk.get("stage")
    if st == "pen":
        return "pen"
    if o.d.get("display"):
        return "gallery"                            # (on a stand of the gallery; off it - freed, let down - she is loose)
    if st == "taken":
        hive = H.hives.get(tk.get("hive") or (sm.get("taken") or {}).get("hive"))
        if hive is not None and any(x.get("id") == o.id for x in hive.get("orders") or ()):
            return "taken"                          # (the order says where she goes: a Keeper's, not a recapture)
    return "loose"


def watchers(ctx, pos, exclude=(), r=ALONE_R, hollow=False):
    """Who could see this spot now: awake people (and the player) within r with a clear line of sight - never the
    Hollow's own (hollow=True counts them too) nor the people they hold."""
    out = []
    w = ctx.world
    tgt = (pos[0], pos[1] + 1.0, pos[2])
    p = ctx.s.player
    for o in list(ctx.active.values()) + ([] if player_hidden(ctx.s) else [p]):     # (creative mode: the player sees nothing)
        if o.id in exclude:
            continue
        if o is p:
            if not getattr(getattr(p, "body", None), "alive", True):
                continue
        else:
            if not o.alive or o.sleeping or o.body.unconscious:
                continue
            if not hollow and is_hollow(o):
                continue
            if o.d.get("ahold") or o.d.get("tether") or o.d.get("display"):
                continue
        if abs(o.pos[1] - pos[1]) > 8.0 or hd(o.pos, pos) > r:
            continue
        if P.raycast_visibility(w, (o.pos[0], o.pos[1] + 1.6, o.pos[2]), tgt) > 0.3:
            out.append(o)
    return out


def view_yaw(ctx, o):
    fn = getattr(ctx, "_view_yaw", None)
    if fn is not None and o is not ctx.s.player:
        try:
            return fn(o)
        except Exception:
            pass
    return getattr(o, "yaw", 0.0)


def looked_at(ctx, n, r=22.0, cloak=0.0, k=0.2):
    """Someone (not of the hive) looking this way who can make it out (seen at least k, by the light where it stands, less
    its cloak): the first, or None."""
    w = ctx.world
    light = P.light_at(w, n.pos, daylight(ctx), getattr(ctx, "light_cache", None))
    head = (n.pos[0], n.pos[1] + 1.6, n.pos[2])
    chest = (n.pos[0], n.pos[1] + 1.1, n.pos[2])
    p = ctx.s.player
    for o in list(ctx.active.values()) + ([] if player_hidden(ctx.s) else [p]):     # (creative mode: no eyes of theirs)
        if o is n:
            continue
        if o is not p:
            if not o.alive or o.sleeping or o.body.unconscious or is_hollow(o) or o.d.get("ahold"):
                continue
        if hd(o.pos, n.pos) > r or abs(o.pos[1] - n.pos[1]) > 10:
            continue
        eye = (o.pos[0], o.pos[1] + 1.6, o.pos[2])
        v, _, _ = P.view_check(w, eye, view_yaw(ctx, o), head, chest, 120.0, 48.0, max(light, 0.05))
        if v * (1.0 - cloak) > k:
            return o
    return None


# ---------------------------------------------------------------------- the deeds
def stun(ctx, alien, her, lash=True):
    """The neural lash (a Reaper's, a Sentinel's: a real blow for the hit) or a Keeper's sting (no blow): she drops
    senseless for a minute or two.  Never a killing blow - it is a stun, and whoever deals it stops once she is down.
    Returns (down, cooldown)."""
    b = her.body
    if not her.alive or is_hollow(her) or not takeable(her):
        return False, 1.0                       # (only ever an adult woman it may take: hollow.takeable, checked here too)
    if tended(her):
        return False, 1.0                       # (the vital floor let her out, her body failing: she is fetched, never struck)
    if b.unconscious:
        return True, 1.0
    cool = 1.0
    hit = True
    if lash:
        before = sum(p["hp"] for p in b.parts.values())
        try:
            if alien.inv.has("hollow_lash"):
                alien.held = "hollow_lash"
        except Exception:
            pass
        try:
            cool = ctx.attack(alien, her.id)
        except Exception:
            errors.report("the Hollow: the lash", who=alien.id)
        hit = sum(p["hp"] for p in b.parts.values()) < before - 1e-6
    if hit and her.alive:
        b.effects.append(["sedation", 1.0, random.uniform(*STUN_S)])
        b.consciousness = min(b.consciousness, 0.2)
        b.unconscious = True                    # at once (her body's next tick keeps her there: the sedation)
        her.vel[0] = her.vel[2] = 0.0
        fx(ctx, "hollow_stun", id=her.id, by=alien.id)
        return True, cool
    return False, cool


def take(H, ctx, alien, her, how):
    """She is the hive's (manager.take: every item gone, the record, missing from her town).  Adults women only, checked
    once more here."""
    if is_hollow(her) or not takeable(her):
        return False
    tk = her.d.get("taken")
    if isinstance(tk, dict) and tk.get("hive") == hv(alien).get("hive"):
        return True
    try:
        r = H.take(her, alien.id, how)
    except Exception:
        errors.report("the Hollow: taking someone", who=her.id)
        return False
    return r is not None


def tether(H, her, holder, sling=None):
    try:
        from . import holds as HOLDS
        HOLDS.tether_on(H, her, holder, sling)
    except Exception:
        errors.report("the Hollow: a tether", who=her.id)
        her.d["tether"] = {"by": holder, "t": round(H.now(), 1), "len": L_TETHER,
                           "sling": bool(her.body.unconscious) if sling is None else bool(sling)}
    sm = H.s.npcs.index.get(her.id)
    if sm is not None and isinstance(sm.get("taken"), dict):
        tk = dict(sm["taken"])
        tk["by"] = holder                      # (who has her: bg_hive moves her with it while both are out of the world)
        if tk.get("stage") in ("loose", "pen", None):
            tk["stage"] = "taken"
        tk.pop("pen", None)
        sm["taken"] = tk
    tk = her.d.get("taken")
    if isinstance(tk, dict) and tk.get("stage") in ("loose", "pen", "held"):
        tk["stage"] = "taken"
        tk.pop("pen", None)


def untether(H, her, why="transfer"):
    """The cord off her.  "transfer" (and holds' other quiet reasons: pen, stand, ufo...) when the hive has her another
    way at once - no release reaction; any other reason is a real release (holder_hurt: the cord let go of)."""
    try:
        from . import holds as HOLDS
        HOLDS.tether_off(H, her, why)
    except Exception:
        errors.report("the Hollow: a tether off", who=her.id)
        her.d.pop("tether", None)


def strip(H, ctx, alien, her):
    """The reflex: everything she carries, at once (manager.strip: items, never clothes)."""
    if is_hollow(her) or her is ctx.s.player:
        return 0
    try:
        k = H.strip(her, alien.id, why="contact")
    except Exception:
        errors.report("the Hollow: the strip reflex", who=her.id)
        return 0
    if k and not masked(alien):
        speak(ctx, alien, "choir_strip")
    return k


def load(n, goods):
    """Goods of the hive's own taken up by a unit (a tray emptied, a crate off a gullet: {"n": {resource: units}, "q":
    [items]}): what has an item of its own as that item among its haul - so a unit felled on its way drops it like anything
    else it carries - and the rest by the count (hv["goods"]).  Returns how many units it took up."""
    from . import logistics as LG
    h = hv(n)
    haul = h.get("haul")
    if not isinstance(haul, list):
        haul = h["haul"] = []
    got = 0.0
    for x in goods.get("q") or ():
        if isinstance(x, dict) and x.get("k"):
            haul.append(dict(x, n=int(x.get("n") or 1)))
            got += haul[-1]["n"]
    rest = h.get("goods") if isinstance(h.get("goods"), dict) else {}
    for res, v in sorted((goods.get("n") or {}).items()):
        v = float(v)
        key, unit = LG.ITEM_OF.get(res) or (None, 1.0)
        k = int(v / unit + 1e-9) if key and I.get(key) else 0
        got += v
        v -= k * unit
        size = max(1, I.stack_size(key)) if k else 1
        while k > 0:
            haul.append(I.make(key, min(k, size)))
            k -= haul[-1]["n"]
        if v > 1e-9:
            rest[res] = round(float(rest.get(res, 0.0) or 0.0) + v, 6)
    if rest:
        h["goods"] = rest
    if haul and not getattr(n, "held", None):
        n.held = haul[-1].get("k")
    return got


def burdened(n):
    """Does this unit carry anything for the stores?"""
    h = n.d.get("hollow") or {}
    return bool(h.get("haul") or h.get("haul_money") or h.get("goods"))


def deposit(H, n, hive, deck=1):
    """What it carries put away (manager.deposit: the vaults, or their queue).  A factory hive's goods post takes it all
    at the gullet it stands at: deck 1's is home, a lower deck's waits there for the tube or a Drone (logistics)."""
    from . import logistics as LG
    h = hv(n)
    haul = h.get("haul") or []
    money = float(h.get("haul_money", 0.0) or 0.0)
    if not burdened(n):
        return 0
    try:
        if LG.is_v2(hive):
            LG.gullet_put(hive, deck, {"n": dict(h.get("goods") or {}),
                                       "q": [dict(x, n=int(x.get("n") or 1)) for x in haul if isinstance(x, dict)]})
            if money > 0:
                H.deposit(hive, [], money, why="haul")
        else:
            H.deposit(hive, list(haul), money, why="haul")
    except Exception:
        errors.report("the Hollow: a haul put away", who=n.id)
        return 0
    h["haul"] = []
    h["haul_money"] = 0.0
    h.pop("goods", None)
    h.pop("crate", None)
    return len(haul)


def near_vault(hive, pos, r=3.2):
    for c in (hive.get("a") or {}).get("vaults") or ():
        if c and abs(c[1] - pos[1]) < 3.0 and math.hypot(c[0] + 0.5 - pos[0], c[2] + 0.5 - pos[2]) <= r:
            return c
    return None


def shed(H, ctx, n, why="torn"):
    """The face is spent: it sloughs off where it stands (in front of whoever is there) - the name over its head becomes
    its designation, people see what it is (the town watch takes it from there), and it makes for home."""
    h = hv(n)
    if h.get("form") != "mask":
        return False
    h["form"] = "true"
    h.setdefault("mask", {})["integrity"] = 0.0
    n.d["app_v"] = n.d.get("app_v", 0) + 1
    sm = H.s.npcs.index.get(n.id)
    if sm is not None:
        sm["mask_i"] = 0.0
    fx(ctx, "hollow_shed", id=n.id, pos=rpos(n.pos))
    speak(ctx, n, "mask_reveal")
    hive = hive_of(H, n)
    try:
        H.log("%s's face came away (%s)." % (h.get("desig") or n.name, why), hive["id"] if hive else None)
    except Exception:
        pass
    br = ctx.brains.get(n.id)
    if br is not None:
        br.interrupt = "shed"
    return True


def remask(H, ctx, n, hive):
    """A new face at once (units.remask: a new name and face grown from the same pattern) - only where the hive has no
    skin vat of its own that grows one (skin_start)."""
    from . import units as U
    h = hv(n)
    try:
        t = H.town(hive.get("near")) or {}
        U.remask(random.Random(), n.d, t.get("culture") or "hearth", H.s.seed, H.now())
    except Exception:
        errors.report("the Hollow: a new face", who=n.id)
        return False
    h["form"] = "mask"
    h.setdefault("mask", {})["integrity"] = 1.0
    n.d["app_v"] = n.d.get("app_v", 0) + 1
    sm = H.s.npcs.index.get(n.id)
    if sm is not None:
        sm["mask_i"] = 1.0
        sm["name"] = n.d.get("name")
        sm["first"] = n.d.get("first")
    fx(ctx, "hollow_mask", id=n.id)
    try:
        H.log("%s grew a new face (%s)." % (h.get("desig") or n.id, n.d.get("name")), hive["id"])
    except Exception:
        pass
    return True


def skin_start():
    """The skin vat's own start (dev_fixtures: a face grown over a game day from one the Memory Loom read out,
    hive["faces"]), or None where the vat is only a fixture (then a worn Mask is remasked at the vat directly)."""
    return kind_ext("skinvat", "start") or ext("dev_fixtures", "start")


def vat_for(H, hive, nid=None):
    """The hive's skin vat growing nid's face (nid given), or an idle one (None given); None if there is none such."""
    for dev in of_kind(H, hive, "skinvat"):
        if dev.get("broken"):
            continue
        if (nid and dev.get("mask") == nid) or (not nid and not dev.get("mask")):
            return dev
    return None


def ship_of(H, uid):
    """A harrow-ship's record (ufo.py, H.ships.ships), or None."""
    ships = getattr(getattr(H, "ships", None), "ships", None)
    if not uid or not isinstance(ships, dict):
        return None
    u = ships.get(uid)
    return u if isinstance(u, dict) else None


def ship_spot(ctx, u):
    """Ground to stand on beside a ship (where it set down in the field, else under it on the pad)."""
    land = (u.get("mission") or {}).get("land")
    if land and u.get("state") == "landed":
        return [int(land[0]), int(land[1]), int(land[2])]
    p = u.get("pos") or [0.0, 0.0, 0.0]
    return ground_cell(ctx, p[0], p[2], y_ref=p[1] - 3.0) or \
        [int(math.floor(p[0])), int(math.floor(p[1] - 2.5)), int(math.floor(p[2]))]


SHIP_R = 5.0    # close enough to a ship to be taken aboard (ufo.BOARD_R is 6)


# ---------------------------------------------------------------------- missions (the live side of cantor.py's)
def mission_of(hive, n):
    task = hv(n).get("task") or {}
    mid = task.get("mission")
    for m in hive.get("missions") or ():
        if (mid and m.get("id") == mid) or (not mid and m.get("unit") == n.id and m.get("kind") == task.get("k")):
            return m
    return None


def mission_state(ctx, hive, n, state, cargo=None):
    m = mission_of(hive, n)
    if m is None:
        return None
    if m.get("state") != state:
        m["state"] = state
        if state == "work":
            m["work_t"] = round(ctx.now(), 1)
    m["t"] = round(ctx.now(), 1)
    if cargo:
        m.setdefault("cargo", [])
        if cargo not in m["cargo"]:
            m["cargo"].append(cargo)
    return m


def mission_home(H, ctx, hive, n):
    """Home from a mission: struck off the hive's list, the task idle, the haul put away.  A factory hive's mission (the
    Cantor's v2) brings home what it brings out of anyone's sight as well (cantor._home_v2: the towndust, a raid's carts of
    food, the bait nobody took, the blight of a unit that went out undosed)."""
    m = mission_of(hive, n)
    if m is not None:
        try:
            hive["missions"].remove(m)
        except (ValueError, KeyError):
            pass
        if m.get("v2"):
            try:
                from . import cantor as CT
                if CT._v2(hive):
                    CT._home_v2(H, hive, n.id, m)
                    sm = H.s.npcs.index.get(n.id) or {}
                    if sm.get("blight") is not None:
                        hv(n)["blight"] = sm["blight"]      # (its record is this body's while it is in the world)
            except Exception:
                errors.report("the Hollow: a mission's return", who=n.id)
    hv(n)["task"] = {"k": "idle"}
    deposit(H, n, hive)


def home_cell(hive, n):
    h = hv(n)
    c = h.get("home")
    if c:
        return [int(c[0]), int(c[1]), int(c[2])]
    a = hive.get("a") or {}
    g = a.get("gate_in") or [hive["x"], hive["y"] + 1, hive["z"]]
    return [int(g[0]), int(g[1]), int(g[2])]


def town_edge(ctx, hive, t, k=1.05, ang=None):
    """A point on a town's edge - on the hive's side of it unless ang is given - with ground to stand on."""
    if ang is None:
        ang = math.atan2(hive["z"] - t["z"], hive["x"] - t["x"])
    r = float(t.get("r", 40)) * k
    return ground_cell(ctx, t["x"] + math.cos(ang) * r, t["z"] + math.sin(ang) * r, y_ref=t.get("h"))


def town_ok(ctx, n, pos):
    """A true form never goes into a town by day."""
    if masked(n) or daylight(ctx) < 0.35:
        return True
    return town_at(ctx, pos) is None


# ====================================================================== the actions
class _Still:
    """Stands in for a path while an action moves the body itself (steering across open land): the brain's
    standing-still gravity (npcs.py) leaves alone a body whose action has a mover."""
    done = True
    path = ()
    opened = ()
    relock = ()
    goal = None
    speed = 0.0
    i = 0

    def step(self, *a, **k):
        return "arrived"

    def release_doors(self, world, ent=None):
        pass


def _reported(fn, failed, doors=False):
    """An action's begin/step whose errors are reported (errors.log), not only swallowed by the brain: a broken step
    fails the action, as the brain would make it, and the unit decides again.  doors: after each step, the doors its
    ways opened are seen to (HollowAction._doors)."""
    def run(self, npc, ctx, *a):
        try:
            r = fn(self, npc, ctx, *a)
        except Exception:
            errors.report("the Hollow: an action (%s)" % self.name, who=getattr(npc, "id", None))
            return failed
        if doors:
            try:
                self._doors(npc, ctx)
            except Exception:
                errors.report("the Hollow: doors shut behind it (%s)" % self.name, who=getattr(npc, "id", None))
        return r
    run._reported = True
    run.__doc__ = fn.__doc__
    run.__name__ = fn.__name__
    return run


def shut_door(ctx, d, locked, by=None):
    """Shut (and lock again, if it was locked) one half of a door its own people opened: "done", "was" (shut as it should
    be already, or no door there now) or "occupied" (someone stands in or right by the doorway: never shut on anyone)."""
    w = ctx.world
    bid = w.get(d[0], d[1], d[2])
    if not bid or B.SHAPE[bid] != "door":
        return "was"
    m = w.get_meta(d[0], d[1], d[2])
    want = (m & ~4) | (B.DOOR_LOCKED if locked else 0)
    if want == m:
        return "was"
    occ = getattr(ctx, "door_occupied", None)
    try:
        if occ is not None and occ(d[0], d[1], d[2], by):
            return "occupied"
    except Exception:
        pass
    w.set(d[0], d[1], d[2], bid, want, ("npc", getattr(by, "id", None)))
    try:
        if m & 4:
            ctx.on_door(d[0], d[1], d[2], False)
        if locked and not m & B.DOOR_LOCKED:
            ctx.on_lock(d[0], d[1], d[2], True, None)
    except Exception:
        pass
    return "done"


def ajar_left(H):
    """Doors a unit's action ended beside with someone in the doorway (runtime only: door cell -> locked): shut by the
    next look of any of the hive's people in the world (shut_left, from alien_mind.candidates)."""
    if H is None:
        return None
    a = getattr(H, "_am_ajar", None)
    if a is None:
        a = H._am_ajar = {}
    return a


def shut_left(H, ctx):
    a = getattr(H, "_am_ajar", None)
    if not a:
        return
    for d, locked in list(a.items()):
        if shut_door(ctx, d, locked) != "occupied":
            a.pop(d, None)


class HollowAction(A.Action):
    """The castes' actions share this: the hive and the manager at hand, a human label while masked, far travel
    (a path where the land is known, else steering straight across it), and standing still."""
    name = "hollow_base"
    label = "about the hive's work"
    mask_label = "going about his day"
    group = "work"

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        for nm, failed in (("begin", False), ("step", "fail")):
            fn = cls.__dict__.get(nm)
            if fn is not None and not getattr(fn, "_reported", False):
                setattr(cls, nm, _reported(fn, failed, doors=(nm == "step")))

    def start(self, npc, ctx):
        self.label = self.mask_label if masked(npc) else type(self).label
        self.H = H_of(ctx)
        self.hive = hive_of(self.H, npc)
        self.steer_t = 0.0
        self.fgoal = None
        if self.H is None or self.hive is None:
            return False
        return bool(self.begin(npc, ctx))

    def begin(self, npc, ctx):
        return True

    def stop(self, npc, ctx):
        try:
            self._doors(npc, ctx)                   # (what its way now has opened, noted before its mover lets them go)
        except Exception:
            errors.report("the Hollow: doors shut behind it (%s)" % self.name, who=getattr(npc, "id", None))
        if isinstance(self.mover, _Still):
            self.mover = None
        super().stop(npc, ctx)
        try:
            if getattr(self, "_ajar", None):
                self._shut(npc, ctx, final=True)
        except Exception:
            errors.report("the Hollow: doors shut behind it (%s)" % self.name, who=getattr(npc, "id", None))
        npc.crouch = False                          # (a stalk's crouch, a sneak: up again)

    # -- doors: shut, and locked again, behind it ------------------------------------------------------------------
    def _doors(self, npc, ctx):
        """The doors its ways opened are shut again behind it - and locked again where they were locked: the hive's
        seal-doors, its gate above all, never left standing open.  A Mover shuts its own as it walks on, but one
        replaced mid-walk (a new way planned, a stretch steered, the walk cut short at the goal) forgets them, and a way
        planned anew keeps them but not which were locked: so the action keeps them here (_ajar, door cell -> locked)
        until they are shut - once it is clear of a door and nobody stands in it, as a Mover does."""
        aj = getattr(self, "_ajar", None)
        if aj is None:
            aj = self._ajar = {}
        mv = self.mover
        cur = ()
        if mv is not None and not isinstance(mv, _Still):
            cur = getattr(mv, "opened", None) or ()
            rl = getattr(mv, "relock", None) or ()
            for d in cur:
                d = tuple(d)
                aj[d] = bool(aj.get(d)) or d in rl
        if aj:
            self._shut(npc, ctx, skip=cur)

    def _shut(self, npc, ctx, skip=(), final=False):
        aj = self._ajar
        for d, locked in list(aj.items()):
            if d in skip:
                continue                            # (its way still goes through it: its mover shuts that one)
            mine = math.hypot(d[0] + 0.5 - npc.pos[0], d[2] + 0.5 - npc.pos[2])
            if not final and mine <= 1.6:
                continue
            if mine <= 1.1 and abs(d[1] - npc.pos[1]) < 2.0:
                r = "occupied"                      # (it stands in the doorway itself)
            else:
                r = shut_door(ctx, d, locked, npc)
            if r != "occupied":
                aj.pop(d, None)
            elif final:
                aj.pop(d, None)                     # (someone in the doorway as it is done: the hive shuts it later)
                left = ajar_left(getattr(self, "H", None))
                if left is not None:
                    left[d] = bool(left.get(d)) or locked

    # -- standing, facing ------------------------------------------------------------------------------------------
    def stand(self, npc):
        npc.vel[0] = npc.vel[2] = 0.0
        if npc.anim in ("walk", "run", "sneak"):
            npc.anim = "idle"

    def face(self, npc, pos):
        dx, dz = pos[0] - npc.pos[0], pos[2] - npc.pos[2]
        if abs(dx) + abs(dz) > 1e-3:
            npc.yaw = math.atan2(-dx, -dz)

    def glance(self, npc, dt, k=0.35):
        if random.random() < dt * k:
            npc.look = ("yaw", npc.yaw + random.uniform(-1.3, 1.3))

    def walk(self, npc, ctx, dt, run=False, speed=None):
        r = self.move(npc, ctx, dt)
        if self.mover is not None and not isinstance(self.mover, _Still):
            if speed:
                self.mover.speed = speed
            npc.anim = "run" if run else ("sneak" if npc.crouch else "walk")
        elif self.search is None:
            npc.anim = "idle"
        return r

    # -- the hive's levels: by way of its ramp (v1), leg by leg over its portal graph (v2) ----------------------------
    def route(self, npc, ctx, goal, near=0.0, run=False, max_nodes=5000):
        """go() - in a v2 hive (gen 2) leg by leg over the plan's portal graph (route.py: each leg a small search with its
        own budget) whenever either end is below the surface; in a v1 hive by way of its ramp when the goal is on its
        other level (a search straight at a goal under the floor would wander all the level above it first).  No route
        (no plan meta yet, no way): go() with the caller's budget, as before."""
        self.via = []
        self.leg_cur = None
        hive = getattr(self, "hive", None)
        if goal is not None and hive is not None and int(hive.get("gen", 1) or 1) >= 2:
            legs = None
            try:
                legs = ROUTE.plan_route(getattr(self, "H", None), hive, npc.pos, goal, who=ROUTE.KEEPER, near=near,
                                        first_nodes=max_nodes)
            except Exception:
                errors.report("the Hollow: planning a route", who=getattr(npc, "id", None))
            if legs:
                self.via_run, self.via_nodes = run, max_nodes
                # (a walk's own time: an action's limit for getting there stretches to it - a v2 hive's walks are long;
                # planned again toward the same place, the time it was given stands)
                rg = getattr(self, "route_goal", None)
                if rg is None or math.dist(rg, goal[:3]) > 4.0:
                    self.route_goal = tuple(float(v) for v in goal[:3])
                    self.route_by = self.t + route_eta(npc, legs, run)
                return self._leg_go(npc, ctx, list(legs))
            return self.go(npc, ctx, goal, near=near, run=run, max_nodes=max_nodes)
        legs = self._ramp_legs(npc, goal) if goal is not None else None
        if legs:
            self.via = legs[1:] + [(tuple(int(math.floor(v)) for v in goal), near)]
            self.via_run, self.via_nodes = run, max_nodes
            return self.go(npc, ctx, legs[0][0], near=legs[0][1], run=run, max_nodes=max_nodes)
        return self.go(npc, ctx, goal, near=near, run=run, max_nodes=max_nodes)

    def go(self, npc, ctx, goal, near=0.0, run=False, max_nodes=5000):
        leg = getattr(self, "leg_cur", None)
        if leg is not None and (goal is None or tuple(int(math.floor(v)) for v in goal[:3]) != leg.cell):
            self.leg_cur = None                     # (a walk of its own: the v2 route it was on is given up)
            self.via = []
        return A.Action.go(self, npc, ctx, goal, near=near, run=run, max_nodes=max_nodes)

    def over(self, limit):
        """Past the action's own time limit for a walk (seconds since it began): `limit`, or - on a v2 route - the time
        the route itself takes this walker, whichever is later (never more than six times the limit)."""
        return self.t > min(max(limit, getattr(self, "route_by", 0.0)), limit * 6.0)

    def _leg_go(self, npc, ctx, legs):
        """On to the next of a v2 route's legs (the rest kept in via); False when its search fails at once."""
        while legs:
            leg = legs.pop(0)
            self.leg_cur = leg
            self.via = legs
            if leg.kind == "capsule":
                continue                            # (a Throatway trip: the hive's people walk instead until ECONOMY rides)
            if self.go(npc, ctx, leg.cell, near=leg.near, run=getattr(self, "via_run", False), max_nodes=leg.max_nodes):
                return True
            ROUTE.note_leg(self.H, self.hive, leg.pair, False)
            self.via = []
            self.leg_cur = None
            return False
        return True

    def _ramp_legs(self, npc, goal):
        """The ramp's ends to pass, when the goal is on the hive's other level (its deck below, its courtyard - or anywhere
        outside it - above).  (v1 hives.)"""
        H, hive = getattr(self, "H", None), getattr(self, "hive", None)
        if hive is None:
            return None
        a = hive.get("a") or {}
        top, bot = a.get("ramp_top"), a.get("ramp_bottom")
        if not top or not bot:
            return None
        deep = hive["y"] - 4

        def level(p):
            return "deep" if p[1] < deep and H.inside(hive, p, pad=2.0) else "top"
        here, there = level(npc.pos), level(goal)
        if here == there:
            return None
        if here == "top":
            seq = ([] if npc.pos[1] < top[1] - 2.0 else [top]) + [bot]       # down (on the ramp already: on down it)
        else:
            seq = ([] if npc.pos[1] > bot[1] + 2.0 else [bot]) + [top]
        return [(tuple(int(v) for v in c), 1.2) for c in seq]

    def move(self, npc, ctx, dt):
        r = A.Action.move(self, npc, ctx, dt)
        leg = getattr(self, "leg_cur", None)
        if leg is not None:
            # a v2 route: the next leg in the same tick (no stop between them); a failed leg counted against its segments
            if r == "stuck":
                ROUTE.note_leg(self.H, self.hive, leg.pair, False)
                self.via = []
                self.leg_cur = None
                return r
            if r != "arrived":
                return r
            ROUTE.note_leg(self.H, self.hive, leg.pair, True)
            if not self.via:
                self.leg_cur = None
                return r
            if not self._leg_go(npc, ctx, list(self.via)):
                return "stuck"
            return "moving"
        if r == "arrived" and getattr(self, "via", None):
            c, near = self.via.pop(0)
            if not self.go(npc, ctx, c, near=near, run=getattr(self, "via_run", False), max_nodes=getattr(self, "via_nodes", 5000)):
                self.via = []
                return "stuck"
            return "moving"
        return r

    # -- far travel: a path where it can be found, else straight across the land ------------------------------------
    def far_go(self, npc, ctx, goal, near=1.5, run=False):
        c = feet(goal) if not isinstance(goal[0], int) else (goal[0], goal[1], goal[2])
        self.fgoal = [c[0] + 0.5, float(c[1]), c[2] + 0.5]                 # (the cell's centre)
        self.fnear = near
        self.frun = run
        self.steer_t = 0.0
        self.sprog = (hd(npc.pos, self.fgoal), 0.0)
        if hd(npc.pos, self.fgoal) <= near:
            return True
        ok = self.route(npc, ctx, feet(self.fgoal), near=near, run=run, max_nodes=4000)
        if not ok:
            self._steer_mode()
        return True

    def _steer_mode(self, secs=6.0):
        self.steer_t = secs
        self.search = None
        self.mover = _Still()

    def far_step(self, npc, ctx, dt, speed=None):
        """'moving', 'arrived' or 'stuck' toward the goal of far_go."""
        g = self.fgoal
        if g is None:
            return "stuck"
        if hd(npc.pos, g) <= self.fnear + 0.25 and abs(npc.pos[1] - g[1]) < 3.0:
            if isinstance(self.mover, _Still):
                self.mover = None
            self.stand(npc)
            return "arrived"
        sp = speed or npc.walk_speed() * (2.0 if self.frun else 1.0)
        if self.steer_t > 0:
            self.steer_t -= dt
            r = self.steer(npc, ctx, dt, g, sp)
            if r == "arrived":
                self.mover = None
                return "arrived"
            if self.steer_t <= 0 or r == "stuck":
                self.mover = None
                if not self.route(npc, ctx, feet(g), near=self.fnear, run=self.frun, max_nodes=4000):
                    self._steer_mode(8.0)
                    if r == "stuck":
                        return "stuck"
            return "moving"
        r = self.walk(npc, ctx, dt, run=self.frun, speed=sp)
        if r == "stuck":
            self._steer_mode()
            return "moving"
        if r == "arrived":
            if hd(npc.pos, g) > self.fnear + 1.5:
                if not self.route(npc, ctx, feet(g), near=self.fnear, run=self.frun, max_nodes=4000):
                    self._steer_mode()
                return "moving"
            return "arrived"
        return r

    def steer(self, npc, ctx, dt, goal, speed):
        """Straight at the goal over open ground (no path known: the land past what is planned), hopping up a block."""
        dx, dz = goal[0] - npc.pos[0], goal[2] - npc.pos[2]
        d = math.hypot(dx, dz)
        if d < 0.4:
            self.stand(npc)
            return "arrived"
        npc.vel[0] = dx / d * speed
        npc.vel[2] = dz / d * speed
        npc.yaw = math.atan2(-dx, -dz)
        p, v, og, hit = nav.move_entity(ctx.world, npc.pos, npc.vel, dt)
        if hit and og:
            v[1] = nav.HOP_V
        npc.pos, npc.vel, npc.on_ground = p, v, og
        npc.anim = "run" if speed > npc.walk_speed() * 1.3 else "walk"
        best, t = self.sprog
        if d < best - 0.4:
            self.sprog = (d, 0.0)
        else:
            self.sprog = (best, t + dt)
            if t + dt > 4.0:
                self.sprog = (d, 0.0)
                return "stuck"
        return "moving"


def route_eta(npc, legs, run=False):
    """How long a v2 route's walk takes this walker (s): its legs' lengths, a fifth over for the turns, at its pace, and a
    margin."""
    d, prev = 0.0, npc.pos
    for leg in legs:
        d += math.dist(prev, leg.cell) * 1.2
        prev = leg.cell
    try:
        sp = float(npc.walk_speed()) * (2.0 if run else 1.0)
    except Exception:
        sp = 1.35
    return d / max(0.4, sp) + 15.0


# ---------------------------------------------------------------------- standing at a post
@A.register
class HollowPost(HollowAction):
    """Stand at a place and watch: the Cantor at its dais (speaking for the hive when someone is near), a Pilot by the
    pad, a Sentinel at the pens or the gate, a Keeper among its stock, a Wright before a machine, a Mask waiting at the
    skin vat, anyone at its niche - looking about."""
    name = "hollow_post"
    label = "standing watch"
    mask_label = "waiting about"
    group = "work"

    def begin(self, npc, ctx):
        spot = self.kw.get("spot")
        if not spot:
            return False
        self.spot = [int(math.floor(spot[0])), int(math.floor(spot[1])), int(math.floor(spot[2]))]
        self.dur = float(self.kw.get("dur") or random.uniform(12.0, 30.0))
        self.why = self.kw.get("post", "post")
        self.stay = 0.0
        self.word_t = 0.0
        self.phase = "go"
        near = float(self.kw.get("near", 1.0))
        if hd(npc.pos, centre(self.spot)) <= near + 0.3 and abs(npc.pos[1] - self.spot[1]) < 2.5:
            self.phase = "stay"
            return True
        return self.route(npc, ctx, self.spot, near=near, max_nodes=4000)

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.phase == "go":
            r = self.walk(npc, ctx, dt)
            if r == "arrived":
                self.phase = "stay"
                f = self.kw.get("face")
                if f:
                    self.face(npc, f)
            elif r == "stuck" or self.over(90.0):
                return "fail"
            return "run"
        self.stay += dt
        self.stand(npc)
        self.glance(npc, dt)
        if self.why == "dais":
            self._dais(npc, ctx, dt)
        elif self.why == "vat":
            self._vat(npc, ctx)
        return "done" if self.stay >= self.dur else "run"

    def stop(self, npc, ctx):
        self._glyphs(False)
        super().stop(npc, ctx)

    def _glyphs(self, on):
        """The dais's ring of glyphs, lit while the Cantor speaks (dev_fixtures speak(H, hive, dev, on))."""
        dev = getattr(self, "glyph_dev", None)
        if on == bool(dev) or getattr(self, "H", None) is None:
            return
        fn = kind_ext("nexus", "speak") or ext("dev_fixtures", "speak")
        if not on:
            self.glyph_dev = None
            if fn is not None:
                call(fn, self.H, self.hive, dev, False, what="the Hollow: the dais")
            return
        devs = of_kind(self.H, self.hive, "nexus")
        if fn is not None and devs:
            ok, _ = call(fn, self.H, self.hive, devs[0], True, what="the Hollow: the dais")
            if ok:
                self.glyph_dev = devs[0]

    def _dais(self, npc, ctx, dt):
        """The Cantor speaks for the hive when someone stands before it (the player, an intruder)."""
        self.word_t -= dt
        if self.word_t > 0:
            if self.word_t < 12.0:
                self._glyphs(False)                 # (its words done: the glyphs dim)
            return
        if player_hidden(ctx.s):
            return                                  # (creative mode: nobody stands before it)
        p = ctx.s.player
        e = (npc.d.get("lkp") or {}).get(p.id)
        if e and e[2] and ctx.now() - e[1] < 2.0 and hd(p.pos, npc.pos) < 14.0:
            self.word_t = random.uniform(18.0, 30.0)
            npc.look = ("ent", p.id)
            if speak(ctx, npc, "choir_cantor"):
                self._glyphs(True)

    def _vat(self, npc, ctx):
        """A worn Mask waiting at the skin vat.  Where the vat grows faces itself (skin_start) a Wright starts one - with
        no Wright of the hive about, the Mask starts it itself - and it need not wait while it grows (a game day); where
        the vat is only a fixture, the face is grown while it waits."""
        h = hv(npc)
        if h.get("form") == "mask" and float((h.get("mask") or {}).get("integrity", 1.0)) >= 0.5:
            self.stay = self.dur
            return
        fn = skin_start()
        if fn is not None:
            if vat_for(self.H, self.hive, npc.id) is not None:
                self.stay = self.dur                # (its face is growing)
                return
            vat = vat_for(self.H, self.hive)
            if self.stay > 20.0 and vat is not None and int(self.hive.get("faces", 0) or 0) > 0 and \
                    not any(u in ctx.active for u in self.H.units_of(self.hive, "wright")):
                call(fn, self.H, self.hive, vat, npc.id, what="the Hollow: the skin vat")
                self.stay = self.dur
            return
        if self.stay > 75.0:
            remask(self.H, ctx, npc, self.hive)
            self.stay = self.dur


@A.register
class HollowStill(HollowAction):
    """The rhythm stopped (the Inmost Heart cut out of its hive: cantor.heart_stop): every one of the hive stands where it
    was, whatever it was at, for as long as that takes - a cord in its hand stays in its hand."""
    name = "hollow_still"
    label = "standing quite still"
    mask_label = "standing quite still"
    group = "safety"
    interruptible = False

    def begin(self, npc, ctx):
        self.until = float(self.kw.get("until") or 0.0)
        return self.until > ctx.now()

    def step(self, npc, ctx, dt):
        self.t += dt
        self.stand(npc)
        npc.anim = "idle"
        return "run" if ctx.now() < self.until and self.t < 10.0 else "done"


@A.register
class HollowSettle(HollowAction):
    """A crown slipped - a scream went through the nerves, and a woman under it stopped - and a Keeper comes to her: he
    stands at arm's length before her machine, or before her, looks her and the crown over and hums the spines down.  It
    is the crown he eases (what its pulses had tightened, let back), never her he touches; the noise in her head goes
    down, and she is let be."""
    name = "hollow_settle"
    label = "settling a thrall"
    mask_label = "talking with someone"
    group = "work"

    def begin(self, npc, ctx):
        self.tid = self.kw.get("target")
        her = ctx.active.get(self.tid)
        if her is None or not her.alive or not self._hers(her):
            return False
        if claimed(self.H, "settle:" + her.id, npc.id, ctx.now(), ttl=60.0):
            return False
        claim(self.H, "settle:" + her.id, npc.id, ctx.now())
        self.repath = 0.0
        self.work = 0.0
        self.said = False
        return self._to_her(npc, ctx, her)

    def _hers(self, her):
        return (her.d.get("crown") or {}).get("hive") == self.hive["id"]

    def _at(self, her):
        """(where he stands, what is worked at, the kind of her machine)."""
        ah = her.d.get("ahold")
        h2, dev = self.H.devices.get(ah.get("dev")) if ah else (None, None)
        if dev is not None and dev.get("stand"):
            return dev["stand"], dev["a"], dev["kind"]
        return feet(her.pos), feet(her.pos), None

    def _to_her(self, npc, ctx, her):
        return self.route(npc, ctx, self._at(her)[0], near=1.6, max_nodes=4000)

    def stop(self, npc, ctx):
        if getattr(self, "H", None) is not None and getattr(self, "tid", None):
            unclaim(self.H, "settle:" + self.tid, npc.id)
            CH().tend(npc, None, None, None)
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        self.t += dt
        her = ctx.active.get(self.tid)
        if her is None or not her.alive or not self._hers(her) or her.d.get("tether"):
            return "done"
        cell, at, kind = self._at(her)
        claim(self.H, "settle:" + her.id, npc.id, ctx.now())
        if self.phase == "go":
            r = self.walk(npc, ctx, dt)
            if r == "stuck" or self.over(90.0):
                CH().leave_alone(npc, "settle:" + her.id, ctx.now())
                return "fail"
            if way(self.hive, npc.pos, centre(cell)) > 2.2:
                self.repath -= dt
                if r == "arrived" and self.repath <= 0:      # (she walks under it: after her)
                    self.repath = 1.0
                    self._to_her(npc, ctx, her)
                return "run"
            self.phase = "work"
            self.mover = None
        self.stand(npc)
        self.face(npc, her.pos)
        npc.look = ("ent", her.id)
        npc.anim = "work"
        CH().tend(npc, kind, "round", at)
        self.work += dt
        if not self.said:
            self.said = True
            speak(ctx, npc, "choir_soothe")
        if self.work < SETTLE_S:
            return "run"
        self._ease(ctx, her)
        return "done"

    def _ease(self, ctx, her):
        now = ctx.now()
        cr = her.d["crown"]
        try:
            from . import holds as HOLDS
            cr["g0"] = round(max(HOLDS.GRIP0, float(cr.get("g0") or HOLDS.GRIP0) - 0.04), 3)    # (two pulses' tightening)
            CH().table(self.H, self.hive, "slipped").pop(her.id, None)
            em = her.mind.emotions
            em["fear"] = clamp(float(em.get("fear", 0.0) or 0.0) - 0.15)
            if not her.body.unconscious:
                her.mind.think(now, random.choice(SETTLED))
        except Exception:
            errors.report("the Hollow: a crown eased", who=her.id)


@A.register
class HollowSeat(HollowAction):
    """A Mask at its glass (the Mimic Glass, dev["mask_seat"]: the seat behind it): it sits facing the woman held on the
    other side and learns her - how she turns her head, what her mouth does before she speaks - for as long as she is
    there.  It only looks."""
    name = "hollow_seat"
    label = "studying a face"
    mask_label = "sitting quietly"
    group = "work"

    def begin(self, npc, ctx):
        h2, self.dev = self.H.devices.get(self.kw.get("dev"))
        if self.dev is None or h2 is not self.hive or seat_of(self.dev) is None:
            return False
        self.spot = seat_of(self.dev)
        self.key = "seat:" + self.dev["id"]
        if claimed(self.H, self.key, npc.id, ctx.now(), ttl=60.0):
            return False
        claim(self.H, self.key, npc.id, ctx.now())
        self.claim_t = ctx.now()
        return self.route(npc, ctx, self.spot, near=0.5, max_nodes=4000)

    def stop(self, npc, ctx):
        if getattr(self, "key", None) and getattr(self, "H", None) is not None:
            unclaim(self.H, self.key, npc.id)
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        self.t += dt
        if ctx.now() - self.claim_t > 15.0:
            self.claim_t = ctx.now()
            claim(self.H, self.key, npc.id, ctx.now())
        if self.phase == "go":
            r = self.walk(npc, ctx, dt)
            if r == "stuck" or self.over(120.0):
                return "fail"
            if r != "arrived":
                return "run"
            self.phase = "sit"
            self.t = 0.0
        self.stand(npc)
        self.face(npc, centre(self.dev["a"]))
        npc.anim = "sit"
        her = next((x for x in self.dev.get("occ") or () if x), None)
        if her is None or self.dev.get("broken"):
            return "done"                           # (the chair before it stands empty: nothing to learn)
        npc.look = ("ent", her)
        return "run" if self.t < SEAT_S else "done"


def seat_of(dev):
    """The Mask's seat behind a Mimic Glass (a world cell on its record), or None."""
    c = dev.get("mask_seat") if isinstance(dev, dict) else None
    try:
        return [int(c[0]), int(c[1]), int(c[2])] if isinstance(c, (list, tuple)) and len(c) == 3 else None
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------- the Sentinels' rounds
@A.register
class HollowPatrol(HollowAction):
    """Walk the perimeter (the hive's patrol points, in their order round the walls), pausing to look about."""
    name = "hollow_patrol"
    label = "walking the perimeter"
    mask_label = "walking about"
    group = "work"

    def begin(self, npc, ctx):
        a = self.hive.get("a") or {}
        self.pts = [p for p in a.get("patrol") or () if p]
        if a.get("patrols") and int(self.hive.get("gen", 1) or 1) >= 2:
            # (v2) the round of its own deck - where its home is: the surface's, deck 1's halls, the ring of deck 2 or 3;
            # one that went down to an alarm walks back up to it
            dk = ROUTE.deck_of(self.hive, home_cell(self.hive, npc))
            pts = a["patrols"][dk] if 0 <= dk < len(a["patrols"]) else None
            if pts:
                self.pts = [p for p in pts if p]
        if not self.pts:
            return False
        self.i = min(range(len(self.pts)), key=lambda k: hd(npc.pos, centre(self.pts[k])))
        self.dir = random.choice((1, -1))
        self.legs = random.randint(3, 6)
        self.pause = 0.0
        return self._next(npc, ctx)

    def _next(self, npc, ctx):
        for _ in range(3):
            self.i = (self.i + self.dir) % len(self.pts)
            if self.route(npc, ctx, self.pts[self.i], near=1.5, max_nodes=4000):
                self.legs -= 1
                return True
        return False

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.pause > 0:
            self.pause -= dt
            self.stand(npc)
            self.glance(npc, dt, 0.8)
            if self.pause <= 0 and (self.legs <= 0 or not self._next(npc, ctx)):
                return "done"
            return "run"
        r = self.walk(npc, ctx, dt)
        if r in ("arrived", "stuck"):
            self.pause = random.uniform(2.0, 5.0)
            npc.look = None
        return "done" if self.t > 240.0 else "run"


# ---------------------------------------------------------------------- the alarm
def screech(H, ctx, n, hive, by=None, at=None):
    """The alarm: a screech every one of the hive hears (and every person near: noise "screech"), the hive's alarm up,
    its people in the world turned toward it (alien_mind.on_alarm)."""
    pos = list(n.pos)
    try:
        ctx.hear_noise(pos, 1.0, "screech", n.id)
    except Exception:
        pass
    fx(ctx, "hollow_screech", id=n.id, pos=rpos(pos))
    speak(ctx, n, "choir_screech")
    hive["screech_t"] = round(ctx.now(), 1)
    rt_of(n)["screech_t"] = ctx.now()
    from . import alarm as AL
    AL.raise_alarm(H, hive, "screech", 0.3, by, pos=list(at) if at else pos)     # (the one alarm door)


@A.register
class HollowScreech(HollowAction):
    """Rear up and screech the alarm (an intruder in the walls, a captive loose, the Cantor's call)."""
    name = "hollow_screech"
    label = "screeching the alarm"
    mask_label = "shouting"
    group = "safety"
    interruptible = False

    def begin(self, npc, ctx):
        by = self.kw.get("by")
        if by is not None and by == ctx.s.player.id and player_hidden(ctx.s):
            return False                            # (creative mode: no alarm about someone it cannot perceive)
        at = self.kw.get("at")
        tp = ctx.entity_pos(by) if by else None
        if tp is not None:
            self.face(npc, tp)
        screech(self.H, ctx, npc, self.hive, by, at or (list(tp) if tp else None))
        npc.anim = "fight_stance"
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        self.stand(npc)
        npc.anim = "fight_stance"
        return "done" if self.t > 1.6 else "run"


# ---------------------------------------------------------------------- fighting
@A.register
class HollowFight(A.Fight):
    """Fight back, or fight an intruder off: the ordinary fight with the lash (or claws) - but it never goes on beating
    someone senseless (an intruder down is an intruder done with; a woman down is stock)."""
    name = "hollow_fight"
    label = "attacking"
    mask_label = "fighting"
    group = "safety"
    interruptible = False

    def start(self, npc, ctx):
        self.label = self.mask_label if masked(npc) else type(self).label
        o = ctx.active.get(self.kw.get("target"))
        if o is not None and spared(o):
            return False                            # never a child, never a woman the hive does not take
        if self.kw.get("target") == ctx.s.player.id and player_hidden(ctx.s):
            return False                            # (creative mode: nobody there to fight)
        if masked(npc):
            return super().start(npc, ctx)          # (a man's fight, a man's shouts)
        self.target = self.kw.get("target")
        self.cool = 0.0
        self.repath = 0.0
        if not self.target or self.target == npc.id:
            return False
        ctx.draw_weapon(npc)
        speak(ctx, npc, "choir_threat")
        return True

    def step(self, npc, ctx, dt):
        if self.target == ctx.s.player.id and player_hidden(ctx.s):
            return "done"                           # (creative mode: the player is gone from its world)
        o = ctx.active.get(self.target)
        if o is not None and (not o.alive or o.body.unconscious):
            return "done"
        return super().step(npc, ctx, dt)

    step = _reported(step, "fail")


# ---------------------------------------------------------------------- stunning and taking
@A.register
class HollowSubdue(HollowAction):
    """Drop a woman senseless and take her: the neural lash (a Reaper, a Sentinel) or a Keeper's sting (a captive loose
    in the halls).  It stops the moment she is down; then she is the hive's (taken, stripped of every item), on the
    tether, slung limp behind it - and anyone who saw it saw a kidnapping."""
    name = "hollow_subdue"
    label = "taking a specimen"
    mask_label = "helping someone"
    group = "work"
    interruptible = False

    def begin(self, npc, ctx):
        self.tid = self.kw.get("target")
        her = ctx.active.get(self.tid)
        if her is None or not self._ok(her, npc.id):
            return False
        if claimed(self.H, self.tid, npc.id, ctx.now()):
            return False
        claim(self.H, self.tid, npc.id, ctx.now())
        self.how = self.kw.get("how", "grab")
        self.lash = bool(self.kw.get("lash", True))
        self.cool = 0.0
        self.repath = 0.0
        if not masked(npc) and self.how not in ("recapture",):
            speak(ctx, npc, "choir_acquire")
        return True

    @staticmethod
    def _ok(her, me):
        if not her.alive or is_hollow(her) or not takeable(her) or tended(her):
            return False
        if her.d.get("ahold") or her.d.get("display") or her.d.get("beam"):
            return False
        h = holder_of(her)
        return h is None or h == me

    def stop(self, npc, ctx):
        if getattr(self, "H", None) is not None and getattr(self, "tid", None):
            unclaim(self.H, self.tid, npc.id)
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        self.t += dt
        her = ctx.active.get(self.tid)
        if her is None or not self._ok(her, npc.id):
            return "fail"
        if her.body.unconscious:
            self.secure(npc, ctx, her)
            return "done"
        tp = ctx.known_pos(npc, self.tid, 10.0)
        if tp is None and self.how == "recapture" and ((her.d.get("med") or {}).get("mark") or (her.d.get("taken") or {}).get("mark")):
            tp = her.pos                            # the hive's mark on her hand: wherever she is in its halls, it knows
        if tp is None and self.kw.get("known"):
            tp = her.pos                            # (sent in by the ship that hung over her roof: it knows where she is)
        if tp is None:
            return "fail"                           # lost her
        d = hd(tp, npc.pos)
        reach = LASH_REACH if self.lash else REACH
        self.cool -= dt
        npc.look = ("ent", self.tid)
        if d > reach * 0.9:
            self.repath -= dt
            if (self.mover is None and self.search is None) or self.repath <= 0:
                self.repath = 0.8
                run = d > 5.0 or her.anim == "run"
                if not self.route(npc, ctx, feet(tp), near=min(reach * 0.75, 1.4), run=run,
                                  max_nodes=4000 if self.kw.get("known") else 1500):   # (into a house from a field)
                    return "fail"
            self.walk(npc, ctx, dt, run=d > 5.0 or her.anim == "run")
            return "fail" if self.over(45.0) else "run"
        self.mover = None
        self.stand(npc)
        self.face(npc, tp)
        npc.anim = "fight_stance"
        if self.cool <= 0:
            down, cool = stun(ctx, npc, her, lash=self.lash)
            self.cool = max(0.6, float(cool or 1.0))
            if down:
                self.secure(npc, ctx, her)
                return "done"
        return "fail" if self.t > 45.0 else "run"

    def secure(self, npc, ctx, her):
        """She is down: the hive's, on the tether, and whoever saw it saw a kidnapping."""
        H = self.H
        if self.how != "recapture":
            if not take(H, ctx, npc, her, self.how):
                return
        tether(H, her, npc.id, sling=True)
        hv(npc)["lead"] = {"id": her.id, "to": self.kw.get("to") or "home", "t": round(ctx.now(), 1)}
        if self.how in ("raid", "intruder", "lure", "grab", "stun") and not H.inside(self.hive, her.pos):
            try:
                ctx.witness(list(her.pos), "kidnapping", npc.id, her.id)
            except Exception:
                errors.report("the Hollow: witnesses", who=npc.id)
        if self.how == "raid":
            mission_state(ctx, self.hive, npc, "back", cargo=her.id)
        think(npc, ctx)


# ---------------------------------------------------------------------- leading a captive on the tether
@A.register
class HollowLead(HollowAction):
    """Lead (or carry, slung limp) a captive on the tether to where she is wanted: a device (put in), a pen (walked in,
    the seal-door locking behind), the Sorting Maw (its intake), a display stand (the gallery), the harrow-ship that sent
    it in after her ("ship:<id>": the ship takes her aboard once she is beside it), or home to the hive (an order for the
    Maw left for a Keeper).  The pace is what her resistance allows: slower when she pulls against it,
    waiting when she is far behind.  With `fetch` it first goes and gets her - out of her device, out of her pen, off
    another's tether, or stung where she stands loose (a Keeper's order)."""
    name = "hollow_lead"
    label = "leading a captive"
    mask_label = "walking with someone"
    group = "work"
    interruptible = False

    def begin(self, npc, ctx):
        self.tid = self.kw.get("target")
        self.to = self.kw.get("to") or "home"
        self.order = self.kw.get("order")
        her = ctx.active.get(self.tid)
        if her is None or not her.alive or not target_ok(her.sex, her.age, her.alive) or \
                not (her.d.get("taken") or takeable(her)):
            return False                            # (one already the hive's is still led, and let go of, as she was)
        self.trail = [list(npc.pos)]
        self.far_t = 0.0
        self.wait_t = 0.0
        self.goal = None
        self.pen = None
        self.dev = None
        self.ctx_, self.npc_ = ctx, npc
        self.v2 = factory(self.hive)
        self.tube = None                            # the Throatway's two stations while she is led to ride between them
        self.on_foot = False
        self.shut = None                            # a pen door to lock behind us once we are both through
        # (doors it opens it shuts and locks again behind it as anyone of the hive does - never on her in the doorway:
        # npcs.door_occupied; the cord opens them again for her as she is pulled through: holds._open_door)
        if holder_of(her) == npc.id:
            self.phase = "lead"
            return self._route(npc, ctx, her)
        if not self.kw.get("fetch"):
            return False
        self.phase = "fetch"
        self.repath = 0.0
        return True

    # -- getting her -----------------------------------------------------------------------------------------------
    def _where(self, her):
        """Where to go to get her: (cell, near)."""
        ah = her.d.get("ahold")
        if ah:
            hive, dev = self.H.devices.get(ah.get("dev"))
            if dev is not None:
                return list(dev.get("stand") or dev["a"]), 1.2
        if stage_of(self.H, her) == "pen":
            pen = self._pen_of(her)
            if pen is not None and pen.get("inside"):
                if pen_walkable(self.ctx_, self.npc_, pen):
                    return list(pen["inside"]), 0.6
                return list(pen.get("outside") or pen["inside"]), 0.9     # (the doorway will not take a body: at the bars)
        return list(feet(her.pos)), 1.3

    def _pen_of(self, her):
        pid = (her.d.get("taken") or {}).get("pen") or ((self.H.s.npcs.index.get(her.id) or {}).get("taken") or {}).get("pen")
        pen = self.H.pen_of(self.hive, pid) if pid else None
        return pen or self.H.pen_at(self.hive, her.pos)

    def _fetch(self, npc, ctx, dt, her):
        H = self.H
        if holder_of(her) == npc.id:
            self.phase = "lead"
            return "run" if self._route(npc, ctx, her) else "fail"
        self.repath -= dt
        self.ctx_, self.npc_ = ctx, npc
        cell, near = self._where(her)
        dh = hd(her.pos, npc.pos)
        close = dh <= 2.2 and abs(her.pos[1] - npc.pos[1]) < 4.5
        if her.d.get("ahold"):
            close = close or (hd(cell, feet(npc.pos)) <= 1.5 and dh <= 3.5)
        elif stage_of(H, her) == "pen":
            close = close or (hd(centre(cell), npc.pos) <= near + 0.4 and dh <= 5.5)
        if not close:
            if (self.mover is None and self.search is None) or self.repath <= 0:
                self.repath = 1.5
                if not self.route(npc, ctx, cell, near=near, max_nodes=4000):
                    return "fail"
            r = self.walk(npc, ctx, dt)
            if r == "stuck":
                return "fail"
            return "fail" if self.over(120.0) else "run"
        self.mover = None
        self.stand(npc)
        self.face(npc, her.pos)
        # she is here: out of what holds her, onto the tether
        if her.d.get("ahold"):
            try:
                H.devices.release(her, "transfer", by=npc.id)
            except Exception:
                errors.report("the Hollow: a captive out of her device", who=her.id)
                return "fail"
            if her.d.get("ahold"):
                return "fail"
        elif stage_of(H, her) == "pen":
            pen = self._pen_of(her)
            if pen is not None and her.id in (pen.get("occ") or []):
                pen["occ"].remove(her.id)
            if pen is not None and H.pen_at(self.hive, npc.pos) is not pen and H.pen_at(self.hive, her.pos) is pen:
                pull_out(pen, her, npc)             # (from outside the bars: the door opened on her, and she is drawn out)
            self.shut = pen                         # (its door locked again once she is out of it)
        else:
            other = holder_of(her)
            if other and other != npc.id:
                untether(H, her, "transfer")      # (from the Reaper that brought her, at the gate: hand to hand, quietly)
            elif not her.body.unconscious and her.anim in ("run",) and her.d.get("taken") and not tended(her):
                stun(ctx, npc, her, lash=False)   # loose and running: a sting, nothing more
        tether(H, her, npc.id, sling=None)
        hv(npc)["lead"] = {"id": her.id, "to": self.to, "t": round(ctx.now(), 1)}
        self.phase = "lead"
        self.trail = [list(npc.pos)]
        if not masked(npc):
            speak(ctx, npc, "choir_soothe" if random.random() < 0.5 else "choir_assign", device=self._noun())
        return "run" if self._route(npc, ctx, her) else "fail"

    def _noun(self):
        to = self.to or ""
        if to == "maw":
            return "maw"
        if to.startswith("pen"):
            return "pen"
        if to.startswith("stand:"):
            return "stand"
        hive, dev = self.H.devices.get(to)
        if dev is not None:
            try:
                from .devices import KINDS
                return KINDS[dev["kind"]].noun.replace("the ", "")
            except Exception:
                return dev["kind"]
        return "hive"

    # -- where to --------------------------------------------------------------------------------------------------
    def _route(self, npc, ctx, her):
        """The goal for the destination (re-chosen when it is no good: full, gone)."""
        H, hive = self.H, self.hive
        to = self.to
        self.pen = None
        self.dev = None
        if to == "home":
            if H.inside(hive, npc.pos):
                self._home(npc, ctx, her)
                return True
            g = (hive.get("a") or {}).get("gate_in") or [hive["x"], hive["y"] + 1, hive["z"]]
            return self.far_go(npc, ctx, g, near=2.0, run=bool(her.body.unconscious)) and True
        if to == "maw":
            devs = of_kind(H, hive, "maw")
            if not devs:
                self.to = "pen"
                return self._route(npc, ctx, her)
            self.dev = devs[0]
            return self.far_go(npc, ctx, self.dev.get("stand") or self.dev["a"], near=1.2)
        if to == "pen" or to.startswith("pen:"):
            pen = H.pen_of(hive, to[4:]) if to.startswith("pen:") else None
            if self.v2:
                pen = pen_for(hive, npc.pos, pen)
                if pen is None:
                    return False
            elif pen is None or len(pen.get("occ") or ()) >= pen_room(pen):
                pens = [p for p in hive.get("pens") or () if len(p.get("occ") or ()) < pen_room(p) and p.get("inside")]
                if not pens:
                    return False
                pen = min(pens, key=lambda p: hd(npc.pos, centre(p["inside"])))
            self.pen = pen
            self.pen_walk = pen_walkable(ctx, npc, pen)
            if self._by_tube(npc, ctx, her, pen["inside"]):
                return True
            if self.pen_walk:
                return self.far_go(npc, ctx, pen["inside"], near=0.6)
            return self.far_go(npc, ctx, pen.get("outside") or pen["inside"], near=0.9)
        if to.startswith("ship:"):
            u = ship_of(H, to[5:])
            if u is None or u.get("state") != "landed":
                self.to = "home"                    # (the ship left without it: home on foot, with her)
                return self._route(npc, ctx, her)
            return self.far_go(npc, ctx, ship_spot(ctx, u), near=2.0, run=True)
        if to.startswith("stand:"):
            try:
                cell = [int(v) for v in to[6:].split(",")]
            except ValueError:
                self.to = "maw"
                return self._route(npc, ctx, her)
            self.cell = cell
            return self.far_go(npc, ctx, cell, near=2.0)
        h2, dev = H.devices.get(to)
        if dev is None or dev.get("broken") or (H.devices.free_slot(dev, her.id if self.v2 else None) is None
                                                and her.id not in (dev.get("occ") or ())):
            dev = station_for(H, hive, her, order_of(hive, her.id))
            if dev is None:
                self.to = "pen"
                return self._route(npc, ctx, her)
            self.to = dev["id"]
        self.dev = dev
        if self._by_tube(npc, ctx, her, dev.get("stand") or dev["a"]):
            return True
        return self.far_go(npc, ctx, dev.get("stand") or dev["a"], near=1.2)

    # -- the Throatway: across the decks in a capsule (chores.ride) -------------------------------------------------
    def _by_tube(self, npc, ctx, her, goal):
        """To another deck, with the tube standing and a place in it on both: she goes by capsule - he leads her to this
        deck's station (_board there).  The vital floor's order as well, once it is 10 s old (audit D1(b)).  The way in
        (the Maw), the way out and the gallery's stands are walked."""
        self.tube = None
        if not self.v2 or self.on_foot or self.to in ("maw", "home") or self.to.startswith(("stand:", "ship:")):
            return False
        o = order_of(self.hive, her.id)
        if urgent(o) and ctx.now() - float(o.get("t0", o.get("t", 0.0)) or 0.0) < TUBE_FLOOR_S:
            return False
        ends = CH().ride(self.H, self.hive, her.id, npc.pos, goal)
        if ends is None:
            return False
        if not self.far_go(npc, ctx, ends[0]["stand"], near=1.2):
            return False
        self.tube = ends
        self.board_t = 0.0
        return True

    def _board(self, npc, ctx, dt, her):
        """At the station with her: the far deck's Keeper promised first (audit F3: no capsule leaves with a captive that
        nobody will open), then she is put in and it goes; the order rides with her.  Nobody free over there for a while,
        no place in it any more, or the tube will not take her: by the stairs."""
        H, hive, C, now = self.H, self.hive, CH(), ctx.now()
        near, far = self.tube
        self.stand(npc)
        npc.look = ("ent", her.id)
        up = C.stations(H, hive)
        if near not in up or far not in up:         # (jammed, broken or out of breath since: the stairs)
            return self._walk_on(npc, ctx, her)
        o = order_of(hive, her.id)
        if o is None:
            o = {"id": her.id, "to": self.to, "why": "moved", "t": round(now, 1), "prio": 1, "fb": [], "after": None,
                 "legs": None, "call": None, "by": npc.id, "bt": round(now, 1)}
            hive.setdefault("orders", []).append(o)
        who = C.reserve_keeper(H, hive, her.id, C.deck_of(hive, far), now, not_by=npc.id)
        if who is None:
            self.board_t += dt
            if self.board_t < TUBE_WAIT_S and not urgent(o):
                return "run"
            return self._walk_on(npc, ctx, her)
        why = H.devices.put(her, near["id"], None, by=npc.id, how=(her.d.get("taken") or {}).get("how", "keeper"))
        if why is not None:
            return self._walk_on(npc, ctx, her)
        o["to"] = self.to
        o["via"] = far["id"]
        o["ride"] = round(now, 1)
        o["legs"] = [{"kind": "capsule", "from": near["id"], "to": far["id"]}]
        send = C._own(near["kind"], "send")
        if send is not None:
            ok, goes = call(send, H, hive, near, int((her.d.get("ahold") or {}).get("slot", 0)), far["id"], npc.id,
                            what="the Hollow: a capsule sent")
            if not (ok and goes):
                H.devices.release(her, "transfer", by=npc.id)
                tether(H, her, npc.id, sling=None)
                return self._walk_on(npc, ctx, her)
        o.pop("by", None)                           # (his part is done: the far deck's Keeper takes it from here)
        o.pop("bt", None)
        self._end(npc)
        return "done"

    def _walk_on(self, npc, ctx, her):
        """No capsule for her after all: on foot, by the stairs."""
        CH().release_keeper(self.hive, her.id)
        o = order_of(self.hive, her.id)
        if o is not None:
            for k in ("via", "ride", "legs"):
                o.pop(k, None)
        self.on_foot = True
        self.tube = None
        return "run" if self._route(npc, ctx, her) else "fail"

    def _home(self, npc, ctx, her):
        """Home with her: the mission done, an order for the Maw left for a Keeper (and waiting for one to come)."""
        self.phase = "wait"
        self.wait_t = 0.0
        self._post_order(npc, ctx, her)
        if mission_of(self.hive, npc) is not None:
            mission_home(self.H, ctx, self.hive, npc)

    def _post_order(self, npc, ctx, her):
        orders = self.hive.setdefault("orders", [])
        if not any(o.get("id") == her.id for o in orders):
            now = round(ctx.now(), 1)
            orders.append({"id": her.id, "to": "maw", "why": "intake", "t": now, "t0": now, "holder": npc.id})

    # -- the walk ----------------------------------------------------------------------------------------------------
    def stop(self, npc, ctx):
        pen = getattr(self, "shut", None)
        super().stop(npc, ctx)
        if pen is not None:
            lock_pen(ctx, pen)

    def _keep_claim(self, npc, ctx):
        pass

    def _heed(self, npc, ctx, her):
        return None

    def _called_away(self, npc, her):
        """Somebody's body is failing and he is the one who must go (chores.floor_watch; audit D1(b)): he lets go of the
        cord he holds - she stands loose in the halls, her order anyone's again - unless hers is such an ask too."""
        who = CH().floor_of(self.H, self.hive, npc.id)
        if who is None or who == self.tid or urgent(order_of(self.hive, self.tid)):
            return False
        o = order_of(self.hive, self.tid)
        if o is not None and o.get("by") == npc.id:
            o.pop("by", None)
        if holder_of(her) == npc.id:
            untether(self.H, her, "holder_gone")
        self._end(npc)
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        self._keep_claim(npc, ctx)
        if self.phase == "exit":
            r = self.walk(npc, ctx, dt)
            if r in ("arrived", "stuck") or self.t > 60.0:
                if self.shut is not None and lock_pen(ctx, self.shut):
                    self.shut = None
                return "done"
            return "run"
        her = ctx.active.get(self.tid)
        if her is None or not her.alive:
            self._end(npc)
            u = ship_of(self.H, self.to[5:]) if self.to.startswith("ship:") else None
            return "done" if u is not None and self.tid in (u.get("cargo") or ()) else "fail"   # (aboard the ship)
        if self.v2:
            if self._called_away(npc, her):
                return "done"
            r = self._heed(npc, ctx, her)
            if r is not None:
                return r
        if self.phase == "fetch":
            return self._fetch(npc, ctx, dt, her)
        if holder_of(her) != npc.id:
            self._end(npc)
            return "done"                           # taken off its hands (a Keeper at the gate), or she is free
        d = hd(her.pos, npc.pos)
        self._trail(npc)
        if self.shut is not None and self.shut is not self.pen:
            dc = self.shut.get("door")
            if dc and hd(centre(dc), npc.pos) > 2.5 and hd(centre(dc), her.pos) > 2.0 \
                    and self.H.pen_at(self.hive, her.pos) is not self.shut and lock_pen(ctx, self.shut):
                self.shut = None                    # both through: the pen she came out of locked again
        L = float((her.d.get("tether") or {}).get("len", L_TETHER))
        sling = bool((her.d.get("tether") or {}).get("sling")) or her.body.unconscious
        self._carry(ctx, her, d, L, sling, dt)
        if self.phase == "wait":
            return self._wait(npc, ctx, dt, her)
        if not sling and d > L + 0.9:
            self.stand(npc)                         # she is far behind: wait for her
            npc.look = ("ent", her.id)
            self.wait_t += dt
            return "fail" if self.t > 600.0 else "run"
        self.wait_t = 0.0
        base = npc.walk_speed()
        if sling:
            k = 1.7 if caste_of(npc) in ("reaper", "sentinel") or not H_inside(self, npc) else 1.1
        else:
            k = drag(self.H, npc, her, d, L)
        r = self.far_step(npc, ctx, dt, speed=base * max(0.35, k))
        if r == "arrived":
            if not sling and d > 2.6:
                self.stand(npc)                     # there, with her still trailing: the cord reeled in
                npc.look = ("ent", her.id)
                self.reel_t = getattr(self, "reel_t", 0.0) + dt
                if self.reel_t > 1.5:
                    self._drag(ctx, her, 1.6)
                    self.reel_t = 0.0
                return "run"
            if self.tube is not None:
                return self._board(npc, ctx, dt, her)
            return self._arrive(npc, ctx, her)
        if r == "stuck" and self.tube is not None:
            return self._walk_on(npc, ctx, her)     # (no way to the station: the stairs, then)
        if r == "stuck" or self.t > 600.0:
            return "fail"
        return "run"

    def _carry(self, ctx, her, d, L, sling, dt):
        """The tether's own pull, for when nothing else moves her body (the holds lead her - her Tethered action - and
        carry her slung; without them, or stuck on a step, she would stay where she is): she is drawn down the path
        it walked, a tether's length behind."""
        mv = math.dist(her.pos, self.her_last) if getattr(self, "her_last", None) else 1.0
        self.her_last = list(her.pos)
        br = ctx.brains.get(her.id)
        led = br is not None and br.current is not None and not sling
        far = d > L * 0.9 or abs(her.pos[1] - (self.trail[-1][1] if self.trail else her.pos[1])) > 3.5
        # (led, she is drawn only once it waits for her - past L + 0.9 - and she has not moved: caught on a device's
        # parts, a step, a jamb, with the cord short of its hard limit, nobody would move again)
        if far and mv < 0.02 and (not led or d > L + 0.9):
            self.still_t = getattr(self, "still_t", 0.0) + dt
            if self.still_t > (0.4 if not led else 1.5):
                self._drag(ctx, her, L)
                self.still_t = 0.0
        else:
            self.still_t = 0.0

    def _trail(self, npc):
        tr = self.trail
        if not tr or math.dist(tr[-1], npc.pos) > 0.6:
            tr.append(list(npc.pos))
            if len(tr) > 40:
                del tr[0]

    def _drag(self, ctx, her, L):
        """Her body put down the holder's own path, about L behind it (only when nothing else carries her: the holds
        normally do)."""
        tr = self.trail
        if len(tr) < 2:
            return
        acc = 0.0
        best = tr[0]
        for k in range(len(tr) - 1, 0, -1):
            acc += math.dist(tr[k], tr[k - 1])
            best = tr[k - 1]
            if acc >= L * 0.7:
                break
        if math.dist(best, her.pos) < 0.3:
            return
        her.pos = [best[0], best[1], best[2]]
        her.vel = [0.0, 0.0, 0.0]
        her.fall_start = None

    def _wait(self, npc, ctx, dt, her):
        """Home with her: a Keeper takes her to the Maw (the order posted); with none coming, it takes her itself."""
        self.stand(npc)
        npc.look = ("ent", her.id)
        self.wait_t += dt
        keepers = [u for u in self.H.units_of(self.hive, "keeper") if u in ctx.active and u != npc.id]
        if self.wait_t > (25.0 if keepers else 2.0):
            for o in self.hive.get("orders") or ():
                if o.get("id") == her.id:
                    o["by"] = npc.id
                    o["bt"] = round(ctx.now(), 1)
            self.to = "maw"
            self.phase = "lead"
            self.order = her.id
            if not self._route(npc, ctx, her):
                return "fail"
        return "run"

    # -- there -------------------------------------------------------------------------------------------------------
    def _arrive(self, npc, ctx, her):
        H, hive = self.H, self.hive
        to = self.to
        if to == "home":
            self._home(npc, ctx, her)
            return "run"
        if to.startswith("ship:"):
            u = ship_of(H, to[5:])
            if u is None or u.get("state") != "landed":
                self.to = "home"
                return "run" if self._route(npc, ctx, her) else "fail"
            self.stand(npc)                         # beside the ship: it takes her aboard itself (ufo.py)
            npc.look = ("ent", her.id)
            if hd(her.pos, u["pos"]) > SHIP_R:
                self._drag(ctx, her, 1.6)
            return "fail" if self.t > 600.0 else "run"
        ok = False
        if to == "maw":
            ok = self._maw(npc, ctx, her)
            if ok == "wait":
                self.stand(npc)                     # (someone else in the Maw: hers is the next turn)
                npc.look = ("ent", her.id)
                return "run"
        elif self.pen is not None:
            ok = self._pen(npc, ctx, her)
            if ok:
                self.phase = "exit"
                self.shut = self.pen
                out = self.pen.get("outside")
                if not out or not self.route(npc, ctx, out, near=0.6, max_nodes=800):
                    self.mover = None
                self._done(npc, ctx, her)
                return "run"
        elif to.startswith("stand:"):
            ok = self._stand(npc, ctx, her)
        elif self.dev is not None:
            o = order_of(hive, her.id) if self.v2 else None
            end = o.get("end_t") if o is not None and o.get("to") == self.dev["id"] else None
            why = H.devices.put(her, self.dev["id"], None, by=npc.id, how=(her.d.get("taken") or {}).get("how", "keeper"),
                                end_t=end)
            ok = why is None
            if not ok:
                dev = station_for(H, hive, her, o)
                if dev is not None and dev["id"] != self.dev["id"]:
                    self.to = dev["id"]
                    return "run" if self._route(npc, ctx, her) else "fail"
                self.to = "pen"
                return "run" if self._route(npc, ctx, her) else "fail"
        if ok:
            if not masked(npc):
                speak(ctx, npc, "choir_store" if (self.dev or {}).get("kind") in stores(hive) else "choir_assign",
                      device=self._noun())
            self._done(npc, ctx, her)
            return "done"
        if self.to != to:
            return "run" if self._route(npc, ctx, her) else "fail"
        return "fail"

    def _maw(self, npc, ctx, her):
        """Through the Sorting Maw (dev_maw's intake: it marks her and sends her to her first station); without it, the
        mark and the first station (a free slot where the doctrine wants stock), else a pen."""
        H, hive = self.H, self.hive
        fn = ext("dev_maw", "intake") or kind_ext("maw", "intake")
        if fn is not None and self.dev is not None:
            if ctx.now() < getattr(self, "maw_t", 0.0):
                return "wait"
            ok, res = call(fn, H, hive, self.dev, her, npc.id, what="the Hollow: the Maw's intake")
            if ok and (res is None or res is True or (isinstance(res, dict))):
                return True
            if ok and res == "busy" and self.t < 400.0:
                self.maw_t = ctx.now() + 2.0
                return "wait"
        tk = her.d.get("taken")
        if isinstance(tk, dict):
            tk["mark"] = True
        her.d.setdefault("med", {})["mark"] = True
        fx(ctx, "hollow_mark", id=her.id)
        dev = station_for(H, hive, her)
        if dev is not None and H.devices.put(her, dev["id"], None, by=npc.id, how=(tk or {}).get("how", "raid")) is None:
            return True
        self.to = "pen"
        return False

    def _pen(self, npc, ctx, her):
        """Walked in (or, where the doorway will not take a body, put through it from the bars), off the tether, pushed
        to the back of it - the Keeper goes out and the seal-door locks."""
        pen = self.pen
        untether(self.H, her, "pen")
        pen_in(self.H, self.hive, pen, her)
        push_in(pen, her)
        return True

    def _stand(self, npc, ctx, her):
        """Set on the stand (gallery.place -> (her, None), or (None, why) when the stand refuses - she is back on the cord
        then): else on to her first station, or a pen."""
        fn = ext("gallery", "place")
        if fn is not None:
            ok, res = call(fn, self.H, self.hive, her, list(self.cell), npc.id, what="the Hollow: the gallery")
            if ok and isinstance(res, (tuple, list)) and res and res[0] is not None:
                return True
        dev = station_for(self.H, self.hive, her)
        if dev is not None:
            self.to = dev["id"]
        else:
            self.to = "pen"
        return False

    def _done(self, npc, ctx, her):
        orders = self.hive.get("orders") or []
        for o in list(orders):
            if o.get("id") == her.id:
                orders.remove(o)
        self._end(npc)
        if near_vault(self.hive, npc.pos):
            deposit(self.H, npc, self.hive)

    def _end(self, npc):
        lead = hv(npc).get("lead")
        if isinstance(lead, dict) and lead.get("id") == self.tid:
            hv(npc).pop("lead", None)


def stores(hive):
    """The kinds that keep a woman in store in this hive (kindspec.store_kinds: the Transport Rack's berth, the Shelf Ward)."""
    try:
        from . import kindspec as KS
        return KS.store_kinds(2 if factory(hive) else 1)
    except Exception:
        return ("berth",)


def drag(H, npc, her, d, L):
    """The holder's pace with her walking on the cord: holds.drag_of (how hard she holds it back, from the cord's own
    tension: 1.0 slack .. 0.45 fighting it at the end); without the holds, her resistance and how far behind she is."""
    try:
        from . import holds as HOLDS
        fn = getattr(HOLDS, "drag_of", None)
    except ImportError:
        fn = None
    if fn is not None:
        ok, k = call(fn, H, npc.id, what="the Hollow: the cord's drag")
        if ok and isinstance(k, (int, float)):
            return float(k)
    k = 1.0 - 0.55 * clamp(float(getattr(her, "leash_res", 0.3) or 0.0))
    return k * 0.6 if d > L - 0.4 else k


def H_inside(act, npc):
    try:
        return act.H.inside(act.hive, npc.pos)
    except Exception:
        return False


@A.register
class HollowOrder(HollowLead):
    """A Keeper carries out one of the Cantor's orders (hive["orders"]): goes to the captive, gets her out of whatever
    holds her, and leads her on the tether to where the order says."""
    name = "hollow_order"
    label = "moving stock"
    mask_label = "seeing to something"

    def begin(self, npc, ctx):
        oid = self.kw.get("target")
        orders = (self.hive.get("orders") or []) if self.hive else []
        o = next((x for x in orders if x.get("id") == oid), None)
        if o is None:
            return False
        if o.get("by") and o.get("by") != npc.id and o.get("by") in ctx.active and ctx.now() - float(o.get("bt", 0)) < 90.0:
            return False
        if factory(self.hive):
            self.kw["to"] = o.get("to")             # (what it says now, not when the thought of it came)
            o.setdefault("t0", o.get("t"))
            her = ctx.active.get(oid)
            if her is not None and CH().called_of(her) and not urgent(o):
                return False                        # (she walks there by herself: the Carillon has her)
        self.kw.setdefault("to", o.get("to"))
        self.kw["fetch"] = True
        self.asked = self.kw["to"]
        if not super().begin(npc, ctx):
            return False
        o["by"] = npc.id
        o["bt"] = round(ctx.now(), 1)
        return True

    def _keep_claim(self, npc, ctx):
        """Its claim on the order kept fresh while it works on it: a fetch and a lead across a v2 hive outlast the 90 s
        a claim holds - never a second Keeper sent after her meanwhile."""
        now = ctx.now()
        if now - getattr(self, "claim_t", -1e9) < 10.0:
            return
        self.claim_t = now
        for o in self.hive.get("orders") or ():
            if o.get("id") == getattr(self, "tid", None) and o.get("by") == npc.id:
                o["bt"] = round(now, 1)

    def _heed(self, npc, ctx, her):
        """The hive has thought again while he is on his way with her (cantor.order: a graver need replaces an order): the
        new order is his, and they turn for the place it names.  None: nothing changed."""
        now = ctx.now()
        if now - getattr(self, "heed_t", -1e9) < 1.0:
            return None
        self.heed_t = now
        o = order_of(self.hive, self.tid)
        if o is None or o.get("by") == npc.id:
            return None
        by = o.get("by")
        if by and by in ctx.active and now - float(o.get("bt", 0) or 0.0) < 90.0:
            return None
        o["by"] = npc.id
        o["bt"] = round(now, 1)
        o.setdefault("t0", o.get("t"))
        if o.get("to") == self.asked:
            return None
        self.asked = self.to = o.get("to")
        self.order = self.tid
        hv(npc)["lead"] = {"id": self.tid, "to": self.to, "t": round(now, 1)}
        if self.phase != "lead":
            return None                             # (she is not on his cord yet: there when she is)
        self.on_foot = False
        return "run" if self._route(npc, ctx, her) else "fail"

    def stop(self, npc, ctx):
        if getattr(self, "hive", None) is not None and getattr(self, "phase", None) == "fetch":
            for o in self.hive.get("orders") or ():
                if o.get("id") == getattr(self, "tid", None) and o.get("by") == npc.id:
                    o.pop("by", None)               # (not done: free for another Keeper)
        super().stop(npc, ctx)


# ---------------------------------------------------------------------- the Calling Carillon (economy_minds.md 6.4)
def call_answer(her, pattern):
    """How strongly a call draws her, 0..1.  Nothing under hush 0.35 - no pull on a mind that is her own - and nothing for
    a pattern she was not taught (calls under 0.3); else what it has worn into her, lifted by the haze, held back by her
    will and her fear.  Above 0.3 she gets up and goes."""
    med = her.d.get("med") or {}
    try:
        hush = float(med.get("hush") or 0.0)
        c = med.get("calls")
        k = float((c.get(pattern) if isinstance(c, dict) else c) or 0.0)
        if hush < CALL_HUSH or k < CALL_KNOWS:
            return 0.0
        ah = her.d.get("ahold") or {}
        will = float(ah.get("resist") or 0.0)
        fear = float((getattr(getattr(her, "mind", None), "emotions", None) or {}).get("fear", 0.0) or 0.0)
    except (TypeError, ValueError):
        return 0.0
    return clamp(1.2 * k * (hush - 0.2) - 0.4 * will - 0.3 * fear)


def call_for(hive, dev, o, her):
    """The pattern the Carillon plays for this order: the one its kind has for the place she is to go to (its
    pattern_of(hive, order) -> its name), else the one the order names if she knows it, else the one worn deepest into
    her.  (An order's own `call` says that she may be called, not with what.)"""
    fn = CH()._own(dev.get("kind"), "pattern_of")
    if fn is not None:
        ok, p = call(fn, hive, o, what="the Hollow: a call's pattern")
        if ok and isinstance(p, str) and p:
            return p
    c = (her.d.get("med") or {}).get("calls")
    c = c if isinstance(c, dict) else {}
    if o.get("call") in c or not c:
        return o.get("call")
    return max(sorted(c), key=lambda k: float(c[k] or 0.0))


def callers(H, hive):
    """The hive's Carillons that look able to sound: standing, their striker free, sap for the grilles.  (That its drum
    was scrambled no Keeper sees: it plays, nobody gets up, and they are led by hand.)"""
    if not factory(hive):
        return []
    from . import alloc as AL
    C = CH()
    line_ = (hive.get("eco") or {}).get("line") or {}
    if hive.get("eco") and float(line_.get("sap", 1.0) or 0.0) < AL.CALL_SAP:
        return []
    return [d for k in C.role_kinds("call") for d in C.of_kind(H, hive, k)
            if C.usable(d) and d.get("stand")]


def may_call(H, ctx, hive, dev):
    """The orders this Carillon may call for now: [(order, her)] - she is held within hearing (its deck), awake, and no
    Keeper is on his way to her already.  Never the vital floor's: a failing body is carried."""
    C, now = CH(), ctx.now()
    deck = C.deck_of(hive, dev)
    out = []
    for o in hive.get("orders") or ():
        if not isinstance(o, dict) or not o.get("call") or urgent(o):
            continue
        by = o.get("by")
        if by and by in ctx.active and now - float(o.get("bt", 0) or 0.0) < 90.0:
            continue
        her = ctx.active.get(o.get("id"))
        if her is None or not her.alive or not her.d.get("ahold") or C.called_of(her) or her.body.unconscious \
                or C.deck_at(hive, her.pos) != deck:
            continue
        out.append((o, her))
    return out


def _call_think(H, her, key, now):
    """A thought under the bells: a kind's own words for it when they are written (klines), else these."""
    try:
        from . import captive_lines as CL
        txt = CL.think(key, her) if key in (getattr(CL, "THOUGHTS", None) or {}) else None
    except Exception:
        txt = None
    if not txt:
        txt = random.choice(CALL_THOUGHTS[key])
    try:
        her.mind.think(now, txt)
    except Exception:
        pass


@A.register
class HollowCall(HollowAction):
    """A Keeper at the Calling Carillon: it plays the pattern of the place some of the hushed are wanted at, and whoever it
    draws gets up out of her niche and walks there by herself (HollowCalled) - up to six a call, one pattern a play.  Who
    it does not draw hums over it, the tune loosening its hold on her and on the women beside her; she is led by hand
    then.  A striker wedged, a chime muffled, a drum scrambled: nobody answers, and Keepers lead them all by hand."""
    name = "hollow_call"
    label = "calling the hushed"
    mask_label = "ringing something"
    group = "work"

    def begin(self, npc, ctx):
        h2, self.dev = self.H.devices.get(self.kw.get("dev"))
        if self.dev is None or h2 is not self.hive or self.dev not in callers(self.H, self.hive):
            return False
        self.key = "dev:" + self.dev["id"]
        self.work = 0.0
        if claimed(self.H, self.key, npc.id, ctx.now(), ttl=60.0) or not self._called(ctx):
            return False
        claim(self.H, self.key, npc.id, ctx.now())
        return self.route(npc, ctx, self.dev["stand"], near=1.2, max_nodes=4000)

    def stop(self, npc, ctx):
        if getattr(self, "key", None) and getattr(self, "H", None) is not None:
            unclaim(self.H, self.key, npc.id)
        CH().tend(npc, None, None, None)
        super().stop(npc, ctx)

    def _called(self, ctx):
        """The orders it can call for now: {pattern: [(order, her)]}."""
        out = {}
        for o, her in may_call(self.H, ctx, self.hive, self.dev):
            out.setdefault(call_for(self.hive, self.dev, o, her), []).append((o, her))
        return out

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.phase == "go":
            r = self.walk(npc, ctx, dt)
            if r == "stuck" or self.over(90.0):
                return "fail"
            if r != "arrived":
                return "run"
            self.phase = "work"
        self.stand(npc)
        self.face(npc, centre(self.dev["a"]))
        npc.anim = "work"
        CH().tend(npc, self.dev["kind"], "call", self.dev["a"])
        self.work += dt
        if self.work < CALL_S:
            return "run"
        self._play(npc, ctx)
        return "done"

    def _play(self, npc, ctx):
        H, hive, dev, now = self.H, self.hive, self.dev, ctx.now()
        from . import alloc as AL
        groups = self._called(ctx)
        if not groups:
            return
        pat = max(sorted(groups, key=str), key=lambda p: (max(float(o.get("prio") or 0) for o, _ in groups[p]), len(groups[p])))
        sounds = dev in callers(H, hive)
        fn = CH()._own(dev["kind"], "play")
        if sounds and fn is not None:               # (it draws the sap the grilles take, for those who will answer)
            ok, r = call(fn, H, hive, dev, pat, npc.id, what="the Hollow: the Carillon's peal")
            sounds = bool(ok and r is not False)
        if not sounds:
            for o, her in groups[pat]:
                o["call"] = None                    # (it cannot reach them: by hand, then)
            return
        gone = 0
        for o, her in sorted(groups[pat], key=lambda e: (-float(e[0].get("prio") or 0), str(e[0].get("id"))))[:AL.CALL_MAX]:
            if call_answer(her, pat) > CALL_GOES and self._up(npc, ctx, o, her):
                gone += 1
            else:
                o["call"] = None                    # (a Keeper leads her by hand)
                hums(H, hive, her, pat, now)
        st = (hive.get("eco") or {}).get("stats")
        if isinstance(st, dict):
            st["called"] = int(st.get("called", 0) or 0) + gone

    def _up(self, npc, ctx, o, her):
        """She gets up: her grille lifts, her niche lets her go - and she is on her way, if there is a way with no shut door
        in it to the place the order names."""
        H, hive, now = self.H, self.hive, ctx.now()
        h2, to = H.devices.get(o.get("to"))
        if to is None or h2 is not hive or to.get("broken") or H.devices.free_slot(to, her.id) is None:
            return False
        goal = to.get("stand") or to["a"]
        h3, frm = H.devices.get(her.d["ahold"].get("dev"))
        try:
            if not ROUTE.plan_route(H, hive, centre((frm or {}).get("stand") or feet(her.pos)), goal, who=dict(ROUTE.CALLED, age=her.age)):
                return False
        except Exception:
            errors.report("the Hollow: the way of a called woman", who=her.id)
            return False
        if hive.get("eco") and CH()._own(self.dev["kind"], "play") is None:
            from . import economy as ECO
            ECO.draw_line(hive, "sap", CALL_GRILLE)
        H.devices.release(her, "transfer", by=npc.id)
        if her.d.get("ahold"):
            return False
        set_stage(H, her, "taken")                  # (on her way through its halls, as on a cord: nobody hunts her)
        o["walk"] = round(now, 1)
        CH().called(her, True)
        br = ctx.brains.get(her.id)
        if br is None or not br.switch(HollowCalled(order=her.id, to=to["id"], dev=self.dev["id"], by=npc.id), ctx):
            CH().called(her, False)
            set_stage(H, her, "loose")
            o.pop("walk", None)
            return False
        return True


def set_stage(H, her, stage):
    """Where the hive has her, on her record and the index (holds._set_stage)."""
    try:
        from . import holds as HOLDS
        HOLDS._set_stage(H, her, stage)
    except Exception:
        errors.report("the Hollow: where a captive is", who=her.id)


def hums(H, hive, her, pattern, now):
    """She hears it and does not go: she hums over it.  The tune loosens its hold on her, and on the women of her tier
    whose ears it reaches (calls and hush down: an act of hers, small and real)."""
    med = her.d.get("med")
    if isinstance(med, dict) and isinstance(med.get("calls"), dict) and pattern in med["calls"]:
        med["calls"][pattern] = round(max(0.0, float(med["calls"][pattern] or 0.0) - 0.05), 4)
        med["hush"] = round(max(0.0, float(med.get("hush") or 0.0) - 0.02), 4)
    ah = her.d.get("ahold") or {}
    h2, dev = H.devices.get(ah.get("dev")) if ah else (None, None)
    for x in (dev or {}).get("occ") or ():
        o = H.s.npcs.active.get(x) if x and x != her.id else None
        c = (o.d.get("med") or {}).get("calls") if o is not None else None
        if isinstance(c, dict) and c.get(pattern):
            c[pattern] = round(max(0.0, float(c[pattern] or 0.0) - 0.02), 4)
    try:
        from . import captive_mind as CM
        if ah:
            rt = H.devices._rt(her, now)
            if CM._force(rt, ah.get("kind"), "hum", CALL_HUM_S, now):
                CM._set_mode(H, her, ah.get("kind"), ah, rt, CM._cm(her), "hum", now, think=False)
    except Exception:
        errors.report("the Hollow: a woman humming over the bells", who=her.id)
    _call_think(H, her, "call.hum", now)


@A.register
class HollowCalled(ROUTE.LegWalk, A.Action):
    """A hushed woman walking where the Carillon calls her: slow, dazed, her eyes on the floor, by ways with no shut door
    in them - and at the end the machine takes her, as if a Keeper had brought her.  An alarm stops her where she stands
    for half a minute; the bells falling silent (the striker wedged, the drum scrambled, the thing broken) let her go:
    she comes to herself in a corridor of theirs, loose, with nobody's hand on her."""
    name = "hollow_called"
    label = "walking to the bells"
    group = "captive"
    interruptible = False

    def start(self, npc, ctx):
        H = H_of(ctx)
        self.H = H
        self.hive = H.hive_of(npc) if H is not None else None
        h2, self.dev = H.devices.get(self.kw.get("to")) if H is not None else (None, None)
        if self.hive is None or self.dev is None or h2 is not self.hive:
            return False
        self.still = 0.0
        self.heard = float(self.hive.get("alarm", 0.0) or 0.0) >= CALL_ALARM
        self.look_t = self.think_t = 0.0
        if not self.go_route(npc, ctx, self.dev.get("stand") or self.dev["a"], near=1.0, who=dict(ROUTE.CALLED, age=npc.age)):
            return False
        CH().called(npc, True)
        _call_think(H, npc, "call.walk", ctx.now())
        return True

    def stop(self, npc, ctx):
        CH().called(npc, False)
        o = order_of(getattr(self, "hive", None), npc.id)
        if o is not None:
            o.pop("walk", None)
            o["call"] = None                        # (whatever ended it, short of the machine: a Keeper leads her)
        if npc.id in ctx.active and getattr(self, "H", None) is not None and not (npc.d.get("ahold") or npc.d.get("tether")):
            set_stage(self.H, npc, "loose")         # (nobody's hand on her - out of the world she would walk on)
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        H, hive, now = self.H, self.hive, ctx.now()
        self.t += dt
        self.look_t += dt
        if self.look_t > 1.0:
            self.look_t = 0.0
            h2, bell = H.devices.get(self.kw.get("dev"))
            if bell is None or not CH().usable(bell) or (bell.get("st") or {}).get("scr") or order_of(hive, npc.id) is None:
                _call_think(H, npc, "call.stop", now)
                npc.anim = "idle"
                return "done"
            loud = float(hive.get("alarm", 0.0) or 0.0) >= CALL_ALARM
            if loud and not self.heard:
                self.still = CALL_STILL_S
            self.heard = loud
        self.think_t += dt
        if self.think_t > 20.0:
            self.think_t = 0.0
            _call_think(H, npc, "call.walk", now)
        npc.look = None
        if self.still > 0.0:
            self.still -= dt
            npc.vel[0] = npc.vel[2] = 0.0
            npc.anim = "idle"
            return "run"
        if self.mover is not None:
            self.mover.speed = CALL_PACE
        r = self.move(npc, ctx, dt)
        npc.anim = "walk" if self.mover is not None else "idle"
        if r == "arrived":
            why = H.devices.put(npc, self.dev["id"], None, by=self.kw.get("by"), how="call",
                                end_t=(order_of(hive, npc.id) or {}).get("end_t"))
            if why is None:
                hive["orders"] = [x for x in hive.get("orders") or () if not (isinstance(x, dict) and x.get("id") == npc.id)]
            return "done"
        if r in ("stuck", "door", "capsule") or self.t > 300.0:
            _call_think(H, npc, "call.stop", now)
            return "done"
        return "run"


@A.register
class HollowHandoff(HollowOrder):
    """The far deck's Keeper at the Throatway: promised for a captive coming by capsule (chores.reserve_keeper), he goes
    to the station it will come to, waits there with his hand on the ribs until it has swallowed down, opens it, takes her
    by the cord and goes on with her order to the place it names.  A capsule that does not come is not waited for past a
    minute at the hatch: the promise given back, her order is anyone's again."""
    name = "hollow_handoff"
    label = "meeting a capsule"
    mask_label = "waiting for something"

    def begin(self, npc, ctx):
        H, hive = self.H, self.hive
        self.tid = self.kw.get("target")
        her = ctx.active.get(self.tid)
        o = order_of(hive, self.tid)
        if her is None or not her.alive or o is None or not o.get("via") or \
                CH().reserved_keeper(H, hive, self.tid, ctx.now()) not in (None, npc.id):
            return False
        h2, self.st = H.devices.get(o["via"])
        if self.st is None or not self.st.get("stand"):
            return False
        self.phase = "meet"
        self.wait = self.work = 0.0
        self.interruptible = True                   # (nobody on his cord yet)
        self.trail = [list(npc.pos)]
        self.asked = self.to = o.get("to")
        self.order = self.tid
        self.shut = self.tube = self.goal = self.pen = self.dev = None
        self.v2, self.on_foot = True, True          # (one ride: from here on foot)
        self.far_t = self.wait_t = self.repath = 0.0
        self.ctx_, self.npc_ = ctx, npc
        self._promise(npc, ctx, o)
        return self.route(npc, ctx, self.st["stand"], near=1.2, max_nodes=4000)

    def _promise(self, npc, ctx, o):
        o["far"] = {"by": npc.id, "deck": CH().deck_of(self.hive, self.st), "t": round(ctx.now(), 1)}

    def _keep_claim(self, npc, ctx):
        if self.phase != "meet":
            return super()._keep_claim(npc, ctx)
        o = order_of(self.hive, self.tid)
        if o is not None and o.get("via") and ctx.now() - getattr(self, "claim_t", -1e9) > 5.0:
            self.claim_t = ctx.now()
            self._promise(npc, ctx, o)

    def _heed(self, npc, ctx, her):
        return None if self.phase == "meet" else super()._heed(npc, ctx, her)

    def stop(self, npc, ctx):
        CH().tend(npc, None, None, None)
        o = order_of(getattr(self, "hive", None), getattr(self, "tid", None))
        if getattr(self, "phase", None) in ("meet", "fetch") and o is not None and (o.get("far") or {}).get("by") == npc.id:
            o.pop("far", None)                      # (called away: another of them, or nobody, will open for her)
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        if self.phase != "meet":
            return super().step(npc, ctx, dt)
        self.t += dt
        self._keep_claim(npc, ctx)
        H, hive, C = self.H, self.hive, CH()
        her, o = ctx.active.get(self.tid), order_of(hive, self.tid)
        if her is None or not her.alive or o is None:
            return "done"
        ah = her.d.get("ahold") or {}
        if ah and ah.get("dev") != self.st["id"] and not self._elsewhere(npc, ctx, o, ah):
            return self._off(o)
        if not ah and way(hive, her.pos, centre(self.st["stand"])) > 6.0:
            return self._off(o)                     # (out of the tube by some other way: whoever is nearest her goes)
        r = self.walk(npc, ctx, dt)
        if r == "stuck" or self.over(150.0):
            return "fail"
        if r != "arrived":
            return "run"
        at = hatch(self.st) if ah.get("dev") == self.st["id"] else None if ah else "open"
        if ah and ah.get("dev") != self.st["id"]:
            at = "away"
        self.wait += dt
        if at in (None, "open") or (at == "shut" and self.wait > MEET_S):
            C.tend(npc, None, None, None)
            npc.anim = "idle"
            for k in ("via", "ride", "legs", "far"):
                o.pop(k, None)
            o["by"] = npc.id
            o["bt"] = round(ctx.now(), 1)
            self.phase = "fetch"
            self.interruptible = False
            self.t = 0.0
            return "run"
        self.stand(npc)
        self.face(npc, centre(self.st["a"]))
        npc.anim = "work"                           # (his hand at the hatch: listening for it - or letting the air in)
        C.tend(npc, self.st["kind"], "meet", self.st["a"])
        if at == "shut":
            self.work += dt
            if self.work >= TAKE_S:
                self.work = 0.0                     # (docked, still closed: he lets the air of the hall in; it opens by itself)
                C.do(H, hive, self.st, "meet", npc.id)
        elif self.wait > MEET_S and ctx.now() - float(o.get("ride") or 0.0) > MEET_S:
            return self._off(o)
        return "run"

    def _off(self, o):
        """It does not come here: the promise given back, her order is anyone's again."""
        for k in ("via", "ride", "legs", "far"):
            o.pop(k, None)
        return "done"

    def _elsewhere(self, npc, ctx, o, ah):
        """She is in another station than the one he waits at: the one she went in by (it has not gone yet), or the one her
        capsule rolled to when the breath went out of the tube - on his deck he goes there.  False: nothing for him."""
        if any(lg.get("from") == ah.get("dev") for lg in o.get("legs") or () if isinstance(lg, dict)):
            return True
        h2, dev = self.H.devices.get(ah.get("dev"))
        C = CH()
        if dev is None or dev["kind"] not in C.transit_kinds() or not dev.get("stand") or \
                C.deck_of(self.hive, dev) != C.deck_of(self.hive, self.st):
            return False
        self.st = dev
        o["via"] = dev["id"]
        self.wait = 0.0
        return self.route(npc, ctx, dev["stand"], near=1.2, max_nodes=4000)


def riding(o, her, now):
    """Is she in the tube on this order's leg?  Not one whose ride is older than RIDE_S, nor one whose capsule has not left
    the station she went in by within a game hour (audit F3): that order is any Keeper's again.  (Under prio 3 the Cantor
    has thought again by then: cantor._orders_v2; a failing body has only this.)"""
    if not o.get("via") or her is None:
        return False
    try:
        t = now - float(o.get("ride") or 0.0)
    except (TypeError, ValueError):
        return False
    if t >= RIDE_S:
        return False
    frm = next((lg.get("from") for lg in o.get("legs") or () if isinstance(lg, dict)), None)
    return not (t >= GAME_HOUR and frm is not None and (her.d.get("ahold") or {}).get("dev") == frm)


def hatch(dev):
    """A station's hatch by what it shows (its row's st.dock: 0, 1, 2): "away" - the car is still in the tube -, "shut",
    "open"; None: this kind shows none, there is nothing to wait for."""
    v = (dev.get("st") or {}).get("dock")
    if v is None or isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    return "away" if v < 1 else "shut" if v < 2 else "open"


def lit(hive, pen):
    """Is this pen's deck lit?  (A factory hive's deck whose bank failed is dark and cold: nobody is shut in there.)"""
    pw = (hive.get("eco") or {}).get("power") or {}
    fl = pw.get("failed")
    try:
        d = int(pen.get("deck", 1) or 0)
    except (TypeError, ValueError):
        d = 1
    return not (isinstance(fl, list) and 1 <= d <= len(fl) and fl[d - 1])


def pen_for(hive, pos, want=None):
    """The pen for someone led by one of a factory hive: the one her order names while it is lit and has room, else the
    nearest lit one with room, else - every lit one full - the emptiest lit one all the same (crowded, never cold:
    economy._lit_pen), else any with room; None without a pen."""
    pens = [p for p in hive.get("pens") or () if isinstance(p, dict) and p.get("inside")]

    def room(p):
        return len(p.get("occ") or ()) < pen_room(p)
    if want is not None and want in pens and lit(hive, want) and room(want):
        return want
    ls = [p for p in pens if lit(hive, p)]
    free = [p for p in ls if room(p)]
    if free:
        return min(free, key=lambda p: way(hive, pos, centre(p["inside"])))
    if ls:
        return want if want in ls else min(ls, key=lambda p: (len(p.get("occ") or ()), way(hive, pos, centre(p["inside"]))))
    free = [p for p in pens if room(p)]
    return min(free, key=lambda p: way(hive, pos, centre(p["inside"]))) if free else None


def station_for(H, hive, her, order=None):
    """Where else, when the place her order names will not have her (broken, gone, full): a hive of generator 1 asks its
    first stations again (manager.first_station).  A factory hive asks what she needs (kindspec.fallback_for): a failing
    body recovery and nothing else, then what the order itself allows, then what treats her worst need, then the
    doctrine's kinds she is rested for - the nearest of each that stands ready with a place for her.  None: a pen."""
    if not factory(hive):
        return H.first_station(hive, her)
    from . import devices as DV
    from . import kindspec as KS
    C = CH()
    try:
        kinds = KS.fallback_for(her.d.get("med") or {}, order if isinstance(order, dict) else None, hive.get("doctrine"), 2,
                                her.body, DV.failing(H, her))
    except Exception:
        errors.report("the Hollow: another place for her", who=her.id)
        return H.first_station(hive, her)
    for k in kinds:
        devs = [d for d in C.of_kind(H, hive, k) if C.usable(d) and H.devices.free_slot(d, her.id) is not None]
        if devs:
            return min(devs, key=lambda d: way(hive, her.pos, centre(d.get("stand") or d["a"])))
    return None


def order_of(hive, nid):
    """The order standing for this captive, or None."""
    return next((o for o in (hive or {}).get("orders") or () if isinstance(o, dict) and o.get("id") == nid), None)


def tended(her):
    """The vital floor let her out and stays on her (WP-28's record): no hold - and never again anything harsher than a
    hand on the cord: not stung, not lashed, not crowned, not hunted.  The order for the recovery hall fetches her."""
    return bool(her.d.get("tended"))


def urgent(o):
    """Is this the vital floor's own ask (a body failing: prio 3) - before everything else a Keeper does?"""
    try:
        return isinstance(o, dict) and float(o.get("prio", 1.0) or 0.0) >= 3 and str(o.get("why") or "").startswith("failing")
    except (TypeError, ValueError):
        return False


def pen_walkable(ctx, npc, pen):
    """Can a body walk through this pen's door (a short search from outside to inside)?  A hive grown now leaves its
    surface pens open over their doors (hive_gen.pen); one stamped earlier into a chunk saved since may still have a bar
    over the door, and a drift of snow on the step under that low lintel is enough to stop one."""
    out, ins = pen.get("outside"), pen.get("inside")
    if not out or not ins:
        return False
    try:
        return bool(nav.find_path(ctx.world, tuple(out), tuple(ins), max_nodes=60, cost_fn=ctx.path_cost(npc)))
    except Exception:
        return False


def pull_out(pen, her, npc):
    """Drawn out of the pen through its door to the Keeper's side."""
    out = pen.get("outside")
    if not out:
        return
    her.pos = centre(out)
    her.vel = [0.0, 0.0, 0.0]
    her.fall_start = None


def push_in(pen, her):
    """Pushed to the back of the pen, clear of its door (out of the doorway it could not be shut on her)."""
    cells = [c for c in pen.get("cells") or () if c]
    if not cells:
        return
    door = centre(pen.get("door") or cells[0])
    far = sorted(cells, key=lambda c: -hd(centre(c), door))[:3]
    c = random.choice(far)
    her.pos = centre(c)
    her.vel = [0.0, 0.0, 0.0]
    her.fall_start = None


def lock_pen(ctx, pen):
    """Shut and lock a pen's seal-door (both halves) - not on anyone standing in it: False then."""
    dc = pen.get("door")
    if not dc:
        return True
    w = ctx.world
    x, y, z = int(dc[0]), int(dc[1]), int(dc[2])
    occ = getattr(ctx, "door_occupied", None)
    try:
        if occ is not None and occ(x, y, z, None):
            return False
    except Exception:
        pass
    for yy in (y, y + 1):
        bid = w.get(x, yy, z)
        if bid and B.SHAPE[bid] == "door":
            m = w.get_meta(x, yy, z)
            want = (m & ~4) | B.DOOR_LOCKED
            if want != m:
                w.set(x, yy, z, bid, want, ("npc", None))
    try:
        ctx.on_lock(x, y, z, True, None)
    except Exception:
        pass
    return True


def pen_in(H, hive, pen, her):
    """Shut in a pen (a person in the world): the pen's record and hers."""
    occ = pen.setdefault("occ", [])
    if her.id not in occ:
        occ.append(her.id)
    tk = her.d.setdefault("taken", {"hive": hive["id"]})
    tk["stage"] = "pen"
    tk["pen"] = pen["id"]
    sm = H.s.npcs.index.get(her.id)
    if sm is not None:
        sm["taken"] = {"hive": hive["id"], "stage": "pen", "pen": pen["id"]}
        sm["ax"] = "captive"
        sm["pinned"] = True


# ---------------------------------------------------------------------- feeding the pens
@A.register
class HollowFeed(HollowAction):
    """Gel for the caged: a bowl from the Nutrient Vine, set down inside the pen through the bars."""
    name = "hollow_feed"
    label = "feeding the pens"
    mask_label = "carrying a bowl"
    group = "chores"

    def begin(self, npc, ctx):
        self.pen = self.H.pen_of(self.hive, self.kw.get("pen"))
        vines = of_kind(self.H, self.hive, "vine")
        if self.pen is None or not vines or not (self.pen.get("outside") and self.pen.get("inside")):
            return False
        self.key = "feed:" + self.pen["id"]
        if claimed(self.H, self.key, npc.id, ctx.now(), ttl=120.0):
            return False                            # (another Keeper is already bringing them a bowl)
        claim(self.H, self.key, npc.id, ctx.now())
        self.vine = min(vines, key=lambda v: way(self.hive, npc.pos, centre(v.get("stand") or v["a"])))
        self.bowl = None
        self.phase = "vine"
        self.work = 0.0
        return self.route(npc, ctx, self.vine.get("stand") or self.vine["a"], near=1.2, max_nodes=4000)

    def stop(self, npc, ctx):
        if getattr(self, "key", None) and getattr(self, "H", None) is not None:
            unclaim(self.H, self.key, npc.id)
        if getattr(self, "bowl", None) is not None:
            npc.held = None
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.over(150.0):
            return "fail"
        if self.phase == "vine":
            r = self.walk(npc, ctx, dt)
            if r == "stuck":
                return "fail"
            if r != "arrived":
                return "run"
            self.stand(npc)
            npc.anim = "work"
            self.work += dt
            if self.work < 2.0:
                return "run"
            fn = ext("dev_vine", "bowl") or kind_ext("vine", "bowl")
            if fn is not None:
                ok, it = call(fn, self.H, self.hive, self.vine, what="the Hollow: a bowl from the vine")
                if not (ok and isinstance(it, dict) and it.get("k")):
                    return "fail"                   # (the pods are dry: they refill in a couple of hours)
            else:
                it = I.make("hollow_gel", 1)        # (a vine that is only a fixture: the gel is simply there)
            self.bowl = it
            npc.held = self.bowl.get("k") if self.bowl else None
            self.phase = "pen"
            npc.anim = "idle"
            return "run" if self.route(npc, ctx, self.pen["outside"], near=0.8, max_nodes=4000) else "fail"
        r = self.walk(npc, ctx, dt)
        if r == "stuck":
            return "fail"
        if r != "arrived":
            return "run"
        self.stand(npc)
        inside = self.pen["inside"]
        self.face(npc, centre(inside))
        try:
            ctx.s.entities.drop(dict(self.bowl), (inside[0] + 0.5, inside[1] + 0.4, inside[2] + 0.5), (0.0, 0.5, 0.0), owner=None)
        except Exception:
            errors.report("the Hollow: a bowl set down", who=npc.id)
            return "fail"
        npc.held = None
        self.bowl = None
        return "done"


# ---------------------------------------------------------------------- the Wrights' work
@A.register
class HollowTend(HollowAction):
    """A Wright at a machine: restart a harvest frame the hive wants drawing again (the only start there is - the
    hive's, never the player's), free a jammed dynamo's axle (likewise only the hive's), crack the ripe geodes off a
    cocoon, empty a loom's tray (carried to a vault), study a specimen on a display stand, start a worn Mask's new face
    in the skin vat - or just look a machine over.

    In a factory hive the work is a chore (kw chore: one that chores.offer gave a Wright, a Drone or a Keeper).  What it
    takes is fetched first, from the nearest gullet of the goods post; then the hands are at the machine for the chore's
    time, for all to see (chores.tend: what they do and where); then it is done - chores.do, by this unit's own hand - or
    it is not (someone was before it, the materials went elsewhere, the machine would not), and the unit leaves it for a
    while.  Goods the work yields are in its hands from then on, for the stores."""
    name = "hollow_tend"
    label = "tending a machine"
    mask_label = "looking something over"
    group = "work"

    def begin(self, npc, ctx):
        self.job = self.kw.get("job", "inspect")
        self.work = 0.0
        self.ch = self.kw.get("chore") if isinstance(self.kw.get("chore"), dict) else None
        if self.ch is not None:
            return self._begin_chore(npc, ctx)
        self.key = "dev:%s" % self.kw.get("dev") if self.kw.get("dev") else None
        if self.key and self.job != "inspect":
            if claimed(self.H, self.key, npc.id, ctx.now(), ttl=60.0):
                return False
            claim(self.H, self.key, npc.id, ctx.now())
        self.dur = {"restart": 4.0, "unjam": 5.0, "crack": 6.0, "collect": 4.0, "study": random.uniform(8.0, 14.0),
                    "skin": 10.0}.get(self.job, random.uniform(5.0, 10.0))
        if self.job == "study":
            c = self.kw.get("cell")
            if not c:
                return False
            self.cell = [int(v) for v in c]
            self.dev = None
            return self.route(npc, ctx, self.cell, near=2.2, max_nodes=4000)
        hive, dev = self.H.devices.get(self.kw.get("dev"))
        if dev is None:
            return False
        self.dev = dev
        self.cell = list(dev.get("stand") or dev["a"])
        return self.route(npc, ctx, self.cell, near=1.3, max_nodes=4000)

    def stop(self, npc, ctx):
        if getattr(self, "key", None) and getattr(self, "H", None) is not None:
            unclaim(self.H, self.key, npc.id)
        if getattr(self, "hands", False):
            CH().tend(npc, None, None, None)
        if getattr(self, "fetched", None) and npc.held == self.fetched:
            npc.held = None                         # (what it fetched is in the machine - or goes back unused)
        super().stop(npc, ctx)

    # -- a factory hive's chore ------------------------------------------------------------------------------------
    def _begin_chore(self, npc, ctx):
        H, hive, ch, C, now = self.H, self.hive, self.ch, CH(), ctx.now()
        self.job = str(ch.get("job"))
        self.key = ch.get("key")
        self.ttl = float(ch.get("ttl") or 60.0)
        self.dur = float(ch.get("dur") or 4.0)
        self.ckw = dict(ch.get("kw") or {})
        self.dev = None
        if ch.get("dev"):
            h2, self.dev = H.devices.get(ch["dev"])
            if self.dev is None or h2 is not hive:
                return False
        if claimed(H, self.key, npc.id, now, ttl=self.ttl):
            return False
        if self._refused(npc, now):
            C.leave_alone(npc, self.key, now)
            return False
        claim(H, self.key, npc.id, now)
        self.claim_t = self.look_t = now
        self.at = [int(v) for v in ch.get("at") or ch["cell"]]
        self.cell = [int(v) for v in ch["cell"]]
        if self.job == "wall":
            c = nav.nearest_standable(ctx.world, self.cell[0], self.cell[1], self.cell[2], 3)
            self.cell = [int(v) for v in c or self.cell]            # (beside the hole, not in it)
        self.src = C.source(H, hive, self.dev, self.job, npc.pos, self.cell)
        if self.src is not None and self.route(npc, ctx, self.src["cell"], near=1.2, max_nodes=4000):
            self.phase = "fetch"
            return True
        self.phase = "go"
        if self.route(npc, ctx, self.cell, near=1.3, max_nodes=4000):
            return True
        C.leave_alone(npc, self.key, now)
        return False

    def _refused(self, npc, now):
        return CH().refusal(self.H, self.hive, self.dev, self.job, npc.id, now, nid=self.ckw.get("nid"))

    def _leave(self, npc, ctx):
        """Not this one, for now: another chore first (the action is done, not failed: nothing is wrong with its work)."""
        CH().leave_alone(npc, self.key, ctx.now())
        return "done"

    def _step_chore(self, npc, ctx, dt):
        C, now = CH(), ctx.now()
        if now - self.claim_t > 15.0:
            self.claim_t = now
            claim(self.H, self.key, npc.id, now)
        if now - self.look_t > 2.0:
            self.look_t = now
            if self._refused(npc, now):
                return self._leave(npc, ctx)        # (done by another meanwhile, or nothing left to do it with)
        if self.phase in ("fetch", "go"):
            r = self.walk(npc, ctx, dt)
            if r == "stuck" or self.over(90.0):
                if self.phase == "fetch":           # (no way to the stores: they send it to the machine's own gullet)
                    self.phase = "go"
                    if self.route(npc, ctx, self.cell, near=1.3, max_nodes=4000):
                        return "run"
                return self._leave(npc, ctx)
            if r != "arrived":
                return "run"
            self.phase = "take" if self.phase == "fetch" else "work"
            self.work = 0.0
        self.stand(npc)
        take = self.phase == "take"
        at = self.src["at"] if take else self.at
        self.face(npc, centre(at))
        npc.anim = "work"
        self.hands = True
        C.tend(npc, "gullet" if take else self.ch.get("k"), "collect" if take else self.job, at)
        self.work += dt
        if self.work < (TAKE_S if take else self.dur):
            return "run"
        if take:
            C.tend(npc, None, None, None)
            npc.anim = "idle"
            if not npc.held and self.src.get("item"):
                npc.held = self.fetched = self.src["item"]
            self.phase = "go"
            return "run" if self.route(npc, ctx, self.cell, near=1.3, max_nodes=4000) else self._leave(npc, ctx)
        out = {}
        done = C.do(self.H, self.hive, self.dev, self.job, npc.id, now=now, out=out, **self.ckw)
        if out.get("goods"):
            load(npc, out["goods"])
        if not done:
            return self._leave(npc, ctx)
        if random.random() < 0.5:
            think(npc, ctx)
        return "done"

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.ch is not None:
            return self._step_chore(npc, ctx, dt)
        if self.phase == "go":
            r = self.walk(npc, ctx, dt)
            if r == "stuck" or self.over(90.0):
                return "fail"
            if r != "arrived":
                return "run"
            self.phase = "work"
            if self.dev is not None:
                self.face(npc, centre(self.dev["a"]))
            else:
                self.face(npc, centre(self.cell))
            if int(self.hive.get("gen", 1) or 1) >= 2 and self.job in ("inspect", "study"):
                self.hands = True                   # (a factory's Wright at a machine or a stand: its hands are at it)
                CH().tend(npc, (self.dev or {}).get("kind") or "stand", self.job, self.dev["a"] if self.dev else self.cell)
        self.stand(npc)
        npc.anim = "work" if self.job in ("restart", "unjam", "crack", "collect", "skin") or getattr(self, "hands", False) \
            else "look_around"
        self.work += dt
        if self.work < self.dur:
            return "run"
        self._do(npc, ctx)
        return "done"

    def _do(self, npc, ctx):
        H, hive, dev = self.H, self.hive, self.dev
        if self.job == "restart":
            # the kind's own restart (Kind.restart: a kind without one of its own is never restarted - nothing else is
            # ever written into a device it was not made for); it refuses any hand but the hive's itself
            fn = kind_ext(dev.get("kind"), "restart")
            if fn is not None:
                call(fn, H, hive, dev, npc.id, what="the Hollow: a machine restarted")
            think(npc, ctx)
        elif self.job == "unjam":
            fn = ext("dev_dynamo", "unjam") or kind_ext("dynamo", "unjam")
            if fn is not None:
                call(fn, H, hive, dev, npc.id, what="the Hollow: a dynamo unjammed")
            elif (dev.get("st") or {}).get("jam"):
                dev["st"]["jam"] = False            # (no dynamo of its own: the jam is only the flag the power reads)
                H.devices.touch(dev, now=True)
            think(npc, ctx)
        elif self.job == "crack":
            fn = ext("dev_cocoon", "crack") or kind_ext("cocoon", "crack")
            if fn is not None:
                call(fn, H, hive, dev, npc.id, what="the Hollow: geodes cracked")    # (the gems go to the vaults itself)
        elif self.job == "collect":
            fn = ext("dev_loom", "collect") or kind_ext("loom", "collect")
            if fn is not None:
                ok, got = call(fn, H, hive, dev, what="the Hollow: a loom's tray")
                if ok and isinstance(got, list):
                    hv(npc).setdefault("haul", []).extend([it for it in got if isinstance(it, dict)])
        elif self.job == "study":
            fn = ext("gallery", "study")
            if fn is not None:
                call(fn, H, hive, npc, list(self.cell), what="the Hollow: a specimen studied")
            speak(ctx, npc, "choir_study")
        elif self.job == "skin":
            mid = self.kw.get("mask")
            fn = skin_start()
            if fn is not None:
                call(fn, H, hive, dev, mid, what="the Hollow: the skin vat")   # (it grows the face itself, a game day)
            else:
                m = ctx.active.get(mid) if mid else None
                if m is not None and hd(m.pos, centre(self.cell)) < 5.0:
                    remask(H, ctx, m, hive)


# ---------------------------------------------------------------------- hauling
@A.register
class HollowHaul(HollowAction):
    """A Drone picks up what lies loose in the hive - a gem fallen off the line, a bowl dropped in a hall - or takes
    another unit's haul off its hands; the stores get it next (HollowDeposit).  Never anything a person carries."""
    name = "hollow_haul"
    label = "hauling"
    mask_label = "carrying something"
    group = "chores"

    def begin(self, npc, ctx):
        self.item = self.kw.get("item")
        self.frm = self.kw.get("frm")
        self.got = 0
        if self.item:
            e = ctx.s.entities.items.get(self.item)
            if e is None or claimed(self.H, "item:" + self.item, npc.id, ctx.now(), ttl=30.0):
                return False
            claim(self.H, "item:" + self.item, npc.id, ctx.now())
            return self.route(npc, ctx, feet(e.pos), near=1.0, max_nodes=3000)
        o = ctx.active.get(self.frm) if self.frm else None
        if o is None or not hv(o).get("haul"):
            return False
        return self.route(npc, ctx, feet(o.pos), near=1.4, max_nodes=3000)

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.over(90.0):
            return "fail"
        if self.item:
            e = ctx.s.entities.items.get(self.item)
            if e is None:
                return "done" if self.got else "fail"
            if math.dist(e.pos, npc.pos) > 1.9:
                r = self.walk(npc, ctx, dt)
                if r == "stuck":
                    return "fail"
                if r == "arrived" and math.dist(e.pos, npc.pos) > 1.9:
                    if not self.route(npc, ctx, feet(e.pos), near=0.8, max_nodes=1500):
                        return "fail"
                return "run"
            ctx.s.entities.remove(e.id)
            hv(npc).setdefault("haul", []).append(dict(e.item))
            npc.held = e.item.get("k")
            self.got += 1
            nxt = loose_items(self.H, ctx, self.hive, npc.pos, r=5.0)
            if nxt and self.got < 6:
                self.item = nxt[0].id
                self.route(npc, ctx, feet(nxt[0].pos), near=1.0, max_nodes=1500)
                return "run"
            return "done"
        o = ctx.active.get(self.frm)
        if o is None:
            return "fail"
        if hd(o.pos, npc.pos) > 1.9:
            self.repath = getattr(self, "repath", 0.0) - dt
            if self.repath <= 0 or (self.mover is None and self.search is None):
                self.repath = 2.0
                self.route(npc, ctx, feet(o.pos), near=1.4, max_nodes=1500)
            r = self.walk(npc, ctx, dt)
            return "fail" if r == "stuck" else "run"
        h2 = hv(o)
        mine = hv(npc)
        mine.setdefault("haul", []).extend(h2.get("haul") or [])
        mine["haul_money"] = round(float(mine.get("haul_money", 0.0) or 0.0) + float(h2.get("haul_money", 0.0) or 0.0), 2)
        h2["haul"] = []
        h2["haul_money"] = 0.0
        return "done"


def loose_items(H, ctx, hive, pos=None, r=60.0):
    """Item entities lying loose inside the hive: not riding a belt (the line takes those), not in a pen (a bowl set
    down for the caged), never a garment, at rest - nearest to pos first."""
    from .logistics import BELT
    w = ctx.world
    out = []
    centre_ = pos or (hive["x"], hive["y"], hive["z"])
    pen_cells = set()
    for p in hive.get("pens") or ():
        for c in p.get("cells") or ():
            if c:
                pen_cells.add((c[0], c[2]))
    for e in ctx.s.entities.near(centre_, r):
        if not e.rest or e.pickup_delay > 0 or not H.inside(hive, e.pos):
            continue
        x, y, z = int(math.floor(e.pos[0])), int(math.floor(e.pos[1] - 0.05)), int(math.floor(e.pos[2]))
        if w.get(x, y, z) == BELT or (x, z) in pen_cells:
            continue
        if str((e.item or {}).get("k", "")).startswith("cloth:"):
            continue                                # (clothes are never theirs to take, lying loose or worn)
        out.append(e)
    return out


@A.register
class HollowDeposit(HollowAction):
    """Carry the haul to the nearest ossuary vault and put it away."""
    name = "hollow_deposit"
    label = "carrying to the ossuary"
    mask_label = "putting something away"
    group = "chores"

    def begin(self, npc, ctx):
        h = hv(npc)
        if not burdened(npc):
            return False
        a = self.hive.get("a") or {}
        vaults = [c for c in a.get("vaults") or () if c]
        self.work = 0.0
        self.gullets = [(g["s"], int(g.get("deck") or 1), g.get("a") or g["s"]) for g in a.get("gullets") or () if g.get("s")]
        if h.get("crate"):
            # (a crate brought up from below on its back: on to the Vault Hall with it, never into the next gullet)
            self.gullets = [g for g in self.gullets if g[1] == 1]
        if not vaults:
            deposit(self.H, npc, self.hive)
            return False
        # (v2: every deck's gullet takes goods for the vaults - deck 1's beside them, the others' by the Throatway - so the
        # nearest gullet's stand serves as well as the Vault Hall up in the Masks' wing)
        spots = [(c, nav.nearest_standable(ctx.world, c[0], c[1], c[2], 2) or c) for c in vaults]
        spots += [(g[0], g[0]) for g in self.gullets]
        self.vault, cell = min(spots, key=lambda sc: hd(npc.pos, centre(sc[0])) + abs(npc.pos[1] - sc[0][1]) * 2)
        return self.route(npc, ctx, cell, near=1.2, max_nodes=4000)

    def _there(self, npc):
        """The deck whose stores it stands at (deck 1's gullet and the vaults: home) and where they are, or None."""
        c = near_vault(self.hive, npc.pos, 2.6)
        if c:
            return 1, c
        for s_, deck, at in getattr(self, "gullets", ()) or ():
            if abs(s_[1] - npc.pos[1]) < 2.0 and hd(npc.pos, centre(s_)) <= 1.8:
                return deck, at
        return None

    def stop(self, npc, ctx):
        if getattr(self, "hands", False):
            CH().tend(npc, None, None, None)
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        self.t += dt
        there = self._there(npc)
        if there is None:
            r = self.walk(npc, ctx, dt)
            if r != "arrived":
                return "fail" if r == "stuck" or self.over(120.0) else "run"
            there = (1, self.vault)
        self.stand(npc)
        if int(self.hive.get("gen", 1) or 1) >= 2:
            self.face(npc, centre(there[1]))        # (a factory's: its hands put it in, for a moment)
            npc.anim = "work"
            self.hands = True
            CH().tend(npc, "vault" if there[0] == 1 and near_vault(self.hive, npc.pos, 2.6) else "gullet", "deposit", there[1])
            self.work += dt
            if self.work < TAKE_S:
                return "run"
        deposit(self.H, npc, self.hive, deck=there[0])
        npc.held = None
        return "done"


@A.register
class HollowGoods(HollowAction):
    """A crate from a lower deck's gullet carried up the stairs to the Vault Hall by a Drone, while the tube has no breath
    to lift it (chores' `goods`: logistics.haul, then arrive).  What it holds is in the Drone's hands the whole way: let
    be on the way, it is taken on later (HollowDeposit, home only); felled, the Drone drops it."""
    name = "hollow_goods"
    label = "carrying a crate"
    mask_label = "carrying something"
    group = "chores"

    def begin(self, npc, ctx):
        H, hive, now = self.H, self.hive, ctx.now()
        self.deck = int(self.kw.get("deck") or 2)
        self.key = self.kw.get("key") or "hive:goods:%s:%d" % (hive["id"], self.deck)
        self.work = 0.0
        a = hive.get("a") or {}
        gl = {int(g.get("deck") or 1): g for g in a.get("gullets") or () if g.get("s")}
        self.low, self.top = gl.get(self.deck), gl.get(1)
        if self.low is None or self.top is None or hv(npc).get("haul"):
            return False                            # (its hands full: that away first)
        if claimed(H, self.key, npc.id, now, ttl=60.0):
            return False
        claim(H, self.key, npc.id, now)
        self.claim_t = now
        if self.route(npc, ctx, self.low["s"], near=1.2, max_nodes=4000):
            return True
        CH().leave_alone(npc, self.key, now)
        return False

    def stop(self, npc, ctx):
        if getattr(self, "key", None) and getattr(self, "H", None) is not None:
            unclaim(self.H, self.key, npc.id)
        CH().tend(npc, None, None, None)
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        C, now = CH(), ctx.now()
        self.t += dt
        if self.phase == "go":
            if now - self.claim_t > 15.0:
                self.claim_t = now
                claim(self.H, self.key, npc.id, now)
            r = self.walk(npc, ctx, dt)
            if r == "stuck" or self.over(120.0):
                C.leave_alone(npc, self.key, now)
                return "done"
            if r != "arrived":
                return "run"
            self.phase = "lift"
        if self.phase in ("lift", "set"):
            at = (self.low if self.phase == "lift" else self.top)
            at = at.get("a") or at["s"]
            self.stand(npc)
            self.face(npc, centre(at))
            npc.anim = "work"
            C.tend(npc, "gullet", "goods", at)
            self.work += dt
            if self.work < (LIFT_S if self.phase == "lift" else LIFT_S * 0.5):
                return "run"
            self.work = 0.0
            if self.phase == "set":
                deposit(self.H, npc, self.hive, deck=1)
                npc.held = None
                return "done"
            out = {}
            ok = C.do(self.H, self.hive, None, "goods", npc.id, now=now, out=out, deck=self.deck)
            if not ok or not out.get("goods"):
                C.leave_alone(npc, self.key, now)   # (nothing waits there any more)
                return "done"
            load(npc, out["goods"])
            hv(npc)["crate"] = self.deck
            unclaim(self.H, self.key, npc.id)       # (the next crate is any Drone's)
            self.phase = "up"
            self.t = 0.0
            self.route_goal = None
            return "run" if self.route(npc, ctx, self.top["s"], near=1.0, max_nodes=4000) else "fail"
        # up the stairs with it: the crate in its hands, before all eyes
        r = self.walk(npc, ctx, dt, speed=npc.walk_speed() * CRATE_PACE)
        if r == "stuck" or self.over(300.0):
            return "fail"
        npc.anim = "work"
        C.tend(npc, "gullet", "haul", self.top.get("a") or self.top["s"])
        if r == "arrived":
            self.phase = "set"
            self.work = 0.0
        return "run"


# ---------------------------------------------------------------------- the strip reflex, walked over to
@A.register
class HollowStrip(HollowAction):
    """Go to a captive (or a woman lying senseless) who still carries something, and take it all (items, never
    clothes) - unless it is a Mask and anyone would see."""
    name = "hollow_strip"
    label = "taking what she carries"
    mask_label = "helping someone up"
    group = "work"

    def begin(self, npc, ctx):
        self.tid = self.kw.get("target")
        o = ctx.active.get(self.tid)
        if o is None or not carries(o):
            return False
        return self.route(npc, ctx, feet(o.pos), near=1.2, max_nodes=2000)

    def step(self, npc, ctx, dt):
        self.t += dt
        o = ctx.active.get(self.tid)
        if o is None or not carries(o) or self.t > 40.0:
            return "fail"
        if hd(o.pos, npc.pos) <= REACH and abs(o.pos[1] - npc.pos[1]) < 2.0:
            self.stand(npc)
            self.face(npc, o.pos)
            if masked(npc) and watchers(ctx, o.pos, exclude=(npc.id, o.id)):
                return "fail"
            strip(self.H, ctx, npc, o)
            return "done"
        self.repath = getattr(self, "repath", 0.0) - dt
        if self.repath <= 0:
            self.repath = 1.5
            self.route(npc, ctx, feet(o.pos), near=1.2, max_nodes=1500)
        r = self.walk(npc, ctx, dt)
        return "fail" if r == "stuck" else "run"


# ---------------------------------------------------------------------- mending
@A.register
class HollowRest(HollowAction):
    """A hurt unit stands in its rest niche and mends (the niche's own mending, dev_fixtures, when there is one)."""
    name = "hollow_rest"
    label = "mending in its niche"
    mask_label = "resting"
    group = "sleep"

    def begin(self, npc, ctx):
        rest = [c for c in (self.hive.get("a") or {}).get("rest") or () if c]
        home = home_cell(self.hive, npc)
        spot = home if home in rest or not rest else min(rest, key=lambda c: way(self.hive, npc.pos, centre(c)))
        self.spot = spot
        devs = [d for d in of_kind(self.H, self.hive, "rest") if list(d["a"]) == list(spot)]
        self.dev = devs[0] if devs else None
        self.acc = 0.0
        if hd(npc.pos, centre(spot)) < 1.2:
            self.phase = "rest"
            return True
        return self.route(npc, ctx, spot, near=0.8, max_nodes=5000)

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.phase == "go":
            r = self.walk(npc, ctx, dt)
            if r == "stuck" or self.over(120.0):
                return "fail"
            if r == "arrived":
                self.phase = "rest"
            return "run"
        self.stand(npc)
        self.acc += dt
        if self.acc >= 1.0:
            dtc = mend_secs(self.H, self.hive, npc, self.acc * ctx.s.clock.scale, ctx.now())
            self.acc = 0.0
            fn = kind_ext("rest", "rest") or ext("dev_fixtures", "rest")
            got = 0.0
            if fn is not None and self.dev is not None:
                ok, got = call(fn, self.H, npc, dtc, what="the Hollow: a rest niche")
                got = got if ok and isinstance(got, (int, float)) else 0.0
            if not got:
                mend(npc, dtc)                      # (no niche's own mending here: the body's own, at rest)
        return "done" if npc.body.health() > 0.97 or self.t > 240.0 else "run"


def mend_secs(H, hive, n, secs, now):
    """How long a time at rest is worth to this unit: in a factory hive the Cantor's rate (cantor.mend: faster on the ichor
    the hive has no use for, which it draws; slower on a cold deck or blighted) - elsewhere the time itself."""
    try:
        from . import cantor as CT
        if hive is not None and CT._v2(hive):
            sm = H.s.npcs.index.get(n.id) or {}
            unit = {"id": n.id, "hdeck": CH().home_deck(H, hive, n), "deck": CH().home_deck(H, hive, n), "hcaste": caste_of(n),
                    "blight": hv(n).get("blight") or sm.get("blight"), "hollow": hv(n)}
            return secs * max(0.0, float(CT.mend(H, hive, unit, secs, now)))
    except Exception:
        errors.report("the Hollow: mending on the hive's ichor", who=getattr(n, "id", None))
    return secs


def mend(n, secs):
    """The Hollow heal fast at rest: hit points back, bleeding closing, pain fading.  Their own bodies only - a unit of
    the hive, never anyone else (it is no device's door to a body: devices.body_part)."""
    if not is_hollow(n):
        return
    b = n.body
    k = min(1.0, secs * 0.006)
    for p in b.parts.values():
        p["hp"] = min(p["max"], p["hp"] + p["max"] * k)
        p["bleed"] = max(0.0, p["bleed"] * (1.0 - k * 6.0) - k * 2.0)
        p["pain"] = max(0.0, p.get("pain", 0.0) - k * 2.0)
    try:
        b.blood = min(b.blood_max, b.blood + b.blood_max * k * 0.5)     # (blood_loss is Body's read-only view of it)
    except Exception:
        pass


# ---------------------------------------------------------------------- going places
@A.register
class HollowRetreat(HollowAction):
    """Home to the hive, fast: gravely hurt (preserve), a face come away in the street, a mission that went wrong."""
    name = "hollow_retreat"
    label = "fleeing to the hive"
    mask_label = "hurrying away"
    group = "safety"
    interruptible = False

    def begin(self, npc, ctx):
        self.goal_c = home_cell(self.hive, npc)
        if self.H.inside(self.hive, npc.pos) and hd(npc.pos, centre(self.goal_c)) < 3.0:
            return False
        return self.far_go(npc, ctx, self.goal_c, near=1.5, run=True)

    def step(self, npc, ctx, dt):
        self.t += dt
        r = self.far_step(npc, ctx, dt)
        if r == "arrived" or (self.H.inside(self.hive, npc.pos) and self.t > 4.0 and r != "moving"):
            return "done"
        if r == "stuck" or self.t > 400.0:
            return "fail"
        return "run"


@A.register
class HollowTravel(HollowAction):
    """Go a long way: into a town (a Mask on the road), to a town's edge (a Reaper, by night), home again.  On arriving
    on a mission it moves the mission on (the town reached: "work")."""
    name = "hollow_travel"
    label = "travelling"
    mask_label = "on the road"
    group = "travel"

    def begin(self, npc, ctx):
        to = self.kw.get("to")
        if not to:
            return False
        if not town_ok(ctx, npc, to):
            return False                            # (never into a town in its true form by day)
        near = float(self.kw.get("near", 2.0))
        if hd(npc.pos, to) <= near and abs(npc.pos[1] - to[1]) < 3.0:
            self._arrived(npc, ctx)
            return False                            # there already
        return self.far_go(npc, ctx, to, near=near, run=bool(self.kw.get("run")))

    def _arrived(self, npc, ctx):
        arrive = self.kw.get("arrive")
        if arrive == "home":
            mission_home(self.H, ctx, self.hive, npc)
        elif arrive:
            mission_state(ctx, self.hive, npc, arrive)

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.fgoal is not None and not town_ok(ctx, npc, self.fgoal):
            return "fail"                           # day has come: no further into the town's streets
        r = self.far_step(npc, ctx, dt)
        if r == "arrived":
            self._arrived(npc, ctx)
            return "done"
        if r == "stuck" or self.t > 900.0:
            return "fail"
        return "run"


# ---------------------------------------------------------------------- the Seekers
@A.register
class HollowSeek(HollowAction):
    """A Seeker's trip: out along its mission's bearing over the land, looking - every town that comes into its sight
    (a clear line from where it stands to the town's roofs) is the hive's to know, whichever comes first - keeping
    clear of people; home when the trip's time is up."""
    name = "hollow_seek"
    label = "scouting the land"
    mask_label = "walking"
    group = "travel"

    def begin(self, npc, ctx):
        self.m = mission_of(self.hive, npc)
        if self.m is None or self.m.get("kind") != "seek":
            return False
        self.look_t = 0.0
        self.shy_t = 0.0
        self.leg = None
        return self._leg(npc, ctx)

    def _leg(self, npc, ctx):
        m = self.m
        now = ctx.now()
        if m.get("state") == "out" and now < float(m.get("out_until", m.get("until", now))):
            ang = float(m.get("dir", 0.0))
            for turn in (0.0, 0.7, -0.7, 1.4, -1.4):
                a = ang + turn
                x = npc.pos[0] + math.cos(a) * 40.0
                z = npc.pos[2] + math.sin(a) * 40.0
                if town_ok(ctx, npc, (x, 0, z)):
                    break                           # (not into a town's streets by day: round it)
            size = getattr(getattr(ctx.s, "wm", None), "size", None)
            if size:
                x = clamp(x, 8, size - 8)
                z = clamp(z, 8, size - 8)
            self.leg = "out"
            return self.far_go(npc, ctx, ground_cell(ctx, x, z, y_ref=npc.pos[1]), near=3.0)
        if m.get("state") != "back":
            m["state"] = "back"
        self.leg = "back"
        return self.far_go(npc, ctx, home_cell(self.hive, npc), near=2.0)

    def step(self, npc, ctx, dt):
        self.t += dt
        self.look_t -= dt
        if self.look_t <= 0:
            self.look_t = 2.5
            look_for_towns(self.H, ctx, self.hive, npc)
        if self.shy_t > 0:
            self.shy_t -= dt
            self.stand(npc)
            return "run"
        if self.leg == "out" and self._people(npc, ctx):
            self.shy_t = random.uniform(2.0, 4.0)  # someone about: stand still and let them pass (or turn aside)
            self.m["dir"] = round(float(self.m.get("dir", 0.0)) + random.uniform(-0.6, 0.6), 3)
            self.mover = None
            return "run"
        r = self.far_step(npc, ctx, dt)
        if r in ("arrived", "stuck"):
            if self.leg == "back" and r == "arrived":
                mission_home(self.H, ctx, self.hive, npc)
                return "done"
            if not self._leg(npc, ctx):
                return "fail"
        return "done" if self.t > 600.0 else "run"

    def _people(self, npc, ctx):
        """Anyone free about (not of the hive, not its stock) close enough to see it."""
        if self.H.inside(self.hive, npc.pos):
            return False
        for pc in getattr(npc, "percepts", None) or ():
            if pc.get("kind") == "person" and pc.get("dist", 99) < 24.0 and not pc.get("hollow") and pc.get("mask") is None \
                    and not pc.get("taken") and not pc.get("held"):
                return True
        return False


def look_for_towns(H, ctx, hive, n):
    """Every town in sight from where the unit stands (its edge within reach of the eye by the day's light, and a clear
    line from the eye to its roofs) is learned - whichever comes first."""
    known = hive.get("known") or {}
    rng_k = max(0.35, daylight(ctx))
    eye = (n.pos[0], n.pos[1] + 1.7, n.pos[2])
    lm = None
    found = []
    for t in ctx.s.towns:
        if t.get("destroyed") or t["id"] in known:
            continue
        d = hd((t["x"], 0, t["z"]), n.pos)
        if d - float(t.get("r", 40)) > SEE_TOWN * rng_k:
            continue
        seen = False
        roof_y = float(t.get("h", n.pos[1])) + 7.0
        if d < 72.0:
            # near enough that the blocks themselves are about: its roofs, past whatever stands between
            r = float(t.get("r", 40))
            for ox, oz in ((0.0, 0.0), (0.35, 0.0), (-0.35, 0.0), (0.0, 0.35), (0.0, -0.35)):
                tgt = (t["x"] + ox * r, roof_y, t["z"] + oz * r)
                if P.raycast_visibility(ctx.world, eye, tgt) > 0.2:
                    seen = True
                    break
        else:
            try:
                from ..ai import routes as R
                from ..ai import landscape as Ls
                lm = lm or R.landmap(ctx.s.wm)
                seen = Ls.line_of_sight(lm, eye[0], eye[1], eye[2], t["x"], roof_y, t["z"], skip_end=float(t.get("r", 40)) * 0.6)
            except Exception:
                seen = False
        if seen:
            if H.learn_town(hive, t, how="seeker", by=n.id):
                found.append(t)
    for t in found:
        n.mind.think(ctx.now(), "%s. Roofs. Vessels. The hive will know of it." % t.get("name", "A town"))
    return found


# ---------------------------------------------------------------------- the Reapers' night work
@A.register
class HollowStalk(HollowAction):
    """A Reaper's raid at a town's edge, by night: prowl the dark along the edge; a woman alone (nobody else who could
    see her within ALONE_R) is followed from behind - frozen still whenever anyone looks its way (a Stalker's cloak
    thickening as it keeps still) - and stunned with the lash; then she is the hive's, on the tether, slung."""
    name = "hollow_stalk"
    label = "hunting"
    mask_label = "walking"
    group = "work"
    interruptible = False

    def begin(self, npc, ctx):
        self.t_ = self.H.town(self.kw.get("tid"))
        if self.t_ is None or not night(ctx):
            return False
        self.phase = "prowl"
        self.tid = None
        self.check_t = 0.0
        self.freeze = 0.0
        self.cool = 0.0
        self.give_up = {}
        self.stalker = hv(npc).get("variant") == "stalker"
        self.conceal = clamp(float((hv(npc).get("drives") or {}).get("conceal", 0.7)))
        return self._prowl(npc, ctx)

    def _prowl(self, npc, ctx):
        """A dark spot along its stretch of the town's edge (the darkest of a few, a short walk either way)."""
        t = self.t_
        best = None
        w = ctx.world
        a0 = math.atan2(npc.pos[2] - t["z"], npc.pos[0] - t["x"])
        span = min(math.pi, 32.0 / max(10.0, float(t.get("r", 40))))
        for _ in range(4):
            ang = a0 + random.uniform(-span, span)
            c = town_edge(ctx, self.hive, t, k=random.uniform(0.8, 1.05), ang=ang)
            lt = P.light_at(w, centre(c), daylight(ctx), getattr(ctx, "light_cache", None))
            sc = lt + hd(centre(c), npc.pos) / 400.0
            if best is None or sc < best[0]:
                best = (sc, c)
        self.prowl_to = best[1]
        return self.far_go(npc, ctx, best[1], near=2.0)

    def stop(self, npc, ctx):
        if getattr(self, "H", None) is not None and getattr(self, "tid", None):
            unclaim(self.H, self.tid, npc.id)
        hv(npc)["cloak"] = 0.0
        super().stop(npc, ctx)

    def step(self, npc, ctx, dt):
        self.t += dt
        if not night(ctx) and self.phase == "prowl":
            return "done"                           # dawn: it draws back (the mind takes it out of the town's sight)
        self.check_t -= dt
        moving = False
        if self.freeze > 0:
            self.freeze -= dt
            self.stand(npc)
            npc.crouch = True
            self._cloak(npc, dt, still=True, seen=True)
            return "run"
        if self.phase == "prowl":
            if self.check_t <= 0:
                self.check_t = 0.6
                her = self._pick(npc, ctx)
                if her is not None:
                    self.tid = her.id
                    claim(self.H, her.id, npc.id, ctx.now())
                    self.phase = "stalk"
                    self.repath = 0.0
                    return "run"
            r = self.far_step(npc, ctx, dt, speed=npc.walk_speed() * 0.8)
            moving = r == "moving"
            if r in ("arrived", "stuck"):
                if not self._prowl(npc, ctx):
                    return "fail"
            self._cloak(npc, dt, still=not moving, slow=True)
            return "done" if self.t > 600.0 else "run"
        her = ctx.active.get(self.tid)
        if her is None or not self._target_ok(her):
            self._drop()
            return "run"
        if her.body.unconscious:
            return self._take(npc, ctx, her)
        if self.check_t <= 0:
            self.check_t = 0.4
            if not self._alone(ctx, her, npc):
                self._drop()                        # someone else about now: not this one, not now
                return "run"
            o = looked_at(ctx, npc, cloak=float(hv(npc).get("cloak", 0.0)), k=0.35 - 0.2 * self.conceal)
            if o is not None and hd(o.pos, npc.pos) > 2.5:
                self.freeze = random.uniform(1.2, 2.4) * (0.6 + self.conceal)   # someone looks this way: hold still
                self.mover = None
                return "run"
        tp = list(her.pos)
        d = hd(tp, npc.pos)
        if d <= LASH_REACH * 0.9:
            self.mover = None
            self.stand(npc)
            self.face(npc, tp)
            npc.crouch = False
            self.cool -= dt
            if self.cool <= 0:
                down, cool = stun(ctx, npc, her, lash=True)
                self.cool = max(0.6, float(cool or 1.0))
                hv(npc)["cloak"] = 0.0
                if down:
                    return self._take(npc, ctx, her)
            return "run"
        # from behind her: a point a pace back along the way she faces
        fx_, fz_ = -math.sin(her.yaw), -math.cos(her.yaw)
        behind = [tp[0] - fx_ * 1.4, tp[1], tp[2] - fz_ * 1.4]
        goal = behind if d > 3.0 else tp
        self.repath -= dt
        if (self.mover is None and self.search is None) or self.repath <= 0:
            self.repath = 0.7
            if not self.route(npc, ctx, feet(goal), near=1.0, run=her.anim == "run", max_nodes=1500):
                self._drop()
                return "run"
        npc.crouch = d < 10.0 and her.anim != "run"
        self.walk(npc, ctx, dt, run=her.anim == "run")
        self._cloak(npc, dt, still=False, slow=npc.crouch)
        if self.t > 600.0:
            return "fail"
        return "run"

    def _target_ok(self, her):
        return (her.alive and not is_hollow(her) and takeable(her) and not her.d.get("taken")
                and not her.d.get("ahold") and not her.d.get("tether") and not her.d.get("display") and not her.sleeping)

    def _drop(self):
        if self.tid:
            self.give_up[self.tid] = self.t
            unclaim(self.H, self.tid, getattr(self, "_me", None))
        self.tid = None
        self.phase = "prowl"
        self.mover = None
        self.search = None

    def _alone(self, ctx, her, npc):
        return not watchers(ctx, her.pos, exclude=(her.id, npc.id), r=ALONE_R)

    def _pick(self, npc, ctx):
        """A woman alone, in view: the nearest that nobody else could see."""
        self._me = npc.id
        best = None
        for pc in getattr(npc, "percepts", None) or ():
            if pc.get("kind") != "person" or pc.get("player") or pc.get("hollow") or pc.get("mask") is not None:
                continue
            o = ctx.active.get(pc.get("id"))
            if o is None or not self._target_ok(o):
                continue
            if self.t - self.give_up.get(o.id, -1e9) < 40.0 or claimed(self.H, o.id, npc.id, ctx.now()):
                continue
            d = pc.get("dist", 99.0)
            if d > 40.0 or not self._alone(ctx, o, npc):
                continue
            if best is None or d < best[0]:
                best = (d, o)
        return best[1] if best else None

    def _take(self, npc, ctx, her):
        H = self.H
        if not take(H, ctx, npc, her, "raid"):
            self._drop()
            return "run"
        tether(H, her, npc.id, sling=True)
        hv(npc)["lead"] = {"id": her.id, "to": "home", "t": round(ctx.now(), 1)}
        try:
            ctx.witness(list(her.pos), "kidnapping", npc.id, her.id)
        except Exception:
            errors.report("the Hollow: witnesses", who=npc.id)
        mission_state(ctx, self.hive, npc, "back", cargo=her.id)
        hv(npc)["cloak"] = 0.0
        think(npc, ctx)
        return "done"

    def _cloak(self, npc, dt, still=False, slow=False, seen=False):
        """A Stalker thickens its cloak while it keeps still (or creeps) unseen in the dark (looked at, it holds what it
        has); moving fast or striking thins it at once."""
        if not self.stalker:
            return
        h = hv(npc)
        cl = float(h.get("cloak", 0.0) or 0.0)
        if night(self.H.s.npcs) and (still or slow):
            if not seen:
                cl = min(0.85, cl + dt * (0.25 if still else 0.1))
        else:
            cl = max(0.0, cl - dt * 0.8)
        h["cloak"] = round(cl, 3)



# ---------------------------------------------------------------------- the Masks
@A.register
class HollowMingle(HollowAction):
    """A Mask living in a town as the stranger it pretends to be: walking the streets, standing about, a word with
    whoever passes (it never eats and never sleeps - the town may notice; that is the town watch's business)."""
    name = "hollow_mingle"
    label = "passing among them"
    mask_label = "taking a stroll"
    group = "social"

    def begin(self, npc, ctx):
        self.t_ = self.H.town(self.kw.get("tid")) or town_at(ctx, npc.pos)
        if self.t_ is None:
            return False
        self.label = "taking a stroll" if masked(npc) else type(self).label
        t = self.t_
        self.word_t = random.uniform(4.0, 12.0)
        self.stay = random.uniform(10.0, 30.0)
        for _ in range(6):
            ang = random.uniform(0, math.tau)
            r = float(t.get("r", 40)) * random.uniform(0.1, 0.7)
            c = nav.nearest_standable(ctx.world, int(t["x"] + math.cos(ang) * r), int(npc.pos[1]), int(t["z"] + math.sin(ang) * r), 4)
            if c and ctx.privacy_ok(npc, c) and self.route(npc, ctx, c, near=1.5, max_nodes=2500):
                return True
        self.phase = "stay"
        return True

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.phase == "go":
            r = self.walk(npc, ctx, dt)
            if r in ("arrived", "stuck"):
                self.phase = "stay"
                self.label = "waiting about" if masked(npc) else self.label
            return "run" if self.t < 120.0 else "done"
        self.stand(npc)
        self.glance(npc, dt, 0.5)
        self.word_t -= dt
        if self.word_t <= 0:
            self.word_t = random.uniform(25.0, 60.0)
            o = self._passer(npc, ctx)
            if o is not None:
                npc.look = ("ent", o.id)
                speak(ctx, npc, "mask_greet" if random.random() < 0.5 else "mask_small_talk")
        self.stay -= dt
        return "done" if self.stay <= 0 else "run"

    def _passer(self, npc, ctx):
        for pc in getattr(npc, "percepts", None) or ():
            if pc.get("kind") == "person" and not pc.get("player") and pc.get("dist", 99) < 4.0 and not pc.get("hollow") \
                    and pc.get("mask") is None:
                o = ctx.active.get(pc.get("id"))
                if o is not None and o.alive and not o.sleeping:
                    return o
        return None


REFUSE = ["No - I'm sorry. Find someone else.", "I can't. Not now, not at this hour.", "No. I don't know you.",
          "I'd rather not. Ask at the inn.", "No, thank you. I should get home."]
ACCEPT = ["All right - show me. Quickly.", "Where? Take me there.", "Of course. Lead the way.", "Gods - yes. Show me where.",
          "Show me, then. But not far."]


def willingness(H, ctx, mask, her, kind, voice=False):
    """Whether she goes with the stranger is hers to decide: her kindness, curiosity and trust of strangers against her
    fear, the hour, how alert her town is and how odd the stranger seems (its tells, what she makes of it) - and in a
    factory hive how well it has her town's words (the Lexicon Well: + 0.1 x study.lexicon of that town)."""
    tags = her.tags
    rel = her.mind.rel.get(mask.id) or {}
    trust = float(rel.get("trust", 0.3))
    like = float(rel.get("like", 0.0))
    fear = float(her.mind.emotions.get("fear", 0.0))
    tell = 1.0 - float((hv(mask).get("mask") or {}).get("integrity", 1.0))
    alert = 0.0
    t = town_at(ctx, her.pos)
    try:
        if t is not None and H.watch is not None:
            alert = float(H.watch.alert(t["id"]))
    except Exception:
        alert = 0.0
    h = ctx.s.clock.hour
    late = 0.1 if 17.0 <= h < 21.0 else (-0.15 if (h >= 23.0 or h < 5.0) else 0.0)
    w = 0.12 + tags.get("kind", 0.0) * 0.35 + tags.get("curious", 0.0) * 0.2 + (trust - 0.3) * 0.6 + like * 0.3 + late
    if kind == "injured":
        w += tags.get("kind", 0.0) * 0.35 + tags.get("brave", 0.0) * 0.1
    elif kind == "curious":
        w += tags.get("curious", 0.0) * 0.35 + tags.get("adventurous", 0.0) * 0.25
    elif kind == "kin":
        w += 0.3 + (0.3 if voice else 0.0)
    elif kind == "trade":
        w += tags.get("greedy", 0.0) * 0.35
    w -= fear * 0.5 + alert * 0.6 + tell * 0.6 + tags.get("cautious", 0.0) * 0.3 + tags.get("anxious", 0.0) * 0.15
    w -= suspicion(her, mask.id) * 0.8
    hive = hive_of(H, mask)
    if t is not None and hive is not None:
        from . import economy as ECO
        w += 0.1 * ECO.study(hive, "lexicon", str(t["id"]))     # (0 in a hive of generator 1)
    return clamp(w)


def suspicion(o, aid):
    """How far o already distrusts this Mask, 0..1 - the town watch keeps it look by look: o.d["hw"]["susp"][aid] =
    [s, t, seen, flags]."""
    try:
        e = ((o.d.get("hw") or {}).get("susp") or {}).get(aid)
        return clamp(float(e[0])) if isinstance(e, (list, tuple)) and e else 0.0
    except (TypeError, ValueError, AttributeError):
        return 0.0


@A.register
class HollowLure(HollowAction):
    """A Mask's lure: up to her with a story fitted to her - a sister hurt on the north road, something glowing by the
    old quarry, a message from someone she loves (in that one's own stolen voice, when the hive has it) - and the choice
    is hers.  If she comes it walks her out past the town's edge, out of everyone's sight, and turns: the mask slips,
    she is stung senseless and the hive's.  If she will not it says so politely, perhaps asks again, and goes."""
    name = "hollow_lure"
    label = "luring a specimen"
    mask_label = "talking with someone"
    group = "social"
    interruptible = False

    def begin(self, npc, ctx):
        self.tid = self.kw.get("target")
        her = ctx.active.get(self.tid)
        self.t_ = self.H.town(self.kw.get("tid")) or town_at(ctx, npc.pos)
        if her is None or self.t_ is None or not self._ok(her) or not masked(npc):
            return False
        if claimed(self.H, her.id, npc.id, ctx.now()):
            return False
        claim(self.H, her.id, npc.id, ctx.now())
        self.phase = "approach"
        self.say_t = 0.0
        self.asked = 0
        self.repath = 0.0
        self.lure = None
        if following(ctx, her, npc):
            # she is with it already (it was called away a moment - a blow, a word): on out of the town with her
            self.lure = ("injured", {}, False)
            self.phase = "lead"
            self.lag = 0.0
            hv(npc)["lure"] = {"id": her.id, "t": round(ctx.now(), 1)}
            return self._spot(npc, ctx)
        return True

    def stop(self, npc, ctx):
        if getattr(self, "H", None) is not None and getattr(self, "tid", None):
            unclaim(self.H, self.tid, npc.id)
            her = ctx.active.get(self.tid)
            if her is not None and not her.d.get("taken") and following(ctx, her, npc) and getattr(self, "phase", "") != "lead":
                br = ctx.brains.get(her.id)
                if br is not None:
                    br.finish(ctx, interrupted=True)   # (it gave up on her: she stops following it)
        h = hv(npc)
        if (h.get("lure") or {}).get("id") == getattr(self, "tid", None):
            h.pop("lure", None)
        super().stop(npc, ctx)

    def _ok(self, her):
        return (her.alive and not is_hollow(her) and takeable(her) and not her.d.get("taken")
                and not her.d.get("ahold") and not her.d.get("tether") and not her.d.get("display") and not her.sleeping
                and not her.body.unconscious)

    def step(self, npc, ctx, dt):
        self.t += dt
        her = ctx.active.get(self.tid)
        if her is None or not her.alive:
            return "fail"
        if self.phase == "turn":
            return self._turn(npc, ctx, dt, her)
        if not masked(npc):
            br = ctx.brains.get(her.id)             # its face came away (torn, spent): no stranger's story now -
            if br is not None and following(ctx, her, npc):
                br.finish(ctx, interrupted=True)    # and she follows what it is no further
            return "fail"
        if not self._ok(her):
            return "fail"
        if self.phase == "approach":
            return self._approach(npc, ctx, dt, her)
        if self.phase == "talk":
            return self._talk(npc, ctx, dt, her)
        if self.phase == "lead":
            return self._lead(npc, ctx, dt, her)
        return "fail"

    def _approach(self, npc, ctx, dt, her):
        d = hd(her.pos, npc.pos)
        if d <= 2.2:
            self.mover = None
            self.stand(npc)
            self.phase = "talk"
            self.say_t = 0.0
            self.step_ = 0
            br = ctx.brains.get(her.id)
            if br is not None:
                br.switch(A.Idle(dur=10.0), ctx)    # she stops to hear him out
            her.look = ("ent", npc.id)
            return "run"
        self.repath -= dt
        if (self.mover is None and self.search is None) or self.repath <= 0:
            self.repath = 1.2
            if not self.route(npc, ctx, feet(her.pos), near=1.8, max_nodes=2000):
                return "fail"
        self.walk(npc, ctx, dt)
        return "fail" if self.t > 60.0 else "run"

    def _fit(self, ctx, her):
        """The story fitted to her: a lure the hive keeps (hive["lures"]: the memory loom read out whom its captives love,
        the echo cistern kept their voices) - someone she loves who is the hive's now, by name, or in that one's own
        stolen voice; else what she is: kind -> someone hurt, curious -> something strange, greedy -> a bargain.
        (kind, words for the line, voice)."""
        lures = self.hive.get("lures") or {}
        cands = []
        own = lures.get(her.id)                     # (kept for her by name)
        if isinstance(own, dict):
            cands.append(own)
        cands += [lr for k, lr in lures.items() if k != her.id and isinstance(lr, dict)]
        best = None
        for lr in cands:
            kin_of = lr.get("kin_of")
            if not kin_of or kin_of == her.id:
                continue
            r = her.mind.rel.get(kin_of) or {}
            if not (r.get("kin") or r.get("like", 0.0) > 0.4 or "love" in (r.get("tags") or ())):
                continue
            # (hive["lures"] is keyed by the woman a lure is for, and its "name" is hers - dev_memory.read_kin: the one she
            # loves, whom the hive has, is kin_of)
            if kin_of not in self.H.s.npcs.index:
                continue
            name = str(self.H.name_of(kin_of) or "").split(" ")[0]
            if not name:
                continue
            kin = r.get("kin")
            if lr.get("voice"):
                # her own kin's voice calling her from the dark, as that one would call her
                words = {"kin": name, "rel": {"child": "Mother", "spouse": "Love"}.get(kin) or her.d.get("first") or None}
            else:
                who = {"child": "your daughter", "mother": "your mother", "spouse": "your wife"}.get(kin, "your friend")
                words = {"kin": "%s %s" % (who, name)}
            if best is None or (lr.get("voice") and not best[2]):
                best = ("kin", words, bool(lr.get("voice")))
        if best is not None:
            return best
        tags = her.tags
        opts = [("injured", tags.get("kind", 0.0) + 0.2), ("curious", tags.get("curious", 0.0) + tags.get("adventurous", 0.0) * 0.5 + 0.1),
                ("trade", tags.get("greedy", 0.0) * 0.8)]
        k = max(opts, key=lambda kv: kv[1] + random.uniform(0, 0.15))[0]
        return (k, {}, False)

    def _talk(self, npc, ctx, dt, her):
        self.stand(npc)
        self.face(npc, her.pos)
        npc.look = ("ent", her.id)
        her.look = ("ent", npc.id)
        if hd(her.pos, npc.pos) > 5.0:
            return "fail"                           # she walked off
        self.say_t -= dt
        if self.say_t > 0:
            return "run"
        if self.step_ == 0:
            speak(ctx, npc, "mask_greet")
            self.say_t = 2.2
            self.step_ = 1
            return "run"
        if self.step_ == 1:
            self.lure = self._fit(ctx, her)
            kind, words, voice = self.lure
            key = {"injured": "mask_lure_injured", "curious": "mask_lure_curious", "kin": "mask_lure_voice" if voice else "mask_lure_kin",
                   "trade": "mask_lure_trade"}[kind]
            speak(ctx, npc, key, **(words or {}))
            self.say_t = 2.5
            self.step_ = 2
            return "run"
        if self.step_ == 2:
            kind, words, voice = self.lure
            w = willingness(self.H, ctx, npc, her, kind, voice) - 0.15 * self.asked
            if random.random() < w:
                ctx.say(her, random.choice(ACCEPT))
                speak(ctx, npc, "mask_accept")
                br = ctx.brains.get(her.id)
                if br is None or not br.switch(A.Follow(target=npc.id, dist=2.2, until=480.0), ctx):
                    return "fail"
                hv(npc)["lure"] = {"id": her.id, "t": round(ctx.now(), 1)}
                self.phase = "lead"
                self.spot = None
                self.lag = 0.0
                return "run" if self._spot(npc, ctx) else "fail"
            ctx.say(her, random.choice(REFUSE))
            if self.asked == 0 and hv(npc).get("drives", {}).get("acquire", 0.5) > 0.6 and random.random() < 0.5:
                self.asked = 1
                self.say_t = 1.8
                self.step_ = 3
                return "run"
            self._refused(npc, ctx, her)
            return "done"
        if self.step_ == 3:
            speak(ctx, npc, "mask_insist")
            self.say_t = 2.4
            self.step_ = 2
            return "run"
        return "fail"

    def _refused(self, npc, ctx, her):
        speak(ctx, npc, "mask_refused")
        h = hv(npc)
        ref = h.setdefault("refused", {})
        ref[her.id] = round(ctx.now(), 1)
        if len(ref) > 16:
            for k in sorted(ref, key=ref.get)[:6]:
                ref.pop(k, None)
        h["lure_next"] = round(next_evening(ctx), 1)   # someone else - another evening

    def _spot(self, npc, ctx, away=None):
        """Out past the edge, on the hive's side: where it turns - or, someone still in sight of her, farther out and
        round away from them."""
        t = self.t_
        r = max(10.0, float(t.get("r", 40)))
        if away is None:
            ang = math.atan2(self.hive["z"] - t["z"], self.hive["x"] - t["x"]) + random.uniform(-0.5, 0.5)
            k = random.uniform(1.25, 1.45)
        else:
            a_me = math.atan2(npc.pos[2] - t["z"], npc.pos[0] - t["x"])
            a_w = math.atan2(away[2] - t["z"], away[0] - t["x"])
            side = 1.0 if ((a_me - a_w + math.pi) % math.tau - math.pi) >= 0 else -1.0
            ang = a_me + side * random.uniform(12.0, 24.0) / r
            k = min(2.0, hd(npc.pos, (t["x"], 0.0, t["z"])) / r + 0.2)
        c = town_edge(ctx, self.hive, t, k=k, ang=ang)
        self.spot = c
        return self.far_go(npc, ctx, c, near=2.0)

    def _not_tonight(self, npc, ctx, her):
        """Never out of everyone's sight with her - a friend who would not leave her side, no way out past the edge: it says
        a word, she turns back, and it is an evening before it asks again."""
        br = ctx.brains.get(her.id)
        if br is not None and following(ctx, her, npc):
            br.finish(ctx, interrupted=True)
        speak(ctx, npc, "mask_refused")
        hv(npc)["lure_next"] = round(next_evening(ctx), 1)
        return "done"

    def _lead(self, npc, ctx, dt, her):
        br = ctx.brains.get(her.id)
        if self.t > 360.0:
            return self._not_tonight(npc, ctx, her)
        if not following(ctx, her, npc):
            # she changed her mind on the way (it coaxes her on, a time or two)
            if self.asked < 3 and hd(her.pos, npc.pos) < 6.0:
                self.asked += 1
                speak(ctx, npc, "mask_insist")
                if random.random() < willingness(self.H, ctx, npc, her, (self.lure or ("injured",))[0]) - 0.2 and br is not None:
                    br.switch(A.Follow(target=npc.id, dist=2.2, until=480.0), ctx)
                    return "run"
            self._refused(npc, ctx, her)
            return "done"
        d = hd(her.pos, npc.pos)
        if d > 6.0:
            self.stand(npc)                         # she lags: it waits, patient
            self.lag += dt
            return self._not_tonight(npc, ctx, her) if self.lag > 40.0 else "run"
        self.lag = 0.0
        r = self.far_step(npc, ctx, dt, speed=npc.walk_speed() * 0.9)
        if r == "stuck":
            self.tries = getattr(self, "tries", 0) + 1
            if self.tries > 6:
                return self._not_tonight(npc, ctx, her)
            self._spot(npc, ctx)                    # (no way there: another spot out past the edge)
            return "run"
        if r == "arrived" or (self.t > 30.0 and town_at(ctx, npc.pos) is None and self._hidden(npc, ctx, her)):
            if d > 3.0:
                return "run"
            seen_by = self._seen_by(npc, ctx, her)
            if seen_by:
                self.tries = getattr(self, "tries", 0) + 1
                if self.tries > 6:
                    return self._not_tonight(npc, ctx, her)     # (never out of everyone's sight)
                self._spot(npc, ctx, away=seen_by[0].pos)   # someone could still see: farther, away from them
                return "run"
            self.phase = "turn"
            self.turn_t = 0.0
            self.stand(npc)
            return "run"
        return "run"

    def _seen_by(self, npc, ctx, her):
        conceal = clamp(float((hv(npc).get("drives") or {}).get("conceal", 1.0)))
        return watchers(ctx, her.pos, exclude=(npc.id, her.id), r=16.0 + 10.0 * conceal)

    def _hidden(self, npc, ctx, her):
        return not self._seen_by(npc, ctx, her)

    def _turn(self, npc, ctx, dt, her):
        """Out of sight: the mask slips; she understands; the sting."""
        if is_hollow(her) or not takeable(her):
            return "fail"                           # (the hard rule, checked again before the sting)
        self.stand(npc)
        self.face(npc, her.pos)
        self.turn_t += dt
        if self.turn_t < dt * 1.5:
            speak(ctx, npc, "mask_slip")
            br = ctx.brains.get(her.id)
            if br is not None:
                br.switch(A.Idle(dur=4.0), ctx)
            her.look = ("ent", npc.id)
            return "run"
        if self.turn_t > 1.6 and not getattr(self, "spoke", False):
            self.spoke = True
            s = line(ctx, "taken_lure_turn", her, table="captive_lines")
            if s:
                ctx.say(her, s)
        if self.turn_t < 2.8:
            return "run"
        if hd(her.pos, npc.pos) > REACH + 0.6:
            if self.turn_t > 6.0:
                return "fail"                       # she ran
            self.repath -= dt
            if (self.mover is None and self.search is None) or self.repath <= 0:
                self.repath = 0.6
                self.route(npc, ctx, feet(her.pos), near=1.0, run=True, max_nodes=600)
            self.walk(npc, ctx, dt, run=True)
            return "run"
        down, _ = stun(ctx, npc, her, lash=False)
        if not down:
            return "run"
        H = self.H
        if not take(H, ctx, npc, her, "lure"):
            return "fail"
        tether(H, her, npc.id, sling=True)
        hv(npc)["lead"] = {"id": her.id, "to": "home", "t": round(ctx.now(), 1)}
        hv(npc).pop("lure", None)
        mission_state(ctx, self.hive, npc, "back", cargo=her.id)
        think(npc, ctx, "mask")
        return "done"


def following(ctx, her, npc):
    """Is she walking after it (her Follow, started when she agreed)?"""
    br = ctx.brains.get(her.id)
    cur = br.current if br is not None else None
    return isinstance(cur, A.Follow) and cur.kw.get("target") == npc.id


def next_evening(ctx):
    """The clock time of the next evening's start (17:00), at least a few game hours off."""
    ahead = (17.0 - ctx.s.clock.hour) % 24.0
    if ahead < 6.0:
        ahead += 24.0
    return ctx.now() + ahead * GAME_HOUR


# ---------------------------------------------------------------------- answering an alarm
@A.register
class HollowConverge(HollowAction):
    """Answer an alarm: to the place (a cage broken, a captive freed, a screech), and look about.  kw: pos; by, who
    raised it or made the noise, when known (unused here: hooks.forget_player ends an answer to the player's in creative
    mode)."""
    name = "hollow_converge"
    label = "answering the alarm"
    mask_label = "hurrying"
    group = "safety"

    def begin(self, npc, ctx):
        p = self.kw.get("pos")
        if not p:
            return False
        c = nav.nearest_standable(ctx.world, int(math.floor(p[0])), int(math.floor(p[1])), int(math.floor(p[2])), 3)
        if c is None:
            return False
        self.look_ = 0.0
        if hd(npc.pos, centre(c)) <= 3.0:
            self.phase = "look"
            return True
        return self.route(npc, ctx, c, near=2.5, run=True, max_nodes=4000)

    def step(self, npc, ctx, dt):
        self.t += dt
        if self.phase == "go":
            r = self.walk(npc, ctx, dt, run=True)
            if r == "arrived":
                self.phase = "look"
            elif r == "stuck" or self.over(60.0):
                return "fail"
            return "run"
        self.stand(npc)
        npc.anim = "look_around"
        self.glance(npc, dt, 1.0)
        self.look_ += dt
        return "done" if self.look_ > 4.0 else "run"


# ---------------------------------------------------------------------- aboard
@A.register
class HollowCrew(HollowAction):
    """One of a ship's crew aboard it (ufo.py moves it, normally out of the world): it does nothing of its own."""
    name = "hollow_crew"
    label = "crewing the harrow-ship"
    mask_label = "waiting"
    group = "work"
    interruptible = False

    def step(self, npc, ctx, dt):
        self.t += dt
        npc.vel[0] = npc.vel[2] = 0.0
        task = hv(npc).get("task") or {}
        return "run" if task.get("k") in ("crew", "ufo") and self.t < 300.0 else "done"


@A.register
class HollowBoard(HollowAction):
    """Back aboard its harrow-ship (ufo.py tells its crew to "board"): to the ship where it rests - on the pad, or set
    down in the field - and wait beside it; the ship takes it in (out of the world) once it is close."""
    name = "hollow_board"
    label = "boarding the harrow-ship"
    mask_label = "hurrying off"
    group = "travel"

    def begin(self, npc, ctx):
        self.u = ship_of(self.H, self.kw.get("ufo"))
        if self.u is None:
            return False
        if self._close(npc):
            self.phase = "wait"
            return True
        return self.far_go(npc, ctx, ship_spot(ctx, self.u), near=1.5, run=True)

    def _close(self, npc):
        p = self.u.get("pos") or npc.pos
        return math.hypot(npc.pos[0] - p[0], npc.pos[2] - p[2]) <= SHIP_R

    def step(self, npc, ctx, dt):
        self.t += dt
        task = hv(npc).get("task") or {}
        if task.get("k") not in ("board", "fetch") or task.get("ufo") != self.u.get("id") or self.t > 120.0:
            return "done"                           # (aboard - out of the world - or left behind: its own way home)
        if self.phase == "go":
            if self._close(npc):
                self.phase = "wait"
                return "run"
            r = self.far_step(npc, ctx, dt)
            if r == "stuck":
                return "fail"
            if r == "arrived":
                self.phase = "wait"
            return "run"
        self.stand(npc)
        self.glance(npc, dt)
        self.wait_t = getattr(self, "wait_t", 0.0) + dt
        if task.get("k") == "fetch" and self.wait_t > 8.0:
            return "done"                           # (the woman not brought out yet: think again - another try at her)
        return "run"
