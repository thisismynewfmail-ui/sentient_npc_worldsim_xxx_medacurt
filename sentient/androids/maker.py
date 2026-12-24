"""How a unit comes to be: its record - pattern, parts, name, serial, temperament, clothes, story - and what the years did to it.

`unit` makes one as it left the line.  `age` then lives its years: each part wears by how long it has worked, at what, in how
poor a place and how near a factory, and by its own luck; what wore out was mended if anybody paid for it, replaced with
whatever the scrapyard had if nobody did - and left off if there was not even that.  So a maid at a good library is a scratch or
two from new, and one three towns down the river has a labourer's arm and no left leg, for reasons that can all be read off her
(d["android"]["hist"], the backstory).
"""
from ..core.rng import clamp
from ..items import clothing as C
from ..items import items as I
from ..items.inventory import Inventory
from ..life.npc import YEAR
from . import LIMBS, SLOTS, SLOT_NAMES, Q_NAMES, YEAR0
from . import catalog as K
from . import genome as AG
from . import livery as AL
from . import parts as P
from . import persona as AP

NAMES = {
    "nandroid": ["Clementine", "Marigold", "Rosemary", "Beatrix", "Tabitha", "Winifred", "Odette", "Philippa", "Cordelia", "Dorothea", "Henrietta",
                 "Josephine", "Lavinia", "Millicent", "Ottilie", "Prudence", "Susannah", "Theodora", "Verity", "Wilhelmina", "Agatha", "Blanche",
                 "Constance", "Daphne", "Edith", "Flora", "Greta", "Hyacinth", "Imogen", "Ivy", "Lettice", "Maude", "Nellie", "Opal", "Pearl",
                 "Posy", "Queenie", "Rosalie", "Sylvie", "Tilly", "Una", "Viola", "Winnie", "Araminta", "Dulcie", "Elspeth", "Hettie", "Minnie"],
    "fembot": ["Aurora", "Celeste", "Vivi", "Chroma", "Solange", "Vesper", "Valentina", "Onyx", "Rosalind", "Isolde", "Marquise", "Persephone", "Nova", "Delphine",
               "Tempest", "Opal", "Sable", "Juno", "Harlow", "Mirelle", "Ada", "Bianca", "Carmen", "Dita", "Echo", "Faye", "Gilda", "Helena", "Iris",
               "Jade", "Katya", "Lucia", "Mara", "Nicolette", "Pilar", "Queenie", "Rhea", "Saskia", "Tess", "Ursa", "Vera", "Wren", "Xenia", "Yvette", "Zita"],
    "basic": ["Buttons", "Dot", "Clerk Six", "Seventeen", "Percy", "Spare", "Nib", "Ditto", "Mister Beep", "Ledger", "Sprocket", "Hank", "Norm",
              "Copper", "Plug", "Gus", "Tab", "Echo Two", "Pip", "Number Nine", "Arthur", "Fuse", "Widget", "Margin", "Ampersand", "Solder"],
    "labor": ["Big Ron", "Tonk", "Bruno", "Moss", "Thirty-One", "Brick", "Ox", "Mungo", "Hod", "Anvil", "Boris", "Clank", "Drum", "Hector", "Iggy",
              "Knuckle", "Lug", "Magnus", "Otto", "Pike", "Rivet", "Samson", "Tug", "Ulf", "Vulcan", "Walter", "Yorick", "Bertha", "Hilda", "Gert"],
    "tracked": ["Crumb", "Rattle", "Old Scoop", "Tread", "Bumper", "Skip", "Dusty", "Trundle", "Puddle", "Snuffle", "Mudge", "Burr", "Cinders"],
    # (whatever was chalked on the crate; or as near as anybody could get to who it is)
    "errand": ["Mostly Joan", "Was Edith", "Not Agnes", "Some of Ruth", "Edith and Others", "Clara's Rest", "Part Rosemary", "Lot Forty", "Tare", "Dross", "Selvage", "Offcut", "Forfeit", "Remnant", "Ullage", "Culm",
               "Slough", "Marrow", "Tallow", "Rind", "Husk", "Gall", "Thrum", "Unclaimed", "Held", "Sundry", "Spall", "Nineteen", "Lath", "Shive", "Chaff", "Bone Meg", "Old Wrists", "Quire"],
}
# work -> (profession the rest of the game knows it by, what it is called, how fast it wears a body: arms, legs, torso, head)
ROLES = {
    "library": ("librarian", "librarian", (0.5, 0.3, 0.35, 0.3)),
    "museum": ("curator", "museum guide", (0.35, 0.45, 0.35, 0.3)),
    "clinic": ("doctor", "ward nurse", (0.75, 0.7, 0.45, 0.35)),
    "hotel": ("clerk", "night porter", (0.75, 0.9, 0.5, 0.35)),
    "clerk": ("clerk", "desk clerk", (0.6, 0.3, 0.4, 0.35)),
    "shop": ("cashier", "shop assistant", (0.7, 0.6, 0.45, 0.35)),
    "tavern": ("barista", "bar hand", (0.85, 0.8, 0.5, 0.4)),
    "kitchen": ("cook", "kitchen hand", (1.1, 0.7, 0.6, 0.4)),
    "maid": ("clerk", "house maid", (0.8, 0.7, 0.45, 0.35)),
    "school": ("teacher", "schoolroom aide", (0.5, 0.5, 0.4, 0.4)),
    "stage": ("musician", "performer", (0.7, 1.0, 0.5, 0.35)),
    "guard": ("guard", "watch unit", (0.8, 0.9, 0.8, 0.6)),
    "builder": ("builder", "site hand", (1.4, 1.2, 1.0, 0.6)),
    "laborer": ("laborer", "labour unit", (1.6, 1.4, 1.1, 0.7)),
    "porter": ("laborer", "porter", (1.2, 1.5, 0.8, 0.45)),
    "farm": ("farmer", "field hand", (1.4, 1.4, 1.0, 0.7)),
    "dock": ("laborer", "dock hand", (1.6, 1.4, 1.1, 0.7)),
    "forge": ("blacksmith", "forge hand", (1.7, 0.9, 1.1, 0.9)),
    "sweep": ("laborer", "street sweeper", (0.4, 1.0, 1.1, 0.9)),
    "errand": ("laborer", "yard machine", (0.4, 0.8, 0.9, 0.5)),
    "sale": (None, "stock", (0.0, 0.0, 0.0, 0.0)),
    "scrap": (None, "salvage", (1.3, 1.3, 1.1, 0.8)),
    "stray": (None, "stray", (1.0, 1.2, 0.9, 0.7)),
}


