"""The hive's gallery: its NPC Display Stands (docs/hollow.md "Hard rules", design 7.14 "the specimen gallery").

The blueprint sets display stands (display_stand blocks with display tiles) in a gallery hall; their cells are
hive["stands"].  The hive keeps a few of its rested captives on them, each hive with its own taste (aesthetic: slow
turns or a still sway, violet, green or cold-white fields, the scanning line always on, a veil, a low hum), each stand a
little different (variation).  Everything goes through the stand's own rules: settings are cleaned by display_cfg's
clean_cfg, the room round the stand and the pose envelope are the stand's to enforce, and the poses asked for are
neutral and still (arms in, legs together, the hips straight, no tilt).  A display hold is the stand's own
(n.d["display"]): the gallery's people are no device's and take no device capacity.

    aesthetic(hive) / variation(hive, cell)   the hive's cleaned settings, and one stand's
    stock(H, hive)                            orders for a Keeper or a Wright: a rested captive to an empty stand
    place(H, hive, n, cell, by)               carry one out (alien_mind): out of her device, into the stand's field
    study(H, hive, wright, cell)              a Wright adjusts a stand now and then, through the stand's own menus
    tidy(H, hive)                             someone no longer on a stand is loose in the hive again (stock runs it)

The player's panel and NPC menu free anyone on any stand, as for every stand: that is the rescue.
"""
import math
import random

from ..core import errors
from ..core.rng import clamp, hash64
from ..life.memory import GAME_DAY
from ..sim import display_cfg as DC
from ..world import blocks as B
from . import target_ok
from . import kindspec as KS

TASTES = (            # (name, field colours, energy colours)
    ("violet", ("#8a5cff", "#9b6dff", "#7d4fe8"), ("#c9b0ff", "#a884ff")),
    ("green", ("#5dff8a", "#3cf09e", "#62e8a6"), ("#a8ffc8", "#5dff8a")),
    ("cold", ("#dff4ff", "#e8f0ff", "#cfe6ff"), ("#f2f9ff", "#bfe0ff")),
)
NEAR_R = 120.0        # the gallery is stocked only while the player is this near (its people are in the world)
STUDY_GAP = 120.0     # clock seconds at least between two adjustments of one stand
ORDER_TTL = GAME_DAY  # a gallery order nobody carried out is dropped after this
STAND_F = B.S         # the blueprint's stands face south (local), toward the gallery's walk


def _key(cell):
    return "%d,%d,%d" % (int(cell[0]), int(cell[1]), int(cell[2]))


def _seed(hive):
    try:
        return int(hive.get("seed", 0) or 0)
    except (TypeError, ValueError):
        return 0


def _rng(hive, *salt):
    return random.Random(hash64(_seed(hive), "hollow:gallery", *salt))


def taste(hive):
    """The name of the hive's taste: violet, green or cold."""
    return TASTES[_rng(hive, "taste").randrange(len(TASTES))][0]


def facing(hive):
    """The compass degrees the hive's stands face in the world (display_cfg face: 0 north, 90 east)."""
    f = (STAND_F + int(hive.get("rot", 0) or 0)) & 3
    return float(f * 90)


def aesthetic(hive):
    """The hive's own settings for its specimens, cleaned by the stand's rules (display_cfg.clean_cfg)."""
    rng = _rng(hive, "taste")
    name, fields, colors = TASTES[rng.randrange(len(TASTES))]
    still = rng.random() < 0.3
    raw = {"rot": 0.0 if still else round(rng.uniform(3.0, 12.0), 1), "sway": round(rng.uniform(2.0, 8.0), 1) if still else 0.0,
           "face": facing(hive), "height": round(rng.uniform(0.45, 0.8), 2), "bob": round(rng.uniform(0.05, 0.25), 2),
           "tilt": 0.0, "arm": round(rng.uniform(0.08, 0.2), 3), "leg": round(rng.uniform(0.02, 0.08), 3),
           "hip": round(rng.uniform(2.0, 8.0), 1), "slack": round(rng.uniform(0.5, 0.8), 2), "waist": False,
           "cuffs": rng.choice(("ring", "band")), "color": rng.choice(colors), "field": rng.choice(fields),
           "glow": round(rng.uniform(0.35, 0.6), 2), "veil": round(rng.uniform(0.3, 0.65), 2),
           "pulse": round(rng.uniform(0.15, 0.4), 2), "sparks": round(rng.uniform(0.0, 0.2), 2),
           "hum": round(rng.uniform(0.1, 0.3), 2), "scan": True, "light": round(rng.uniform(0.3, 0.5), 2)}
    return DC.clean_cfg(raw)[0]


