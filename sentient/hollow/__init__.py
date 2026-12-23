"""The Hollow: an alien faction (docs/hollow.md).

A sterile biomechanical species whose machines run on lumen, a bioelectric substance their own bodies cannot make and
human bodies can.  Their hives grow out of the ground near human towns, out of sight; they abduct adult women, strip
them of every item they carry and keep them as stock in biomechanical devices (sentient/hollow/devices.py and the
dev_*.py modules), send infiltrators wearing grown faces into towns (alien_mind.py) and a harrow-ship through the
sky (ufo.py).  Everything is decided by the hive (manager.py) from what its units perceive and what it knows; the
human side (town_watch.py) learns only what people see, hear and are told.

Shared constants and small predicates live here so every module agrees on them.
"""

TARGET_SEX = "f"          # the Hollow take women ...
ADULT = 18.0              # ... and never anyone under eighteen (checked at every target choice and every device entry)
SPECIES = "hollow"

# castes: rank, form, base drives (acquire, strip, conceal, obey, aggress, preserve, explore, tend), plain label
CASTES = {
    "cantor":   (5, "true", (0.4, 0.5, 0.2, 1.0, 0.5, 0.7, 0.2, 0.9), "Cantor"),
    "mask":     (3, "mask", (0.9, 0.3, 1.0, 0.8, 0.2, 0.8, 0.6, 0.2), "Mask"),
    "pilot":    (3, "true", (0.5, 0.5, 0.6, 0.9, 0.3, 0.8, 0.5, 0.3), "Pilot"),
    "seeker":   (2, "true", (0.4, 0.5, 0.9, 0.8, 0.3, 0.9, 1.0, 0.1), "Seeker"),
    "reaper":   (2, "true", (1.0, 1.0, 0.7, 0.8, 0.7, 0.5, 0.4, 0.3), "Reaper"),
    "keeper":   (2, "true", (0.5, 1.0, 0.2, 0.9, 0.5, 0.6, 0.1, 1.0), "Keeper"),
    "wright":   (2, "true", (0.2, 0.6, 0.2, 0.9, 0.2, 0.7, 0.3, 1.0), "Wright"),
    "sentinel": (1, "true", (0.3, 0.8, 0.3, 1.0, 1.0, 0.4, 0.1, 0.3), "Sentinel"),
    "drone":    (1, "true", (0.1, 1.0, 0.2, 1.0, 0.1, 0.5, 0.1, 0.7), "Drone"),
}
DRIVES = ("acquire", "strip", "conceal", "obey", "aggress", "preserve", "explore", "tend")
# how many of each caste a hive of each size grows with
CREW = {
    "small":  {"cantor": 1, "mask": 1, "pilot": 1, "seeker": 1, "reaper": 2, "keeper": 2, "wright": 1, "sentinel": 2, "drone": 1},
    "medium": {"cantor": 1, "mask": 2, "pilot": 1, "seeker": 2, "reaper": 3, "keeper": 3, "wright": 2, "sentinel": 3, "drone": 2},
    "large":  {"cantor": 1, "mask": 3, "pilot": 2, "seeker": 2, "reaper": 4, "keeper": 4, "wright": 2, "sentinel": 4, "drone": 3},
}
DOCTRINES = ("harvest", "labor", "archive", "transport", "choir")
HOLLOW_GREEN = "#5dff8a"
# people one pen holds - every pen alike, the open ones in the courtyard and the barred cells below (a pen is 3 x 3 cells:
# room for three to lie down).  The blueprint's SLOTS["pen"], the hive's capacity (the prefill, the Cantor's takings) and
# the Keepers all read this one number (pen_room).
PEN_ROOM = 3


def pen_room(pen):
    """How many people a pen holds (its record's own "slots" if it has one, else PEN_ROOM; 0 for a pen with no cells)."""
    if not isinstance(pen, dict) or not pen.get("cells"):
        return 0
    try:
        return max(0, int(pen.get("slots") or PEN_ROOM))
    except (TypeError, ValueError):
        return PEN_ROOM


