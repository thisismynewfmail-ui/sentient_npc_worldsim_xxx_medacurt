"""How each people composes a building (generation 4): its materials, its windows and their dress, its courses and cornices, its
roofs, what it hangs out in the street, and what it papers its rooms with - from the poorest house to the richest.

A SCHEME is one house's colours, chosen from its people's list for its class: walls (ground floor, upper floors), the blocks of its
corners and roof, and the materials (kit.MATS keys) of its trim, window frames and shutters.  Streets draw different schemes from
one list, so they vary and still belong together.  FORMS says how a front is put together.
"""
from ...world import blocks as B, kit as K
from ..structures.style import Style, MASSING

b = B.bid
M = K.MAT_ID

# what a wall is: ground floor, floors above, corner posts (or None), roof block, roof stairs, trim, frames, shutters (or None)
_R = {"red": (B.ROOF["red"], B.STAIRS["red"]), "slate": (B.ROOF["slate"], B.STAIRS["slate"]), "shingle": (B.ROOF["shingle"], B.STAIRS["shingle"]),
      "tin": (B.ROOF["tin"], B.STAIRS["tin"]), "green": (B.ROOF["green"], B.STAIRS["green"]), "blue": (B.ROOF["blue"], B.STAIRS["blue"]),
      "terra": (B.ROOF["terracotta"], B.STAIRS["terracotta"]), "thatch": (b("thatch"), B.STAIRS["thatch"]), "kawara": (b("roof_kawara"), b("stairs_kawara")),
      "copper": (b("roof_copper"), b("stairs_copper"))}


def _s(wall, wall2, corner, roof, trim, frame, shutter=None, door="wood", dye="red", flower="pink"):
    return {"wall": wall, "wall2": wall2, "corner": corner, "roof": roof, "trim": trim, "frame": frame, "shutter": shutter, "door": door,
            "dye": dye, "flower": flower}


