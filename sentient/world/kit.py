"""The kit: furnishings, shop fittings, street furniture, machines and the carved pieces of buildings (docs/kit.md).

Every kind here is ONE block (shape "kit", name "k_<kind>").  Its meta byte says how it stands and whose it is:

    bits 0-1   facing: the way its front looks (N E S W), its back to whatever it stands against
    bits 2-7   variant, 0..63 - what the kind makes of it is its `vt`:
                 "style"  0 plain, else 1 + people * 5 + class (variant()): the same armchair is a rush-bottomed ladderback in a
                          Hearthfolk cottage, buttoned oxblood leather on a magnate's landing, a reaper's pan seat on breeze blocks in the ash
                 "mat"    the material a carved piece is cut from (MATS)
                 "color"  a dye (DYES)
                 "food" "drink" "goods" "pic" "book" "load"   which one of FOODS, DRINKS, GOODS, PICS, BOOKS, LOADS it is

so some two hundred kinds are many thousands of different pieces without a block id for each.  The browser builds the
model of a (kind, variant, neighbours) from web/js/kit/ - boxes, prisms, slanted and moving parts; the server knows what
matters to bodies and minds: the collision boxes (the same list goes to the browser with the registry, so both collide
alike: tests/test_collision.py), what a piece is for (`furniture`, `use`), what it holds, how much it glows, and its other
half when it can be switched (`pair`).

The boxes are given facing north, in sixteenths, the piece's back at z = 16; kit_boxes() turns them.  A piece may be up to
two blocks high (`tall`): it stands in its own cell and keeps the one above it.  `top` is the height of the surface things
can be put on: whatever is set on top (mount "top") is drawn sunk to it, so a cup stands on a low table too.

APPEND ONLY: chunks on disk store block ids.  A new kind goes at the end of DEFS (a pair's two halves next to each other).
"""

STYLES = ("hearth", "iron", "sun", "frost", "verdant", "aurelian", "meridian", "ashen", "stone", "neo", "elder", "works")
STYLE_ID = {s: i for i, s in enumerate(STYLES)}
CLASSES = ("destitute", "common", "comfortable", "wealthy", "noble")
STYLE_LABEL = {"hearth": "Hearthfolk", "iron": "Ironbound", "sun": "Sunward", "frost": "Frosthold", "verdant": "Verdant",
               "aurelian": "Aurelian", "meridian": "Meridian", "ashen": "Ashen", "stone": "Deepstone", "neo": "Neon",
               "elder": "Elder", "works": "Works"}
CLASS_LABEL = ("Broken-down", "Plain", "Good", "Fine", "Palatial")

# what carved and built pieces are cut from: (key, label, texture, colour, what it costs: "stone" | "wood" | "ore" ...)
MATS = (
    ("limestone", "Limestone", "ash:#d8cba6", (216, 203, 166), "stone"), ("marble", "Marble", "ash:#e8e4dc", (232, 228, 220), "stone"),
    ("sandstone", "Sandstone", "ash:#dcc48c", (220, 196, 140), "stone"), ("granite", "Granite", "ash:#8c8688", (140, 134, 136), "stone"),
    ("basalt", "Basalt", "ash:#45454c", (69, 69, 76), "stone"), ("greystone", "Greystone", "ash:#8f9093", (143, 144, 147), "stone"),
    ("brick", "Brick", "ash:#9c5644", (156, 86, 68), "stone"), ("whitewash", "Whitewash", "ash:#ece6d8", (236, 230, 216), "stone"),
    ("cream", "Cream Stucco", "ash:#e6d2a4", (230, 210, 164), "stone"), ("ochre", "Ochre Stucco", "ash:#d0a050", (208, 160, 80), "stone"),
    ("rose", "Rose Stucco", "ash:#cf9484", (207, 148, 132), "stone"), ("sage", "Sage Stucco", "ash:#a3b48c", (163, 180, 140), "stone"),
    ("sky", "Pale Blue Stucco", "ash:#a5bccb", (165, 188, 203), "stone"), ("lilac", "Lilac Stucco", "ash:#a99cc0", (169, 156, 192), "stone"),
    ("oak", "Oak", "wood:#8d6b42", (141, 107, 66), "wood"), ("walnut", "Walnut", "wood:#573a25", (87, 58, 37), "wood"),
    ("pine", "Tarred Pine", "wood:#3c2c22", (60, 44, 34), "wood"), ("cedar", "Cedar", "wood:#9b5a3a", (155, 90, 58), "wood"),
    ("bamboo", "Bamboo", "wood:#b3a058", (179, 160, 88), "wood"), ("driftwood", "Driftwood", "wood:#8c857a", (140, 133, 122), "wood"),
    ("lacquer", "Red Lacquer", "enamel:#a82a22", (168, 42, 34), "wood"), ("black_lacquer", "Black Lacquer", "enamel:#1f1d22", (31, 29, 34), "wood"),
    ("green_paint", "Green Paint", "enamel:#2f6b52", (47, 107, 82), "wood"), ("blue_paint", "Blue Paint", "enamel:#34557e", (52, 85, 126), "wood"),
    ("white_paint", "White Paint", "enamel:#ebe7de", (235, 231, 222), "wood"), ("teal_paint", "Teal Paint", "enamel:#2f8584", (47, 133, 132), "wood"),
    ("cast_iron", "Cast Iron", "steel:#33353a", (51, 53, 58), "ore"), ("steel", "Steel", "steel:#8d949c", (141, 148, 156), "ore"),
    ("rust", "Rusted Iron", "rust:#7c4a2e", (124, 74, 46), "ore"), ("copper", "Copper", "steel:#b5683f", (181, 104, 63), "ore"),
    ("verdigris", "Verdigris", "patina:#5aa48a", (90, 164, 138), "ore"), ("brass", "Brass", "steel:#c09a48", (192, 154, 72), "ore"),
    ("gold", "Gold", "gilt:#e2b440", (226, 180, 64), "luxury"), ("jade", "Jade", "polish:#3f9270", (63, 146, 112), "luxury"),
    ("concrete", "Concrete", "ash:#a4a49f", (164, 164, 159), "stone"), ("dark_concrete", "Dark Concrete", "ash:#4d4f54", (77, 79, 84), "stone"),
    ("composite", "White Composite", "polish:#e9ecee", (233, 236, 238), "goods"), ("glass", "Glass", "pane:#a9cfdc", (169, 207, 220), "goods"),
    ("adobe", "Adobe", "ash:#bf9468", (191, 148, 104), "stone"), ("terracotta", "Terracotta", "ash:#b5633f", (181, 99, 63), "stone"),
    ("ancient", "Weathered Ashlar", "ash:#9a9c92", (154, 156, 146), "stone"), ("mossy", "Mossy Stone", "ash:#6f7d5c", (111, 125, 92), "stone"),
    ("bone", "Bone", "bone:#cfc4a6", (207, 196, 166), "goods"), ("chitin", "Black Chitin", "chitin:#1e2224", (30, 34, 36), "goods"),
    ("sinew", "Sinew", "sinew:#6e2f34", (110, 47, 52), "goods"), ("slate", "Slate", "ash:#4a5360", (74, 83, 96), "stone"),
    ("red_tile", "Red Tile", "ash:#a94a35", (169, 74, 53), "stone"), ("kawara", "Kawara Tile", "ash:#3b4252", (59, 66, 82), "stone"),
    ("thatch", "Thatch", "straw:#b89a50", (184, 154, 80), "wood"), ("green_tile", "Green Glazed Tile", "polish:#3c7d5f", (60, 125, 95), "stone"),
    ("blue_tile", "Blue Glazed Tile", "polish:#2f5f9c", (47, 95, 156), "stone"), ("tin", "Tin", "steel:#a7adb2", (167, 173, 178), "ore"),
    ("neon_pink", "Pink Neon", "glow:#ff50c8", (255, 80, 200), "goods"), ("neon_cyan", "Cyan Neon", "glow:#3cf0ff", (60, 240, 255), "goods"),
    ("neon_amber", "Amber Neon", "glow:#ffbe3c", (255, 190, 60), "goods"), ("neon_red", "Red Neon", "glow:#ff3c3c", (255, 60, 60), "goods"),
    ("neon_green", "Green Neon", "glow:#5aff78", (90, 255, 120), "goods"), ("neon_violet", "Violet Neon", "glow:#be50ff", (190, 80, 255), "goods"),
    ("rune", "Rune Light", "glow:#aee6ff", (174, 230, 255), "luxury"),
)
MAT_ID = {m[0]: i for i, m in enumerate(MATS)}
DYES = (("white", (236, 232, 222)), ("cream", (226, 208, 164)), ("yellow", (232, 184, 48)), ("orange", (214, 116, 40)), ("red", (170, 40, 36)),
        ("crimson", (116, 24, 40)), ("pink", (222, 130, 156)), ("purple", (106, 56, 140)), ("indigo", (54, 56, 122)), ("blue", (52, 92, 158)),
        ("teal", (38, 124, 128)), ("green", (62, 112, 60)), ("olive", (116, 118, 56)), ("brown", (108, 72, 44)), ("grey", (112, 114, 118)),
        ("black", (36, 34, 40)), ("red_stripe", (170, 40, 36)), ("green_stripe", (52, 112, 66)), ("blue_stripe", (52, 84, 150)),
        ("yellow_stripe", (226, 176, 52)), ("brown_stripe", (120, 78, 46)), ("black_stripe", (44, 42, 48)), ("red_check", (170, 48, 42)),
        ("blue_check", (60, 92, 150)), ("green_check", (70, 116, 72)), ("gold_damask", (188, 148, 60)), ("purple_damask", (100, 48, 120)),
        ("patched", (124, 112, 92)))
DYE_ID = {d[0]: i for i, d in enumerate(DYES)}