def is_hollow(n):
    """Is this NPC (object or record dict) one of the Hollow?"""
    d = n if isinstance(n, dict) else getattr(n, "d", None) or {}
    return d.get("species") == SPECIES


def masked(n):
    """A Hollow wearing its human face right now."""
    d = n if isinstance(n, dict) else getattr(n, "d", None) or {}
    return d.get("species") == SPECIES and (d.get("hollow") or {}).get("form") == "mask"


def player_hidden(s, n=None):
    """Creative mode (F4): the player is not there for the Hollow (docs/hollow.md "Creative mode").  True while the
    player is in creative mode - and, with n (an NPC or a record dict), only when n is one of the Hollow: people still
    see, hear and answer a creative player.  s: the session (anything with .player); no session, no player or a
    stand-in player without a gamemode reads as survival.  Cheap: in survival two attribute reads and a compare."""
    if getattr(getattr(s, "player", None), "gamemode", None) != "creative":
        return False
    return n is None or is_hollow(n)


def target_ok(sex, age, alive=True):
    """May the Hollow take this person at all?  (Adult women; nobody under eighteen, ever.)"""
    try:
        return bool(alive) and sex == TARGET_SEX and float(age) >= ADULT
    except (TypeError, ValueError):
        return False


BARE = 0.25                 # (npcs.py: over this somebody is "not properly dressed"; everyday, work and night clothes: 0.06 at most)


def undressed(n_or_rec):
    """Is she not properly dressed (an NPC or a record; an index entry, which knows no clothes: False)?"""
    from ..items import clothing as CLOTHING
    o = n_or_rec.get("outfit") if isinstance(n_or_rec, dict) else getattr(n_or_rec, "outfit", None)
    return isinstance(o, dict) and CLOTHING.modesty_state(o) > BARE


def takeable(n_or_rec):
    """May the Hollow take this person now?  target_ok, and nobody the base game's `preg` is set for: on her body in the
    world (an NPC), in the index's entry or in her record's body out of it (a dict; the entry can be behind the record, so
    someone out of the world is asked for by takeable_id, which reads both) - and nobody who is not dressed: whoever a hive
    holds wears her clothes, and it never touches them.  Every moment of taking asks this, at that
    moment, and so does every choice of whom to set out for; what is done with a woman already held asks target_ok alone.
    Anything that cannot be read is refused."""
    try:
        if isinstance(n_or_rec, dict):
            body = n_or_rec.get("body")
            body = {} if body is None else body
            sex, age = n_or_rec.get("sex"), n_or_rec.get("age")
            alive = n_or_rec.get("alive", True) and n_or_rec.get("state") != "dead" and body.get("alive", True)
            preg = n_or_rec.get("preg") or body.get("pregnant")
        else:
            sex, age, alive, preg = n_or_rec.sex, n_or_rec.age, n_or_rec.alive, n_or_rec.body.pregnant
    except (AttributeError, KeyError, TypeError):
        return False
    return not preg and target_ok(sex, age, alive) and not undressed(n_or_rec)


def takeable_id(npcs, nid):
    """takeable() by id, as she is now (npcs: the session's NPC manager): herself in the world; out of it the index's
    entry and her written record both.  Reads her record from the disk: for the one chosen, not for a whole town."""
    n = npcs.active.get(nid)
    if n is not None:
        return takeable(n)
    return takeable(npcs.index.get(nid)) and takeable(npcs.load_record(nid))


def held_kind(n):
    """What holds this captive right now: a device kind, 'crown', 'tether', 'ufo', or None."""
    d = n if isinstance(n, dict) else getattr(n, "d", None) or {}
    h = d.get("ahold")
    if h:
        return h.get("kind")
    if d.get("crown"):
        return "crown"
    if d.get("tether"):
        return "tether"
    t = d.get("taken") or {}
    if t.get("stage") == "ufo":
        return "ufo"
    return None
