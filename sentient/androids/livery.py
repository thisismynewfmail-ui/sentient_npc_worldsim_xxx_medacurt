"""Whose they are, and what they are painted to say about it.

A unit leaves its maker in its maker's colours with its maker's mark on it (web/js/android/designs.js).  Whoever then puts it to
work may have it done over: a brand's own shell colour, trim and picture on every part it owns.  A town's burger bar, its bank, its
sweepers' yard are one brand each and always the same one, so everybody who works there matches - and a part that was swapped
later, or bought second-hand, still wears the colours of the place it came from.

LOGOS is the order of the pictures in web/js/android/livery.js (tests/test_androids.py holds the two together).
"""
import zlib

LOGOS = ("bars", "waves", "tri", "clip", "key", "flame", "atom", "road", "null", "cloud", "vee", "pearl", "spool", "laurel", "recycle", "tag", "owl", "hexh",
         "sun", "moon", "lyre", "wings", "fish", "mask", "cross", "gear", "clock", "river", "flower", "anchor", "beam", "tower", "star", "pick", "maltese",
         "wheat", "ball", "tree", "rocket", "burger", "cup", "bread", "scissors", "bag", "book", "bed", "fork", "house", "ticket", "parcel", "paw", "note",
         "bolt", "flag", "smile", "crown", "spade", "heart", "film", "wrench", "drop", "snow", "eye", "phone", "leaf", "hanger", "shoe", "bell", "cone",
         "ghost", "bulb", "finch", "umbrella", "wheel", "skull", "weight")
# the patterns a brand's trim comes in: plain, pinstripes, checks, chevrons, hazard, camouflage
PLAIN, PINS, CHECKS, CHEVRON, HAZARD, CAMO = range(6)

# work -> who does it hereabouts: (the name, shell, trim, picture, pattern)
BRANDS = {
    "shop": (("Megamart", "#f0b323", "#c62f2b", "bag", PLAIN), ("Bluebell Stores", "#3c70c6", "#f3efe2", "flower", PINS), ("Corner & Co.", "#2f8d5b", "#f2e2ac", "house", PLAIN),
             ("Saver Barn", "#e0642c", "#fbeed2", "tag", CHECKS), ("Pixel Parlour", "#6a3fb0", "#4fe0c8", "ghost", CHECKS), ("Green Grocer Guild", "#7db23c", "#f7f2df", "leaf", PINS),
             ("Toy Box", "#e2433c", "#f7d13d", "rocket", PLAIN)),
    "kitchen": (("Burger Duke", "#d4332c", "#f3c632", "burger", CHECKS), ("Golden Crust", "#dba047", "#7b411e", "bread", PLAIN), ("Noodle Comet", "#e65a2e", "#fbf0da", "bolt", PINS),
                ("The Tin Spoon", "#5aa79e", "#f5ecd6", "fork", CHECKS), ("Fisherman's Fry", "#2f86a8", "#f4d35a", "fish", PINS)),
    "tavern": (("The Copper Kettle", "#2c6066", "#d68a3e", "cup", PLAIN), ("The Night Owl", "#40306c", "#efb94c", "owl", PINS), ("Lucky Horseshoe", "#7c3b28", "#e6c471", "shoe", PLAIN),
               ("Moonlight Lounge", "#27315e", "#f07ab8", "moon", CHEVRON)),
    "hotel": (("Sundial Hotels", "#7e2636", "#e0bb60", "bell", PINS), ("Harbour View", "#22527e", "#f1e6c6", "key", PLAIN), ("The Grand Laurel", "#2f4a3a", "#d9b65c", "laurel", PLAIN),
              ("Sleepwell Inns", "#5a55a8", "#f4e9b8", "bed", CHECKS)),
    "clerk": (("Ledgerline Bank", "#1f5040", "#d6be78", "crown", PINS), ("Parish Office", "#50627c", "#e8e1cd", "laurel", PLAIN), ("Swift Post", "#c63a30", "#f3d54c", "parcel", CHEVRON),
              ("City Exchange", "#b98a2e", "#2a2d34", "phone", PLAIN)),
    "clinic": (("St Alban Infirmary", "#dce7e8", "#c6332f", "cross", PLAIN), ("Bright Side Clinic", "#5bb6a9", "#f7f6ef", "heart", PINS), ("Municipal Health", "#7aa9d8", "#f7f6ef", "cross", PLAIN)),
    "library": (("Public Library", "#456650", "#e5d5a6", "book", PLAIN), ("Reading Rooms", "#7a4a34", "#e9d8ae", "owl", PINS)),
    "museum": (("City Museum", "#8d6f49", "#2f4060", "laurel", PLAIN), ("Hall of Science", "#33628f", "#f0b845", "atom", CHEVRON)),
    "school": (("Schools Board", "#eeb52e", "#2c508e", "book", PLAIN), ("Little Finches", "#6fb7d6", "#f6e27a", "finch", CHECKS)),
    "stage": (("The Palace", "#6d2c80", "#f2c550", "mask", PLAIN), ("Starlight Pictures", "#1f2a52", "#f3e6b4", "film", CHECKS), ("Echo Records", "#d2447a", "#2a2d34", "note", PINS)),
    "guard": (("Bastion Security", "#2a385c", "#e6c54a", "tower", PLAIN), ("Night Watch", "#2b2f38", "#5aa9ff", "eye", CHEVRON), ("Property Patrol", "#6f2f2c", "#f2ede0", "star", PLAIN)),
    "builder": (("Kawaguchi Heavy", "#eeb720", "#26282c", "river", HAZARD), ("Beam & Sons", "#e2702c", "#f1ece0", "beam", CHEVRON), ("Cone & Barrow", "#e8a51f", "#c23a2b", "cone", HAZARD)),
    "laborer": (("Department of Works", "#e6a322", "#2c2e33", "gear", HAZARD), ("Hired Hands", "#4f7f96", "#f0c03c", "wrench", PLAIN), ("Heavy Haulage", "#9a3a2c", "#f0e4c4", "weight", CHEVRON)),
    "porter": (("Swift Removals", "#316fb0", "#f2c63a", "parcel", CHEVRON), ("Central Station", "#6b4a2c", "#dcb65a", "ticket", PINS)),
    "farm": (("Prairie Co-operative", "#42803a", "#ebc63c", "wheat", PLAIN), ("Sunny Acre", "#e3b23a", "#5a8a3a", "sun", PLAIN), ("Longpaw Kennels", "#8a6a3c", "#e9dcc0", "paw", CHECKS)),
    "dock": (("Harbour Board", "#2c618e", "#e8e1cd", "anchor", PINS), ("River Queen Lines", "#b8402f", "#f3ecd8", "wheel", PINS)),
    "forge": (("Greaves & Sons", "#5a4038", "#e6732e", "flame", HAZARD), ("Consolidated Steelworks", "#5e6a74", "#d8903a", "beam", CHEVRON)),
    "sweep": (("Department of Works", "#e67a2e", "#f3eee0", "recycle", CHEVRON), ("Clean Streets", "#3f9a76", "#f0e24a", "drop", PINS), ("Parks Department", "#4d8a3c", "#efe6c4", "tree", PLAIN)),
    "maid": (("House Service", "#a7687a", "#f2e8dc", "house", PLAIN),),
}
BRANDS["scrap"] = (("Reclamation Board", "#8a5a34", "#e8dcc0", "recycle", HAZARD),)
# how often a place has its machines done over: by class (a fembot mostly keeps her own colours and wears the badge)
SHARE = {"basic": 0.72, "labor": 0.42, "tracked": 0.5, "fembot": 0.5, "errand": 0.0}


