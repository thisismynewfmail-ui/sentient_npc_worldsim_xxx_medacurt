"""Making the Hollow's people (and the travellers a new hive arrives already holding).

An alien is an ordinary NPC record (sentient/life/npc.py) so every system that handles people - perception, combat,
saving, the browser's model - handles it too.  Its genome is a human man's: the pattern its Mask is grown from, so its
disguise is a real, inherited-looking face and body.  On top of that record:

    d["species"] = "hollow"
    d["hollow"] = {"hive", "caste", "rank", "desig", "form": "true"|"mask", "mask": {...}, "drives": {...},
                   "task": {...}, "haul": [items], "variant", "stats": {...}}

They are never hungry or thirsty (fed by the hive: `no_food`), keep no human night (`sched`), carry their caste's tools
(lash, tether, sigil - what a slain alien drops), and are tougher than people (every body part's hit points scaled).
"""
import math
import random

from ..core.rng import hash64, clamp
from ..items import items as I
from ..life.npc import make_npc, NPC
from ..world import names as N
from . import CASTES, DRIVES, SPECIES, ADULT, TARGET_SEX
from . import lore as LORE

TOUGH = {"cantor": 3.0, "reaper": 2.2, "sentinel": 2.4, "pilot": 1.6, "mask": 1.5, "seeker": 1.8, "keeper": 2.0, "wright": 1.6,
         "drone": 1.8}
KIT = {   # what each caste carries (and drops)
    "cantor": [("hive_sigil", 1), ("lumen_cell", 2)],
    "mask": [],
    "pilot": [("hive_sigil", 1), ("lumen_cell", 1)],
    "seeker": [("hollow_lash", 1)],
    "reaper": [("hollow_lash", 1), ("hollow_tether", 1)],
    "keeper": [("hive_sigil", 1), ("hollow_tether", 1), ("hollow_lash", 1)],
    "wright": [("hive_sigil", 1), ("chitin_plate", 2)],
    "sentinel": [("hollow_lash", 1)],
    "drone": [],
}
# cover trades for Masks: plausible strangers in any town
COVER = ["merchant", "laborer", "carpenter", "hunter", "fisher", "builder", "lumberjack", "farmer"]
COVER_STORY = [
    "A travelling {job} who arrived a few days ago, looking for work and saying little about where he came from.",
    "A quiet {job} from somewhere down the river road. Polite, careful, and always watching the street.",
    "A {job} passing through on his way north, he says, though he never seems in a hurry to leave.",
    "A soft-spoken {job} who rents a corner of the stables. Nobody can quite remember when he first came.",
]
ALIEN_TAGS = {"calm": 0.9, "disciplined": 0.95, "cautious": 0.5, "serious": 0.9, "secretive": 1.0, "loner": 0.6}


def drives_for(rng, caste):
    base = CASTES.get(caste, CASTES["drone"])[2]
    return {k: round(clamp(v + rng.uniform(-0.12, 0.12)), 3) for k, v in zip(DRIVES, base)}


def _culture_ok(culture):
    return culture if culture in N.CULTURES else "hearth"