# what can stand on a table to be eaten: (item it is, how it is drawn)
FOODS = (("bread", "loaf"), ("rye_bread", "loaf"), ("sweet_roll", "buns"), ("croissant", "buns"), ("muffin", "buns"), ("apple_pie", "pie"),
         ("meat_pie", "pie"), ("cake", "cake"), ("stew", "bowl"), ("mushroom_soup", "bowl"), ("porridge", "bowl"), ("ramen", "bowl"),
         ("cheese_wheel", "cheese"), ("butter", "plate"), ("apple", "fruit"), ("pear", "fruit"), ("grapes", "fruit"), ("berries", "bowl"),
         ("melon_slice", "plate"), ("baked_potato", "plate"), ("cooked_meat", "roast"), ("cooked_fish", "fish"), ("sausage", "plate"),
         ("boiled_egg", "plate"), ("onigiri", "plate"), ("toast", "plate"), ("honey_jar", "jar"), ("canned_beans", "can"),
         ("instant_noodles", "can"), ("ration", "can"), ("ration_paste", "can"), ("burnt_toast", "plate"))
DRINKS = (("coffee", "cup"), ("espresso", "cup"), ("latte", "mug"), ("hot_cocoa", "mug"), ("tea", "cup"), ("ale", "tankard"), ("mead", "tankard"),
          ("wine", "goblet"), ("cider", "tankard"), ("spirits", "tumbler"), ("juice", "glass"), ("milk_bottle", "bottle"), ("bottled_tea", "bottle"),
          ("water_flask", "glass"))
GOODS = ("bread", "vegetables", "fruit", "fish", "meat", "cheese", "sweets", "cans", "bottles", "jars", "cloth", "books", "tools", "pots", "flowers",
         "herbs", "jewels", "clocks", "hats", "shoes", "toys", "candles", "paper", "guns", "gears", "spices", "grain", "wool", "leather", "crockery",
         "medicine", "radios", "limbs", "scrap")
PICS = ("landscape", "seascape", "portrait_man", "portrait_woman", "still_life", "ship", "battle", "castle", "horse", "flowers", "abstract_a",
        "abstract_b", "city", "moon", "saint", "map", "machine", "anatomy", "mountain", "wave", "crane", "stag", "family", "ruin", "eye",
        "poster_noodles", "poster_film", "poster_wanted", "poster_union", "poster_android", "poster_missing", "calendar")
# the picture on a trade's bracket sign (k_trade_sign)
TRADES = ("loaf", "cleaver", "mug", "anvil", "saw", "scissors", "boot", "hat", "needle", "bottle", "mortar", "ring", "book", "quill", "key", "fish",
          "apple", "cheese", "candle", "bee", "pot", "hammer", "gun", "gear", "coin", "scales", "cross", "sun", "sack", "razor", "horseshoe", "shield",
          "bow", "sprout", "axe", "pick", "star", "crown", "note", "abc", "flower", "cup", "compass", "bowl", "joystick", "relic", "basket", "robot",
          "bed", "tooth", "eye", "skull", "wheel", "wool")
BOOKS = ("novels", "ledgers", "atlas", "grimoire", "magazine", "manual", "poems", "letters")
LOADS = ("none", "side_of_beef", "ham", "torso_plate", "android_arm", "android_leg", "head_cage", "engine_part", "net_sack", "lantern", "bell", "cable", "shell")
# what comes down a conveyor
CARGO = ("none", "crates", "torsos", "heads", "limbs", "loaves", "bottles", "ore", "cloth", "hands", "tins", "meat", "books", "parcels")


def variant(style, cls):
    """The variant of a "style" piece made by a people for a class of house (0 destitute .. 4 noble)."""
    return 1 + STYLE_ID.get(style, 0) * 5 + max(0, min(4, int(cls)))