def variation(hive, cell):
    """One stand's settings: the hive's taste, a little different at each stand (cleaned again on the hive's)."""
    base = aesthetic(hive)
    rng = _rng(hive, "stand", _key(cell))
    raw = {}
    if base["rot"]:
        raw["rot"] = base["rot"] * rng.uniform(0.75, 1.25) * (-1.0 if rng.random() < 0.3 else 1.0)
    else:
        raw["sway"] = base["sway"] * rng.uniform(0.7, 1.3)
    raw["height"] = base["height"] + rng.uniform(-0.06, 0.06)
    raw["bob"] = base["bob"] * rng.uniform(0.7, 1.3)
    raw["veil"] = base["veil"] + rng.uniform(-0.08, 0.08)
    raw["glow"] = base["glow"] + rng.uniform(-0.06, 0.06)
    raw["pulse"] = base["pulse"] * rng.uniform(0.8, 1.2)
    raw["light"] = base["light"] + rng.uniform(-0.05, 0.05)
    return DC.clean_cfg(raw, base=base)[0]


def _rested(n):
    """Fit to be shown: not drained, strained, voiceless or leached (the registry's mark: kindspec.rested(med, ("show",))),
    awake and whole - and not failing (the vital floor's flag, or a body past a soft mark: devices.failing; a stand's
    field would only keep her so)."""
    med = n.d.get("med") or {}
    b = n.body
    try:
        from .devices import vital_level
        if n.d.get("failing") or vital_level(b)[0] >= 1:
            return False
        return KS.rested(med, ("show",)) and not b.unconscious and b.health() > 0.6
    except (TypeError, ValueError):
        return False


def stands(H, hive):
    """[(cell, occupant id or None)] of the hive's stands whose chunks are loaded."""
    ds = getattr(H.s, "displays", None)
    out = []
    for c in hive.get("stands") or ():
        cell = tuple(int(v) for v in c)
        t = ds.tile(cell) if ds is not None else None
        if t is not None:
            out.append((cell, t.get("occ")))
    return out


# ====================================================================== stocking
def tidy(H, hive):
    """Who is no longer on a stand (freed, let down) is loose in the hive again; gallery orders nobody carried out are
    dropped after a day."""
    mgr = H.s.npcs
    now = H.now()
    for nid in list(hive.get("captives") or ()):
        sm = mgr.index.get(nid)
        tk = (sm or {}).get("taken")
        if not isinstance(tk, dict) or tk.get("stage") != "gallery" or sm.get("display"):
            continue
        tk = dict(tk)
        tk["stage"] = "loose"
        tk.pop("stand", None)
        sm["taken"] = tk
        n = mgr.active.get(nid)
        if n is not None and isinstance(n.d.get("taken"), dict) and not n.d.get("display"):
            n.d["taken"]["stage"] = "loose"
            n.d["taken"].pop("stand", None)
    orders = hive.get("orders")
    if isinstance(orders, list):
        orders[:] = [o for o in orders if not (isinstance(o, dict) and str(o.get("to", "")).startswith("stand:")
                                               and now - float(o.get("t", now) or now) > ORDER_TTL)]