def make_alien(rng, nid, hive, caste, culture, hist, seed):
    """A complete alien record of `caste` for `hive` (a hive record dict), its Mask in the people of `culture`."""
    culture = _culture_ok(culture)
    rank, form, _, label = CASTES[caste]
    age = rng.uniform(24.0, 46.0)
    prof = rng.choice(COVER) if caste == "mask" else None
    d = make_npc(rng, nid, None, hist, sex="m", age=age, profession=prof, wealth_tier=1, culture=culture)
    desig = LORE.designation(seed, nid)
    d["town"] = None
    d["civ"] = None
    d["species"] = SPECIES
    d["hollow"] = {"hive": hive["id"], "caste": caste, "rank": rank, "desig": desig, "form": form,
                   "mask": {"first": d["first"], "last": d["last"], "seed": hash64(seed, "mask", nid) % 1000003, "integrity": 1.0,
                            "made": 0.0},
                   "drives": drives_for(rng, caste), "task": {"k": "idle"}, "haul": [], "variant": None,
                   "stats": {"taken": 0, "stripped": 0, "seen": 0}}
    if caste == "reaper" and rng.random() < 0.125:
        d["hollow"]["variant"] = "stalker"           # the rare cloaking Reaper (one hive in eight grows one)
    d["no_food"] = True
    d["sched"] = {"wake": 0.0, "bed": 24.5, "work": (0.0, 24.0)}      # (no human night: they never sleep)
    d["orientation"] = "none"
    d["role"] = "hollow"
    d["wallet"] = round(rng.uniform(20, 80), 2) if caste == "mask" else 0.0
    st = d["stats"]
    st.update({"strength": 0.85, "agility": 0.8, "endurance": 0.95, "intelligence": 0.9, "courage": 0.85, "self_control": 0.95,
               "perception": 0.85, "willpower": 0.95, "empathy": 0.05})
    if caste in ("reaper", "sentinel"):
        st["strength"] = 0.95
    d["values"].update({"modesty": 0.0, "violence": 0.7 if caste in ("reaper", "sentinel") else 0.3, "honesty": 0.0})
    tags = dict(d["tags"]) if caste == "mask" else {}
    tags.update(ALIEN_TAGS)
    if caste == "mask":
        tags["calm"] = 0.6
        tags["kind"] = max(tags.get("kind", 0.0), 0.35)            # (the face it shows: polite, helpful)
    d["tags"] = {k: round(v, 3) for k, v in tags.items()}
    if caste == "mask":
        d["backstory"] = rng.choice(COVER_STORY).format(job=(prof or "labourer").replace("_", " "))
    else:
        d["backstory"] = ("%s, a %s of %s. It has no other name and wants none." % (desig, label.lower(), hive.get("alien_name") or
                                                                                  "its choir"))
    inv = d.get("inv") or {"size": 24, "slots": [None] * 24}
    slots = [None] * int(inv.get("size", 24) or 24)
    i = 0
    for k, nn in KIT.get(caste, ()):
        if I.get(k) and i < len(slots):
            slots[i] = I.make(k, nn)
            i += 1
    if caste == "mask":                                             # a stranger's pocket: bread and a few coins
        slots[i] = I.make("bread", 1)
    d["inv"] = {"size": len(slots), "slots": slots}
    d["fitness"] = 0.9
    n = NPC(d)
    k = TOUGH.get(caste, 1.6)
    for p in n.body.parts.values():
        p["max"] = round(p["max"] * k, 1)
        p["hp"] = p["max"]
    n.body.immune = 0.95
    d["body"] = n.body.to_json()
    d["loc"] = {"kind": "street", "key": None}
    return d


def remask(rng, d, culture, seed, now):
    """A Mask that has worn its face out (or shed it) grows a new one in the skin vat: a new name and a new face, grown
    from the same pattern (its genome stays; the face genes are what a mask can change)."""
    culture = _culture_ok(culture)
    h = d.setdefault("hollow", {})
    first = N.given_name(rng, culture, "M")
    last = N.surname(rng, culture)
    d["first"], d["last"] = first, last
    d["name"] = "%s %s" % (first, last)
    m = h.setdefault("mask", {})
    m.update({"first": first, "last": last, "integrity": 1.0, "made": round(now, 1),
              "seed": hash64(seed, "mask", d["id"], int(now)) % 1000003})
    return d


def make_traveller(rng, nid, town, hist):
    """A woman taken on the road before the hive was found: a person of `town` (her people, her home town) who was far
    from it when they took her.  Adults only, always."""
    age = clamp(rng.gauss(30, 7), ADULT + 1.0, 52.0)
    prof = rng.choice(["merchant", "farmer", "weaver", "herbalist", "fisher", "laborer", "baker", None, None])
    d = make_npc(rng, nid, town, hist, sex=TARGET_SEX, age=age, profession=prof)
    d["backstory"] = (d.get("backstory") or "") + (" She left %s on the road %s and never arrived." %
                                                   (town["name"] if town else "home", rng.choice(["to market", "to see her sister",
                                                                                                   "for the coast", "with a carter"])))
    d["loc"] = {"kind": "street", "key": None}
    return d


def strip_items(d):
    """Take every item a person carries - pockets and purse - and leave her clothes on her: the Hollow's reflex.
    Returns (items, money).  `d` is a record dict (a live NPC's own d works too; the caller fixes n.inv after)."""
    inv = d.get("inv") or {}
    slots = list(inv.get("slots") or [])
    taken = []
    keep = []
    for it in slots:
        if not it:
            keep.append(None)
            continue
        if str(it.get("k", "")).startswith("cloth:"):
            keep.append(it)                     # a garment she carried stays with her (clothing is never taken)
        else:
            taken.append(it)
            keep.append(None)
    money = float(d.get("wallet", 0.0) or 0.0)
    d["inv"] = {"size": int(inv.get("size", 24) or 24), "slots": keep}
    d["wallet"] = 0.0
    return taken, round(money, 2)