SCHEMES = {
    "hearth": {
        0: [_s("planks_pine", None, "log_oak", "thatch", "oak", "driftwood"), _s("cobblestone", "planks_oak", "log_oak", "thatch", "oak", "driftwood")],
        1: [_s("plaster_dirty", "timber_frame", "log_oak", "thatch", "oak", "oak", "green_paint"), _s("cobblestone", "plaster_cream", "log_oak", "shingle", "oak", "oak", "blue_paint"),
            _s("stone_bricks", "timber_frame", "log_oak", "thatch", "oak", "white_paint", "lacquer")],
        2: [_s("plaster_cream", "timber_frame", "log_oak", "red", "limestone", "white_paint", "green_paint", dye="red_stripe", flower="red"),
            _s("plaster_ochre", "plaster_ochre", None, "red", "limestone", "white_paint", "teal_paint", dye="green_stripe", flower="yellow"),
            _s("stone_bricks", "plaster_rose", None, "terra", "cream", "white_paint", "blue_paint", dye="blue_stripe", flower="pink"),
            _s("plaster_sage", "timber_cross", "log_dark", "shingle", "oak", "oak", "lacquer", dye="yellow_stripe", flower="orange"),
            _s("plaster_white", "timber_cross", "log_dark", "red", "oak", "oak", "green_paint", dye="red_check", flower="crimson"),
            _s("plaster_sky", "plaster_sky", None, "slate", "limestone", "white_paint", "blue_paint", dye="blue_stripe", flower="purple")],
        3: [_s("limestone_bricks", "plaster_cream", None, "slate", "limestone", "white_paint", "green_paint", door="dark", dye="green_stripe", flower="red"),
            _s("stone_bricks", "timber_cross", "log_dark", "slate", "limestone", "white_paint", "lacquer", door="dark", dye="red_stripe", flower="crimson"),
            _s("limestone_bricks", "plaster_ochre", None, "red", "limestone", "white_paint", "teal_paint", door="dark", dye="yellow_stripe", flower="orange"),
            _s("bricks", "bricks", None, "slate", "limestone", "white_paint", None, door="dark", dye="black_stripe", flower="white")],
        4: [_s("limestone_bricks", "limestone_bricks", None, "slate", "marble", "white_paint", None, door="dark", dye="gold_damask", flower="white"),
            _s("limestone_bricks", "plaster_white", None, "copper", "limestone", "walnut", "green_paint", door="dark", dye="purple_damask", flower="purple")]},
    "iron": {
        0: [_s("dirty_bricks", None, None, "tin", "rust", "rust"), _s("rusted_iron", "planks_dark", None, "tin", "rust", "driftwood")],
        1: [_s("dirty_bricks", "dirty_bricks", None, "slate", "greystone", "green_paint"), _s("bricks", "dirty_bricks", None, "tin", "greystone", "cast_iron"),
            _s("bricks_brown", "bricks_brown", None, "slate", "greystone", "white_paint")],
        2: [_s("bricks", "bricks", None, "slate", "limestone", "white_paint", dye="green_stripe"), _s("bricks_white", "bricks_white", None, "slate", "limestone", "green_paint", dye="red_stripe"),
            _s("limestone_bricks", "bricks", None, "slate", "limestone", "white_paint", dye="black_stripe"), _s("bricks_brown", "bricks_brown", None, "slate", "cream", "white_paint", dye="yellow_stripe")],
        3: [_s("limestone_bricks", "limestone_bricks", None, "slate", "limestone", "white_paint", door="dark", dye="green_stripe"), _s("limestone_bricks", "bricks_white", None, "copper", "limestone", "black_lacquer", door="iron", dye="black_stripe"),
            _s("stone_bricks", "bricks", None, "slate", "limestone", "white_paint", door="iron", dye="red_stripe")],
        4: [_s("polished_granite", "limestone_bricks", None, "copper", "marble", "black_lacquer", door="iron", dye="gold_damask"), _s("limestone_bricks", "limestone_bricks", None, "slate", "marble", "white_paint", door="iron", dye="purple_damask")]},
    "sun": {
        0: [_s("adobe", None, None, "terra", "adobe", "driftwood"), _s("coarse_dirt", "adobe", None, "terra", "adobe", "driftwood")],
        1: [_s("adobe", "adobe", None, "terra", "sandstone", "cedar", "teal_paint", dye="brown_stripe"), _s("sandstone", "adobe", None, "terra", "sandstone", "cedar", "blue_paint", dye="yellow_stripe")],
        2: [_s("sandstone_bricks", "plaster_ochre", None, "terra", "sandstone", "cedar", "teal_paint", dye="yellow_stripe", flower="crimson"), _s("sandstone_bricks", "plaster_white", None, "blue", "terracotta", "teal_paint", "teal_paint", dye="blue_stripe", flower="orange"),
            _s("plaster_rose", "plaster_rose", None, "terra", "sandstone", "cedar", "green_paint", dye="red_stripe", flower="yellow"), _s("adobe", "plaster_cream", None, "terra", "terracotta", "blue_paint", "blue_paint", dye="green_stripe", flower="pink")],
        3: [_s("sandstone_bricks", "plaster_white", None, "blue", "sandstone", "teal_paint", None, dye="blue_stripe", flower="crimson"), _s("sandstone_bricks", "sandstone_bricks", None, "green", "marble", "cedar", None, dye="gold_damask", flower="orange")],
        4: [_s("marble", "marble", None, "blue", "gold", "teal_paint", None, dye="purple_damask", flower="crimson"), _s("sandstone_bricks", "marble", None, "blue", "marble", "brass", None, dye="gold_damask", flower="white")]},
    "frost": {
        0: [_s("log_pine", None, "log_pine", "shingle", "pine", "driftwood"), _s("cobblestone", "planks_pine", "log_pine", "thatch", "pine", "driftwood")],
        1: [_s("cobblestone", "planks_dark", "log_pine", "shingle", "pine", "pine", None, dye="brown_stripe"), _s("log_pine", "planks_pine", "log_dark", "shingle", "pine", "oak", None, dye="blue_stripe")],
        2: [_s("stone_bricks", "planks_dark", "log_dark", "shingle", "pine", "oak", "lacquer", dye="red_stripe", flower="white"), _s("cobblestone", "planks_redwood", "log_dark", "slate", "oak", "white_paint", "blue_paint", dye="blue_stripe", flower="blue"),
            _s("stone_bricks", "planks_pine", "log_dark", "slate", "oak", "oak", "green_paint", dye="green_stripe", flower="yellow")],
        3: [_s("stone_bricks", "planks_dark", "log_dark", "slate", "greystone", "white_paint", "lacquer", door="dark", dye="black_stripe", flower="white"), _s("basalt_bricks", "planks_redwood", "log_dark", "slate", "greystone", "oak", None, door="dark", dye="blue_stripe", flower="blue")],
        4: [_s("basalt_bricks", "planks_dark", "log_dark", "copper", "greystone", "walnut", None, door="iron", dye="gold_damask", flower="white")]},
    "verdant": {
        0: [_s("planks_jungle", None, "log_jungle", "thatch", "bamboo", "bamboo"), _s("mossy_cobblestone", "planks_jungle", "log_jungle", "thatch", "bamboo", "bamboo")],
        1: [_s("mossy_cobblestone", "planks_jungle", "log_jungle", "thatch", "bamboo", "bamboo", None, dye="green"), _s("planks_jungle", "planks_jungle", "log_jungle", "thatch", "oak", "bamboo", "green_paint", dye="yellow")],
        2: [_s("mossy_stone_bricks", "planks_jungle", "log_jungle", "thatch", "bamboo", "bamboo", "green_paint", dye="green_stripe", flower="orange"), _s("stone_bricks", "plaster_sage", "log_jungle", "shingle", "oak", "oak", "teal_paint", dye="yellow_stripe", flower="pink"),
            _s("mossy_stone_bricks", "planks_acacia", "log_jungle", "green", "oak", "oak", None, dye="olive", flower="purple")],
        3: [_s("stone_bricks", "planks_jungle", "log_jungle", "green", "mossy", "oak", "green_paint", door="dark", dye="green_stripe", flower="crimson"), _s("mossy_stone_bricks", "plaster_white", "log_dark", "green", "oak", "walnut", None, door="dark", dye="teal", flower="white")],
        4: [_s("jade_block", "plaster_white", "log_dark", "green", "jade", "walnut", None, door="dark", dye="gold_damask", flower="white")]},
    "aurelian": {
        0: [_s("plaster_dirty", None, None, "terra", "terracotta", "driftwood"), _s("cobblestone", "plaster_dirty", None, "terra", "terracotta", "driftwood")],
        1: [_s("plaster_ochre", "plaster_ochre", None, "terra", "terracotta", "green_paint", "green_paint", dye="red_stripe"), _s("plaster_rose", "plaster_rose", None, "terra", "limestone", "green_paint", "green_paint", dye="green_stripe")],
        2: [_s("limestone_bricks", "plaster_ochre", None, "terra", "limestone", "white_paint", "green_paint", dye="red_stripe", flower="red"), _s("limestone_bricks", "plaster_rose", None, "terra", "marble", "white_paint", "green_paint", dye="green_stripe", flower="white"),
            _s("limestone_bricks", "plaster_cream", None, "terra", "limestone", "white_paint", "blue_paint", dye="yellow_stripe", flower="pink"), _s("sandstone_bricks", "plaster_white", None, "terra", "limestone", "green_paint", "green_paint", dye="blue_stripe", flower="crimson")],
        3: [_s("limestone_bricks", "limestone_bricks", None, "terra", "marble", "white_paint", None, door="dark", dye="red_stripe", flower="white"), _s("limestone_bricks", "plaster_rose", None, "copper", "marble", "white_paint", None, door="dark", dye="purple", flower="crimson")],
        4: [_s("marble", "marble", None, "copper", "marble", "gold", None, door="dark", dye="purple_damask", flower="white"), _s("limestone_bricks", "marble", None, "terra", "marble", "white_paint", None, door="dark", dye="gold_damask", flower="crimson")]},
    "meridian": {
        0: [_s("concrete_stained", None, None, "tin", "concrete", "steel"), _s("dirty_bricks", "concrete_stained", None, "tin", "concrete", "steel")],
        1: [_s("concrete_gray", "concrete_gray", None, "tin", "concrete", "steel", dye="blue"), _s("bricks", "concrete_beige", None, "tin", "concrete", "white_paint", dye="red"), _s("concrete_beige", "bricks_brown", None, "tin", "dark_concrete", "steel", dye="green")],
        2: [_s("concrete_white", "concrete_white", None, "slate", "dark_concrete", "steel", door="glass", dye="blue"), _s("bricks_brown", "concrete_white", None, "slate", "steel", "black_lacquer", door="glass", dye="orange"),
            _s("concrete_dark", "facade_panel", None, "slate", "composite", "steel", door="glass", dye="teal"), _s("bricks_white", "wood_panel", None, "slate", "steel", "black_lacquer", door="glass", dye="yellow")],
        3: [_s("white_composite", "white_composite", None, "slate", "dark_concrete", "steel", door="glass", dye="grey"), _s("polished_granite", "facade_panel", None, "slate", "composite", "black_lacquer", door="glass", dye="black"),
            _s("concrete_dark", "wood_panel", None, "slate", "steel", "black_lacquer", door="glass", dye="orange")],
        4: [_s("white_composite", "white_composite", None, "slate", "steel", "steel", door="glass", dye="white"), _s("marble", "white_composite", None, "slate", "brass", "black_lacquer", door="glass", dye="black")]},
    "ashen": {
        0: [_s("scrap_heap", "rusted_iron", None, "tin", "rust", "rust"), _s("rusted_iron", "planks_dark", None, "tin", "rust", "driftwood"), _s("planks_dark", "metal_plate", None, "tin", "rust", "driftwood")],
        1: [_s("dirty_bricks", "rusted_iron", None, "tin", "rust", "rust", dye="patched"), _s("concrete_stained", "planks_dark", None, "tin", "rust", "driftwood", dye="patched"), _s("metal_plate", "dirty_bricks", None, "tin", "rust", "rust", dye="brown")],
        2: [_s("concrete_stained", "metal_plate", None, "tin", "rust", "rust", door="rusty", dye="patched"), _s("dirty_bricks", "concrete_stained", None, "tin", "concrete", "cast_iron", door="rusty", dye="olive"), _s("cracked_stone_bricks", "rusted_iron", None, "tin", "rust", "cast_iron", door="rusty", dye="orange")],
        3: [_s("concrete_dark", "metal_cladding", None, "tin", "steel", "cast_iron", door="iron", dye="red"), _s("metal_plate", "concrete_stained", None, "tin", "rust", "steel", door="iron", dye="black")],
        4: [_s("metal_cladding", "concrete_dark", None, "tin", "copper", "steel", door="iron", dye="crimson")]},
    "stone": {
        0: [_s("cobblestone", None, None, "slate", "granite", "driftwood"), _s("mossy_cobblestone", "cobblestone", None, "shingle", "granite", "driftwood")],
        1: [_s("stone_bricks", "cobblestone", None, "slate", "granite", "oak", dye="brown_stripe"), _s("cobblestone", "stone_bricks", None, "slate", "granite", "pine", dye="grey")],
        2: [_s("stone_bricks", "granite", None, "slate", "greystone", "walnut", dye="black_stripe"), _s("basalt_bricks", "stone_bricks", None, "slate", "granite", "oak", dye="red_stripe")],
        3: [_s("basalt_bricks", "stone_bricks", None, "slate", "greystone", "walnut", door="iron", dye="crimson"), _s("polished_granite", "basalt_bricks", None, "copper", "brass", "walnut", door="iron", dye="gold_damask")],
        4: [_s("basalt_bricks", "polished_granite", None, "copper", "gold", "brass", door="iron", dye="gold_damask")]},
    "neo": {
        0: [_s("planks_dark", "metal_plate", None, "tin", "pine", "driftwood"), _s("concrete_stained", "planks_dark", None, "tin", "pine", "steel")],
        1: [_s("planks_dark", "plaster_white", "log_dark", "kawara", "pine", "black_lacquer", dye="indigo"), _s("concrete_gray", "planks_dark", None, "kawara", "dark_concrete", "black_lacquer", dye="red")],
        2: [_s("planks_dark", "plaster_white", "log_dark", "kawara", "black_lacquer", "black_lacquer", door="dark", dye="indigo"), _s("ceramic_tiles", "ceramic_tiles", None, "kawara", "dark_concrete", "steel", door="glass", dye="red"),
            _s("concrete_dark", "facade_panel", None, "kawara", "dark_concrete", "black_lacquer", door="glass", dye="teal"), _s("terracotta_brown", "ceramic_tiles", None, "kawara", "dark_concrete", "steel", door="glass", dye="orange")],
        3: [_s("concrete_dark", "glass_tinted", None, "kawara", "steel", "black_lacquer", door="glass", dye="black"), _s("lacquer_red", "plaster_white", "log_dark", "kawara", "black_lacquer", "black_lacquer", door="dark", dye="crimson"),
            _s("facade_panel", "concrete_dark", None, "kawara", "composite", "black_lacquer", door="glass", dye="purple")],
        4: [_s("concrete_dark", "white_composite", None, "kawara", "gold", "black_lacquer", door="glass", dye="gold_damask"), _s("lacquer_red", "lacquer_red", "log_dark", "kawara", "gold", "black_lacquer", door="dark", dye="crimson")]},
    "elder": {
        0: [_s("ancient_bricks_cracked", None, None, "green", "ancient", "ancient"), _s("ancient_bricks_mossy", "ancient_bricks", None, "green", "ancient", "ancient")],
        1: [_s("ancient_bricks", "ancient_bricks", None, "green", "ancient", "verdigris", dye="teal"), _s("ancient_bricks", "limestone_bricks", None, "green", "ancient", "verdigris", dye="olive")],
        2: [_s("ancient_bricks", "limestone_bricks", None, "green", "marble", "jade", dye="teal", flower="white"), _s("ancient_bricks", "plaster_white", None, "copper", "marble", "verdigris", dye="indigo", flower="purple")],
        3: [_s("limestone_bricks", "marble", None, "green", "gold", "jade", door="dark", dye="gold_damask", flower="white"), _s("ancient_bricks", "marble", None, "copper", "jade", "gold", door="dark", dye="teal", flower="purple")],
        4: [_s("marble", "white_composite", None, "copper", "gold", "gold", door="dark", dye="gold_damask", flower="white")]},
}