def stock(H, hive):
    """While the hive is in the world: for each empty stand, a rested captive in the world - from the hive's store (the
    registry's: kindspec.store_kinds - a stasis berth) or a pen, an adult woman, not crowned - and an order for a Keeper or a Wright to carry her there ({"id", "to": "stand:x,y,z",
    "why": "gallery", "t"} in hive["orders"]; alien_mind carries it out, then calls place).  Returns the new orders."""
    try:
        tidy(H, hive)
    except Exception:
        errors.report("the gallery: tidying", who=hive.get("id"))
    try:
        return _stock(H, hive)
    except Exception:
        errors.report("the gallery: stocking", who=hive.get("id"))
        return []


def _stock(H, hive):
    out = []
    s = H.s
    p = s.player
    ds = getattr(s, "displays", None)
    if ds is None or hive.get("dead") or math.hypot(hive["x"] - p.pos[0], hive["z"] - p.pos[2]) > NEAR_R:
        return out
    now = H.now()
    orders = hive.setdefault("orders", [])
    ids = {o.get("id") for o in orders if isinstance(o, dict)}
    tos = {o.get("to") for o in orders if isinstance(o, dict)}
    empty = []
    for c in hive.get("stands") or ():
        cell = tuple(int(v) for v in c)
        to = "stand:" + _key(cell)
        if to in tos:
            continue
        t = ds.tile(cell)
        if t is None or t.get("occ") or float(t.get("cool") or 0.0) > now:
            continue
        empty.append(to)
    if not empty:
        return out
    mgr = s.npcs
    from .devices import gen_of
    stores = KS.store_kinds(gen_of(hive))
    cands = []
    for nid in hive.get("captives") or ():
        n = mgr.active.get(nid)
        if n is None or nid in ids or not n.alive:
            continue
        d = n.d
        if d.get("display") or d.get("crown") or d.get("tether") or d.get("beam") or not target_ok(n.sex, n.age):
            continue
        ah = d.get("ahold")
        stage = (d.get("taken") or {}).get("stage")
        if not ((isinstance(ah, dict) and ah.get("kind") in stores) or (not ah and stage == "pen")):
            continue
        if _rested(n):
            cands.append(n)
    rng = _rng(hive, "stock", int(now // 60))
    rng.shuffle(cands)
    for to, n in zip(empty, cands):
        o = {"id": n.id, "to": to, "why": "gallery", "t": round(now, 1)}
        orders.append(o)
        out.append(o)
    return out


def place(H, hive, n, cell, by):
    """A Keeper or a Wright (`by`) puts a captive who is in the world on one of the hive's stands: out of her device (a
    transfer) and off any tether, into the stand's field with this stand's settings (DisplayStands.enter_active, which
    cleans them and checks the room).  (n, None), or (None, a short refusal) - she is put back if the stand refuses."""
    try:
        return _place(H, hive, n, cell, by)
    except Exception:
        errors.report("the gallery: a specimen placed", who=getattr(n, "id", None))
        return None, "error"


def _place(H, hive, n, cell, by):
    s = H.s
    ds = getattr(s, "displays", None)
    if ds is None:
        return None, "no stands"
    cell = tuple(int(v) for v in cell)
    if list(cell) not in [[int(v) for v in c] for c in hive.get("stands") or () if c]:
        return None, "not the hive's stand"
    if n is None or not n.alive or n.id not in s.npcs.active:
        return None, "not here"
    if not target_ok(n.sex, n.age):
        return None, "not an adult woman"            # docs/hollow.md, hard rules (the stand refuses a child itself too)
    if n.d.get("crown"):
        return None, "crowned"
    if n.d.get("display") or n.d.get("capsule"):
        return None, "held elsewhere"
    if not by or by == n.id:
        return None, "no captor"
    now = H.now()
    t = ds.tile(cell)
    if t is None:
        return None, "unloaded"
    if t.get("occ") or float(t.get("cool") or 0.0) > now:
        return None, "occupied"
    old = n.d.get("ahold")
    back = (old.get("dev"), old.get("slot")) if isinstance(old, dict) else None
    if old:
        H.devices.release(n, "transfer", by)
        if n.d.get("ahold"):
            return None, "still held"
    tk = n.d.get("taken") if isinstance(n.d.get("taken"), dict) else {}
    pen = H.pen_of(hive, tk.get("pen")) if tk.get("stage") == "pen" else None
    led = n.d.get("tether")
    if led:
        try:
            from . import holds as HOLDS
            HOLDS.tether_off(H, n, why="stand")
        except Exception:
            errors.report("the gallery: off the tether", who=n.id)
    n.d.pop("tether", None)
    n.d.pop("beam", None)
    got, why = ds.enter_active(n, cell, by, cfg=variation(hive, cell), how="hollow")
    if got is None:
        # the stand refused: back where she was - in her device, or on the tether that brought her
        if back and back[0]:
            H.devices.put(n, back[0], back[1], by, how="keeper", quiet=True)
        elif isinstance(led, dict) and led.get("by"):
            try:
                from . import holds as HOLDS
                HOLDS.tether_on(H, n, led["by"], sling=led.get("sling"))
            except Exception:
                errors.report("the gallery: back on the tether", who=n.id)
        return None, why or "refused"
    if pen is not None and n.id in (pen.get("occ") or []):
        pen["occ"].remove(n.id)
    if isinstance(n.d.get("taken"), dict):
        n.d["taken"]["stage"] = "gallery"
        n.d["taken"]["stand"] = list(cell)
    sm = s.npcs.index.get(n.id)
    if sm is not None:
        keep = {k: v for k, v in (sm.get("taken") or {}).items() if k in ("read", "voice")}
        keep.update({"hive": hive["id"], "stage": "gallery", "stand": list(cell)})
        sm["taken"] = keep
    hive.setdefault("gallery", {})[_key(cell)] = {"id": n.id, "by": by, "t": round(now, 1)}
    orders = hive.get("orders")
    if isinstance(orders, list):
        to = "stand:" + _key(cell)
        orders[:] = [o for o in orders if not (isinstance(o, dict) and (o.get("id") == n.id or o.get("to") == to))]
    H.log("%s was set on a stand in the gallery of %s." % (n.name, hive.get("name", "a hive")), hive.get("id"))
    return n, None


def study(H, hive, wright, cell):
    """A Wright studies a specimen and adjusts her stand - the scanning line on, a slower turn, the veil - through the
    stand's own settings (DisplayStands._apply_cfg: cleaned as the player's panel's are), now and then.  True when it
    changed something."""
    try:
        return _study(H, hive, wright, cell)
    except Exception:
        errors.report("the gallery: a stand studied", who=hive.get("id"))
        return False


def _study(H, hive, wright, cell):
    ds = getattr(H.s, "displays", None)
    by = getattr(wright, "id", wright)
    if ds is None or not by:
        return False
    cell = tuple(int(v) for v in cell)
    if list(cell) not in [[int(v) for v in c] for c in hive.get("stands") or () if c]:
        return False
    t = ds.tile(cell)
    if t is None:
        return False
    now = H.now()
    g = hive.setdefault("gallery", {}).setdefault(_key(cell), {})
    if now - float(g.get("studied", -1e9) or -1e9) < STUDY_GAP:
        return False
    g["studied"] = round(now, 1)
    cur = DC.clean_cfg(t.get("cfg"))[0]
    want = variation(hive, cell)
    rng = _rng(hive, "study", _key(cell), int(now // 60))
    patch = {"scan": True}
    rot, aim = float(cur["rot"]), float(want["rot"])
    if abs(rot) > abs(aim) + 0.5:
        patch["rot"] = round(rot * 0.7 + aim * 0.3, 1)                   # slower: toward the hive's own pace
    elif aim and abs(rot) < 0.5:
        patch["rot"] = round(aim * rng.uniform(0.85, 1.0), 1)
    patch["veil"] = round(clamp(float(want["veil"]) + rng.uniform(-0.08, 0.08)), 2)
    if rng.random() < 0.5:
        patch["light"] = round(clamp(float(want["light"]) + rng.uniform(-0.05, 0.05)), 2)
    return bool(ds._apply_cfg(cell, patch, True, by=by))