def initials(maker):
    return "".join(w[0] for w in maker.replace("&", " ").replace(".", " ").split() if w[0].isupper() or w[0].isdigit())[:3] or "XX"


def pick_model(rng, cls, role=None, tier=None):
    """A model of the class for a kind of work: those made for it first, then any - near a price tier, when one is asked."""
    ms = K.MODELS[cls][:K.N_MODELS]                                 # (those of the great works are made nowhere but there: catalog.WORKS_ONLY)
    w = []
    for i, m in enumerate(ms):
        k = 1.0
        if role in m["roles"]:
            k += 5.0
        if tier is not None:
            k *= 1.0 / (1.0 + abs(m["tier"] - tier) * 0.8)
        w.append(k)
    x = rng.random() * sum(w)
    for i, k in enumerate(w):
        x -= k
        if x <= 0:
            return i
    return 0


def unit(rng, nid, town, hist, cls, mdl=None, role="shop", made=None, own=None, gov=None, year=None, genome=None, q=5):
    """A complete record of one, whole and as new (age() is what happens to it after)."""
    year = year if year is not None else YEAR0
    role = role if role in ROLES else "shop"
    if mdl is None:
        mdl = pick_model(rng, cls, role)
    mdl = int(mdl)
    m = K.model(cls, mdl)
    g = genome or AG.cast(rng, cls, mdl)
    gen = AG.pattern(g)
    if made is None:
        # what a rich place has is this year's or last's; a poor one buys what the rich one was done with
        rich = float((town or {}).get("wealth", 0.5) or 0.5)
        made = m["year"] + int((year - m["year"]) * rng.random() ** max(0.45, 2.3 - 1.9 * rich))
    made = int(clamp(made, min(m["year"], year), year))
    ser = "%s%02d-%04d" % (initials(m["maker"]), made % 100, rng.randint(1, 9999))
    prof, label, _ = ROLES[role]
    first = m["name"].split(" ")[0] if cls in ("nandroid", "fembot") and rng.random() < 0.4 else rng.choice(NAMES[cls]) if rng.random() < 0.7 else \
        "%s %d" % (m["name"].split(" ")[-1 if cls == "errand" else 0], rng.randint(2, 98))
    culture = (town or {}).get("culture") or "meridian"
    phen = AG.phenotype(g, cls, mdl)
    limbs = {s: P.make(cls, mdl, s, q, gen, ser, made) for s in LIMBS if cls not in P.NO_LEGS or s.endswith("_arm")}
    torso = P.make(cls, mdl, "torso", q, gen, ser, made)
    if cls == "tracked":
        # most have no arms at all; a few came with a pair (or somebody fitted one)
        limbs = limbs if m["key"] in ("treadle", "gantry", "forkling") or rng.random() < 0.12 else {}
    elif cls == "errand" and not K.chassis(cls, mdl)[3]:
        limbs = {}                                                 # (it does what it does with what it is)
    torso["on"] = limbs
    ad = {"cls": cls, "mdl": mdl, "serial": ser, "maker": m["maker"], "made": made, "gen": gen, "own": own,
          "gov": round(clamp(K.CLASS[cls]["gov"] + rng.uniform(-0.12, 0.12) if gov is None else gov), 3),
          "parts": {"head": P.make(cls, mdl, "head", q, gen, ser, made), "torso": torso}, "at": None, "carried": None, "off": False,
          "home": ser, "hist": [], "role": role}
    AL.dress(rng, ad, town, role)                                  # (whoever put it to work may have had it done in their colours)
    d = {"id": nid, "first": first, "last": ser.split("-")[1], "name": "%s %s" % (first, ser), "sex": "n", "age": 30.0, "culture": culture,
         "civ": (town or {}).get("civ"), "town": (town or {}).get("id"), "family": {"children": [], "siblings": []}, "genome": g.to_json(),
         "phen": phen, "profession": prof, "job": None, "home": None, "wallet": 0.0, "wealth_tier": 1, "state": "background",
         "pos": [0.0, 0.0, 0.0], "role": "android", "god": False, "orientation": "none", "taste_seed": round(rng.random(), 3),
         "fitness": phen["health"]["fitness"], "hair": {}, "loc": {"kind": "street", "key": None}, "born_t": -(year - made) * YEAR,
         "created_t": 0.0, "android": ad, "wv": 1, "makeup": False, "sched": {"wake": 0.0, "bed": 24.5, "work": (0.0, 24.0)}}
    AP.build(rng, d, phen, culture)
    d["skills"] = d.get("skills") or {}
    outfit = dress(rng, cls, role, culture, 0) if K.CLASS[cls]["wears"] else {}
    d["outfit"] = outfit
    d["wardrobe"] = {"work": dict(outfit), "casual": dict(outfit), "extra": []}
    d["dress_v"] = C.DRESS_V                                       # (their clothes are their maker's: no people dresses them again)
    d["inv"] = Inventory(24).to_json()
    return d