def brand(town, role):
    """The one place that does this work in a town: (name, shell, trim, picture, pattern), or None."""
    bs = BRANDS.get(role)
    if not bs:
        return None
    return bs[zlib.crc32(("%s|%s" % ((town or {}).get("id") or (town or {}).get("name") or "", role)).encode()) % len(bs)]


def code(b, num):
    """A brand and a unit's number in it as a part's look carries them: six hex digits."""
    return "#%02x%x%03x" % (LOGOS.index(b[3]), b[4], int(num) & 4095)


def number(p):
    """The number painted on a part, or None."""
    c = ((p or {}).get("col") or {}).get("l")
    return int(c[-3:], 16) if c else None


def coat(p, b, num):
    """One part done over: porcelain never, a fembot's shell keeps its own colour and gets the badge, the rest is sprayed."""
    if p["c"] == "nandroid":
        return
    c = {"l": code(b, num)}
    if p["c"] != "fembot":
        c["s"], c["a"] = b[1], b[2]
    p["col"], p["of"] = c, b[0]


def paint(ad, b, num):
    """Do a unit over in a brand's colours: every part it has now."""
    t = ad["parts"].get("torso")
    for p in [ad["parts"].get("head"), t] + (list((t.get("on") or {}).values()) if t else []):
        if p:
            coat(p, b, num)
    ad["livery"] = b[0]


def dress(rng, ad, town, role):
    """Whether whoever put it to work had it painted, and if so how.  Porcelain is never painted over."""
    if ad["cls"] not in SHARE or rng.random() > SHARE[ad["cls"]]:
        return
    b = brand(town, role)
    if b:
        paint(ad, b, rng.randint(1, 999))


def second_hand(rng, p, share=0.34):
    """A part off a heap may still be in the colours of whoever threw it there."""
    if p["c"] in SHARE and rng.random() < share:
        bs = BRANDS[rng.choice(sorted(BRANDS))]
        coat(p, rng.choice(bs), rng.randint(1, 999))
    return p


def worn_by(ad):
    """(whose colours it is in as a whole, its number there), or (None, None): what the paint on its own chest says, else on its head."""
    for s in ("torso", "head"):
        p = ad["parts"].get(s)
        if p:
            return p.get("of"), number(p)
    return None, None


def client():
    """What the browser says about them: the names behind the pictures."""
    return {"brands": {b[0]: [b[3], b[1], b[2]] for bs in BRANDS.values() for b in bs}}