# how a front is composed, by people: the window and how it is grouped at each class (0..4), and what dresses it
#   win: window kinds; ww: panes wide; pitch: bay width; tall: two blocks high; hood, sill, shutters, boxes (flowers), balcony: chances
#   pil: pilasters between bays from this class up (9: never); band, cornice: from this class up; awn: what shades a shop
FORMS = {
    "hearth":   dict(win=("window_boarded", "window", "window", "window", "window"), ww=(1, 1, 1, 2, 2), pitch=(4, 3, 3, 4, 4), tall=(0, 0, 1, 1, 1), hood=(0, 0, 0.5, 1, 1), sill=1, shut=(0, 0.7, 0.9, 0.7, 0), box=(0, 0.3, 0.55, 0.5, 0.4), balc=(0, 0, 0.12, 0.35, 0.6), pil=4, band=2, cornice=2, awn="awning"),
    "iron":     dict(win=("window_boarded", "window", "window", "window", "window_arch"), ww=(1, 1, 1, 2, 2), pitch=(4, 3, 3, 4, 4), tall=(0, 1, 1, 1, 1), hood=(0, 0.6, 1, 1, 1), sill=1, shut=(0, 0, 0, 0, 0), box=(0, 0.05, 0.15, 0.2, 0.2), balc=(0, 0.1, 0.5, 0.9, 1), pil=2, band=1, cornice=1, awn="awning"),
    "sun":      dict(win=("window_boarded", "window_lattice", "window_lattice", "window_arch", "window_arch"), ww=(1, 1, 1, 2, 2), pitch=(4, 4, 4, 5, 5), tall=(0, 0, 1, 1, 1), hood=(0, 0, 0.4, 0.8, 1), sill=1, shut=(0, 0.4, 0.5, 0, 0), box=(0, 0.15, 0.35, 0.3, 0.3), balc=(0, 0, 0.25, 0.5, 0.6), pil=3, band=2, cornice=2, awn="awning"),
    "frost":    dict(win=("window_boarded", "window_grid", "window_grid", "window", "window"), ww=(1, 1, 1, 2, 2), pitch=(4, 4, 3, 4, 4), tall=(0, 0, 0, 1, 1), hood=(0, 0.3, 0.7, 1, 1), sill=1, shut=(0, 0.2, 0.7, 0.5, 0), box=(0, 0.1, 0.3, 0.3, 0.3), balc=(0, 0, 0, 0.2, 0.3), pil=9, band=2, cornice=2, awn="lantern"),
    "verdant":  dict(win=("window_boarded", "window_lattice", "window_lattice", "window", "window"), ww=(1, 1, 2, 2, 2), pitch=(4, 4, 4, 4, 4), tall=(0, 0, 1, 1, 1), hood=(0, 0, 0.2, 0.3, 0.6), sill=1, shut=(0, 0.2, 0.4, 0.3, 0), box=(0.1, 0.5, 0.8, 0.8, 0.8), balc=(0, 0.1, 0.35, 0.5, 0.6), pil=9, band=3, cornice=9, awn="awning"),
    "aurelian": dict(win=("window_boarded", "window", "window", "window_arch", "window_arch"), ww=(1, 1, 1, 1, 2), pitch=(4, 3, 3, 3, 4), tall=(0, 1, 1, 1, 1), hood=(0, 0.4, 0.9, 1, 1), sill=1, shut=(0, 0.8, 0.8, 0.2, 0), box=(0, 0.2, 0.35, 0.3, 0.3), balc=(0, 0, 0.25, 0.5, 0.8), pil=3, band=1, cornice=1, awn="awning"),
    "meridian": dict(win=("window", "window_wide", "window_wide", "window_wide", "window_wide"), ww=(1, 2, 3, 3, 9), pitch=(4, 4, 4, 4, 10), tall=(0, 1, 1, 1, 1), hood=(0, 0, 0, 0, 0), sill=(0.6), shut=(0, 0, 0, 0, 0), box=(0, 0, 0.05, 0.1, 0.1), balc=(0, 0.35, 0.5, 0.5, 0.4), pil=9, band=2, cornice=3, awn="canopy"),
    "ashen":    dict(win=("window_boarded", "window_boarded", "window", "window_grid", "window_grid"), ww=(1, 1, 1, 2, 2), pitch=(4, 4, 4, 4, 4), tall=(0, 0, 0, 1, 1), hood=(0, 0, 0, 0.2, 0.3), sill=0, shut=(0, 0.1, 0.1, 0, 0), box=(0, 0, 0, 0, 0), balc=(0, 0, 0.1, 0.2, 0.2), pil=9, band=9, cornice=9, awn="awning"),
    "stone":    dict(win=("window_boarded", "window_grid", "window_grid", "window_arch", "window_arch"), ww=(1, 1, 1, 1, 2), pitch=(5, 4, 4, 4, 5), tall=(0, 0, 0, 1, 1), hood=(0, 0.3, 0.8, 1, 1), sill=1, shut=(0, 0, 0, 0, 0), box=(0, 0, 0.05, 0.05, 0.05), balc=(0, 0, 0, 0.1, 0.25), pil=3, band=1, cornice=1, awn="lantern"),
    "neo":      dict(win=("window", "window_shoji", "window_shoji", "window_wide", "window_wide"), ww=(1, 2, 2, 3, 3), pitch=(4, 3, 4, 4, 4), tall=(0, 1, 1, 1, 1), hood=(0, 0, 0, 0, 0), sill=0.5, shut=(0, 0, 0, 0, 0), box=(0, 0, 0.05, 0.05, 0.1), balc=(0, 0.35, 0.55, 0.4, 0.4), pil=9, band=2, cornice=4, awn="noren"),
    "elder":    dict(win=("window_boarded", "window_arch", "window_arch", "window_arch", "window_arch"), ww=(1, 1, 1, 2, 2), pitch=(4, 4, 3, 4, 4), tall=(0, 1, 1, 1, 1), hood=(0, 0.2, 0.7, 1, 1), sill=1, shut=(0, 0, 0, 0, 0), box=(0, 0.1, 0.25, 0.3, 0.3), balc=(0, 0, 0.1, 0.3, 0.5), pil=2, band=1, cornice=1, awn="lantern"),
}
# the finish of its rooms by class (kit.FINISH_SETS), and of its ceilings
WALLS = {"hearth": (None, "oak", "oak", "damask", "gilt"), "iron": ("scrap", "damask", "damask", "crimson", "gilt"), "sun": (None, "azulejo", "azulejo", "azulejo", "azulejo"),
         "frost": ("log", "log", "log", "log", "crimson"), "verdant": ("bamboo", "bamboo", "bamboo", "bamboo", "jade"), "aurelian": (None, "fresco", "fresco", "fresco", "gilt"),
         "meridian": ("paint", "paint", "paint", "paint", "gilt"), "ashen": ("scrap", "scrap", "scrap", "neon", "neon"), "stone": (None, "hall", "hall", "hall", "hall"),
         "neo": ("scrap", "shoji", "shoji", "neon", "neon"), "elder": (None, "jade", "jade", "jade", "jade")}