# ------------------------------------------------------------------------------------------------------------ clothes
NAN_DRESS = {"library": ("nandroid_librarian", "hair_ribbon"), "museum": ("nandroid_librarian", "hair_ribbon"), "clinic": ("nandroid_nurse", "nurse_cap"),
             "tavern": ("nandroid_cafe", "soda_cap"), "kitchen": ("nandroid_cafe", "soda_cap"), "shop": ("nandroid_cafe", None),
             "clerk": ("nandroid_clerk", None), "hotel": ("nandroid_black", "maid_headband"), "school": ("nandroid_school", "hair_ribbon"),
             "maid": ("nandroid_maid", "maid_headband")}


def dress(rng, cls, role, culture, wear=0, casual=False):
    """What whoever owns it puts it in (slot -> garment).  wear 0 (new) .. 4 (rags)."""
    q = lambda: int(clamp(round(1 + wear + rng.uniform(-0.5, 0.7)), 1, 5))
    out = {}

    def put(key, col=None):
        if key:
            g = C.garment(key, rng, q(), col)
            out[g["slot"]] = g
    if cls == "nandroid":
        # most of them prefer the uniform they came in, whatever they do; a few have found something of their own
        k = NAN_DRESS.get(role) if rng.random() < 0.72 and role in NAN_DRESS else ("nandroid_maid", "maid_headband") if rng.random() < 0.7 else \
            ("nandroid_black", "maid_headband")
        if casual or (role in ("stray", "sale") and rng.random() < 0.3):
            k = ("nandroid_day", rng.choice([None, "hair_ribbon", "sun_hat"]))
        put(k[0])
        put(k[1])
        shoe = {"nandroid_maid": out["outer_top"]["col"], "nandroid_black": "#1c1c22", "nandroid_nurse": "#f0ece4"}.get(k[0])
        put("nandroid_shoes", shoe)
        if rng.random() < 0.4:
            put("stockings", "#f0ece4")
    elif cls == "fembot":
        if casual or role in ("stray", "sale") or rng.random() < 0.15:
            put(rng.choice(["blouse", "tshirt", "oversized_sweater", "off_shoulder_top", "hoodie"]))
            put(rng.choice(["jeans", "pleated_skirt", "leggings", "long_skirt", "slacks"]))
        elif role in ("laborer", "porter", "farm", "scrap", "kitchen", "builder", "dock", "forge"):
            if rng.random() < 0.65:
                put("android_coverall")
            else:
                put(rng.choice(["tank_top", "tshirt", "rags_top"]))
                put(rng.choice(["overalls", "work_trousers"]))
        elif role == "stage":
            put("fem_stage")
        elif role == "guard":
            put("uniform_shirt")
            put("uniform_trousers")
        else:
            put(rng.choice(["fem_hostess", "fem_hostess", "blouse"]))
            if out["outer_top"]["k"] == "cloth:blouse":
                put(rng.choice(["pencil_skirt", "slacks"]))
    elif cls == "basic":
        r = rng.random()
        if role in ("hotel", "porter") and r < 0.75:
            put("porter_jacket")
            put("slacks", "#2a2a30")
            put("pillbox_cap", out["outer_top"]["col"])
        elif role in ("laborer", "builder", "farm", "dock", "sweep", "forge") and r < 0.6:
            put("android_tabard")
            if rng.random() < 0.4:
                put("work_trousers")
            if rng.random() < 0.3:
                put("hard_hat", "#e8c020")
        elif role in ("clerk", "library", "museum", "shop", "clinic") and r < 0.55:
            put("button_shirt")
            put("slacks")
        elif r < 0.25:
            put("tshirt")
    return out