def style_of(v):
    """(people, class) of a "style" variant; (None, 1) for a plain piece."""
    if not 1 <= v <= len(STYLES) * 5:
        return None, 1
    return STYLES[(v - 1) // 5], (v - 1) % 5


def meta(face, v=0):
    return (face & 3) | ((v & 63) << 2)


DEFS = []
BY_KIND = {}


def K(kind, label, boxes=(), **kw):
    """One kind.  boxes: (x0, y0, z0, x1, y1, z1) in sixteenths, facing north, its back at z = 16.  kw:
    vt, furniture (what towns, NPCs and the player's hand take it for), use (the verb of sim/kituse.py), mount ("floor", "wall",
    "ceiling", "top"), light, pair (the kind it turns into when used or switched), seat (height one sits at), container (slots),
    tall (two cells high), top (the height things can be set on), conn (which neighbours of its own kind it joins: any of
    "x" along its width, "z" in depth, "y" up and down), walk (a body may step onto it), tags, mat, tex, color, hardness, tool,
    value, weight."""
    d = {"kind": kind, "label": label, "boxes": tuple(tuple(v / 16.0 for v in b) for b in boxes), "vt": "style", "furniture": None, "use": None,
         "mount": "floor", "light": 0, "pair": None, "seat": None, "container": 0, "tall": 0, "conn": "", "walk": False, "tags": (),
         "mat": "wood", "tex": "planks:oak", "color": (141, 107, 66), "hardness": 1.2, "tool": "axe", "value": 6.0, "weight": 2.0, "top": None, "wet": False, "climb": False}
    d.update(kw)
    if d["top"] is None and boxes:
        d["top"] = max(b[4] for b in boxes)
    DEFS.append(d)
    BY_KIND[kind] = d
    return d


def gone():
    """A kind that was taken out again.  Its place in the table stays, so no block after it changes its number, and nothing else
    does: no piece, no item, no model; a chunk saved with one in it is read without it (chunk.py from_save)."""
    DEFS.append({"kind": "gone_%d" % len(DEFS), "gone": True, "pair": None})


def pair(kind, label, boxes, light, **kw):
    """A piece with two states: `kind` as it is lit or running, `kind`_off switched off."""
    a = K(kind, label, boxes, light=light, pair=kind + "_off", **kw)
    b = K(kind + "_off", label, boxes, light=0, pair=kind, **kw)
    return a, b


_WOOD = dict(mat="wood", tex="planks:oak", color=(141, 107, 66), tool="axe")
_MET = dict(mat="metal", tex="metal_plate", color=(141, 148, 156), tool="pickaxe", hardness=2.0)
_CLOTH = dict(mat="cloth", tex="wool:#a8503c", color=(168, 80, 60), tool=None, hardness=0.6)
_STONE = dict(mat="stone", tex="stone", color=(143, 144, 147), tool="pickaxe", hardness=1.8)
_GLASS = dict(mat="glass", tex="ice", color=(169, 207, 220), tool=None, hardness=0.4)
_PLANT = dict(mat="plant", tex="leaves:oak", color=(79, 122, 58), tool=None, hardness=0.3)

# ================================================================================================ seats
SEAT = dict(furniture="seat", use="sit", tags=("furniture", "seat"))
K("chair", "Chair", [(2, 0, 2, 14, 8, 14), (2, 8, 12, 14, 16, 14)], seat=0.5, value=6, **SEAT, **_WOOD)
K("armchair", "Armchair", [(1, 0, 1, 15, 7, 15), (1, 7, 12, 15, 15, 15), (1, 7, 2, 4, 11, 12), (12, 7, 2, 15, 11, 12)], seat=0.45, value=16,
  furniture="seat", use="sit", tags=("furniture", "seat", "comfort"), **_CLOTH)
K("stool", "Stool", [(3, 0, 3, 13, 8, 13)], seat=0.5, value=3, **SEAT, **_WOOD)
K("bar_stool", "Bar Stool", [(4, 0, 4, 12, 12, 12)], seat=0.75, value=5, **SEAT, **_WOOD)
K("bench", "Bench", [(0, 0, 4, 16, 8, 13)], seat=0.5, conn="x", value=7, **SEAT, **_WOOD)
K("sofa", "Sofa", [(0, 0, 1, 16, 7, 15), (0, 7, 11, 16, 14, 15)], seat=0.44, conn="x", value=22, furniture="seat", use="sit",
  tags=("furniture", "seat", "comfort"), **_CLOTH)
K("settle", "Settle", [(0, 0, 3, 16, 8, 14), (0, 8, 12, 16, 16, 15)], seat=0.5, conn="x", value=12, **SEAT, **_WOOD)
K("throne", "Seat of Honour", [(1, 0, 1, 15, 9, 15), (1, 9, 12, 15, 32, 16)], seat=0.56, tall=1, value=90, furniture="seat", use="sit",
  tags=("furniture", "seat", "luxury", "noble"), **_WOOD)
K("rocker", "Rocking Chair", [(2, 0, 2, 14, 8, 14), (2, 8, 12, 14, 16, 15)], seat=0.48, value=11, furniture="seat", use="sit",
  tags=("furniture", "seat", "comfort"), **_WOOD)
K("office_chair", "Desk Chair", [(3, 0, 3, 13, 8, 13), (3, 8, 11, 13, 16, 13)], seat=0.5, value=12, **SEAT, **_MET)
K("floor_cushion", "Floor Cushion", [(2, 0, 2, 14, 3, 14)], seat=0.17, walk=True, value=3, **SEAT, **_CLOTH)
K("chaise", "Daybed", [(0, 0, 2, 16, 7, 14)], seat=0.44, conn="x", value=20, furniture="seat", use="sit", tags=("furniture", "seat", "comfort"), **_CLOTH)
K("booth", "Booth Seat", [(0, 0, 0, 16, 8, 13), (0, 8, 11, 16, 18, 16)], seat=0.5, conn="x", value=18, furniture="seat", use="sit",
  tags=("furniture", "seat", "comfort", "cafe"), **_CLOTH)
K("camp_seat", "Folding Seat", [(3, 0, 3, 13, 7, 13)], seat=0.44, value=3, **SEAT, **_CLOTH)

# ================================================================================================ tables
TAB = dict(furniture="table", tags=("furniture", "table"))
K("table", "Table", [(0, 0, 0, 16, 13, 16)], conn="xz", value=9, **TAB, **_WOOD)
K("round_table", "Round Table", [(1, 0, 1, 15, 13, 15)], value=10, **TAB, **_WOOD)
K("side_table", "Side Table", [(3, 0, 3, 13, 10, 13)], value=5, **TAB, **_WOOD)
K("low_table", "Low Table", [(0, 0, 1, 16, 6, 15)], conn="x", value=8, **TAB, **_WOOD)
K("cloth_table", "Laid Table", [(0, 0, 0, 16, 13, 16)], conn="xz", value=14, **TAB, **_CLOTH)
K("desk", "Desk", [(0, 0, 1, 16, 13, 15)], conn="x", furniture="desk", use="write", container=9, value=16, tags=("furniture", "work"), **_WOOD)
K("counter", "Worktop", [(0, 0, 1, 16, 14, 16)], conn="x", furniture="counter", container=9, use="open", value=12, tags=("furniture", "cook"), **_WOOD)
K("shop_bar", "Shop Counter", [(0, 0, 2, 16, 16, 15)], conn="x", furniture="counter", use="buy", value=16, tags=("furniture", "shop"), **_WOOD)
K("workbench", "Workbench", [(0, 0, 1, 16, 14, 15)], conn="x", furniture="table", use="tinker", value=14, tags=("furniture", "work"), **_WOOD)
K("vanity", "Dressing Table", [(1, 0, 6, 15, 12, 16), (3, 12, 14, 13, 25, 16)], tall=1, top=12, furniture="mirror", use="mirror", container=6, value=22, tags=("furniture", "clothing", "beauty"), **_WOOD)
K("parasol_table", "Parasol Table", [(1, 0, 1, 15, 13, 15)], tall=1, value=14, furniture="table", tags=("furniture", "table", "cafe", "street"), **_WOOD)

# ================================================================================================ things that hold things
BOX = dict(furniture="storage", use="open", tags=("furniture", "storage"))
K("wardrobe", "Wardrobe", [(0, 0, 3, 16, 31, 16)], tall=1, container=18, furniture="wardrobe", use="open", value=26, tags=("furniture", "storage", "clothing"), **_WOOD)
K("dresser", "Chest of Drawers", [(0, 0, 4, 16, 14, 16)], container=12, furniture="wardrobe", use="open", value=16, tags=("furniture", "storage", "clothing"), **_WOOD)
K("cabinet", "Cupboard", [(1, 0, 5, 15, 29, 16)], tall=1, container=18, value=18, **BOX, **_WOOD)
K("bookcase", "Bookcase", [(0, 0, 7, 16, 32, 16)], tall=1, conn="x", furniture="bookshelf", use="browse", value=24, tags=("furniture", "knowledge"), **_WOOD)
K("low_bookcase", "Low Bookcase", [(0, 0, 7, 16, 15, 16)], conn="x", furniture="bookshelf", use="browse", value=14, tags=("furniture", "knowledge"), **_WOOD)
K("wall_shelf", "Wall Shelf", mount="wall", vt="goods", conn="x", value=4, tags=("decor", "shelf"), **_WOOD)
K("wall_cabinet", "Wall Cupboard", mount="wall", conn="x", container=9, furniture="storage", use="open", value=8, tags=("furniture", "storage"), **_WOOD)
K("crate", "Packing Case", [(1, 0, 1, 15, 14, 15)], container=18, value=4, **BOX, **_WOOD)
K("cask", "Cask", [(2, 0, 2, 14, 15, 14)], container=18, value=5, **BOX, **_WOOD)
K("trunk", "Trunk", [(1, 0, 4, 15, 10, 14)], container=18, value=12, **BOX, **_WOOD)
K("sacks", "Sacks", [(1, 0, 1, 15, 10, 15)], container=9, value=3, **BOX, **_CLOTH)
K("basket", "Basket", [(3, 0, 3, 13, 9, 13)], container=6, value=2, **BOX, mat="plant", tex="hay_side", color=(168, 129, 74), tool=None)
K("urn", "Storage Jar", [(3, 0, 3, 13, 14, 13)], container=6, value=6, **BOX, mat="stone", tex="terracotta:#a05a3c", color=(181, 99, 63), tool="pickaxe")
K("filing_cabinet", "Filing Cabinet", [(2, 0, 4, 14, 22, 16)], tall=1, container=12, value=14, furniture="storage", use="open", tags=("furniture", "storage", "work"), **_MET)
K("locker", "Locker", [(2, 0, 6, 14, 30, 16)], tall=1, conn="x", container=12, value=10, **BOX, **_MET)
K("safe", "Safe", [(2, 0, 3, 14, 14, 15)], container=9, value=60, furniture="storage", use="open", tags=("furniture", "storage", "luxury"), **_MET)
K("icebox", "Cold Cupboard", [(1, 0, 3, 15, 29, 16)], tall=1, container=18, value=34, furniture="storage", use="open", tags=("furniture", "storage", "cook"), **_MET)
K("larder", "Larder", [(0, 0, 6, 16, 30, 16)], tall=1, conn="x", vt="goods", container=18, value=14, furniture="storage", use="open", tags=("furniture", "storage", "cook"), **_WOOD)
K("weapon_rack", "Arms Rack", mount="wall", value=20, furniture="art", use="open", container=4, tags=("decor", "martial"), **_WOOD)
K("tool_rack", "Tool Rack", mount="wall", value=10, furniture="art", use="open", container=6, tags=("decor", "work"), **_WOOD)

# ================================================================================================ light and fire
LIT = dict(furniture="light", use="switch", tags=("light", "decor"))
pair("table_lamp", "Table Lamp", (), 12, mount="top", value=8, **LIT, **_MET)
pair("floor_lamp", "Standing Lamp", [(6, 0, 6, 10, 28, 10)], 13, tall=1, value=14, **LIT, **_MET)
pair("sconce", "Wall Light", (), 12, mount="wall", value=8, **LIT, **_MET)
pair("pendant", "Hanging Lamp", (), 14, mount="ceiling", value=10, **LIT, **_MET)
pair("chandelier", "Chandelier", (), 15, mount="ceiling", value=70, furniture="light", use="switch", tags=("light", "decor", "luxury"), **_MET)
pair("candles", "Candles", (), 9, mount="top", value=3, **LIT, mat="cloth", tex="porcelain", color=(239, 228, 196), tool=None)
pair("candle_stand", "Candle Stand", [(6, 0, 6, 10, 22, 10)], 11, tall=1, value=9, **LIT, **_MET)
pair("ceiling_light", "Ceiling Light", (), 15, mount="ceiling", conn="x", value=9, **LIT, **_GLASS)
pair("fire_bowl", "Fire Bowl", [(2, 0, 2, 14, 11, 14)], 14, value=12, furniture="fireplace", use="switch", tags=("light", "warmth"), **_MET)
pair("fireside", "Fireplace", [(0, 0, 2, 16, 16, 16)], 13, conn="x", value=34, furniture="fireplace", use="switch", tags=("furniture", "warmth"), **_STONE)
pair("heater", "Heater", [(1, 0, 9, 15, 12, 15)], 4, value=16, furniture="fireplace", use="switch", tags=("furniture", "warmth"), **_MET)
pair("string_lights", "String of Lights", (), 9, mount="wall", vt="color", conn="x", value=6, **LIT, **_GLASS)

# ================================================================================================ the kitchen and the board
pair("range", "Stove", [(0, 0, 1, 16, 14, 16)], 7, value=36, furniture="stove", use="cook", tags=("furniture", "cook"), **_MET)
K("kitchen_sink", "Kitchen Sink", [(0, 0, 1, 16, 14, 16)], conn="x", furniture="sink", use="wash_hands", value=16, tags=("furniture", "water", "hygiene"), **_WOOD)
K("cauldron", "Cauldron", [(2, 0, 2, 14, 12, 14)], light=5, furniture="stove", use="cook", value=16, tags=("furniture", "cook"), **_MET)
K("kettle", "Kettle", mount="top", furniture="kettle", use="brew", value=6, tags=("decor", "cook"), **_MET)
K("coffee_maker", "Coffee Engine", mount="top", furniture="kettle", use="brew_coffee", value=24, tags=("decor", "cook", "cafe"), **_MET)
K("pot_rack", "Hanging Pans", mount="ceiling", conn="x", value=8, use="open", container=4, tags=("decor", "cook"), **_MET)
K("spice_rack", "Spice Rack", mount="wall", value=7, use="open", container=6, tags=("decor", "cook"), **_WOOD)
K("cutting_board", "Chopping Board", mount="top", value=3, use="chop", furniture="prep", tags=("decor", "cook"), **_WOOD)
K("dish", "Dish", mount="top", vt="food", use="eat", furniture="meal", value=3, tags=("food", "table"), mat="glass", tex="porcelain", color=(232, 226, 210), tool=None, hardness=0.1)
K("dish_empty", "Dirty Plate", mount="top", use="clear", value=1, tags=("table",), mat="glass", tex="porcelain", color=(232, 226, 210), tool=None, hardness=0.1)
K("drink", "Drink", mount="top", vt="drink", use="drink", furniture="cup", value=2, tags=("drink", "table"), mat="glass", tex="porcelain", color=(232, 226, 210), tool=None, hardness=0.1)
K("cup_empty", "Empty Cup", mount="top", use="clear", value=1, tags=("table",), mat="glass", tex="porcelain", color=(232, 226, 210), tool=None, hardness=0.1)
K("tea_set", "Tea Set", mount="top", use="tea", furniture="kettle", value=14, tags=("decor", "table", "drink"), mat="glass", tex="porcelain", color=(232, 226, 210), tool=None, hardness=0.2)
K("bottles", "Bottles", mount="top", use="pour", furniture="kettle", value=8, tags=("decor", "drink"), **_GLASS)
K("fruit_bowl", "Fruit Bowl", mount="top", use="take_fruit", furniture="meal", value=5, tags=("decor", "food"), mat="glass", tex="porcelain", color=(232, 226, 210), tool=None, hardness=0.2)
K("place_setting", "Place Setting", mount="top", use="look", value=5, tags=("decor", "table"), mat="glass", tex="porcelain", color=(232, 226, 210), tool=None, hardness=0.1)

# ================================================================================================ water and washing
K("privy", "Water Closet", [(3, 0, 3, 13, 8, 16), (3, 8, 12, 13, 15, 16)], seat=0.5, furniture="toilet", use="relieve", value=18, tags=("furniture", "hygiene"), **_STONE)
K("tub", "Bath", [(0, 0, 1, 16, 10, 15)], conn="x", furniture="bath", use="bathe", value=30, tags=("furniture", "hygiene", "luxury"), **_STONE)
K("shower", "Shower", [(1, 0, 13, 15, 32, 16), (1, 0, 1, 15, 2, 13)], tall=1, furniture="bath", use="bathe", value=26, tags=("furniture", "hygiene"), **_GLASS)
K("basin", "Wash Basin", [(2, 0, 6, 14, 13, 16)], furniture="sink", use="wash_hands", value=14, tags=("furniture", "water", "hygiene"), **_STONE)
K("mirror", "Mirror", mount="wall", furniture="mirror", use="mirror", value=16, tags=("decor", "beauty"), **_GLASS)
K("towel_rail", "Towel Rail", mount="wall", use="dry", value=4, tags=("decor", "hygiene"), **_CLOTH)
pair("washer", "Washing Machine", [(1, 0, 2, 15, 15, 16)], 0, value=30, furniture="washer", use="switch", tags=("furniture", "hygiene", "mechanical"), **_MET)
K("water_butt", "Water Butt", [(2, 0, 2, 14, 16, 14)], furniture="water_source", use="drink_water", value=8, tags=("water",), **_WOOD)

# ================================================================================================ company, music and idle hours
K("piano", "Piano", [(0, 0, 5, 16, 20, 16), (0, 0, 1, 16, 11, 5)], tall=1, conn="x", furniture="instrument", use="play_music", value=80, tags=("furniture", "music", "luxury"), **_WOOD)
K("instrument", "Instrument", [(4, 0, 4, 12, 14, 12)], furniture="instrument", use="play_music", value=24, tags=("decor", "music"), **_WOOD)
pair("music_player", "Music Player", (), 2, mount="top", value=28, furniture="music", use="switch", tags=("decor", "music", "mechanical"), **_WOOD)
pair("viewer", "Viewing Set", [(1, 0, 5, 15, 13, 14)], 8, value=46, furniture="screen", use="switch", tags=("furniture", "modern"), **_WOOD)
K("board_game", "Board Game", mount="top", furniture="game", use="play_game", value=6, tags=("decor", "game"), **_WOOD)
K("dartboard", "Target Board", mount="wall", furniture="game", use="throw_darts", value=6, tags=("decor", "game"), **_WOOD)
K("billiards", "Billiard Table", [(0, 0, 1, 16, 13, 15)], conn="x", furniture="game", use="play_game", value=60, tags=("furniture", "game"), **_WOOD)
K("easel", "Easel", [(3, 0, 6, 13, 26, 12)], tall=1, vt="pic", furniture="easel", use="paint", value=12, tags=("decor", "beauty"), **_WOOD)
K("telescope", "Telescope", [(4, 0, 4, 12, 22, 12)], tall=1, furniture="scope", use="stargaze", value=60, tags=("decor", "knowledge", "mechanical"), **_MET)
K("globe", "Globe", [(3, 0, 3, 13, 16, 13)], furniture="scope", use="globe", value=36, tags=("decor", "knowledge"), **_WOOD)
K("aquarium", "Aquarium", [(0, 0, 3, 16, 15, 14)], light=5, conn="x", furniture="pet", use="watch_fish", value=34, tags=("decor", "beauty", "water"), **_GLASS)
K("birdcage", "Birdcage", [(4, 0, 4, 12, 24, 12)], tall=1, furniture="pet", use="watch_bird", value=22, tags=("decor", "beauty"), **_MET)
K("typewriter", "Writing Machine", mount="top", furniture="writing", use="write", value=26, tags=("decor", "work", "mechanical"), **_MET)
K("writing_set", "Pen and Paper", mount="top", furniture="writing", use="write", value=5, tags=("decor", "work"), mat="cloth", tex="paper_screen", color=(239, 230, 207), tool=None, hardness=0.2)
K("books", "Books", mount="top", vt="book", furniture="reading", use="read", value=6, tags=("decor", "knowledge"), mat="cloth", tex="paper_screen", color=(120, 60, 50), tool=None, hardness=0.2)
K("newspaper", "Newspaper", mount="top", furniture="reading", use="news", value=1, tags=("decor", "text"), mat="cloth", tex="paper_screen", color=(220, 216, 200), tool=None, hardness=0.1)
K("telephone", "Telephone", mount="top", furniture="phone", use="phone", value=30, tags=("decor", "modern"), **_MET)
K("wall_clock", "Wall Clock", mount="wall", furniture="clock", use="time", value=18, tags=("decor", "mechanical"), **_WOOD)
K("long_clock", "Long-Case Clock", [(3, 0, 6, 13, 32, 15)], tall=1, furniture="clock", use="time", value=60, tags=("decor", "mechanical", "luxury"), **_WOOD)
K("trophy", "Trophy", mount="wall", furniture="art", use="look", value=18, tags=("decor", "martial"), **_WOOD)
K("picture", "Picture", mount="wall", vt="pic", furniture="art", use="look", value=20, tags=("decor", "beauty"), **_CLOTH)
K("wall_hanging", "Wall Hanging", mount="wall", tall=1, furniture="art", use="look", value=30, tags=("decor", "beauty", "cloth"), **_CLOTH)
K("bust", "Bust", [(4, 0, 4, 12, 27, 12)], tall=1, furniture="art", use="look", value=44, tags=("decor", "beauty", "luxury"), **_STONE)
K("vase", "Vase of Flowers", mount="top", vt="color", use="smell", value=7, tags=("decor", "beauty"), **_PLANT)
K("plant", "Potted Plant", [(4, 0, 4, 12, 9, 12)], use="smell", furniture="decor", value=7, tags=("decor", "beauty"), **_PLANT)
K("tall_plant", "Standing Plant", [(4, 0, 4, 12, 24, 12)], tall=1, use="smell", furniture="decor", value=12, tags=("decor", "beauty"), **_PLANT)
K("hanging_plant", "Hanging Plant", mount="ceiling", value=7, tags=("decor", "beauty"), **_PLANT)
K("coat_stand", "Coat Stand", [(5, 0, 5, 11, 28, 11)], tall=1, use="open", container=3, value=9, tags=("decor", "clothing"), **_WOOD)
K("folding_screen", "Folding Screen", [(0, 0, 6, 16, 29, 10)], tall=1, conn="x", value=16, tags=("decor", "screen"), **_WOOD)
K("curtain", "Curtain", mount="wall", vt="color", conn="xy", value=5, use="draw", pair="curtain_shut", tags=("decor", "cloth"), **_CLOTH)
K("waste_bin", "Waste Bin", [(4, 0, 4, 12, 10, 12)], use="bin", furniture="bin", value=3, tags=("decor",), **_MET)
pair("fan", "Fan", [(4, 0, 4, 12, 24, 12)], 0, tall=1, value=16, furniture="fan", use="switch", tags=("decor", "mechanical"), **_MET)
K("sewing_machine", "Sewing Machine", [(1, 0, 3, 15, 13, 14)], furniture="craft", use="mend", value=30, tags=("furniture", "work", "mechanical"), **_MET)
K("spinning_wheel", "Spinning Wheel", [(2, 0, 3, 14, 16, 13)], furniture="craft", use="spin", value=14, tags=("decor", "work", "mechanical"), **_WOOD)
K("toy_box", "Toys", [(2, 0, 3, 14, 8, 13)], furniture="toy", use="toys", value=6, tags=("decor", "child"), **_WOOD)
K("crib", "Crib", [(1, 0, 3, 15, 12, 13)], furniture="crib", use="rock", value=14, tags=("furniture", "child"), **_WOOD)
K("house_shrine", "Household Shrine", [(2, 0, 8, 14, 26, 16)], tall=1, light=5, furniture="shrine", use="pray", value=30, tags=("holy", "decor"), **_WOOD)
K("incense", "Incense Burner", mount="top", furniture="shrine", use="pray", value=8, tags=("holy", "decor"), **_MET)
K("training_post", "Training Post", [(4, 0, 4, 12, 28, 12)], tall=1, furniture="training", use="train", value=14, tags=("training", "martial"), **_WOOD)
K("rug", "Rug", [(0, 0, 0, 16, 1, 16)], walk=True, conn="xz", value=10, tags=("decor", "cloth", "rug"), **_CLOTH)
K("mat", "Doormat", [(1, 0, 3, 15, 1, 13)], walk=True, value=2, tags=("decor",), mat="plant", tex="hay_side", color=(168, 129, 74), tool=None, hardness=0.2)

# ================================================================================================ shops
K("till", "Till", mount="top", furniture="register", use="buy", value=30, tags=("shop", "mechanical"), **_MET)
K("mannequin", "Tailor's Dummy", [(4, 0, 4, 12, 29, 12)], tall=1, vt="color", use="open", container=2, furniture="decor", value=14, tags=("shop", "clothing"), **_CLOTH)
K("clothes_rail", "Rail of Clothes", [(0, 0, 4, 16, 22, 12)], tall=1, conn="x", use="open", container=9, value=16, tags=("shop", "clothing"), **_CLOTH)
K("display_shelf", "Shop Shelves", [(0, 0, 7, 16, 30, 16)], tall=1, conn="x", vt="goods", furniture="decor", use="buy", value=18, tags=("furniture", "shop"), **_WOOD)
K("goods_bin", "Bin of Goods", [(0, 0, 1, 16, 12, 16)], conn="x", vt="goods", furniture="decor", use="buy", value=9, tags=("furniture", "shop"), **_WOOD)
K("glass_case", "Glass Case", [(0, 0, 2, 16, 16, 15)], conn="x", vt="goods", light=6, furniture="decor", use="buy", value=26, tags=("furniture", "shop"), **_GLASS)
K("hanging_goods", "Hanging Goods", mount="ceiling", vt="goods", conn="x", value=6, use="open", container=6, tags=("shop", "decor"), **_MET)
K("price_board", "Price Board", mount="wall", conn="x", use="prices", value=6, tags=("shop", "text"), **_WOOD)
K("rope_post", "Rope Barrier", [(6, 0, 6, 10, 15, 10)], conn="xz", value=6, tags=("shop",), **_MET)
K("scales", "Scales", mount="top", use="weigh", value=14, tags=("shop", "mechanical", "decor"), **_MET)
K("vendor", "Vending Cabinet", [(1, 0, 3, 15, 30, 16)], tall=1, light=8, furniture="vendor", use="vend", value=60, tags=("shop", "modern", "mechanical"), **_MET)
K("play_cabinet", "Game Cabinet", [(2, 0, 2, 14, 29, 16)], tall=1, light=7, furniture="game", use="play_game", value=60, tags=("game", "modern", "mechanical"), **_WOOD)

# ================================================================================================ the street
pair("street_light", "Street Light", [(6, 0, 6, 10, 16, 10)], 15, conn="y", value=12, furniture="light", use="switch", tags=("light", "road", "street"), **_MET)
K("bollard", "Bollard", [(5, 0, 5, 11, 12, 11)], value=3, tags=("road", "street"), **_STONE)
K("hydrant", "Hydrant", [(4, 0, 4, 12, 13, 12)], use="drink_water", value=9, tags=("street", "water"), **_MET)
K("post_box", "Post Box", [(3, 0, 3, 13, 22, 13)], tall=1, furniture="post", use="post", value=16, tags=("street",), **_MET)
K("call_box", "Call Box", [(0, 0, 0, 16, 32, 16)], tall=1, light=8, furniture="phone", use="phone", value=50, tags=("street", "modern"), **_MET)
K("litter_bin", "Litter Bin", [(4, 0, 4, 12, 14, 12)], furniture="bin", use="bin", value=5, tags=("street",), **_MET)
K("news_stand", "News Stand", [(0, 0, 3, 16, 26, 15)], tall=1, furniture="reading", use="news", value=16, tags=("street", "text"), **_WOOD)
K("notice_board", "Notice Board", [(0, 0, 6, 16, 28, 10)], tall=1, conn="x", furniture="reading", use="notices", value=12, tags=("street", "text", "civic"), **_WOOD)
K("signpost", "Signpost", [(6, 0, 6, 10, 30, 10)], tall=1, furniture="reading", use="signpost", value=8, tags=("street", "text"), **_WOOD)
K("flower_tub", "Flower Tub", [(1, 0, 1, 15, 8, 15)], vt="color", conn="x", use="smell", furniture="decor", value=8, tags=("street", "beauty", "decor"), **_PLANT)
K("window_box", "Window Box", mount="wall", vt="color", conn="x", value=5, tags=("beauty", "decor"), **_PLANT)
gone()                                                                        # (bicycles nobody could ride)
K("handcart", "Handcart", [(0, 0, 1, 16, 15, 15)], vt="goods", container=18, furniture="storage", use="open", value=22, tags=("street", "storage"), **_WOOD)
gone()                                                                        # (parked cars: there are none any more)
K("water_pump", "Water Pump", [(4, 0, 4, 12, 18, 12)], tall=1, furniture="water_source", use="drink_water", value=16, tags=("water", "street", "civic"), **_MET)
K("well_head", "Well", [(0, 0, 0, 16, 13, 16)], tall=1, furniture="water_source", use="drink_water", value=24, tags=("water", "civic"), **_STONE)
K("trough", "Trough", [(0, 0, 3, 16, 10, 13)], conn="x", furniture="trough", use="trough", value=6, tags=("farm",), **_WOOD)
K("washing_line", "Washing Line", (), conn="x", value=4, tags=("decor", "cloth"), **_CLOTH)
K("grave", "Grave Marker", [(3, 0, 6, 13, 16, 10)], furniture="grave", use="grave", value=12, tags=("grave", "text"), **_STONE)
K("monument", "Statue", [(1, 0, 1, 15, 32, 15)], tall=1, furniture="art", use="history", value=90, tags=("beauty", "civic", "history"), **_STONE)
K("flag", "Flag", [(7, 0, 7, 9, 16, 9)], conn="y", vt="color", value=9, tags=("civic", "decor"), **_CLOTH)
K("trade_sign", "Trade Sign", mount="wall", vt="trade", use="hours", value=10, tags=("shop", "street", "text"), **_WOOD)
K("manhole", "Manhole Cover", [(0, 0, 0, 16, 1, 16)], walk=True, value=4, tags=("road", "street"), **_MET)
K("fire_barrel", "Oil-Drum Fire", [(3, 0, 3, 13, 14, 13)], light=13, furniture="fireplace", use="warm", value=4, tags=("light", "warmth", "poor", "street"), **_MET)
K("bin_bags", "Rubbish", [(1, 0, 1, 15, 9, 15)], container=6, furniture="storage", use="rummage", value=1, tags=("poor", "street"), mat="cloth", tex="wool:#2c2c30", color=(44, 44, 48), tool=None, hardness=0.3)

# ================================================================================================ the works: engines, plant - and what the works are for
RUN = dict(furniture="machine", use="switch", tags=("mechanical", "industrial"))
pair("gear_train", "Gear Train", (), 0, mount="wall", value=20, **RUN, **_MET)
pair("beam_engine", "Engine", [(0, 0, 0, 16, 30, 16)], 4, tall=1, value=60, **RUN, **_MET)
pair("vent_fan", "Vent Fan", (), 0, mount="wall", value=16, **RUN, **_MET)
K("pipework", "Pipework", [(5, 5, 5, 11, 11, 11)], conn="xyz", vt="mat", value=4, tags=("metal", "industrial"), **_MET)
K("valve", "Valve Wheel", mount="wall", use="valve", furniture="machine", value=10, tags=("mechanical", "industrial"), **_MET)
K("gauges", "Gauges", mount="wall", use="gauges", furniture="machine", value=14, tags=("mechanical", "industrial"), **_MET)
K("pressure_tank", "Pressure Tank", [(1, 0, 1, 15, 30, 15)], tall=1, value=30, tags=("industrial", "metal"), **_MET)
K("chain_hook", "Chain Hoist", mount="ceiling", vt="load", value=12, tags=("industrial", "mechanical"), **_MET)
pair("work_arm", "Assembly Arm", [(3, 0, 3, 13, 28, 13)], 3, tall=1, value=70, **RUN, **_MET)
pair("stamping_press", "Stamping Press", [(0, 0, 0, 16, 32, 16)], 3, tall=1, value=80, **RUN, **_MET)
K("vat", "Open Vat", [(0, 0, 0, 16, 14, 16)], light=8, conn="xz", value=30, use="look", furniture="machine", tags=("industrial", "danger"), **_MET)
K("specimen_tube", "Specimen Tube", [(2, 0, 2, 14, 32, 14)], light=9, tall=1, value=60, use="look", furniture="machine", tags=("industrial", "horror"), **_GLASS)
K("spine_pillar", "Vertebral Pillar", [(3, 0, 3, 13, 16, 13)], conn="y", value=20, tags=("horror", "build"), mat="stone", tex="bone_side", color=(150, 142, 120), tool="pickaxe", hardness=3.0)
K("rib_wall", "Ribbed Wall", mount="wall", conn="y", value=14, tags=("horror", "build"), mat="stone", tex="bone_side", color=(150, 142, 120), tool="pickaxe", hardness=2.0)
K("breathing_vent", "Breathing Vent", mount="wall", light=2, value=16, use="look", furniture="machine", tags=("horror", "mechanical"), mat="plant", tex="hollow_flesh", color=(110, 47, 52), tool="axe", hardness=1.5)
K("husk_pod", "Husk Pod", [(1, 0, 4, 15, 32, 16)], light=4, tall=1, value=60, use="look", furniture="machine", tags=("horror", "industrial"), mat="glass", tex="hollow_flesh", color=(140, 90, 52), tool="axe", hardness=1.5)
K("limb_rail", "Rail of Limbs", mount="wall", conn="x", value=22, use="look", furniture="machine", tags=("horror", "industrial"), **_MET)
K("cranium_lamp", "Cranium Lamp", mount="wall", light=9, value=18, use="look", furniture="light", tags=("horror", "light"), mat="stone", tex="bone_side", color=(207, 196, 166), tool="pickaxe")
K("part_heap", "Heap of Parts", [(1, 0, 1, 15, 8, 15)], container=9, furniture="storage", use="rummage", value=6, tags=("horror", "industrial"), **_MET)
K("theatre_table", "Operating Table", [(0, 0, 2, 16, 12, 14)], conn="x", furniture="medical", use="examine", value=40, tags=("medical", "horror"), **_MET)
K("instrument_tray", "Instruments", mount="top", use="look", value=16, tags=("medical", "horror", "decor"), **_MET)
K("drip_stand", "Drip Stand", [(6, 0, 6, 10, 28, 10)], tall=1, value=14, tags=("medical",), **_MET)
K("light_box", "Light Box", mount="wall", light=8, use="look", value=16, tags=("medical", "horror"), **_GLASS)
pair("reclaimer", "Reclaiming Furnace", [(0, 0, 0, 16, 32, 16)], 12, tall=1, value=70, furniture="fireplace", use="switch", tags=("horror", "industrial", "warmth"), **_MET)
pair("nerve_coil", "Nerve Coil", [(3, 0, 3, 13, 30, 13)], 11, tall=1, value=60, furniture="machine", use="switch", tags=("horror", "industrial"), **_MET)
K("watcher", "Watching Lens", mount="wall", light=3, use="look", furniture="machine", value=24, tags=("horror", "mechanical"), **_MET)
K("alarm_lamp", "Alarm Lamp", mount="wall", light=7, value=12, tags=("industrial", "light"), **_GLASS)
K("cable_run", "Cables", [(0, 0, 0, 16, 1, 16)], walk=True, conn="xz", value=2, tags=("industrial", "horror"), **_MET)
K("medicine_shelf", "Medicine Shelf", [(1, 0, 7, 15, 28, 16)], tall=1, container=9, furniture="medical", use="medicine", value=24, tags=("medical", "shop"), **_WOOD)
K("sick_bed", "Examination Couch", [(0, 0, 3, 16, 9, 13)], conn="x", furniture="medical", use="examine", value=24, tags=("medical", "furniture"), **_CLOTH)

# ================================================================================================ carved pieces of buildings (vt "mat")
ARCH = dict(vt="mat", tags=("build", "trim"))
_A = dict(mat="stone", tex="limestone", color=(216, 203, 166), tool="pickaxe", hardness=1.4, weight=1.0)
K("pilaster", "Pilaster", [(2, 0, 11, 14, 16, 16)], mount="wall", conn="y", value=3, **ARCH, **_A)
K("column", "Column", [(2, 0, 2, 14, 16, 14)], conn="y", value=5, **ARCH, **_A)
K("post", "Post", [(5, 0, 5, 11, 16, 11)], conn="y", value=2, **ARCH, **_A)
K("cornice", "Cornice", [(0, 8, 2, 16, 16, 16), (0, 0, 10, 16, 8, 16)], mount="wall", value=3, **ARCH, **_A)
K("cornice_corner", "Cornice Corner", [(2, 8, 2, 16, 16, 16), (10, 0, 10, 16, 8, 16)], mount="wall", value=3, **ARCH, **_A)
K("band", "String Course", [(0, 4, 12, 16, 12, 16)], mount="wall", value=2, **ARCH, **_A)
K("band_corner", "String Course Corner", [(12, 4, 12, 16, 12, 16)], mount="wall", value=2, **ARCH, **_A)
K("window_trim", "Window Surround", (), mount="wall", conn="xy", value=2, **ARCH, **_A)
K("window_hood", "Window Hood", [(0, 0, 9, 16, 8, 16)], mount="wall", conn="x", value=3, **ARCH, **_A)
K("sill", "Window Sill", [(0, 11, 9, 16, 16, 16)], mount="wall", conn="x", value=2, **ARCH, **_A)
K("shutter_left", "Shutter", (), mount="wall", conn="y", value=2, **ARCH, **_WOOD)
K("shutter_right", "Shutter", (), mount="wall", conn="y", value=2, **ARCH, **_WOOD)
K("balcony", "Balcony", [(0, 0, 0, 16, 3, 16), (0, 3, 0, 16, 16, 2)], mount="wall", conn="x", value=6, **ARCH, **_A)
K("balustrade", "Balustrade", [(0, 0, 11, 16, 16, 16)], conn="x", value=4, **ARCH, **_A)
K("iron_rail", "Railing", [(0, 0, 13, 16, 16, 16)], conn="x", value=4, **ARCH, **_MET)
K("corbel", "Corbel", [(4, 4, 6, 12, 16, 16)], mount="wall", value=2, **ARCH, **_A)
K("arch_left", "Arch", [(0, 8, 0, 16, 16, 16), (0, 0, 0, 5, 8, 16)], value=4, **ARCH, **_A)
K("arch_right", "Arch", [(0, 8, 0, 16, 16, 16), (11, 0, 0, 16, 8, 16)], value=4, **ARCH, **_A)
K("lancet", "Lancet Arch", [(0, 6, 0, 16, 16, 16)], value=4, **ARCH, **_A)
K("dormer", "Dormer Window", [(1, 0, 4, 15, 16, 16)], light=3, value=8, **ARCH, **_A)
K("finial", "Finial", [(5, 0, 5, 11, 16, 11)], value=4, **ARCH, **_A)
K("pinnacle", "Pinnacle", [(4, 0, 4, 12, 32, 12)], tall=1, value=8, **ARCH, **_A)
K("urn_stone", "Roof Urn", [(3, 0, 3, 13, 16, 13)], value=6, **ARCH, **_A)
K("gargoyle", "Gargoyle", [(5, 4, 4, 11, 13, 16)], mount="wall", value=12, **ARCH, **_A)
K("ridge_crest", "Ridge Cresting", [(0, 0, 6, 16, 6, 10)], conn="x", value=3, **ARCH, **_MET)
K("eave_tip", "Upturned Eave", [(2, 0, 2, 14, 10, 14)], value=5, **ARCH, **_A)
K("chimney_pots", "Chimney Pots", [(2, 0, 2, 14, 14, 14)], value=5, **ARCH, **_A)
K("downpipe", "Downpipe", [(6, 0, 12, 10, 16, 16)], mount="wall", conn="y", value=2, **ARCH, **_MET)
K("awning", "Awning", (), mount="wall", vt="color", conn="x", value=5, tags=("cloth", "awning", "shop"), **_CLOTH)
K("lattice", "Lattice Screen", [(0, 0, 6, 16, 16, 10)], conn="xy", value=3, **ARCH, **_WOOD)
K("beam", "Beam", [(0, 9, 4, 16, 16, 12)], conn="x", value=3, **ARCH, **_WOOD)
K("buttress", "Buttress", [(3, 0, 4, 13, 16, 16)], mount="wall", conn="y", value=5, **ARCH, **_A)
K("vent_unit", "Air Unit", [(1, 0, 6, 15, 13, 16)], value=14, vt="mat", tags=("modern", "street", "mechanical"), **_MET)
K("aerial", "Aerial", [(7, 0, 7, 9, 32, 9)], tall=1, value=10, vt="mat", tags=("modern", "mechanical"), **_MET)
K("neon_tube", "Neon Tube", (), mount="wall", light=10, conn="xy", value=8, vt="mat", tags=("light", "modern"), **_GLASS)
K("wire_run", "Overhead Wires", (), conn="x", value=2, tags=("modern", "street"), vt="mat", **_MET)
K("vane", "Weathervane", [(7, 0, 7, 9, 16, 9)], value=9, vt="mat", tags=("decor", "mechanical"), **_MET)
K("lantern_eave", "Eaves Lantern", mount="ceiling", light=12, vt="color", value=6, tags=("light", "decor"), mat="cloth", tex="paper_screen", color=(214, 80, 52), tool=None, hardness=0.3)
K("banner_long", "Long Banner", mount="wall", vt="color", tall=1, value=8, tags=("civic", "decor", "cloth"), **_CLOTH)
K("stepped_plinth", "Plinth", [(1, 0, 1, 15, 12, 15)], value=4, **ARCH, **_A)

# ================================================================================================ windows (vt "mat": their frames)
# (glass one sees in through when near; from afar panes that catch the sky by day and are lit behind by night: web/js/kit/arch.js)
WIN = dict(vt="mat", tags=("build", "trim", "glass", "window"), mat="glass", tex="glass", color=(169, 207, 220), tool=None, hardness=0.5)
_PANE = [(0, 0, 6, 16, 16, 10)]
K("window", "Casement Window", _PANE, conn="xy", value=4, **WIN)
K("window_grid", "Leaded Window", _PANE, conn="xy", value=4, **WIN)
K("window_wide", "Picture Window", _PANE, conn="xy", value=6, **WIN)
K("window_lattice", "Lattice Window", _PANE, conn="xy", value=4, **WIN)
K("window_shoji", "Paper Window", _PANE, conn="xy", light=2, value=4, **WIN)
K("window_stained", "Stained Window", _PANE, conn="xy", value=9, **WIN)
K("window_arch", "Arched Window", _PANE, conn="xy", value=6, **WIN)
K("window_port", "Round Window", _PANE, value=6, **WIN)
K("window_boarded", "Boarded Window", _PANE, conn="xy", value=1, **WIN)

# ================================================================================================ signs that light the street
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&!?*"
_SG = dict(mount="wall", tags=("light", "modern", "street", "shop"), mat="glass", tex="glass", color=(255, 120, 180), tool=None, hardness=0.5)
K("blade_sign", "Blade Sign", (), conn="y", vt="color", light=10, value=16, **_SG)
K("fascia_sign", "Lit Fascia", (), conn="x", vt="color", light=9, value=12, **_SG)
K("letter", "Sign Letter", [(1, 0, 6, 15, 16, 10)], vt="letter", light=6, value=6, tags=("light", "street", "shop"), **_MET)

FIRST = len(DEFS)               # (blocks.py registers these, then its own inner wall, then what follows: ids are for ever)
# where a course or a cornice turns an inward corner: its wall behind it and at its left
K("cornice_inner", "Cornice Inner Corner", [(0, 8, 2, 16, 16, 16), (0, 8, 0, 14, 16, 2)], mount="wall", value=3, **ARCH, **_A)
K("band_inner", "String Course Inner Corner", [(0, 4, 12, 16, 12, 16), (0, 4, 0, 4, 12, 12)], mount="wall", value=2, **ARCH, **_A)
# a low gable's stones, half a block's rise to each: left (rising to the right) and right, lower and upper half, and the peak
for _k, _lab, _bx in (("ped_l1", "Pediment, Left Foot", [(0, 0, 0, 16, 4, 16), (8, 4, 0, 16, 8, 16)]), ("ped_l2", "Pediment, Left Shoulder", [(0, 0, 0, 16, 12, 16), (8, 12, 0, 16, 16, 16)]),
                      ("ped_r1", "Pediment, Right Foot", [(0, 0, 0, 16, 4, 16), (0, 4, 0, 8, 8, 16)]), ("ped_r2", "Pediment, Right Shoulder", [(0, 0, 0, 16, 12, 16), (0, 12, 0, 8, 16, 16)]),
                      ("ped_t1", "Pediment, Low Peak", [(0, 0, 0, 16, 4, 16)]), ("ped_t2", "Pediment, High Peak", [(0, 0, 0, 16, 12, 16)])):
    K(_k, _lab, _bx, value=4, **ARCH, **_A)
K("roof_tank", "Water Tank", [(1, 0, 1, 15, 16, 15)], tall=1, value=30, tags=("modern", "street"), **_WOOD)
K("solar_panel", "Sun Panel", [(0, 0, 1, 16, 9, 15)], conn="x", value=40, tags=("modern", "street"), **_MET)
K("sat_dish", "Listening Dish", [(3, 0, 3, 13, 14, 13)], value=25, tags=("modern", "street"), **_MET)
K("rail_corner", "Railing Corner", [(0, 0, 13, 16, 16, 16), (0, 0, 0, 3, 16, 13)], value=4, **ARCH, **_MET)

SECOND = len(DEFS)              # (... then these, then blocks.py's steps of paving, then what follows)

# ------------------------------------------------ the lines: what a works does to androids, and to whatever else comes down one
LINE = dict(furniture="machine", use="switch", tags=("mechanical", "industrial"))
GRIM = dict(furniture="machine", use="look", tags=("horror", "industrial"))
_HIDE = dict(mat="cloth", tex="hollow_flesh", color=(190, 158, 134), tool="axe", hardness=0.8)
pair("belt", "Conveyor", [(0, 0, 1, 16, 9, 15)], 0, conn="x", vt="cargo", value=24, **LINE, **_MET)
pair("hook_line", "Hook Line", (), 0, mount="ceiling", conn="x", vt="load", value=26, **LINE, **_MET)
pair("dissector", "Dissecting Engine", (), 7, mount="ceiling", value=90, furniture="machine", use="switch", tags=("horror", "industrial", "mechanical"), **_MET)
pair("shredder", "Shredder", [(0, 0, 0, 16, 16, 16)], 0, conn="x", value=60, furniture="machine", use="switch", tags=("horror", "industrial", "danger"), **_MET)
pair("nerve_loom", "Nerve Loom", [(0, 0, 4, 16, 28, 12)], 4, tall=1, value=80, furniture="machine", use="switch", tags=("horror", "industrial", "mechanical"), **_MET)
pair("turntable", "Show Turntable", [(1, 0, 1, 15, 32, 15)], 11, tall=1, value=90, furniture="machine", use="switch", tags=("shop", "horror", "modern"), **_MET)
K("shell_frame", "Shell in its Frame", [(1, 0, 3, 15, 32, 14)], light=4, tall=1, value=70, **GRIM, **_MET)
K("opened_shell", "Opened Shell", [(0, 0, 2, 16, 14, 14)], light=3, conn="x", value=60, **GRIM, **_MET)
K("face_wall", "Wall of Faces", mount="wall", light=2, conn="xy", value=40, **GRIM, **_MET)
K("mouth_wall", "Speech Rack", mount="wall", light=2, conn="xy", value=36, **GRIM, **_MET)
K("hide_rack", "Stretched Hide", [(1, 0, 6, 15, 30, 10)], tall=1, value=24, **GRIM, **_HIDE)
K("pump_heart", "Pump", [(2, 0, 2, 14, 28, 14)], light=5, tall=1, value=60, **GRIM, **_MET)
K("cable_mass", "Hanging Cables", mount="ceiling", conn="xz", value=6, tags=("horror", "industrial"), **_MET)
K("floor_drain", "Drain", [(0, 0, 0, 16, 1, 16)], walk=True, conn="xz", value=4, use="look", tags=("horror", "industrial"), **_MET)
K("tally_board", "Tally", mount="wall", light=3, use="tally", value=16, tags=("industrial", "horror"), **_MET)
K("hand_crate", "Crate of Hands", [(1, 0, 1, 15, 11, 15)], container=9, furniture="storage", use="rummage", value=16, tags=("horror", "industrial"), **_WOOD)
K("eye_tray", "Tray of Eyes", mount="top", use="look", value=18, tags=("horror", "industrial", "decor"), **_MET)

# ================================================================================================ what grows wild (generation 4: world/wild4.py)
# Their variant is a form: which of several ways it grew.  `wet` ones stand under water: the cell is water all the same.
FORMS = 16
_W = dict(vt="form", hardness=0.2, tool=None, mat="plant", weight=0.3)
_BL = dict(use="look", tags=("natural", "plant", "blight"), **_W)
_LD = dict(use="forage", tags=("natural", "plant", "wild"), **_W)
_SEA = dict(wet=True, tags=("natural", "plant", "wild", "sea"), **_W)
K("wire_reed", "Wire Reed", value=2, tex="blight:hide", color=(74, 70, 64), **_BL)
K("rib_fern", "Rib Fern", value=2, tex="blight:bone", color=(203, 189, 151), **_BL)
K("lamp_bulb", "Lamp Bulb", light=8, value=5, tex="blight:vein", color=(255, 154, 60), **_BL)
K("lung_sac", "Lung Sac", [(2, 0, 3, 14, 7, 13)], value=4, tex="blight:sinew", color=(184, 135, 122), **_BL)
K("watchweed", "Watchweed", value=6, light=2, tex="blight:sinew", color=(126, 52, 56), **_BL)
K("tooth_lily", "Tooth Lily", value=5, tex="blight:sinew", color=(138, 47, 58), **_BL)
K("vein_mat", "Creeping Vein", [(0, 0, 0, 16, 1, 16)], walk=True, conn="xz", value=1, tex="blight:sinew", color=(126, 52, 56), **_BL)
K("hanging_gut", "Hanging Gut", mount="ceiling", conn="y", value=2, tex="blight:sinew", color=(126, 52, 56), **_BL)
K("spore_stack", "Spore Stack", [(3, 0, 3, 13, 30, 13)], tall=1, light=5, value=8, tex="blight:hide", color=(60, 56, 50), **_BL)
K("agave", "Agave", value=2, tex="moss_block", color=(127, 157, 134), **_LD)
K("barrel_cactus", "Barrel Cactus", [(4, 0, 4, 12, 9, 12)], value=3, tex="moss_block", color=(92, 138, 76), **_LD)
K("broadleaf", "Broadleaf", value=1, tex="moss_block", color=(74, 154, 82), **_LD)
K("toadstools", "Toadstools", value=2, tex="wool:#b8322a", color=(184, 50, 42), **_LD)
K("thistle", "Thistle", value=1, tex="moss_block", color=(106, 138, 90), **_LD)
K("kelp", "Kelp", conn="y", use="forage", value=1, tex="moss_block", color=(111, 122, 46), **_SEA)
K("seagrass", "Seagrass", value=1, tex="moss_block", color=(74, 148, 100), **_SEA)
K("branch_coral", "Branching Coral", value=8, tex="wool:#e8607a", color=(232, 96, 122), **_SEA)
K("fan_coral", "Sea Fan", value=8, tex="wool:#b85ad0", color=(184, 90, 208), **_SEA)
K("brain_coral", "Brain Coral", value=7, tex="wool:#f0903a", color=(240, 144, 58), **_SEA)
K("sea_anemone", "Anemone", use="look", value=5, tex="wool:#f0d050", color=(240, 208, 80), **_SEA)
K("giant_clam", "Giant Clam", use="forage", light=3, value=14, tex="blight:bone", color=(200, 189, 164), **_SEA)
K("sea_sponge", "Sponge", value=4, tex="wool:#d8b040", color=(216, 176, 64), **_SEA)
K("pond_weed", "Pondweed", conn="y", value=1, tex="moss_block", color=(79, 122, 58), **_SEA)
K("starfish", "Starfish", [(3, 0, 3, 13, 1, 13)], walk=True, value=3, tex="wool:#d8683a", color=(216, 104, 58), **_LD)
K("beach_shells", "Shells", [(2, 0, 2, 14, 1, 14)], walk=True, value=2, tex="blight:bone", color=(232, 220, 200), **_LD)
K("crystal_cluster", "Crystals", light=7, use="forage", vt="form", hardness=1.4, tool="pickaxe", mat="stone", weight=1.0, value=24, tex="glass", color=(122, 208, 255), tags=("natural", "wild", "luxury"))

# ================================================================================================ squares, gardens, mills and burial grounds (build/arch4/places.py)
K("mill_sails", "Mill Sails", (), mount="wall", use="look", value=60, tags=("street", "mechanical"), **_WOOD)
K("sheave_wheel", "Winding Wheel", [(1, 0, 5, 15, 16, 11)], use="look", value=40, tags=("street", "mechanical", "industrial"), **_MET)
K("beacon_lens", "Beacon", [(2, 0, 2, 14, 16, 14)], light=15, use="look", value=120, tags=("street", "light", "mechanical"), **_GLASS)
K("fountain_jet", "Fountain Spout", [(5, 0, 5, 11, 8, 11)], tall=1, furniture="water_source", use="drink_water", value=40, tags=("street", "water", "beauty", "civic"), **_STONE)
K("canopy", "Striped Canopy", [(0, 0, 0, 16, 5, 16)], conn="xz", vt="color", value=6, tags=("street", "cloth", "awning", "shop"), **_CLOTH)
K("stocks", "Stocks", [(0, 0, 6, 16, 22, 10)], tall=1, use="look", value=14, tags=("street", "horror", "civic"), **_WOOD)
K("swing", "Swing", [(1, 7, 5, 15, 9, 11)], tall=1, seat=0.56, conn="x", furniture="seat", use="sit", value=16, tags=("street", "child", "seat"), **_WOOD)
K("rune_stone", "Standing Stone", [(2, 0, 4, 14, 32, 12)], tall=1, light=5, use="look", value=40, tags=("street", "history", "holy"), **_STONE)
K("scarecrow", "Scarecrow", [(6, 0, 6, 10, 30, 10)], tall=1, use="look", value=8, tags=("street", "farm", "horror"), **_WOOD)
K("sundial", "Sundial", [(3, 0, 3, 13, 15, 13)], furniture="clock", use="time", value=24, tags=("street", "beauty", "knowledge"), **_STONE)
K("hedge", "Clipped Hedge", [(0, 0, 0, 16, 14, 16)], conn="xz", vt="form", value=4, tags=("street", "beauty", "plant"), **_PLANT)
K("topiary", "Topiary", [(3, 0, 3, 13, 28, 13)], tall=1, vt="form", use="look", value=14, tags=("street", "beauty", "plant"), **_PLANT)
K("bird_bath", "Bird Bath", [(4, 0, 4, 12, 15, 12)], furniture="water_source", use="drink_water", value=14, tags=("street", "beauty", "water"), **_STONE)
K("coffin", "Coffin", [(3, 0, 0, 13, 9, 16)], conn="z", container=9, furniture="storage", use="rummage", value=20, tags=("horror",), **_WOOD)
K("niche_wall", "Wall of Ashes", [(0, 0, 6, 16, 16, 16)], conn="xy", light=2, use="dead", value=18, tags=("street", "holy", "horror"), **_STONE)
K("rail_track", "Rails", [(0, 0, 0, 16, 1, 16)], walk=True, conn="xz", value=4, use="look", tags=("street", "industrial"), **_MET)
K("ore_tub", "Ore Tub", [(1, 0, 1, 15, 15, 15)], container=18, furniture="storage", use="open", value=22, tags=("street", "industrial", "storage"), **_MET)
K("tower_clock", "Tower Clock", (), mount="wall", light=6, furniture="clock", use="time", value=90, tags=("street", "civic", "mechanical"), **_MET)
K("great_clock", "Great Clock", (), mount="wall", light=9, furniture="clock", use="time", value=300, tags=("street", "civic", "mechanical"), **_MET)
K("camp_tripod", "Pot on its Tripod", [(4, 0, 4, 12, 12, 12)], tall=1, light=9, furniture="stove", use="cook", value=12, tags=("street", "warmth", "cook"), **_MET)
K("curtain_shut", "Drawn Curtain", mount="wall", vt="color", conn="xy", value=5, use="draw", pair="curtain", tags=("decor", "cloth"), **_CLOTH)
K("departure_board", "Departures", [(0, 0, 6, 16, 32, 10)], tall=1, conn="x", light=6, furniture="reading", use="travel", value=60, tags=("street", "text", "civic", "mechanical"), **_MET)

THIRD = len(DEFS)               # (... then these, then blocks.py's painted steps of the road, then what follows)
FOURTH = len(DEFS)              # (... then these, then blocks.py's hulls and belts of the plants, then what follows)

# ================================================================================================ what the great works of a metropolis make of people
# (androids/plant/stations2.py WARES: how each is made, out of whom;  sim/made.py: what it does where it is put;  js/kit/made.js: how it looks)
MADE = ("throat_organ", "quorum", "grasp_rail", "sinew_hoist", "gait_engine", "gait_engine_off", "relief")
_MADE = dict(tags=("horror", "mechanical", "made"))
K("throat_organ", "Throat Organ", [(1, 0, 2, 15, 26, 16)], tall=1, furniture="music", use="organ", value=190, **_MADE, **_MET)
K("quorum", "Quorum", [(2, 0, 2, 14, 21, 14)], tall=1, light=8, furniture="machine", use="quorum", value=260, **_MADE, **_GLASS)
K("grasp_rail", "Grasping Rail", [(0, 0, 6, 16, 16, 10)], conn="x", furniture="machine", use="rail", value=15, **_MADE, **_MET)
K("sinew_hoist", "Sinew Hoist", (), mount="ceiling", conn="y", climb=True, value=7, tags=("horror", "climb", "made"), mat="cloth", tex="hollow_flesh", color=(122, 47, 42), tool="axe", hardness=0.6)
pair("gait_engine", "Gait Engine", [(1, 0, 1, 15, 28, 15)], 5, tall=1, furniture="machine", use="gait", value=170, **_MADE, **_MET)
K("relief", "Relief", tall=1, mount="wall", vt="pose", furniture="art", use="relief", value=52, tags=("horror", "beauty", "decor", "made"), mat="stone", tex="obsidian", color=(24, 22, 28), tool="pickaxe", hardness=2.4)

# ================================================================================================ how the room side of a wall is finished
# A wall block (blocks.py: a cube tagged "build") whose meta is face | finish << 2 shows the finish on that one side: the side a
# room is on.  A wall is three blocks high, so a finish has three parts - its foot (wainscot, dado, skirting), its middle and its
# top (rail, frieze, cornice); from CEIL0 on they are ceilings, on the underside of the slab
FINISH_SETS = ("oak", "damask", "crimson", "azulejo", "log", "bamboo", "fresco", "paint", "tile", "hall", "shoji", "neon", "jade", "ribs", "gilt", "scrap")
CEILINGS = ("plaster", "coffer", "beams", "tin", "vault", "giltcoffer", "slats", "concrete", "panels", "marble", "ribs", "mosaic", "straw")
CEIL0 = 1 + len(FINISH_SETS) * 3
FINISH_NAMES = [""] + ["f_%s_%s" % (s_, q) for s_ in FINISH_SETS for q in ("low", "mid", "top")] + ["f_ceil_" + c for c in CEILINGS]


def finish(face, name, part):
    """The meta of a wall block whose side toward `face` (N E S W) is finished: part 0 the foot, 1 the middle, 2 the top."""
    return (face & 3) | ((1 + FINISH_SETS.index(name) * 3 + part) << 2)


def ceiling(name):
    """The meta of a slab block whose underside is a ceiling."""
    return (CEIL0 + CEILINGS.index(name)) << 2


def kit_boxes(d, meta_):
    """The collision boxes of a kind (its DEFS entry, or its block: both carry "boxes") as it stands: turned to its facing."""
    f = meta_ & 3
    bx = d["boxes"]
    if f == 0 or not bx:
        return bx
    out = []
    for (x0, y0, z0, x1, y1, z1) in bx:
        if f == 1:          # north turned to east: (x, z) -> (1 - z, x)
            out.append((1.0 - z1, y0, x0, 1.0 - z0, y1, x1))
        elif f == 2:
            out.append((1.0 - x1, y0, 1.0 - z1, 1.0 - x0, y1, 1.0 - z0))
        else:
            out.append((z0, y0, 1.0 - x1, z1, y1, 1.0 - x0))
    return tuple(out)


VARIANTS = {"mat": len(MATS), "color": len(DYES), "food": len(FOODS), "drink": len(DRINKS), "goods": len(GOODS), "pic": len(PICS), "trade": len(TRADES),
            "book": len(BOOKS), "load": len(LOADS), "cargo": len(CARGO), "letter": len(LETTERS), "style": 1 + len(STYLES) * 5, "form": FORMS, "pose": 12}


def _t(s):
    return s.replace("_", " ").title()


def label_of(kind, v):
    """What a piece is called: a Fine Aurelian Armchair, a Limestone Column, a Red Stripe Awning."""
    d = BY_KIND[kind]
    vt, lab = d["vt"], d["label"]
    if vt == "style":
        st, cl = style_of(v)
        return lab if st is None else "%s %s %s" % (CLASS_LABEL[cl], STYLE_LABEL[st], lab)
    if vt == "mat":
        return "%s %s" % (MATS[v][1], lab) if v < len(MATS) else lab
    if vt == "color":
        return "%s %s" % (_t(DYES[v][0]), lab) if v < len(DYES) else lab
    if vt == "food":
        return _t(FOODS[v][0]) if v < len(FOODS) else lab
    if vt == "drink":
        return _t(DRINKS[v][0]) if v < len(DRINKS) else lab
    if vt == "goods":
        return "%s (%s)" % (lab, _t(GOODS[v])) if v < len(GOODS) else lab
    if vt == "pic":
        return "%s: %s" % (lab, _t(PICS[v])) if v < len(PICS) else lab
    if vt == "trade":
        return "%s (%s)" % (lab, _t(TRADES[v])) if v < len(TRADES) else lab
    if vt == "book":
        return _t(BOOKS[v]) if v < len(BOOKS) else lab
    if vt == "letter":
        return "%s %s" % (lab, LETTERS[v]) if v < len(LETTERS) else lab
    if vt == "cargo":
        return lab if v == 0 or v >= len(CARGO) else "%s (%s)" % (lab, _t(CARGO[v]))
    if vt == "load":
        return lab if v == 0 or v >= len(LOADS) else "%s (%s)" % (lab, _t(LOADS[v]))
    return lab


def material_of(kind, v):
    """What stock a carved piece is made of (ai/buildmind.py): by its material; furnishings by what they are mostly."""
    d = BY_KIND[kind]
    if d["vt"] == "mat" and v < len(MATS):
        return MATS[v][4]
    return {"wood": "wood", "metal": "ore", "cloth": "cloth", "stone": "stone", "glass": "goods", "plant": "wood"}.get(d["mat"], "goods")


def client_tables():
    """What the browser needs beyond each block's own record (served with the registry)."""
    return {"styles": STYLES, "classes": CLASS_LABEL, "style_labels": [STYLE_LABEL[s] for s in STYLES],
            "mats": [[m[0], m[1], m[2]] for m in MATS], "dyes": [[d[0], "#%02x%02x%02x" % d[1]] for d in DYES], "foods": FOODS, "drinks": DRINKS,
            "goods": GOODS, "pics": PICS, "trades": TRADES, "books": BOOKS, "loads": LOADS, "cargo": CARGO, "letters": LETTERS, "finishes": FINISH_NAMES, "ceil0": CEIL0}