CEILS = {"hearth": (None, "beams", "beams", "coffer", "giltcoffer"), "iron": (None, "plaster", "tin", "tin", "giltcoffer"), "sun": (None, "beams", "plaster", "mosaic", "mosaic"),
         "frost": (None, "beams", "beams", "coffer", "coffer"), "verdant": ("straw", "straw", "straw", "slats", "coffer"), "aurelian": (None, "plaster", "plaster", "marble", "vault"),
         "meridian": ("concrete", "concrete", "panels", "panels", "plaster"), "ashen": (None, None, "concrete", "concrete", "concrete"), "stone": (None, None, "coffer", "marble", "vault"),
         "neo": ("concrete", "slats", "slats", "panels", "slats"), "elder": (None, "marble", "marble", "vault", "vault")}

# the emblem over a shop's door (kit.TRADES), by the store it is (city_engine.STORES) or the archetype
EMBLEM = {"bakery": "loaf", "butchery": "cleaver", "tavern": "mug", "smithy": "anvil", "carpentry": "saw", "clothier": "scissors", "tailor": "needle", "tannery": "boot",
          "hatter": "hat", "weavery": "wool", "brewery": "mug", "apothecary": "mortar", "alchemist": "bottle", "jeweler": "ring", "bookshop": "book", "library": "book", "print_shop": "quill",
          "scriptorium": "quill", "fishmonger": "fish", "fish_market": "fish", "greengrocer": "apple", "creamery": "cheese", "chandlery": "candle", "apiary": "bee", "pottery": "pot",
          "masonry": "hammer", "gunsmith": "gun", "machine_shop": "gear", "tinker": "gear", "bank": "coin", "pawnshop": "scales", "exchange": "scales", "clinic": "cross", "hospital": "cross",
          "temple": "sun", "general_store": "basket", "trading_post": "sack", "barbershop": "razor", "stables": "horseshoe", "armory": "shield", "bowyer": "bow", "seed_store": "sprout",
          "lumber_yard": "axe", "mine": "pick", "guildhall": "star", "boutique": "crown", "music_hall": "note", "theatre": "note", "school": "abc", "florist": "flower", "cafe": "cup",
          "tea_house": "cup", "explorers_lodge": "compass", "noodle_bar": "bowl", "restaurant": "bowl", "arcade": "joystick", "museum": "relic", "supermarket": "basket",
          "convenience_store": "basket", "android_body_shop": "robot", "android_factory": "robot", "android_recycler": "robot", "inn": "bed", "hotel": "bed", "hunting_lodge": "bow",
          "dyeworks": "bottle", "glassworks": "bottle", "millhouse": "sack", "wool_farm": "wool", "granary": "sack", "cinema": "star", "nightclub": "note", "guard_station": "shield",
          "koban": "shield", "observatory": "eye", "embassy": "crown", "coach_station": "wheel", "rail_station": "wheel", "fire_station": "axe", "bathhouse": "bottle", "post_office": "quill"}