# ------------------------------------------------------------------------------------------------------------ the years
def age(rng, d, years, wealth=0.5, factory=False, role=None, luck=None, care=None, year=YEAR0, salvage=True):
    """What `years` of its work did to every part of it.  wealth 0..1 of the place it did them in; factory: is there one to be
    mended at.  Parts lose qualities; the ones that wore right through were mended, replaced from the scrapyard or left off."""
    ad = d["android"]
    role = role or ad.get("role") or "shop"
    k_arm, k_leg, k_tor, k_head = ROLES.get(role, ROLES["shop"])[2]
    cls = ad["cls"]
    st = K.CLASS[cls]["stuff"]
    luck = rng.gauss(0.0, 0.35) if luck is None else luck
    keep = clamp((0.35 + wealth * 0.75 + (0.25 if factory else -0.05)) if care is None else care, 0.05, 1.25)
    # a quality of a hard-worked part goes in about four years where nobody oils it, in thirty where somebody does
    rate = (1.45 - keep) * 0.27 * (0.75 + 0.35 * st["brittle"] + 0.15 * st["rust"] * (1.3 - wealth))
    torso = ad["parts"]["torso"]
    hist = ad["hist"]
    # the first years mark it most; after that it is looked after or it isn't - and what a poor place buys has had an owner already
    lived = max(0.0, years) ** 0.72 + (max(0.0, 0.85 - wealth) * 1.9 if years > 0 else 0.0)

    def worn(k):
        dull = max(0.0, 0.82 - wealth) * rng.uniform(0.3, 1.7) if years > 0 and k > 0 else 0.0      # (nobody polishes anything here)
        return lived * rate * k * clamp(1.0 + luck + rng.gauss(0.0, 0.45), 0.1, 2.6) + dull
    for slot in ("head", "torso") + LIMBS:
        p = ad["parts"].get(slot) if slot in ("head", "torso") else (torso.get("on") or {}).get(slot)
        if p is None:
            continue
        w = worn({"head": k_head * 0.55, "torso": k_tor * 0.8}.get(slot, k_arm if slot.endswith("_arm") else k_leg))
        lost = int(w)
        p["hp"] = round(clamp(1.0 - (w - lost), 0.15, 1.0), 3)
        while lost > 0:
            p["q"] -= 1
            lost -= 1
            if p["q"] <= 0:
                # worn right through: what became of it
                if slot == "head":
                    p["q"] = 1
                    break
                mend = rng.random() < 0.25 + wealth * 0.7 + (0.2 if factory else -0.15)
                when = year - rng.randint(0, max(1, int(years * 0.6)))
                if mend:
                    p["q"] = rng.choice((3, 4, 5)) if wealth > 0.55 else rng.choice((2, 3))
                    hist.append([-(year - when) * YEAR, "%s mended at a factory in %d" % (SLOT_NAMES[slot], when)])
                    lost = min(lost, p["q"] - 1)
                elif slot in LIMBS and salvage and rng.random() < 0.62:
                    n = scrounged(rng, cls, slot, wealth, year)
                    torso["on"][slot] = n
                    hist.append([-(year - when) * YEAR, "%s gave out in %d and was replaced with a %s's off the heap" % (
                        SLOT_NAMES[slot], when, K.model(n["c"], n["m"])["name"])])
                    lost = 0
                    break
                elif slot in LIMBS:
                    torso["on"].pop(slot, None)
                    hist.append([-(year - when) * YEAR, "%s gave out in %d; nobody replaced it" % (SLOT_NAMES[slot], when)])
                    lost = 0
                    break
                else:
                    p["q"] = 1
                    break
    # the heap giveth: in poor places arms get swapped about long before they fail
    if salvage and wealth < 0.45 and rng.random() < (0.45 - wealth) * 1.1:
        have = [s for s in LIMBS if torso.get("on", {}).get(s)]
        if have:
            s = rng.choice(have)
            n = scrounged(rng, cls, s, wealth, year)
            torso["on"][s] = n
            hist.append([-rng.uniform(0.5, 6.0) * YEAR, "%s sold off, and a %s's put in its place" % (SLOT_NAMES[s], K.model(n["c"], n["m"])["name"])])
    hist.sort(key=lambda h: h[0])
    # the governor wears too: old units mind their orders less
    ad["gov"] = round(clamp(ad["gov"] - years * 0.0035 * rng.uniform(0.3, 1.6) - (0.3 if rng.random() < 0.05 else 0.0)), 3)
    tat = clamp((1.0 - keep) * 2.6 + years * 0.012 + luck * 0.6, 0.0, 4.0)
    for it in list((d.get("outfit") or {}).values()):
        it["q"] = int(clamp(round(1 + tat + rng.uniform(-0.6, 0.8)), 1, 5))
    b = d.setdefault("body", {})
    b.update({"charge": round(clamp(rng.uniform(0.45, 0.98) - (0.35 if wealth < 0.3 and rng.random() < 0.4 else 0.0), 0.12, 1.0), 3),
              "coolant": round(clamp(1.0 - rng.random() * (1.1 - keep) * 0.7, 0.2, 1.0), 2),
              "hygiene": round(clamp(0.4 + keep * 0.55 - rng.random() * 0.25, 0.1, 1.0), 2)})
    return d


def scrounged(rng, cls, slot, wealth, year=YEAR0):
    """A limb off the heap: mostly not one's own kind, never a good one."""
    w = [("basic", 3.0), ("fembot", 2.0), ("labor", 1.2), ("nandroid", 0.8), (cls, 2.0)]
    if slot.endswith("_arm"):
        w += [("tracked", 0.4), ("errand", 0.5)]
    x = rng.random() * sum(v for _, v in w)
    c = cls
    for k, v in w:
        x -= v
        if x <= 0:
            c = k
            break
    i = rng.randrange(K.N_MODELS)
    m = K.model(c, i)
    made = rng.randint(m["year"], max(m["year"], year))
    g = AG.pattern(AG.cast(rng, c, i))
    q = 1 + int(rng.random() * (1.6 + wealth * 2.2))
    return AL.second_hand(rng, P.make(c, i, slot, min(4, q), g, "%s%02d-%04d" % (initials(m["maker"]), made % 100, rng.randint(1, 9999)), made, hp=rng.uniform(0.3, 1.0)))


def loose_part(rng, slot=None, cls=None, wealth=0.4, year=YEAR0):
    """A part on a heap, in a bin, on a counter."""
    slot = slot or rng.choice(LIMBS + LIMBS + ("torso",))
    cls = cls or rng.choice(("basic",) * 5 + ("fembot",) * 4 + ("labor",) * 3 + ("nandroid",) * 2 + (("tracked", "errand", "errand") if slot == "torso" else ("errand",) if slot.endswith("_arm") else ()))
    p = scrounged(rng, cls, slot if slot != "torso" else "l_arm", wealth, year)
    if slot == "torso":
        i = rng.randrange(K.N_MODELS)
        p = P.make(cls, i, "torso", max(1, min(4, p["q"])), p["g"], p["u"], p.get("y"), hp=p["hp"])
        for s in LIMBS:
            if P.takes(p, s) and rng.random() < 0.16:
                p["on"][s] = P.make(cls, i, s, rng.randint(1, 3), p["g"], p["u"], p.get("y"), hp=rng.uniform(.3, 1.0))
        AL.second_hand(rng, p)
        for q in p["on"].values() if p.get("col") else ():
            q.update({k: dict(v) if isinstance(v, dict) else v for k, v in p.items() if k in ("col", "of")})
    if rng.random() < 0.12:
        p["q"] = 0
    return p