def mat(name):
    return M[name]


def tier_lit(eng):
    return eng.tier >= 1 or eng.arch.role != "home"


class Style4(Style):
    """A people's design language, generation 4: the massing and structure of generation 3, a front of its own."""

    def __init__(self, culture):
        super().__init__(culture)
        self.form = FORMS.get(self.c, FORMS["hearth"])

    def scheme(self, eng):
        """This house's colours: its people's, for its class, by its seed."""
        lst = SCHEMES.get(self.c, SCHEMES["hearth"])[eng.tier]
        return lst[(int(eng.spec.get("seed", 1)) * 2654435761 >> 7) % len(lst)]

    def adapt_palette(self, eng):
        """The scheme over the palette: what the shell is laid in, how the floors, doors and lamps are."""
        super().adapt_palette(eng)
        p, role = eng.p, eng.arch.role
        s = eng.scheme = self.scheme(eng)
        if role not in ("tower",):
            if role == "industry" and self.c not in ("ashen", "verdant"):
                p["wall2"] = None                                     # (a works keeps its brick or its cladding)
            else:
                p["wall"] = b(s["wall"])
                p["wall2"] = b(s["wall2"]) if s["wall2"] else None
                if role in ("civic", "temple") and eng.tier >= 2:     # the public halls: dressed stone all the way up
                    hall = {"hearth": "limestone_bricks", "iron": "limestone_bricks", "aurelian": "limestone_bricks" if eng.tier < 4 else "marble", "sun": "sandstone_bricks",
                            "stone": "basalt_bricks", "elder": "ancient_bricks" if eng.tier < 4 else "marble", "frost": "stone_bricks", "verdant": "mossy_stone_bricks"}.get(self.c)
                    if hall:
                        p["wall"] = b(hall)
                        p["wall2"] = None if self.c in ("aurelian", "stone", "elder", "iron") else p["wall2"]
            p["corner"] = b(s["corner"]) if s["corner"] else None
            r = _R[s["roof"]]
            p["roof"], p["roof_st"] = r
        p["trim"] = None                                             # (courses are relief now: facade.py)
        if role != "tower" or eng.tier < 3:
            p["light_in"] = b("hanging_lantern") if tier_lit(eng) else b("candle")      # (the people's own lamps hang there: interior.py)
        door = {"wood": B.DOOR["wood"], "dark": B.DOOR["dark"], "iron": B.DOOR["dark"] if role in ("home", "shop") else B.DOOR["iron"], "glass": B.DOOR["glass"], "rusty": B.DOOR["rusty"]}[s["door"]]
        p["door"] = door if not (eng.tier >= 2 and self.c == "neo" and role == "home") else B.DOOR["dark"]
        if eng.tier >= 1 and p["floor"] in (b("dirt"), b("sand"), b("cracked_earth"), b("gravel")):
            p["floor"] = B.PLANKS["oak"]
        if role in ("civic", "temple") and eng.tier >= 2:
            p["floor"] = {"iron": b("checker_tiles"), "hearth": b("checker_tiles"), "aurelian": b("marble_tiles"), "sun": b("mosaic_tiles"), "elder": b("ancient_tiles"), "stone": b("polished_granite"),
                          "meridian": b("terrazzo"), "neo": b("terrazzo")}.get(self.c, p["floor"])

    def shell_details(self, eng):
        """A plinth of harder stone, and corner posts where a people builds with them: the rest is relief (facade.py)."""
        bp, p, tier = eng.bp, eng.p, eng.tier
        plinth = {"hearth": "stone_bricks", "iron": "polished_granite", "aurelian": "limestone_bricks", "elder": "ancient_bricks", "stone": "basalt_bricks", "frost": "cobblestone",
                  "sun": "sandstone", "neo": "stone_bricks", "meridian": "polished_granite", "verdant": "mossy_cobblestone"}.get(self.c)
        side = ((0, -1), (1, 0), (0, 1), (-1, 0))
        for wg in eng.wings:
            for k in range(wg.lift + 1, wg.lift + wg.floors + 1):         # the floors' edges are laid in the wall's own stone
                y = eng.slab_y(wg, k)
                m = p["wall2"] or p["wall"]
                if not B.OPAQUE[m] or B.SHAPE[m] != "cube":
                    m = b("concrete_dark")
                for c_ in wg.perimeter():
                    if any(eng.outside_at((c_[0] + dx, c_[1] + dz), y) for dx, dz in side) and B.SHAPE[bp.get(c_[0], y, c_[1]) or 0] == "cube":
                        bp.set(c_[0], y, c_[1], m)
            for c_ in wg.perimeter():
                outs = [f for f, (dx, dz) in enumerate(side) if eng.outside_at((c_[0] + dx, c_[1] + dz), eng.base + 1)]
                if not outs:
                    continue
                if plinth and tier >= 1 and wg.lift == 0 and eng.arch.role != "tower":
                    v = bp.get(c_[0], eng.base + 1, c_[1])
                    if v and B.SHAPE[v] == "cube" and B.OPAQUE[v] and v != b("ladder"):
                        bp.set(c_[0], eng.base + 1, c_[1], b(plinth))
                corner = p.get("corner")
                if corner and len(outs) >= 2:
                    for y in range(eng.slab_y(wg, wg.lift) + 1, wg.top(eng.base)):
                        v = bp.get(c_[0], y, c_[1])
                        if v and B.SHAPE[v] == "cube" and v != b("ladder"):
                            bp.set(c_[0], y, c_[1], corner)


    def patch(self, eng):
        """The Ashen Compact builds of what there is: sheets of tin, planks, plate and container sides, each patch another."""
        bp, rng = eng.bp, eng.rng
        names = ("roof_tin", "rusted_iron", "planks_dark", "scrap_block", "container_red", "container_blue", "planks_pine", "metal_plate", "slag", "corrugated_iron", "bricks", "container_green")
        sheets = [b(n) for n in names if n in B.BY_NAME]
        sheets = [m for m in sheets if B.OPAQUE[m] and B.SHAPE[m] == "cube"]
        rng.shuffle(sheets)
        sheets = sheets[:5]
        base = {eng.p["wall"], eng.p["wall2"]}
        cells = set()
        for (x, y, z), v in bp.blocks.items():
            if v[0] in base and y > eng.base and (x, z) in eng.allcells and any(eng.outside_at((x + dx, z + dz), y) for dx, dz in ((0, -1), (1, 0), (0, 1), (-1, 0))):
                cells.add((x, y, z))
        left = set(cells)
        keys = sorted(left)
        rng.shuffle(keys)
        for (x, y, z) in keys[:max(4, len(keys) // 9)]:
            m = rng.choice(sheets)
            w, h = rng.choice(((2, 2), (3, 2), (2, 3), (4, 2), (2, 1), (3, 3), (5, 2)))
            along = (x + 1, y, z) in cells or (x - 1, y, z) in cells
            for i in range(w):
                for j in range(h):
                    q = (x + i, y + j, z) if along else (x, y + j, z + i)
                    if q in left:
                        bp.set(*q, m)
                        left.discard(q)

    def window_style(self, eng):
        return "tall" if self.form["tall"][eng.tier] else "pairs"

    def roof_top(self, eng, flats, top, skip):
        from . import roofs4
        roofs4.on_top(eng, flats, top, skip)

    def partition(self, eng):
        """Inside walls are built of what takes the room's finish well."""
        if eng.arch.role == "industry":
            return super().partition(eng)
        if self.c == "neo" and eng.tier <= 2 and eng.arch.role == "home":
            return b("paper_screen")
        return B.INNER_WALL

    def roof_kind(self, eng, wg):
        k = super().roof_kind(eng, wg)
        role = eng.arch.role
        if k == "flat" and self.c == "hearth" and role != "tower":
            k = "hip"
        if self.c == "ashen" and k == "shed" and wg.depth > 8:           # (a lean-to over a deep house would be a cliff)
            k = ("gable", "flat")[int(eng.spec.get("seed", 1)) % 2]
        if self.c == "iron" and role in ("home", "shop", "civic") and eng.tier >= 1 and "tower" not in wg.tags and not wg.roof:
            k = "mansard"
        if self.c == "hearth" and eng.tier >= 3 and role in ("home", "shop") and eng.scheme["roof"] == "slate" and not wg.roof and "tower" not in wg.tags:
            k = "mansard" if eng.floors >= 2 else k
        return k


_STYLES = {}


def style_for(culture):
    s = _STYLES.get(culture)
    if s is None:
        s = _STYLES[culture] = Style4(culture if culture in MASSING else "hearth")
    return s