def strip(rng, d, form="head", hist=None):
    """What was a whole one is a head now (or a bust): the rest went elsewhere.  Returns the parts that came away."""
    ps = d["android"]["parts"]
    t = ps.get("torso")
    if t is None:
        return []
    gone = []
    if form == "bust":
        for s in LIMBS:
            p = P.detach(t, s)
            if p is not None:
                gone.append(p)
    else:
        P.degrade(t)
        ps["torso"] = None
        gone.append(t)
        d["outfit"] = {k: v for k, v in (d.get("outfit") or {}).items() if k in ("hat", "face")}
    if hist:
        d["android"]["hist"].append(hist)
    return gone


# ------------------------------------------------------------------------------------------------------------ stories
FIRST_OWNER = {
    "nandroid": ["a doctor's house with four children in it", "a hotel with a glass roof", "an old woman who wanted somebody to read to her", "a boarding school",
                 "a couple who sent the crate back twice", "a sweet shop"],
    "fembot": ["a department store's front window", "an airline that went under", "a nightclub called the Blue Room", "a reception desk nobody came to",
               "a man who called her by somebody else's name", "a motor show"],
    "basic": ["an insurance office", "the county records", "a bus depot", "a bank's back room", "a school that needed something to hold the chalk"],
    "labor": ["a dam that was never finished", "a coal pier", "the tower on the hill", "a quarry", "a prison gate", "a fire station"],
    "tracked": ["a warehouse", "the parks department", "a road gang", "a hospital's basement"],
    "errand": ["the yard that made it", "a workhouse, which sent it back", "a street where nobody would say good morning to it", "the parish, who were ashamed of it", "a hospital's back stairs", "a man who bought it for one of the hands",
               "a factory that made it out of its own returns"],
}
TURNS = {
    "library": ["The {town} library bought {it} for the night desk. {It} has not had a night off since.", "{It} was put behind the library counter in {town} and found that {it} liked it there."],
    "museum": ["The museum in {town} took {it} as an exhibit and then noticed {it} could give the tour."],
    "clinic": ["{It} has sat up with half of {town} through one fever or another."],
    "hotel": ["{It} carries bags in {town} and knows who sleeps where, and has never said."],
    "clerk": ["{It} stamps papers in {town}. The papers go somewhere."],
    "shop": ["Now {it} minds a counter in {town} and the counter is always clean."],
    "tavern": ["In {town} {it} pours, and wipes, and listens to people who would not say it to a person."],
    "kitchen": ["{It} washes and chops in a back kitchen in {town}, where nobody has to look at {it}."],
    "maid": ["{It} keeps a house in {town} in better order than the people in it."],
    "school": ["{It} helps with the little ones in {town}; they have all tried to find the button."],
    "stage": ["{It} performs in {town} on nights when the lights work."],
    "guard": ["{town} stood {it} at a gate and told {it} who to stop."],
    "builder": ["Half the new walls in {town} went up on {its} shoulders."],
    "laborer": ["{town} bought {it} by weight. {It} hauls what there is to haul.", "{It} was cheaper than a mule, they tell {it} in {town}, often."],
    "porter": ["{It} carries for {town}. Up, down, up."],
    "farm": ["{It} walks the rows outside {town} from one end of the light to the other."],
    "dock": ["{It} loads and unloads at {town} and has never been asked where it all goes."],
    "forge": ["{It} holds hot things in {town}."],
    "sweep": ["To save on the steering gear, somebody in the {town} works yard took {it} apart and bolted the head to a street sweeper."],
    "errand": ["{town} has {it} out in all weathers. The curtains go across when {it} passes.", "Everybody in {town} knows what {it} does, and a few of them know a piece of {it}.",
               "{It} does the same few streets of {town} over and over, and people have got into the way of not looking at the hands."],
    "scrap": ["{It} was brought in on a cart to be weighed."],
    "stray": ["One day the order to go back did not come, and {it} walked, and nobody has asked since."],
    "sale": ["{It} has never been anywhere. {It} is waiting to be."],
}


def story(rng, d, town, hist, role=None):
    """A short life, tied to the town's own chronicle where it reaches that far."""
    ad = d["android"]
    m = K.model(ad["cls"], ad["mdl"])
    role = role or ad.get("role")
    p = {"it": "it", "It": "It", "its": "its"} if ad["cls"] in ("basic", "tracked", "labor", "errand") else {"it": "she", "It": "She", "its": "hers"}
    obj = dict(p)
    tn = (town or {}).get("name") or "nowhere in particular"
    out = ["%s is a %s, model %s, made in %d by %s." % (d["first"], K.CLASS[ad["cls"]]["label"], m["name"], ad["made"], m["maker"])]
    if role != "sale":
        out.append("%s first belonged to %s." % (obj["It"], rng.choice(FIRST_OWNER[ad["cls"]])))
        if hist is not None and town:
            evs = []
            for eid in town.get("events", []):
                if 0 <= eid < len(hist.events) and hist.events[eid]["y"] >= ad["made"]:
                    evs.append(hist.events[eid])
            if evs and rng.random() < 0.7:
                e = rng.choice(evs)
                out.append("%s was there in %d: %s" % (obj["It"], e["y"], e["text"]))
        for h in ad["hist"][-2:]:
            out.append("The record says: %s." % h[1])
    t = rng.choice(TURNS.get(role) or TURNS["shop"])
    if p["it"] == "she":
        # ("bought she" is no English: the object form where the template puts it after a verb)
        for a in ("bought {it}", "took {it}", "put {it}", "stood {it}", "told {it}", "tell {it}", "look at {it}", "asked {it}"):
            t = t.replace(a, a.replace("{it}", "her"))
        t = t.replace("on {its} shoulders", "on her shoulders").replace("{It} was put", "She was put")
    out.append(t.format(town=tn, **obj))
    odd = d["phen"].get("odd") or []
    if odd:
        t0, x = odd[0]
        out.append({("risk", 1): "Nothing seems to frighten %s, which is not how the line was drawn.", ("risk", -1): "%s startles at everything; the line was not drawn that way either.",
                    ("neuroticism", 1): "The casting left %s worrying about things nobody told it to.", ("neuroticism", -1): "Nothing rattles %s. The factory called that a fault.",
                    ("aggression", 1): "There is a temper in %s that was never on the drawing.", ("empathy", 1): "%s feels more than the brochure says there is to feel.",
                    ("empathy", -1): "Something was left out of %s, or something colder put in.", ("humor", 1): "%s makes jokes. No other of the model does.",
                    ("creativity", 1): "%s draws on the backs of things.", ("musicality", 1): "%s hums, and the tune is always one nobody can place.",
                    ("greed", 1): "%s keeps things. Small things, in a row.", ("faith", 1): "%s prays, though it cannot say to whom."}.get(
                        (t0, 1 if x > 0 else -1), "The casting went wide of the pattern with %s.") % d["first"])
    return " ".join(out)


def give_things(rng, d, role):
    """What it carries (its compartment): little things."""
    inv = Inventory.from_json(d["inv"])
    c = d["android"]["cls"]
    pool = {"nandroid": ["soap", "candle", "thread", "letter", "pebble", "toy_doll", "perfume", "shell_polish", "feather"],
            "fembot": ["makeup_kit", "cigarettes", "cards", "newspaper", "pendant", "shell_polish", "coolant"],
            "basic": ["paper", "ink", "nails", "wire", "newspaper", "gear"], "labor": ["nails", "gear", "rock", "rope", "coolant", "scrap_metal"],
            "tracked": ["scrap_metal", "stick", "newspaper"], "errand": ["thread", "candle", "newspaper", "gear", "stick", "pebble", "feather", "letter"]}[c]
    for _ in range(rng.choice((0, 1, 1, 2, 2, 3))):
        k = rng.choice(pool)
        if I.get(k):
            it = I.make(k, 1)
            if k == "letter":
                it["text"] = rng.choice(["Dear C., the children ask after you. I told them you were at the seaside.", "Received with thanks: one unit, some wear.",
                                         "If found, please return to the house with the green door. She will want her own things.",
                                         "Do not let them take the hands."])
                it["name"] = "Folded Letter"
            inv.add(it)
    if d["android"]["own"] is None and rng.random() < 0.4:
        inv.add(I.make("power_cell", 1))
    d["inv"] = inv.to_json()
    return d


def value(d):
    """What a whole unit fetches."""
    ps = d["android"]["parts"]
    return round(sum(P.value(ps[s]) for s in ("head", "torso") if ps.get(s)), 0)


def sketch(d):
    """One line about a unit (a price card, the menu)."""
    ad = d["android"]
    ps = [ad["parts"].get("head")] + ([ad["parts"]["torso"]] + list((ad["parts"]["torso"].get("on") or {}).values()) if ad["parts"].get("torso") else [])
    qs = [p["q"] for p in ps if p]
    return "%s, %d" % (Q_NAMES[int(round(sum(qs) / max(1, len(qs))))].lower(), ad["made"])


__all__ = ["unit", "age", "strip", "story", "dress", "loose_part", "scrounged", "pick_model", "give_things", "value", "sketch", "ROLES", "SLOTS"]
